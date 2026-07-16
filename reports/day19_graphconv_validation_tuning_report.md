# DeepChem Day 19 GraphConv Validation Tuning Report

Date: 2026-07-14

## Question

Which dropout setting should move forward based on validation data, with all other model settings fixed?

## Experimental control

Only dropout changes. Every candidate uses the same Delaney/ESOL graph data, scaffold split, normalization transformer, architecture, learning rate, batch size, and epochs. Each candidate is fitted with two seeds. Test MAE is not calculated in this script.

## Candidate summary

| Dropout | Train MAE mean | Valid MAE mean | Valid sample std | Valid range | Mean valid−train gap |
| ---: | ---: | ---: | ---: | --- | ---: |
| 0.0 | 0.8783 | 1.3064 | 0.0761 | 1.2526–1.3602 | 0.4281 |
| 0.1 | 0.8830 | 1.2706 | 0.1484 | 1.1657–1.3755 | 0.3876 |
| 0.2 | 1.0299 | 1.2459 | 0.1858 | 1.1146–1.3773 | 0.2161 |

## Selected configuration

- Selected dropout: `0.2`
- Selection rule: lowest mean validation MAE across seeds `[7, 42]`
- Selected validation MAE: `1.2459 ± 0.1858`
- Margin versus runner-up: `0.0247` validation MAE
- Selection status: provisional: the mean advantage is smaller than the observed seed variation

## Interpretation

Dropout 0.2 has the lowest mean validation MAE in this small two-seed screen. Its 0.0247 advantage over dropout 0.1 is smaller than the observed seed variation, so it is only a provisional candidate for later held-out test evaluation, not established improvement.
