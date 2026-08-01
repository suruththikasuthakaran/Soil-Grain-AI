"""Reproducible, callback-driven training utilities for Keras regression models."""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
import random
import time
from typing import Any

import numpy as np
import tensorflow as tf
from tensorflow.keras.callbacks import (
    CSVLogger,
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
    TensorBoard,
)

from app.config import DEFAULT_CONFIG
from app.model_persistence import save_keras_model


LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class TrainingArtifacts:
    """Filesystem locations associated with one named training run."""

    run_directory: Path
    best_model_path: Path
    history_csv_path: Path
    history_json_path: Path
    tensorboard_log_directory: Path


@dataclass
class TrainingResult:
    """The Keras history together with the artifacts produced by a training run."""

    history: tf.keras.callbacks.History
    artifacts: TrainingArtifacts
    callbacks: list[tf.keras.callbacks.Callback]
    training_time_seconds: float


def set_random_seed(seed: int = 42) -> int:
    """Seed Python, NumPy, and TensorFlow for reproducible experiments."""
    if not isinstance(seed, int):
        raise TypeError("seed must be an integer.")
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)
    LOGGER.info("Random seed: %d", seed)
    return seed


def create_training_artifacts(
    run_name: str,
    output_root: str | Path = DEFAULT_CONFIG.training_output_dir,
) -> TrainingArtifacts:
    """Create and return a consistent output layout for one training run."""
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a non-empty directory name.")

    run_directory = Path(output_root) / run_name
    tensorboard_log_directory = run_directory / "tensorboard"
    run_directory.mkdir(parents=True, exist_ok=True)
    tensorboard_log_directory.mkdir(parents=True, exist_ok=True)
    return TrainingArtifacts(
        run_directory=run_directory,
        best_model_path=run_directory / "best_model.keras",
        history_csv_path=run_directory / "history.csv",
        history_json_path=run_directory / "history.json",
        tensorboard_log_directory=tensorboard_log_directory,
    )


def build_training_callbacks(
    artifacts: TrainingArtifacts,
    *,
    monitor: str = "val_loss",
    early_stopping_patience: int = 10,
    learning_rate_patience: int = 4,
    learning_rate_factor: float = 0.5,
    min_learning_rate: float = 1e-7,
) -> list[tf.keras.callbacks.Callback]:
    """Build common callbacks for stable, observable regression training."""
    if early_stopping_patience < 1 or learning_rate_patience < 1:
        raise ValueError("Callback patience values must be at least 1.")
    if not 0 < learning_rate_factor < 1:
        raise ValueError("learning_rate_factor must be between 0 and 1.")
    if min_learning_rate <= 0:
        raise ValueError("min_learning_rate must be positive.")

    return [
        EarlyStopping(
            monitor=monitor,
            mode="min",
            patience=early_stopping_patience,
            restore_best_weights=True,
            verbose=1,
        ),
        ReduceLROnPlateau(
            monitor=monitor,
            mode="min",
            factor=learning_rate_factor,
            patience=learning_rate_patience,
            min_lr=min_learning_rate,
            verbose=1,
        ),
        ModelCheckpoint(
            filepath=str(artifacts.best_model_path),
            monitor=monitor,
            mode="min",
            save_best_only=True,
            save_weights_only=False,
            verbose=1,
        ),
        CSVLogger(str(artifacts.history_csv_path), append=False),
        TensorBoard(log_dir=str(artifacts.tensorboard_log_directory), update_freq="epoch"),
    ]


def print_active_callbacks(callbacks: list[tf.keras.callbacks.Callback]) -> None:
    """Print callback class names for an experiment audit trail."""
    LOGGER.info("Active callbacks:")
    for callback in callbacks:
        LOGGER.info("- %s", callback.__class__.__name__)


def _save_history(history: tf.keras.callbacks.History, history_path: Path) -> None:
    """Persist complete epoch metrics in a portable JSON representation."""
    serializable_history = {
        metric: [float(value) for value in values]
        for metric, values in history.history.items()
    }
    with history_path.open("w", encoding="utf-8") as file:
        json.dump(serializable_history, file, indent=2)


def train_regression_model(
    model: tf.keras.Model,
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_validation: np.ndarray,
    y_validation: np.ndarray,
    *,
    run_name: str,
    epochs: int,
    batch_size: int,
    seed: int = DEFAULT_CONFIG.random_seed,
    output_root: str | Path = DEFAULT_CONFIG.training_output_dir,
    callback_options: dict[str, Any] | None = None,
) -> TrainingResult:
    """Train any compiled project regression model with standard safeguards.

    Augmentation layers integrated into the model are active for ``x_train`` in
    ``fit`` and inactive for the supplied ``validation_data``. The best model is
    checkpointed by validation loss; no final-epoch model is written.
    """
    if epochs < 1 or batch_size < 1:
        raise ValueError("epochs and batch_size must both be positive.")
    if len(x_train) != len(y_train) or len(x_validation) != len(y_validation):
        raise ValueError("Each feature array must have the same length as its labels.")

    set_random_seed(seed)
    artifacts = create_training_artifacts(run_name, output_root)
    callbacks = build_training_callbacks(artifacts, **(callback_options or {}))
    print_active_callbacks(callbacks)

    started_at = time.perf_counter()
    history = model.fit(
        x_train,
        y_train,
        validation_data=(x_validation, y_validation),
        epochs=epochs,
        batch_size=batch_size,
        verbose=1,
        callbacks=callbacks,
    )
    training_time_seconds = time.perf_counter() - started_at
    _save_history(history, artifacts.history_json_path)
    persisted_model_path = save_keras_model(model, run_name)
    LOGGER.info("Best model checkpoint: %s", artifacts.best_model_path)
    LOGGER.info("Inference model saved: %s", persisted_model_path)
    LOGGER.info("Training history CSV: %s", artifacts.history_csv_path)
    LOGGER.info("Training history JSON: %s", artifacts.history_json_path)
    LOGGER.info("Training time: %.2f seconds", training_time_seconds)
    return TrainingResult(
        history=history,
        artifacts=artifacts,
        callbacks=callbacks,
        training_time_seconds=training_time_seconds,
    )
