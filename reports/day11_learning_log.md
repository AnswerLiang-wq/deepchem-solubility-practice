# DeepChem Day 11 Learning Log

Date: 2026-07-12

## Status

| Check | Result |
| --- | --- |
| Day 10 reviewed | yes |
| Day 11 topic selected | error analysis |
| Script target | `DeepChem/notebooks/day11_error_analysis.py` |
| JSON output target | `DeepChem/reports/day11_error_analysis.json` |
| Markdown output target | `DeepChem/reports/day11_error_analysis_report.md` |
| Script run | yes |
| JSON validated | yes |
| Test samples | 113 |
| Test MAE | 1.3333 |
| Median absolute error | 0.9294 |
| Max absolute error | 4.7595 |
| Overpredicted / underpredicted | 71 / 42 |

## Core Idea

Average MAE is useful, but it hides individual failures.

Day 11 trains the same Day 8 Random Forest and inspects every test molecule's
prediction error. The goal is to identify the largest absolute errors and begin
asking why those molecules may be difficult.

## What I Should Learn

1. Absolute error measures prediction size regardless of direction.
2. Signed error tells me whether the model overpredicts or underpredicts.
3. Worst-error molecules are useful for diagnosis, not for overclaiming.
4. Descriptor summaries can suggest hypotheses, but they do not prove mechanism.

## Day 11 Answer

Do not stop at one MAE number. Inspect molecule-level predictions and identify
where the model is least reliable.

## Result

The largest test error is an overprediction: the true log solubility is very
low, but the model predicts it as much more soluble.

The worst 15 molecules have higher average LogP and lower average TPSA than the
overall test set. This suggests a possible pattern around hydrophobic molecules,
but it remains an exploratory hypothesis rather than a chemical mechanism.
