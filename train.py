"""Production entry point for the existing Soil Grain AI training workflow."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from app.augmentation import build_training_augmentation
from app.config import configure_logging
from app.evaluation import evaluate_regression_model
from app.ml_models import train_efficientnet_classical_models
from app.models import (
    build_efficientnetb0_regression_model,
    build_soil_grain_regression_model,
    compile_regression_model,
    configure_efficientnetb0_fine_tuning,
    print_model_report,
)
from app.preprocessing import preprocess_images
from app.splitting import extract_sample_id, group_train_validation_split, print_split_summary
from app.training import train_regression_model


LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent
DATASET_DIRECTORY = PROJECT_ROOT / "dataset"
TRAINING_IMAGES_DIRECTORY = DATASET_DIRECTORY / "Training-All_Photos_without_H374"
LABELS_PATH = DATASET_DIRECTORY / "Training_labels_without_H374.csv"


def _dataset_summary(split) -> dict[str, int]:
    """Build the same evaluation summary used by the notebook."""
    return {
        "training_samples": split.training_sample_count,
        "validation_samples": split.validation_sample_count,
        "training_images": len(split.x_train),
        "validation_images": len(split.x_validation),
    }


def run_training() -> None:
    """Execute the notebook's training workflow with existing project utilities."""
    LOGGER.info("Stage 1/8: loading training labels from %s", LABELS_PATH)
    labels_frame = pd.read_csv(LABELS_PATH)
    if "sample_id" not in labels_frame:
        raise ValueError("Training labels must contain a sample_id column.")

    LOGGER.info("Stage 2/8: discovering and preprocessing soil images")
    image_paths = sorted(path for path in TRAINING_IMAGES_DIRECTORY.glob("*") if path.is_file())
    if not image_paths:
        raise FileNotFoundError(f"No training images found in {TRAINING_IMAGES_DIRECTORY}.")
    label_columns = labels_frame.columns.drop("sample_id")
    label_lookup = labels_frame.set_index("sample_id")[label_columns]
    sample_ids = np.asarray([extract_sample_id(path) for path in image_paths])
    images, valid_paths = preprocess_images(image_paths, on_error="raise")
    if valid_paths != image_paths:
        raise RuntimeError("Training images changed during preprocessing; labels cannot be aligned safely.")
    targets = label_lookup.loc[sample_ids].to_numpy(dtype=np.float32)
    if images.dtype != np.float32 or targets.dtype != np.float32:
        raise RuntimeError("Expected float32 images and labels from the shared training pipeline.")
    LOGGER.info("Prepared %d images across %d soil samples.", len(images), len(np.unique(sample_ids)))

    LOGGER.info("Stage 3/8: validating training augmentation and creating grouped split")
    augmentation_preview = build_training_augmentation()
    preview = augmentation_preview(images[:1], training=True).numpy()
    if preview.shape != (1, 224, 224, 3) or not 0.0 <= preview.min() <= preview.max() <= 1.0:
        raise RuntimeError("Training augmentation did not preserve the expected image contract.")
    split = group_train_validation_split(images, targets, sample_ids, validation_size=0.2, random_state=42)
    if set(split.train_sample_ids).intersection(split.validation_sample_ids):
        raise RuntimeError("Grouped split contains sample leakage.")
    print_split_summary(split)

    LOGGER.info("Stage 4/8: training Random Forest and KNN on cached EfficientNetB0 features")
    train_efficientnet_classical_models(
        split,
        cache_path=PROJECT_ROOT / "outputs" / "features" / "efficientnetb0_features.npz",
        output_root=PROJECT_ROOT / "outputs" / "evaluation",
    )

    LOGGER.info("Stage 5/8: building and training Custom CNN")
    custom_model = build_soil_grain_regression_model(
        input_shape=(224, 224, 3), output_units=11,
        augmentation=build_training_augmentation(name="custom_cnn_augmentation"),
    )
    custom_model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    print_model_report(custom_model)
    custom_training = train_regression_model(
        custom_model, split.x_train, split.y_train, split.x_validation, split.y_validation,
        run_name="custom_cnn", epochs=10, batch_size=8, seed=42,
    )
    evaluate_regression_model(
        custom_model, split.x_validation, split.y_validation,
        run_name="custom_cnn", history=custom_training.history,
        training_time_seconds=custom_training.training_time_seconds,
        dataset_summary=_dataset_summary(split),
    )

    LOGGER.info("Stage 6/8: building and training frozen EfficientNetB0 regression head")
    transfer_model = build_efficientnetb0_regression_model(
        input_shape=(224, 224, 3), output_units=11,
        augmentation=build_training_augmentation(name="efficientnet_augmentation"),
    )
    compile_regression_model(transfer_model, learning_rate=1e-3)
    print_model_report(transfer_model)
    train_regression_model(
        transfer_model, split.x_train, split.y_train, split.x_validation, split.y_validation,
        run_name="efficientnetb0_stage1", epochs=10, batch_size=8, seed=42,
    )

    LOGGER.info("Stage 7/8: fine-tuning upper EfficientNetB0 layers")
    configure_efficientnetb0_fine_tuning(transfer_model, unfreeze_from=200, learning_rate=1e-5)
    print_model_report(transfer_model)
    stage_2_training = train_regression_model(
        transfer_model, split.x_train, split.y_train, split.x_validation, split.y_validation,
        run_name="efficientnetb0_stage2", epochs=5, batch_size=8, seed=42,
    )
    evaluate_regression_model(
        transfer_model, split.x_validation, split.y_validation,
        run_name="efficientnetb0_stage2", history=stage_2_training.history,
        training_time_seconds=stage_2_training.training_time_seconds,
        dataset_summary=_dataset_summary(split),
    )

    LOGGER.info("Stage 8/8: complete. Persisted inference artifacts are in %s", PROJECT_ROOT / "outputs" / "models")


if __name__ == "__main__":
    configure_logging()
    try:
        run_training()
    except Exception:
        LOGGER.exception("Training pipeline failed.")
        raise
