"""Day 7 summary of the first DeepChem learning week."""

from __future__ import annotations

import json
from pathlib import Path


def load_json(path: Path) -> dict[str, object]:
    """Load a JSON report from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def file_status(project_dir: Path, relative_paths: list[str]) -> list[dict[str, object]]:
    """Return a compact status table for Week 1 artifacts."""
    records = []
    for relative_path in relative_paths:
        path = project_dir / relative_path
        records.append(
            {
                "path": relative_path,
                "exists": path.exists(),
                "size_bytes": path.stat().st_size if path.exists() else 0,
            }
        )
    return records


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]

    day05 = load_json(project_dir / "reports" / "day05_first_model_results.json")
    day06 = load_json(project_dir / "reports" / "day06_workflow_comparison.json")

    required_artifacts = [
        "environment.yml",
        "lessons/day01_environment_orientation.md",
        "lessons/day02_basic_tutorial.md",
        "lessons/day03_dataset_inspection.md",
        "lessons/day04_featurizers.md",
        "lessons/day05_first_model.md",
        "lessons/day06_tdc_deepchem_comparison.md",
        "lessons/day07_week1_summary.md",
        "reports/day01_learning_log.md",
        "reports/day02_learning_log.md",
        "reports/day03_learning_log.md",
        "reports/day04_learning_log.md",
        "reports/day05_learning_log.md",
        "reports/day06_learning_log.md",
        "reports/day06_tdc_deepchem_comparison.md",
        "reports/day07_learning_log.md",
        "reports/day07_week1_summary.md",
    ]

    week_summary = {
        "date": "2026-07-09",
        "purpose": "Summarize DeepChem Week 1 and choose the next learning direction.",
        "week1_days": [
            {
                "day": 1,
                "topic": "Environment and orientation",
                "result": "Created deepchem-practice and verified DeepChem 2.8.0.",
            },
            {
                "day": 2,
                "topic": "Basic tutorial workflow",
                "result": "Ran SMILES -> featurizer -> Dataset -> splitter -> model -> Metric.",
            },
            {
                "day": 3,
                "topic": "Dataset inspection",
                "result": "Inspected Dataset X, y, w, and ids.",
            },
            {
                "day": 4,
                "topic": "Featurizers",
                "result": "Compared fingerprints, descriptors, and graph-style features.",
            },
            {
                "day": 5,
                "topic": "First simple model",
                "result": "Trained RandomForestRegressor through DeepChem SklearnModel.",
            },
            {
                "day": 6,
                "topic": "TDC vs DeepChem comparison",
                "result": "Wrote a side-by-side workflow comparison.",
            },
            {
                "day": 7,
                "topic": "Interim summary",
                "result": "Summarized Week 1 and selected the next direction.",
            },
        ],
        "day5_model_snapshot": {
            "dataset": day05["dataset"]["full"]["n_samples"],
            "feature_shape": day05["dataset"]["full"]["X_shape"],
            "primary_model": day05["primary_model"]["estimator"],
            "toy_test_mae": day05["primary_model"]["test_mean_absolute_error"],
            "scope": day05["important_caveat"],
        },
        "day6_comparison_snapshot": {
            "tdc_dataset": day06["tdc_reference"]["dataset"],
            "tdc_test_mae": day06["tdc_reference"]["random_forest_test_mae"],
            "deepchem_dataset": day06["deepchem_reference"]["dataset"],
            "deepchem_toy_test_mae": day06["deepchem_reference"]["random_forest_test_mae"],
            "main_takeaway": day06["day6_answer"],
        },
        "artifact_status": file_status(project_dir, required_artifacts),
        "week1_takeaways": [
            "DeepChem workflows center on Dataset, featurizer, splitter, model, and Metric objects.",
            "Dataset inspection means checking X, y, w, ids, shapes, dtypes, and output object types.",
            "Fixed-length features are easier for classical models; graph features preserve richer molecular structure.",
            "DeepChem is currently an API-learning scaffold, while the TDC project is the portfolio benchmark artifact.",
            "Toy metrics are useful for sanity checks but not for scientific or ADMET claims.",
        ],
        "recommended_next_direction": {
            "decision": "move_to_official_deepchem_or_moleculenet_dataset",
            "reason": "Week 1 has served its purpose; continuing with toy molecules will now give diminishing returns.",
            "next_week_goal": "Run one official DeepChem tutorial or small MoleculeNet-style dataset and inspect tasks, transformers, splits, and metrics.",
        },
    }

    output_path = project_dir / "reports" / "day07_week1_summary.json"
    output_path.write_text(json.dumps(week_summary, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 7 Week 1 Summary")
    print("=" * 33)
    print(f"Completed days: {len(week_summary['week1_days'])}")
    print(f"Primary Day 5 model: {week_summary['day5_model_snapshot']['primary_model']}")
    print(f"Recommended direction: {week_summary['recommended_next_direction']['decision']}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
