"""Day 13 interpretation of RDKit descriptor importance."""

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
    """Return a dataset with finite numeric features for sklearn."""
    features = np.asarray(dataset.X, dtype=float)
    features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
    return dc.data.NumpyDataset(
        X=features,
        y=dataset.y,
        w=dataset.w,
        ids=dataset.ids,
    )


def evaluate_model(
    estimator: object,
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> dict[str, float | str]:
    """Fit one estimator and evaluate it on all three splits."""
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


def train_random_forest(
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
    test_dataset: dc.data.Dataset,
    metric: dc.metrics.Metric,
    transformers: list[dc.trans.Transformer],
) -> tuple[dict[str, float | str], list[float]]:
    """Train the main model and return its scores plus impurity importances."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=7,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory() as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    importances = np.asarray(estimator.feature_importances_, dtype=float)
    scores = {
        "estimator": estimator.__class__.__name__,
        "train_mae": float(train_scores["mean_absolute_error"]),
        "valid_mae": float(valid_scores["mean_absolute_error"]),
        "test_mae": float(test_scores["mean_absolute_error"]),
    }
    return scores, importances.tolist()


def build_top_features(
    feature_names: list[str], importances: list[float], top_n: int = 15
) -> list[dict[str, float | int | str]]:
    """Pair descriptor names with importances and return the largest values."""
    ranked_indices = np.argsort(np.asarray(importances))[::-1][:top_n]
    return [
        {
            "rank": rank,
            "feature_index": int(index),
            "descriptor": feature_names[index],
            "importance": float(importances[index]),
        }
        for rank, index in enumerate(ranked_indices, start=1)
    ]


def render_markdown(report: dict[str, Any]) -> str:
    """Render a compact descriptor-importance report."""
    rows = [
        "| Rank | Feature index | Descriptor | Importance |",
        "| ---: | ---: | --- | ---: |",
    ]
    rows.extend(
        "| {rank} | {feature_index} | `{descriptor}` | {importance:.6f} |".format(
            **item
        )
        for item in report["top_features"]
    )
    return "\n".join(
        [
            "# DeepChem Day 13 Descriptor Importance Report",
            "",
            "Date: 2026-07-12",
            "",
            "## Question",
            "",
            "Which RDKit descriptor columns does this Random Forest use most strongly?",
            "",
            "## Model context",
            "",
            f"- Dataset: `{report['dataset']['common_name']}`",
            f"- Splitter: `{report['dataset']['splitter']}`",
            f"- Feature count: `{report['feature_count']}`",
            f"- Test MAE: `{report['random_forest']['test_mae']:.4f}`",
            "",
            "## Top descriptors",
            "",
            *rows,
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
        save_dir=str(project_dir / "data" / "processed" / "day13_rdkit_descriptors"),
    )
    raw_train, raw_valid, raw_test = datasets
    train_dataset = clean_dataset(raw_train)
    valid_dataset = clean_dataset(raw_valid)
    test_dataset = clean_dataset(raw_test)
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    baseline = evaluate_model(
        DummyRegressor(strategy="mean"),
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )
    random_forest, importances = train_random_forest(
        train_dataset,
        valid_dataset,
        test_dataset,
        metric,
        transformers,
    )
    feature_names = list(featurizer.reqd_properties.keys())
    if len(feature_names) != len(importances):
        raise RuntimeError(
            f"Descriptor names ({len(feature_names)}) do not match features ({len(importances)})."
        )

    top_features = build_top_features(feature_names, importances)
    report: dict[str, Any] = {
        "date": "2026-07-12",
        "dataset": {
            "loader": "dc.molnet.load_delaney",
            "common_name": "Delaney / ESOL",
            "task": tasks[0],
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
        },
        "feature_count": len(feature_names),
        "feature_name_source": "RDKitDescriptors.reqd_properties.keys()",
        "baseline": baseline,
        "random_forest": random_forest,
        "top_features": top_features,
        "importance_sum": float(sum(importances)),
        "interpretation": {
            "main_takeaway": "The model relies most on a small set of descriptor columns in this fitted forest, which helps connect model inputs to chemical properties.",
            "caution": "Random Forest impurity importance is a model-specific association, not proof that a descriptor causes solubility. Correlated descriptors can share or distort importance.",
        },
    }

    json_path = project_dir / "reports" / "day13_descriptor_importance.json"
    markdown_path = project_dir / "reports" / "day13_descriptor_importance_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 13 Descriptor Importance")
    print("=" * 40)
    print(f"Task: {tasks[0]}")
    print(f"Feature count: {len(feature_names)}")
    print(f"Random Forest test MAE: {random_forest['test_mae']:.4f}")
    print("Top descriptors:")
    for item in top_features[:5]:
        print(f"  {item['rank']}. {item['descriptor']}: {item['importance']:.6f}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
