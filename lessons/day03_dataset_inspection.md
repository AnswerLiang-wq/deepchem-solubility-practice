# DeepChem Day 3: Dataset Object Inspection

Date: 2026-07-01

## Goal

Understand what a DeepChem `Dataset` actually contains. Day 2 showed the whole
workflow. Day 3 slows down and inspects the data object itself.

## Main Question

How is a DeepChem `Dataset` different from the pandas DataFrames used in the TDC
project?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day03_dataset_inspection.py
```

The script writes:

```bash
DeepChem/reports/day03_dataset_inspection_results.json
```

## What the Script Inspects

The script reuses the Day 2 toy molecule records and compares two views of the
same data:

| View | Object | Purpose |
| --- | --- | --- |
| Raw table | pandas `DataFrame` | Human-readable molecule records |
| Model-ready dataset | `dc.data.NumpyDataset` | Features, labels, weights, and IDs |

## DeepChem Dataset Fields

| Field | Meaning | In Day 3 |
| --- | --- | --- |
| `X` | model input features | 128-dimensional circular fingerprints |
| `y` | labels or targets | toy regression values |
| `w` | sample weights | default weight for each molecule |
| `ids` | sample identifiers | original SMILES strings |

## Why `w` Exists

`w` lets DeepChem tell models and metrics how much each sample or task should
matter. In this toy regression dataset, every sample has a weight of `1.0`.
Later, weights can also help handle missing labels in multitask datasets.

## TDC Comparison

In the TDC project, the raw split looked like a pandas table:

```text
Drug | Y
```

After feature engineering, modeling used a separate feature matrix and target
array. In DeepChem, those pieces are packaged together:

```text
Dataset = X + y + w + ids
```

This packaging is convenient, but it means the first debugging habit should be
to inspect `dataset.X`, `dataset.y`, `dataset.w`, and `dataset.ids`.

## Day 3 Questions

1. What are the four core fields inside a DeepChem Dataset?
2. Which field contains the model-ready molecular fingerprints?
3. Which field preserves the original sample identifiers?
4. Why does DeepChem keep weights even in a simple dataset?

## Day 3 Answers

1. The four core fields are `X`, `y`, `w`, and `ids`.
2. `X` contains the model-ready molecular fingerprints.
3. `ids` preserves the original sample identifiers, which are SMILES strings in
   this small example.
4. Weights let DeepChem handle sample importance and missing labels in a
   consistent way across models and metrics.

## Completion Criteria

Day 3 is complete when:

- the Dataset inspection script runs;
- the results JSON is created;
- the shapes and meanings of `X`, `y`, `w`, and `ids` are recorded;
- the difference between a pandas table and a DeepChem Dataset is clear.

Current result:

```text
Day 3 complete. The Dataset inspection script ran and saved a results JSON file.
```
