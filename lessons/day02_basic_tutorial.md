# DeepChem Day 2: Basic Tutorial Workflow

Date: 2026-06-30

## Goal

Run the smallest useful DeepChem workflow and name each DeepChem object in the
pipeline. This is not a performance exercise. It is a vocabulary and API
orientation exercise.

## Official Context

The official DeepChem tutorial index organizes beginner material around the same
pieces used today:

- data handling;
- feature engineering;
- data splitting;
- model training and evaluating.

DeepChem's API reference also exposes the specific classes used here:

- `dc.data.NumpyDataset`;
- `dc.feat.CircularFingerprint`;
- `dc.splits.RandomSplitter`;
- `dc.models.SklearnModel`;
- `dc.metrics.Metric`.

## Why Use a Tiny In-Memory Dataset?

Day 2 should not depend on downloading a benchmark dataset. A five-molecule toy
dataset lets us focus on the shape of the workflow:

```text
SMILES strings
-> DeepChem featurizer
-> DeepChem Dataset
-> DeepChem splitter
-> DeepChem model wrapper
-> DeepChem metric
```

The target labels in this script are artificial toy values. They should not be
interpreted as real chemical, ADMET, toxicity, or clinical properties.

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day02_basic_tutorial.py
```

The script writes:

```bash
DeepChem/reports/day02_basic_tutorial_results.json
```

## Object Map

| Role | DeepChem object | TDC project reference |
| --- | --- | --- |
| Raw input | SMILES strings | `Drug` column |
| Featurizer | `dc.feat.CircularFingerprint` | Morgan fingerprint helper |
| Dataset | `dc.data.NumpyDataset` | pandas DataFrame plus feature matrix |
| Splitter | `dc.splits.RandomSplitter` | explicit train/test split |
| Model | `dc.models.SklearnModel` | direct scikit-learn estimator |
| Metric | `dc.metrics.Metric` | sklearn MAE/RMSE/R2 calls |

## What to Notice

1. DeepChem stores `X`, `y`, `w`, and `ids` inside the Dataset object.
2. The featurizer converts SMILES strings into numeric arrays before modeling.
3. The splitter returns DeepChem Dataset objects, not pandas DataFrames.
4. `SklearnModel` wraps a scikit-learn model so it can use DeepChem's `fit`,
   `predict`, and `evaluate` methods.
5. The metric is passed as a DeepChem `Metric`, not called directly from
   sklearn.

## Day 2 Questions

1. What does `NumpyDataset` contain?
2. Why do we use `CircularFingerprint` before training?
3. What changes when a scikit-learn model is wrapped in `SklearnModel`?
4. Why should the Day 2 MAE not be interpreted as a real benchmark result?

## Day 2 Answers

1. It contains feature values `X`, labels `y`, weights `w`, and sample IDs
   `ids`.
2. Models need numeric arrays, while molecules often start as SMILES strings.
   The fingerprint converts molecules into fixed-length numeric features.
3. The estimator is still a scikit-learn model internally, but DeepChem exposes
   it through a consistent `fit`, `predict`, and `evaluate` interface.
4. The dataset is tiny and the labels are artificial. The output only proves
   that the workflow runs and that the API objects are understood.

## Completion Criteria

Day 2 is complete when:

- the script runs in `deepchem-practice`;
- a results JSON file is created;
- the five workflow objects are identified;
- the learning log explains the DeepChem workflow in relation to the TDC
  project.

Current result:

```text
Day 2 complete. The basic workflow script ran and saved a results JSON file.
```
