"""Day 8 official DeepChem dataset workflow using MoleculeNet Delaney/ESOL."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Convert transformed labels back to their original scale when possible."""
    restored_values = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored_values = transformer.untransform(restored_values)
    return restored_values.reshape(-1)


def dataset_summary(
    name: str,
    dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> dict[str, object]:
    """Return a compact summary of one DeepChem Dataset split."""
    transformed_y_values = dataset.y.reshape(-1)
    original_y_values = untransform_labels(dataset.y, transformers)
    ids_preview = [str(item) for item in dataset.ids[:5]]
    return {
        "name": name,
        "n_samples": int(len(dataset)),
        "X_shape": [int(dim) for dim in dataset.X.shape],
        "y_shape": [int(dim) for dim in dataset.y.shape],
        "w_shape": [int(dim) for dim in dataset.w.shape],
        "ids_shape": [int(dim) for dim in dataset.ids.shape],
        "X_dtype": str(dataset.X.dtype),
        "y_dtype": str(dataset.y.dtype),
        "w_dtype": str(dataset.w.dtype),
        "ids_preview": ids_preview,
        "transformed_y_mean": float(np.mean(transformed_y_values)),
        "transformed_y_min": float(np.min(transformed_y_values)),
        "transformed_y_max": float(np.max(transformed_y_values)),
        "original_y_mean": float(np.mean(original_y_values)),
        "original_y_min": float(np.min(original_y_values)),
        "original_y_max": float(np.max(original_y_values)),
    }


def evaluate_sklearn_model(
    model_name: str,
    estimator: object,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, object]:
    """Fit one sklearn estimator through DeepChem and evaluate all splits."""
    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)

        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)
        test_predictions = model.predict(test_dataset, transformers=transformers).reshape(-1)

    test_records = []
    test_true_values = untransform_labels(test_dataset.y, transformers)
    for smiles, true_value, predicted_value in zip(
        test_dataset.ids[:10],
        test_true_values[:10],
        test_predictions[:10],
    ):
        test_records.append(
            {
                "smiles": str(smiles),
                "true_log_solubility": float(true_value),
                "predicted_log_solubility": float(predicted_value),
                "absolute_error": float(abs(true_value - predicted_value)),
            }
        )

    return {
        "model_name": model_name,
        "estimator": estimator.__class__.__name__,
        "train_mean_absolute_error": float(train_scores["mean_absolute_error"]),
        "valid_mean_absolute_error": float(valid_scores["mean_absolute_error"]),
        "test_mean_absolute_error": float(test_scores["mean_absolute_error"]),
        "test_prediction_preview": test_records,
    }


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    project_dir = Path(__file__).resolve().parents[1]
    data_dir = project_dir / "data" / "raw" / "day08_delaney"
    save_dir = project_dir / "data" / "processed" / "day08_delaney"
    output_path = project_dir / "reports" / "day08_official_dataset_results.json"

    data_dir.mkdir(parents=True, exist_ok=True)
    save_dir.mkdir(parents=True, exist_ok=True)

    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer="ECFP",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(save_dir),
    )
    train_dataset, valid_dataset, test_dataset = datasets

    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    baseline_result = evaluate_sklearn_model(
        "mean_baseline_reference",
        DummyRegressor(strategy="mean"),
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )
    primary_result = evaluate_sklearn_model(
        "random_forest_ecfp",
        RandomForestRegressor(n_estimators=100, random_state=7, n_jobs=-1),
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )

    result = {
        "deepchem_version": dc.__version__,
        "date": "2026-07-09",
        "purpose": "Load an official DeepChem MoleculeNet dataset and run a first baseline workflow.",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "common_name": "Delaney / ESOL",
            "task_type": "regression",
            "property": "aqueous solubility, measured as log solubility in mol/L",
            "featurizer": "ECFP",
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
            "tasks": list(tasks),
            "data_dir": str(data_dir.relative_to(project_dir)),
            "save_dir": str(save_dir.relative_to(project_dir)),
        },
        "splits": {
            "train": dataset_summary("train", train_dataset, transformers),
            "valid": dataset_summary("valid", valid_dataset, transformers),
            "test": dataset_summary("test", test_dataset, transformers),
        },
        "metric": "dc.metrics.Metric(dc.metrics.mean_absolute_error, mode='regression')",
        "reference_baseline": baseline_result,
        "primary_model": primary_result,
        "interpretation": {
            "why_this_dataset": "Delaney/ESOL is small, official, and regression-based, so it is a good first real DeepChem dataset.",
            "what_changed_from_week1": "DeepChem now supplies tasks, datasets, transformers, and a chemically meaningful scaffold split.",
            "label_note": "Because a NormalizationTransformer is used, Dataset.y is transformed; original_y_* fields restore labels to the original log-solubility scale.",
            "result_scope": "This is a learning baseline, not a leaderboard or publication-quality benchmark.",
        },
    }

    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 8 Official Dataset Workflow")
    print("=" * 45)
    print(f"DeepChem version: {result['deepchem_version']}")
    print(f"Tasks: {tasks}")
    print(
        "Train/Valid/Test samples: "
        f"{len(train_dataset)} / {len(valid_dataset)} / {len(test_dataset)}"
    )
    print(f"Transformers: {result['dataset']['transformers']}")
    print(f"Baseline test MAE: {baseline_result['test_mean_absolute_error']:.4f}")
    print(f"Random forest test MAE: {primary_result['test_mean_absolute_error']:.4f}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
