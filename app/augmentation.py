"""Realistic, training-only image augmentation for soil photographs."""

from __future__ import annotations

import tensorflow as tf
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Layer, RandomBrightness, RandomContrast, RandomRotation, RandomTranslation, RandomZoom


@tf.keras.utils.register_keras_serializable(package="soil_grain")
class ClipToUnitInterval(Layer):
    """Keep augmented normalized image values in the expected ``[0, 1]`` range."""

    def call(self, inputs: tf.Tensor) -> tf.Tensor:
        """Clip only values introduced outside the valid normalized pixel range."""
        return tf.clip_by_value(inputs, 0.0, 1.0)


def build_training_augmentation(
    *,
    rotation_factor: float = 0.04,
    zoom_factor: float = 0.10,
    translation_factor: float = 0.08,
    brightness_factor: float = 0.10,
    contrast_factor: float = 0.10,
    name: str = "soil_training_augmentation",
) -> tf.keras.Sequential:
    """Create a configurable, realistic augmentation layer stack.

    The project preprocessor supplies RGB float32 values in ``[0, 1]``. Keras
    random layers automatically apply transformations only when their parent
    model is called with ``training=True``. Therefore this same model-integrated
    layer is inactive during validation, evaluation, and prediction.

    Args:
        rotation_factor: Maximum fraction of a full turn (0.04 is ±14.4 degrees).
        zoom_factor: Maximum proportional in/out zoom.
        translation_factor: Maximum proportional horizontal and vertical shift.
        brightness_factor: Maximum additive brightness change in the [0, 1] range.
        contrast_factor: Maximum contrast adjustment.
        name: Keras layer name.
    """
    factors = {
        "rotation_factor": rotation_factor,
        "zoom_factor": zoom_factor,
        "translation_factor": translation_factor,
        "brightness_factor": brightness_factor,
        "contrast_factor": contrast_factor,
    }
    if any(not 0 <= value < 1 for value in factors.values()):
        raise ValueError("All augmentation factors must be in the range [0, 1).")

    return Sequential(
        [
            # Reflective fill avoids artificial black borders around soil texture.
            RandomRotation(rotation_factor, fill_mode="reflect", name="random_rotation"),
            RandomZoom(zoom_factor, zoom_factor, fill_mode="reflect", name="random_zoom"),
            RandomTranslation(
                translation_factor,
                translation_factor,
                fill_mode="reflect",
                name="random_translation",
            ),
            # Explicit value_range matches the project's normalized [0, 1] input.
            RandomBrightness(
                brightness_factor,
                value_range=(0.0, 1.0),
                name="random_brightness",
            ),
            RandomContrast(contrast_factor, name="random_contrast"),
            ClipToUnitInterval(name="clip_to_unit_interval"),
        ],
        name=name,
    )
