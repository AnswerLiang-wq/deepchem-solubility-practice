# DeepChem Day 23 Validation-only Ensemble Screen

Date: 2026-07-15

## Scope

Day22 found partially different hard molecules, but that does not prove a blend will improve MAE. This screen trains matched GraphConv and Descriptor RF models across five seeds, then selects a fixed convex prediction weight using validation MAE only. Test predictions, labels, and metrics are not accessed by this script.

The validation split was used in Day19 and the test set was inspected earlier in the learning track. Thus this is an exploratory, post-hoc workflow demonstration rather than a pristine model-selection claim.

## Predefined candidate rules

`prediction = descriptor_weight × Descriptor RF + (1 − descriptor_weight) × GraphConv`

| Descriptor RF weight | Prediction rule | Mean validation MAE | Sample std | Range | Seeds better than both components |
| ---: | --- | ---: | ---: | --- | ---: |
| 0.00 | GraphConv only | 1.3148 | 0.1133 | 1.1146–1.3873 | 0/5 |
| 0.25 | 0.25 × Descriptor RF + 0.75 × GraphConv | 1.0862 | 0.0849 | 0.9376–1.1526 | 0/5 |
| 0.50 | 0.50 × Descriptor RF + 0.50 × GraphConv | 0.8808 | 0.0566 | 0.7830–0.9285 | 0/5 |
| 0.75 | 0.75 × Descriptor RF + 0.25 × GraphConv | 0.7295 | 0.0251 | 0.6882–0.7529 | 1/5 |
| 1.00 | Descriptor RF only | 0.6938 | 0.0097 | 0.6802–0.7051 | 0/5 |

## Selection rule

Choose the lowest mean validation MAE across the five matched seeds. The selected descriptor weight is `1.00` (Descriptor RF only).

- Best mean validation MAE: `0.6938`
- Margin versus the runner-up predefined rule: `0.0356`
- Selection status: `no interior blend selected; a single component is preferred`

## Per-seed result for the selected rule

| Seed | GraphConv validation MAE | Descriptor RF validation MAE | Selected-rule validation MAE |
| ---: | ---: | ---: | ---: |
| 7 | 1.1146 | 0.6937 | 0.6937 |
| 21 | 1.3873 | 0.7005 | 0.7005 |
| 42 | 1.3773 | 0.6802 | 0.6802 |
| 99 | 1.3478 | 0.7051 | 0.7051 |
| 123 | 1.3469 | 0.6896 | 0.6896 |

## Interpretation

The lowest mean validation MAE is an endpoint, so these predefined blends do not support adding the other model under this protocol. The selected rule has mean validation MAE 0.6938; the margin to the runner-up predefined rule is 0.0356. This uses no test predictions or metrics, but its reuse of an earlier validation split and the small five-seed experiment mean it should be treated as a learning-track selection exercise, not a final generalization or ensemble claim.
