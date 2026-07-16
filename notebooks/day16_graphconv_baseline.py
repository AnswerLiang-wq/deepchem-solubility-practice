"""Day 16: train the smallest DeepChem GraphConv regression baseline."""

from __future__ import annotations

import json
import tempfile
from datetime import date
from pathlib import Path

import deepchem as dc
import numpy as np
import tensorflow as tf
from rdkit import RDLogger


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Restore transformed labels to the same scale as model predictions."""
    restored_values = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored_values = transformer.untransform(restored_values)
    return restored_values.reshape(-1)


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    np.random.seed(7)
    tf.random.set_seed(7)

    project_dir = Path(__file__).resolve().parents[1]
    data_dir = project_dir / "data" / "raw" / "day08_delaney"
    save_dir = project_dir / "data" / "processed" / "day16_delaney_graph"
    save_dir.mkdir(parents=True, exist_ok=True)

    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer="GraphConv",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(save_dir),
    )
    train_dataset, valid_dataset, test_dataset = datasets

    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")
    model_dir = project_dir / "data" / "processed" / "day16_graphconv_model"
    with tempfile.TemporaryDirectory() as temporary_dir:
        model = dc.models.GraphConvModel(
            n_tasks=len(tasks),
            graph_conv_layers=[64, 64],
            dense_layer_size=128,
            dropout=0.0,
            mode="regression",
            batch_size=100,
            batch_normalize=True,
            learning_rate=0.001,
            model_dir=str(model_dir),
        )
        model.fit(train_dataset, nb_epoch=20)

        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)
        predictions = model.predict(test_dataset, transformers=transformers).reshape(-1)

        preview = []
        true_values = untransform_labels(test_dataset.y, transformers)
        for smiles, true_value, predicted_value in zip(
            test_dataset.ids[:10], true_values[:10], predictions[:10]
        ):
            preview.append(
                {
                    "smiles": str(smiles),
                    "true_log_solubility": float(true_value),
                    "predicted_log_solubility": float(predicted_value),
                }
            )

    result = {
        "date": date.today().isoformat(),
        "purpose": "Train the first DeepChem GraphConv regression baseline after backend and graph checks.",
        "backend": {
            "deepchem_version": dc.__version__,
            "tensorflow_version": tf.__version__,
        },
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "name": "Delaney / ESOL",
            "tasks": list(tasks),
            "featurizer": "GraphConv",
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
            "samples": {
                "train": len(train_dataset),
                "valid": len(valid_dataset),
                "test": len(test_dataset),
            },
        },
        "model": {
            "class": "deepchem.models.GraphConvModel",
            "mode": "regression",
            "graph_conv_layers": [64, 64],
            "dense_layer_size": 128,
            "dropout": 0.0,
            "batch_size": 100,
            "learning_rate": 0.001,
            "epochs": 20,
            "random_seed": 7,
        },
        "metrics": {
            "train_mean_absolute_error": float(train_scores["mean_absolute_error"]),
            "valid_mean_absolute_error": float(valid_scores["mean_absolute_error"]),
            "test_mean_absolute_error": float(test_scores["mean_absolute_error"]),
        },
        "test_prediction_preview": preview,
        "interpretation": {
            "scope": "This is a first end-to-end learning baseline, not a tuned benchmark.",
            "label_scale": "Evaluation uses the normalization transformer so MAE is reported on the original log-solubility scale.",
            "next_step": "Compare the GraphConv baseline with the earlier ECFP/RDKit descriptor baselines before changing model settings.",
        },
    }

    output_path = project_dir / "reports" / "day16_graphconv_baseline.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 16 GraphConv Baseline")
    print("=" * 37)
    print(f"TensorFlow: {tf.__version__}")
    print(f"Train/Valid/Test: {len(train_dataset)} / {len(valid_dataset)} / {len(test_dataset)}")
    print(f"Train MAE: {train_scores['mean_absolute_error']:.4f}")
    print(f"Valid MAE: {valid_scores['mean_absolute_error']:.4f}")
    print(f"Test MAE: {test_scores['mean_absolute_error']:.4f}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
