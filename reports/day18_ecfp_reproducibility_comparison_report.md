# DeepChem Day 18 Repeated ECFP and Pipeline Comparison

Date: 2026-07-14

## Question

After accounting for seed variation, what can this learning project say about the ECFP, RDKit descriptor, and GraphConv pipelines?

## ECFP + Random Forest: per-seed results

| Seed | Train MAE | Valid MAE | Test MAE | Test − Train |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 0.3262 | 1.3940 | 1.3333 | 1.0071 |
| 21 | 0.3261 | 1.4141 | 1.3223 | 0.9962 |
| 42 | 0.3278 | 1.4076 | 1.3117 | 0.9839 |
| 99 | 0.3236 | 1.4039 | 1.2997 | 0.9761 |
| 123 | 0.3216 | 1.3925 | 1.2994 | 0.9778 |

## Controlled pipeline comparison

| Pipeline | Test MAE mean | Sample std | Range | Mean test−train gap |
| --- | ---: | ---: | --- | ---: |
| ECFP + Random Forest (100 trees) | 1.3133 | 0.0147 | 1.2994–1.3333 | 0.9882 |
| RDKitDescriptors + Random Forest (100 trees) | 0.6885 | 0.0115 | 0.6787–0.7025 | 0.5273 |
| GraphConv (2×64, 20 epochs) | 1.3157 | 0.0606 | 1.2312–1.3839 | 0.3974 |

## Interpretation

Within this fixed Delaney/ESOL scaffold-split exercise, RDKitDescriptors + Random Forest (100 trees) has the lowest repeated-run mean test MAE (0.6885). ECFP + Random Forest (1.3133 ± 0.0147) and GraphConv (1.3157 ± 0.0606) should be compared as distributions, not by their best individual run.

This comparison changes both representation and model family for GraphConv versus the Random Forest pipelines. It supports a local workflow choice for this dataset and setup, not a universal ranking of molecular representations or algorithms.
