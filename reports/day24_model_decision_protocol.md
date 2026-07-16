# DeepChem Day 24 Model Decision and Independent-evaluation Protocol

Date: 2026-07-15

## Decision now

For the next independent evaluation, carry forward **RDKitDescriptors + RandomForestRegressor (100 trees)** as the sole selected pipeline. Do not add GraphConv predictions to a linear ensemble, and do not continue GraphConv tuning on the already inspected Delaney split.

This is a local workflow decision for the current learning track—not a universal ranking of representations or models.

## Evidence retained, with its correct scope

| Evidence source | Observation | What it supports | What it does not support |
| --- | --- | --- | --- |
| Day20 | GraphConv dropout=0.2 reference test MAE: `1.2885 ± 0.0633` | Dropout did not make GraphConv competitive in this track. | A pristine unseen-test claim. |
| Day22 | Direct matched-seed reference: Descriptor RF `0.6888 ± 0.0082` versus GraphConv `1.2885 ± 0.0633` | Descriptor RF is the stronger single pipeline here. | Universal algorithm superiority or a chemical mechanism. |
| Day23 | Validation-only selection chose Descriptor RF alone: `0.6938`; best interior blend: `0.7295` | The predefined linear blends do not improve validation MAE. | That all possible ensembles fail. |

## Frozen pipeline

- Featurizer: `RDKitDescriptors`
- Model: `sklearn.ensemble.RandomForestRegressor` with `100` trees
- Seeds for independent evaluation: `[7, 21, 42, 99, 123]`
- Input handling: `replace NaN, +inf, and -inf descriptor entries with 0.0 before fitting or predicting`
- Reporting metric: `mean absolute error on original measured log solubility in mols per litre`
- Recorded software context: DeepChem `2.8.0`, RDKit `2025.03.6`

## Stop rules on the current split

- Do not run more GraphConv architecture, epoch, or dropout searches to chase the historical test result.
- Do not try additional ensemble weights or select an ensemble using the historical test set.
- Do not rewrite a post-selection reference result as an unseen-test performance claim.

## Protocol when new independent labeled data are available

1. **Before prediction, freeze the protocol above.** State the task (`log S` in mol/L), MAE, five seeds, and that no external labels will be used for adjustment.
2. **Audit the incoming data.** Confirm valid SMILES, one label per molecule, matching log-solubility units/definition, no missing labels, and no exact molecular overlap with the development data. Report scaffold novelty or other distribution-shift diagnostics when feasible.
3. **Refit only the frozen pipeline.** Fit the label transformer and the descriptor model using the combined historical train+validation development data; never fit preprocessing on the external evaluation set. Train one model per frozen seed.
4. **Score the external set once.** Untransform predictions, calculate MAE in original log-solubility units for each seed, and report mean, sample standard deviation, range, and per-molecule residuals.
5. **Do not tune after scoring.** If external performance is disappointing, treat that set as consumed for evaluation. Diagnose data shift and start a new development/validation cycle with separate future data rather than optimizing against its labels.

## What to report with any future external result

- exact data provenance and time/version;
- duplicate and unit checks;
- frozen pipeline and software versions;
- all five seed-level MAEs, mean ± sample standard deviation, and range;
- limitations: dataset size, distribution shift, and whether the external set was truly untouched before scoring.

## Current boundary

No new external labeled dataset is present in this workspace. Therefore Day24 makes no new performance claim and intentionally does not train a new model or compute any new test prediction.
