"""Day 23: select a fixed GraphConv/descriptor blend using validation data only."""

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
from rdkit import RDLogger, rdBase
from sklearn.ensemble import RandomForestRegressor


SEEDS = [7, 21, 42, 99, 123]
DESCRIPTOR_WEIGHTS = [0.0, 0.25, 0.5, 0.75, 1.0]
GRAPH_DROPOUT = 0.2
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
    """Reset random states before one independent GraphConv fit."""
    tf.keras.backend.clear_session()
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Restore labels or predictions to original log-solubility units."""
    restored = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored = transformer.untransform(restored)
    return restored.reshape(-1)


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Return finite numeric descriptor features for scikit-learn."""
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
    valid_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit one fixed GraphConv and predict the validation split only."""
    set_graphconv_random_state(seed)
    with tempfile.TemporaryDirectory(prefix=f"day23_graphconv_seed_{seed}_") as model_dir:
        model = dc.models.GraphConvModel(
            n_tasks=1,
            mode="regression",
            dropout=GRAPH_DROPOUT,
            model_dir=model_dir,
            **GRAPH_MODEL_CONFIG,
        )
        model.fit(train_dataset, nb_epoch=GRAPH_MODEL_CONFIG["epochs"])
        return model.predict(valid_dataset, transformers=transformers).reshape(-1)


def fit_descriptor_forest(
    seed: int,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit one fixed descriptor Random Forest and predict validation only."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=seed,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory(prefix=f"day23_descriptor_rf_seed_{seed}_") as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        return model.predict(valid_dataset, transformers=transformers).reshape(-1)


def mae(predictions: np.ndarray, true_values: np.ndarray) -> float:
    """Calculate MAE on the common, original label scale."""
    return float(np.mean(np.abs(predictions - true_values)))


def describe_weight(weight: float) -> str:
    """Give each fixed blending weight a transparent interpretation."""
    if np.isclose(weight, 0.0):
        return "GraphConv only"
    if np.isclose(weight, 1.0):
        return "Descriptor RF only"
    return f"{weight:.2f} × Descriptor RF + {1.0 - weight:.2f} × GraphConv"


def render_markdown(report: dict[str, Any]) -> str:
    """Render the validation-only ensemble-screen report."""
    candidates = report["candidate_summary"]
    selected = report["selection"]
    rows = [
        "| Descriptor RF weight | Prediction rule | Mean validation MAE | Sample std | Range | Seeds better than both components |",
        "| ---: | --- | ---: | ---: | --- | ---: |",
    ]
    rows.extend(
        "| {descriptor_weight:.2f} | {description} | {validation_mae_mean:.4f} | "
        "{validation_mae_sample_std:.4f} | {validation_mae_min:.4f}–"
        "{validation_mae_max:.4f} | {seeds_better_than_both_components}/{n_seeds} |".format(
            **item
        )
        for item in candidates
    )
    per_seed_rows = [
        "| Seed | GraphConv validation MAE | Descriptor RF validation MAE | Selected-rule validation MAE |",
        "| ---: | ---: | ---: | ---: |",
    ]
    per_seed_rows.extend(
        "| {seed} | {graphconv_validation_mae:.4f} | {descriptor_rf_validation_mae:.4f} | "
        "{selected_validation_mae:.4f} |".format(**item)
        for item in report["per_seed_selected_summary"]
    )
    return "\n".join(
        [
            "# DeepChem Day 23 Validation-only Ensemble Screen",
            "",
            f"Date: {report['date']}",
            "",
            "## Scope",
            "",
            "Day22 found partially different hard molecules, but that does not prove a blend will improve MAE. This screen trains matched GraphConv and Descriptor RF models across five seeds, then selects a fixed convex prediction weight using validation MAE only. Test predictions, labels, and metrics are not accessed by this script.",
            "",
            "The validation split was used in Day19 and the test set was inspected earlier in the learning track. Thus this is an exploratory, post-hoc workflow demonstration rather than a pristine model-selection claim.",
            "",
            "## Predefined candidate rules",
            "",
            "`prediction = descriptor_weight × Descriptor RF + (1 − descriptor_weight) × GraphConv`",
            "",
            *rows,
            "",
            "## Selection rule",
            "",
            f"Choose the lowest mean validation MAE across the five matched seeds. The selected descriptor weight is `{selected['selected_descriptor_weight']:.2f}` ({selected['selected_description']}).",
            "",
            f"- Best mean validation MAE: `{selected['selected_validation_mae_mean']:.4f}`",
            f"- Margin versus the runner-up predefined rule: `{selected['margin_to_runner_up']:.4f}`",
            f"- Selection status: `{selected['selection_status']}`",
            "",
            "## Per-seed result for the selected rule",
            "",
            *per_seed_rows,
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
        save_dir=str(project_dir / "data" / "processed" / "day23_graphconv"),
    )
    descriptor_tasks, descriptor_datasets, descriptor_transformers = dc.molnet.load_delaney(
        featurizer=dc.feat.RDKitDescriptors(),
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(project_dir / "data" / "processed" / "day23_rdkit_descriptors"),
    )
    graph_train, graph_valid, _graph_test = graph_datasets
    raw_descriptor_train, raw_descriptor_valid, _descriptor_test = descriptor_datasets
    descriptor_train = clean_dataset(raw_descriptor_train)
    descriptor_valid = clean_dataset(raw_descriptor_valid)

    if list(graph_tasks) != list(descriptor_tasks):
        raise RuntimeError("Graph and descriptor task labels do not match.")
    if not np.array_equal(
        np.asarray(graph_valid.ids, dtype=str),
        np.asarray(descriptor_valid.ids, dtype=str),
    ):
        raise RuntimeError("Graph and descriptor validation IDs do not match.")
    valid_true_values = untransform_labels(graph_valid.y, graph_transformers)
    descriptor_valid_true_values = untransform_labels(
        raw_descriptor_valid.y, descriptor_transformers
    )
    if not np.allclose(valid_true_values, descriptor_valid_true_values):
        raise RuntimeError("Graph and descriptor validation labels do not match.")

    per_seed = []
    candidate_maes: dict[float, list[float]] = {
        weight: [] for weight in DESCRIPTOR_WEIGHTS
    }
    for seed in SEEDS:
        graph_predictions = fit_graphconv(
            seed, graph_train, graph_valid, graph_transformers
        )
        descriptor_predictions = fit_descriptor_forest(
            seed, descriptor_train, descriptor_valid, descriptor_transformers
        )
        graph_mae = mae(graph_predictions, valid_true_values)
        descriptor_mae = mae(descriptor_predictions, valid_true_values)
        candidates_for_seed = []
        for weight in DESCRIPTOR_WEIGHTS:
            ensemble_predictions = (
                weight * descriptor_predictions + (1.0 - weight) * graph_predictions
            )
            ensemble_mae = mae(ensemble_predictions, valid_true_values)
            candidate_maes[weight].append(ensemble_mae)
            candidates_for_seed.append(
                {
                    "descriptor_weight": weight,
                    "validation_mae": ensemble_mae,
                }
            )
        per_seed.append(
            {
                "seed": seed,
                "graphconv_validation_mae": graph_mae,
                "descriptor_rf_validation_mae": descriptor_mae,
                "candidate_validation_maes": candidates_for_seed,
            }
        )

    candidate_summary = []
    for weight in DESCRIPTOR_WEIGHTS:
        values = np.asarray(candidate_maes[weight], dtype=float)
        component_minima = np.minimum(
            np.asarray(candidate_maes[0.0], dtype=float),
            np.asarray(candidate_maes[1.0], dtype=float),
        )
        candidate_summary.append(
            {
                "descriptor_weight": weight,
                "description": describe_weight(weight),
                "validation_mae_mean": float(values.mean()),
                "validation_mae_sample_std": float(values.std(ddof=1)),
                "validation_mae_min": float(values.min()),
                "validation_mae_max": float(values.max()),
                "seeds_better_than_both_components": int(
                    np.sum(values < component_minima - TIE_TOLERANCE)
                ),
                "n_seeds": len(SEEDS),
            }
        )
    ranked_candidates = sorted(
        candidate_summary,
        key=lambda item: (item["validation_mae_mean"], item["descriptor_weight"]),
    )
    selected = ranked_candidates[0]
    runner_up = ranked_candidates[1]
    selected_weight = float(selected["descriptor_weight"])
    if 0.0 < selected_weight < 1.0:
        selection_status = "provisional interior ensemble candidate"
    else:
        selection_status = "no interior blend selected; a single component is preferred"
    per_seed_selected_summary = []
    for record in per_seed:
        selected_mae = next(
            item["validation_mae"]
            for item in record["candidate_validation_maes"]
            if np.isclose(item["descriptor_weight"], selected_weight)
        )
        per_seed_selected_summary.append(
            {
                "seed": record["seed"],
                "graphconv_validation_mae": record["graphconv_validation_mae"],
                "descriptor_rf_validation_mae": record["descriptor_rf_validation_mae"],
                "selected_validation_mae": selected_mae,
            }
        )
    selection = {
        "rule": "lowest mean validation MAE across matched seeds; exact ties break toward lower descriptor weight",
        "selected_descriptor_weight": selected_weight,
        "selected_description": selected["description"],
        "selected_validation_mae_mean": selected["validation_mae_mean"],
        "runner_up_descriptor_weight": runner_up["descriptor_weight"],
        "runner_up_validation_mae_mean": runner_up["validation_mae_mean"],
        "margin_to_runner_up": float(
            runner_up["validation_mae_mean"] - selected["validation_mae_mean"]
        ),
        "selection_status": selection_status,
    }
    if 0.0 < selected_weight < 1.0:
        selection_sentence = (
            "An interior blend has the lowest mean validation MAE, so it is a provisional "
            "candidate for a later, separately specified reference evaluation."
        )
    else:
        selection_sentence = (
            "The lowest mean validation MAE is an endpoint, so these predefined blends do not "
            "support adding the other model under this protocol."
        )
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Use validation data only to screen predeclared GraphConv/descriptor prediction weights after Day22 error-pattern analysis.",
        "dataset": {
            "name": "Delaney / ESOL",
            "task": graph_tasks[0],
            "splitter": "scaffold",
            "validation_set_size": len(graph_valid),
            "label_scale": "original log-solubility",
            "test_used_for_weight_selection": False,
            "test_predictions_computed": False,
            "selection_context": "exploratory/post-hoc because validation was previously used in Day19",
        },
        "experimental_controls": {
            "seeds": SEEDS,
            "fixed": [
                "same Delaney scaffold split and validation molecule order",
                "same original-scale labels",
                "same GraphConv architecture, dropout=0.2, batch size, learning rate, and epochs",
                "same RDKitDescriptors featurizer and 100-tree Random Forest",
            ],
            "varied": "predeclared descriptor prediction weight and recorded model-fit seed",
            "prediction_rule": "weight × descriptor prediction + (1 - weight) × GraphConv prediction",
            "candidate_descriptor_weights": DESCRIPTOR_WEIGHTS,
        },
        "backend": {
            "deepchem_version": dc.__version__,
            "tensorflow_version": tf.__version__,
            "rdkit_version": rdBase.rdkitVersion,
            "deterministic_tensorflow_ops_requested": deterministic_ops_requested,
        },
        "per_seed": per_seed,
        "candidate_summary": candidate_summary,
        "selection": selection,
        "per_seed_selected_summary": per_seed_selected_summary,
        "interpretation": (
            f"{selection_sentence} The selected rule has mean validation MAE "
            f"{selection['selected_validation_mae_mean']:.4f}; the margin to the runner-up "
            f"predefined rule is {selection['margin_to_runner_up']:.4f}. "
            "This uses no test predictions or metrics, but its reuse of an earlier validation split and the "
            "small five-seed experiment mean it should be treated as a learning-track selection exercise, "
            "not a final generalization or ensemble claim."
        ),
    }

    json_path = project_dir / "reports" / "day23_validation_ensemble_screen.json"
    markdown_path = project_dir / "reports" / "day23_validation_ensemble_screen_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 23 Validation-only Ensemble Screen")
    print("=" * 48)
    for item in candidate_summary:
        print(
            f"Descriptor weight {item['descriptor_weight']:.2f}: "
            f"valid MAE={item['validation_mae_mean']:.4f} +/- "
            f"{item['validation_mae_sample_std']:.4f}"
        )
    print(
        "Selected descriptor weight: "
        f"{selection['selected_descriptor_weight']:.2f} "
        f"({selection['selection_status']})"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
