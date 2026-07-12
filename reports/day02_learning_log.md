# DeepChem Day 2 Learning Log

Date: 2026-06-30

## Status

| Check | Result |
| --- | --- |
| DeepChem environment available | yes |
| Basic workflow script written | yes |
| Basic workflow script run | yes |
| Results JSON created | yes |
| Toy molecule dataset defined | yes |
| Featurizer selected | `dc.feat.CircularFingerprint(size=128)` |
| Splitter selected | `dc.splits.RandomSplitter` |
| Model selected | `dc.models.SklearnModel(RandomForestRegressor)` |
| Metric selected | `dc.metrics.Metric(mean_absolute_error)` |

## What I Ran

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day02_basic_tutorial.py
```

## Result

| Item | Value |
| --- | --- |
| DeepChem version | 2.8.0 |
| Full dataset shape | `X=(5, 128)`, `y=(5,)`, `w=(5,)` |
| Train/Test split | 4 / 1 molecules |
| Test molecule | `CCN` / ethylamine |
| Train MAE | 0.0995 |
| Test MAE | 0.1240 |
| Result file | `DeepChem/reports/day02_basic_tutorial_results.json` |

## Workflow I Learned

```text
SMILES strings
-> CircularFingerprint
-> NumpyDataset
-> RandomSplitter
-> SklearnModel
-> Metric/evaluate
```

## TDC Comparison

| TDC project | DeepChem Day 2 equivalent |
| --- | --- |
| `Drug` SMILES column | `ids` plus input SMILES array |
| custom Morgan fingerprint helper | `dc.feat.CircularFingerprint` |
| pandas DataFrames | `dc.data.NumpyDataset` |
| manual/scikit-learn split | `dc.splits.RandomSplitter` |
| direct `RandomForestRegressor` | `dc.models.SklearnModel` wrapper |
| direct sklearn metric functions | `dc.metrics.Metric` plus `model.evaluate` |

## Key Takeaway

DeepChem organizes the whole molecular ML workflow into library objects. This
can make workflow code shorter and more consistent, but it also means I need to
inspect object contents carefully. The most important Day 2 object is
`NumpyDataset`, because it shows how DeepChem packages features, labels,
weights, and IDs together.

## Important Caveat

The Day 2 dataset uses five molecules and artificial labels. The MAE is only a
smoke-test result. It is not a scientific benchmark, not an ADMET model, and not
a chemical conclusion.

## Day 2 Answer

Day 2 is complete. I can now explain the first DeepChem workflow as a sequence
of objects: SMILES input, featurizer, Dataset, splitter, model wrapper, and
metric. The most important difference from the TDC project is that DeepChem
packages workflow state into Dataset/model/metric abstractions rather than
leaving everything as pandas DataFrames plus standalone sklearn calls.

## Next Step

Day 3 should inspect the resulting dataset objects more deeply:

- `dataset.X`;
- `dataset.y`;
- `dataset.w`;
- `dataset.ids`;
- train/test object types and shapes.
