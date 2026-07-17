"""Day 25: build a research model card and audit allowable claims."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    """Load a required prior report, failing clearly if provenance is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Required prior report is missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def bullet_lines(items: list[str]) -> list[str]:
    """Format a list of short model-card statements as Markdown bullets."""
    return [f"- {item}" for item in items]


def render_markdown(card: dict[str, Any]) -> str:
    """Render a concise model card that separates evidence from intended use."""
    performance = card["historical_reference_performance"]
    return "\n".join(
        [
            "# DeepChem Day 25 Research Model Card",
            "",
            f"Date: {card['date']}",
            "",
            "## Model identity and status",
            "",
            f"- Name: `{card['model_identity']['name']}`",
            f"- Status: **{card['model_identity']['status']}**",
            f"- Target: `{card['model_identity']['target']}`",
            f"- Input: `{card['model_identity']['input']}`",
            f"- Output: `{card['model_identity']['output']}`",
            "",
            "## Intended use",
            "",
            *bullet_lines(card["intended_use"]),
            "",
            "## Out-of-scope use",
            "",
            *bullet_lines(card["out_of_scope_use"]),
            "",
            "## Frozen implementation",
            "",
            f"- Featurizer: `{card['frozen_implementation']['featurizer']}`",
            f"- Estimator: `{card['frozen_implementation']['estimator']}`",
            f"- Random seeds: `{card['frozen_implementation']['seeds']}`",
            f"- Non-finite descriptor handling: `{card['frozen_implementation']['nonfinite_descriptor_handling']}`",
            f"- Reported metric: `{card['frozen_implementation']['metric']}`",
            f"- Software context: DeepChem `{card['frozen_implementation']['deepchem_version']}`, RDKit `{card['frozen_implementation']['rdkit_version']}`",
            "",
            "## Historical reference evidence",
            "",
            "These values document the learning-track development history. They are not external-validation results, because the historical test split was inspected during prior lessons.",
            "",
            "| Evidence | Result | Correct interpretation |",
            "| --- | --- | --- |",
            "| Direct five-seed reference comparison | Descriptor RF test MAE "
            f"`{performance['descriptor_rf_test_mae_mean']:.4f} ± {performance['descriptor_rf_test_mae_sample_std']:.4f}`; GraphConv "
            f"`{performance['graphconv_test_mae_mean']:.4f} ± {performance['graphconv_test_mae_sample_std']:.4f}` | "
            "Supports this local pipeline choice. |",
            "| Validation-only blend screen | Descriptor RF endpoint "
            f"`{performance['descriptor_rf_validation_mae_mean']:.4f}`; best interior blend "
            f"`{performance['best_interior_validation_mae_mean']:.4f}` | "
            "Does not support the predefined linear blends. |",
            "",
            "## Claims audit",
            "",
            "### Claims supported by the current evidence",
            "",
            *bullet_lines(card["claims_supported"]),
            "",
            "### Claims not supported by the current evidence",
            "",
            *bullet_lines(card["claims_not_supported"]),
            "",
            "## Key limitations",
            "",
            *bullet_lines(card["limitations"]),
            "",
            "## Release gate for any new performance claim",
            "",
            *bullet_lines(card["external_evaluation_gate"]),
            "",
            "## Current boundary",
            "",
            "This is a research documentation artifact. It does not make clinical, therapeutic, safety, regulatory, or experimental decision claims, and it does not replace independent external validation.",
            "",
        ]
    )


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]
    reports_dir = project_dir / "reports"
    day22 = load_json(reports_dir / "day22_error_pattern_stability.json")
    day23 = load_json(reports_dir / "day23_validation_ensemble_screen.json")
    day24 = load_json(reports_dir / "day24_model_decision_protocol.json")

    if day24["decision"]["selected_ensemble_weight"] != 1.0:
        raise RuntimeError("The model card expects the Day24 Descriptor RF decision.")
    if day24["new_model_training_performed"] or day24["new_test_predictions_computed"]:
        raise RuntimeError("Day24 should be a documentation-only decision step.")
    if day23["dataset"]["test_used_for_weight_selection"]:
        raise RuntimeError("Day23 ensemble selection must remain validation-only.")

    day22_summary = day22["summary"]
    day23_selection = day23["selection"]
    best_interior = min(
        (
            item
            for item in day23["candidate_summary"]
            if 0.0 < item["descriptor_weight"] < 1.0
        ),
        key=lambda item: item["validation_mae_mean"],
    )
    frozen = day24["frozen_pipeline"]
    card: dict[str, Any] = {
        "date": date.today().isoformat(),
        "purpose": "Document the frozen local molecular-property pipeline, its evidence, limitations, and permissible claims.",
        "new_model_training_performed": False,
        "new_test_predictions_computed": False,
        "model_identity": {
            "name": "Delaney descriptor Random Forest research candidate",
            "status": "frozen for next independent evaluation; not externally validated",
            "target": "measured log solubility in mols per litre (log S)",
            "input": "one valid molecular SMILES per record",
            "output": "predicted log S on the original measured log-solubility scale; report all five seed predictions or their mean and spread",
        },
        "intended_use": [
            "Teaching and research demonstration of a reproducible molecular-property prediction workflow.",
            "A single frozen candidate for a future, separately sourced, labeled external evaluation after the Day24 data audit.",
            "Comparison of seed-level predictions and errors in the same measured log-solubility task definition.",
        ],
        "out_of_scope_use": [
            "Clinical, therapeutic, safety, regulatory, or patient-specific decision making.",
            "A claim of accurate solubility prediction for arbitrary chemicals, drug-like libraries, or new chemical domains.",
            "Selection of compounds for experiments without independent domain review and prospective validation.",
            "A universal statement that RDKit descriptors or Random Forests are superior to graph neural networks.",
        ],
        "frozen_implementation": {
            "featurizer": frozen["featurizer"],
            "estimator": f"RandomForestRegressor(n_estimators={frozen['n_estimators']}, n_jobs={frozen['n_jobs']})",
            "seeds": frozen["seeds"],
            "nonfinite_descriptor_handling": frozen["nonfinite_descriptor_handling"],
            "metric": frozen["metric"],
            "deepchem_version": frozen["deepchem_version"],
            "rdkit_version": frozen["rdkit_version"],
        },
        "historical_reference_performance": {
            "dataset": "Delaney / ESOL with the historical scaffold split",
            "test_status": "post-selection reference only; historical test split was inspected in prior lessons",
            "descriptor_rf_test_mae_mean": day22_summary["descriptor_rf_mae_mean"],
            "descriptor_rf_test_mae_sample_std": day22_summary[
                "descriptor_rf_mae_sample_std"
            ],
            "graphconv_test_mae_mean": day22_summary["graphconv_mae_mean"],
            "graphconv_test_mae_sample_std": day22_summary[
                "graphconv_mae_sample_std"
            ],
            "descriptor_rf_validation_mae_mean": day23_selection[
                "selected_validation_mae_mean"
            ],
            "best_interior_descriptor_weight": best_interior["descriptor_weight"],
            "best_interior_validation_mae_mean": best_interior[
                "validation_mae_mean"
            ],
        },
        "claims_supported": [
            "Within this fixed Delaney/ESOL scaffold-split learning workflow, the repeated descriptor Random Forest reference had lower observed MAE than the tested GraphConv configuration.",
            "The predefined validation-only linear blends did not improve on the Descriptor RF endpoint in this workflow.",
            "The frozen descriptor-RF pipeline is the appropriate single candidate to carry into the next independent evaluation.",
        ],
        "claims_not_supported": [
            "The reported historical test MAE is a pristine unseen-test or external-validation result.",
            "The model generalizes accurately to arbitrary new chemical spaces or solubility assays.",
            "GraphConv, graph neural networks, or molecular ensembles are generally ineffective.",
            "The output is sufficiently reliable for a real-world compound, therapeutic, or regulatory decision without independent review and validation.",
        ],
        "limitations": [
            "One small public dataset and one historical scaffold split; split-specific results may not transfer.",
            "The validation split helped select dropout earlier, and the historical test split was viewed during the learning track.",
            "Five seeds measure only part of the pipeline's stochastic variation; they do not establish population-level uncertainty.",
            "No external labeled data, prospective experiment, or domain-shift evaluation has yet been performed.",
            "Descriptor-RF predictions can be unreliable for structures or assay conditions unlike the development data.",
        ],
        "external_evaluation_gate": [
            "Use a separately sourced labeled dataset that was not used for training, feature choice, weight choice, seed choice, or model selection.",
            "Before scoring, audit SMILES validity, target/units, missing labels, exact molecular overlap, and distribution or scaffold shift.",
            "Refit only the frozen pipeline on the historical train+validation development data; do not fit any transformer or model on external labels.",
            "Report all five seed-level MAEs in original units, their mean ± sample standard deviation and range, plus residuals and limitations.",
            "If the external result motivates a change, regard that set as consumed and start a new development/validation cycle rather than tuning on it.",
        ],
    }

    json_path = reports_dir / "day25_descriptor_rf_model_card.json"
    markdown_path = reports_dir / "day25_descriptor_rf_model_card.md"
    json_path.write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(card), encoding="utf-8")

    print("DeepChem Day 25 Research Model Card")
    print("=" * 39)
    print(f"Model status: {card['model_identity']['status']}")
    print(f"Supported claims: {len(card['claims_supported'])}")
    print(f"Unsupported claims: {len(card['claims_not_supported'])}")
    print("New model training performed: False")
    print("New test predictions computed: False")
    print(f"Saved JSON: {json_path}")
    print(f"Saved model card: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
