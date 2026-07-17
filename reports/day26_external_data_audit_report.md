# DeepChem Day 26 External-data Intake Audit

Date: 2026-07-15

## Source

- Dataset: `OChemUnseen` from Recherche Data Gouv
- Repository DOI: `10.57745/CZVZIA`
- File ID: `156689` (`OChemUnseen.csv`)
- Related publication: Llompart et al., Scientific Data (2024), DOI `10.1038/s41597-024-03105-6`
- Downloaded MD5: `ea3fc03375dc330ddba5ecfebccddd53`
- Repository description: curated OChem solubility data orthogonal to AqSolDB

## Label and experimental conditions

The label is `log10(S)`, where S is thermodynamic solubility in water in mol/L, curated for pH 7 ± 1 and approximately 300 K. This matches ESOL's broad aqueous-solubility property family, base-10 molar scale, and near-room-temperature context. It is not an exact assay match: ESOL contains both ionized and unionized measurements and does not provide one uniform pH protocol. Therefore this is an external transportability evaluation with a material endpoint/condition-shift caveat.

## Structural and label audit

- Source rows: `2251`
- Valid finite labels: `2251`
- RDKit-parseable SMILES: `2250`
- Invalid rows excluded: `1`
- External duplicate connectivity groups excluded: `93` rows
- Delaney connectivity overlaps excluded: `80` rows
- Final prepared external rows: `2077`
- Shared Murcko scaffolds after exact-connectivity exclusion: `97`

No row was removed because its solubility label looked extreme or because of model performance. Exclusions were determined before scoring from schema, parseability, duplicate identity, and development-set overlap only.

## Gates

| Gate | Status | Evidence |
| --- | --- | --- |
| source integrity | `pass` | MD5 ea3fc03375dc330ddba5ecfebccddd53 |
| required schema and finite labels | `pass` | required columns present; 2251/2251 finite labels |
| RDKit-parseable structures after documented exclusion | `pass_after_exclusion` | excluded 1 unparseable rows before prediction; all prepared rows parse |
| one connectivity record per external molecule | `pass_after_exclusion` | excluded 93 rows from 42 duplicate connectivity groups |
| no development connectivity overlap after exclusion | `pass` | excluded 80 overlapping rows; 0 remain |
| not used for Days 1-25 model selection | `pass` | OChemUnseen first introduced at Day26 |
| endpoint and condition compatibility | `pass_with_caveat` | same log10(mol/L) aqueous thermodynamic-solubility family near room temperature; external data are standardized to pH 7 +/- 1 whereas ESOL is not uniformly pH-controlled |

## Decision

- Audit status: **pass_with_endpoint_shift_caveat**
- Frozen external evaluation authorized: **True**
- Interpretation: one-time external transportability check, not same-assay replication and not a new tuning dataset.
