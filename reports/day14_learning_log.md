# DeepChem Day 14 Learning Log

Date: 2026-07-12

## Status

| Check | Result |
| --- | --- |
| Day 13 reviewed | yes |
| Day 14 topic | stability across random seeds |
| Seeds | `7, 21, 42, 99, 123` |
| Dataset | Delaney / ESOL |
| Splitter | scaffold |
| Featurizer | `RDKitDescriptors()` |
| Model | `RandomForestRegressor(n_estimators=100)` |
| Script run | yes |
| Test MAE mean | 0.6885 |
| Test MAE standard deviation | 0.0103 |
| Top descriptor by mean importance | `MolLogP` |
| Top descriptor consistency | 100% across 5 seeds |
| JSON output | `DeepChem/reports/day14_stability_analysis.json` |
| Markdown output | `DeepChem/reports/day14_stability_analysis_report.md` |

## Core idea

One seed gives one fitted forest. Multiple seeds show whether the model score
and descriptor ranking are reasonably stable under the forest's randomness.

## What I should remember

1. Reproducibility means similar results under repeated controlled runs.
2. Mean and standard deviation summarize variation; they do not eliminate it.
3. A stable feature ranking is still model-specific evidence.
4. Reproducibility is not the same as causal explanation.

## Results

Across seeds `7, 21, 42, 99, 123`, the test MAE mean was `0.6885` with a
standard deviation of `0.0103`. `MolLogP` was the top descriptor in all five
runs.

## My answers

1. Why do we change only the random seed?

   This is done to control variables. If we change both the data partitioning and the model, we cannot know the reason for the change in MAE.

2. What does the test-MAE standard deviation tell us?

   With the data partitioning and model settings remaining unchanged, merely altering the random seed of Random Forest will typically result in minor fluctuations in the test MAE around the average value.

3. Why is stable importance not causality?

   There may be correlations between molecular descriptors. The model may rely on a set of related chemical properties rather than an isolated variable.

4. What would we do if the top descriptor changed every time?

   The ranking of individual descriptors is unstable, and the first place in a single run cannot be relied upon to interpret the model.
