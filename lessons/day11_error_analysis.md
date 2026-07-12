# DeepChem Day 11: Error Analysis

Date: 2026-07-12

## Goal

Move from average model performance to molecule-level error inspection.

Day 10 taught that the Random Forest beats the mean baseline but has a large
train-to-held-out gap. Day 11 asks:

```text
Which test molecules does the model get most wrong?
```

## Why Error Analysis Matters

Average MAE summarizes all test molecules into one number. That is useful, but
it hides the individual failures.

Error analysis asks:

- Which molecules have the largest absolute errors?
- Is the model overpredicting or underpredicting solubility?
- Do the worst-error molecules look chemically different from the average test
  molecule?
- What hypotheses should I inspect next?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day11_error_analysis.py
```

The script writes:

```bash
DeepChem/reports/day11_error_analysis.json
DeepChem/reports/day11_error_analysis_report.md
```

## Main Concepts

### Absolute Error

```text
absolute error = |true value - predicted value|
```

This tells us how far the prediction is from the true label, regardless of
direction.

### Signed Error

```text
signed error = predicted value - true value
```

If signed error is positive, the model overpredicts solubility. If it is
negative, the model underpredicts solubility.

### Worst Predictions

The worst predictions are the test molecules with the largest absolute errors.
They are useful because they show where the model is least reliable.

## Important Caveat

The descriptor comparison is exploratory. It can suggest patterns, but it does
not prove a chemical explanation.

## Day 11 Answer

Do not stop at one MAE number. Inspect molecule-level errors to understand where
the model fails.
