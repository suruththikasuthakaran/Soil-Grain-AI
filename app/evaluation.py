"""Regression evaluation, reporting, and visualisation utilities."""

from __future__ import annotations

from dataclasses import dataclass
import csv
import json
import logging
from pathlib import Path
from typing import Any, Mapping

import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf

from app.config import DEFAULT_CONFIG

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class EvaluationResult:
    """Metrics, predictions, and output locations from one evaluation run."""

    metrics: dict[str, Any]
    predictions: np.ndarray
    output_directory: Path


def _parameter_count(weights: list[tf.Variable]) -> int:
    """Return the total number of scalar parameters in a Keras weight list."""
    return int(sum(tf.keras.backend.count_params(weight) for weight in weights))


def _history_values(history: tf.keras.callbacks.History | Mapping[str, list[float]] | None) -> dict[str, list[float]]:
    """Normalize Keras History and dictionary inputs into a plain mapping."""
    if history is None:
        return {}
    values = history.history if isinstance(history, tf.keras.callbacks.History) else history
    return {name: [float(value) for value in metric_values] for name, metric_values in values.items()}


def _regression_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float | None]:
    """Compute aggregate multi-output regression metrics across all targets."""
    errors = predicted - actual
    mse = float(np.mean(np.square(errors)))
    mae = float(np.mean(np.abs(errors)))
    variance = float(np.sum(np.square(actual - np.mean(actual))))
    # R² is mathematically undefined for a constant validation target.
    r2 = float(1.0 - np.sum(np.square(errors)) / variance) if variance else None
    return {"mse": mse, "rmse": float(np.sqrt(mse)), "mae": mae, "r2": r2}


def _save_training_curves(history: dict[str, list[float]], output_directory: Path) -> None:
    """Save loss and MAE curves when history was supplied by training."""
    epochs = range(1, len(history.get("loss", [])) + 1)
    if history.get("loss"):
        figure, axis = plt.subplots(figsize=(9, 5))
        axis.plot(epochs, history["loss"], label="Training loss")
        if history.get("val_loss"):
            axis.plot(epochs, history["val_loss"], label="Validation loss")
        axis.set(title="Training and Validation Loss", xlabel="Epoch", ylabel="MSE")
        axis.legend()
        figure.tight_layout()
        figure.savefig(output_directory / "loss_curve.png", dpi=150)
        plt.close(figure)

    if history.get("mae"):
        figure, axis = plt.subplots(figsize=(9, 5))
        axis.plot(epochs, history["mae"], label="Training MAE")
        if history.get("val_mae"):
            axis.plot(epochs, history["val_mae"], label="Validation MAE")
        axis.set(title="Training and Validation MAE", xlabel="Epoch", ylabel="MAE")
        axis.legend()
        figure.tight_layout()
        figure.savefig(output_directory / "mae_curve.png", dpi=150)
        plt.close(figure)


def _save_prediction_plots(actual: np.ndarray, predicted: np.ndarray, output_directory: Path) -> None:
    """Save calibration, residual, and residual-distribution figures."""
    actual_values = actual.ravel()
    predicted_values = predicted.ravel()
    residuals = predicted_values - actual_values
    lower = float(min(actual_values.min(), predicted_values.min()))
    upper = float(max(actual_values.max(), predicted_values.max()))

    figure, axis = plt.subplots(figsize=(6, 6))
    axis.scatter(actual_values, predicted_values, alpha=0.65, edgecolors="none")
    axis.plot([lower, upper], [lower, upper], "r--", label="Ideal prediction")
    axis.set(title="Predicted vs Actual", xlabel="Actual value", ylabel="Predicted value")
    axis.legend()
    figure.tight_layout()
    figure.savefig(output_directory / "predicted_vs_actual.png", dpi=150)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(8, 5))
    axis.scatter(predicted_values, residuals, alpha=0.65, edgecolors="none")
    axis.axhline(0.0, color="red", linestyle="--")
    axis.set(title="Residual Error Plot", xlabel="Predicted value", ylabel="Prediction − Actual")
    figure.tight_layout()
    figure.savefig(output_directory / "residual_error_plot.png", dpi=150)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(8, 5))
    axis.hist(residuals, bins="auto", edgecolor="white")
    axis.axvline(0.0, color="red", linestyle="--")
    axis.set(title="Residual Error Distribution", xlabel="Prediction − Actual", ylabel="Count")
    figure.tight_layout()
    figure.savefig(output_directory / "error_distribution_histogram.png", dpi=150)
    plt.close(figure)


def _write_json(path: Path, value: Mapping[str, Any]) -> None:
    """Write a readable JSON artifact with only standard JSON values."""
    with path.open("w", encoding="utf-8") as file:
        json.dump(value, file, indent=2, allow_nan=False)


def evaluate_regression_predictions(
    actual: np.ndarray,
    predictions: np.ndarray,
    *,
    run_name: str,
    model_name: str,
    training_time_seconds: float | None = None,
    dataset_summary: Mapping[str, Any] | None = None,
    output_root: str | Path = DEFAULT_CONFIG.evaluation_output_dir,
) -> EvaluationResult:
    """Evaluate externally generated predictions using the standard artifacts.

    This adapter keeps scikit-learn models in the same evaluation structure as
    Keras models without requiring them to expose TensorFlow weights or a
    ``predict(..., verbose=0)`` signature.
    """
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a non-empty directory name.")
    actual_array = np.asarray(actual, dtype=np.float32)
    prediction_array = np.asarray(predictions, dtype=np.float32)
    if actual_array.ndim != 2 or len(actual_array) == 0 or actual_array.shape != prediction_array.shape:
        raise ValueError("actual and predictions must be matching non-empty two-dimensional arrays.")

    output_directory = Path(output_root) / run_name
    output_directory.mkdir(parents=True, exist_ok=True)
    metrics: dict[str, Any] = _regression_metrics(actual_array, prediction_array)
    metrics.update(
        {
            "model_name": model_name,
            "best_epoch": None,
            "training_time_seconds": training_time_seconds,
            "trainable_parameters": None,
            "non_trainable_parameters": None,
            "validation_images": int(len(actual_array)),
            "target_count": int(actual_array.shape[-1]),
        }
    )
    summary = dict(dataset_summary or {})
    summary.setdefault("validation_images", int(len(actual_array)))
    summary.setdefault("target_count", int(actual_array.shape[-1]))
    _save_prediction_plots(actual_array, prediction_array, output_directory)
    _write_json(output_directory / "metrics.json", metrics)
    _write_json(output_directory / "evaluation_report.json", {"metrics": metrics, "dataset_summary": summary})
    with (output_directory / "metrics.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["metric", "value"])
        writer.writerows(metrics.items())
    LOGGER.info("Evaluation outputs: %s", output_directory)
    return EvaluationResult(metrics=metrics, predictions=prediction_array, output_directory=output_directory)


def save_model_comparison_chart(
    model_metrics: Mapping[str, Mapping[str, Any]],
    output_path: str | Path = DEFAULT_CONFIG.evaluation_output_dir / "model_comparison.png",
) -> Path:
    """Save a MAE/RMSE/MSE comparison chart for project model evaluations.

    Pass metric mappings from the existing Custom CNN/EfficientNetB0 evaluation
    results together with the new Random Forest and KNN result metrics.
    """
    required_metrics = ("mae", "rmse", "mse")
    if not model_metrics:
        raise ValueError("model_metrics must not be empty.")
    names = list(model_metrics)
    values = np.asarray([[float(model_metrics[name][metric]) for metric in required_metrics] for name in names])
    positions = np.arange(len(names))
    width = 0.24
    figure, axis = plt.subplots(figsize=(max(9, len(names) * 2.25), 5.5))
    for index, metric in enumerate(required_metrics):
        axis.bar(positions + (index - 1) * width, values[:, index], width, label=metric.upper())
    axis.set_xticks(positions, names, rotation=12, ha="right")
    axis.set_ylabel("Error")
    axis.set_title("Soil Grain Regression Model Comparison")
    axis.legend()
    figure.tight_layout()
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(destination, dpi=150)
    plt.close(figure)
    return destination


def evaluate_regression_model(
    model: tf.keras.Model,
    x_validation: np.ndarray,
    y_validation: np.ndarray,
    *,
    run_name: str,
    history: tf.keras.callbacks.History | Mapping[str, list[float]] | None = None,
    training_time_seconds: float | None = None,
    dataset_summary: Mapping[str, Any] | None = None,
    output_root: str | Path = DEFAULT_CONFIG.evaluation_output_dir,
) -> EvaluationResult:
    """Evaluate any project regression model and save metrics, plots, and report.

    Model prediction is executed with Keras inference semantics, so model-integrated
    augmentation remains disabled. Metrics aggregate all validation samples and
    all 11 continuous grain-size targets.
    """
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a non-empty directory name.")
    if len(x_validation) != len(y_validation) or len(x_validation) == 0:
        raise ValueError("Validation features and labels must be non-empty and aligned.")

    output_directory = Path(output_root) / run_name
    output_directory.mkdir(parents=True, exist_ok=True)
    predictions = np.asarray(model.predict(x_validation, verbose=0), dtype=np.float32)
    actual = np.asarray(y_validation, dtype=np.float32)
    if predictions.shape != actual.shape:
        raise ValueError(
            f"Prediction shape {predictions.shape} does not match label shape {actual.shape}."
        )

    history_data = _history_values(history)
    monitor_values = history_data.get("val_loss") or history_data.get("loss") or []
    best_epoch = int(np.argmin(monitor_values) + 1) if monitor_values else None
    metrics: dict[str, Any] = _regression_metrics(actual, predictions)
    metrics.update(
        {
            "model_name": model.name,
            "best_epoch": best_epoch,
            "training_time_seconds": training_time_seconds,
            "trainable_parameters": _parameter_count(model.trainable_weights),
            "non_trainable_parameters": _parameter_count(model.non_trainable_weights),
            "validation_images": int(len(actual)),
            "target_count": int(actual.shape[-1]),
        }
    )
    summary = dict(dataset_summary or {})
    summary.setdefault("validation_images", int(len(actual)))
    summary.setdefault("target_count", int(actual.shape[-1]))
    report = {"metrics": metrics, "dataset_summary": summary}

    _save_training_curves(history_data, output_directory)
    _save_prediction_plots(actual, predictions, output_directory)
    _write_json(output_directory / "metrics.json", metrics)
    _write_json(output_directory / "evaluation_report.json", report)
    with (output_directory / "metrics.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["metric", "value"])
        writer.writerows(metrics.items())

    r2_text = f"R²={metrics['r2']:.4f}" if metrics["r2"] is not None else "R²=undefined"
    LOGGER.info(
        f"Evaluation — {model.name}: "
        f"MSE={metrics['mse']:.4f}, RMSE={metrics['rmse']:.4f}, "
        f"MAE={metrics['mae']:.4f}, {r2_text}, best_epoch={best_epoch}"
    )
    LOGGER.info("Evaluation outputs: %s", output_directory)
    return EvaluationResult(metrics=metrics, predictions=predictions, output_directory=output_directory)
