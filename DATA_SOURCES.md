# Data Sources and Licensing

This repository tracks code, lessons, and reproducible result artifacts. Raw
and processed datasets are excluded through `.gitignore` and must be obtained
from their original sources.

## Delaney / ESOL

- Task: measured aqueous log solubility in mol/L.
- Loader: `deepchem.molnet.load_delaney` in DeepChem 2.8.0.
- Original reference: John S. Delaney, *ESOL: A Simple Model for Aqueous
  Solubility Based on Molecular Properties*, Journal of Chemical Information
  and Computer Sciences (2004), DOI
  [10.1021/ci034243x](https://doi.org/10.1021/ci034243x).
- Use in this project: the fixed DeepChem scaffold split contains 902 training,
  113 validation, and 113 test molecules.

The raw Delaney file is downloaded by DeepChem and is not redistributed in this
repository. Consult the original source and DeepChem distribution terms before
redistributing the dataset.

## OChemUnseen

- Repository: Recherche Data Gouv.
- Dataset DOI: [10.57745/CZVZIA](https://doi.org/10.57745/CZVZIA).
- Repository file: `OChemUnseen.csv`, file ID `156689`, persistent file DOI
  `10.57745/USDYEA`.
- Related publication: Llompart et al., *Will we ever be able to accurately
  predict solubility?*, Scientific Data (2024), DOI
  [10.1038/s41597-024-03105-6](https://doi.org/10.1038/s41597-024-03105-6).
- License recorded by the repository: Etalab Open Licence 2.0
  ([SPDX identifier](https://spdx.org/licenses/etalab-2.0.html)).
- Original columns: `SMILES`, `LogS`.
- Label definition: base-10 logarithm of thermodynamic water solubility in
  mol/L, curated at pH 7 +/- 1 and approximately 300 K.
- Expected MD5: `ea3fc03375dc330ddba5ecfebccddd53`.

The source file can be placed at the path expected by the Day26 audit:

```bash
mkdir -p data/raw/day26_ochem_unseen
curl -L "https://entrepot.recherche.data.gouv.fr/api/access/datafile/156689" \
  -o data/raw/day26_ochem_unseen/OChemUnseen.source.csv
```

Verify the checksum with `md5 -q` on macOS or `md5sum` on Linux before running:

```bash
python notebooks/day26_external_data_audit.py
python notebooks/day26_frozen_external_evaluation.py
```

The audit was defined before model scoring. From 2,251 source rows it excluded
one unparseable SMILES, 93 rows belonging to duplicate connectivity groups, and
80 structures overlapping Delaney by the first InChIKey block. The final
external set contains 2,077 unique connectivity records and zero remaining
Delaney connectivity overlaps.

OChemUnseen did not participate in Days 1-25 model, feature, seed,
hyperparameter, or ensemble selection. It was consumed by the Day26 frozen
external evaluation and must not be reused for tuning while retaining an
independent-evaluation claim.

Derived Day26 reports retain source attribution and should be reused under the
source dataset's terms. The repository's original code is released under the
MIT License; that code license does not replace or broaden any third-party data
license.
