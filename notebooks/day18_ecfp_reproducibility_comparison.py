"""Day 18: repeat ECFP baseline and compare controlled pipeline distributions."""

from __future__ import annotations

import json
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import RDLogger
from sklearn.ensemble import RandomForestRegressor


SEEDS = [7, 21, 42, 99, 123]


def clean_dataset(dataset: dc.data.Dataset) -> dc.data.NumpyDataset:
    """Return finite numeric features for a scikit-learn model."""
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
) -> dict[str, float | int]:
    """Fit one ECFP Random Forest and report MAE on every split."""
    estimator = RandomForestRegressor(
        n_estimators=100,
        random_state=seed,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory(prefix=f"day18_ecfp_seed_{seed}_") as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(train_dataset)
        train_scores = model.evaluate(train_dataset, [metric], transformers=transformers)
        valid_scores = model.evaluate(valid_dataset, [metric], transformers=transformers)
        test_scores = model.evaluate(test_dataset, [metric], transformers=transformers)

    train_mae = float(train_scores["mean_absolute_error"])
    valid_mae = float(valid_scores["mean_absolute_error"])
    test_mae = float(test_scores["mean_absolute_error"])
    return {
        "seed": seed,
        "train_mae": train_mae,
        "valid_mae": valid_mae,
        "test_mae": test_mae,
        "test_minus_train_mae": test_mae - train_mae,
    }


def summarize(records: list[dict[str, Any]]) -> dict[str, float]:
    """Summarize comparable per-seed MAE records with sample variability."""
    train_maes = np.asarray([item["train_mae"] for item in records], dtype=float)
    valid_maes = np.asarray([item["valid_mae"] for item in records], dtype=float)
    test_maes = np.asarray([item["test_mae"] for item in records], dtype=float)
    gaps = np.asarray(
        [item["test_mae"] - item["train_mae"] for item in records], dtype=float
    )
    return {
        "train_mae_mean": float(train_maes.mean()),
        "valid_mae_mean": float(valid_maes.mean()),
        "test_mae_mean": float(test_maes.mean()),
        "test_mae_sample_std": float(test_maes.std(ddof=1)),
        "test_mae_min": float(test_maes.min()),
        "test_mae_max": float(test_maes.max()),
        "test_train_gap_mean": float(gaps.mean()),
    }


def read_reference_records(project_dir: Path, report_name: str) -> list[dict[str, Any]]:
    """Load prior repeated-run records and keep only comparable score fields."""
    source = project_dir / "reports" / report_name
    report = json.loads(source.read_text(encoding="utf-8"))
    records = report["per_seed"]
    if [item["seed"] for item in records] != SEEDS:
        raise RuntimeError(f"Seeds in {source.name} do not match {SEEDS}.")
    return records


def render_markdown(report: dict[str, Any]) -> str:
    """Render the repeated ECFP and cross-pipeline comparison report."""
    ecfp_rows = [
        "| Seed | Train MAE | Valid MAE | Test MAE | Test − Train |",
        "| ---: | ---: | ---: | ---: | ---: |",
    ]
    ecfp_rows.extend(
        "| {seed} | {train_mae:.4f} | {valid_mae:.4f} | {test_mae:.4f} | {test_minus_train_mae:.4f} |".format(
            **item
        )
        for item in report["ecfp_random_forest"]["per_seed"]
    )
    pipeline_rows = [
        "| Pipeline | Test MAE mean | Sample std | Range | Mean test−train gap |",
        "| --- | ---: | ---: | --- | ---: |",
    ]
    pipeline_rows.extend(
        "| {pipeline} | {test_mae_mean:.4f} | {test_mae_sample_std:.4f} | {test_mae_min:.4f}–{test_mae_max:.4f} | {test_train_gap_mean:.4f} |".format(
            pipeline=item["pipeline"],
            **item["summary"],
        )
        for item in report["pipeline_comparison"]
    )
    return "\n".join(
        [
            "# DeepChem Day 18 Repeated ECFP and Pipeline Comparison",
            "",
            f"Date: {report['date']}",
            "",
            "## Question",
            "",
            "After accounting for seed variation, what can this learning project say about the ECFP, RDKit descriptor, and GraphConv pipelines?",
            "",
            "## ECFP + Random Forest: per-seed results",
            "",
            *ecfp_rows,
            "",
            "## Controlled pipeline comparison",
            "",
            *pipeline_rows,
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
    tasks, datasets, transformers = dc.molnet.load_delaney(
        featurizer="ECFP",
        splitter="scaffold",
        transformers=["normalization"],
        reload=True,
        data_dir=str(project_dir / "data" / "raw" / "day08_delaney"),
        save_dir=str(project_dir / "data" / "processed" / "day18_ecfp"),
    )
    raw_train, raw_valid, raw_test = datasets
    train_dataset = clean_dataset(raw_train)
    valid_dataset = clean_dataset(raw_valid)
    test_dataset = clean_dataset(raw_test)
    metric = dc.metrics.Metric(dc.metrics.mean_absolute_error, mode="regression")

    ecfp_records = [
        fit_one_seed(
            seed,
            train_dataset,
            valid_dataset,
            test_dataset,
            metric,
            transformers,
        )
        for seed in SEEDS
    ]
    rdkit_records = read_reference_records(
        project_dir,
        "day14_stability_analysis.json",
    )
    graphconv_records = read_reference_records(
        project_dir,
        "day17_graphconv_reproducibility.json",
    )
    pipeline_comparison = [
        {
            "pipeline": "ECFP + Random Forest (100 trees)",
            "summary": summarize(ecfp_records),
            "source": "Day 18",
        },
        {
            "pipeline": "RDKitDescriptors + Random Forest (100 trees)",
            "summary": summarize(rdkit_records),
            "source": "Day 14",
        },
        {
            "pipeline": "GraphConv (2×64, 20 epochs)",
            "summary": summarize(graphconv_records),
            "source": "Day 17",
        },
    ]
    best = min(pipeline_comparison, key=lambda item: item["summary"]["test_mae_mean"])
    ecfp_summary = pipeline_comparison[0]["summary"]
    graph_summary = pipeline_comparison[2]["summary"]
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Repeat the ECFP baseline before comparing model-pipeline distributions.",
        "controlled_conditions": {
            "dataset": "Delaney / ESOL",
            "splitter": "scaffold",
            "transformers": [transformer.__class__.__name__ for transformer in transformers],
            "metric": "mean absolute error on original log-solubility scale",
            "seeds": SEEDS,
        },
        "ecfp_random_forest": {
            "feature_dimension": int(train_dataset.X.shape[1]),
            "model": "RandomForestRegressor(n_estimators=100, n_jobs=-1)",
            "per_seed": ecfp_records,
            "summary": ecfp_summary,
        },
        "pipeline_comparison": pipeline_comparison,
        "interpretation": {
            "main_takeaway": (
                f"Within this fixed Delaney/ESOL scaffold-split exercise, {best['pipeline']} "
                f"has the lowest repeated-run mean test MAE ({best['summary']['test_mae_mean']:.4f}). "
                f"ECFP + Random Forest ({ecfp_summary['test_mae_mean']:.4f} ± {ecfp_summary['test_mae_sample_std']:.4f}) "
                f"and GraphConv ({graph_summary['test_mae_mean']:.4f} ± {graph_summary['test_mae_sample_std']:.4f}) "
                "should be compared as distributions, not by their best individual run."
            ),
            "claim_boundary": (
                "This comparison changes both representation and model family for GraphConv versus the Random Forest pipelines. "
                "It supports a local workflow choice for this dataset and setup, not a universal ranking of molecular representations or algorithms."
            ),
        },
    }

    json_path = project_dir / "reports" / "day18_ecfp_reproducibility_comparison.json"
    markdown_path = project_dir / "reports" / "day18_ecfp_reproducibility_comparison_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 18 Repeated ECFP Comparison")
    print("=" * 43)
    for item in ecfp_records:
        print(
            f"Seed {item['seed']}: train={item['train_mae']:.4f}, "
            f"valid={item['valid_mae']:.4f}, test={item['test_mae']:.4f}"
        )
    print(
        "ECFP test MAE mean +/- sample std: "
        f"{ecfp_summary['test_mae_mean']:.4f} +/- {ecfp_summary['test_mae_sample_std']:.4f}"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
