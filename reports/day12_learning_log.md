# DeepChem Day 12 Learning Log

Date: 2026-07-12

## Status

| Check | Result |
| --- | --- |
| Day 11 reviewed | yes |
| Day 12 topic selected | featurizer comparison |
| Featurizers | `ECFP`, `RDKitDescriptors` |
| Script target | `DeepChem/notebooks/day12_featurizer_comparison.py` |
| JSON output target | `DeepChem/reports/day12_featurizer_comparison.json` |
| Markdown output target | `DeepChem/reports/day12_featurizer_comparison_report.md` |
| Script run | yes |
| JSON validated | yes |
| ECFP feature dim | 1024 |
| RDKitDescriptors feature dim | 217 |
| ECFP Random Forest test MAE | 1.3333 |
| RDKitDescriptors Random Forest test MAE | 0.6787 |
| Best test MAE in this run | `RDKitDescriptors` |

## Core Idea

The same model can behave differently when the molecular representation changes.

Day 12 compares:

```text
ECFP fingerprint features
RDKit descriptor features
```

## API Lesson

`ECFP` can be passed to `load_delaney` as a string shortcut.

`RDKitDescriptors` must be passed as:

```python
dc.feat.RDKitDescriptors()
```

in this DeepChem environment.

## What I Should Learn

1. A featurizer controls what information the model receives.
2. Feature dimension is part of the model setup.
3. A lower test MAE on one split does not prove universal superiority.
4. API shortcuts and featurizer objects are not the same thing.

## Day 12 Answer

Changing the featurizer changes the model input. Compare feature dimensions,
baseline improvement, held-out MAE, and train/test gap before claiming one
representation is better.

## Result

On this Delaney/ESOL scaffold split with the same Random Forest setup,
`RDKitDescriptors` achieved a lower test MAE than `ECFP`.

This is a useful learning result because Delaney/ESOL is a solubility task, and
RDKit descriptors expose physicochemical properties directly. It is not proof
that descriptor features are universally better.
