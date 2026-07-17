"""Day 20: post-selection reference evaluation of the tuned GraphConv dropout."""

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
BASELINE_DROPOUT = 0.0
SELECTED_DROPOUT = 0.2
FIXED_MODEL_CONFIG = {
    "graph_conv_layers": [64, 64],
    "dense_layer_size": 128,
    "batch_size": 100,
    "learning_rate": 0.001,
    "epochs": 20,
}


def request_deterministic_tensorflow_ops() -> bool:
    """Ask TensorFlow for deterministic operations when supported."""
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


def fit_one_seed(
    seed: int,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, float | int]:
    """Fit the selected dropout configuration and evaluate every split."""
    set_random_state(seed)
    with tempfile.TemporaryDirectory(
        prefix=f"day20_dropout_{SELECTED_DROPOUT}_seed_{seed}_"
    ) as model_dir:
        model = dc.models.GraphConvModel(
            n_tasks=1,
            mode="regression",
            dropout=SELECTED_DROPOUT,
            model_dir=model_dir,
            **FIXED_MODEL_CONFIG,
        )
        model.fit(train_dataset, nb_epoch=FIXED_MODEL_CONFIG["epochs"])
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    return {
        "seed": seed,
        "train_mae": float(train_scores["mean_absolute_error"]),
        "valid_mae": float(valid_scores["mean_absolute_error"]),
        "test_mae": float(test_scores["mean_absolute_error"]),
    }


def summarize(records: list[dict[str, Any]]) -> dict[str, float]:
    """Summarize score distributions using sample standard deviation."""
    train = np.asarray([item["train_mae"] for item in records], dtype=float)
    valid = np.asarray([item["valid_mae"] for item in records], dtype=float)
    test = np.asarray([item["test_mae"] for item in records], dtype=float)
    return {
        "train_mae_mean": float(train.mean()),
        "valid_mae_mean": float(valid.mean()),
        "test_mae_mean": float(test.mean()),
        "test_mae_sample_std": float(test.std(ddof=1)),
        "test_mae_min": float(test.min()),
        "test_mae_max": float(test.max()),
        "test_train_gap_mean": float((test - train).mean()),
    }


def load_baseline_records(project_dir: Path) -> list[dict[str, Any]]:
    """Load the Day 17 untuned baseline records for paired comparison."""
    report_path = project_dir / "reports" / "day17_graphconv_reproducibility.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    records = report["per_seed"]
    if [item["seed"] for item in records] != SEEDS:
        raise RuntimeError("Day 17 seed order does not match Day 20.")
    return records


def render_markdown(report: dict[str, Any]) -> str:
    """Render a post-selection, paired-seed comparison report."""
    rows = [
        "| Seed | Baseline test MAE (`dropout=0.0`) | Selected test MAE (`dropout=0.2`) | Selected − baseline |",
        "| ---: | ---: | ---: | ---: |",
    ]
    rows.extend(
        "| {seed} | {baseline_test_mae:.4f} | {selected_test_mae:.4f} | {selected_minus_baseline:.4f} |".format(
            **item
        )
        for item in report["paired_test_comparison"]
    )
    baseline = report["baseline_summary"]
    selected = report["selected_summary"]
    paired = report["paired_difference_summary"]
    return "\n".join(
        [
            "# DeepChem Day 20 GraphConv Post-selection Reference Evaluation",
            "",
            f"Date: {report['date']}",
            "",
            "## Scope",
            "",
            "Day19 selected dropout using validation data only. This report evaluates that selected configuration across five seeds and compares it with the Day17 dropout=0.0 baseline using matched seeds. The test set had been inspected in earlier learning days, so this is a post-selection reference evaluation, not a pristine unseen-test claim.",
            "",
            "## Paired test comparison",
            "",
            *rows,
            "",
            "## Distribution summary",
            "",
            "| Configuration | Test MAE mean | Sample std | Range | Mean test−train gap |",
            "| --- | ---: | ---: | --- | ---: |",
            f"| dropout=0.0 baseline | {baseline['test_mae_mean']:.4f} | {baseline['test_mae_sample_std']:.4f} | {baseline['test_mae_min']:.4f}–{baseline['test_mae_max']:.4f} | {baseline['test_train_gap_mean']:.4f} |",
            f"| dropout=0.2 selected | {selected['test_mae_mean']:.4f} | {selected['test_mae_sample_std']:.4f} | {selected['test_mae_min']:.4f}–{selected['test_mae_max']:.4f} | {selected['test_train_gap_mean']:.4f} |",
            "",
            "## Interpretation",
            "",
            report["interpretation"],
            "",
            f"- Mean paired difference (selected − baseline): `{paired['mean_selected_minus_baseline']:.4f}`",
            f"- Sample standard deviation of paired differences: `{paired['sample_std_selected_minus_baseline']:.4f}`",
            f"- Seeds improved by selected dropout: `{paired['seeds_improved']}/{len(report['paired_test_comparison'])}`",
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
        save_dir=str(project_dir / "data" / "processed" / "day20_delaney_graph"),
    )
    train_dataset, valid_dataset, test_dataset = datasets
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")
    selected_records = [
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
    baseline_records = load_baseline_records(project_dir)
    paired_records = []
    for baseline, selected in zip(baseline_records, selected_records):
        if baseline["seed"] != selected["seed"]:
            raise RuntimeError("Paired records have mismatched seeds.")
        paired_records.append(
            {
                "seed": selected["seed"],
                "baseline_test_mae": baseline["test_mae"],
                "selected_test_mae": selected["test_mae"],
                "selected_minus_baseline": selected["test_mae"] - baseline["test_mae"],
            }
        )
    paired_differences = np.asarray(
        [item["selected_minus_baseline"] for item in paired_records], dtype=float
    )
    baseline_summary = summarize(baseline_records)
    selected_summary = summarize(selected_records)
    paired_summary = {
        "mean_selected_minus_baseline": float(paired_differences.mean()),
        "sample_std_selected_minus_baseline": float(paired_differences.std(ddof=1)),
        "seeds_improved": int(np.sum(paired_differences < 0)),
    }
    direction = "lower" if paired_summary["mean_selected_minus_baseline"] < 0 else "higher"
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Evaluate the validation-selected GraphConv dropout across matched seeds.",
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
            "samples": {
                "train": len(train_dataset),
                "valid": len(valid_dataset),
                "test": len(test_dataset),
            },
            "test_evaluation_label": "post-selection reference evaluation",
        },
        "model": {**FIXED_MODEL_CONFIG, "seeds": SEEDS},
        "baseline_dropout": BASELINE_DROPOUT,
        "selected_dropout": SELECTED_DROPOUT,
        "baseline_summary": baseline_summary,
        "selected_summary": selected_summary,
        "selected_per_seed": selected_records,
        "paired_test_comparison": paired_records,
        "paired_difference_summary": paired_summary,
        "interpretation": (
            f"Across matched seeds, the selected dropout has a {abs(paired_summary['mean_selected_minus_baseline']):.4f} {direction} "
            "mean test MAE than the baseline. Treat this as a post-selection reference result; the paired-difference spread and the earlier small validation margin limit how strongly the difference can be interpreted."
        ),
    }

    json_path = project_dir / "reports" / "day20_graphconv_post_selection_evaluation.json"
    markdown_path = project_dir / "reports" / "day20_graphconv_post_selection_evaluation_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 20 GraphConv Post-selection Evaluation")
    print("=" * 54)
    for item in paired_records:
        print(
            f"Seed {item['seed']}: baseline={item['baseline_test_mae']:.4f}, "
            f"selected={item['selected_test_mae']:.4f}, "
            f"difference={item['selected_minus_baseline']:.4f}"
        )
    print(
        "Mean selected - baseline test MAE: "
        f"{paired_summary['mean_selected_minus_baseline']:.4f} +/- "
        f"{paired_summary['sample_std_selected_minus_baseline']:.4f}"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
