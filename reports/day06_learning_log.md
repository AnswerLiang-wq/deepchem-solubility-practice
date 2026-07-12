# DeepChem Day 6 Learning Log

Date: 2026-07-07

## Status

| Check | Result |
| --- | --- |
| Day 5 reviewed | yes |
| Day 5 script rerun | yes |
| Day 5 JSON checked | yes |
| Comparison script written | yes |
| Comparison script run | yes |
| Comparison report written | yes |
| Comparison JSON created | yes |
| Result JSON target selected | `DeepChem/reports/day06_workflow_comparison.json` |

## What I Ran

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day06_workflow_comparison.py
```

## Result

| Item | TDC | DeepChem |
| --- | --- | --- |
| Dataset | `Caco2_Wang` | five toy molecules |
| Total samples | 910 | 5 |
| Feature | Morgan fingerprint, 1024 bits | CircularFingerprint, 128 features |
| Model | Random Forest | Random Forest via `SklearnModel` |
| Test MAE | 0.3701 | 0.1240 |
| Result scope | real benchmark baseline | toy API workflow |

The two MAE values should not be compared as model quality because they come
from completely different datasets and label meanings.

## What I Compared

| Area | TDC | DeepChem |
| --- | --- | --- |
| Data | real TDC `Caco2_Wang` benchmark | five toy molecules |
| Representation | Morgan fingerprints | DeepChem featurizers |
| Data object | pandas DataFrames plus arrays | `dc.data.NumpyDataset` |
| Model API | direct sklearn | DeepChem `SklearnModel` |
| Metrics | helper functions | DeepChem `Metric` |
| Output style | portfolio benchmark reports | learning JSON/logs |

## Key Takeaway

TDC and DeepChem are not competitors in this learning track. TDC gave me a
benchmark-oriented project. DeepChem is teaching framework abstractions that can
later support richer molecular models.

## Important Caveat

The DeepChem numbers are still toy workflow numbers. They should not be
compared directly with the TDC benchmark metrics.

## Day 6 Answer

Day 6 is complete. The comparison JSON and report were generated, and I can
explain the tradeoff:

```text
TDC is explicit and benchmark-oriented.
DeepChem is abstract and framework-oriented.
```

## Next Step

Day 7 should summarize Week 1 and decide whether to move from toy molecules to
an official DeepChem tutorial or MoleculeNet-style dataset.
