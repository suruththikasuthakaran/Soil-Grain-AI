"""Atomic persistence helpers for trained Soil Grain AI inference artifacts."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import joblib
import tensorflow as tf


MODEL_OUTPUT_DIRECTORY = Path("outputs/models")


def _destination(run_name: str, suffix: str) -> Path:
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a non-empty filename-safe name.")
    MODEL_OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    return MODEL_OUTPUT_DIRECTORY / f"{run_name}{suffix}"


def save_keras_model(model: tf.keras.Model, run_name: str) -> Path:
    """Atomically save a fully trained Keras model in native ``.keras`` format."""
    destination = _destination(run_name, ".keras")
    temporary = destination.with_name(f".{destination.stem}.tmp.keras")
    try:
        model.save(temporary)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


def save_sklearn_model(estimator: Any, run_name: str) -> Path:
    """Atomically save a fitted scikit-learn estimator using joblib."""
    destination = _destination(run_name, ".pkl")
    temporary = destination.with_name(f".{destination.stem}.tmp.pkl")
    try:
        joblib.dump(estimator, temporary)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination
