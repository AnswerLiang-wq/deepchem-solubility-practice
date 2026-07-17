# DeepChem Day 17 GraphConv Reproducibility Report

Date: 2026-07-14

## Question

How much does this fixed GraphConv baseline move when only the random seed changes?

## Experimental control

The dataset, graph featurizer, scaffold split, normalization transformer, model architecture, epochs, and MAE calculation are fixed. Only the random seed changes. Each fit uses an isolated temporary model directory.

## Per-seed results

| Seed | Train MAE | Valid MAE | Test MAE | Test − Train |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 0.8981 | 1.3602 | 1.3516 | 0.4535 |
| 21 | 0.9354 | 1.4576 | 1.2793 | 0.3439 |
| 42 | 0.8585 | 1.2526 | 1.3326 | 0.4741 |
| 99 | 0.8875 | 1.3878 | 1.3839 | 0.4964 |
| 123 | 1.0119 | 1.1478 | 1.2312 | 0.2193 |

## Aggregate

- Test MAE mean ± sample standard deviation: `1.3157 ± 0.0606`
- Test MAE range: `1.2312` to `1.3839`
- Mean test−train MAE gap: `0.3974`

## Interpretation

Across five controlled runs, test MAE was 1.3157 ± 0.0606 (sample standard deviation). This summarizes sensitivity to model randomness under this fixed setup.

Compare this distribution, rather than its best single run, with other baselines. A fair stronger conclusion would require repeated runs for every compared pipeline.
