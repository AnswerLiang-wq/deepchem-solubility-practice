"""Day 11 error analysis for the Delaney/ESOL Random Forest baseline."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors
from sklearn.ensemble import RandomForestRegressor


def untransform_labels(
    y_values: np.ndarray,
    transformers: list[dc.trans.Transformer],
) -> np.ndarray:
    """Convert transformed labels back to their original scale when possible."""
    restored_values = np.asarray(y_values)
    for transformer in reversed(transformers):
        if getattr(transformer, "transform_y", False):
            restored_values = transformer.untransform(restored_values)
    return restored_values.reshape(-1)


def molecule_descriptors(smiles: str) -> dict[str, float | int | None]:
    """Compute a few simple RDKit descriptors for one SMILES string."""
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        return {
            "molecular_weight": None,
            "logp": None,
            "tpsa": None,
            "heavy_atom_count": None,
            "ring_count": None,
        }
    return {
        "molecular_weight": float(Descriptors.MolWt(mol)),
        "logp": float(Descriptors.MolLogP(mol)),
        "tpsa": float(Descriptors.TPSA(mol)),
        "heavy_atom_count": int(Descriptors.HeavyAtomCount(mol)),
        "ring_count": int(Descriptors.RingCount(mol)),
    }


def numeric_mean(records: list[dict[str, Any]], key: str) -> float | None:
    """Return the mean of a descriptor key while ignoring missing values."""
    values = [record[key] for record in records if record[key] is not None]
    if not values:
        return None
    return float(np.mean(values))


def descriptor_group_summary(records: list[dict[str, Any]]) -> dict[str, float | None]:
    """Summarize descriptor means for a group of prediction records."""
    return {
        "mean_molecular_weight": numeric_mean(records, "molecular_weight"),
        "mean_logp": numeric_mean(records, "logp"),
        "mean_tpsa": numeric_mean(records, "tpsa"),
        "mean_heavy_atom_count": numeric_mean(records, "heavy_atom_count"),
        "mean_ring_count": numeric_mean(records, "ring_count"),
    }


def build_prediction_records(
    ids: np.ndarray,
    true_values: np.ndarray,
    predicted_values: np.ndarray,
) -> list[dict[str, Any]]:
    """Build a sorted error table for all test molecules."""
    records = []
    for rank_input, (smiles, true_value, predicted_value) in enumerate(
        zip(ids, true_values, predicted_values),
        start=1,
    ):
        smiles_text = str(smiles)
        signed_error = float(predicted_value - true_value)
        absolute_error = abs(signed_error)
        direction = (
            "overpredicted_solubility"
            if signed_error > 0
            else "underpredicted_solubility"
        )
        record = {
            "input_order": rank_input,
            "smiles": smiles_text,
            "true_log_solubility": float(true_value),
            "predicted_log_solubility": float(predicted_value),
            "signed_error": signed_error,
            "absolute_error": float(absolute_error),
            "error_direction": direction,
        }
        record.update(molecule_descriptors(smiles_text))
        records.append(record)

    sorted_records = sorted(
        records,
        key=lambda record: record["absolute_error"],
        reverse=True,
    )
    for error_rank, record in enumerate(sorted_records, start=1):
        record["error_rank"] = error_rank
    return sorted_records


def render_markdown(report: dict[str, Any]) -> str:
    """Render the Day 11 error analysis as Markdown."""
    summary = report["summary"]
    top_errors = report["top_errors"]
    descriptor_comparison = report["descriptor_comparison"]

    table_rows = []
    for record in top_errors[:10]:
        table_rows.append(
            "| {rank} | `{smiles}` | {true:.3f} | {pred:.3f} | {err:.3f} | {direction} |".format(
                rank=record["error_rank"],
                smiles=record["smiles"],
                true=record["true_log_solubility"],
                pred=record["predicted_log_solubility"],
                err=record["absolute_error"],
                direction=record["error_direction"],
            )
        )

    return "\n".join(
        [
            "# DeepChem Day 11 Error Analysis Report",
            "",
            "Date: 2026-07-12",
            "",
            "## Goal",
            "",
            "Move from average MAE to molecule-level error inspection.",
            "",
            "## Summary",
            "",
            f"- Test samples: `{summary['n_test_samples']}`",
            f"- Test MAE recomputed from predictions: `{summary['test_mae']:.4f}`",
            f"- Median absolute error: `{summary['median_absolute_error']:.4f}`",
            f"- Max absolute error: `{summary['max_absolute_error']:.4f}`",
            f"- Overpredicted molecules: `{summary['overpredicted_count']}`",
            f"- Underpredicted molecules: `{summary['underpredicted_count']}`",
            "",
            "## Top Test Errors",
            "",
            "| Rank | SMILES | True | Predicted | Abs Error | Direction |",
            "| ---: | --- | ---: | ---: | ---: | --- |",
            *table_rows,
            "",
            "## Descriptor Comparison",
            "",
            "| Group | Mean MW | Mean LogP | Mean TPSA | Mean heavy atoms | Mean rings |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            "| All test | {mw:.2f} | {logp:.2f} | {tpsa:.2f} | {heavy:.2f} | {rings:.2f} |".format(
                mw=descriptor_comparison["all_test"]["mean_molecular_weight"],
                logp=descriptor_comparison["all_test"]["mean_logp"],
                tpsa=descriptor_comparison["all_test"]["mean_tpsa"],
                heavy=descriptor_comparison["all_test"]["mean_heavy_atom_count"],
                rings=descriptor_comparison["all_test"]["mean_ring_count"],
            ),
            "| Worst 15 | {mw:.2f} | {logp:.2f} | {tpsa:.2f} | {heavy:.2f} | {rings:.2f} |".format(
                mw=descriptor_comparison["worst_15"]["mean_molecular_weight"],
                logp=descriptor_comparison["worst_15"]["mean_logp"],
                tpsa=descriptor_comparison["worst_15"]["mean_tpsa"],
                heavy=descriptor_comparison["worst_15"]["mean_heavy_atom_count"],
                rings=descriptor_comparison["worst_15"]["mean_ring_count"],
            ),
            "",
            "## Interpretation",
            "",
            report["interpretation"]["main_takeaway"],
            "",
            report["interpretation"]["claim_boundary"],
            "",
        ]
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")

    project_dir = Path(__file__).resolve().parents[1]
    data_dir = project_dir / "data" / "raw" / "day08_delaney"
    save_dir = project_dir / "data" / "processed" / "day08_delaney"

    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer="ECFP",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(data_dir),
        save_dir=str(save_dir),
    )
    train_dataset, _valid_dataset, test_dataset = datasets

    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(
            RandomForestRegressor(n_estimators=100, random_state=7, n_jobs=-1),
            model_dir=model_dir,
        )
        model.fit(train_dataset)
        predicted_values = model.predict(
            test_dataset,
            transformers=transformers,
        ).reshape(-1)

    true_values = untransform_labels(test_dataset.y, transformers)
    prediction_records = build_prediction_records(
        test_dataset.ids,
        true_values,
        predicted_values,
    )
    absolute_errors = np.array(
        [record["absolute_error"] for record in prediction_records],
        dtype=float,
    )
    overpredicted_count = sum(
        record["error_direction"] == "overpredicted_solubility"
        for record in prediction_records
    )
    underpredicted_count = len(prediction_records) - overpredicted_count

    top_errors = prediction_records[:15]
    report = {
        "date": "2026-07-12",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "common_name": "Delaney / ESOL",
            "tasks": list(tasks),
            "featurizer": "ECFP",
            "splitter": "scaffold",
            "transformers": [
                transformer.__class__.__name__ for transformer in transformers
            ],
        },
        "summary": {
            "n_test_samples": int(len(test_dataset)),
            "test_mae": float(np.mean(absolute_errors)),
            "median_absolute_error": float(np.median(absolute_errors)),
            "max_absolute_error": float(np.max(absolute_errors)),
            "overpredicted_count": int(overpredicted_count),
            "underpredicted_count": int(underpredicted_count),
        },
        "top_errors": top_errors,
        "descriptor_comparison": {
            "all_test": descriptor_group_summary(prediction_records),
            "worst_15": descriptor_group_summary(top_errors),
        },
        "interpretation": {
            "main_takeaway": "Average MAE hides molecule-level failures; inspecting the largest errors shows where the model is least reliable.",
            "claim_boundary": "This error analysis suggests hypotheses about difficult molecules, but it does not prove a chemical mechanism.",
        },
    }

    json_path = project_dir / "reports" / "day11_error_analysis.json"
    markdown_path = project_dir / "reports" / "day11_error_analysis_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 11 Error Analysis")
    print("=" * 34)
    print(f"Test samples: {report['summary']['n_test_samples']}")
    print(f"Test MAE: {report['summary']['test_mae']:.4f}")
    print(f"Median abs error: {report['summary']['median_absolute_error']:.4f}")
    print(f"Max abs error: {report['summary']['max_absolute_error']:.4f}")
    print(f"Top error SMILES: {top_errors[0]['smiles']}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
