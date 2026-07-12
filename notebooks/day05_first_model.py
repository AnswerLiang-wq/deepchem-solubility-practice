"""Day 5 first simple model training workflow in DeepChem."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor

from day02_basic_tutorial import MOLECULES, build_dataset


def dataset_summary(name: str, dataset: dc.data.Dataset) -> dict[str, object]:
    """Summarize a DeepChem dataset for the model report."""
    return {
        "name": name,
        "n_samples": int(len(dataset)),
        "X_shape": [int(dim) for dim in dataset.X.shape],
        "y_shape": [int(dim) for dim in dataset.y.shape],
        "ids": [str(item) for item in dataset.ids],
        "y_values": [float(value) for value in dataset.y.reshape(-1)],
    }


def prediction_records(
    dataset: dc.data.Dataset,
    predictions: np.ndarray,
) -> list[dict[str, object]]:
    """Pair model predictions with SMILES, molecule names, and true labels."""
    records = []
    for smiles, true_value, predicted_value in zip(
        dataset.ids,
        dataset.y.reshape(-1),
        predictions.reshape(-1),
    ):
        molecule = next(item for item in MOLECULES if item["smiles"] == smiles)
        absolute_error = abs(float(true_value) - float(predicted_value))
        records.append(
            {
                "smiles": str(smiles),
                "name": molecule["name"],
                "true_toy_property": float(true_value),
                "predicted_toy_property": float(predicted_value),
                "absolute_error": absolute_error,
            }
        )
    return records


def run_sklearn_model(
    model_name: str,
    estimator: object,
    train_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
) -> dict[str, object]:
    """Train and evaluate one scikit-learn estimator through DeepChem."""
    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)

        train_scores = model.evaluate(train_dataset, [metric], transformers=[])
        test_scores = model.evaluate(test_dataset, [metric], transformers=[])
        test_predictions = model.predict(test_dataset)

    return {
        "model_name": model_name,
        "estimator": estimator.__class__.__name__,
        "train_mean_absolute_error": float(train_scores["mean_absolute_error"]),
        "test_mean_absolute_error": float(test_scores["mean_absolute_error"]),
        "test_predictions": prediction_records(test_dataset, test_predictions),
    }


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    dataset, _ = build_dataset()
    train_dataset, test_dataset = dc.splits.RandomSplitter().train_test_split(
        dataset,
        frac_train=0.8,
        seed=7,
    )
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    baseline_result = run_sklearn_model(
        "mean_baseline_reference",
        DummyRegressor(strategy="mean"),
        train_dataset,
        test_dataset,
        metric,
    )
    primary_result = run_sklearn_model(
        "random_forest_circular_fingerprint",
        RandomForestRegressor(n_estimators=50, random_state=7),
        train_dataset,
        test_dataset,
        metric,
    )

    result = {
        "deepchem_version": dc.__version__,
        "purpose": "Train one simple DeepChem-wrapped model and save metrics.",
        "task_type": "toy regression",
        "important_caveat": "The labels are artificial toy values for API practice only.",
        "dataset": {
            "featurizer": "dc.feat.CircularFingerprint(size=128)",
            "full": dataset_summary("full", dataset),
            "train": dataset_summary("train", train_dataset),
            "test": dataset_summary("test", test_dataset),
        },
        "metric": "dc.metrics.Metric(dc.metrics.mean_absolute_error, mode='regression')",
        "reference_baseline": baseline_result,
        "primary_model": primary_result,
        "interpretation": {
            "baseline_role": "The mean baseline provides a simple reference point.",
            "primary_model_role": "The random forest is the first simple model trained through DeepChem's SklearnModel wrapper.",
            "result_scope": "This confirms the training/evaluation workflow, not real chemical performance.",
        },
    }

    project_dir = Path(__file__).resolve().parents[1]
    output_path = project_dir / "reports" / "day05_first_model_results.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 5 First Model")
    print("=" * 30)
    print(f"DeepChem version: {result['deepchem_version']}")
    print(f"Train/Test samples: {len(train_dataset)} / {len(test_dataset)}")
    print(f"Baseline test MAE: {baseline_result['test_mean_absolute_error']:.4f}")
    print(f"Primary model test MAE: {primary_result['test_mean_absolute_error']:.4f}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
