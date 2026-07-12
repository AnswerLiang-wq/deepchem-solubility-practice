"""Day 12 comparison of ECFP fingerprints and RDKit descriptors."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Return a NumpyDataset with finite numeric features for sklearn models."""
    X = np.asarray(dataset.X, dtype=float)
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
    return dc.data.NumpyDataset(X=X, y=dataset.y, w=dataset.w, ids=dataset.ids)


def dataset_summary(dataset: dc.data.Dataset) -> dict[str, Any]:
    """Summarize one split for featurizer comparison."""
    X = np.asarray(dataset.X, dtype=float)
    return {
        "n_samples": int(len(dataset)),
        "X_shape": [int(dim) for dim in X.shape],
        "y_shape": [int(dim) for dim in dataset.y.shape],
        "w_shape": [int(dim) for dim in dataset.w.shape],
        "ids_shape": [int(dim) for dim in dataset.ids.shape],
        "X_dtype": str(X.dtype),
        "nan_count_before_cleaning": int(np.isnan(X).sum()),
        "positive_inf_count_before_cleaning": int(np.isposinf(X).sum()),
        "negative_inf_count_before_cleaning": int(np.isneginf(X).sum()),
        "ids_preview": [str(item) for item in dataset.ids[:5]],
    }


def evaluate_estimator(
    estimator: object,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, float | str]:
    """Train and evaluate one sklearn estimator through DeepChem."""
    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    return {
        "estimator": estimator.__class__.__name__,
        "train_mae": float(train_scores["mean_absolute_error"]),
        "valid_mae": float(valid_scores["mean_absolute_error"]),
        "test_mae": float(test_scores["mean_absolute_error"]),
    }


def load_delaney_variant(
    project_dir: Path,
    featurizer_name: str,
    featurizer: str | dc.feat.Featurizer,
    save_subdir: str,
) -> tuple[list[str], tuple[dc.data.Dataset, ...], list[dc.trans.Transformer]]:
    """Load Delaney/ESOL with one featurizer variant."""
    return dc.molnet.load_delaney(
        featurizer=featurizer,
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(project_dir / "data" / "raw" / "day08_delaney"),
        save_dir=str(project_dir / "data" / "processed" / save_subdir),
    )


def run_featurizer_variant(
    project_dir: Path,
    featurizer_name: str,
    featurizer: str | dc.feat.Featurizer,
    save_subdir: str,
) -> dict[str, Any]:
    """Load, clean, train, and evaluate one featurizer variant."""
    tasks, datasets, transformers = load_delaney_variant(
        project_dir,
        featurizer_name,
        featurizer,
        save_subdir,
    )
    raw_train, raw_valid, raw_test = datasets
    train_dataset = clean_dataset(raw_train)
    valid_dataset = clean_dataset(raw_valid)
    test_dataset = clean_dataset(raw_test)
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    baseline = evaluate_estimator(
        DummyRegressor(strategy="mean"),
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )
    random_forest = evaluate_estimator(
        RandomForestRegressor(n_estimators=100, random_state=7, n_jobs=-1),
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )

    improvement = baseline["test_mae"] - random_forest["test_mae"]
    return {
        "featurizer_name": featurizer_name,
        "featurizer_argument_type": "string_shortcut"
        if isinstance(featurizer, str)
        else "featurizer_object",
        "tasks": list(tasks),
        "transformers": [
            transformer.__class__.__name__ for transformer in transformers
        ],
        "splits": {
            "train": dataset_summary(raw_train),
            "valid": dataset_summary(raw_valid),
            "test": dataset_summary(raw_test),
        },
        "baseline": baseline,
        "random_forest": random_forest,
        "test_mae_improvement_over_baseline": float(improvement),
        "relative_test_mae_improvement_over_baseline": float(
            improvement / baseline["test_mae"]
        ),
        "valid_train_gap": float(random_forest["valid_mae"] - random_forest["train_mae"]),
        "test_train_gap": float(random_forest["test_mae"] - random_forest["train_mae"]),
        "test_ids_preview": [str(item) for item in raw_test.ids[:5]],
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render the featurizer comparison as a Markdown report."""
    variant_rows = []
    for name, result in report["results"].items():
        rf = result["random_forest"]
        variant_rows.append(
            "| {name} | {kind} | {dim} | {train:.4f} | {valid:.4f} | {test:.4f} | {gap:.4f} | {rel:.2%} |".format(
                name=name,
                kind=result["featurizer_argument_type"],
                dim=result["splits"]["train"]["X_shape"][1],
                train=rf["train_mae"],
                valid=rf["valid_mae"],
                test=rf["test_mae"],
                gap=result["test_train_gap"],
                rel=result["relative_test_mae_improvement_over_baseline"],
            )
        )

    return "\n".join(
        [
            "# DeepChem Day 12 Featurizer Comparison Report",
            "",
            "Date: 2026-07-12",
            "",
            "## Goal",
            "",
            "Compare how two molecular representations change the same Random Forest workflow.",
            "",
            "## Results",
            "",
            "| Featurizer | Argument type | Feature dim | Train MAE | Valid MAE | Test MAE | Test-train gap | Improvement vs baseline |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            *variant_rows,
            "",
            "## Best Test MAE",
            "",
            f"`{report['comparison']['best_test_mae_featurizer']}`",
            "",
            "## Interpretation",
            "",
            report["interpretation"]["main_takeaway"],
            "",
            report["interpretation"]["api_takeaway"],
            "",
            report["interpretation"]["claim_boundary"],
            "",
        ]
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    project_dir = Path(__file__).resolve().parents[1]

    variants = {
        "ECFP": {
            "featurizer": "ECFP",
            "save_subdir": "day08_delaney",
        },
        "RDKitDescriptors": {
            "featurizer": dc.feat.RDKitDescriptors(),
            "save_subdir": "day12_rdkit_descriptors",
        },
    }

    results = {
        name: run_featurizer_variant(
            project_dir,
            name,
            config["featurizer"],
            config["save_subdir"],
        )
        for name, config in variants.items()
    }

    best_name = min(
        results,
        key=lambda name: results[name]["random_forest"]["test_mae"],
    )
    same_test_ids = (
        results["ECFP"]["test_ids_preview"]
        == results["RDKitDescriptors"]["test_ids_preview"]
    )
    report = {
        "date": "2026-07-12",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "common_name": "Delaney / ESOL",
            "splitter": "scaffold",
            "transformers": ["NormalizationTransformer"],
            "model": "RandomForestRegressor(n_estimators=100, random_state=7)",
        },
        "results": results,
        "comparison": {
            "best_test_mae_featurizer": best_name,
            "same_test_ids_preview": same_test_ids,
            "ecfp_test_mae": results["ECFP"]["random_forest"]["test_mae"],
            "rdkit_descriptors_test_mae": results["RDKitDescriptors"][
                "random_forest"
            ]["test_mae"],
            "test_mae_difference_rdkit_minus_ecfp": results["RDKitDescriptors"][
                "random_forest"
            ]["test_mae"]
            - results["ECFP"]["random_forest"]["test_mae"],
        },
        "interpretation": {
            "main_takeaway": "Changing the molecular representation changes what information the same model can use.",
            "api_takeaway": "ECFP can be passed as a MoleculeNet string shortcut, while RDKitDescriptors must be passed as a featurizer object in this DeepChem version.",
            "claim_boundary": "This comparison is a learning exercise on one split and one model, not evidence that one featurizer is universally better.",
        },
    }

    json_path = project_dir / "reports" / "day12_featurizer_comparison.json"
    markdown_path = project_dir / "reports" / "day12_featurizer_comparison_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 12 Featurizer Comparison")
    print("=" * 42)
    for name, result in results.items():
        rf = result["random_forest"]
        dim = result["splits"]["train"]["X_shape"][1]
        print(f"{name}: dim={dim}, test MAE={rf['test_mae']:.4f}")
    print(f"Best test MAE: {best_name}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
