# DeepChem Day 9 Data Diagnostics Report

Date: 2026-07-12

## Source

`DeepChem/reports/day08_official_dataset_results.json`

## Dataset Identity

- Loader: `dc.molnet.load_delaney`
- Dataset: `Delaney / ESOL`
- Task type: `regression`
- Tasks: `['measured log solubility in mols per litre']`
- Featurizer: `ECFP`
- Splitter: `scaffold`
- Transformers: `['NormalizationTransformer']`

## Split Alignment

| Split | n_samples | X rows | y rows | w rows | ids rows | aligned |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| train | 902 | 902 | 902 | 902 | 902 | yes |
| valid | 113 | 113 | 113 | 113 | 113 | yes |
| test | 113 | 113 | 113 | 113 | 113 | yes |

## Checklist

- Task defined: `True`
- Three splits present: `True`
- Same feature dimension across splits: `True`
- Feature dimensions: `{'train': 1024, 'valid': 1024, 'test': 1024}`
- Normalization transformer present: `True`
- Original label scale recorded: `True`
- Primary model beats baseline: `True`

## Metric Snapshot

- Baseline test MAE: `1.7759`
- Random Forest train MAE: `0.3262`
- Random Forest valid MAE: `1.3940`
- Random Forest test MAE: `1.3333`
- Test MAE improvement over baseline: `0.4426`
- Valid-train MAE gap: `1.0677`
- Test-train MAE gap: `1.0071`

## Interpretation

The Day 8 data flow is internally consistent: task, split shapes, feature dimensions, transformers, and original label scale are recorded.

The Random Forest improves over the mean baseline on test MAE, but the train/test gap suggests this is still only a learning baseline.

Before interpreting a model score, inspect task identity, split sizes, X/y/w/ids alignment, transformer effects, and metric scale.
