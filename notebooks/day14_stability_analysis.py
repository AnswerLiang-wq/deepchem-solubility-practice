"""Day 14 stability analysis across Random Forest random seeds."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.ensemble import RandomForestRegressor


SEEDS = [7, 21, 42, 99, 123]


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Return a dataset with finite numeric features for sklearn."""
    features = np.asarray(dataset.X, dtype=float)
    features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
    return dc.data.NumpyDataset(
        X=features,
        y=dataset.y,
        w=dataset.w,
        ids=dataset.ids,
    )


def fit_one_seed(
    seed: int,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, Any]:
    """Fit one forest and return scores, importances, and its top features."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=seed,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    importances = np.asarray(estimator.feature_importances_, dtype=float)
    return {
        "seed": seed,
        "train_mae": float(train_scores["mean_absolute_error"]),
        "valid_mae": float(valid_scores["mean_absolute_error"]),
        "test_mae": float(test_scores["mean_absolute_error"]),
        "importances": importances.tolist(),
    }


def ranked_features(
    feature_names: list[str], importances: np.ndarray, top_n: int = 15
) -> list[dict[str, float | int | str]]:
    """Return descriptors ranked by an importance vector."""
    indices = np.argsort(importances)[::-1][:top_n]
    return [
        {
            "rank": rank,
            "feature_index": int(index),
            "descriptor": feature_names[index],
            "importance": float(importances[index]),
        }
        for rank, index in enumerate(indices, start=1)
    ]


def render_markdown(report: dict[str, Any]) -> str:
    """Render the stability analysis as a Markdown report."""
    seed_rows = [
        "| Seed | Train MAE | Valid MAE | Test MAE | Top descriptor | Top importance |",
        "| ---: | ---: | ---: | ---: | --- | ---: |",
    ]
    seed_rows.extend(
        "| {seed} | {train_mae:.4f} | {valid_mae:.4f} | {test_mae:.4f} | `{top}` | {importance:.6f} |".format(
            seed=item["seed"],
            train_mae=item["train_mae"],
            valid_mae=item["valid_mae"],
            test_mae=item["test_mae"],
            top=item["top_features"][0]["descriptor"],
            importance=item["top_features"][0]["importance"],
        )
        for item in report["per_seed"]
    )
    importance_rows = [
        "| Rank | Descriptor | Mean importance | Std importance |",
        "| ---: | --- | ---: | ---: |",
    ]
    importance_rows.extend(
        "| {rank} | `{descriptor}` | {mean_importance:.6f} | {std_importance:.6f} |".format(
            **item
        )
        for item in report["top_features_by_mean_importance"]
    )
    return "\n".join(
        [
            "# DeepChem Day 14 Stability Analysis Report",
            "",
            "Date: 2026-07-12",
            "",
            "## Question",
            "",
            "Are the model scores and descriptor rankings stable across random seeds?",
            "",
            "## Experimental control",
            "",
            "The Delaney/ESOL dataset, scaffold split, RDKit descriptors, model type, and number of trees are fixed. Only `random_state` changes.",
            "",
            "## Per-seed results",
            "",
            *seed_rows,
            "",
            "## Top descriptors by mean importance",
            "",
            *importance_rows,
            "",
            "## Interpretation",
            "",
            report["interpretation"]["main_takeaway"],
            "",
            report["interpretation"]["caution"],
            "",
        ]
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    project_dir = Path(__file__).resolve().parents[1]
    featurizer = dc.feat.RDKitDescriptors()
    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer=featurizer,
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(project_dir / "data" / "raw" / "day08_delaney"),
        save_dir=str(project_dir / "data" / "processed" / "day14_rdkit_descriptors"),
    )
    raw_train, raw_valid, raw_test = datasets
    train_dataset = clean_dataset(raw_train)
    valid_dataset = clean_dataset(raw_valid)
    test_dataset = clean_dataset(raw_test)
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")
    feature_names = list(featurizer.reqd_properties.keys())

    per_seed: list[dict[str, Any]] = []
    for seed in SEEDS:
        result = fit_one_seed(
            seed,
            train_dataset,
            valid_dataset,
            test_dataset,
            metric,
            transformers,
        )
        importances = np.asarray(result.pop("importances"), dtype=float)
        if len(feature_names) != len(importances):
            raise RuntimeError(
                f"Descriptor names ({len(feature_names)}) do not match features ({len(importances)})."
            )
        result["top_features"] = ranked_features(feature_names, importances)
        result["_importances"] = importances
        per_seed.append(result)

    importance_matrix = np.vstack([item.pop("_importances") for item in per_seed])
    mean_importances = importance_matrix.mean(axis=0)
    std_importances = importance_matrix.std(axis=0)
    top_by_mean = ranked_features(feature_names, mean_importances)
    for item in top_by_mean:
        index = item["feature_index"]
        item["mean_importance"] = item.pop("importance")
        item["std_importance"] = float(std_importances[index])

    test_maes = np.asarray([item["test_mae"] for item in per_seed], dtype=float)
    valid_maes = np.asarray([item["valid_mae"] for item in per_seed], dtype=float)
    report: dict[str, Any] = {
        "date": "2026-07-12",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "common_name": "Delaney / ESOL",
            "task": tasks[0],
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
        },
        "model": {
            "estimator": "RandomForestRegressor",
            "n_estimators": 100,
            "seeds": SEEDS,
            "feature_count": len(feature_names),
        },
        "per_seed": per_seed,
        "aggregate": {
            "test_mae_mean": float(test_maes.mean()),
            "test_mae_std": float(test_maes.std()),
            "test_mae_min": float(test_maes.min()),
            "test_mae_max": float(test_maes.max()),
            "valid_mae_mean": float(valid_maes.mean()),
            "valid_mae_std": float(valid_maes.std()),
            "top_descriptor_consistency": float(
                sum(item["top_features"][0]["descriptor"] == top_by_mean[0]["descriptor"] for item in per_seed)
                / len(per_seed)
            ),
        },
        "top_features_by_mean_importance": top_by_mean,
        "interpretation": {
            "main_takeaway": "Repeated seeds show how much model scores and descriptor rankings move under Random Forest randomness.",
            "caution": "Small seed-to-seed changes are expected. Stable interpretation requires repeated runs and should still be treated as model-specific evidence, not causality.",
        },
    }

    json_path = project_dir / "reports" / "day14_stability_analysis.json"
    markdown_path = project_dir / "reports" / "day14_stability_analysis_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 14 Stability Analysis")
    print("=" * 38)
    print(f"Seeds: {SEEDS}")
    print(f"Test MAE mean +/- std: {test_maes.mean():.4f} +/- {test_maes.std():.4f}")
    print(f"Top descriptor by mean importance: {top_by_mean[0]['descriptor']}")
    print(f"Top descriptor consistency: {report['aggregate']['top_descriptor_consistency']:.0%}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
