# DeepChem Day 5: First Simple Model

Date: 2026-07-01

## Goal

Train one simple model through DeepChem's model interface and save the metrics.
The goal is not to optimize performance. The goal is to understand the model
training and evaluation loop.

## Main Question

How does DeepChem wrap a familiar scikit-learn model into its own `fit`,
`predict`, and `evaluate` workflow?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day05_first_model.py
```

The script writes:

```bash
DeepChem/reports/day05_first_model_results.json
```

## Workflow

```text
SMILES
-> CircularFingerprint(size=128)
-> NumpyDataset
-> RandomSplitter(seed=7)
-> SklearnModel(RandomForestRegressor)
-> Metric(mean_absolute_error)
-> JSON report
```

## Why Keep a Mean Baseline?

The primary model is a random forest wrapped by DeepChem. The script also
records a mean baseline using `DummyRegressor`. The baseline is not the main
model; it is a sanity check. It answers:

```text
Did the trained model do anything different from predicting the train-set mean?
```

## TDC Comparison

The TDC project called scikit-learn estimators and sklearn metrics directly.
Day 5 keeps the estimator familiar but routes it through DeepChem:

| TDC style | DeepChem Day 5 style |
| --- | --- |
| `RandomForestRegressor.fit(X_train, y_train)` | `SklearnModel(...).fit(train_dataset)` |
| `model.predict(X_test)` | `model.predict(test_dataset)` |
| `mean_absolute_error(y_test, pred)` | `model.evaluate(test_dataset, [Metric(...)] )` |

## What to Notice

1. DeepChem models consume `Dataset` objects instead of separate `X` and `y`.
2. Metrics are wrapped in `dc.metrics.Metric`.
3. The model directory is temporary because Day 5 only needs metrics, not saved
   model artifacts.
4. The data are still too small for meaningful performance claims.

## Day 5 Questions

1. What is the primary model trained on Day 5?
2. Why is there a mean baseline?
3. Which feature representation is used?
4. Why should the Day 5 test MAE not be treated as a real benchmark?

## Day 5 Answers

1. The primary model is `RandomForestRegressor` wrapped by
   `dc.models.SklearnModel`.
2. The mean baseline provides a simple reference point for the toy task.
3. The model uses `CircularFingerprint(size=128)` features.
4. The dataset has only five molecules and artificial labels, so the metric only
   confirms that the training/evaluation workflow runs.

## Completion Criteria

Day 5 is complete when:

- the model script runs;
- the results JSON is created;
- baseline and primary-model metrics are recorded;
- the learning log explains why this is a workflow test rather than a benchmark.

Current result:

```text
Day 5 complete. The first model script ran and saved a metrics JSON file.
```
