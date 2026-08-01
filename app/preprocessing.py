"""Shared, safe image preprocessing for Soil-Grain-AI models.

The functions in this module deliberately handle only image preparation.  They
do not infer labels, select data splits, or make model predictions, so the same
implementation can be used by both training and inference code.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Literal, Union
import warnings

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import DEFAULT_CONFIG


# Kept as a named constant so every caller uses the CNN's expected image size.
IMAGE_SIZE: tuple[int, int] = DEFAULT_CONFIG.image_size
PathLike = Union[str, Path]
ErrorPolicy = Literal["raise", "skip"]


class ImagePreprocessingError(RuntimeError):
    """Raised when an image cannot be safely decoded and prepared."""


def _validate_image_size(image_size: tuple[int, int]) -> None:
    """Reject invalid sizes early, before Pillow attempts a resize."""
    if len(image_size) != 2 or any(not isinstance(value, int) or value <= 0 for value in image_size):
        raise ValueError("image_size must contain two positive integers, e.g. (224, 224).")


def preprocess_image(path: PathLike, image_size: tuple[int, int] = IMAGE_SIZE) -> np.ndarray:
    """Load one image and return a normalized ``float32`` model input.

    Args:
        path: Image file to decode.
        image_size: Target ``(width, height)``. Defaults to the CNN input size.

    Returns:
        A NumPy array with shape ``(height, width, 3)``, RGB channels, dtype
        ``float32``, and values in the inclusive range ``[0.0, 1.0]``.

    Raises:
        ImagePreprocessingError: If the file is absent, invalid, or unreadable.
        ValueError: If ``image_size`` is invalid.
    """
    _validate_image_size(image_size)
    image_path = Path(path)

    try:
        # EXIF transpose makes phone photos display consistently before resize.
        # ``load`` forces decoding while the file handle is still open.
        with Image.open(image_path) as source:
            source.load()
            rgb_image = ImageOps.exif_transpose(source).convert("RGB")
            resized_image = rgb_image.resize(image_size, Image.Resampling.LANCZOS)
            pixels = np.asarray(resized_image, dtype=np.float32)
    except (FileNotFoundError, UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImagePreprocessingError(
            f"Could not read image '{image_path}': {exc}"
        ) from exc

    # Explicit float32 normalization is TensorFlow/Keras-friendly and avoids
    # mixed float64 arrays when batches are assembled.
    return pixels / 255.0


def preprocess_images(
    paths: Iterable[PathLike],
    image_size: tuple[int, int] = IMAGE_SIZE,
    *,
    on_error: ErrorPolicy = "raise",
) -> tuple[np.ndarray, list[Path]]:
    """Preprocess a collection of images with one consistent pipeline.

    Args:
        paths: Image paths in the desired output order.
        image_size: Target ``(width, height)`` for each image.
        on_error: ``"raise"`` stops at the first invalid image. ``"skip"``
            emits a warning and excludes that image from the returned batch.

    Returns:
        ``(images, valid_paths)`` where ``images`` has shape
        ``(N, height, width, 3)`` and ``valid_paths`` is aligned with its first
        dimension.  Returning paths prevents labels or sample IDs becoming
        misaligned when ``on_error="skip"`` is used.
    """
    if on_error not in {"raise", "skip"}:
        raise ValueError("on_error must be either 'raise' or 'skip'.")
    _validate_image_size(image_size)

    processed_images: list[np.ndarray] = []
    valid_paths: list[Path] = []

    for path in paths:
        image_path = Path(path)
        try:
            processed_images.append(preprocess_image(image_path, image_size))
            valid_paths.append(image_path)
        except ImagePreprocessingError as exc:
            if on_error == "raise":
                raise
            warnings.warn(str(exc), RuntimeWarning, stacklevel=2)

    if not processed_images:
        # Preserve the model-ready rank even if every input was skipped.
        width, height = image_size
        return np.empty((0, height, width, 3), dtype=np.float32), valid_paths

    return np.stack(processed_images, axis=0), valid_paths
