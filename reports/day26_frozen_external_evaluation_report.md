# DeepChem Day 26 Frozen External Evaluation

Date: 2026-07-15

## Locked protocol

The Day24-selected RDKitDescriptors + 100-tree Random Forest pipeline was refit on the combined historical Delaney train+validation development data for five frozen seeds. The historical Delaney test split was not used for refitting. OChemUnseen labels were not used for feature processing, fitting, seed choice, model choice, or filtering; they were revealed only for this one scoring step.

## External data scope

- Prepared OChemUnseen molecules: `2077`
- Label: thermodynamic aqueous `log10(S mol/L)` at pH 7 ± 1 and approximately 300 K
- Delaney connectivity overlap after audit: `0`
- Audit status: `pass_with_endpoint_shift_caveat`

This is a transportability evaluation across data source, chemical space, and endpoint conditions. ESOL is not uniformly pH-controlled, so the score is not a same-assay replication and should not be compared with the historical Delaney MAE as if both test sets were interchangeable.

## Seed-level external results

| Seed | External MAE |
| ---: | ---: |
| 7 | 1.0823 |
| 21 | 1.0714 |
| 42 | 1.0794 |
| 99 | 1.0818 |
| 123 | 1.0816 |

## Summary

- External MAE mean ± sample standard deviation: `1.0793 ± 0.0045`
- External MAE range: `1.0714–1.0823`
- MAE of the five-seed mean prediction (descriptive): `1.0765`
- Mean signed error across seed predictions (`prediction − observed`): `-0.1477`

The seed spread measures Random Forest fitting variability under this frozen pipeline. It does not measure assay uncertainty, chemical-domain uncertainty, or the reliability of any individual molecule's prediction.

## Largest descriptive errors of the five-seed mean prediction

| Rank | SMILES | True logS | Mean prediction | Absolute error | Seed prediction SD |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | `Cc1cn(-c2cc(NC(=O)c3ccc(C)c(Nc4nccc(-c5cccnc5)n4)c3)cc(C(F)(F)F)c2)cn1` | 0.759 | -6.471 | 7.230 | 0.204 |
| 2 | `Nc1ccc(O)c2c1C(=O)c1c(O)cc(Br)c(N)c1C2=O` | -10.772 | -3.585 | 7.187 | 0.080 |
| 3 | `CCCCCCCCCCCCCCCCCC(=O)OCCO` | 0.166 | -6.386 | 6.552 | 0.117 |
| 4 | `C=C(C)C1CCC(C)=CC1c1c(O)cc(CCCCC)cc1O` | 0.783 | -5.764 | 6.547 | 0.062 |
| 5 | `Cc1c(C(=O)NN2CCCCC2)nn(-c2ccc(Cl)cc2Cl)c1-c1ccc(Cl)cc1` | 0.230 | -6.275 | 6.505 | 0.123 |
| 6 | `CC(C)C(CO)Nc1nc(Nc2cccc(Cl)c2)c2ncn(C(C)C)c2n1` | 0.967 | -4.923 | 5.890 | 0.118 |
| 7 | `CC(C)OC(=O)CCCC=CCC1C(O)CC(O)C1CCC(O)CCc1ccccc1` | 0.985 | -4.888 | 5.872 | 0.024 |
| 8 | `O=C(c1ccc(OCC[NH+]2CCCCC2)cc1)c1c(-c2ccc(O)cc2)sc2cc(O)ccc12` | 0.507 | -5.351 | 5.859 | 0.119 |
| 9 | `CCCCCCCCC=CCCCCCCCC[NH3+]` | -1.080 | -6.605 | 5.525 | 0.087 |
| 10 | `CCCCC(C)(O)CC=CC1C(O)CC(=O)C1CCCCCCC(=O)OC` | 0.625 | -4.758 | 5.383 | 0.093 |

## Decision boundary

This external set is now consumed for evaluation. No hyperparameter, descriptor rule, seed, filtering threshold, or ensemble choice may be changed using these labels while retaining an independent-evaluation claim. Any new model-development cycle needs separate development/validation data and another untouched future evaluation set.
