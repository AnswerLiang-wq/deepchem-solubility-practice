# DeepChem Day 14 Stability Analysis Report

Date: 2026-07-12

## Question

Are the model scores and descriptor rankings stable across random seeds?

## Experimental control

The Delaney/ESOL dataset, scaffold split, RDKit descriptors, model type, and number of trees are fixed. Only `random_state` changes.

## Per-seed results

| Seed | Train MAE | Valid MAE | Test MAE | Top descriptor | Top importance |
| ---: | ---: | ---: | ---: | --- | ---: |
| 7 | 0.1594 | 0.6802 | 0.6787 | `MolLogP` | 0.787422 |
| 21 | 0.1628 | 0.6968 | 0.6994 | `MolLogP` | 0.788268 |
| 42 | 0.1633 | 0.6897 | 0.7025 | `MolLogP` | 0.788961 |
| 99 | 0.1608 | 0.7013 | 0.6801 | `MolLogP` | 0.788749 |
| 123 | 0.1597 | 0.6875 | 0.6817 | `MolLogP` | 0.789889 |

## Top descriptors by mean importance

| Rank | Descriptor | Mean importance | Std importance |
| ---: | --- | ---: | ---: |
| 1 | `MolLogP` | 0.788658 | 0.000812 |
| 2 | `BertzCT` | 0.037862 | 0.000720 |
| 3 | `MaxPartialCharge` | 0.007826 | 0.000661 |
| 4 | `MolMR` | 0.006799 | 0.000778 |
| 5 | `SMR_VSA10` | 0.006780 | 0.000463 |
| 6 | `MaxAbsPartialCharge` | 0.006318 | 0.000360 |
| 7 | `BCUT2D_MWHI` | 0.004854 | 0.000637 |
| 8 | `qed` | 0.004704 | 0.000239 |
| 9 | `TPSA` | 0.003849 | 0.000546 |
| 10 | `BCUT2D_MWLOW` | 0.003616 | 0.000401 |
| 11 | `BalabanJ` | 0.003591 | 0.000216 |
| 12 | `MinPartialCharge` | 0.003552 | 0.000344 |
| 13 | `BCUT2D_LOGPHI` | 0.003489 | 0.000427 |
| 14 | `FpDensityMorgan1` | 0.003148 | 0.000229 |
| 15 | `MinAbsEStateIndex` | 0.003092 | 0.000196 |

## Interpretation

Repeated seeds show how much model scores and descriptor rankings move under Random Forest randomness.

Small seed-to-seed changes are expected. Stable interpretation requires repeated runs and should still be treated as model-specific evidence, not causality.
