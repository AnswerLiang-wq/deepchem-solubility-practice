"""Day 15: check a GNN backend and inspect DeepChem graph data.

This lesson deliberately stops before model training.  It separates two
questions that are easy to confuse:

1. Can the environment import a backend and a graph model?
2. Are the molecular graph objects and dataset splits structurally sound?
"""

from __future__ import annotations

import importlib
import json
import math
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import RDLogger


def import_status(module_name: str) -> dict[str, Any]:
    """Return import availability without failing the whole diagnostic."""
    try:
        module = importlib.import_module(module_name)
        return {
            "available": True,
            "version": str(getattr(module, "__version__", "unknown")),
            "error": None,
        }
    except Exception as exc:  # pragma: no cover - environment-specific branch
        return {
            "available": False,
            "version": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


def backend_summary() -> dict[str, Any]:
    """Check common DeepChem neural-network backends and GraphConvModel."""
    statuses = {
        name: import_status(name)
        for name in ["tensorflow", "torch", "torch_geometric", "dgl", "jax"]
    }

    graph_conv_model = {"available": False, "error": None}
    try:
        from deepchem.models.graph_models import GraphConvModel

        graph_conv_model = {
            "available": GraphConvModel is not None,
            "error": None,
        }
    except Exception as exc:  # pragma: no cover - depends on optional backend
        graph_conv_model["error"] = f"{type(exc).__name__}: {exc}"

    return {
        "deepchem_version": dc.__version__,
        "optional_backends": statuses,
        "graph_conv_model": graph_conv_model,
        "backend_ready_for_graphconv": bool(
            statuses["tensorflow"]["available"]
            and graph_conv_model["available"]
        ),
    }


def finite_array(array: np.ndarray) -> bool:
    """Check that a numerical array contains only finite values."""
    return bool(np.all(np.isfinite(np.asarray(array))))


def graph_summary(graph: Any, sample_id: str) -> dict[str, Any]:
    """Validate one DeepChem GraphData object and summarize its dimensions."""
    if hasattr(graph, "atom_features") and hasattr(graph, "deg_adj_lists"):
        return conv_mol_summary(graph, sample_id)

    node_features = np.asarray(graph.node_features)
    edge_index = np.asarray(graph.edge_index)
    edge_features = np.asarray(graph.edge_features)

    node_count = int(graph.num_nodes)
    edge_count = int(graph.num_edges)
    index_min = int(edge_index.min()) if edge_index.size else None
    index_max = int(edge_index.max()) if edge_index.size else None

    checks = {
        "node_feature_rows_match_num_nodes": node_features.ndim == 2
        and node_features.shape[0] == node_count,
        "edge_index_shape_is_2_by_edges": edge_index.ndim == 2
        and tuple(edge_index.shape) == (2, edge_count),
        "edge_feature_rows_match_num_edges": edge_features.ndim == 2
        and edge_features.shape[0] == edge_count,
        "edge_indices_in_bounds": (
            edge_index.size == 0
            or (index_min is not None and index_min >= 0 and index_max < node_count)
        ),
        "node_features_finite": finite_array(node_features),
        "edge_features_finite": finite_array(edge_features),
    }

    return {
        "id": sample_id,
        "graph_type": f"{type(graph).__module__}.{type(graph).__name__}",
        "num_nodes": node_count,
        "num_edges": edge_count,
        "node_features_shape": [int(value) for value in node_features.shape],
        "edge_index_shape": [int(value) for value in edge_index.shape],
        "edge_features_shape": [int(value) for value in edge_features.shape],
        "node_feature_dim": int(node_features.shape[1])
        if node_features.ndim == 2
        else None,
        "edge_feature_dim": int(edge_features.shape[1])
        if edge_features.ndim == 2
        else None,
        "checks": checks,
        "graph_ok": all(checks.values()),
    }


def conv_mol_summary(graph: Any, sample_id: str) -> dict[str, Any]:
    """Validate DeepChem's legacy ConvMol representation used by GraphConv."""
    atom_features = np.asarray(graph.atom_features)
    degree_list = np.asarray(graph.deg_list)
    adjacency_lists = [np.asarray(value) for value in graph.deg_adj_lists]
    node_count = int(graph.n_atoms)
    edge_count = int(sum(value.size for value in adjacency_lists))
    adjacency_values = [value for value in adjacency_lists if value.size]
    max_index = max(
        (int(value.max()) for value in adjacency_values),
        default=-1,
    )
    checks = {
        "atom_feature_rows_match_num_atoms": atom_features.ndim == 2
        and atom_features.shape[0] == node_count,
        "degree_list_matches_num_atoms": degree_list.ndim == 1
        and degree_list.shape[0] == node_count,
        "degree_adjacency_buckets_match_degree_range": len(adjacency_lists)
        == int(graph.max_deg) - int(graph.min_deg) + 1,
        "adjacency_indices_in_bounds": max_index < node_count,
        "atom_features_finite": finite_array(atom_features),
        "adjacency_values_integer": all(
            np.issubdtype(value.dtype, np.integer) for value in adjacency_lists
        ),
    }
    return {
        "id": sample_id,
        "graph_type": f"{type(graph).__module__}.{type(graph).__name__}",
        "representation": "degree-bucket adjacency lists",
        "num_nodes": node_count,
        "num_directed_adjacency_entries": edge_count,
        "node_features_shape": [int(value) for value in atom_features.shape],
        "node_feature_dim": int(atom_features.shape[1])
        if atom_features.ndim == 2
        else None,
        "degree_range": [int(graph.min_deg), int(graph.max_deg)],
        "degree_bucket_shapes": [
            [int(value) for value in adjacency.shape]
            for adjacency in adjacency_lists
        ],
        "checks": checks,
        "graph_ok": all(checks.values()),
    }


def graph_node_dim(graph: Any) -> int | None:
    """Return the node feature dimension for either supported graph format."""
    if hasattr(graph, "atom_features"):
        features = np.asarray(graph.atom_features)
    elif hasattr(graph, "node_features"):
        features = np.asarray(graph.node_features)
    else:
        return None
    return int(features.shape[1]) if features.ndim == 2 else None


def graph_edge_dim(graph: Any) -> int | None:
    """Return edge feature dimension, or None for ConvMol adjacency graphs."""
    if not hasattr(graph, "edge_features"):
        return None
    features = np.asarray(graph.edge_features)
    return int(features.shape[1]) if features.ndim == 2 else None


def split_summary(
    name: str,
    dataset: dc.data.Dataset,
    sample_limit: int = 5,
) -> dict[str, Any]:
    """Check split alignment and graph-level structural invariants."""
    graph_records = [
        graph_summary(graph, str(sample_id))
        for graph, sample_id in zip(dataset.X[:sample_limit], dataset.ids[:sample_limit])
    ]

    n_samples = len(dataset)
    alignment = {
        "X": int(len(dataset.X)) == n_samples,
        "y": int(len(dataset.y)) == n_samples,
        "w": int(len(dataset.w)) == n_samples,
        "ids": int(len(dataset.ids)) == n_samples,
    }

    all_graphs = [
        graph
        for graph in dataset.X
        if hasattr(graph, "node_features") or hasattr(graph, "atom_features")
    ]
    graph_types = sorted(
        {f"{type(graph).__module__}.{type(graph).__name__}" for graph in all_graphs}
    )
    node_dims = sorted({dim for graph in all_graphs if (dim := graph_node_dim(graph)) is not None})
    edge_dims = sorted({dim for graph in all_graphs if (dim := graph_edge_dim(graph)) is not None})
    node_counts = [
        int(graph.n_atoms if hasattr(graph, "n_atoms") else graph.num_nodes)
        for graph in all_graphs
    ]
    edge_counts = [
        int(
            sum(np.asarray(value).size for value in graph.deg_adj_lists)
            if hasattr(graph, "deg_adj_lists")
            else graph.num_edges
        )
        for graph in all_graphs
    ]

    structural_checks = {
        "all_items_are_graph_data_like": len(all_graphs) == n_samples,
        "graph_types_consistent": len(graph_types) == 1,
        "node_feature_dims_consistent": len(node_dims) == 1,
        "edge_feature_dims_consistent": len(edge_dims) <= 1,
        "sample_graphs_pass_checks": all(record["graph_ok"] for record in graph_records),
    }

    return {
        "name": name,
        "n_samples": n_samples,
        "X_shape": [int(value) for value in dataset.X.shape],
        "y_shape": [int(value) for value in dataset.y.shape],
        "w_shape": [int(value) for value in dataset.w.shape],
        "ids_shape": [int(value) for value in dataset.ids.shape],
        "alignment": alignment,
        "graph_types": graph_types,
        "node_feature_dims": node_dims,
        "edge_feature_dims": edge_dims,
        "node_count_range": [min(node_counts), max(node_counts)],
        "edge_count_range": [min(edge_counts), max(edge_counts)],
        "graph_records_preview": graph_records,
        "structural_checks": structural_checks,
        "split_ok": all(alignment.values()) and all(structural_checks.values()),
    }


def load_graph_datasets(project_dir: Path) -> tuple[list[str], list[dc.data.Dataset], list[Any]]:
    """Load the same Delaney task with graph features and scaffold splits."""
    # Reuse the raw CSV downloaded during Day 8 so this lesson does not need a
    # second network download.  The graph-featurized cache remains separate.
    data_dir = project_dir / "data" / "raw" / "day08_delaney"
    save_dir = project_dir / "data" / "processed" / "day15_delaney_graph"
    data_dir.mkdir(parents=True, exist_ok=True)
    save_dir.mkdir(parents=True, exist_ok=True)
    return dc.molnet.load_delaney(
        featurizer="GraphConv",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(save_dir),
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    project_dir = Path(__file__).resolve().parents[1]
    tasks, datasets, transformers = load_graph_datasets(project_dir)
    backend = backend_summary()

    splits = {
        name: split_summary(name, dataset)
        for name, dataset in zip(["train", "valid", "test"], datasets)
    }
    result = {
        "date": "2026-07-12",
        "purpose": "Check GNN backend availability and DeepChem graph dataset integrity before training.",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "name": "Delaney / ESOL",
            "tasks": list(tasks),
            "featurizer": "GraphConv",
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
        },
        "backend": backend,
        "splits": splits,
        "checks": {
            "task_defined": len(tasks) == 1,
            "three_splits_present": len(datasets) == 3,
            "all_splits_ok": all(split["split_ok"] for split in splits.values()),
            "graph_data_ready": all(split["split_ok"] for split in splits.values()),
            "training_ready": bool(
                all(split["split_ok"] for split in splits.values())
                and backend["backend_ready_for_graphconv"]
            ),
        },
        "interpretation": {
            "graph_data": "Graph objects are checked independently from the neural-network backend.",
            "backend": "GraphConvModel in DeepChem 2.8.0 requires a usable TensorFlow installation.",
            "next_step": "Install or repair one supported backend, rerun this check, then train the smallest GraphConv baseline.",
        },
    }

    output_path = project_dir / "reports" / "day15_gnn_backend_graph_check.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 15 GNN Backend and Graph Data Check")
    print("=" * 49)
    print(f"DeepChem version: {result['backend']['deepchem_version']}")
    print(
        "Backend ready for GraphConv: "
        f"{result['backend']['backend_ready_for_graphconv']}"
    )
    for name, split in splits.items():
        print(
            f"{name}: n={split['n_samples']}, "
            f"nodes={split['node_count_range']}, "
            f"edges={split['edge_count_range']}, "
            f"ok={split['split_ok']}"
        )
    print(f"Training ready: {result['checks']['training_ready']}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
