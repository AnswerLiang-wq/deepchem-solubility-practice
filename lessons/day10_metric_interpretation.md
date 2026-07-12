# DeepChem Day 10: Interpreting Baselines, Metrics, and Gaps

Date: 2026-07-12

## Goal

Learn how to interpret a model result after the data diagnostics have passed.

Day 9 asked whether the data flow is understandable. Day 10 asks:

```text
What can I responsibly say about the model result?
```

## Why This Matters

A model score is not self-explanatory.

Before saying a model is good, check:

- what baseline it beats;
- what split was used;
- what scale the metric uses;
- whether train performance is much better than valid/test performance;
- whether the result is a learning baseline or a benchmark claim.

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day10_metric_interpretation.py
```

The script reads:

```bash
DeepChem/reports/day09_data_diagnostics.json
```

and writes:

```bash
DeepChem/reports/day10_metric_interpretation.json
DeepChem/reports/day10_metric_interpretation_report.md
```

## Main Ideas

### Baseline

The `DummyRegressor` predicts the training-set average label. It answers:

```text
Does my real model beat a simple mean prediction?
```

### Random Forest

The Random Forest uses ECFP features. If its test MAE is lower than the
baseline test MAE, the molecular features contain useful signal.

### Train/Valid/Test Gap

If train MAE is much lower than valid/test MAE, the model is fitting training
data more easily than held-out molecules.

This does not automatically mean the model is useless. It means:

```text
Do not overclaim. Treat this as a learning baseline.
```

## Day 10 Answer

The Day 8 Random Forest beats the mean baseline on test MAE, but the large
train-to-held-out gap means the result should be interpreted cautiously.

It shows that the workflow works and the features contain signal. It does not
establish a final benchmark.
