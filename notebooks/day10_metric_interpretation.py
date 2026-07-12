"""Day 10 interpretation of baseline, model score, and generalization gap."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    """Read a JSON file into a dictionary."""
    return json.loads(path.read_text(encoding="utf-8"))


def classify_gap(gap: float) -> str:
    """Classify a train-to-holdout MAE gap for learning-oriented reporting."""
    if gap < 0.25:
        return "small"
    if gap < 0.75:
        return "moderate"
    return "large"


def build_interpretation(day9: dict[str, Any]) -> dict[str, Any]:
    """Build a Day 10 interpretation report from Day 9 diagnostics."""
    dataset = day9["dataset_identity"]
    metrics = day9["metric_snapshot"]
    checklist = day9["checklist"]

    baseline_test = metrics["baseline_test_mae"]
    rf_train = metrics["primary_train_mae"]
    rf_valid = metrics["primary_valid_mae"]
    rf_test = metrics["primary_test_mae"]
    improvement = baseline_test - rf_test
    improvement_fraction = improvement / baseline_test
    valid_train_gap = rf_valid - rf_train
    test_train_gap = rf_test - rf_train

    return {
        "date": "2026-07-12",
        "source_report": "DeepChem/reports/day09_data_diagnostics.json",
        "dataset": {
            "name": dataset["common_name"],
            "task_type": dataset["task_type"],
            "tasks": dataset["tasks"],
            "splitter": dataset["splitter"],
            "featurizer": dataset["featurizer"],
            "transformers": dataset["transformers"],
        },
        "data_readiness": {
            "task_defined": checklist["task_defined"],
            "three_splits_present": checklist["three_splits_present"],
            "split_alignment_passed": all(
                split["aligned"]
                for split in checklist["split_alignment"].values()
            ),
            "same_feature_dimension": checklist["same_feature_dimension"],
            "normalization_transformer_present": checklist[
                "normalization_transformer_present"
            ],
            "original_label_scale_recorded": checklist[
                "original_label_scale_recorded"
            ],
        },
        "metric_interpretation": {
            "baseline_test_mae": baseline_test,
            "random_forest_train_mae": rf_train,
            "random_forest_valid_mae": rf_valid,
            "random_forest_test_mae": rf_test,
            "absolute_test_mae_improvement": improvement,
            "relative_test_mae_improvement": improvement_fraction,
            "valid_train_gap": valid_train_gap,
            "test_train_gap": test_train_gap,
            "valid_train_gap_class": classify_gap(valid_train_gap),
            "test_train_gap_class": classify_gap(test_train_gap),
        },
        "student_takeaways": {
            "baseline_meaning": "The mean baseline asks whether the model beats always predicting the training-set average label.",
            "model_meaning": "The Random Forest improves over the baseline on test MAE, so the ECFP features contain useful signal for this task.",
            "gap_meaning": "The train MAE is much lower than valid/test MAE, so the model fits the training data far better than held-out scaffold splits.",
            "claim_boundary": "This is a learning result. It supports workflow understanding, not a benchmark or publication claim.",
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render the Day 10 interpretation as Markdown."""
    dataset = report["dataset"]
    readiness = report["data_readiness"]
    metrics = report["metric_interpretation"]
    takeaways = report["student_takeaways"]

    return "\n".join(
        [
            "# DeepChem Day 10 Model Result Interpretation",
            "",
            "Date: 2026-07-12",
            "",
            "## Dataset Context",
            "",
            f"- Dataset: `{dataset['name']}`",
            f"- Task type: `{dataset['task_type']}`",
            f"- Tasks: `{dataset['tasks']}`",
            f"- Featurizer: `{dataset['featurizer']}`",
            f"- Splitter: `{dataset['splitter']}`",
            f"- Transformers: `{dataset['transformers']}`",
            "",
            "## Readiness Checks",
            "",
            f"- Task defined: `{readiness['task_defined']}`",
            f"- Three splits present: `{readiness['three_splits_present']}`",
            f"- Split alignment passed: `{readiness['split_alignment_passed']}`",
            f"- Same feature dimension: `{readiness['same_feature_dimension']}`",
            f"- Normalization transformer present: `{readiness['normalization_transformer_present']}`",
            f"- Original label scale recorded: `{readiness['original_label_scale_recorded']}`",
            "",
            "## Metric Interpretation",
            "",
            f"- Baseline test MAE: `{metrics['baseline_test_mae']:.4f}`",
            f"- Random Forest train MAE: `{metrics['random_forest_train_mae']:.4f}`",
            f"- Random Forest valid MAE: `{metrics['random_forest_valid_mae']:.4f}`",
            f"- Random Forest test MAE: `{metrics['random_forest_test_mae']:.4f}`",
            f"- Absolute test MAE improvement: `{metrics['absolute_test_mae_improvement']:.4f}`",
            f"- Relative test MAE improvement: `{metrics['relative_test_mae_improvement']:.2%}`",
            f"- Valid-train gap: `{metrics['valid_train_gap']:.4f}` ({metrics['valid_train_gap_class']})",
            f"- Test-train gap: `{metrics['test_train_gap']:.4f}` ({metrics['test_train_gap_class']})",
            "",
            "## Interpretation",
            "",
            takeaways["baseline_meaning"],
            "",
            takeaways["model_meaning"],
            "",
            takeaways["gap_meaning"],
            "",
            takeaways["claim_boundary"],
            "",
        ]
    )


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    day9_path = project_dir / "reports" / "day09_data_diagnostics.json"
    day9 = load_json(day9_path)
    report = build_interpretation(day9)

    json_path = project_dir / "reports" / "day10_metric_interpretation.json"
    markdown_path = project_dir / "reports" / "day10_metric_interpretation_report.md"

    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    metrics = report["metric_interpretation"]
    print("DeepChem Day 10 Metric Interpretation")
    print("=" * 41)
    print(f"Baseline test MAE: {metrics['baseline_test_mae']:.4f}")
    print(f"Random Forest test MAE: {metrics['random_forest_test_mae']:.4f}")
    print(f"Relative improvement: {metrics['relative_test_mae_improvement']:.2%}")
    print(f"Test-train gap: {metrics['test_train_gap']:.4f}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
