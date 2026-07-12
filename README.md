# DeepChem Practice Track

This folder is for the next learning track after the completed TDC benchmark
practice project.

## Goal

Learn how DeepChem structures molecular machine learning workflows and compare
its dataset, featurizer, splitter, model, and metric APIs with the TDC +
scikit-learn workflow.

## Why DeepChem Next?

The completed TDC project used:

```text
TDC dataset -> Morgan fingerprints -> scikit-learn baselines -> reports
```

DeepChem can extend this by introducing:

- DeepChem dataset abstractions;
- built-in molecular featurizers;
- dataset splitting utilities;
- graph and neural molecular models;
- benchmark-style workflows for molecular property prediction.

## Starting Principle

Do not start with a large neural model. Start by reproducing a small, readable
baseline workflow and only then move toward graph/neural models.

## Environment Status

Day 1 created an isolated conda environment:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day01_environment_check.py
```

Verified on 2026-06-30:

- Python 3.10.20;
- DeepChem 2.8.0;
- RDKit installed;
- TensorFlow, PyTorch, and JAX intentionally deferred.

## Current Progress

- Day 1: environment and orientation complete.
- Day 2: basic DeepChem workflow complete.
- Day 3: Dataset object inspection complete.
- Day 4: featurizer comparison complete.
- Day 5: first simple model complete.
- Day 6: TDC vs DeepChem workflow comparison complete.
- Day 7: Week 1 summary complete.
- Day 8: official Delaney/ESOL dataset workflow complete.
- Day 9: data diagnostics checklist complete.
- Day 10: metric interpretation and train/test gap analysis complete.
- Day 11: molecule-level error analysis complete.
- Day 12: ECFP vs RDKitDescriptors featurizer comparison complete.
- Day 13: RDKit descriptor feature-importance analysis complete.
- Day 14: stability analysis complete.

## Final 14-Day Result

The learning track reproduced a Delaney/ESOL solubility workflow with a
scaffold split, normalized labels, and Random Forest baselines.

The strongest representation in this learning run was `RDKitDescriptors`:

- ECFP test MAE: `1.3333`;
- RDKitDescriptors test MAE: `0.6787`;
- five-seed RDKitDescriptors test MAE: `0.6885 +/- 0.0103`;
- `MolLogP` was the top descriptor across all five seeds.

These are learning-track results on one dataset and one scaffold split. They
are not a claim of universal featurizer superiority or a final benchmark.

## Reproducibility

Create the environment from `environment.yml`, then run the day scripts with:

```bash
conda activate deepchem-practice
python notebooks/day14_stability_analysis.py
```

Cached datasets and generated Python cache files are excluded by `.gitignore`.

## Proposed First Question

Can I reproduce a small molecular property prediction workflow in DeepChem and
explain how it differs from the TDC + scikit-learn workflow?

## Initial Outputs to Build

- `week1_plan.md`
- `reports/deepchem_starting_notes.md`
- `lessons/day01_environment_orientation.md`
- `reports/day01_learning_log.md`
- `lessons/day02_basic_tutorial.md`
- `notebooks/day02_basic_tutorial.py`
- `reports/day02_learning_log.md`
- `lessons/day03_dataset_inspection.md`
- `notebooks/day03_dataset_inspection.py`
- `reports/day03_learning_log.md`
- `lessons/day04_featurizers.md`
- `notebooks/day04_featurizers.py`
- `reports/day04_learning_log.md`
- `lessons/day05_first_model.md`
- `notebooks/day05_first_model.py`
- `reports/day05_learning_log.md`
- `lessons/day06_tdc_deepchem_comparison.md`
- `notebooks/day06_workflow_comparison.py`
- `reports/day06_learning_log.md`
- `reports/day06_tdc_deepchem_comparison.md`
- `lessons/day07_week1_summary.md`
- `notebooks/day07_week1_summary.py`
- `reports/day07_learning_log.md`
- `reports/day07_week1_summary.md`
- `lessons/day08_official_dataset_workflow.md`
- `notebooks/day08_official_dataset_workflow.py`
- `reports/day08_learning_log.md`
- `reports/day08_official_dataset_results.json`
- `lessons/day09_data_diagnostics.md`
- `notebooks/day09_data_diagnostics.py`
- `reports/day09_learning_log.md`
- `reports/day09_data_diagnostics.json`
- `reports/day09_data_diagnostics_report.md`
- `lessons/day10_metric_interpretation.md`
- `notebooks/day10_metric_interpretation.py`
- `reports/day10_learning_log.md`
- `reports/day10_metric_interpretation.json`
- `reports/day10_metric_interpretation_report.md`
- `lessons/day11_error_analysis.md`
- `notebooks/day11_error_analysis.py`
- `reports/day11_learning_log.md`
- `reports/day11_error_analysis.json`
- `reports/day11_error_analysis_report.md`
- `lessons/day12_featurizer_comparison.md`
- `notebooks/day12_featurizer_comparison.py`
- `reports/day12_learning_log.md`
- `reports/day12_featurizer_comparison.json`
- `reports/day12_featurizer_comparison_report.md`
- `lessons/day13_descriptor_importance.md`
- `notebooks/day13_descriptor_importance.py`
- `reports/day13_learning_log.md`
- `reports/day13_descriptor_importance.json`
- `reports/day13_descriptor_importance_report.md`
- `lessons/day14_stability_analysis.md`
- `notebooks/day14_stability_analysis.py`
- `reports/day14_learning_log.md`
- `reports/day14_stability_analysis.json`
- `reports/day14_stability_analysis_report.md`
- `environment.yml`
- one clean starter script or notebook after environment setup is confirmed

## Relationship to the TDC Project

The TDC project is now the reference point. DeepChem learning should repeatedly
ask:

```text
What is easier in DeepChem?
What is more abstract?
What is harder to debug?
How does the featurization/modeling workflow differ?
```
