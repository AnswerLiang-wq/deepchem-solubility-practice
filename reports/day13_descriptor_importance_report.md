# DeepChem Day 13 Descriptor Importance Report

Date: 2026-07-12

## Question

Which RDKit descriptor columns does this Random Forest use most strongly?

## Model context

- Dataset: `Delaney / ESOL`
- Splitter: `scaffold`
- Feature count: `217`
- Test MAE: `0.6787`

## Top descriptors

| Rank | Feature index | Descriptor | Importance |
| ---: | ---: | --- | ---: |
| 1 | 55 | `MolLogP` | 0.787422 |
| 2 | 10 | `BertzCT` | 0.037970 |
| 3 | 50 | `MaxPartialCharge` | 0.007696 |
| 4 | 98 | `SMR_VSA10` | 0.007463 |
| 5 | 56 | `MolMR` | 0.006896 |
| 6 | 48 | `MaxAbsPartialCharge` | 0.006112 |
| 7 | 7 | `BCUT2D_MWHI` | 0.005022 |
| 8 | 216 | `qed` | 0.004605 |
| 9 | 8 | `BCUT2D_MWLOW` | 0.003923 |
| 10 | 54 | `MinPartialCharge` | 0.003771 |
| 11 | 3 | `BCUT2D_LOGPHI` | 0.003546 |
| 12 | 120 | `TPSA` | 0.003469 |
| 13 | 51 | `MinAbsEStateIndex` | 0.003467 |
| 14 | 9 | `BalabanJ` | 0.003235 |
| 15 | 35 | `FpDensityMorgan1` | 0.003007 |

## Interpretation

The model relies most on a small set of descriptor columns in this fitted forest, which helps connect model inputs to chemical properties.

Random Forest impurity importance is a model-specific association, not proof that a descriptor causes solubility. Correlated descriptors can share or distort importance.
