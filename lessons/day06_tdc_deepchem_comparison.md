# DeepChem Day 6: Compare With the TDC Workflow

Date: 2026-07-07

## Goal

Compare the completed TDC `Caco2_Wang` benchmark workflow with the DeepChem
Week 1 workflow. Day 6 is a synthesis day, not a modeling day.

## Main Question

What is easier, more explicit, more abstract, or harder to debug in DeepChem
compared with the TDC + scikit-learn workflow?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day06_workflow_comparison.py
```

The script writes:

```bash
DeepChem/reports/day06_workflow_comparison.json
```

## The Short Answer

The TDC workflow is more benchmark-oriented and explicit. The DeepChem workflow
is more object-oriented and abstraction-heavy.

```text
TDC style:
DataFrame -> custom featurizer -> sklearn model -> helper metrics -> report

DeepChem style:
Dataset -> featurizer object -> splitter -> model wrapper -> Metric -> report
```

## Side-by-Side Map

| Area | TDC + scikit-learn | DeepChem |
| --- | --- | --- |
| Dataset | official TDC task and split | toy molecules so far |
| Data object | pandas DataFrames | `dc.data.NumpyDataset` |
| Features | custom RDKit Morgan helper | `dc.feat` featurizer objects |
| Split | official train/valid/test split | `RandomSplitter(seed=7)` |
| Model | direct sklearn estimator | `dc.models.SklearnModel` wrapper |
| Metric | sklearn/helper metric functions | `dc.metrics.Metric` |
| Debugging | inspect tables and arrays | inspect `X/y/w/ids` and object types |
| Current maturity | portfolio-ready benchmark | API-learning scaffold |

## What DeepChem Makes Easier

- The same `.featurize()` pattern works across multiple molecular
  representations.
- `Dataset`, splitter, model, and metric APIs fit together.
- Graph-style molecular features are exposed through DeepChem instead of being
  built manually.

## What DeepChem Makes More Abstract

- Data are hidden inside Dataset objects rather than visible as DataFrame
  columns.
- A familiar scikit-learn model is wrapped inside `SklearnModel`.
- Evaluation is routed through DeepChem `Metric` objects.
- Graph features are richer, but require careful inspection before modeling.

## What the TDC Project Still Does Better

- It uses a real benchmark dataset.
- It has an official train/validation/test split.
- It reports multiple metrics on a non-toy task.
- It already has portfolio-facing reports, plots, and reproducibility notes.

## Day 6 Questions

1. Which workflow is currently more portfolio-ready?
2. Which workflow is more useful for learning molecular ML abstractions?
3. What is the most important DeepChem debugging habit?
4. What should Day 7 decide?

## Day 6 Answers

1. The TDC project is currently more portfolio-ready.
2. DeepChem is more useful for learning abstractions such as Dataset,
   featurizer, splitter, model wrapper, and Metric.
3. The most important debugging habit is to inspect `Dataset.X`, `Dataset.y`,
   `Dataset.w`, `Dataset.ids`, and featurizer output types.
4. Day 7 should decide whether to keep using toy molecules for review or move
   to a real DeepChem tutorial/MoleculeNet dataset.

## Completion Criteria

Day 6 is complete when:

- Day 5 is checked;
- a TDC vs DeepChem comparison JSON exists;
- a human-readable comparison report exists;
- the learning log records what each workflow is best for.

Current result:

```text
Day 6 complete. The workflow comparison script ran and saved a comparison JSON file.
```
