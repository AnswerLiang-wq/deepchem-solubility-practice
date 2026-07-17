"""Day 21: molecule-level error comparison for GraphConv and descriptor RF."""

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
from rdkit import Chem, RDLogger, rdBase
from rdkit.Chem import Crippen, Descriptors, rdMolDescriptors
from sklearn.ensemble import RandomForestRegressor


SEED = 7
GRAPH_DROPOUT = 0.2
TOP_N = 10
GRAPH_MODEL_CONFIG = {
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
    """Reset all random state before fitting the GraphConv reference model."""
    tf.keras.backend.clear_session()
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Restore labels to the same original scale as transformed predictions."""
    restored = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored = transformer.untransform(restored)
    return restored.reshape(-1)


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Return finite numeric features suitable for the descriptor Random Forest."""
    features = np.asarray(dataset.X, dtype=float)
    features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
    return dc.data.NumpyDataset(
        X=features,
        y=dataset.y,
        w=dataset.w,
        ids=dataset.ids,
    )


def molecule_context(smiles: str) -> dict[str, float | int | str | None]:
    """Compute a small, descriptive set of chemistry context fields."""
    molecule = Chem.MolFromSmiles(smiles.strip())
    if molecule is None:
        return {
            "molecular_weight": None,
            "mol_logp": None,
            "heavy_atom_count": None,
            "ring_count": None,
            "aromatic_ring_count": None,
            "aromatic_ring_group": "unknown",
        }
    aromatic_rings = int(rdMolDescriptors.CalcNumAromaticRings(molecule))
    return {
        "molecular_weight": float(Descriptors.MolWt(molecule)),
        "mol_logp": float(Crippen.MolLogP(molecule)),
        "heavy_atom_count": int(Descriptors.HeavyAtomCount(molecule)),
        "ring_count": int(Descriptors.RingCount(molecule)),
        "aromatic_ring_count": aromatic_rings,
        "aromatic_ring_group": "2+" if aromatic_rings >= 2 else str(aromatic_rings),
    }


def fit_graphconv(
    train_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit the Day20 reference GraphConv setting and predict original-scale labels."""
    set_random_state(SEED)
    with tempfile.TemporaryDirectory(prefix="day21_graphconv_") as model_dir:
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
    train_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Fit the Day14 descriptor Random Forest setting and predict original labels."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=SEED,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory(prefix="day21_descriptor_rf_") as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        return model.predict(test_dataset, transformers=transformers).reshape(-1)


def build_records(
    ids: np.ndarray,
    true_values: np.ndarray,
    graph_predictions: np.ndarray,
    descriptor_predictions: np.ndarray,
) -> list[dict[str, Any]]:
    """Build per-molecule records containing predictions, errors, and context."""
    records = []
    for index, (smiles, true_value, graph_prediction, descriptor_prediction) in enumerate(
        zip(ids, true_values, graph_predictions, descriptor_predictions),
        start=1,
    ):
        graph_signed_error = float(graph_prediction - true_value)
        descriptor_signed_error = float(descriptor_prediction - true_value)
        graph_abs_error = abs(graph_signed_error)
        descriptor_abs_error = abs(descriptor_signed_error)
        record: dict[str, Any] = {
            "input_order": index,
            "smiles": str(smiles),
            "true_log_solubility": float(true_value),
            "graphconv_prediction": float(graph_prediction),
            "descriptor_rf_prediction": float(descriptor_prediction),
            "graphconv_signed_error": graph_signed_error,
            "descriptor_rf_signed_error": descriptor_signed_error,
            "graphconv_absolute_error": float(graph_abs_error),
            "descriptor_rf_absolute_error": float(descriptor_abs_error),
            "graphconv_minus_descriptor_absolute_error": float(
                graph_abs_error - descriptor_abs_error
            ),
        }
        record.update(molecule_context(str(smiles)))
        records.append(record)
    return records


def aromatic_group_summary(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Summarize absolute error by broad aromatic-ring categories."""
    summaries = []
    for group in ["0", "1", "2+"]:
        group_records = [record for record in records if record["aromatic_ring_group"] == group]
        if not group_records:
            continue
        graph_errors = np.asarray(
            [record["graphconv_absolute_error"] for record in group_records], dtype=float
        )
        descriptor_errors = np.asarray(
            [record["descriptor_rf_absolute_error"] for record in group_records], dtype=float
        )
        summaries.append(
            {
                "aromatic_ring_group": group,
                "n_molecules": len(group_records),
                "graphconv_mae": float(graph_errors.mean()),
                "descriptor_rf_mae": float(descriptor_errors.mean()),
                "graphconv_minus_descriptor_mae": float(
                    graph_errors.mean() - descriptor_errors.mean()
                ),
            }
        )
    return summaries


def top_records(records: list[dict[str, Any]], error_key: str) -> list[dict[str, Any]]:
    """Return the largest-error records and attach rank for a named model."""
    ranked = sorted(records, key=lambda item: item[error_key], reverse=True)[:TOP_N]
    output = []
    for rank, record in enumerate(ranked, start=1):
        copied = dict(record)
        copied["error_rank"] = rank
        output.append(copied)
    return output


def render_error_table(records: list[dict[str, Any]], primary_error_key: str) -> list[str]:
    """Return Markdown rows for a top-error table."""
    return [
        "| {rank} | `{smiles}` | {true:.3f} | {graph:.3f} | {descriptor:.3f} | {primary:.3f} | {other:.3f} |".format(
            rank=record["error_rank"],
            smiles=record["smiles"],
            true=record["true_log_solubility"],
            graph=record["graphconv_prediction"],
            descriptor=record["descriptor_rf_prediction"],
            primary=record[primary_error_key],
            other=record[
                "descriptor_rf_absolute_error"
                if primary_error_key == "graphconv_absolute_error"
                else "graphconv_absolute_error"
            ],
        )
        for record in records
    ]


def render_markdown(report: dict[str, Any]) -> str:
    """Render the model-comparison error analysis report."""
    summary = report["summary"]
    group_rows = [
        "| Aromatic rings | n | GraphConv MAE | Descriptor RF MAE | GraphConv − descriptor |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    group_rows.extend(
        "| {aromatic_ring_group} | {n_molecules} | {graphconv_mae:.3f} | {descriptor_rf_mae:.3f} | {graphconv_minus_descriptor_mae:.3f} |".format(
            **item
        )
        for item in report["aromatic_ring_groups"]
    )
    return "\n".join(
        [
            "# DeepChem Day 21 GraphConv vs Descriptor Error Analysis",
            "",
            f"Date: {report['date']}",
            "",
            "## Scope",
            "",
            "This diagnostic compares one seed-7 GraphConv post-selection reference model with one seed-7 RDKit descriptor Random Forest on the same scaffold test set. It is for molecule-level hypothesis generation, not a new benchmark claim.",
            "",
            "## Overall error comparison",
            "",
            f"- Test molecules: `{summary['n_test_samples']}`",
            f"- GraphConv MAE: `{summary['graphconv_mae']:.4f}`",
            f"- Descriptor Random Forest MAE: `{summary['descriptor_rf_mae']:.4f}`",
            f"- GraphConv lower-error molecules: `{summary['graphconv_wins']}`",
            f"- Descriptor RF lower-error molecules: `{summary['descriptor_rf_wins']}`",
            f"- Error correlation across molecules: `{summary['absolute_error_correlation']:.4f}`",
            f"- Overlap among the two models' top-{TOP_N} errors: `{summary['top_error_overlap_count']}` molecules",
            "",
            "## Error by aromatic-ring group",
            "",
            *group_rows,
            "",
            "## Largest GraphConv errors",
            "",
            "| Rank | SMILES | True | Graph pred | Descriptor pred | Graph abs err | Descriptor abs err |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
            *render_error_table(report["top_graphconv_errors"], "graphconv_absolute_error"),
            "",
            "## Largest descriptor-RF errors",
            "",
            "| Rank | SMILES | True | Graph pred | Descriptor pred | Descriptor abs err | Graph abs err |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
            *render_error_table(report["top_descriptor_errors"], "descriptor_rf_absolute_error"),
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
        save_dir=str(project_dir / "data" / "processed" / "day21_graphconv"),
    )
    descriptor_featurizer = dc.feat.RDKitDescriptors()
    descriptor_tasks, descriptor_datasets, descriptor_transformers = dc.molnet.load_delaney(
        featurizer=descriptor_featurizer,
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(project_dir / "data" / "processed" / "day21_rdkit_descriptors"),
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
    graph_true = untransform_labels(graph_test.y, graph_transformers)
    descriptor_true = untransform_labels(raw_descriptor_test.y, descriptor_transformers)
    if not np.allclose(graph_true, descriptor_true):
        raise RuntimeError("Graph and descriptor test labels do not match.")

    graph_predictions = fit_graphconv(graph_train, graph_test, graph_transformers)
    descriptor_predictions = fit_descriptor_forest(
        descriptor_train,
        descriptor_test,
        descriptor_transformers,
    )
    records = build_records(
        graph_ids,
        graph_true,
        graph_predictions,
        descriptor_predictions,
    )
    graph_errors = np.asarray(
        [record["graphconv_absolute_error"] for record in records], dtype=float
    )
    descriptor_errors = np.asarray(
        [record["descriptor_rf_absolute_error"] for record in records], dtype=float
    )
    error_difference = graph_errors - descriptor_errors
    top_graph = top_records(records, "graphconv_absolute_error")
    top_descriptor = top_records(records, "descriptor_rf_absolute_error")
    top_overlap = len(
        {record["input_order"] for record in top_graph}
        & {record["input_order"] for record in top_descriptor}
    )
    tie_mask = np.isclose(error_difference, 0.0, atol=1e-12)
    summary = {
        "n_test_samples": len(records),
        "graphconv_mae": float(graph_errors.mean()),
        "descriptor_rf_mae": float(descriptor_errors.mean()),
        "graphconv_wins": int(np.sum(error_difference < 0)),
        "descriptor_rf_wins": int(np.sum(error_difference > 0)),
        "ties": int(np.sum(tie_mask)),
        "absolute_error_correlation": float(np.corrcoef(graph_errors, descriptor_errors)[0, 1]),
        "top_error_overlap_count": top_overlap,
    }
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Compare molecule-level error patterns for one GraphConv reference model and one RDKit descriptor Random Forest.",
        "dataset": {
            "name": "Delaney / ESOL",
            "task": graph_tasks[0],
            "splitter": "scaffold",
            "test_set_size": len(records),
            "label_scale": "original log-solubility",
        },
        "models": {
            "graphconv": {
                "seed": SEED,
                "dropout": GRAPH_DROPOUT,
                **GRAPH_MODEL_CONFIG,
                "evaluation_label": "post-selection reference diagnostic",
            },
            "descriptor_random_forest": {
                "seed": SEED,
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
        "summary": summary,
        "aromatic_ring_groups": aromatic_group_summary(records),
        "top_graphconv_errors": top_graph,
        "top_descriptor_errors": top_descriptor,
        "per_molecule_records": records,
        "interpretation": (
            f"On this seed-7 diagnostic, Descriptor RF has lower MAE ({summary['descriptor_rf_mae']:.4f}) than GraphConv ({summary['graphconv_mae']:.4f}) and lower error on {summary['descriptor_rf_wins']} of {summary['n_test_samples']} molecules. "
            f"The low error correlation ({summary['absolute_error_correlation']:.4f}) and only {summary['top_error_overlap_count']} shared top-{TOP_N} errors suggest non-identical failure patterns, while Descriptor RF remains lower-error in every broad aromatic-ring group. "
            "These observations identify hypotheses worth investigating, but one seed, one dataset, and broad chemistry groups cannot establish a causal mechanism or a general rule."
        ),
    }

    json_path = project_dir / "reports" / "day21_graphconv_descriptor_error_analysis.json"
    markdown_path = project_dir / "reports" / "day21_graphconv_descriptor_error_analysis_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 21 GraphConv vs Descriptor Error Analysis")
    print("=" * 57)
    print(f"Test molecules: {summary['n_test_samples']}")
    print(f"GraphConv MAE: {summary['graphconv_mae']:.4f}")
    print(f"Descriptor RF MAE: {summary['descriptor_rf_mae']:.4f}")
    print(
        "GraphConv / descriptor wins: "
        f"{summary['graphconv_wins']} / {summary['descriptor_rf_wins']}"
    )
    print(f"Top-{TOP_N} error overlap: {summary['top_error_overlap_count']}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
