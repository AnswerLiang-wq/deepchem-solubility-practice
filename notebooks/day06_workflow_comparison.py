"""Day 6 comparison between the TDC and DeepChem learning workflows."""

from __future__ import annotations

import json
from pathlib import Path


TDC_REFERENCE = {
    "project": "TDC Caco2_Wang ADME benchmark",
    "dataset": "Caco2_Wang",
    "task_type": "regression",
    "split_rows": {"train": 637, "valid": 91, "test": 182, "total": 910},
    "input": "Drug SMILES column",
    "label": "Y continuous Caco-2-related permeability value",
    "feature_representation": "RDKit Morgan fingerprint, radius=2, n_bits=1024",
    "model_api": "direct scikit-learn estimators",
    "primary_model": "RandomForestRegressor",
    "mean_baseline_test_mae": 0.6297,
    "random_forest_test_mae": 0.3701,
    "random_forest_test_rmse": 0.4876,
    "random_forest_test_r2": 0.6257,
    "result_scope": "reproducible first benchmark on one TDC task and split",
}


def load_json(path: Path) -> dict[str, object]:
    """Load a JSON report."""
    return json.loads(path.read_text(encoding="utf-8"))


def build_deepchem_reference(day05_result: dict[str, object]) -> dict[str, object]:
    """Extract the DeepChem Day 5 workflow fields needed for comparison."""
    dataset = day05_result["dataset"]
    baseline = day05_result["reference_baseline"]
    primary = day05_result["primary_model"]

    return {
        "project": "DeepChem Week 1 toy workflow",
        "dataset": "five in-memory toy molecules",
        "task_type": day05_result["task_type"],
        "split_rows": {
            "train": dataset["train"]["n_samples"],
            "test": dataset["test"]["n_samples"],
            "total": dataset["full"]["n_samples"],
        },
        "input": "SMILES array stored as Dataset ids",
        "label": "artificial toy regression value",
        "feature_representation": dataset["featurizer"],
        "model_api": "DeepChem Dataset plus SklearnModel wrapper",
        "primary_model": primary["estimator"],
        "mean_baseline_test_mae": baseline["test_mean_absolute_error"],
        "random_forest_test_mae": primary["test_mean_absolute_error"],
        "result_scope": day05_result["important_caveat"],
    }


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    day05_result = load_json(project_dir / "reports" / "day05_first_model_results.json")
    deepchem_reference = build_deepchem_reference(day05_result)

    comparison_rows = [
        {
            "area": "Dataset source",
            "tdc_workflow": "TDC loads an established Caco2_Wang ADME dataset.",
            "deepchem_workflow": "DeepChem Week 1 uses five in-memory toy molecules.",
            "learning_note": "TDC is closer to benchmark practice; DeepChem Week 1 is API practice.",
        },
        {
            "area": "Data object",
            "tdc_workflow": "pandas DataFrames from get_split().",
            "deepchem_workflow": "dc.data.NumpyDataset with X, y, w, and ids.",
            "learning_note": "DeepChem packages model-ready arrays into a Dataset object.",
        },
        {
            "area": "Featurization",
            "tdc_workflow": "custom RDKit Morgan fingerprint helper.",
            "deepchem_workflow": "dc.feat featurizer objects with a shared featurize() method.",
            "learning_note": "DeepChem standardizes feature generation and makes swapping featurizers easier.",
        },
        {
            "area": "Splitting",
            "tdc_workflow": "official train/valid/test split from TDC.",
            "deepchem_workflow": "RandomSplitter(seed=7) for the toy dataset.",
            "learning_note": "The TDC split is benchmark-oriented; the DeepChem split is learning-oriented.",
        },
        {
            "area": "Model API",
            "tdc_workflow": "model.fit(X_train, y_train) and direct sklearn predict.",
            "deepchem_workflow": "SklearnModel.fit(Dataset), predict(Dataset), evaluate(Dataset).",
            "learning_note": "DeepChem changes the modeling interface even when the estimator is familiar.",
        },
        {
            "area": "Metrics",
            "tdc_workflow": "MAE, RMSE, and R2 computed with helper functions.",
            "deepchem_workflow": "dc.metrics.Metric(mean_absolute_error) passed to model.evaluate().",
            "learning_note": "DeepChem wraps metrics to fit its model evaluation API.",
        },
        {
            "area": "Outputs",
            "tdc_workflow": "CSV metrics, CSV predictions, plot, and Markdown report.",
            "deepchem_workflow": "JSON reports plus Markdown learning logs.",
            "learning_note": "TDC outputs look portfolio-ready; DeepChem outputs are still learning artifacts.",
        },
        {
            "area": "Debugging habit",
            "tdc_workflow": "inspect DataFrame columns and feature matrices.",
            "deepchem_workflow": "inspect Dataset X/y/w/ids and featurizer output types.",
            "learning_note": "DeepChem requires object inspection before assuming array shapes.",
        },
    ]

    result = {
        "date": "2026-07-07",
        "purpose": "Compare the completed TDC workflow with DeepChem Week 1 progress.",
        "tdc_reference": TDC_REFERENCE,
        "deepchem_reference": deepchem_reference,
        "side_by_side": comparison_rows,
        "takeaways": [
            "TDC is excellent for benchmark-oriented tasks and official splits.",
            "DeepChem is excellent for learning molecular ML abstractions: Dataset, featurizer, splitter, model, and metric.",
            "The completed TDC project is a stronger portfolio artifact right now.",
            "The DeepChem track is currently a controlled API-learning scaffold.",
            "The next useful DeepChem step is to move from toy molecules to a real tutorial or MoleculeNet dataset.",
        ],
        "day6_answer": (
            "The TDC workflow is more explicit and benchmark-oriented; the DeepChem workflow "
            "is more object-oriented and abstraction-heavy. Both are useful, but they teach "
            "different engineering habits."
        ),
    }

    output_path = project_dir / "reports" / "day06_workflow_comparison.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 6 Workflow Comparison")
    print("=" * 38)
    print(f"TDC dataset: {TDC_REFERENCE['dataset']}")
    print(f"TDC RF test MAE: {TDC_REFERENCE['random_forest_test_mae']:.4f}")
    print(f"DeepChem dataset: {deepchem_reference['dataset']}")
    print(f"DeepChem RF test MAE: {deepchem_reference['random_forest_test_mae']:.4f}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
