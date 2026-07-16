"""Day 17: measure GraphConv variability across controlled random seeds."""

from __future__ import annotations

import json
import random
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
import tensorflow as tf
from rdkit import RDLogger


SEEDS = [7, 21, 42, 99, 123]
MODEL_CONFIG = {
    "graph_conv_layers": [64, 64],
    "dense_layer_size": 128,
    "dropout": 0.0,
    "batch_size": 100,
    "learning_rate": 0.001,
    "epochs": 20,
}


def request_deterministic_tensorflow_ops() -> bool:
    """Ask TensorFlow to use deterministic operations when supported."""
    try:
        tf.config.experimental.enable_op_determinism()
        return True
    except (AttributeError, RuntimeError):
        return False


def set_random_state(seed: int) -> None:
    """Reset Python, NumPy, and TensorFlow random state before each fit."""
    tf.keras.backend.clear_session()
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def fit_one_seed(
    seed: int,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, float | int]:
    """Fit an isolated GraphConv model and evaluate every data split."""
    set_random_state(seed)
    with tempfile.TemporaryDirectory(prefix=f"day17_graphconv_seed_{seed}_") as model_dir:
        model = dc.models.GraphConvModel(
            n_tasks=1,
            mode="regression",
            model_dir=model_dir,
            **MODEL_CONFIG,
        )
        model.fit(train_dataset, nb_epoch=MODEL_CONFIG["epochs"])
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    train_mae = float(train_scores["mean_absolute_error"])
    valid_mae = float(valid_scores["mean_absolute_error"])
    test_mae = float(test_scores["mean_absolute_error"])
    return {
        "seed": seed,
        "train_mae": train_mae,
        "valid_mae": valid_mae,
        "test_mae": test_mae,
        "valid_minus_train_mae": valid_mae - train_mae,
        "test_minus_train_mae": test_mae - train_mae,
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render a short human-readable reproducibility report."""
    rows = [
        "| Seed | Train MAE | Valid MAE | Test MAE | Test − Train |",
        "| ---: | ---: | ---: | ---: | ---: |",
    ]
    rows.extend(
        "| {seed} | {train_mae:.4f} | {valid_mae:.4f} | {test_mae:.4f} | {test_minus_train_mae:.4f} |".format(
            **item
        )
        for item in report["per_seed"]
    )
    aggregate = report["aggregate"]
    return "\n".join(
        [
            "# DeepChem Day 17 GraphConv Reproducibility Report",
            "",
            f"Date: {report['date']}",
            "",
            "## Question",
            "",
            "How much does this fixed GraphConv baseline move when only the random seed changes?",
            "",
            "## Experimental control",
            "",
            "The dataset, graph featurizer, scaffold split, normalization transformer, model architecture, epochs, and MAE calculation are fixed. Only the random seed changes. Each fit uses an isolated temporary model directory.",
            "",
            "## Per-seed results",
            "",
            *rows,
            "",
            "## Aggregate",
            "",
            f"- Test MAE mean ± sample standard deviation: `{aggregate['test_mae_mean']:.4f} ± {aggregate['test_mae_sample_std']:.4f}`",
            f"- Test MAE range: `{aggregate['test_mae_min']:.4f}` to `{aggregate['test_mae_max']:.4f}`",
            f"- Mean test−train MAE gap: `{aggregate['test_train_gap_mean']:.4f}`",
            "",
            "## Interpretation",
            "",
            report["interpretation"]["main_takeaway"],
            "",
            report["interpretation"]["comparison_caution"],
            "",
        ]
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    deterministic_ops_requested = request_deterministic_tensorflow_ops()
    project_dir = Path(__file__).resolve().parents[1]
    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer="GraphConv",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(project_dir / "data" / "raw" / "day08_delaney"),
        save_dir=str(project_dir / "data" / "processed" / "day17_delaney_graph"),
    )
    train_dataset, valid_dataset, test_dataset = datasets
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    per_seed = [
        fit_one_seed(
            seed,
            train_dataset,
            valid_dataset,
            test_dataset,
            metric,
            transformers,
        )
        for seed in SEEDS
    ]
    train_maes = np.asarray([item["train_mae"] for item in per_seed], dtype=float)
    valid_maes = np.asarray([item["valid_mae"] for item in per_seed], dtype=float)
    test_maes = np.asarray([item["test_mae"] for item in per_seed], dtype=float)
    test_train_gaps = np.asarray(
        [item["test_minus_train_mae"] for item in per_seed], dtype=float
    )

    aggregate = {
        "train_mae_mean": float(train_maes.mean()),
        "valid_mae_mean": float(valid_maes.mean()),
        "test_mae_mean": float(test_maes.mean()),
        "test_mae_sample_std": float(test_maes.std(ddof=1)),
        "test_mae_min": float(test_maes.min()),
        "test_mae_max": float(test_maes.max()),
        "test_train_gap_mean": float(test_train_gaps.mean()),
    }
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Measure GraphConv baseline variation across controlled random seeds before model tuning or baseline claims.",
        "backend": {
            "deepchem_version": dc.__version__,
            "tensorflow_version": tf.__version__,
            "deterministic_tensorflow_ops_requested": deterministic_ops_requested,
        },
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "name": "Delaney / ESOL",
            "task": tasks[0],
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
            **MODEL_CONFIG,
            "seeds": SEEDS,
            "model_directory": "one temporary directory per seed",
        },
        "per_seed": per_seed,
        "aggregate": aggregate,
        "interpretation": {
            "main_takeaway": (
                "Across five controlled runs, test MAE was "
                f"{aggregate['test_mae_mean']:.4f} ± {aggregate['test_mae_sample_std']:.4f} "
                "(sample standard deviation). This summarizes sensitivity to model randomness under this fixed setup."
            ),
            "comparison_caution": (
                "Compare this distribution, rather than its best single run, with other baselines. "
                "A fair stronger conclusion would require repeated runs for every compared pipeline."
            ),
        },
    }

    json_path = project_dir / "reports" / "day17_graphconv_reproducibility.json"
    markdown_path = project_dir / "reports" / "day17_graphconv_reproducibility_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 17 GraphConv Reproducibility")
    print("=" * 43)
    for item in per_seed:
        print(
            f"Seed {item['seed']}: train={item['train_mae']:.4f}, "
            f"valid={item['valid_mae']:.4f}, test={item['test_mae']:.4f}"
        )
    print(
        "Test MAE mean +/- sample std: "
        f"{aggregate['test_mae_mean']:.4f} +/- {aggregate['test_mae_sample_std']:.4f}"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
