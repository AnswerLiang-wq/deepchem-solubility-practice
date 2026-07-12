# DeepChem Day 14: Stability and Reproducibility

Date: 2026-07-12

## Goal

Day 13 used one Random Forest seed to rank descriptor importance. Day 14 asks:

```text
Would the conclusion look similar if the model used another random seed?
```

This is a small reproducibility check. It does not make the benchmark complete,
but it tells us whether a single run is enough to trust the observed pattern.

## Experimental design

The following are fixed:

- Delaney / ESOL dataset;
- scaffold split;
- RDKit descriptors;
- Random Forest model;
- 100 trees;
- MAE evaluation;
- normalized labels evaluated on the original scale.

Only the model random seed changes:

```python
SEEDS = [7, 21, 42, 99, 123]
```

This is another controlled experiment. The question is not “which setup wins?”
but “how much does this setup move when its internal randomness changes?”

## What to measure

For each seed, record:

- train, validation, and test MAE;
- the top descriptor;
- the full 217-dimensional importance vector.

Then compute:

- mean and standard deviation of test MAE;
- mean and standard deviation of each descriptor importance;
- how often the same descriptor is ranked first.

The standard deviation is a simple measure of variation. A small value means
the result moved little across these seeds; it does not prove the result is
universally stable.

## How to interpret the result

If `MolLogP` is ranked first for all five seeds, that is stronger evidence than
the Day 13 single-seed result. The correct claim is still limited:

```text
MolLogP is consistently important for this model and this dataset setup.
```

It is not:

```text
MolLogP is the causal determinant of solubility.
```

If the top descriptor changes frequently, treat the individual ranking as
unstable and focus on broader groups of correlated descriptors or use another
interpretation method.

## Run

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day14_stability_analysis.py
```

The script writes:

```text
DeepChem/reports/day14_stability_analysis.json
DeepChem/reports/day14_stability_analysis_report.md
```

## Questions to answer

1. Why do we change only `random_state` while keeping the data split and model
   settings fixed?
2. What does a small test-MAE standard deviation mean?
3. Why is “top descriptor consistency = 100%” still not a causal claim?
4. What would you do if the top descriptor changed in every run?

## Completion criteria

Day 14 is complete when:

- at least five seeds are evaluated;
- mean and standard deviation of test MAE are recorded;
- per-seed top descriptors are visible;
- the difference between reproducibility and causality is explained.
