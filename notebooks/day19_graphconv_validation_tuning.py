"""Day 19: choose one GraphConv dropout value using validation data only."""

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


SEEDS = [7, 42]
DROPOUT_CANDIDATES = [0.0, 0.1, 0.2]
FIXED_MODEL_CONFIG = {
    "graph_conv_layers": [64, 64],
    "dense_layer_size": 128,
    "batch_size": 100,
    "learning_rate": 0.001,
    "epochs": 20,
}


def request_deterministic_tensorflow_ops() -> bool:
    """Ask TensorFlow for deterministic operations when the runtime supports it."""
    try:
        tf.config.experimental.enable_op_determinism()
        return True
    except (AttributeError, RuntimeError):
        return False


def set_random_state(seed: int) -> None:
    """Reset random state before one independent model fit."""
    tf.keras.backend.clear_session()
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def fit_candidate(
    dropout: float,
    seed: int,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, float | int]:
    """Fit one candidate and evaluate train/validation data only."""
    set_random_state(seed)
    with tempfile.TemporaryDirectory(
        prefix=f"day19_dropout_{dropout}_seed_{seed}_"
    ) as model_dir:
        model = dc.models.GraphConvModel(
            n_tasks=1,
            dropout=dropout,
            mode="regression",
            model_dir=model_dir,
            **FIXED_MODEL_CONFIG,
        )
        model.fit(train_dataset, nb_epoch=FIXED_MODEL_CONFIG["epochs"])
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)

    train_mae = float(train_scores["mean_absolute_error"])
    valid_mae = float(valid_scores["mean_absolute_error"])
    return {
        "seed": seed,
        "train_mae": train_mae,
        "valid_mae": valid_mae,
        "valid_minus_train_mae": valid_mae - train_mae,
    }


def summarize_candidate(dropout: float, trials: list[dict[str, float | int]]) -> dict[str, Any]:
    """Summarize validation performance for one dropout candidate."""
    train_maes = np.asarray([trial["train_mae"] for trial in trials], dtype=float)
    valid_maes = np.asarray([trial["valid_mae"] for trial in trials], dtype=float)
    return {
        "dropout": dropout,
        "trials": trials,
        "train_mae_mean": float(train_maes.mean()),
        "valid_mae_mean": float(valid_maes.mean()),
        "valid_mae_sample_std": float(valid_maes.std(ddof=1)),
        "valid_mae_min": float(valid_maes.min()),
        "valid_mae_max": float(valid_maes.max()),
        "valid_train_gap_mean": float((valid_maes - train_maes).mean()),
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render the validation-only tuning screen as Markdown."""
    rows = [
        "| Dropout | Train MAE mean | Valid MAE mean | Valid sample std | Valid range | Mean valid−train gap |",
        "| ---: | ---: | ---: | ---: | --- | ---: |",
    ]
    rows.extend(
        "| {dropout:.1f} | {train_mae_mean:.4f} | {valid_mae_mean:.4f} | {valid_mae_sample_std:.4f} | {valid_mae_min:.4f}–{valid_mae_max:.4f} | {valid_train_gap_mean:.4f} |".format(
            **candidate
        )
        for candidate in report["candidates"]
    )
    selected = report["selection"]
    return "\n".join(
        [
            "# DeepChem Day 19 GraphConv Validation Tuning Report",
            "",
            f"Date: {report['date']}",
            "",
            "## Question",
            "",
            "Which dropout setting should move forward based on validation data, with all other model settings fixed?",
            "",
            "## Experimental control",
            "",
            "Only dropout changes. Every candidate uses the same Delaney/ESOL graph data, scaffold split, normalization transformer, architecture, learning rate, batch size, and epochs. Each candidate is fitted with two seeds. Test MAE is not calculated in this script.",
            "",
            "## Candidate summary",
            "",
            *rows,
            "",
            "## Selected configuration",
            "",
            f"- Selected dropout: `{selected['dropout']:.1f}`",
            f"- Selection rule: lowest mean validation MAE across seeds `{selected['seeds']}`",
            f"- Selected validation MAE: `{selected['valid_mae_mean']:.4f} ± {selected['valid_mae_sample_std']:.4f}`",
            f"- Margin versus runner-up: `{selected['margin_to_runner_up']:.4f}` validation MAE",
            f"- Selection status: {selected['selection_status']}",
            "",
            "## Interpretation",
            "",
            report["interpretation"],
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
        save_dir=str(project_dir / "data" / "processed" / "day19_delaney_graph"),
    )
    train_dataset, valid_dataset, _test_dataset = datasets
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    candidates = []
    for dropout in DROPOUT_CANDIDATES:
        trials = [
            fit_candidate(
                dropout,
                seed,
                train_dataset,
                valid_dataset,
                metric,
                transformers,
            )
            for seed in SEEDS
        ]
        candidates.append(summarize_candidate(dropout, trials))

    ranked_candidates = sorted(
        candidates,
        key=lambda candidate: candidate["valid_mae_mean"],
    )
    selected = ranked_candidates[0]
    runner_up = ranked_candidates[1]
    margin_to_runner_up = (
        runner_up["valid_mae_mean"] - selected["valid_mae_mean"]
    )
    selection_status = (
        "provisional: the mean advantage is smaller than the observed seed variation"
        if margin_to_runner_up
        < max(selected["valid_mae_sample_std"], runner_up["valid_mae_sample_std"])
        else "supported by the two-seed validation screen"
    )
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Use validation data only to screen one GraphConv regularization hyperparameter.",
        "backend": {
            "deepchem_version": dc.__version__,
            "tensorflow_version": tf.__version__,
            "deterministic_tensorflow_ops_requested": deterministic_ops_requested,
        },
        "dataset": {
            "name": "Delaney / ESOL",
            "task": tasks[0],
            "featurizer": "GraphConv",
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
            "samples_used": {"train": len(train_dataset), "valid": len(valid_dataset)},
            "test_used_for_selection": False,
        },
        "fixed_model_config": FIXED_MODEL_CONFIG,
        "seeds": SEEDS,
        "candidates": candidates,
        "selection": {
            "dropout": selected["dropout"],
            "seeds": SEEDS,
            "valid_mae_mean": selected["valid_mae_mean"],
            "valid_mae_sample_std": selected["valid_mae_sample_std"],
            "runner_up_dropout": runner_up["dropout"],
            "margin_to_runner_up": margin_to_runner_up,
            "selection_status": selection_status,
            "rule": "lowest mean validation MAE",
        },
        "interpretation": (
            f"Dropout {selected['dropout']:.1f} has the lowest mean validation MAE in this small two-seed screen. "
            f"Its {margin_to_runner_up:.4f} advantage over dropout {runner_up['dropout']:.1f} is smaller than the observed seed variation, "
            "so it is only a provisional candidate for later held-out test evaluation, not established improvement."
        ),
    }

    json_path = project_dir / "reports" / "day19_graphconv_validation_tuning.json"
    markdown_path = project_dir / "reports" / "day19_graphconv_validation_tuning_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 19 GraphConv Validation Tuning")
    print("=" * 46)
    for candidate in candidates:
        print(
            f"dropout={candidate['dropout']:.1f}: "
            f"valid MAE={candidate['valid_mae_mean']:.4f} +/- "
            f"{candidate['valid_mae_sample_std']:.4f}"
        )
    print(f"Selected dropout: {selected['dropout']:.1f}")
    print("Test data used for selection: False")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
