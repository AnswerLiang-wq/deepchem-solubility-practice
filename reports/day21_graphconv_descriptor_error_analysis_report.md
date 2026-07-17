# DeepChem Day 21 GraphConv vs Descriptor Error Analysis

Date: 2026-07-14

## Scope

This diagnostic compares one seed-7 GraphConv post-selection reference model with one seed-7 RDKit descriptor Random Forest on the same scaffold test set. It is for molecule-level hypothesis generation, not a new benchmark claim.

## Overall error comparison

- Test molecules: `113`
- GraphConv MAE: `1.2519`
- Descriptor Random Forest MAE: `0.6774`
- GraphConv lower-error molecules: `30`
- Descriptor RF lower-error molecules: `83`
- Error correlation across molecules: `0.2275`
- Overlap among the two models' top-10 errors: `2` molecules

## Error by aromatic-ring group

| Aromatic rings | n | GraphConv MAE | Descriptor RF MAE | GraphConv − descriptor |
| --- | ---: | ---: | ---: | ---: |
| 0 | 24 | 1.310 | 0.709 | 0.600 |
| 1 | 27 | 1.042 | 0.618 | 0.424 |
| 2+ | 62 | 1.321 | 0.691 | 0.630 |

## Largest GraphConv errors

| Rank | SMILES | True | Graph pred | Descriptor pred | Graph abs err | Descriptor abs err |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | `c1cc2cccc3c4cccc5cccc(c(c1)c23)c54` | -8.804 | -4.302 | -7.587 | 4.502 | 1.217 |
| 2 | `CCOc1ccc(cc1)C(C)(C)COCc3cccc(Oc2ccccc2)c3` | -8.600 | -4.135 | -6.452 | 4.465 | 2.148 |
| 3 | `CC(C)C(Nc1ccc(cc1Cl)C(F)(F)F)C(=O)OC(C#N)c2cccc(Oc3ccccc3)c2` | -8.003 | -3.887 | -7.235 | 4.116 | 0.768 |
| 4 | `c1ccc2c(c1)c3cccc4c3c2cc5ccccc54` | -8.230 | -4.425 | -7.511 | 3.805 | 0.719 |
| 5 | `c1ccc2cc3c4cccc5cccc(c3cc2c1)c45` | -8.490 | -4.685 | -7.524 | 3.805 | 0.966 |
| 6 | `O=C1CCCN1` | 1.070 | -2.579 | 0.373 | 3.649 | 0.697 |
| 7 | `c1ccc(cc1)c2ccc(cc2)c3ccccc3` | -7.110 | -3.513 | -6.413 | 3.597 | 0.697 |
| 8 | `c1ccc2c(c1)cc3ccc4cccc5ccc2c3c45` | -8.699 | -5.365 | -7.468 | 3.334 | 1.231 |
| 9 | `CCC(C)C(=O)OC2CC(C)C=C3C=CC(C)C(CCC1CC(O)CC(=O)O1)C23 ` | -6.005 | -2.724 | -4.927 | 3.281 | 1.078 |
| 10 | `O=c2[nH]c1CCCc1c(=O)n2C3CCCCC3` | -4.594 | -1.538 | -1.329 | 3.056 | 3.265 |

## Largest descriptor-RF errors

| Rank | SMILES | True | Graph pred | Descriptor pred | Descriptor abs err | Graph abs err |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | `O=c2[nH]c1CCCc1c(=O)n2C3CCCCC3` | -4.594 | -1.538 | -1.329 | 3.265 | 3.056 |
| 2 | `CCOC(=O)c1ccccc1S(=O)(=O)NN(C=O)c2nc(Cl)cc(OC)n2` | -4.576 | -4.216 | -2.041 | 2.535 | 0.360 |
| 3 | `Cc3cc2nc1c(=O)[nH]c(=O)nc1n(CC(O)C(O)C(O)CO)c2cc3C` | -3.685 | -2.252 | -1.525 | 2.160 | 1.433 |
| 4 | `CCOc1ccc(cc1)C(C)(C)COCc3cccc(Oc2ccccc2)c3` | -8.600 | -4.135 | -6.452 | 2.148 | 4.465 |
| 5 | `ClC1=C(Cl)C(Cl)(C(=C1Cl)Cl)C2(Cl)C(=C(Cl)C(=C2Cl)Cl)Cl` | -7.278 | -4.380 | -9.159 | 1.881 | 2.898 |
| 6 | `O=c2c(C3CCCc4ccccc43)c(O)c1ccccc1o2 ` | -2.840 | -3.381 | -4.650 | 1.810 | 0.541 |
| 7 | `COc1cc(cc(OC)c1O)C6C2C(COC2=O)C(OC4OC3COC(C)OC3C(O)C4O)c7cc5OCOc5cc67` | -3.571 | -3.351 | -1.787 | 1.784 | 0.220 |
| 8 | `CC1CC(C)C(=O)C(C1)C(O)CC2CC(=O)NC(=O)C2 ` | -1.130 | -1.914 | -2.876 | 1.746 | 0.784 |
| 9 | `CN2C(=C(O)c1ccccc1S2(=O)=O)C(=O)Nc3ccccn3 ` | -4.160 | -3.213 | -2.444 | 1.716 | 0.947 |
| 10 | `C1SC(=S)NC1(=O)` | -1.770 | -1.054 | -0.192 | 1.578 | 0.716 |

## Interpretation

On this seed-7 diagnostic, Descriptor RF has lower MAE (0.6774) than GraphConv (1.2519) and lower error on 83 of 113 molecules. The low error correlation (0.2275) and only 2 shared top-10 errors suggest non-identical failure patterns, while Descriptor RF remains lower-error in every broad aromatic-ring group. These observations identify hypotheses worth investigating, but one seed, one dataset, and broad chemistry groups cannot establish a causal mechanism or a general rule.
