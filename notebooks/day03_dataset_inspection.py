"""Day 3 inspection of DeepChem Dataset internals."""

from __future__ import annotations

import json
from pathlib import Path

import deepchem as dc
import numpy as np
import pandas as pd
from rdkit import RDLogger

from day02_basic_tutorial import MOLECULES, build_dataset


def array_shape(array: np.ndarray) -> list[int]:
    """Return a JSON-friendly array shape."""
    return [int(dim) for dim in array.shape]


def inspect_dataset(name: str, dataset: dc.data.Dataset) -> dict[str, object]:
    """Summarize the DeepChem Dataset fields that matter for Day 3."""
    y_values = dataset.y.reshape(-1)
    w_values = dataset.w.reshape(-1)

    return {
        "name": name,
        "object_type": f"{type(dataset).__module__}.{type(dataset).__name__}",
        "n_samples": int(len(dataset)),
        "X_shape": array_shape(dataset.X),
        "X_dtype": str(dataset.X.dtype),
        "X_nonzero_counts": [
            int(np.count_nonzero(row)) for row in dataset.X[: len(dataset)]
        ],
        "y_shape": array_shape(dataset.y),
        "y_dtype": str(dataset.y.dtype),
        "y_values": [float(value) for value in y_values],
        "w_shape": array_shape(dataset.w),
        "w_dtype": str(dataset.w.dtype),
        "w_values": [float(value) for value in w_values],
        "ids_shape": array_shape(dataset.ids),
        "ids_dtype": str(dataset.ids.dtype),
        "ids": [str(item) for item in dataset.ids],
    }


def build_reference_table() -> pd.DataFrame:
    """Build a pandas table mirroring the raw molecule records."""
    return pd.DataFrame(MOLECULES)


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    full_dataset, _ = build_dataset()
    train_dataset, test_dataset = dc.splits.RandomSplitter().train_test_split(
        full_dataset,
        frac_train=0.8,
        seed=7,
    )

    reference_table = build_reference_table()

    result = {
        "deepchem_version": dc.__version__,
        "purpose": "Inspect DeepChem Dataset fields and compare them with a pandas table.",
        "reference_table": {
            "object_type": f"{type(reference_table).__module__}.{type(reference_table).__name__}",
            "shape": array_shape(reference_table.to_numpy()),
            "columns": [str(column) for column in reference_table.columns],
            "records": reference_table.to_dict(orient="records"),
        },
        "deepchem_datasets": {
            "full": inspect_dataset("full", full_dataset),
            "train": inspect_dataset("train", train_dataset),
            "test": inspect_dataset("test", test_dataset),
        },
        "interpretation": {
            "X": "Numeric molecular features produced by the featurizer.",
            "y": "Regression labels for each molecule.",
            "w": "Sample weights used by DeepChem during training/evaluation.",
            "ids": "Sample identifiers; here they are the original SMILES strings.",
        },
        "tdc_comparison": {
            "tdc_style": "A pandas DataFrame keeps raw columns such as Drug and label.",
            "deepchem_style": "A Dataset stores model-ready arrays X/y/w plus ids.",
        },
    }

    project_dir = Path(__file__).resolve().parents[1]
    output_path = project_dir / "reports" / "day03_dataset_inspection_results.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("DeepChem Day 3 Dataset Inspection")
    print("=" * 37)
    print(f"DeepChem version: {result['deepchem_version']}")
    print(f"Reference table shape: {result['reference_table']['shape']}")
    print(f"Full Dataset type: {result['deepchem_datasets']['full']['object_type']}")
    print(f"Full Dataset X shape: {result['deepchem_datasets']['full']['X_shape']}")
    print(f"Train/Test samples: {len(train_dataset)} / {len(test_dataset)}")
    print(f"Saved results: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
