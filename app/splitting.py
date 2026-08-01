"""Leakage-safe train/validation splitting for image regression datasets."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
from typing import Sequence
import re

import numpy as np
from sklearn.model_selection import GroupShuffleSplit

from app.config import DEFAULT_CONFIG

LOGGER = logging.getLogger(__name__)


_TRAINING_FILENAME_PATTERN = re.compile(
    r"^[^_]+_[^_]+_(?P<sample_id>[^_]+)_\d+$"
)


@dataclass(frozen=True)
class GroupedSplit:
    """Image arrays, labels, and sample IDs resulting from a group split."""

    x_train: np.ndarray
    x_validation: np.ndarray
    y_train: np.ndarray
    y_validation: np.ndarray
    train_sample_ids: np.ndarray
    validation_sample_ids: np.ndarray

    @property
    def training_sample_count(self) -> int:
        """Number of distinct soil samples represented in training."""
        return len(np.unique(self.train_sample_ids))

    @property
    def validation_sample_count(self) -> int:
        """Number of distinct soil samples represented in validation."""
        return len(np.unique(self.validation_sample_ids))


def extract_sample_id(filename: str | Path) -> str:
    """Extract a labelled sample ID from a training image filename.

    Training files use the format ``device_variant_sample_id_photoNumber``.
    For example, ``Motorola_Edge_F827_01.jpg`` maps to sample ID ``F827``.
    """
    stem = Path(filename).stem
    match = _TRAINING_FILENAME_PATTERN.fullmatch(stem)
    if not match:
        raise ValueError(
            "Unexpected training filename format. Expected "
            "device_variant_sample_id_photoNumber: "
            f"{Path(filename).name}"
        )
    return match.group("sample_id")


def group_train_validation_split(
    features: np.ndarray,
    labels: np.ndarray,
    sample_ids: Sequence[str],
    *,
    validation_size: float = 0.2,
    random_state: int = DEFAULT_CONFIG.random_seed,
) -> GroupedSplit:
    """Split images while keeping every soil sample in exactly one partition.

    ``GroupShuffleSplit`` indexes images but selects using ``sample_ids`` as
    groups. Therefore, all photos for one soil sample stay together and cannot
    leak from training into validation.
    """
    groups = np.asarray(sample_ids, dtype=str)
    if features.shape[0] != labels.shape[0] or features.shape[0] != len(groups):
        raise ValueError("features, labels, and sample_ids must have equal lengths.")
    if len(groups) == 0:
        raise ValueError("Cannot split an empty image collection.")
    if len(np.unique(groups)) < 2:
        raise ValueError("At least two distinct sample IDs are required for a split.")
    if not 0 < validation_size < 1:
        raise ValueError("validation_size must be between 0 and 1.")

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=validation_size,
        random_state=random_state,
    )
    train_indices, validation_indices = next(
        splitter.split(np.empty((len(groups), 1)), groups=groups)
    )

    train_groups = set(groups[train_indices])
    validation_groups = set(groups[validation_indices])
    overlap = train_groups.intersection(validation_groups)
    if overlap:
        raise RuntimeError(f"Group leakage detected for sample IDs: {sorted(overlap)}")

    return GroupedSplit(
        x_train=features[train_indices],
        x_validation=features[validation_indices],
        y_train=labels[train_indices],
        y_validation=labels[validation_indices],
        train_sample_ids=groups[train_indices],
        validation_sample_ids=groups[validation_indices],
    )


def print_split_summary(split: GroupedSplit) -> None:
    """Log a concise, auditable summary of a leakage-safe split.

    Parameters
    ----------
    split : GroupedSplit
        Result returned by :func:`group_train_validation_split`.
    """
    overlap = set(split.train_sample_ids).intersection(split.validation_sample_ids)
    LOGGER.info("Training samples: %d", split.training_sample_count)
    LOGGER.info("Validation samples: %d", split.validation_sample_count)
    LOGGER.info("Training images: %d", len(split.x_train))
    LOGGER.info("Validation images: %d", len(split.x_validation))
    LOGGER.info("Sample ID overlap: %s", sorted(overlap) if overlap else "none")
