# Project Report — Soil Grain Size Prediction

## Dataset

The project uses labelled training photographs, one label row per soil sample,
and test photographs with a sample-submission template containing 11 cumulative
particle-size classes. Multiple images can represent one sample.

## Models

Two unchanged regression models are available: the regularised custom CNN and a
two-stage EfficientNetB0 transfer-learning model. Both emit 11 unconstrained
continuous outputs; constraints are enforced only when creating submissions.

## Workflows

Training uses shared RGB preprocessing, group-safe sample splits, optional
model-integrated augmentation, callbacks, checkpoints, and reproducible seeding.
Evaluation saves aggregate multi-output metrics and diagnostic figures.
Prediction groups photos by normalised sample ID, averages image-level outputs,
then applies range and monotonicity validation before template-aligned CSV export.

## Folder structure

```
app/          reusable implementation modules
dataset/      source labels, template, training and test photographs
notebooks/    exploratory, training and prediction workflows
outputs/      generated training, evaluation and prediction artifacts
```

## Key design decisions

- Group-based validation prevents image leakage between partitions.
- The preprocessing module is the single image decoding and normalisation path.
- Prediction maps by sample ID, never filesystem order.
- Isotonic post-processing makes cumulative outputs physically valid with the
  minimum squared adjustment.
- `app/config.py` centralises defaults without requiring notebook rewrites.

## Known limitations

The dataset is comparatively small, test labels are unavailable for final
measurement, and image-level averaging does not account for image quality.

## Future improvements

Add automated tests and CI, experiment tracking, cross-validation by sample,
uncertainty estimates, and ensemble/quality-weighted aggregation.
