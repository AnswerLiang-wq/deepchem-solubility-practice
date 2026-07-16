"""Day 24: freeze a model choice and an independent-evaluation protocol."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


SEEDS = [7, 21, 42, 99, 123]


def load_json(path: Path) -> dict[str, Any]:
    """Load one prior learning-track report with a clear error if it is absent."""
    if not path.exists():
        raise FileNotFoundError(f"Required prior report is missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def render_markdown(report: dict[str, Any]) -> str:
    """Render the frozen decision and pre-registered next-evaluation plan."""
    evidence = report["evidence"]
    frozen = report["frozen_pipeline"]
    return "\n".join(
        [
            "# DeepChem Day 24 Model Decision and Independent-evaluation Protocol",
            "",
            f"Date: {report['date']}",
            "",
            "## Decision now",
            "",
            "For the next independent evaluation, carry forward **RDKitDescriptors + RandomForestRegressor (100 trees)** as the sole selected pipeline. Do not add GraphConv predictions to a linear ensemble, and do not continue GraphConv tuning on the already inspected Delaney split.",
            "",
            "This is a local workflow decision for the current learning track—not a universal ranking of representations or models.",
            "",
            "## Evidence retained, with its correct scope",
            "",
            "| Evidence source | Observation | What it supports | What it does not support |",
            "| --- | --- | --- | --- |",
            "| Day20 | GraphConv dropout=0.2 reference test MAE: "
            f"`{evidence['day20_graphconv']['test_mae_mean']:.4f} ± {evidence['day20_graphconv']['test_mae_sample_std']:.4f}` | "
            "Dropout did not make GraphConv competitive in this track. | A pristine unseen-test claim. |",
            "| Day22 | Direct matched-seed reference: Descriptor RF "
            f"`{evidence['day22_direct_comparison']['descriptor_rf_test_mae_mean']:.4f} ± {evidence['day22_direct_comparison']['descriptor_rf_test_mae_sample_std']:.4f}` versus GraphConv "
            f"`{evidence['day22_direct_comparison']['graphconv_test_mae_mean']:.4f} ± {evidence['day22_direct_comparison']['graphconv_test_mae_sample_std']:.4f}` | "
            "Descriptor RF is the stronger single pipeline here. | Universal algorithm superiority or a chemical mechanism. |",
            "| Day23 | Validation-only selection chose Descriptor RF alone: "
            f"`{evidence['day23_validation_selection']['selected_validation_mae_mean']:.4f}`; best interior blend: "
            f"`{evidence['day23_validation_selection']['best_interior_validation_mae_mean']:.4f}` | "
            "The predefined linear blends do not improve validation MAE. | That all possible ensembles fail. |",
            "",
            "## Frozen pipeline",
            "",
            f"- Featurizer: `{frozen['featurizer']}`",
            f"- Model: `{frozen['model_class']}` with `{frozen['n_estimators']}` trees",
            f"- Seeds for independent evaluation: `{frozen['seeds']}`",
            f"- Input handling: `{frozen['nonfinite_descriptor_handling']}`",
            f"- Reporting metric: `{frozen['metric']}`",
            f"- Recorded software context: DeepChem `{frozen['deepchem_version']}`, RDKit `{frozen['rdkit_version']}`",
            "",
            "## Stop rules on the current split",
            "",
            "- Do not run more GraphConv architecture, epoch, or dropout searches to chase the historical test result.",
            "- Do not try additional ensemble weights or select an ensemble using the historical test set.",
            "- Do not rewrite a post-selection reference result as an unseen-test performance claim.",
            "",
            "## Protocol when new independent labeled data are available",
            "",
            "1. **Before prediction, freeze the protocol above.** State the task (`log S` in mol/L), MAE, five seeds, and that no external labels will be used for adjustment.",
            "2. **Audit the incoming data.** Confirm valid SMILES, one label per molecule, matching log-solubility units/definition, no missing labels, and no exact molecular overlap with the development data. Report scaffold novelty or other distribution-shift diagnostics when feasible.",
            "3. **Refit only the frozen pipeline.** Fit the label transformer and the descriptor model using the combined historical train+validation development data; never fit preprocessing on the external evaluation set. Train one model per frozen seed.",
            "4. **Score the external set once.** Untransform predictions, calculate MAE in original log-solubility units for each seed, and report mean, sample standard deviation, range, and per-molecule residuals.",
            "5. **Do not tune after scoring.** If external performance is disappointing, treat that set as consumed for evaluation. Diagnose data shift and start a new development/validation cycle with separate future data rather than optimizing against its labels.",
            "",
            "## What to report with any future external result",
            "",
            "- exact data provenance and time/version;",
            "- duplicate and unit checks;",
            "- frozen pipeline and software versions;",
            "- all five seed-level MAEs, mean ± sample standard deviation, and range;",
            "- limitations: dataset size, distribution shift, and whether the external set was truly untouched before scoring.",
            "",
            "## Current boundary",
            "",
            "No new external labeled dataset is present in this workspace. Therefore Day24 makes no new performance claim and intentionally does not train a new model or compute any new test prediction.",
            "",
        ]
    )


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    reports_dir = project_dir / "reports"
    day20 = load_json(reports_dir / "day20_graphconv_post_selection_evaluation.json")
    day22 = load_json(reports_dir / "day22_error_pattern_stability.json")
    day23 = load_json(reports_dir / "day23_validation_ensemble_screen.json")

    selected_graphconv_test = day20["selected_summary"]
    day22_summary = day22["summary"]
    if abs(selected_graphconv_test["test_mae_mean"] - day22_summary["graphconv_mae_mean"]) > 1e-12:
        raise RuntimeError("Day20 and Day22 GraphConv reference means should match.")
    if day23["dataset"]["test_used_for_weight_selection"]:
        raise RuntimeError("Day23 must not use the test set for ensemble selection.")
    if day23["selection"]["selected_descriptor_weight"] != 1.0:
        raise RuntimeError("Day24 expects Day23 to select the Descriptor RF endpoint.")

    candidate_summaries = day23["candidate_summary"]
    interior_candidates = [
        item
        for item in candidate_summaries
        if 0.0 < item["descriptor_weight"] < 1.0
    ]
    best_interior = min(
        interior_candidates,
        key=lambda item: item["validation_mae_mean"],
    )
    descriptor_model = day22["models"]["descriptor_random_forest"]
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Freeze the local model decision and specify a leakage-resistant independent-evaluation protocol after Days 15–23.",
        "new_model_training_performed": False,
        "new_test_predictions_computed": False,
        "decision": {
            "selected_pipeline": "RDKitDescriptors + RandomForestRegressor (100 trees)",
            "selected_ensemble_weight": 1.0,
            "decision_status": "frozen for the next independent evaluation only",
            "scope": "local Delaney/ESOL learning-track decision; not a universal model ranking",
        },
        "evidence": {
            "day20_graphconv": {
                "source": "day20_graphconv_post_selection_evaluation.json",
                "test_evaluation_label": day20["dataset"]["test_evaluation_label"],
                "test_mae_mean": selected_graphconv_test["test_mae_mean"],
                "test_mae_sample_std": selected_graphconv_test["test_mae_sample_std"],
                "paired_dropout_conclusion": day20["interpretation"],
            },
            "day22_direct_comparison": {
                "source": "day22_error_pattern_stability.json",
                "test_evaluation_label": day22["dataset"]["test_evaluation_label"],
                "graphconv_test_mae_mean": day22_summary["graphconv_mae_mean"],
                "graphconv_test_mae_sample_std": day22_summary["graphconv_mae_sample_std"],
                "descriptor_rf_test_mae_mean": day22_summary["descriptor_rf_mae_mean"],
                "descriptor_rf_test_mae_sample_std": day22_summary[
                    "descriptor_rf_mae_sample_std"
                ],
                "mean_error_difference_graphconv_minus_descriptor": day22_summary[
                    "mean_error_difference"
                ],
                "descriptor_favoured_stable_molecules": day22_summary[
                    "stable_descriptor_win_molecules"
                ],
                "graphconv_favoured_stable_molecules": day22_summary[
                    "stable_graphconv_win_molecules"
                ],
            },
            "day23_validation_selection": {
                "source": "day23_validation_ensemble_screen.json",
                "test_used_for_weight_selection": day23["dataset"]["test_used_for_weight_selection"],
                "selected_descriptor_weight": day23["selection"][
                    "selected_descriptor_weight"
                ],
                "selected_validation_mae_mean": day23["selection"][
                    "selected_validation_mae_mean"
                ],
                "best_interior_descriptor_weight": best_interior["descriptor_weight"],
                "best_interior_validation_mae_mean": best_interior[
                    "validation_mae_mean"
                ],
                "margin_to_best_interior": float(
                    best_interior["validation_mae_mean"]
                    - day23["selection"]["selected_validation_mae_mean"]
                ),
            },
        },
        "frozen_pipeline": {
            "featurizer": descriptor_model["featurizer"],
            "model_class": "sklearn.ensemble.RandomForestRegressor",
            "n_estimators": descriptor_model["n_estimators"],
            "n_jobs": -1,
            "seeds": SEEDS,
            "nonfinite_descriptor_handling": "replace NaN, +inf, and -inf descriptor entries with 0.0 before fitting or predicting",
            "label_transformer": "fit a normalization transformer on development labels only; untransform predictions before MAE",
            "metric": "mean absolute error on original measured log solubility in mols per litre",
            "deepchem_version": day22["backend"]["deepchem_version"],
            "rdkit_version": day22["backend"]["rdkit_version"],
        },
        "stop_rules": [
            "Do not tune GraphConv architecture, dropout, epochs, or other hyperparameters on the historical split.",
            "Do not try more ensemble weights or use the historical test set to choose an ensemble.",
            "Do not describe historical post-selection reference scores as pristine unseen-test performance.",
        ],
        "independent_evaluation_protocol": {
            "required_external_data_checks": [
                "valid and parseable SMILES",
                "one non-missing label per molecule",
                "same endpoint and log-solubility units/definition as development data",
                "no exact molecular overlap with the train+validation development data",
                "report scaffold novelty or another distribution-shift diagnostic when feasible",
            ],
            "refit_data": "combined historical train+validation development data only",
            "external_data_role": "locked evaluation data; labels are not used for any preprocessing, model fitting, feature choice, seed choice, or weight choice",
            "prediction_runs": "one fitted frozen descriptor-RF pipeline for each of the five recorded seeds",
            "report_metrics": [
                "external MAE for every seed in original log-solubility units",
                "mean, sample standard deviation, and range over seeds",
                "per-molecule residual table",
            ],
            "after_scoring": "do not tune against the external labels; begin a new development/validation cycle if a new model is needed",
        },
        "interpretation": (
            "The evidence supports carrying forward the descriptor Random Forest as the sole frozen candidate. "
            "This is a disciplined stop decision: the current data do not justify additional GraphConv or linear-ensemble searching. "
            "Only a separately sourced, untouched labeled dataset can support the next performance claim."
        ),
    }

    json_path = reports_dir / "day24_model_decision_protocol.json"
    markdown_path = reports_dir / "day24_model_decision_protocol.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 24 Model Decision Protocol")
    print("=" * 43)
    print(f"Selected pipeline: {report['decision']['selected_pipeline']}")
    print("New model training performed: False")
    print("New test predictions computed: False")
    print(f"Saved JSON: {json_path}")
    print(f"Saved protocol: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
