"""Robust, sample-level submission generation for soil grain-size regression."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import logging
from pathlib import Path
import re
import unicodedata
import warnings

import numpy as np
import pandas as pd
import tensorflow as tf

from app.postprocessing import (
    PostprocessingReport,
    postprocess_predictions,
    save_postprocessing_report,
)
from app.config import DEFAULT_CONFIG
from app.preprocessing import preprocess_images


LOGGER = logging.getLogger(__name__)


_IPHONE_PREFIX = re.compile(r"^iphone[\s_-]*\d+[\s_-]+", flags=re.IGNORECASE)
_PHOTO_NUMBER_SUFFIX = re.compile(r"\s*\(\d+\)\s*$")
_IMAGE_SUFFIX = re.compile(r"\.(?:jpe?g|png|bmp|tiff?|webp)$", flags=re.IGNORECASE)


@dataclass(frozen=True)
class PredictionResult:
    """Submission DataFrame and accounting details from a prediction run."""

    submission: pd.DataFrame
    output_path: Path
    sample_group_count: int
    processed_image_count: int
    prediction_count: int
    postprocessing_report: PostprocessingReport


def normalize_sample_id(value: str | Path) -> str:
    """Normalize a sample ID or test filename stem into a stable match key.

    The function removes known iPhone prefixes and optional final photo numbers,
    transliterates German characters (for example ``Münster`` to ``Muenster``),
    removes other Unicode accents, and standardizes whitespace/commas to single
    underscores. It deliberately retains hyphens because they are meaningful in
    project sample IDs such as ``BS6-3``.
    """
    if isinstance(value, Path):
        text = value.stem
    else:
        # Do not use Path.stem for template IDs: particle-size-style IDs can
        # legitimately contain a period. Strip only known image extensions.
        text = _IMAGE_SUFFIX.sub("", str(value))
    text = _IPHONE_PREFIX.sub("", text)
    text = _PHOTO_NUMBER_SUFFIX.sub("", text)
    text = text.translate(str.maketrans({
        chr(0x00E4): "ae", chr(0x00C4): "Ae", chr(0x00F6): "oe",
        chr(0x00D6): "Oe", chr(0x00FC): "ue", chr(0x00DC): "Ue",
        chr(0x00DF): "ss",
    }))
    text = text.translate(str.maketrans({"ä": "ae", "Ä": "Ae", "ö": "oe", "Ö": "Oe", "ü": "ue", "Ü": "Ue", "ß": "ss"}))
    text = text.translate(str.maketrans({"ä": "ae", "Ä": "Ae", "ö": "oe", "Ö": "Oe", "ü": "ue", "Ü": "Ue", "ß": "ss"}))
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[\s,]+", "_", text.strip())
    text = re.sub(r"_+", "_", text)
    return text.casefold()


def extract_sample_id(filename: str | Path) -> str:
    """Extract the normalized sample ID represented by one test filename."""
    sample_id = normalize_sample_id(filename)
    if not sample_id:
        raise ValueError(f"Could not extract a sample ID from filename: {filename!s}")
    return sample_id


def discover_test_image_groups(test_directory: str | Path) -> dict[str, list[Path]]:
    """Group regular test-image files by their normalized soil sample key."""
    test_path = Path(test_directory)
    if not test_path.is_dir():
        raise FileNotFoundError(f"Test-image directory not found: {test_path}")

    groups: dict[str, list[Path]] = defaultdict(list)
    for image_path in sorted(path for path in test_path.iterdir() if path.is_file()):
        if not _IMAGE_SUFFIX.search(image_path.name):
            warnings.warn(f"Ignoring non-image test file: {image_path.name}", RuntimeWarning, stacklevel=2)
            continue
        groups[extract_sample_id(image_path)].append(image_path)
    if not groups:
        raise ValueError(f"No image files found in {test_path}.")
    return dict(groups)


def _submission_key_lookup(submission: pd.DataFrame) -> dict[str, str]:
    """Map normalized template keys to their original submission sample IDs."""
    keys = {normalize_sample_id(sample_id): sample_id for sample_id in submission["sample_id"]}
    if len(keys) != len(submission):
        raise ValueError("Submission template contains sample IDs that collide after normalization.")
    return keys


def generate_submission(
    model: tf.keras.Model,
    test_directory: str | Path,
    submission_template_path: str | Path,
    output_path: str | Path = DEFAULT_CONFIG.prediction_output_dir / "submission.csv",
    *,
    batch_size: int = DEFAULT_CONFIG.batch_size,
) -> PredictionResult:
    """Generate a validated, one-row-per-sample submission CSV.

    All test photos for a sample are preprocessed through the shared Pillow
    pipeline, predicted independently, and averaged. Template row order is
    retained exactly, but assignments are made by normalized ``sample_id`` and
    never by filesystem order.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be positive.")

    template_path = Path(submission_template_path)
    if not template_path.is_file():
        raise FileNotFoundError(f"Submission template not found: {template_path}")
    template = pd.read_csv(template_path)
    if "sample_id" not in template.columns or len(template.columns) < 2:
        raise ValueError("Submission template must contain sample_id and target columns.")
    if template["sample_id"].isna().any() or template["sample_id"].duplicated().any():
        raise ValueError("Submission template contains missing or duplicate sample IDs.")

    target_columns = list(template.columns[1:])
    template_lookup = _submission_key_lookup(template)
    image_groups = discover_test_image_groups(test_directory)
    unmatched_keys = sorted(set(image_groups).difference(template_lookup))
    if unmatched_keys:
        warnings.warn(
            "Test-image groups without a matching submission sample ID: "
            + ", ".join(unmatched_keys),
            RuntimeWarning,
            stacklevel=2,
        )

    # Keep paths and normalized group keys aligned after safe preprocessing.
    all_paths = [path for paths in image_groups.values() for path in paths]
    images, valid_paths = preprocess_images(all_paths, on_error="skip")
    valid_keys = [extract_sample_id(path) for path in valid_paths]
    if not len(images):
        raise ValueError("No readable test images were available for prediction.")

    image_predictions = np.asarray(model.predict(images, batch_size=batch_size, verbose=0), dtype=np.float32)
    if image_predictions.shape != (len(images), len(target_columns)):
        raise ValueError(
            "Model prediction shape must be "
            f"({len(images)}, {len(target_columns)}), received {image_predictions.shape}."
        )

    grouped_predictions: dict[str, list[np.ndarray]] = defaultdict(list)
    for sample_key, prediction in zip(valid_keys, image_predictions):
        grouped_predictions[sample_key].append(prediction)
    averaged_predictions = {
        sample_key: np.mean(predictions, axis=0)
        for sample_key, predictions in grouped_predictions.items()
    }

    missing_keys = [key for key in template_lookup if key not in averaged_predictions]
    if missing_keys:
        missing_ids = [template_lookup[key] for key in missing_keys]
        warnings.warn(
            "Submission samples with no valid image predictions: " + ", ".join(missing_ids),
            RuntimeWarning,
            stacklevel=2,
        )
        raise ValueError("Cannot create a complete submission while sample predictions are missing.")

    # Apply physical constraints only to final inference vectors.  Training and
    # evaluation continue to use raw model outputs, preserving their metrics.
    ordered_keys = [normalize_sample_id(sample_id) for sample_id in template["sample_id"]]
    ordered_predictions = np.vstack([averaged_predictions[key] for key in ordered_keys])
    corrected_predictions, postprocessing_report = postprocess_predictions(ordered_predictions)
    averaged_predictions = dict(zip(ordered_keys, corrected_predictions))

    submission = template.copy()
    for row_index, sample_id in enumerate(submission["sample_id"]):
        submission.loc[row_index, target_columns] = averaged_predictions[normalize_sample_id(sample_id)]

    # Preserve the template schema and IDs exactly; these checks prevent silent misalignment.
    if list(submission.columns) != list(template.columns):
        raise RuntimeError("Output column order differs from the submission template.")
    if not submission["sample_id"].equals(template["sample_id"]):
        raise RuntimeError("Output sample IDs differ from the submission template.")

    final_output_path = Path(output_path)
    final_output_path.parent.mkdir(parents=True, exist_ok=True)
    submission.to_csv(final_output_path, index=False)
    report_path = save_postprocessing_report(
        postprocessing_report,
        final_output_path.parent / "postprocessing_report.json",
    )

    LOGGER.info("Discovered sample groups: %d", len(image_groups))
    LOGGER.info("Images processed: %d", len(valid_paths))
    LOGGER.info("Image predictions generated: %d", len(image_predictions))
    LOGGER.info("Prediction vectors corrected: %d", postprocessing_report.corrected_vector_count)
    LOGGER.info(
        "Prediction range: "
        f"before [{postprocessing_report.minimum_before:.6g}, {postprocessing_report.maximum_before:.6g}], "
        f"after [{postprocessing_report.minimum_after:.6g}, {postprocessing_report.maximum_after:.6g}]"
    )
    LOGGER.info("Submission rows generated: %d", len(submission))
    LOGGER.info("Submission sample IDs and column order: verified")
    LOGGER.info("Submission saved to: %s", final_output_path)
    LOGGER.info("Post-processing report saved to: %s", report_path)
    return PredictionResult(
        submission=submission,
        output_path=final_output_path,
        sample_group_count=len(image_groups),
        processed_image_count=len(valid_paths),
        prediction_count=len(image_predictions),
        postprocessing_report=postprocessing_report,
    )
