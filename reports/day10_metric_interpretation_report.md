# DeepChem Day 10 Model Result Interpretation

Date: 2026-07-12

## Dataset Context

- Dataset: `Delaney / ESOL`
- Task type: `regression`
- Tasks: `['measured log solubility in mols per litre']`
- Featurizer: `ECFP`
- Splitter: `scaffold`
- Transformers: `['NormalizationTransformer']`

## Readiness Checks

- Task defined: `True`
- Three splits present: `True`
- Split alignment passed: `True`
- Same feature dimension: `True`
- Normalization transformer present: `True`
- Original label scale recorded: `True`

## Metric Interpretation

- Baseline test MAE: `1.7759`
- Random Forest train MAE: `0.3262`
- Random Forest valid MAE: `1.3940`
- Random Forest test MAE: `1.3333`
- Absolute test MAE improvement: `0.4426`
- Relative test MAE improvement: `24.92%`
- Valid-train gap: `1.0677` (large)
- Test-train gap: `1.0071` (large)

## Interpretation

The mean baseline asks whether the model beats always predicting the training-set average label.

The Random Forest improves over the baseline on test MAE, so the ECFP features contain useful signal for this task.

The train MAE is much lower than valid/test MAE, so the model fits the training data far better than held-out scaffold splits.

This is a learning result. It supports workflow understanding, not a benchmark or publication claim.
