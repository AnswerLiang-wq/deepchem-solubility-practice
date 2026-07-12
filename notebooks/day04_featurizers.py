"""Day 4 comparison of molecular featurizers in DeepChem."""

from __future__ import annotations

import json
from pathlib import Path

import deepchem as dc
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors

from day02_basic_tutorial import MOLECULES


def smiles_values() -> np.ndarray:
    """Return the toy molecule SMILES strings used across Week 1."""
    return np.array([item["smiles"] for item in MOLECULES])


def shape_list(value: np.ndarray) -> list[int]:
    """Return a JSON-friendly shape list."""
    return [int(dim) for dim in value.shape]


def matrix_summary(name: str, features: np.ndarray) -> dict[str, object]:
    """Summarize a fixed-length feature matrix."""
    return {
        "name": name,
        "shape": shape_list(features),
        "dtype": str(features.dtype),
        "per_molecule": [
            {
                "smiles": molecule["smiles"],
                "name": molecule["name"],
                "nonzero_count": int(np.count_nonzero(row)),
                "feature_sum": float(np.sum(row)),
            }
            for molecule, row in zip(MOLECULES, features)
        ],
    }


def selected_rdkit_descriptors() -> list[dict[str, object]]:
    """Compute a small human-readable descriptor table with RDKit."""
    records = []
    for molecule in MOLECULES:
        mol = Chem.MolFromSmiles(molecule["smiles"])
        if mol is None:
            raise ValueError(f"Invalid SMILES: {molecule['smiles']}")

        records.append(
            {
                "smiles": molecule["smiles"],
                "name": molecule["name"],
                "MolWt": round(float(Descriptors.MolWt(mol)), 4),
                "MolLogP": round(float(Descriptors.MolLogP(mol)), 4),
                "TPSA": round(float(rdMolDescriptors.CalcTPSA(mol)), 4),
                "NumHDonors": int(rdMolDescriptors.CalcNumHBD(mol)),
                "NumHAcceptors": int(rdMolDescriptors.CalcNumHBA(mol)),
                "NumRotatableBonds": int(rdMolDescriptors.CalcNumRotatableBonds(mol)),
            }
        )
    return records


def graph_summary(graphs: np.ndarray) -> list[dict[str, object]]:
    """Summarize graph featurizer outputs without requiring a GNN backend."""
    records = []
    for molecule, graph in zip(MOLECULES, graphs):
        records.append(
            {
                "smiles": molecule["smiles"],
                "name": molecule["name"],
                "graph_type": f"{type(graph).__module__}.{type(graph).__name__}",
                "num_nodes": int(graph.num_nodes),
                "num_edges": int(graph.num_edges),
                "node_features_shape": shape_list(graph.node_features),
                "edge_index_shape": shape_list(graph.edge_index),
                "edge_features_shape": shape_list(graph.edge_features),
                "num_node_features": int(graph.num_node_features),
                "num_edge_features": int(graph.num_edge_features),
            }
        )
    return records


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    smiles = smiles_values()
    circular_features = dc.feat.CircularFingerprint(size=128).featurize(smiles)
    maccs_features = dc.feat.MACCSKeysFingerprint().featurize(smiles)
    rdkit_descriptor_features = dc.feat.RDKitDescriptors().featurize(smiles)
    graph_features = dc.feat.MolGraphConvFeaturizer(use_edges=True).featurize(smiles)

    result = {
        "deepchem_version": dc.__version__,
        "purpose": "Compare fixed-length and graph-style molecular featurizers.",
        "input_smiles": [str(value) for value in smiles],
        "featurizers": {
            "circular_fingerprint": matrix_summary(
                "dc.feat.CircularFingerprint(size=128)",
                circular_features,
            ),
            "maccs_keys": matrix_summary(
                "dc.feat.MACCSKeysFingerprint()",
                maccs_features,
            ),
            "rdkit_descriptors": matrix_summary(
                "dc.feat.RDKitDescriptors()",
                rdkit_descriptor_features,
            ),
            "mol_graph_conv": {
                "name": "dc.feat.MolGraphConvFeaturizer(use_edges=True)",
                "array_shape": shape_list(graph_features),
                "array_dtype": str(graph_features.dtype),
                "per_molecule": graph_summary(graph_features),
            },
        },
        "selected_rdkit_descriptors": selected_rdkit_descriptors(),
        "representation_comparison": {
            "fingerprints": "Fixed-length sparse vectors; convenient for classical ML.",
            "descriptors": "Fixed-length physicochemical summary values; easier to interpret.",
            "graphs": "Variable-size atom and bond graphs; useful for graph neural models.",
        },
        "tdc_comparison": {
            "tdc_project": "The TDC project used a custom RDKit Morgan fingerprint helper.",
            "deepchem_day4": "DeepChem exposes multiple featurizers with a shared featurize API.",
        },
    }

    project_dir = Path(__file__).resolve().parents[1]
    output_path = project_dir / "reports" / "day04_featurizer_results.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 4 Featurizers")
    print("=" * 29)
    print(f"DeepChem version: {result['deepchem_version']}")
    print(f"Circular fingerprint shape: {result['featurizers']['circular_fingerprint']['shape']}")
    print(f"MACCS keys shape: {result['featurizers']['maccs_keys']['shape']}")
    print(f"RDKit descriptors shape: {result['featurizers']['rdkit_descriptors']['shape']}")
    print(f"Graph array shape: {result['featurizers']['mol_graph_conv']['array_shape']}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
