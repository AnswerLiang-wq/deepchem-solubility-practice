# Day 6 Comparison: TDC Workflow vs DeepChem Workflow

Date: 2026-07-07

## Summary

The completed TDC project and the new DeepChem track are complementary.

The TDC project is a reproducible benchmark artifact around `Caco2_Wang`.
DeepChem Week 1 is currently an API-learning scaffold that teaches molecular ML
objects: Dataset, featurizer, splitter, model wrapper, and Metric.

## Side-by-Side Comparison

| Area | TDC + scikit-learn | DeepChem Week 1 |
| --- | --- | --- |
| Main purpose | reproducible ADME benchmark | learn DeepChem abstractions |
| Dataset | TDC `Caco2_Wang` | five toy molecules |
| Task | real regression benchmark | toy regression |
| Split | official train/valid/test split | `RandomSplitter(seed=7)` |
| Input | pandas `Drug` SMILES column | SMILES stored as Dataset `ids` |
| Labels | real `Y` values | artificial toy labels |
| Features | Morgan fingerprints, 1024 bits | circular fingerprints, MACCS, RDKit descriptors, graph objects |
| Data object | pandas DataFrames plus arrays | `dc.data.NumpyDataset` |
| Model API | direct sklearn estimator | `dc.models.SklearnModel` wrapper |
| Metrics | MAE, RMSE, R2 helpers | DeepChem `Metric` plus `evaluate()` |
| Outputs | CSV, plot, Markdown reports | JSON reports and learning logs |

## Current Results

TDC benchmark:

| Model | Test MAE | Test RMSE | Test R2 |
| --- | ---: | ---: | ---: |
| Mean baseline | 0.6297 | 0.7971 | -0.0001 |
| Random Forest + Morgan fingerprint | 0.3701 | 0.4876 | 0.6257 |

DeepChem toy workflow:

| Model | Test MAE | Scope |
| --- | ---: | --- |
| Mean baseline | 0.2000 | toy regression |
| Random Forest + circular fingerprint | 0.1240 | toy regression |

These numbers should not be compared directly. The TDC result comes from a real
benchmark task with 910 rows; the DeepChem result comes from five artificial toy
molecules.

## What TDC Taught

- How to load a therapeutic benchmark dataset.
- How to use official train/validation/test splits.
- How to build a reproducible baseline with Morgan fingerprints.
- How to report MAE, RMSE, R2, predictions, plots, and limitations.
- How to turn a small ML workflow into portfolio material.

## What DeepChem Is Teaching

- How molecular ML workflows can be organized into reusable objects.
- How `Dataset` packages `X`, `y`, `w`, and `ids`.
- How DeepChem featurizers standardize multiple molecular representations.
- How DeepChem splitters return Dataset objects.
- How `SklearnModel` changes the interface around familiar sklearn estimators.
- How graph features differ from fixed-length fingerprints.

## Practical Takeaway

TDC is better when the goal is a clear benchmark workflow. DeepChem is better
when the goal is to learn molecular ML abstractions and eventually move toward
DeepChem-native datasets, graph featurizers, and neural molecular models.

## Day 6 Answer

The TDC workflow is currently more explicit and portfolio-ready. The DeepChem
workflow is more abstract, but it gives a stronger path toward molecular ML
framework fluency. The next milestone should be moving DeepChem from toy data to
one official tutorial or small MoleculeNet-style dataset.
