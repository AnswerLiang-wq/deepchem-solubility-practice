# DeepChem Solubility Practice

A 26-step molecular machine-learning study that progresses from DeepChem data
abstractions and classical fingerprints to GraphConv reproducibility, controlled
model selection, error analysis, protocol freezing, and a one-time external
transportability evaluation.

This is an educational research project. Its purpose is to demonstrate a
reproducible experimental workflow and honest claim boundaries, not to establish
a universal solubility benchmark or support experimental, clinical, or safety
decisions.

## What This Project Demonstrates

- DeepChem `Dataset`, featurizer, splitter, transformer, metric, and model APIs;
- scaffold-split molecular-property evaluation on Delaney/ESOL;
- ECFP, RDKit descriptor, and GraphConv pipelines;
- five-seed reproducibility rather than best-run reporting;
- validation-only tuning and matched-seed comparisons;
- molecule-level error analysis and error-pattern stability;
- validation-only ensemble screening with endpoint candidates included;
- model-card, claim-audit, and frozen external-evaluation protocols;
- RDKit parsing, connectivity deduplication, overlap checks, and provenance
  auditing for independent labeled data.

## Study Map

| Stage | Days | Main outcome |
| --- | ---: | --- |
| Foundations | 1-7 | Environment, DeepChem workflow, datasets, featurizers, first models, and comparison with the earlier TDC workflow |
| Classical solubility workflow | 8-14 | Delaney/ESOL scaffold split, diagnostics, metrics, errors, ECFP versus descriptors, feature importance, and five-seed stability |
| Graph neural network entry | 15-18 | TensorFlow GraphConv backend audit, graph-object checks, first GraphConv model, and controlled repeated-run comparison |
| Selection and diagnostics | 19-23 | Validation-only dropout screen, post-selection reference evaluation, per-molecule failures, stability checks, and ensemble screening |
| Freeze and external evaluation | 24-26 | Frozen Descriptor RF protocol, model card, OChemUnseen intake audit, and one-time external transportability evaluation |

Every stage has a lesson in [`lessons/`](lessons), executable code in
[`notebooks/`](notebooks), and saved evidence in [`reports/`](reports).

## Key Results

All Delaney values below use the fixed DeepChem scaffold split and report MAE on
the original measured log-solubility scale. Mean +/- values are over the five
seeds `7, 21, 42, 99, 123`.

| Pipeline | Evaluation role | Test/external MAE |
| --- | --- | ---: |
| RDKitDescriptors + Random Forest | Day14 repeated Delaney reference | `0.6885 +/- 0.0115` |
| ECFP + Random Forest | Day18 repeated Delaney reference | `1.3133 +/- 0.0147` |
| GraphConv, dropout `0.0` | Day17 repeated Delaney reference | `1.3157 +/- 0.0606` |
| GraphConv, dropout `0.2` | Day20 post-selection Delaney reference | `1.2885 +/- 0.0633` |
| Frozen RDKitDescriptors + Random Forest | Day26 OChemUnseen external transportability | `1.0793 +/- 0.0045` |

These rows are not a single leaderboard. In particular, OChemUnseen comes from
a different source and uses thermodynamic solubility at pH 7 +/- 1 and
approximately 300 K, while ESOL is not governed by one uniform pH protocol.

Within the fixed local exercise, RDKitDescriptors + Random Forest was retained
as the sole frozen candidate. A validation-only linear-ensemble screen did not
support adding GraphConv predictions.

## External Evaluation

Day26 downloaded and audited the public OChemUnseen source before any frozen
model prediction was inspected.

- source rows: `2,251`;
- one unparseable SMILES excluded;
- `93` rows from `42` duplicate connectivity groups excluded;
- `80` Delaney connectivity overlaps excluded;
- prepared external records: `2,077`;
- remaining Delaney connectivity overlap: `0`;
- shared nonempty Murcko scaffolds: `97`;
- audit status: `pass_with_endpoint_shift_caveat`.

The frozen Descriptor RF was refit on historical Delaney train + validation
only. The historical test split was not added to the refit, and external labels
were not used for preprocessing, fitting, seed choice, model choice, or
filtering. The score therefore measures transportability under source,
chemical-space, and endpoint shift, not same-assay replication.

OChemUnseen is now consumed for this project. Its labels cannot be used for
further tuning while retaining an independent-evaluation claim.

Key evidence:

- [Day24 frozen decision protocol](reports/day24_model_decision_protocol.md)
- [Day25 model card](reports/day25_descriptor_rf_model_card.md)
- [Day26 intake audit](reports/day26_external_data_audit_report.md)
- [Day26 frozen evaluation](reports/day26_frozen_external_evaluation_report.md)
- [Day26 learning log](reports/day26_learning_log.md)

## Environment

The recorded runtime is:

- Python `3.10.20`;
- DeepChem `2.8.0`;
- TensorFlow `2.15.0` for GraphConv;
- RDKit `2025.03.6` in the final external audit;
- scikit-learn Random Forest baselines.

PyTorch and JAX are not required for this repository. DeepChem may print
optional-backend warnings when they are absent.

Create the environment from the repository root:

```bash
conda env create -f environment.yml
conda activate deepchem-practice
```

## Reproducing the Workflow

Representative commands are:

```bash
python notebooks/day08_official_dataset_workflow.py
python notebooks/day14_stability_analysis.py
python notebooks/day15_gnn_backend_graph_check.py
python notebooks/day17_graphconv_reproducibility.py
python notebooks/day18_ecfp_reproducibility_comparison.py
```

Day26 additionally requires the public OChemUnseen source file. Follow
[`DATA_SOURCES.md`](DATA_SOURCES.md), verify its checksum, and then run:

```bash
python notebooks/day26_external_data_audit.py
python notebooks/day26_frozen_external_evaluation.py
```

Rerunning Day26 reproduces an archived experiment; it does not create a new
independent evaluation because the external labels have already been inspected
in this project.

Downloaded datasets, DeepChem caches, model checkpoints, local environment
files, and Python caches are excluded from version control.

## Repository Layout

```text
.
├── DATA_SOURCES.md       # Provenance, licensing, checksum, and download notes
├── environment.yml       # Reproducible conda environment
├── lessons/              # Day-by-day concepts and self-test questions
├── notebooks/            # Executable Python workflows
├── reports/              # Metrics, audits, model card, and saved diagnostics
└── week1_plan.md         # Original foundation-stage plan
```

## Claim Boundary

The historical Delaney test split was inspected repeatedly during the learning
track, so Days16-23 are described as reference or post-selection diagnostics,
not pristine unseen-test evidence. Day26 is externally disjoint at the
connectivity level but still has scaffold overlap and a material endpoint
shift. No result here supports universal representation superiority or direct
experimental use without additional validation.

## License

Original repository code is released under the [MIT License](LICENSE).
Third-party datasets and derived data artifacts remain subject to the source
terms documented in [`DATA_SOURCES.md`](DATA_SOURCES.md).

## Relationship to the TDC Project

The earlier TDC project used Morgan fingerprints and scikit-learn baselines.
This repository extends that foundation with DeepChem abstractions, graph
models, stricter repeated-run comparisons, explicit release gates, and an
audited external evaluation.
