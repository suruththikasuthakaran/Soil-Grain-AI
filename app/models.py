"""Custom TensorFlow/Keras models for soil grain-size regression."""

from __future__ import annotations

import logging

import tensorflow as tf
from tensorflow.keras import Model, Sequential, regularizers
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.layers import (
    BatchNormalization,
    Conv2D,
    Dense,
    Dropout,
    GlobalAveragePooling2D,
    Input,
    MaxPooling2D,
    ReLU,
    Rescaling,
)

from app.config import DEFAULT_CONFIG


LOGGER = logging.getLogger(__name__)


def _convolution_block(
    filters: int,
    *,
    dropout_rate: float,
    l2_strength: float,
    name: str,
) -> list[tf.keras.layers.Layer]:
    """Create a two-convolution feature block with stable regularization.

    Convolution is followed by batch normalization and ReLU activation.  Using
    ``use_bias=False`` is appropriate because batch normalization learns an
    offset.  Spatial pooling reduces feature-map size only after two convolutions
    have extracted local texture information.
    """
    kernel_regularizer = regularizers.l2(l2_strength)
    return [
        Conv2D(
            filters,
            kernel_size=3,
            padding="same",
            use_bias=False,
            kernel_initializer="he_normal",
            kernel_regularizer=kernel_regularizer,
            name=f"{name}_conv_1",
        ),
        BatchNormalization(name=f"{name}_bn_1"),
        ReLU(name=f"{name}_relu_1"),
        Conv2D(
            filters,
            kernel_size=3,
            padding="same",
            use_bias=False,
            kernel_initializer="he_normal",
            kernel_regularizer=kernel_regularizer,
            name=f"{name}_conv_2",
        ),
        BatchNormalization(name=f"{name}_bn_2"),
        ReLU(name=f"{name}_relu_2"),
        MaxPooling2D(pool_size=2, name=f"{name}_pool"),
        Dropout(dropout_rate, name=f"{name}_dropout"),
    ]


def build_soil_grain_regression_model(
    input_shape: tuple[int, int, int] = (224, 224, 3),
    output_units: int = 11,
    l2_strength: float = 1e-4,
    augmentation: tf.keras.layers.Layer | None = None,
) -> tf.keras.Model:
    """Build a compact custom CNN for 11-target soil grain-size regression.

    The design uses a 32→64→128 filter progression, batch normalization, and
    increasing dropout (0.10→0.20) to learn texture features while reducing
    overfitting. Global average pooling replaces a high-parameter Flatten layer.
    The final linear layer intentionally has no activation because grain-size
    targets are continuous regression values.

    Args:
        input_shape: Expected RGB image shape, defaulting to ``(224, 224, 3)``.
        output_units: Number of regression targets, defaulting to 11.
        l2_strength: L2 kernel regularization coefficient for learned weights.
        augmentation: Optional Keras augmentation layer. It runs only while
            Keras calls the model with ``training=True``.
    """
    if len(input_shape) != 3 or any(dimension <= 0 for dimension in input_shape):
        raise ValueError("input_shape must contain three positive dimensions.")
    if output_units <= 0:
        raise ValueError("output_units must be positive.")
    if l2_strength < 0:
        raise ValueError("l2_strength must be non-negative.")

    layers: list[tf.keras.layers.Layer] = [Input(shape=input_shape, name="image")]
    if augmentation is not None:
        layers.append(augmentation)
    layers.extend(_convolution_block(32, dropout_rate=0.10, l2_strength=l2_strength, name="block_1"))
    layers.extend(_convolution_block(64, dropout_rate=0.15, l2_strength=l2_strength, name="block_2"))
    layers.extend(_convolution_block(128, dropout_rate=0.20, l2_strength=l2_strength, name="block_3"))
    layers.extend(
        [
            # Summarizes each feature map without the parameter explosion of Flatten.
            GlobalAveragePooling2D(name="global_average_pooling"),
            Dense(
                128,
                use_bias=False,
                kernel_initializer="he_normal",
                kernel_regularizer=regularizers.l2(l2_strength),
                name="regression_features",
            ),
            BatchNormalization(name="regression_features_bn"),
            ReLU(name="regression_features_relu"),
            Dropout(0.35, name="regression_dropout"),
            Dense(output_units, activation="linear", name="grain_size_prediction"),
        ]
    )
    return Sequential(layers, name="soil_grain_regression_cnn")


def build_efficientnetb0_regression_model(
    input_shape: tuple[int, int, int] = (224, 224, 3),
    output_units: int = 11,
    dropout_rate: float = 0.35,
    weights: str | None = "imagenet",
    augmentation: tf.keras.layers.Layer | None = None,
) -> tf.keras.Model:
    """Build a frozen ImageNet-pretrained EfficientNetB0 regression model.

    The shared project preprocessing returns RGB ``float32`` pixels in
    ``[0, 1]``. EfficientNetB0's built-in preprocessing expects ``[0, 255]``;
    the first rescaling layer restores that range so the existing preprocessing
    pipeline remains unchanged and ImageNet weights receive compatible input.

    The default ``weights="imagenet"`` is used for production transfer
    learning. Passing ``weights=None`` is supported only for offline structural
    tests; it does not provide transfer-learning benefits.

    The returned model is ready for Stage 1: only the batch-normalized
    regression head is trainable, while the pretrained backbone is frozen.
    Call :func:`configure_efficientnetb0_fine_tuning` before Stage 2.
    """
    if input_shape != (224, 224, 3):
        raise ValueError("EfficientNetB0 model requires input_shape=(224, 224, 3).")
    if output_units <= 0:
        raise ValueError("output_units must be positive.")
    if not 0 <= dropout_rate < 1:
        raise ValueError("dropout_rate must be in the range [0, 1).")
    if weights not in {"imagenet", None}:
        raise ValueError("weights must be 'imagenet' or None.")

    image_input = Input(shape=input_shape, name="image")
    training_input = augmentation(image_input) if augmentation is not None else image_input
    # Adapt the shared [0, 1] output to the range expected by EfficientNetB0.
    backbone_input = Rescaling(
        255.0,
        name="efficientnet_input_adapter",
    )(training_input)

    try:
        backbone = EfficientNetB0(
            include_top=False,
            weights=weights,
            input_shape=input_shape,
            name="efficientnetb0_backbone",
        )
    except Exception as exc:
        LOGGER.warning(
            "Could not load ImageNet weights (%s). Falling back to random initialization.",
            exc,
        )
        backbone = EfficientNetB0(
            include_top=False,
            weights=None,
            input_shape=input_shape,
            name="efficientnetb0_backbone",
        )

    backbone.trainable = False

    # training=False keeps ImageNet batch-normalization statistics fixed in Stage 1.
    features = backbone(backbone_input, training=False)
    features = GlobalAveragePooling2D(name="transfer_global_average_pooling")(features)
    features = BatchNormalization(name="transfer_head_bn")(features)
    features = Dense(
        128,
        activation="relu",
        kernel_initializer="he_normal",
        kernel_regularizer=regularizers.l2(1e-4),
        name="transfer_regression_features",
    )(features)
    features = Dropout(dropout_rate, name="transfer_head_dropout")(features)
    predictions = Dense(output_units, activation="linear", name="grain_size_prediction")(features)
    return Model(inputs=image_input, outputs=predictions, name="efficientnetb0_soil_grain_regression")


def compile_regression_model(
    model: tf.keras.Model,
    learning_rate: float = DEFAULT_CONFIG.learning_rate,
) -> None:
    """Compile a regression model with the project's existing MSE/MAE metrics."""
    if learning_rate <= 0:
        raise ValueError("learning_rate must be positive.")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="mse",
        metrics=["mae"],
    )


def configure_efficientnetb0_fine_tuning(
    model: tf.keras.Model,
    *,
    unfreeze_from: int = 200,
    learning_rate: float = 1e-5,
) -> None:
    """Prepare Stage 2 by unfreezing EfficientNetB0's upper layers.

    Early layers remain frozen because they contain broadly useful visual
    features. Batch-normalization layers remain frozen to avoid destabilizing
    their ImageNet statistics with this project's small batches.
    """
    backbone = model.get_layer("efficientnetb0_backbone")
    if not 0 <= unfreeze_from < len(backbone.layers):
        raise ValueError(
            f"unfreeze_from must be between 0 and {len(backbone.layers) - 1}."
        )

    backbone.trainable = True
    for layer in backbone.layers[:unfreeze_from]:
        layer.trainable = False
    for layer in backbone.layers[unfreeze_from:]:
        # Preserve batch-normalization statistics during small-data fine-tuning.
        if isinstance(layer, BatchNormalization):
            layer.trainable = False

    # Recompilation is required after changing layer trainable states.
    compile_regression_model(model, learning_rate=learning_rate)


def model_parameter_counts(model: tf.keras.Model) -> dict[str, int]:
    """Return trainable and non-trainable parameter totals for audit output."""
    trainable = int(sum(tf.keras.backend.count_params(weight) for weight in model.trainable_weights))
    non_trainable = int(
        sum(tf.keras.backend.count_params(weight) for weight in model.non_trainable_weights)
    )
    return {"trainable": trainable, "non_trainable": non_trainable}


def print_model_report(model: tf.keras.Model) -> None:
    """Print an auditable Keras summary followed by parameter totals."""
    model.summary()
    counts = model_parameter_counts(model)
    LOGGER.info("Trainable parameters: %s", f"{counts['trainable']:,}")
    LOGGER.info("Non-trainable parameters: %s", f"{counts['non_trainable']:,}")
