# DeepChem Day 25 Research Model Card

Date: 2026-07-15

## Model identity and status

- Name: `Delaney descriptor Random Forest research candidate`
- Status: **frozen for next independent evaluation; not externally validated**
- Target: `measured log solubility in mols per litre (log S)`
- Input: `one valid molecular SMILES per record`
- Output: `predicted log S on the original measured log-solubility scale; report all five seed predictions or their mean and spread`

## Intended use

- Teaching and research demonstration of a reproducible molecular-property prediction workflow.
- A single frozen candidate for a future, separately sourced, labeled external evaluation after the Day24 data audit.
- Comparison of seed-level predictions and errors in the same measured log-solubility task definition.

## Out-of-scope use

- Clinical, therapeutic, safety, regulatory, or patient-specific decision making.
- A claim of accurate solubility prediction for arbitrary chemicals, drug-like libraries, or new chemical domains.
- Selection of compounds for experiments without independent domain review and prospective validation.
- A universal statement that RDKit descriptors or Random Forests are superior to graph neural networks.

## Frozen implementation

- Featurizer: `RDKitDescriptors`
- Estimator: `RandomForestRegressor(n_estimators=100, n_jobs=-1)`
- Random seeds: `[7, 21, 42, 99, 123]`
- Non-finite descriptor handling: `replace NaN, +inf, and -inf descriptor entries with 0.0 before fitting or predicting`
- Reported metric: `mean absolute error on original measured log solubility in mols per litre`
- Software context: DeepChem `2.8.0`, RDKit `2025.03.6`

## Historical reference evidence

These values document the learning-track development history. They are not external-validation results, because the historical test split was inspected during prior lessons.

| Evidence | Result | Correct interpretation |
| --- | --- | --- |
| Direct five-seed reference comparison | Descriptor RF test MAE `0.6888 ± 0.0082`; GraphConv `1.2885 ± 0.0633` | Supports this local pipeline choice. |
| Validation-only blend screen | Descriptor RF endpoint `0.6938`; best interior blend `0.7295` | Does not support the predefined linear blends. |

## Claims audit

### Claims supported by the current evidence

- Within this fixed Delaney/ESOL scaffold-split learning workflow, the repeated descriptor Random Forest reference had lower observed MAE than the tested GraphConv configuration.
- The predefined validation-only linear blends did not improve on the Descriptor RF endpoint in this workflow.
- The frozen descriptor-RF pipeline is the appropriate single candidate to carry into the next independent evaluation.

### Claims not supported by the current evidence

- The reported historical test MAE is a pristine unseen-test or external-validation result.
- The model generalizes accurately to arbitrary new chemical spaces or solubility assays.
- GraphConv, graph neural networks, or molecular ensembles are generally ineffective.
- The output is sufficiently reliable for a real-world compound, therapeutic, or regulatory decision without independent review and validation.

## Key limitations

- One small public dataset and one historical scaffold split; split-specific results may not transfer.
- The validation split helped select dropout earlier, and the historical test split was viewed during the learning track.
- Five seeds measure only part of the pipeline's stochastic variation; they do not establish population-level uncertainty.
- No external labeled data, prospective experiment, or domain-shift evaluation has yet been performed.
- Descriptor-RF predictions can be unreliable for structures or assay conditions unlike the development data.

## Release gate for any new performance claim

- Use a separately sourced labeled dataset that was not used for training, feature choice, weight choice, seed choice, or model selection.
- Before scoring, audit SMILES validity, target/units, missing labels, exact molecular overlap, and distribution or scaffold shift.
- Refit only the frozen pipeline on the historical train+validation development data; do not fit any transformer or model on external labels.
- Report all five seed-level MAEs in original units, their mean ± sample standard deviation and range, plus residuals and limitations.
- If the external result motivates a change, regard that set as consumed and start a new development/validation cycle rather than tuning on it.

## Current boundary

This is a research documentation artifact. It does not make clinical, therapeutic, safety, regulatory, or experimental decision claims, and it does not replace independent external validation.
