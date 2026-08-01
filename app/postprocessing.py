"""Inference-only validation and physical correction for grain-size outputs.

The 11 regression targets are cumulative percentages for successively larger
particle-size classes.  This module projects model outputs onto that physically
valid space without changing training or evaluation data.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path

import numpy as np


VALID_MINIMUM = 0.0
VALID_MAXIMUM = 100.0


@dataclass(frozen=True)
class PostprocessingReport:
    """Auditable summary of an inference-time correction operation."""

    vector_count: int
    corrected_vector_count: int
    target_count: int
    minimum_before: float
    maximum_before: float
    minimum_after: float
    maximum_after: float


def _as_prediction_batch(predictions: np.ndarray | list[float] | list[list[float]]) -> tuple[np.ndarray, bool]:
    """Return a finite ``(vectors, targets)`` float array and input-rank flag."""
    values = np.asarray(predictions, dtype=np.float64)
    if values.ndim == 1:
        values = values[np.newaxis, :]
        was_vector = True
    elif values.ndim == 2:
        was_vector = False
    else:
        raise ValueError("predictions must be one vector (T,) or a batch (N, T).")
    if values.shape[1] == 0:
        raise ValueError("prediction vectors must contain at least one target.")
    if values.shape[0] == 0:
        raise ValueError("predictions must contain at least one vector.")
    if not np.isfinite(values).all():
        raise ValueError("predictions must contain only finite values.")
    return values, was_vector


def _isotonic_non_decreasing(values: np.ndarray) -> np.ndarray:
    """Project one vector onto the non-decreasing sequences using PAVA.

    Pool-adjacent-violators is the least-squares projection, so it makes the
    smallest possible squared change required to restore monotonicity.
    """
    block_values: list[float] = []
    block_counts: list[int] = []
    for value in values:
        block_values.append(float(value))
        block_counts.append(1)
        while len(block_values) >= 2 and block_values[-2] > block_values[-1]:
            left_value, right_value = block_values[-2:]
            left_count, right_count = block_counts[-2:]
            combined_count = left_count + right_count
            block_values[-2:] = [(left_value * left_count + right_value * right_count) / combined_count]
            block_counts[-2:] = [combined_count]

    corrected = np.empty_like(values, dtype=np.float64)
    cursor = 0
    for value, count in zip(block_values, block_counts):
        corrected[cursor : cursor + count] = value
        cursor += count
    return corrected


def postprocess_predictions(
    predictions: np.ndarray | list[float] | list[list[float]],
) -> tuple[np.ndarray, PostprocessingReport]:
    """Clip and monotonically project one or more cumulative predictions.

    Values are first clipped to ``[0, 100]`` and then projected to a
    non-decreasing sequence.  The resulting values remain in the valid range;
    PAVA preserves the range because each adjusted value is a mean of clipped
    values.  The original rank and a floating dtype are retained.
    """
    values, was_vector = _as_prediction_batch(predictions)
    bounded = np.clip(values, VALID_MINIMUM, VALID_MAXIMUM)
    corrected = np.vstack([_isotonic_non_decreasing(vector) for vector in bounded])
    changed = np.any(~np.isclose(corrected, values, rtol=1e-7, atol=1e-7), axis=1)
    report = PostprocessingReport(
        vector_count=int(values.shape[0]),
        corrected_vector_count=int(changed.sum()),
        target_count=int(values.shape[1]),
        minimum_before=float(values.min()),
        maximum_before=float(values.max()),
        minimum_after=float(corrected.min()),
        maximum_after=float(corrected.max()),
    )
    output = corrected[0] if was_vector else corrected
    return output.astype(np.float32), report


def save_postprocessing_report(report: PostprocessingReport, output_path: str | Path) -> Path:
    """Write an inference validation report as portable, readable JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(asdict(report), file, indent=2)
    return path
