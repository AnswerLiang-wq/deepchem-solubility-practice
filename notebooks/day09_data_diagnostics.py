"""Day 9 data diagnostics checklist for the Day 8 DeepChem workflow."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_day8_result(project_dir: Path) -> dict[str, Any]:
    """Load the Day 8 JSON report as the source for diagnostics."""
    path = project_dir / "reports" / "day08_official_dataset_results.json"
    return json.loads(path.read_text(encoding="utf-8"))


def check_split_alignment(split: dict[str, Any]) -> dict[str, Any]:
    """Check whether X, y, w, and ids agree with the split sample count."""
    n_samples = split["n_samples"]
    observed_counts = {
        "X_rows": split["X_shape"][0],
        "y_rows": split["y_shape"][0],
        "w_rows": split["w_shape"][0],
        "ids_rows": split["ids_shape"][0],
    }
    aligned = all(count == n_samples for count in observed_counts.values())
    return {
        "n_samples": n_samples,
        "observed_counts": observed_counts,
        "aligned": aligned,
    }


def build_diagnostics(day8: dict[str, Any]) -> dict[str, Any]:
    """Build a checklist-style diagnostic summary from Day 8 results."""
    dataset = day8["dataset"]
    splits = day8["splits"]
    baseline = day8["reference_baseline"]
    primary = day8["primary_model"]

    split_alignment = {
        split_name: check_split_alignment(split)
        for split_name, split in splits.items()
    }
    feature_dims = {
        split_name: split["X_shape"][1]
        for split_name, split in splits.items()
    }
    same_feature_dim = len(set(feature_dims.values())) == 1

    baseline_test_mae = baseline["test_mean_absolute_error"]
    primary_test_mae = primary["test_mean_absolute_error"]
    primary_beats_baseline = primary_test_mae < baseline_test_mae

    train_mae = primary["train_mean_absolute_error"]
    valid_mae = primary["valid_mean_absolute_error"]
    test_mae = primary["test_mean_absolute_error"]

    return {
        "date": "2026-07-12",
        "source_report": "DeepChem/reports/day08_official_dataset_results.json",
        "dataset_identity": {
            "loader": dataset["loader"],
            "common_name": dataset["common_name"],
            "task_type": dataset["task_type"],
            "tasks": dataset["tasks"],
            "featurizer": dataset["featurizer"],
            "splitter": dataset["splitter"],
            "transformers": dataset["transformers"],
        },
        "checklist": {
            "task_defined": len(dataset["tasks"]) > 0,
            "three_splits_present": set(splits) == {"train", "valid", "test"},
            "split_alignment": split_alignment,
            "same_feature_dimension": same_feature_dim,
            "feature_dimensions": feature_dims,
            "normalization_transformer_present": "NormalizationTransformer"
            in dataset["transformers"],
            "original_label_scale_recorded": all(
                "original_y_mean" in split for split in splits.values()
            ),
            "primary_model_beats_baseline": primary_beats_baseline,
        },
        "metric_snapshot": {
            "baseline_test_mae": baseline_test_mae,
            "primary_train_mae": train_mae,
            "primary_valid_mae": valid_mae,
            "primary_test_mae": test_mae,
            "primary_minus_baseline_test_mae": primary_test_mae
            - baseline_test_mae,
            "valid_train_gap": valid_mae - train_mae,
            "test_train_gap": test_mae - train_mae,
        },
        "interpretation": {
            "data_flow_status": "The Day 8 data flow is internally consistent: task, split shapes, feature dimensions, transformers, and original label scale are recorded.",
            "model_status": "The Random Forest improves over the mean baseline on test MAE, but the train/test gap suggests this is still only a learning baseline.",
            "learning_point": "Before interpreting a model score, inspect task identity, split sizes, X/y/w/ids alignment, transformer effects, and metric scale.",
        },
    }


def render_markdown(diagnostics: dict[str, Any]) -> str:
    """Render the diagnostics dictionary as a small Markdown report."""
    dataset = diagnostics["dataset_identity"]
    checklist = diagnostics["checklist"]
    metrics = diagnostics["metric_snapshot"]

    split_rows = []
    for split_name, alignment in checklist["split_alignment"].items():
        counts = alignment["observed_counts"]
        split_rows.append(
            "| {split} | {n} | {x} | {y} | {w} | {ids} | {status} |".format(
                split=split_name,
                n=alignment["n_samples"],
                x=counts["X_rows"],
                y=counts["y_rows"],
                w=counts["w_rows"],
                ids=counts["ids_rows"],
                status="yes" if alignment["aligned"] else "no",
            )
        )

    return "\n".join(
        [
            "# DeepChem Day 9 Data Diagnostics Report",
            "",
            "Date: 2026-07-12",
            "",
            "## Source",
            "",
            "`DeepChem/reports/day08_official_dataset_results.json`",
            "",
            "## Dataset Identity",
            "",
            f"- Loader: `{dataset['loader']}`",
            f"- Dataset: `{dataset['common_name']}`",
            f"- Task type: `{dataset['task_type']}`",
            f"- Tasks: `{dataset['tasks']}`",
            f"- Featurizer: `{dataset['featurizer']}`",
            f"- Splitter: `{dataset['splitter']}`",
            f"- Transformers: `{dataset['transformers']}`",
            "",
            "## Split Alignment",
            "",
            "| Split | n_samples | X rows | y rows | w rows | ids rows | aligned |",
            "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
            *split_rows,
            "",
            "## Checklist",
            "",
            f"- Task defined: `{checklist['task_defined']}`",
            f"- Three splits present: `{checklist['three_splits_present']}`",
            f"- Same feature dimension across splits: `{checklist['same_feature_dimension']}`",
            f"- Feature dimensions: `{checklist['feature_dimensions']}`",
            f"- Normalization transformer present: `{checklist['normalization_transformer_present']}`",
            f"- Original label scale recorded: `{checklist['original_label_scale_recorded']}`",
            f"- Primary model beats baseline: `{checklist['primary_model_beats_baseline']}`",
            "",
            "## Metric Snapshot",
            "",
            f"- Baseline test MAE: `{metrics['baseline_test_mae']:.4f}`",
            f"- Random Forest train MAE: `{metrics['primary_train_mae']:.4f}`",
            f"- Random Forest valid MAE: `{metrics['primary_valid_mae']:.4f}`",
            f"- Random Forest test MAE: `{metrics['primary_test_mae']:.4f}`",
            f"- Test MAE improvement over baseline: `{-metrics['primary_minus_baseline_test_mae']:.4f}`",
            f"- Valid-train MAE gap: `{metrics['valid_train_gap']:.4f}`",
            f"- Test-train MAE gap: `{metrics['test_train_gap']:.4f}`",
            "",
            "## Interpretation",
            "",
            diagnostics["interpretation"]["data_flow_status"],
            "",
            diagnostics["interpretation"]["model_status"],
            "",
            diagnostics["interpretation"]["learning_point"],
            "",
        ]
    )


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    day8 = load_day8_result(project_dir)
    diagnostics = build_diagnostics(day8)

    json_path = project_dir / "reports" / "day09_data_diagnostics.json"
    markdown_path = project_dir / "reports" / "day09_data_diagnostics_report.md"

    json_path.write_text(json.dumps(diagnostics, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(diagnostics), encoding="utf-8")

    metrics = diagnostics["metric_snapshot"]
    print("DeepChem Day 9 Data Diagnostics")
    print("=" * 35)
    print(f"Dataset: {diagnostics['dataset_identity']['common_name']}")
    print(f"Splits aligned: {all(item['aligned'] for item in diagnostics['checklist']['split_alignment'].values())}")
    print(f"Primary test MAE: {metrics['primary_test_mae']:.4f}")
    print(f"Baseline test MAE: {metrics['baseline_test_mae']:.4f}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
