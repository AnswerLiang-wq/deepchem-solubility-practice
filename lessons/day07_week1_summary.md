# DeepChem Day 7: Week 1 Summary

Date: 2026-07-09

## Goal

Summarize DeepChem Week 1 and decide the next learning direction.

## Main Question

Should I keep using the five toy molecules, or move to an official DeepChem
tutorial/MoleculeNet-style dataset?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day07_week1_summary.py
```

The script writes:

```bash
DeepChem/reports/day07_week1_summary.json
```

## Week 1 Summary

| Day | Topic | Result |
| --- | --- | --- |
| 1 | environment | DeepChem 2.8.0 verified in `deepchem-practice` |
| 2 | basic workflow | SMILES to featurizer to Dataset to model to Metric |
| 3 | Dataset inspection | inspected `X`, `y`, `w`, and `ids` |
| 4 | featurizers | compared fingerprints, descriptors, and graph features |
| 5 | first model | trained Random Forest through `SklearnModel` |
| 6 | comparison | compared TDC + sklearn with DeepChem |
| 7 | summary | selected the next direction |

## Main Learning

DeepChem is organized around a connected set of objects:

```text
Dataset -> featurizer -> splitter -> model -> Metric
```

The most important debugging habit is to inspect:

```text
dataset.X
dataset.y
dataset.w
dataset.ids
feature shapes
feature dtypes
object types
```

## Decision

Move beyond the five toy molecules.

The toy molecules were useful for learning object shapes and API flow, but they
are now too small to teach realistic DeepChem dataset handling. The next step
should be one official DeepChem tutorial or a small MoleculeNet-style dataset.

## Recommended Next Week Goal

Run one official DeepChem dataset workflow and inspect:

- tasks;
- transformers;
- train/valid/test splits;
- Dataset shapes;
- metric evaluation;
- differences from both TDC and the toy Week 1 workflow.

## Day 7 Questions

1. What are the core DeepChem workflow objects?
2. What is the most important Dataset debugging habit?
3. Why should toy molecule metrics not be treated as scientific results?
4. What should happen next?

## Day 7 Answers

1. The core objects are Dataset, featurizer, splitter, model, and Metric.
2. Inspect `X`, `y`, `w`, `ids`, shapes, dtypes, and object types.
3. The toy dataset has only five molecules and artificial labels, so its
   metrics only prove that the workflow runs.
4. Move to an official DeepChem tutorial or small MoleculeNet-style dataset.

## Completion Criteria

Day 7 is complete when:

- the Week 1 summary script runs;
- the Week 1 summary JSON exists;
- the learning log records the next direction;
- the Week 1 summary report is written.

Current result:

```text
Day 7 complete. The Week 1 summary script ran and saved a summary JSON file.
```
