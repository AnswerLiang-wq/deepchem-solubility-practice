# DeepChem Day 12 Featurizer Comparison Report

Date: 2026-07-12

## Goal

Compare how two molecular representations change the same Random Forest workflow.

## Results

| Featurizer | Argument type | Feature dim | Train MAE | Valid MAE | Test MAE | Test-train gap | Improvement vs baseline |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ECFP | string_shortcut | 1024 | 0.3262 | 1.3940 | 1.3333 | 1.0071 | 24.92% |
| RDKitDescriptors | featurizer_object | 217 | 0.1594 | 0.6802 | 0.6787 | 0.5193 | 61.78% |

## Best Test MAE

`RDKitDescriptors`

## Interpretation

Changing the molecular representation changes what information the same model can use.

ECFP can be passed as a MoleculeNet string shortcut, while RDKitDescriptors must be passed as a featurizer object in this DeepChem version.

This comparison is a learning exercise on one split and one model, not evidence that one featurizer is universally better.
