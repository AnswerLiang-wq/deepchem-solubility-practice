# DeepChem Day 5 Learning Log

Date: 2026-07-01

## Status

| Check | Result |
| --- | --- |
| Day 4 reviewed | yes |
| Model script written | yes |
| Model script run | yes |
| Result JSON created | yes |
| Result JSON target selected | `DeepChem/reports/day05_first_model_results.json` |
| Primary model | `SklearnModel(RandomForestRegressor)` |
| Feature representation | `CircularFingerprint(size=128)` |
| Metric | mean absolute error |

## What I Ran

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day05_first_model.py
```

## Result

| Item | Value |
| --- | --- |
| DeepChem version | 2.8.0 |
| Full dataset | 5 molecules, `X=(5, 128)` |
| Train/Test split | 4 / 1 molecules |
| Test molecule | `CCN` / ethylamine |
| Mean baseline test MAE | 0.2000 |
| Random forest test MAE | 0.1240 |
| Result file | `DeepChem/reports/day05_first_model_results.json` |

The random forest predicted the toy label for `CCN` as `0.2740`; the artificial
true label was `0.1500`, so the absolute error was `0.1240`.

## What I Learned

DeepChem can wrap a scikit-learn estimator with `dc.models.SklearnModel`. The
estimator is familiar, but the interface changes:

```text
fit(Dataset)
predict(Dataset)
evaluate(Dataset, [Metric])
```

This is the main modeling shift from the TDC project. The model no longer sees
separate pandas columns or standalone arrays at the top level; it receives a
DeepChem Dataset.

## Important Caveat

The Day 5 data still uses five toy molecules and artificial labels. The metric
is a workflow check, not a real chemical, ADMET, or benchmark result.

## Day 5 Answer

Day 5 is complete. I trained a `RandomForestRegressor` through DeepChem's
`SklearnModel` wrapper, evaluated it with DeepChem's `Metric` interface, and
saved metrics plus predictions to JSON. The main learning is the modeling
interface, not the numeric score.

## Next Step

Day 6 should compare the TDC + scikit-learn workflow and the DeepChem workflow
side by side.
