# DeepChem Day 11 Error Analysis Report

Date: 2026-07-12

## Goal

Move from average MAE to molecule-level error inspection.

## Summary

- Test samples: `113`
- Test MAE recomputed from predictions: `1.3333`
- Median absolute error: `0.9294`
- Max absolute error: `4.7595`
- Overpredicted molecules: `71`
- Underpredicted molecules: `42`

## Top Test Errors

| Rank | SMILES | True | Predicted | Abs Error | Direction |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | `CCOc1ccc(cc1)C(C)(C)COCc3cccc(Oc2ccccc2)c3` | -8.600 | -3.841 | 4.759 | overpredicted_solubility |
| 2 | `c1cc2cccc3c4cccc5cccc(c(c1)c23)c54` | -8.804 | -4.054 | 4.750 | overpredicted_solubility |
| 3 | `c1ccc2cc3c4cccc5cccc(c3cc2c1)c45` | -8.490 | -3.932 | 4.558 | overpredicted_solubility |
| 4 | `CC(C)C(Nc1ccc(cc1Cl)C(F)(F)F)C(=O)OC(C#N)c2cccc(Oc3ccccc3)c2` | -8.003 | -4.105 | 3.898 | overpredicted_solubility |
| 5 | `CN2C(=C(O)c1ccccc1S2(=O)=O)C(=O)Nc3ccccn3 ` | -4.160 | -0.280 | 3.880 | overpredicted_solubility |
| 6 | `ClC(Cl)=C(c1ccc(Cl)cc1)c2ccc(Cl)cc2` | -6.900 | -3.265 | 3.635 | overpredicted_solubility |
| 7 | `C1C(O)CCC2(C)CC3CCC4(C)C5(C)CC6OCC(C)CC6OC5CC4C3C=C21` | -7.320 | -3.720 | 3.600 | overpredicted_solubility |
| 8 | `c1ccc2c(c1)c3cccc4c3c2cc5ccccc54` | -8.230 | -4.836 | 3.394 | overpredicted_solubility |
| 9 | `O=C1CCCN1` | 1.070 | -2.183 | 3.253 | underpredicted_solubility |
| 10 | `c1ccc(cc1)c2ccc(cc2)c3ccccc3` | -7.110 | -3.975 | 3.135 | overpredicted_solubility |

## Descriptor Comparison

| Group | Mean MW | Mean LogP | Mean TPSA | Mean heavy atoms | Mean rings |
| --- | ---: | ---: | ---: | ---: | ---: |
| All test | 270.74 | 2.55 | 54.24 | 18.75 | 2.77 |
| Worst 15 | 280.16 | 4.48 | 25.23 | 20.27 | 3.33 |

## Interpretation

Average MAE hides molecule-level failures; inspecting the largest errors shows where the model is least reliable.

This error analysis suggests hypotheses about difficult molecules, but it does not prove a chemical mechanism.
