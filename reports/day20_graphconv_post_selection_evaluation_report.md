# DeepChem Day 20 GraphConv Post-selection Reference Evaluation

Date: 2026-07-14

## Scope

Day19 selected dropout using validation data only. This report evaluates that selected configuration across five seeds and compares it with the Day17 dropout=0.0 baseline using matched seeds. The test set had been inspected in earlier learning days, so this is a post-selection reference evaluation, not a pristine unseen-test claim.

## Paired test comparison

| Seed | Baseline test MAE (`dropout=0.0`) | Selected test MAE (`dropout=0.2`) | Selected − baseline |
| ---: | ---: | ---: | ---: |
| 7 | 1.3516 | 1.2519 | -0.0998 |
| 21 | 1.2793 | 1.2371 | -0.0422 |
| 42 | 1.3326 | 1.3972 | 0.0645 |
| 99 | 1.3839 | 1.2813 | -0.1027 |
| 123 | 1.2312 | 1.2752 | 0.0440 |

## Distribution summary

| Configuration | Test MAE mean | Sample std | Range | Mean test−train gap |
| --- | ---: | ---: | --- | ---: |
| dropout=0.0 baseline | 1.3157 | 0.0606 | 1.2312–1.3839 | 0.3974 |
| dropout=0.2 selected | 1.2885 | 0.0633 | 1.2371–1.3972 | 0.3061 |

## Interpretation

Across matched seeds, the selected dropout has a 0.0272 lower mean test MAE than the baseline. Treat this as a post-selection reference result; the paired-difference spread and the earlier small validation margin limit how strongly the difference can be interpreted.

- Mean paired difference (selected − baseline): `-0.0272`
- Sample standard deviation of paired differences: `0.0785`
- Seeds improved by selected dropout: `3/5`
