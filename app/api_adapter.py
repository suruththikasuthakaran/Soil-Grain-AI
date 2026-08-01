"""Inference adapter that loads persisted project artifacts for the Flask API."""

from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

from app.augmentation import ClipToUnitInterval
from app.config import DEFAULT_CONFIG
from app.feature_extractor import extract_efficientnet_features
from app.model_persistence import MODEL_OUTPUT_DIRECTORY
from app.postprocessing import postprocess_predictions
from app.preprocessing import preprocess_image


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SIEVE_SIZES = ["4.75 mm", "2.36 mm", "1.18 mm", "600 µm", "300 µm", "150 µm", "75 µm"]


class ModelUnavailableError(RuntimeError):
    """Raised when the configured trained artifact has not been persisted."""


def _selected_model_name() -> str:
    """Return the existing deployment selection; custom CNN is the safe default."""
    return os.environ.get("SOIL_GRAIN_INFERENCE_MODEL", "custom_cnn")


@lru_cache(maxsize=3)
def load_model(model_name: str):
    """Load and cache one model from the dedicated ``outputs/models`` directory."""
    artifact_directory = PROJECT_ROOT / MODEL_OUTPUT_DIRECTORY
    keras_path = artifact_directory / f"{model_name}.keras"
    sklearn_path = artifact_directory / f"{model_name}.pkl"
    if keras_path.is_file():
        return "keras", tf.keras.models.load_model(keras_path, compile=False), keras_path
    if sklearn_path.is_file():
        return "sklearn", joblib.load(sklearn_path), sklearn_path
    raise ModelUnavailableError(
        f"The selected inference artifact is missing: {keras_path.name} or {sklearn_path.name}. "
        f"Train the '{model_name}' model successfully first."
    )


def _target_labels(output_count: int) -> list[str]:
    """Use existing submission-column names when available, otherwise safe labels."""
    template_path = DEFAULT_CONFIG.prediction_output_dir / "submission.csv"
    if template_path.is_file():
        columns = list(pd.read_csv(template_path, nrows=0).columns[1:])
        if len(columns) == output_count:
            return columns
    if output_count == len(DEFAULT_SIEVE_SIZES):
        return DEFAULT_SIEVE_SIZES
    return [f"Sieve {index + 1}" for index in range(output_count)]


def predict_image(image_path: str | Path) -> dict[str, object]:
    """Run existing preprocessing, model inference, and post-processing for one image."""
    selected_name = _selected_model_name()
    model_type, model, model_path = load_model(selected_name)
    image = preprocess_image(image_path)
    model_input = np.expand_dims(image, axis=0)
    if model_type == "keras":
        raw_prediction = np.asarray(model.predict(model_input, verbose=0), dtype=np.float32)
        displayed_name = model.name
    else:
        features = extract_efficientnet_features(model_input)
        raw_prediction = np.asarray(model.predict(features), dtype=np.float32)
        displayed_name = selected_name
    if raw_prediction.ndim != 2 or raw_prediction.shape[0] != 1:
        raise RuntimeError(f"Model returned an unexpected prediction shape: {raw_prediction.shape}.")

    corrected_prediction, _ = postprocess_predictions(raw_prediction)
    values = corrected_prediction[0].tolist()
    labels = _target_labels(len(values))
    return {
        "grain_size_distribution": [
            {"sieve_size": label, "percentage": float(value)}
            for label, value in zip(labels, values)
        ],
        "model_name": displayed_name,
        "model_path": model_path.name,
    }
