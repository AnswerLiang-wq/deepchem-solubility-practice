# DeepChem Starting Notes

Date: 2026.6.29

## Why Start DeepChem?

The TDC practice track built confidence with a small benchmark workflow:

```text
load dataset -> featurize molecules -> train baselines -> evaluate -> report
```

DeepChem is a natural next step because it is designed around molecular machine
learning workflows and can introduce more specialized featurizers, dataset
objects, splitters, and model APIs.

## What I Should Compare Against TDC

| Question | TDC Practice Reference | DeepChem Question |
| --- | --- | --- |
| Dataset loading | `TDC ADME.get_split()` | How does DeepChem load tutorial datasets? |
| Data object | pandas DataFrames | What does a DeepChem dataset object contain? |
| Features | Morgan fingerprints via RDKit helper | Which featurizers are built in? |
| Model | scikit-learn Random Forest | Which simple DeepChem models are easiest first? |
| Metrics | MAE, RMSE, R2 | How does DeepChem define/evaluate metrics? |
| Reporting | Markdown summaries | How should DeepChem results be reported? |

## First DeepChem Learning Rule

Do not begin with a complicated graph neural network. Begin with the smallest
official tutorial or example that runs reliably, then build up.

## Open Questions

- Which installation route is most reliable on this machine?
- Which DeepChem tutorial should be the first hands-on script?
- Can the TDC `Caco2_Wang` task be mirrored in DeepChem, or should I start with
  a DeepChem-native dataset?
- How much does DeepChem hide compared with the explicit TDC + scikit-learn
  workflow?

## Immediate Next Step

Before writing code, check the DeepChem installation path and choose a small
official tutorial to reproduce.
