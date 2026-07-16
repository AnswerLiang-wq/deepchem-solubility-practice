# DeepChem Day 22 Error-pattern Stability Report

Date: 2026-07-15

## Scope

This is a five-seed follow-up to Day21. The scaffold split, test molecules, labels, GraphConv architecture, dropout=0.2 setting, descriptor featurizer, and Random Forest size are fixed. Each matched seed trains one GraphConv and one descriptor Random Forest. All errors use original log-solubility units.

The test set was inspected earlier in this learning track, so this is a post-selection reference diagnostic—not a new blind-test generalization claim.

## Per-seed comparison

| Seed | GraphConv MAE | Descriptor RF MAE | Graph − descriptor | Graph wins | Descriptor wins | Shared top-10 errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 1.2519 | 0.6774 | 0.5745 | 30 | 83 | 2 |
| 21 | 1.2371 | 0.6930 | 0.5440 | 40 | 73 | 1 |
| 42 | 1.3972 | 0.6981 | 0.6990 | 35 | 78 | 2 |
| 99 | 1.2813 | 0.6916 | 0.5896 | 32 | 81 | 2 |
| 123 | 1.2752 | 0.6839 | 0.5913 | 38 | 75 | 2 |

## Aggregate results

- GraphConv MAE: `1.2885 ± 0.0633`
- Descriptor RF MAE: `0.6888 ± 0.0082`
- Mean per-molecule error difference (GraphConv − descriptor): `0.5997`
- Molecules where GraphConv has lower error in at least 4/5 seeds: `19`
- Molecules where Descriptor RF has lower error in at least 4/5 seeds: `65`
- Mixed/no stable winner by this descriptive rule: `29`

## Is top-error identity stable?

| Comparison | Mean shared top-10 molecules | Range | Mean Jaccard overlap |
| --- | ---: | --- | ---: |
| GraphConv across seed pairs | 6.00 | 5–7 | 0.433 |
| Descriptor RF across seed pairs | 9.30 | 9–10 | 0.873 |
| GraphConv vs Descriptor RF, matched seeds | 1.80 | 1–2 | 0.099 |

Within-model overlap is the necessary context for cross-model overlap. A low GraphConv-vs-descriptor overlap is more informative when each model's own top-10 set also has reasonable cross-seed stability. These are descriptive overlap summaries, not hypothesis tests.

## Example molecules with stable error direction

### GraphConv lower error in at least 4/5 seeds

| SMILES | GraphConv-win seeds | GraphConv mean abs. error | Descriptor mean abs. error | Graph − descriptor |
| --- | ---: | ---: | ---: | ---: |
| `O=c2[nH]c1CCCc1c(=O)n2C3CCCCC3` | 5/5 | 1.027 | 3.097 | -2.069 |
| `CCOC(=O)c1ccccc1S(=O)(=O)NN(C=O)c2nc(Cl)cc(OC)n2` | 5/5 | 1.044 | 2.429 | -1.384 |
| `COc1cc(cc(OC)c1O)C6C2C(COC2=O)C(OC4OC3COC(C)OC3C(O)C4O)c7cc5OCOc5cc67` | 5/5 | 0.430 | 1.758 | -1.328 |
| `CC1CC(C)C(=O)C(C1)C(O)CC2CC(=O)NC(=O)C2 ` | 5/5 | 0.924 | 1.750 | -0.826 |
| `Cc3cc2nc1c(=O)[nH]c(=O)nc1n(CC(O)C(O)C(O)CO)c2cc3C` | 4/5 | 1.138 | 2.003 | -0.865 |

### Descriptor RF lower error in at least 4/5 seeds

| SMILES | Descriptor-win seeds | GraphConv mean abs. error | Descriptor mean abs. error | Graph − descriptor |
| --- | ---: | ---: | ---: | ---: |
| `c1ccc2c(c1)ccc3c2ccc4c5ccccc5ccc43` | 5/5 | 3.566 | 0.046 | 3.520 |
| `CCOc1ccc(cc1)C(C)(C)COCc3cccc(Oc2ccccc2)c3` | 5/5 | 5.118 | 2.153 | 2.965 |
| `CC(C)C(Nc1ccc(cc1Cl)C(F)(F)F)C(=O)OC(C#N)c2cccc(Oc3ccccc3)c2` | 5/5 | 3.497 | 0.626 | 2.871 |
| `c1ccc(cc1)c2ccc(cc2)c3ccccc3` | 5/5 | 3.511 | 0.680 | 2.831 |
| `c1cc2cccc3c4cccc5cccc(c(c1)c23)c54` | 5/5 | 3.854 | 1.126 | 2.728 |

## Interpretation

Across 5 matched seeds, Descriptor RF has lower mean test MAE (0.6888 ± 0.0082) than GraphConv (1.2885 ± 0.0633). The per-molecule error direction is stable by the at-least-4/5 rule for 19 GraphConv-favored and 65 descriptor-favored molecules. Interpret cross-model top-error overlap only together with each model's within-model top-error stability. Even a persistent error-pattern difference is evidence about this dataset and protocol, not proof of a chemical mechanism, model complementarity in general, or blind-test performance.
