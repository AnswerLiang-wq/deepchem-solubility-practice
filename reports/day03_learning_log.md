# DeepChem Day 3 Learning Log

Date: 2026-07-01

## Status

| Check | Result |
| --- | --- |
| Day 2 reviewed | yes |
| Dataset inspection script written | yes |
| Dataset inspection script run | yes |
| Result JSON created | yes |
| Result JSON target selected | `DeepChem/reports/day03_dataset_inspection_results.json` |
| Main object | `dc.data.NumpyDataset` |
| Main fields | `X`, `y`, `w`, `ids` |

## What I Ran

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day03_dataset_inspection.py
```

## Result

| Item | Value |
| --- | --- |
| DeepChem version | 2.8.0 |
| Reference pandas table | shape `(5, 3)` |
| Full Dataset type | `deepchem.data.datasets.NumpyDataset` |
| Full `X` | shape `(5, 128)`, dtype `float64` |
| Full `y` | shape `(5,)`, dtype `float64` |
| Full `w` | shape `(5,)`, dtype `float32`, all values `1.0` |
| Full `ids` | shape `(5,)`, dtype `object` |
| Train/Test split | 4 / 1 molecules |
| Test ID | `CCN` |

## What I Learned

DeepChem stores model-ready data in a `Dataset` object instead of leaving the
workflow as a pandas table. The object contains:

| Field | Meaning |
| --- | --- |
| `X` | numeric model inputs |
| `y` | labels or targets |
| `w` | sample weights |
| `ids` | sample identifiers |

## TDC Comparison

The TDC project started from pandas DataFrames, where the SMILES string and
label were visible as columns. DeepChem keeps the original identifiers in
`ids`, but the model-facing data lives in arrays. This is cleaner for modeling,
but it requires deliberate inspection when debugging.

## Important Caveat

The Day 3 dataset is still the same five-molecule toy dataset from Day 2. It is
used to learn object structure, not to make chemical or ADMET conclusions.

## Day 3 Answer

Day 3 is complete. A pandas table keeps human-readable columns such as SMILES,
name, and toy label. A DeepChem Dataset stores the model-facing arrays `X`,
`y`, `w`, and `ids`. For debugging a DeepChem workflow, I should inspect those
four fields first.

## Next Step

Day 4 should focus on featurizers: what `CircularFingerprint` produces, how it
relates to Morgan fingerprints, and how a graph-style featurizer differs.
