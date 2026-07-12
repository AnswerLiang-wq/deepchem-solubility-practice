# DeepChem Day 9: Data Diagnostics Before Model Interpretation

Date: 2026-07-12

## Goal

Practice reading a DeepChem result before trusting the model score.

Day 8 proved that the official Delaney/ESOL workflow can run. Day 9 asks a
different question:

```text
Is the data flow understandable enough for me to interpret the model result?
```

## Main Principle

Do not start with the model score.

Start with the data:

```text
task -> split -> Dataset shapes -> transformers -> metric scale -> model result
```

## Diagnostic Checklist

For any DeepChem dataset, ask:

1. What is `tasks`?
2. How many samples are in train, valid, and test?
3. What is `X_shape`?
4. Do `X`, `y`, `w`, and `ids` agree on sample count?
5. Are `ids` SMILES strings or another identifier?
6. Did `transformers` modify `X`, `y`, or `w`?
7. Is the metric interpreted on the original scale or transformed scale?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day09_data_diagnostics.py
```

The script reads:

```bash
DeepChem/reports/day08_official_dataset_results.json
```

and writes:

```bash
DeepChem/reports/day09_data_diagnostics.json
DeepChem/reports/day09_data_diagnostics_report.md
```

## What The Script Practices

The script does not train a new model. It reads the Day 8 JSON and checks:

- whether the task is recorded;
- whether train, valid, and test are present;
- whether `X`, `y`, `w`, and `ids` align with sample counts;
- whether feature dimensions match across splits;
- whether the normalization transformer was recorded;
- whether original label scale summaries were recorded;
- whether the Random Forest beat the mean baseline.

## Expected Learning

After Day 9, I should be able to say:

```text
The model score is interpretable because I know the task, split, features,
labels, transformers, and metric scale.
```

## Completion Criteria

Day 9 is complete when:

- the diagnostic script runs;
- the JSON diagnostic report is created;
- the Markdown diagnostic report is created;
- I can explain why data diagnostics comes before model interpretation.
