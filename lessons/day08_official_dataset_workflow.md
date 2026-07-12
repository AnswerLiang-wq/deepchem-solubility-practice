# DeepChem Day 8: Official Dataset Workflow

Date: 2026-07-09

## Goal

Move from five toy molecules to one official DeepChem dataset.

Day 8 uses `dc.molnet.load_delaney`, the DeepChem loader for the Delaney/ESOL
aqueous solubility dataset.

## Main Question

What changes when DeepChem loads a real MoleculeNet-style dataset for me?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day08_official_dataset_workflow.py
```

The script writes:

```bash
DeepChem/reports/day08_official_dataset_results.json
```

## Why Delaney/ESOL?

Delaney/ESOL is a small regression dataset for aqueous solubility prediction.
It is a good first official dataset because it is much larger than the Week 1
toy set but still small enough to inspect comfortably.

## New Objects Today

`load_delaney` returns three things:

```text
tasks, datasets, transformers
```

Interpret them as:

```text
tasks: what property is being predicted
datasets: train, validation, and test Dataset objects
transformers: preprocessing objects applied to labels or features
```

## Day 8 Workflow

```text
dc.molnet.load_delaney
-> ECFP molecular fingerprints
-> scaffold train/valid/test split
-> normalization transformer
-> SklearnModel wrapper
-> mean absolute error
-> JSON result report
```

## What Changed From Week 1?

Week 1 manually built a tiny `NumpyDataset`.

Day 8 uses a loader that creates the Dataset splits directly. This means
DeepChem now controls more of the workflow:

- dataset download/cache;
- featurization;
- train/valid/test split;
- transformers;
- task names.

## Key Interpretation

The most important habit remains the same:

```text
inspect Dataset.X, Dataset.y, Dataset.w, and Dataset.ids
```

The difference is that these arrays now come from an official dataset loader
rather than from a hand-written five-molecule example.

## Completion Criteria

Day 8 is complete when:

- the official Delaney/ESOL dataset loads;
- train/valid/test split sizes are recorded;
- task and transformer names are recorded;
- a simple baseline and Random Forest model run;
- `day08_official_dataset_results.json` exists and is valid JSON.
