"""Day 22: test whether Day 21 molecule-level error patterns persist across seeds."""

from __future__ import annotations

import itertools
import json
import random
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
import tensorflow as tf
from rdkit import RDLogger, rdBase
from sklearn.ensemble import RandomForestRegressor


SEEDS = [7, 21, 42, 99, 123]
GRAPH_DROPOUT = 0.2
TOP_N = 10
STABLE_WIN_MINIMUM = 4
TIE_TOLERANCE = 1e-12
GRAPH_MODEL_CONFIG = {
    "graph_conv_layers": [64, 64],
    "dense_layer_size": 128,
    "batch_size": 100,
    "learning_rate": 0.001,
    "epochs": 20,
}


def request_deterministic_tensorflow_ops() -> bool:
    """Ask TensorFlow for deterministic operations when the backend supports it."""
    try:
        tf.config.experimental.enable_op_determinism()
        return True
    except (AttributeError, RuntimeError):
        return False


def set_graphconv_random_state(seed: int) -> None:
    """Reset all GraphConv training random states before one isolated fit."""
    tf.keras.backend.clear_session()
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Restore labels or predictions to the original log-solubility scale."""
    restored = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored = transformer.untransform(restored)
    return restored.reshape(-1)


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Replace non-finite descriptor values before fitting a scikit-learn model."""
    features = np.asarray(dataset.X, dtype=float)
    features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
    return dc.data.NumpyDataset(
        X=features,
        y=dataset.y,
        w=dataset.w,
        ids=dataset.ids,
    )


def fit_graphconv(
    seed: int,
    train_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit one Day20 GraphConv reference model and predict original-scale labels."""
    set_graphconv_random_state(seed)
    with tempfile.TemporaryDirectory(prefix=f"day22_graphconv_seed_{seed}_") as model_dir:
        model = dc.models.GraphConvModel(
            n_tasks=1,
            mode="regression",
            dropout=GRAPH_DROPOUT,
            model_dir=model_dir,
            **GRAPH_MODEL_CONFIG,
        )
        model.fit(train_dataset, nb_epoch=GRAPH_MODEL_CONFIG["epochs"])
        return model.predict(test_dataset, transformers=transformers).reshape(-1)


def fit_descriptor_forest(
    seed: int,
    train_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit one descriptor Random Forest with the matching recorded seed."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=seed,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory(prefix=f"day22_descriptor_rf_seed_{seed}_") as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        return model.predict(test_dataset, transformers=transformers).reshape(-1)


def top_error_indices(errors: np.ndarray) -> set[int]:
    """Return the indices of a model's TOP_N largest absolute errors."""
    ranked = np.argsort(-errors, kind="stable")[:TOP_N]
    return {int(index) for index in ranked}


def top_set_stability(top_sets: list[set[int]]) -> dict[str, float | int]:
    """Summarize pairwise top-error-set overlap across runs of one model."""
    shared_counts = []
    jaccard_scores = []
    for first, second in itertools.combinations(top_sets, 2):
        intersection = len(first & second)
        union = len(first | second)
        shared_counts.append(intersection)
        jaccard_scores.append(intersection / union)
    return {
        "n_seed_pairs": len(shared_counts),
        "mean_shared_top_n": float(np.mean(shared_counts)),
        "min_shared_top_n": int(np.min(shared_counts)),
        "max_shared_top_n": int(np.max(shared_counts)),
        "mean_jaccard": float(np.mean(jaccard_scores)),
    }


def ranked_records(
    records: list[dict[str, Any]],
    sort_key: str,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Return a compact, deterministic set of records for the Markdown report."""
    return sorted(records, key=lambda item: item[sort_key], reverse=True)[:limit]


def render_compact_records(
    records: list[dict[str, Any]],
    count_key: str,
) -> list[str]:
    """Format five molecule-level stability examples without implying mechanism."""
    if not records:
        return ["No molecule met this descriptive threshold."]
    return [
        "| `{smiles}` | {count}/5 | {graphconv_mean_absolute_error:.3f} | "
        "{descriptor_rf_mean_absolute_error:.3f} | {mean_error_difference:.3f} |".format(
            count=record[count_key],
            **record,
        )
        for record in records
    ]


def render_markdown(report: dict[str, Any]) -> str:
    """Render a concise, learner-facing Day22 report."""
    summary = report["summary"]
    top_sets = report["top_error_set_stability"]
    per_seed_rows = [
        "| Seed | GraphConv MAE | Descriptor RF MAE | Graph − descriptor | "
        "Graph wins | Descriptor wins | Shared top-10 errors |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    per_seed_rows.extend(
        "| {seed} | {graphconv_mae:.4f} | {descriptor_rf_mae:.4f} | "
        "{graphconv_minus_descriptor_mae:.4f} | {graphconv_wins} | "
        "{descriptor_rf_wins} | {matched_top_error_overlap_count} |".format(**item)
        for item in report["per_seed"]
    )
    stability_rows = [
        "| Comparison | Mean shared top-10 molecules | Range | Mean Jaccard overlap |",
        "| --- | ---: | --- | ---: |",
        "| GraphConv across seed pairs | "
        f"{top_sets['graphconv_within_model']['mean_shared_top_n']:.2f} | "
        f"{top_sets['graphconv_within_model']['min_shared_top_n']}–"
        f"{top_sets['graphconv_within_model']['max_shared_top_n']} | "
        f"{top_sets['graphconv_within_model']['mean_jaccard']:.3f} |",
        "| Descriptor RF across seed pairs | "
        f"{top_sets['descriptor_rf_within_model']['mean_shared_top_n']:.2f} | "
        f"{top_sets['descriptor_rf_within_model']['min_shared_top_n']}–"
        f"{top_sets['descriptor_rf_within_model']['max_shared_top_n']} | "
        f"{top_sets['descriptor_rf_within_model']['mean_jaccard']:.3f} |",
        "| GraphConv vs Descriptor RF, matched seeds | "
        f"{top_sets['matched_cross_model']['mean_shared_top_n']:.2f} | "
        f"{top_sets['matched_cross_model']['min_shared_top_n']}–"
        f"{top_sets['matched_cross_model']['max_shared_top_n']} | "
        f"{top_sets['matched_cross_model']['mean_jaccard']:.3f} |",
    ]
    graph_win_examples = ranked_records(
        report["stable_graphconv_win_examples"], "graphconv_win_seed_count"
    )
    descriptor_win_examples = ranked_records(
        report["stable_descriptor_win_examples"], "descriptor_rf_win_seed_count"
    )
    return "\n".join(
        [
            "# DeepChem Day 22 Error-pattern Stability Report",
            "",
            f"Date: {report['date']}",
            "",
            "## Scope",
            "",
            "This is a five-seed follow-up to Day21. The scaffold split, test molecules, labels, GraphConv architecture, dropout=0.2 setting, descriptor featurizer, and Random Forest size are fixed. Each matched seed trains one GraphConv and one descriptor Random Forest. All errors use original log-solubility units.",
            "",
            "The test set was inspected earlier in this learning track, so this is a post-selection reference diagnostic—not a new blind-test generalization claim.",
            "",
            "## Per-seed comparison",
            "",
            *per_seed_rows,
            "",
            "## Aggregate results",
            "",
            f"- GraphConv MAE: `{summary['graphconv_mae_mean']:.4f} ± {summary['graphconv_mae_sample_std']:.4f}`",
            f"- Descriptor RF MAE: `{summary['descriptor_rf_mae_mean']:.4f} ± {summary['descriptor_rf_mae_sample_std']:.4f}`",
            f"- Mean per-molecule error difference (GraphConv − descriptor): `{summary['mean_error_difference']:.4f}`",
            f"- Molecules where GraphConv has lower error in at least {STABLE_WIN_MINIMUM}/5 seeds: `{summary['stable_graphconv_win_molecules']}`",
            f"- Molecules where Descriptor RF has lower error in at least {STABLE_WIN_MINIMUM}/5 seeds: `{summary['stable_descriptor_win_molecules']}`",
            f"- Mixed/no stable winner by this descriptive rule: `{summary['mixed_outcome_molecules']}`",
            "",
            "## Is top-error identity stable?",
            "",
            *stability_rows,
            "",
            "Within-model overlap is the necessary context for cross-model overlap. A low GraphConv-vs-descriptor overlap is more informative when each model's own top-10 set also has reasonable cross-seed stability. These are descriptive overlap summaries, not hypothesis tests.",
            "",
            "## Example molecules with stable error direction",
            "",
            "### GraphConv lower error in at least 4/5 seeds",
            "",
            "| SMILES | GraphConv-win seeds | GraphConv mean abs. error | Descriptor mean abs. error | Graph − descriptor |",
            "| --- | ---: | ---: | ---: | ---: |",
            *render_compact_records(graph_win_examples, "graphconv_win_seed_count"),
            "",
            "### Descriptor RF lower error in at least 4/5 seeds",
            "",
            "| SMILES | Descriptor-win seeds | GraphConv mean abs. error | Descriptor mean abs. error | Graph − descriptor |",
            "| --- | ---: | ---: | ---: | ---: |",
            *render_compact_records(descriptor_win_examples, "descriptor_rf_win_seed_count"),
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
    data_dir = project_dir / "data" / "raw" / "day08_delaney"

    graph_tasks, graph_datasets, graph_transformers = dc.molnet.load_delaney(
        featurizer="GraphConv",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(project_dir / "data" / "processed" / "day22_graphconv"),
    )
    descriptor_tasks, descriptor_datasets, descriptor_transformers = dc.molnet.load_delaney(
        featurizer=dc.feat.RDKitDescriptors(),
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(project_dir / "data" / "processed" / "day22_rdkit_descriptors"),
    )
    graph_train, _graph_valid, graph_test = graph_datasets
    raw_descriptor_train, _descriptor_valid, raw_descriptor_test = descriptor_datasets
    descriptor_train = clean_dataset(raw_descriptor_train)
    descriptor_test = clean_dataset(raw_descriptor_test)

    if list(graph_tasks) != list(descriptor_tasks):
        raise RuntimeError("Graph and descriptor task labels do not match.")
    graph_ids = np.asarray(graph_test.ids, dtype=str)
    descriptor_ids = np.asarray(descriptor_test.ids, dtype=str)
    if not np.array_equal(graph_ids, descriptor_ids):
        raise RuntimeError("Graph and descriptor test IDs do not match.")
    true_values = untransform_labels(graph_test.y, graph_transformers)
    descriptor_true_values = untransform_labels(
        raw_descriptor_test.y, descriptor_transformers
    )
    if not np.allclose(true_values, descriptor_true_values):
        raise RuntimeError("Graph and descriptor test labels do not match.")

    graph_error_runs = []
    descriptor_error_runs = []
    graph_top_sets = []
    descriptor_top_sets = []
    per_seed = []
    for seed in SEEDS:
        graph_predictions = fit_graphconv(
            seed, graph_train, graph_test, graph_transformers
        )
        descriptor_predictions = fit_descriptor_forest(
            seed, descriptor_train, descriptor_test, descriptor_transformers
        )
        graph_errors = np.abs(graph_predictions - true_values)
        descriptor_errors = np.abs(descriptor_predictions - true_values)
        difference = graph_errors - descriptor_errors
        graph_top = top_error_indices(graph_errors)
        descriptor_top = top_error_indices(descriptor_errors)
        graph_error_runs.append(graph_errors)
        descriptor_error_runs.append(descriptor_errors)
        graph_top_sets.append(graph_top)
        descriptor_top_sets.append(descriptor_top)
        per_seed.append(
            {
                "seed": seed,
                "graphconv_mae": float(graph_errors.mean()),
                "descriptor_rf_mae": float(descriptor_errors.mean()),
                "graphconv_minus_descriptor_mae": float(difference.mean()),
                "graphconv_wins": int(np.sum(difference < -TIE_TOLERANCE)),
                "descriptor_rf_wins": int(np.sum(difference > TIE_TOLERANCE)),
                "ties": int(np.sum(np.abs(difference) <= TIE_TOLERANCE)),
                "matched_top_error_overlap_count": len(graph_top & descriptor_top),
                "matched_top_error_overlap_indices": sorted(graph_top & descriptor_top),
            }
        )

    graph_error_matrix = np.asarray(graph_error_runs, dtype=float)
    descriptor_error_matrix = np.asarray(descriptor_error_runs, dtype=float)
    difference_matrix = graph_error_matrix - descriptor_error_matrix
    graph_win_counts = np.sum(difference_matrix < -TIE_TOLERANCE, axis=0)
    descriptor_win_counts = np.sum(difference_matrix > TIE_TOLERANCE, axis=0)
    tie_counts = np.sum(np.abs(difference_matrix) <= TIE_TOLERANCE, axis=0)
    graph_top_counts = np.asarray(
        [sum(index in top_set for top_set in graph_top_sets) for index in range(len(graph_ids))]
    )
    descriptor_top_counts = np.asarray(
        [
            sum(index in top_set for top_set in descriptor_top_sets)
            for index in range(len(graph_ids))
        ]
    )
    per_molecule = []
    for index, smiles in enumerate(graph_ids):
        graph_wins = int(graph_win_counts[index])
        descriptor_wins = int(descriptor_win_counts[index])
        if graph_wins >= STABLE_WIN_MINIMUM:
            stability_label = "GraphConv lower error in at least 4/5 seeds"
        elif descriptor_wins >= STABLE_WIN_MINIMUM:
            stability_label = "Descriptor RF lower error in at least 4/5 seeds"
        else:
            stability_label = "mixed or no stable winner"
        per_molecule.append(
            {
                "input_order": index + 1,
                "smiles": str(smiles),
                "true_log_solubility": float(true_values[index]),
                "graphconv_mean_absolute_error": float(graph_error_matrix[:, index].mean()),
                "descriptor_rf_mean_absolute_error": float(
                    descriptor_error_matrix[:, index].mean()
                ),
                "mean_error_difference": float(difference_matrix[:, index].mean()),
                "graphconv_win_seed_count": graph_wins,
                "descriptor_rf_win_seed_count": descriptor_wins,
                "tie_seed_count": int(tie_counts[index]),
                "graphconv_top_10_seed_count": int(graph_top_counts[index]),
                "descriptor_rf_top_10_seed_count": int(descriptor_top_counts[index]),
                "stability_label": stability_label,
            }
        )

    stable_graphconv_wins = [
        record
        for record in per_molecule
        if record["graphconv_win_seed_count"] >= STABLE_WIN_MINIMUM
    ]
    stable_descriptor_wins = [
        record
        for record in per_molecule
        if record["descriptor_rf_win_seed_count"] >= STABLE_WIN_MINIMUM
    ]
    mixed_outcomes = len(per_molecule) - len(stable_graphconv_wins) - len(stable_descriptor_wins)
    matched_overlap_counts = np.asarray(
        [item["matched_top_error_overlap_count"] for item in per_seed], dtype=float
    )
    matched_jaccards = np.asarray(
        [
            item["matched_top_error_overlap_count"]
            / (2 * TOP_N - item["matched_top_error_overlap_count"])
            for item in per_seed
        ],
        dtype=float,
    )
    top_error_set_stability = {
        "graphconv_within_model": top_set_stability(graph_top_sets),
        "descriptor_rf_within_model": top_set_stability(descriptor_top_sets),
        "matched_cross_model": {
            "n_matched_seed_pairs": len(SEEDS),
            "mean_shared_top_n": float(matched_overlap_counts.mean()),
            "min_shared_top_n": int(matched_overlap_counts.min()),
            "max_shared_top_n": int(matched_overlap_counts.max()),
            "mean_jaccard": float(matched_jaccards.mean()),
        },
    }
    graph_maes = np.asarray([item["graphconv_mae"] for item in per_seed], dtype=float)
    descriptor_maes = np.asarray(
        [item["descriptor_rf_mae"] for item in per_seed], dtype=float
    )
    summary = {
        "n_test_samples": len(graph_ids),
        "n_matched_seeds": len(SEEDS),
        "graphconv_mae_mean": float(graph_maes.mean()),
        "graphconv_mae_sample_std": float(graph_maes.std(ddof=1)),
        "descriptor_rf_mae_mean": float(descriptor_maes.mean()),
        "descriptor_rf_mae_sample_std": float(descriptor_maes.std(ddof=1)),
        "mean_error_difference": float(difference_matrix.mean()),
        "stable_graphconv_win_molecules": len(stable_graphconv_wins),
        "stable_descriptor_win_molecules": len(stable_descriptor_wins),
        "mixed_outcome_molecules": mixed_outcomes,
    }
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Check whether the Day21 GraphConv-versus-descriptor molecule-level error pattern persists across matched random seeds.",
        "dataset": {
            "name": "Delaney / ESOL",
            "task": graph_tasks[0],
            "splitter": "scaffold",
            "test_set_size": len(graph_ids),
            "label_scale": "original log-solubility",
            "test_evaluation_label": "post-selection reference diagnostic; test set inspected in earlier learning days",
        },
        "experimental_controls": {
            "seeds": SEEDS,
            "fixed": [
                "same Delaney scaffold split and test molecule order",
                "same original-scale labels",
                "same GraphConv architecture, dropout=0.2, batch size, learning rate, and epochs",
                "same RDKitDescriptors featurizer and 100-tree Random Forest",
            ],
            "varied": "the recorded random seed for both model fits",
            "stable_win_rule": f"at least {STABLE_WIN_MINIMUM} of {len(SEEDS)} seeds; descriptive, not a statistical significance test",
            "top_error_definition": f"largest {TOP_N} absolute errors within one fitted model",
        },
        "models": {
            "graphconv": {
                "dropout": GRAPH_DROPOUT,
                **GRAPH_MODEL_CONFIG,
            },
            "descriptor_random_forest": {
                "featurizer": "RDKitDescriptors",
                "n_estimators": 100,
            },
        },
        "backend": {
            "deepchem_version": dc.__version__,
            "tensorflow_version": tf.__version__,
            "rdkit_version": rdBase.rdkitVersion,
            "deterministic_tensorflow_ops_requested": deterministic_ops_requested,
        },
        "per_seed": per_seed,
        "summary": summary,
        "top_error_set_stability": top_error_set_stability,
        "stable_graphconv_win_examples": sorted(
            stable_graphconv_wins,
            key=lambda item: item["mean_error_difference"],
        )[:5],
        "stable_descriptor_win_examples": sorted(
            stable_descriptor_wins,
            key=lambda item: item["mean_error_difference"],
            reverse=True,
        )[:5],
        "per_molecule_records": per_molecule,
        "interpretation": (
            f"Across {len(SEEDS)} matched seeds, Descriptor RF has lower mean test MAE "
            f"({summary['descriptor_rf_mae_mean']:.4f} ± {summary['descriptor_rf_mae_sample_std']:.4f}) "
            f"than GraphConv ({summary['graphconv_mae_mean']:.4f} ± {summary['graphconv_mae_sample_std']:.4f}). "
            f"The per-molecule error direction is stable by the at-least-{STABLE_WIN_MINIMUM}/5 rule for "
            f"{summary['stable_graphconv_win_molecules']} GraphConv-favored and "
            f"{summary['stable_descriptor_win_molecules']} descriptor-favored molecules. "
            "Interpret cross-model top-error overlap only together with each model's within-model top-error stability. "
            "Even a persistent error-pattern difference is evidence about this dataset and protocol, not proof of a chemical mechanism, model complementarity in general, or blind-test performance."
        ),
    }

    json_path = project_dir / "reports" / "day22_error_pattern_stability.json"
    markdown_path = project_dir / "reports" / "day22_error_pattern_stability_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 22 Error-pattern Stability")
    print("=" * 43)
    for item in per_seed:
        print(
            f"Seed {item['seed']}: GraphConv={item['graphconv_mae']:.4f}, "
            f"Descriptor RF={item['descriptor_rf_mae']:.4f}, "
            f"shared top-{TOP_N}={item['matched_top_error_overlap_count']}"
        )
    print(
        "Mean MAE (GraphConv / Descriptor RF): "
        f"{summary['graphconv_mae_mean']:.4f} / {summary['descriptor_rf_mae_mean']:.4f}"
    )
    print(
        "Stable wins (GraphConv / Descriptor RF / mixed): "
        f"{summary['stable_graphconv_win_molecules']} / "
        f"{summary['stable_descriptor_win_molecules']} / "
        f"{summary['mixed_outcome_molecules']}"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
