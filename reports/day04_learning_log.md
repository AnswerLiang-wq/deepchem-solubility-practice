# DeepChem Day 4 Learning Log

Date: 2026-07-01

## Status

| Check | Result |
| --- | --- |
| Day 3 reviewed | yes |
| Featurizer script written | yes |
| Featurizer script run | yes |
| Result JSON created | yes |
| Result JSON target selected | `DeepChem/reports/day04_featurizer_results.json` |
| Fixed-length featurizers selected | circular fingerprint, MACCS keys, RDKit descriptors |
| Graph featurizer selected | `MolGraphConvFeaturizer(use_edges=True)` |

## What I Ran

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day04_featurizers.py
```

## Result

| Featurizer | Output |
| --- | --- |
| `CircularFingerprint(size=128)` | array shape `(5, 128)`, dtype `float64` |
| `MACCSKeysFingerprint()` | array shape `(5, 167)`, dtype `int64` |
| `RDKitDescriptors()` | array shape `(5, 217)`, dtype `float64` |
| `MolGraphConvFeaturizer(use_edges=True)` | object array shape `(5,)`, each item is `GraphData` |

Example graph output:

| Molecule | Nodes | Edges | Node feature shape | Edge feature shape |
| --- | --- | --- | --- | --- |
| ethanol / `CCO` | 3 | 4 | `(3, 30)` | `(4, 11)` |
| benzene / `c1ccccc1` | 6 | 12 | `(6, 30)` | `(12, 11)` |

## What I Learned

Molecular featurization is the step where chemistry becomes model input. The
same SMILES string can become:

| Representation | Meaning |
| --- | --- |
| fingerprint | sparse structural vector |
| descriptor vector | named physicochemical values |
| graph object | atoms and bonds with node/edge features |

## TDC Comparison

In the TDC project, featurization was an explicit helper around RDKit Morgan
fingerprints. In DeepChem, featurization is represented by objects with a common
`.featurize()` method. This makes it easy to swap featurizers, but I still need
to inspect the output type and shape every time.

## Important Caveat

The Day 4 data still uses five toy molecules. The goal is to understand feature
representations, not to draw chemical or ADMET conclusions from the values.

## Day 4 Answer

Day 4 is complete. Fixed-length featurizers create matrices that are easy to
use with classical ML models, while graph featurizers create one graph object
per molecule. DeepChem makes these representations easier to swap because they
share the `.featurize()` pattern, but each output still needs shape and type
inspection before modeling.

## Next Step

Day 5 should return to modeling: train one simple model with one fixed-length
feature representation and record metrics without chasing performance.
