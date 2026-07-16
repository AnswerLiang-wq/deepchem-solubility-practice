"""Day 26B: one-time external evaluation of the Day24 frozen descriptor RF."""

from __future__ import annotations

import csv
import json
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

import deepchem as dc
import numpy as np
from rdkit import RDLogger, rdBase
from sklearn.ensemble import RandomForestRegressor


SEEDS = [7, 21, 42, 99, 123]
N_ESTIMATORS = 100


def clean_features(features: np.ndarray) -> np.ndarray:
    """Apply the frozen non-finite descriptor handling rule."""
    numeric = np.asarray(features, dtype=float)
    return np.nan_to_num(numeric, nan=0.0, posinf=0.0, neginf=0.0)


def combine_development_data(
    train_dataset: dc.data.Dataset,
    valid_dataset: dc.data.Dataset,
) -> dc.data.NumpyDataset:
    """Combine only historical train and validation data after model freezing."""
    return dc.data.NumpyDataset(
        X=np.concatenate(
            [clean_features(train_dataset.X), clean_features(valid_dataset.X)],
            axis=0,
        ),
        y=np.concatenate([train_dataset.y, valid_dataset.y], axis=0),
        w=np.concatenate([train_dataset.w, valid_dataset.w], axis=0),
        ids=np.concatenate([train_dataset.ids, valid_dataset.ids], axis=0),
    )


def fit_predict_one_seed(
    seed: int,
    transformed_development: dc.data.Dataset,
    external_features: dc.data.Dataset,
    label_transformer: dc.trans.Transformer,
) -> np.ndarray:
    """Fit exactly one frozen Random Forest and predict the external features."""
    estimator = RandomForestRegressor(
        n_estimators=N_ESTIMATORS,
        random_state=seed,
        n_jobs=-1,
    )
    with tempfile.TemporaryDirectory(prefix=f"day26_descriptor_rf_seed_{seed}_") as model_dir:
        model = dc.models.SklearnModel(estimator, model_dir=model_dir)
        model.fit(transformed_development)
        return model.predict(
            external_features,
            transformers=[label_transformer],
        ).reshape(-1)


def render_markdown(report: dict[str, Any]) -> str:
    """Render the locked external-evaluation report."""
    rows = [
        "| Seed | External MAE |",
        "| ---: | ---: |",
    ]
    rows.extend(
        f"| {item['seed']} | {item['external_mae']:.4f} |"
        for item in report["per_seed"]
    )
    summary = report["summary"]
    top_rows = [
        "| Rank | SMILES | True logS | Mean prediction | Absolute error | Seed prediction SD |",
        "| ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    top_rows.extend(
        "| {rank} | `{smiles}` | {true:.3f} | {pred:.3f} | {error:.3f} | {sd:.3f} |".format(
            rank=index,
            smiles=item["smiles"],
            true=item["measured_log_solubility"],
            pred=item["mean_prediction"],
            error=item["mean_prediction_absolute_error"],
            sd=item["prediction_sample_std"],
        )
        for index, item in enumerate(report["largest_mean_prediction_errors"], start=1)
    )
    return "\n".join(
        [
            "# DeepChem Day 26 Frozen External Evaluation",
            "",
            f"Date: {report['date']}",
            "",
            "## Locked protocol",
            "",
            "The Day24-selected RDKitDescriptors + 100-tree Random Forest pipeline was refit on the combined historical Delaney train+validation development data for five frozen seeds. The historical Delaney test split was not used for refitting. OChemUnseen labels were not used for feature processing, fitting, seed choice, model choice, or filtering; they were revealed only for this one scoring step.",
            "",
            "## External data scope",
            "",
            f"- Prepared OChemUnseen molecules: `{report['external_data']['n_samples']}`",
            "- Label: thermodynamic aqueous `log10(S mol/L)` at pH 7 ± 1 and approximately 300 K",
            "- Delaney connectivity overlap after audit: `0`",
            "- Audit status: `pass_with_endpoint_shift_caveat`",
            "",
            "This is a transportability evaluation across data source, chemical space, and endpoint conditions. ESOL is not uniformly pH-controlled, so the score is not a same-assay replication and should not be compared with the historical Delaney MAE as if both test sets were interchangeable.",
            "",
            "## Seed-level external results",
            "",
            *rows,
            "",
            "## Summary",
            "",
            f"- External MAE mean ± sample standard deviation: `{summary['external_mae_mean']:.4f} ± {summary['external_mae_sample_std']:.4f}`",
            f"- External MAE range: `{summary['external_mae_min']:.4f}–{summary['external_mae_max']:.4f}`",
            f"- MAE of the five-seed mean prediction (descriptive): `{summary['mean_prediction_mae']:.4f}`",
            f"- Mean signed error across seed predictions (`prediction − observed`): `{summary['mean_signed_error']:.4f}`",
            "",
            "The seed spread measures Random Forest fitting variability under this frozen pipeline. It does not measure assay uncertainty, chemical-domain uncertainty, or the reliability of any individual molecule's prediction.",
            "",
            "## Largest descriptive errors of the five-seed mean prediction",
            "",
            *top_rows,
            "",
            "## Decision boundary",
            "",
            "This external set is now consumed for evaluation. No hyperparameter, descriptor rule, seed, filtering threshold, or ensemble choice may be changed using these labels while retaining an independent-evaluation claim. Any new model-development cycle needs separate development/validation data and another untouched future evaluation set.",
            "",
        ]
    )


def main() -> int:
    RDLogger.DisableLog("rdApp.warning")
    project_dir = Path(__file__).resolve().parents[1]
    reports_dir = project_dir / "reports"
    audit = json.loads(
        (reports_dir / "day26_external_data_audit.json").read_text(encoding="utf-8")
    )
    frozen_protocol = json.loads(
        (reports_dir / "day24_model_decision_protocol.json").read_text(encoding="utf-8")
    )
    if not audit["decision"]["evaluation_authorized"]:
        raise RuntimeError("Day26 audit did not authorize external evaluation.")
    if audit["decision"]["model_predictions_inspected_before_decision"]:
        raise RuntimeError("Audit decision must precede all model predictions.")
    frozen = frozen_protocol["frozen_pipeline"]
    if frozen["featurizer"] != "RDKitDescriptors":
        raise RuntimeError("Unexpected frozen featurizer.")
    if frozen["n_estimators"] != N_ESTIMATORS or frozen["seeds"] != SEEDS:
        raise RuntimeError("Day26 model settings do not match the Day24 frozen protocol.")

    external_path = Path(audit["decision"]["prepared_csv"])
    if not external_path.is_absolute():
        external_path = project_dir / external_path
    with external_path.open(encoding="utf-8", newline="") as handle:
        external_rows = list(csv.DictReader(handle))
    external_smiles = [row["smiles"] for row in external_rows]
    external_labels = np.asarray(
        [float(row["measured_log_solubility"]) for row in external_rows],
        dtype=float,
    )

    featurizer = dc.feat.RDKitDescriptors()
    tasks, datasets, _unused_transformers = dc.molnet.load_delaney(
        featurizer=featurizer,
        splitter="scaffold",
        transformers=[],
        reload=True,
        data_dir=str(project_dir / "data" / "raw" / "day08_delaney"),
        save_dir=str(project_dir / "data" / "processed" / "day26_frozen_descriptor_rf"),
    )
    train_dataset, valid_dataset, _historical_test_dataset = datasets
    development = combine_development_data(train_dataset, valid_dataset)
    label_transformer = dc.trans.NormalizationTransformer(
        transform_y=True,
        dataset=development,
    )
    transformed_development = label_transformer.transform(development)
    external_x = clean_features(featurizer.featurize(external_smiles))
    if len(external_x) != len(external_rows):
        raise RuntimeError("External featurization changed the number of rows.")
    external_features = dc.data.NumpyDataset(
        X=external_x,
        ids=np.asarray(external_smiles, dtype=object),
    )
    # DeepChem 2.8.0 fills a label-free NumpyDataset with zero-valued y/w
    # placeholders.  Require those exact placeholders so measured external
    # labels cannot enter the dataset passed to model.predict().
    placeholder_y = np.asarray(external_features.y)
    placeholder_w = np.asarray(external_features.w)
    expected_shape = (len(external_rows), 1)
    if (
        placeholder_y.shape != expected_shape
        or placeholder_w.shape != expected_shape
        or np.any(placeholder_y != 0)
        or np.any(placeholder_w != 0)
    ):
        raise RuntimeError(
            "External prediction dataset must contain only DeepChem's zero-valued "
            "label/weight placeholders."
        )

    predictions = []
    per_seed = []
    for seed in SEEDS:
        seed_predictions = fit_predict_one_seed(
            seed,
            transformed_development,
            external_features,
            label_transformer,
        )
        seed_mae = float(np.mean(np.abs(seed_predictions - external_labels)))
        predictions.append(seed_predictions)
        per_seed.append(
            {
                "seed": seed,
                "external_mae": seed_mae,
            }
        )

    prediction_matrix = np.asarray(predictions, dtype=float)
    seed_maes = np.asarray([item["external_mae"] for item in per_seed], dtype=float)
    mean_predictions = prediction_matrix.mean(axis=0)
    prediction_stds = prediction_matrix.std(axis=0, ddof=1)
    signed_errors = mean_predictions - external_labels
    absolute_errors = np.abs(signed_errors)
    summary = {
        "external_mae_mean": float(seed_maes.mean()),
        "external_mae_sample_std": float(seed_maes.std(ddof=1)),
        "external_mae_min": float(seed_maes.min()),
        "external_mae_max": float(seed_maes.max()),
        "mean_prediction_mae": float(absolute_errors.mean()),
        "mean_signed_error": float(
            np.mean(prediction_matrix - external_labels.reshape(1, -1))
        ),
        "median_mean_prediction_absolute_error": float(np.median(absolute_errors)),
    }
    per_molecule = []
    for index, row in enumerate(external_rows):
        record: dict[str, Any] = {
            "input_order": index + 1,
            "smiles": row["smiles"],
            "canonical_smiles": row["canonical_smiles"],
            "connectivity_key": row["connectivity_key"],
            "measured_log_solubility": float(external_labels[index]),
            "mean_prediction": float(mean_predictions[index]),
            "prediction_sample_std": float(prediction_stds[index]),
            "mean_prediction_signed_error": float(signed_errors[index]),
            "mean_prediction_absolute_error": float(absolute_errors[index]),
        }
        for seed_index, seed in enumerate(SEEDS):
            record[f"prediction_seed_{seed}"] = float(
                prediction_matrix[seed_index, index]
            )
        per_molecule.append(record)
    largest_errors = sorted(
        per_molecule,
        key=lambda item: item["mean_prediction_absolute_error"],
        reverse=True,
    )[:10]

    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Run the single locked external evaluation authorized by the Day26 audit.",
        "evaluation_status": "completed_external_transportability_evaluation",
        "external_set_now_consumed_for_evaluation": True,
        "protocol": {
            "selected_pipeline": frozen_protocol["decision"]["selected_pipeline"],
            "featurizer": frozen["featurizer"],
            "n_estimators": N_ESTIMATORS,
            "n_jobs": frozen["n_jobs"],
            "seeds": SEEDS,
            "development_refit_data": "historical Delaney scaffold train + validation only",
            "historical_test_used_for_refit": False,
            "external_labels_used_for_training_or_selection": False,
            "label_transformer_fit_data": "combined historical development labels only",
            "nonfinite_descriptor_handling": frozen["nonfinite_descriptor_handling"],
            "metric": frozen["metric"],
        },
        "external_data": {
            "name": "OChemUnseen",
            "repository_doi": "10.57745/CZVZIA",
            "related_publication_doi": "10.1038/s41597-024-03105-6",
            "prepared_csv": str(external_path.relative_to(project_dir)),
            "n_samples": len(external_rows),
            "label": "thermodynamic water solubility log10(mol/L), pH 7 +/- 1, approximately 300 K",
            "audit_status": audit["decision"]["audit_status"],
            "remaining_delaney_connectivity_overlap": audit[
                "development_overlap_audit"
            ]["remaining_connectivity_overlap_count"],
            "interpretation": audit["label_and_conditions"][
                "evaluation_interpretation"
            ],
        },
        "backend": {
            "deepchem_version": dc.__version__,
            "rdkit_version": rdBase.rdkitVersion,
            "scikit_learn_estimator": "RandomForestRegressor",
        },
        "per_seed": per_seed,
        "summary": summary,
        "largest_mean_prediction_errors": largest_errors,
        "per_molecule_records": per_molecule,
        "interpretation": (
            "This score measures transportability of the frozen Delaney-trained descriptor RF to a curated, connectivity-disjoint OChem source with a pH-standardized thermodynamic-solubility endpoint. "
            "It combines model error with chemical-space, source, assay, ionization, and condition shifts. "
            "The OChemUnseen labels are now consumed and cannot be used to tune the model while preserving an independent-evaluation claim."
        ),
    }

    json_path = reports_dir / "day26_frozen_external_evaluation.json"
    markdown_path = reports_dir / "day26_frozen_external_evaluation_report.md"
    predictions_path = reports_dir / "day26_external_predictions.csv"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    prediction_fields = [
        "input_order",
        "smiles",
        "canonical_smiles",
        "connectivity_key",
        "measured_log_solubility",
        *[f"prediction_seed_{seed}" for seed in SEEDS],
        "mean_prediction",
        "prediction_sample_std",
        "mean_prediction_signed_error",
        "mean_prediction_absolute_error",
    ]
    with predictions_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=prediction_fields,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(per_molecule)

    print("DeepChem Day 26 Frozen External Evaluation")
    print("=" * 46)
    for item in per_seed:
        print(f"Seed {item['seed']}: external MAE={item['external_mae']:.4f}")
    print(
        "External MAE mean +/- sample std: "
        f"{summary['external_mae_mean']:.4f} +/- "
        f"{summary['external_mae_sample_std']:.4f}"
    )
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    print(f"Saved predictions: {predictions_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
