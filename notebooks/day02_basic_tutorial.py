"""Day 2 basic DeepChem workflow with a tiny in-memory molecule dataset."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.ensemble import RandomForestRegressor


MOLECULES = [
    {"smiles": "CCO", "name": "ethanol", "toy_property": 0.10},
    {"smiles": "CCCO", "name": "propanol", "toy_property": 0.20},
    {"smiles": "c1ccccc1", "name": "benzene", "toy_property": 0.80},
    {"smiles": "CC(=O)O", "name": "acetic acid", "toy_property": 0.30},
    {"smiles": "CCN", "name": "ethylamine", "toy_property": 0.15},
]


def build_dataset() -> tuple[dc.data.NumpyDataset, dc.feat.CircularFingerprint]:
    """Featurize SMILES strings and wrap them in a DeepChem NumpyDataset."""
    smiles = np.array([item["smiles"] for item in MOLECULES])
    labels = np.array([item["toy_property"] for item in MOLECULES], dtype=float)

    featurizer = dc.feat.CircularFingerprint(size=128)
    features = featurizer.featurize(smiles)

    dataset = dc.data.NumpyDataset(X=features, y=labels, ids=smiles)
    return dataset, featurizer


def dataset_summary(dataset: dc.data.NumpyDataset) -> dict[str, object]:
    """Collect the small set of dataset fields we want to inspect today."""
    return {
        "n_samples": int(len(dataset)),
        "X_shape": list(dataset.X.shape),
        "y_shape": list(dataset.y.shape),
        "w_shape": list(dataset.w.shape),
        "ids": [str(item) for item in dataset.ids],
    }


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    dataset, _ = build_dataset()

    splitter = dc.splits.RandomSplitter()
    train_dataset, test_dataset = splitter.train_test_split(
        dataset,
        frac_train=0.8,
        seed=7,
    )

    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    with tempfile.TemporaryDirectory() as model_dir:
        sklearn_estimator = RandomForestRegressor(
            n_estimators=50,
            random_state=7,
        )
        model = dc.models.SklearnModel(
            sklearn_estimator,
            model_dir=model_dir,
        )
        model.fit(train_dataset)

        train_scores = model.evaluate(train_dataset, [metric], transformers=[])
        test_scores = model.evaluate(test_dataset, [metric], transformers=[])
        test_predictions = model.predict(test_dataset).reshape(-1)

    test_records = []
    for smiles, true_value, predicted_value in zip(
        test_dataset.ids,
        test_dataset.y.reshape(-1),
        test_predictions,
    ):
        molecule = next(item for item in MOLECULES if item["smiles"] == smiles)
        test_records.append(
            {
                "smiles": str(smiles),
                "name": molecule["name"],
                "true_toy_property": float(true_value),
                "predicted_toy_property": float(predicted_value),
            }
        )

    result = {
        "deepchem_version": dc.__version__,
        "task_type": "toy regression",
        "note": "The labels are artificial toy values for API practice only.",
        "workflow_objects": {
            "dataset": "dc.data.NumpyDataset",
            "featurizer": "dc.feat.CircularFingerprint(size=128)",
            "splitter": "dc.splits.RandomSplitter(frac_train=0.8, seed=7)",
            "model": "dc.models.SklearnModel(RandomForestRegressor)",
            "metric": "dc.metrics.Metric(mean_absolute_error)",
        },
        "full_dataset": dataset_summary(dataset),
        "train_dataset": dataset_summary(train_dataset),
        "test_dataset": dataset_summary(test_dataset),
        "train_mean_absolute_error": float(train_scores["mean_absolute_error"]),
        "test_mean_absolute_error": float(test_scores["mean_absolute_error"]),
        "test_predictions": test_records,
    }

    project_dir = Path(__file__).resolve().parents[1]
    output_path = project_dir / "reports" / "day02_basic_tutorial_results.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 2 Basic Tutorial")
    print("=" * 33)
    print(f"DeepChem version: {result['deepchem_version']}")
    print(f"Dataset X shape: {result['full_dataset']['X_shape']}")
    print(f"Train/Test samples: {len(train_dataset)} / {len(test_dataset)}")
    print(f"Train MAE: {result['train_mean_absolute_error']:.4f}")
    print(f"Test MAE: {result['test_mean_absolute_error']:.4f}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
