# DeepChem Week 1 Plan

## Positioning

This is the next step after the completed TDC `Caco2_Wang` practice project.
The goal is to learn DeepChem's workflow without losing the engineering habits
from the TDC track: reproducibility, small baselines, clear metrics, and written
reports.

## Current Official Starting Points

Checked on 2026.6.29:

- DeepChem website: https://deepchem.io/
- DeepChem GitHub: https://github.com/deepchem/deepchem
- DeepChem installation docs: https://deepchem.readthedocs.io/en/latest/get_started/installation.html
- DeepChem tutorials: https://deepchem.readthedocs.io/en/latest/get_started/tutorials.html

## Week 1 Goal

By the end of Week 1, I should have:

- installed or selected a working DeepChem environment;
- run one official beginner tutorial or small example;
- loaded one molecular dataset through DeepChem;
- inspected DeepChem dataset objects, tasks, transformers, and splits;
- trained one simple baseline;
- written a short comparison with the TDC workflow.

## Day-by-Day Plan

### Day 1: Environment and Orientation

- Read the official install page.
- Decide whether to use conda, pip, or an isolated environment.
- Verify import with `import deepchem as dc`.
- Record installation blockers.

### Day 2: DeepChem Basic Tutorial

- Run or read the first beginner tutorial.
- Identify the DeepChem equivalents of:
  - dataset;
  - featurizer;
  - splitter;
  - model;
  - metric.

### Day 3: Dataset Object Inspection

- Load a small built-in molecular dataset.
- Inspect dataset shapes, tasks, labels, weights, and IDs.
- Compare this to TDC's train/valid/test pandas DataFrames.

### Day 4: Featurizers

- Try one traditional molecular featurizer.
- If available and easy, inspect one graph-style featurizer.
- Write down how DeepChem featurization differs from the TDC helper function.

### Day 5: First Model

- Train one simple model.
- Save metrics.
- Avoid chasing best performance.

### Day 6: Compare With TDC

- Write a side-by-side comparison:
  - TDC + scikit-learn workflow;
  - DeepChem workflow.
- Note which parts are more beginner-friendly and which are more abstract.

### Day 7: Interim Summary

- Write a one-page summary.
- Decide whether to keep using the same dataset or move to a DeepChem tutorial
  benchmark.

## Caution

DeepChem may have heavier dependencies than the TDC practice project. The first
goal is a working, minimal environment, not a complex model.

## Success Criteria

I should be able to say:

```text
I understand the basic DeepChem workflow and can compare it with my TDC
benchmark workflow.
```
