"""Central, immutable configuration for Soil Grain Size Prediction."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path


PROJECT_NAME = "Soil Grain Size Prediction"
__version__ = "1.0.0"


@dataclass(frozen=True)
class ProjectConfig:
    """Configuration values shared by notebooks and application modules.

    Parameters
    ----------
    image_size : tuple[int, int]
        Input image size as ``(width, height)``.
    batch_size : int
        Default mini-batch size for training and inference.
    epochs : int
        Default training epoch count for notebook workflows.
    learning_rate : float
        Default initial learning rate for regression compilation.
    random_seed : int
        Seed used by reproducible training and group splitting.
    training_output_dir, evaluation_output_dir, prediction_output_dir : Path
        Root directories for generated artifacts.
    """

    image_size: tuple[int, int] = (224, 224)
    batch_size: int = 16
    epochs: int = 50
    learning_rate: float = 1e-3
    random_seed: int = 42
    training_output_dir: Path = Path("outputs/training")
    evaluation_output_dir: Path = Path("outputs/evaluation")
    prediction_output_dir: Path = Path("outputs/predictions")


DEFAULT_CONFIG = ProjectConfig()


def configure_logging(level: int = logging.INFO) -> None:
    """Configure concise notebook- and command-line-friendly project logging.

    Parameters
    ----------
    level : int, default=logging.INFO
        Standard-library logging threshold.
    """
    logging.basicConfig(level=level, format="%(levelname)s | %(name)s | %(message)s")
