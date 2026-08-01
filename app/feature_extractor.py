"""EfficientNetB0 feature extraction with safe on-disk caching.

This module is intentionally independent from the trained EfficientNet
regression model.  It uses the ImageNet backbone only to create fixed visual
feature vectors for classical scikit-learn estimators.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.layers import Input, Rescaling

from app.config import DEFAULT_CONFIG


LOGGER = logging.getLogger(__name__)


def build_efficientnetb0_feature_extractor(
    input_shape: tuple[int, int, int] = (224, 224, 3),
    *,
    weights: str | None = "imagenet",
) -> tf.keras.Model:
    """Build a frozen EfficientNetB0 average-pooling feature extractor.

    Shared preprocessing produces pixels in ``[0, 1]``.  The ImageNet
    application expects ``[0, 255]``, so the adapter preserves compatibility
    with the project's existing image loader.  If ImageNet weights cannot be
    retrieved (for example in offline environments), an equivalent randomly
    initialized extractor is created and the fallback is logged.
    """
    if input_shape != (224, 224, 3):
        raise ValueError("EfficientNetB0 requires input_shape=(224, 224, 3).")
    if weights not in {"imagenet", None}:
        raise ValueError("weights must be 'imagenet' or None.")

    inputs = Input(shape=input_shape, name="image")
    backbone_input = Rescaling(255.0, name="efficientnet_input_adapter")(inputs)
    try:
        backbone = EfficientNetB0(
            include_top=False,
            pooling="avg",
            weights=weights,
            input_shape=input_shape,
            name="efficientnetb0_feature_backbone",
        )
    except Exception as exc:  # TensorFlow raises differing download errors by environment.
        LOGGER.warning("ImageNet weights unavailable (%s); using weights=None.", exc)
        backbone = EfficientNetB0(
            include_top=False,
            pooling="avg",
            weights=None,
            input_shape=input_shape,
            name="efficientnetb0_feature_backbone",
        )
    backbone.trainable = False
    return tf.keras.Model(inputs, backbone(backbone_input, training=False), name="efficientnetb0_feature_extractor")


def _cache_signature(images: np.ndarray) -> str:
    """Create a lightweight identity guard for a feature-cache input batch."""
    contiguous = np.ascontiguousarray(images)
    digest = hashlib.sha256()
    digest.update(str(contiguous.shape).encode("utf-8"))
    digest.update(str(contiguous.dtype).encode("utf-8"))
    # A full byte hash makes reusing stale features impossible while keeping
    # cache semantics deterministic for the relatively small project dataset.
    digest.update(contiguous.tobytes())
    return digest.hexdigest()


def extract_efficientnet_features(
    images: np.ndarray,
    *,
    extractor: tf.keras.Model | None = None,
    batch_size: int = DEFAULT_CONFIG.batch_size,
) -> np.ndarray:
    """Convert normalized RGB images to float32 EfficientNet feature vectors."""
    array = np.asarray(images, dtype=np.float32)
    if array.ndim != 4 or array.shape[1:] != (224, 224, 3) or len(array) == 0:
        raise ValueError("images must have non-empty shape (N, 224, 224, 3).")
    if batch_size < 1:
        raise ValueError("batch_size must be positive.")

    model = extractor or build_efficientnetb0_feature_extractor()
    features = np.asarray(model.predict(array, batch_size=batch_size, verbose=0), dtype=np.float32)
    if features.ndim != 2 or len(features) != len(array):
        raise RuntimeError(f"Unexpected EfficientNet feature shape: {features.shape}.")
    return features


def extract_efficientnet_features_cached(
    images: np.ndarray,
    cache_path: str | Path,
    *,
    batch_size: int = DEFAULT_CONFIG.batch_size,
    extractor: tf.keras.Model | None = None,
) -> np.ndarray:
    """Load matching cached features or extract and atomically persist them."""
    array = np.asarray(images, dtype=np.float32)
    signature = _cache_signature(array)
    path = Path(cache_path)
    if path.is_file():
        with np.load(path, allow_pickle=False) as cached:
            cached_signature = str(cached["signature"])
            features = np.asarray(cached["features"], dtype=np.float32)
        if cached_signature == signature and features.shape[0] == array.shape[0]:
            LOGGER.info("Loaded cached EfficientNet features: %s", path)
            return features
        LOGGER.info("Feature cache does not match current input; rebuilding: %s", path)

    features = extract_efficientnet_features(array, extractor=extractor, batch_size=batch_size)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, features=features, signature=np.asarray(signature))
    LOGGER.info("Saved EfficientNet features: %s", path)
    return features
