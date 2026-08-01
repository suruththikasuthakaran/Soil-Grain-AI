"""Classical multi-output regressors trained on cached EfficientNet features."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import time
from typing import Any
import json

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.neighbors import KNeighborsRegressor

from app.config import DEFAULT_CONFIG
from app.evaluation import (
    EvaluationResult,
    evaluate_regression_predictions,
    save_model_comparison_chart,
)
from app.feature_extractor import extract_efficientnet_features_cached
from app.model_persistence import save_sklearn_model
from app.splitting import GroupedSplit


LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class ClassicalModelRun:
    """Persisted estimator and evaluation information for one classical model."""

    model_name: str
    estimator_path: Path
    evaluation: EvaluationResult
    training_time_seconds: float


def build_random_forest_regressor(
    *, random_state: int = DEFAULT_CONFIG.random_seed,
    n_estimators: int = 400,
    n_jobs: int = -1,
) -> MultiOutputRegressor:
    """Create a reproducible multi-output random forest estimator."""
    if n_estimators < 1:
        raise ValueError("n_estimators must be positive.")
    return MultiOutputRegressor(
        RandomForestRegressor(n_estimators=n_estimators, random_state=random_state, n_jobs=n_jobs),
        n_jobs=n_jobs,
    )


def build_knn_regressor(*, n_neighbors: int = 5, n_jobs: int = -1) -> MultiOutputRegressor:
    """Create a multi-output KNN estimator; choose neighbors after the split size is known."""
    if n_neighbors < 1:
        raise ValueError("n_neighbors must be positive.")
    return MultiOutputRegressor(KNeighborsRegressor(n_neighbors=n_neighbors, weights="distance", n_jobs=n_jobs), n_jobs=n_jobs)


def _fit_and_evaluate(
    estimator: MultiOutputRegressor,
    model_name: str,
    train_features: np.ndarray,
    validation_features: np.ndarray,
    split: GroupedSplit,
    *,
    output_root: str | Path,
    dataset_summary: dict[str, Any],
) -> ClassicalModelRun:
    """Fit, serialize, and evaluate one estimator with project-standard artifacts."""
    started_at = time.perf_counter()
    estimator.fit(train_features, split.y_train)
    training_time = time.perf_counter() - started_at
    predictions = np.asarray(estimator.predict(validation_features), dtype=np.float32)

    training_directory = Path(DEFAULT_CONFIG.training_output_dir) / model_name
    training_directory.mkdir(parents=True, exist_ok=True)
    estimator_path = training_directory / "model.joblib"
    joblib.dump(estimator, estimator_path)

    evaluation = evaluate_regression_predictions(
        actual=split.y_validation,
        predictions=predictions,
        run_name=model_name,
        model_name=model_name,
        training_time_seconds=training_time,
        dataset_summary=dataset_summary,
        output_root=output_root,
    )
    persisted_path = save_sklearn_model(estimator, model_name)
    LOGGER.info("Saved %s estimator: %s", model_name, estimator_path)
    LOGGER.info("Inference estimator saved: %s", persisted_path)
    return ClassicalModelRun(model_name, estimator_path, evaluation, training_time)


def train_efficientnet_classical_models(
    split: GroupedSplit,
    *,
    cache_path: str | Path = "outputs/features/efficientnetb0_features.npz",
    output_root: str | Path = DEFAULT_CONFIG.evaluation_output_dir,
    batch_size: int = DEFAULT_CONFIG.batch_size,
    n_estimators: int = 400,
    n_neighbors: int = 5,
    random_state: int = DEFAULT_CONFIG.random_seed,
) -> dict[str, ClassicalModelRun]:
    """Train Random Forest and KNN on one cached EfficientNet feature batch.

    The existing ``GroupedSplit`` is accepted directly, preserving its exact
    leakage-safe train/validation boundaries.  Train and validation images are
    concatenated solely for one extraction/cache operation, then restored to
    their original partition order before fitting.
    """
    if len(split.x_train) == 0 or len(split.x_validation) == 0:
        raise ValueError("Both train and validation partitions must be non-empty.")
    if n_neighbors > len(split.x_train):
        raise ValueError("n_neighbors cannot exceed the number of training images.")

    all_images = np.concatenate([split.x_train, split.x_validation], axis=0)
    all_features = extract_efficientnet_features_cached(all_images, cache_path, batch_size=batch_size)
    train_features = all_features[: len(split.x_train)]
    validation_features = all_features[len(split.x_train) :]
    summary = {
        "training_images": int(len(split.x_train)),
        "validation_images": int(len(split.x_validation)),
        "training_samples": int(split.training_sample_count),
        "validation_samples": int(split.validation_sample_count),
        "feature_extractor": "EfficientNetB0(include_top=False, pooling='avg')",
        "feature_count": int(train_features.shape[1]),
    }
    runs = {
        "random_forest": _fit_and_evaluate(
            build_random_forest_regressor(random_state=random_state, n_estimators=n_estimators),
            "random_forest_efficientnetb0",
            train_features,
            validation_features,
            split,
            output_root=output_root,
            dataset_summary=summary,
        ),
        "knn": _fit_and_evaluate(
            build_knn_regressor(n_neighbors=n_neighbors),
            "knn_efficientnetb0",
            train_features,
            validation_features,
            split,
            output_root=output_root,
            dataset_summary=summary,
        ),
    }
    _save_available_model_comparison(runs, output_root=output_root)
    return runs


def _read_metrics(path: Path) -> dict[str, Any] | None:
    """Read a prior evaluation metrics artifact when it exists and is valid."""
    if not path.is_file():
        return None
    with path.open(encoding="utf-8") as file:
        metrics = json.load(file)
    return metrics if all(metric in metrics for metric in ("mae", "rmse", "mse")) else None


def _save_available_model_comparison(
    runs: dict[str, ClassicalModelRun],
    *,
    output_root: str | Path,
) -> None:
    """Create the four-model chart once existing CNN metrics are available.

    Existing workflow directory names are recognized without changing those
    workflows.  Missing historical evaluations are logged rather than treated
    as an error, so classical training remains independently usable.
    """
    root = Path(output_root)
    candidates = {
        "Custom CNN": root / "custom_cnn" / "metrics.json",
        "EfficientNetB0": root / "efficientnetb0_stage2" / "metrics.json",
    }
    metrics = {name: result for name, path in candidates.items() if (result := _read_metrics(path))}
    metrics["Random Forest"] = runs["random_forest"].evaluation.metrics
    metrics["KNN"] = runs["knn"].evaluation.metrics
    if len(metrics) == 4:
        chart_path = save_model_comparison_chart(metrics, root / "model_comparison.png")
        LOGGER.info("Saved four-model comparison chart: %s", chart_path)
    else:
        LOGGER.warning("Comparison chart deferred; existing CNN metrics were not found in %s.", root)
