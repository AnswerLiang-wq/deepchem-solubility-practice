"""Day 26A: audit OChemUnseen before any frozen-model external evaluation."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import Crippen, Descriptors
from rdkit.Chem.Scaffolds import MurckoScaffold


EXPECTED_SOURCE_MD5 = "ea3fc03375dc330ddba5ecfebccddd53"
MINIMUM_EVALUATION_ROWS = 100
SOURCE_COLUMNS = {"SMILES", "LogS"}
DELANEY_SMILES_COLUMN = "smiles"


def md5sum(path: Path) -> str:
    """Calculate the downloaded source-file checksum without modifying it."""
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def molecule_identity(smiles: str) -> dict[str, Any] | None:
    """Return conservative structure identifiers and simple audit descriptors."""
    molecule = Chem.MolFromSmiles(smiles.strip())
    if molecule is None:
        return None
    canonical_smiles = Chem.MolToSmiles(
        molecule,
        canonical=True,
        isomericSmiles=True,
    )
    inchi_key = Chem.MolToInchiKey(molecule)
    connectivity_key = inchi_key.split("-")[0] if inchi_key else canonical_smiles
    scaffold = MurckoScaffold.MurckoScaffoldSmiles(
        mol=molecule,
        includeChirality=False,
    )
    return {
        "canonical_smiles": canonical_smiles,
        "inchi_key": inchi_key,
        "connectivity_key": connectivity_key,
        "murcko_scaffold": scaffold,
        "molecular_weight": float(Descriptors.MolWt(molecule)),
        "mol_logp": float(Crippen.MolLogP(molecule)),
    }


def numeric_summary(values: list[float]) -> dict[str, float]:
    """Return compact descriptive statistics for audit context only."""
    array = np.asarray(values, dtype=float)
    return {
        "min": float(array.min()),
        "median": float(np.median(array)),
        "mean": float(array.mean()),
        "max": float(array.max()),
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render the audit decision before model scoring."""
    counts = report["counts"]
    overlap = report["development_overlap_audit"]
    rows = [
        "| Gate | Status | Evidence |",
        "| --- | --- | --- |",
    ]
    rows.extend(
        f"| {item['gate']} | `{item['status']}` | {item['evidence']} |"
        for item in report["gates"]
    )
    return "\n".join(
        [
            "# DeepChem Day 26 External-data Intake Audit",
            "",
            f"Date: {report['date']}",
            "",
            "## Source",
            "",
            "- Dataset: `OChemUnseen` from Recherche Data Gouv",
            "- Repository DOI: `10.57745/CZVZIA`",
            "- File ID: `156689` (`OChemUnseen.csv`)",
            "- Related publication: Llompart et al., Scientific Data (2024), DOI `10.1038/s41597-024-03105-6`",
            f"- Downloaded MD5: `{report['source']['observed_md5']}`",
            "- Repository description: curated OChem solubility data orthogonal to AqSolDB",
            "",
            "## Label and experimental conditions",
            "",
            "The label is `log10(S)`, where S is thermodynamic solubility in water in mol/L, curated for pH 7 ± 1 and approximately 300 K. This matches ESOL's broad aqueous-solubility property family, base-10 molar scale, and near-room-temperature context. It is not an exact assay match: ESOL contains both ionized and unionized measurements and does not provide one uniform pH protocol. Therefore this is an external transportability evaluation with a material endpoint/condition-shift caveat.",
            "",
            "## Structural and label audit",
            "",
            f"- Source rows: `{counts['source_rows']}`",
            f"- Valid finite labels: `{counts['finite_label_rows']}`",
            f"- RDKit-parseable SMILES: `{counts['parseable_smiles_rows']}`",
            f"- Invalid rows excluded: `{counts['invalid_rows_excluded']}`",
            f"- External duplicate connectivity groups excluded: `{counts['duplicate_connectivity_rows_excluded']}` rows",
            f"- Delaney connectivity overlaps excluded: `{counts['delaney_overlap_rows_excluded']}` rows",
            f"- Final prepared external rows: `{counts['prepared_rows']}`",
            f"- Shared Murcko scaffolds after exact-connectivity exclusion: `{overlap['shared_nonempty_scaffold_count']}`",
            "",
            "No row was removed because its solubility label looked extreme or because of model performance. Exclusions were determined before scoring from schema, parseability, duplicate identity, and development-set overlap only.",
            "",
            "## Gates",
            "",
            *rows,
            "",
            "## Decision",
            "",
            f"- Audit status: **{report['decision']['audit_status']}**",
            f"- Frozen external evaluation authorized: **{report['decision']['evaluation_authorized']}**",
            "- Interpretation: one-time external transportability check, not same-assay replication and not a new tuning dataset.",
            "",
        ]
    )


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    source_path = project_dir / "data" / "raw" / "day26_ochem_unseen" / "OChemUnseen.source.csv"
    metadata_path = project_dir / "data" / "raw" / "day26_ochem_unseen" / "source_metadata.json"
    delaney_path = project_dir / "data" / "raw" / "day08_delaney" / "delaney-processed.csv"
    prepared_path = project_dir / "data" / "external" / "day26_ochem_unseen.csv"
    reports_dir = project_dir / "reports"

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    observed_md5 = md5sum(source_path)
    checksum_pass = observed_md5 == EXPECTED_SOURCE_MD5 == metadata["expected_md5"]

    with source_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        source_fieldnames = set(reader.fieldnames or [])
        source_rows = list(reader)
    schema_pass = SOURCE_COLUMNS.issubset(source_fieldnames)
    if not schema_pass:
        raise RuntimeError(f"Missing required source columns: {SOURCE_COLUMNS - source_fieldnames}")

    delaney_identities = []
    with delaney_path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            identity = molecule_identity(row[DELANEY_SMILES_COLUMN])
            if identity is None:
                raise RuntimeError("A Delaney development SMILES failed RDKit parsing.")
            delaney_identities.append(identity)
    delaney_connectivity = {
        item["connectivity_key"] for item in delaney_identities
    }
    delaney_scaffolds = {
        item["murcko_scaffold"]
        for item in delaney_identities
        if item["murcko_scaffold"]
    }

    parsed_rows = []
    invalid_rows = []
    finite_label_rows = 0
    for source_order, row in enumerate(source_rows, start=1):
        try:
            label = float(row["LogS"])
            finite_label = bool(np.isfinite(label))
        except (TypeError, ValueError):
            label = float("nan")
            finite_label = False
        if finite_label:
            finite_label_rows += 1
        identity = molecule_identity(row["SMILES"])
        if not finite_label or identity is None:
            invalid_rows.append(
                {
                    "source_order": source_order,
                    "smiles": row["SMILES"],
                    "raw_label": row["LogS"],
                    "finite_label": finite_label,
                    "rdkit_parseable": identity is not None,
                }
            )
            continue
        parsed_rows.append(
            {
                "source_order": source_order,
                "source_smiles": row["SMILES"].strip(),
                "measured_log_solubility": label,
                **identity,
            }
        )

    connectivity_counts = Counter(
        row["connectivity_key"] for row in parsed_rows
    )
    duplicate_connectivity_keys = {
        key for key, count in connectivity_counts.items() if count > 1
    }
    duplicate_rows = [
        row for row in parsed_rows if row["connectivity_key"] in duplicate_connectivity_keys
    ]
    unique_rows = [
        row for row in parsed_rows if row["connectivity_key"] not in duplicate_connectivity_keys
    ]
    overlap_rows = [
        row for row in unique_rows if row["connectivity_key"] in delaney_connectivity
    ]
    prepared_rows = [
        row for row in unique_rows if row["connectivity_key"] not in delaney_connectivity
    ]

    prepared_connectivity = [row["connectivity_key"] for row in prepared_rows]
    if len(prepared_connectivity) != len(set(prepared_connectivity)):
        raise RuntimeError("Prepared external connectivity keys are not unique.")
    if set(prepared_connectivity) & delaney_connectivity:
        raise RuntimeError("Prepared external data still overlap with Delaney.")

    prepared_scaffolds = {
        row["murcko_scaffold"]
        for row in prepared_rows
        if row["murcko_scaffold"]
    }
    shared_scaffolds = prepared_scaffolds & delaney_scaffolds
    fieldnames = [
        "smiles",
        "measured_log_solubility",
        "source_dataset",
        "source_dataset_doi",
        "source_file_id",
        "label_unit",
        "experimental_condition",
        "canonical_smiles",
        "inchi_key",
        "connectivity_key",
        "murcko_scaffold",
    ]
    with prepared_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in prepared_rows:
            writer.writerow(
                {
                    "smiles": row["source_smiles"],
                    "measured_log_solubility": row["measured_log_solubility"],
                    "source_dataset": "OChemUnseen",
                    "source_dataset_doi": "10.57745/CZVZIA",
                    "source_file_id": 156689,
                    "label_unit": "log10(mol/L)",
                    "experimental_condition": "thermodynamic water solubility; pH 7 +/- 1; approximately 300 K",
                    "canonical_smiles": row["canonical_smiles"],
                    "inchi_key": row["inchi_key"],
                    "connectivity_key": row["connectivity_key"],
                    "murcko_scaffold": row["murcko_scaffold"],
                }
            )

    schema_label_pass = (
        schema_pass and finite_label_rows == len(source_rows)
    )
    critical_structure_pass = (
        len(prepared_rows) >= MINIMUM_EVALUATION_ROWS
        and not (set(prepared_connectivity) & delaney_connectivity)
    )
    prior_selection_pass = metadata["prior_use_in_this_learning_track"] is False
    evaluation_authorized = bool(
        checksum_pass
        and schema_label_pass
        and critical_structure_pass
        and prior_selection_pass
    )
    audit_status = (
        "pass_with_endpoint_shift_caveat"
        if evaluation_authorized
        else "fail_do_not_evaluate"
    )
    counts = {
        "source_rows": len(source_rows),
        "finite_label_rows": finite_label_rows,
        "parseable_smiles_rows": sum(
            molecule_identity(row["SMILES"]) is not None for row in source_rows
        ),
        "invalid_rows_excluded": len(invalid_rows),
        "duplicate_connectivity_groups_excluded": len(duplicate_connectivity_keys),
        "duplicate_connectivity_rows_excluded": len(duplicate_rows),
        "delaney_overlap_rows_excluded": len(overlap_rows),
        "prepared_rows": len(prepared_rows),
    }
    report: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Audit a labeled OChemUnseen dataset before one frozen external evaluation.",
        "source": {
            **metadata,
            "observed_md5": observed_md5,
            "checksum_match": checksum_pass,
        },
        "label_and_conditions": {
            "label_column": "measured_log_solubility",
            "unit": "log10(mol/L)",
            "source_definition": metadata["label_definition_from_publication"],
            "comparison_with_esol": "same broad aqueous-solubility property, base-10 molar scale, and near-room-temperature context; not an exact endpoint match because ESOL mixes ionized and unionized measurements without one uniform pH protocol",
            "evaluation_interpretation": "external transportability under endpoint/condition shift, not same-assay replication",
        },
        "counts": counts,
        "invalid_rows": invalid_rows,
        "duplicate_connectivity_examples": duplicate_rows[:20],
        "delaney_overlap_examples": overlap_rows[:20],
        "development_overlap_audit": {
            "identity_rule": "first InChIKey block (connectivity), intentionally more conservative than exact isomeric SMILES",
            "delaney_unique_connectivity_count": len(delaney_connectivity),
            "prepared_unique_connectivity_count": len(set(prepared_connectivity)),
            "remaining_connectivity_overlap_count": len(
                set(prepared_connectivity) & delaney_connectivity
            ),
            "delaney_nonempty_scaffold_count": len(delaney_scaffolds),
            "prepared_nonempty_scaffold_count": len(prepared_scaffolds),
            "shared_nonempty_scaffold_count": len(shared_scaffolds),
            "shared_nonempty_scaffold_fraction_of_external": (
                len(shared_scaffolds) / len(prepared_scaffolds)
                if prepared_scaffolds
                else 0.0
            ),
        },
        "descriptive_context": {
            "external_label": numeric_summary(
                [row["measured_log_solubility"] for row in prepared_rows]
            ),
            "external_molecular_weight": numeric_summary(
                [row["molecular_weight"] for row in prepared_rows]
            ),
            "external_mol_logp": numeric_summary(
                [row["mol_logp"] for row in prepared_rows]
            ),
            "delaney_molecular_weight": numeric_summary(
                [row["molecular_weight"] for row in delaney_identities]
            ),
            "delaney_mol_logp": numeric_summary(
                [row["mol_logp"] for row in delaney_identities]
            ),
        },
        "gates": [
            {
                "gate": "source integrity",
                "status": "pass" if checksum_pass else "fail",
                "evidence": f"MD5 {observed_md5}",
            },
            {
                "gate": "required schema and finite labels",
                "status": "pass" if schema_label_pass else "fail",
                "evidence": f"required columns present; {finite_label_rows}/{len(source_rows)} finite labels",
            },
            {
                "gate": "RDKit-parseable structures after documented exclusion",
                "status": "pass_after_exclusion" if invalid_rows else "pass",
                "evidence": f"excluded {len(invalid_rows)} unparseable rows before prediction; all prepared rows parse",
            },
            {
                "gate": "one connectivity record per external molecule",
                "status": "pass_after_exclusion" if duplicate_rows else "pass",
                "evidence": f"excluded {len(duplicate_rows)} rows from {len(duplicate_connectivity_keys)} duplicate connectivity groups",
            },
            {
                "gate": "no development connectivity overlap after exclusion",
                "status": "pass" if not (set(prepared_connectivity) & delaney_connectivity) else "fail",
                "evidence": f"excluded {len(overlap_rows)} overlapping rows; 0 remain",
            },
            {
                "gate": "not used for Days 1-25 model selection",
                "status": "pass" if prior_selection_pass else "fail",
                "evidence": "OChemUnseen first introduced at Day26",
            },
            {
                "gate": "endpoint and condition compatibility",
                "status": "pass_with_caveat",
                "evidence": "same log10(mol/L) aqueous thermodynamic-solubility family near room temperature; external data are standardized to pH 7 +/- 1 whereas ESOL is not uniformly pH-controlled",
            },
        ],
        "decision": {
            "audit_status": audit_status,
            "evaluation_authorized": evaluation_authorized,
            "prepared_csv": str(prepared_path.relative_to(project_dir)),
            "label_based_filtering_performed": False,
            "model_predictions_inspected_before_decision": False,
        },
        "backend": {
            "rdkit_version": rdBase.rdkitVersion,
        },
    }

    json_path = reports_dir / "day26_external_data_audit.json"
    markdown_path = reports_dir / "day26_external_data_audit_report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")

    print("DeepChem Day 26 External-data Audit")
    print("=" * 39)
    print(f"Source rows: {counts['source_rows']}")
    print(f"Prepared rows: {counts['prepared_rows']}")
    print(f"Invalid rows excluded: {counts['invalid_rows_excluded']}")
    print(f"Duplicate-connectivity rows excluded: {counts['duplicate_connectivity_rows_excluded']}")
    print(f"Delaney-overlap rows excluded: {counts['delaney_overlap_rows_excluded']}")
    print(f"Audit status: {audit_status}")
    print(f"Evaluation authorized: {evaluation_authorized}")
    print(f"Prepared CSV: {prepared_path}")
    print(f"Saved JSON: {json_path}")
    print(f"Saved report: {markdown_path}")
    return 0 if evaluation_authorized else 2


if __name__ == "__main__":
    raise SystemExit(main())
