# DeepChem Day 4: Featurizers

Date: 2026-07-01

## Goal

Understand how the same SMILES strings can become different machine-learning
representations. Day 4 compares fixed-length fingerprints, descriptor vectors,
and graph-style features.

## Main Question

What changes when I choose a different molecular featurizer?

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day04_featurizers.py
```

The script writes:

```bash
DeepChem/reports/day04_featurizer_results.json
```

## Featurizers Used

| Featurizer | Output style | Why it matters |
| --- | --- | --- |
| `dc.feat.CircularFingerprint(size=128)` | fixed-length sparse vector | similar in spirit to the Morgan fingerprint workflow from TDC |
| `dc.feat.MACCSKeysFingerprint()` | fixed-length key vector | predefined substructure keys |
| `dc.feat.RDKitDescriptors()` | fixed-length descriptor vector | physicochemical summary features |
| `dc.feat.MolGraphConvFeaturizer(use_edges=True)` | graph objects | atom and bond features for graph neural models |

## Representation Types

### Fingerprints

Fingerprints convert a molecule into a fixed-length vector. They are convenient
for classical machine learning models such as random forests and linear models.
They are usually sparse: most positions are zero.

### Descriptors

Descriptors are numerical summaries such as molecular weight, LogP, TPSA,
hydrogen-bond donors, and hydrogen-bond acceptors. They are easier for humans to
interpret than fingerprint bits, but they may lose structural detail.

### Graph Features

Graph featurizers preserve atoms as nodes and bonds as edges. This is the input
style used by many molecular graph neural networks. Graphs are not one simple
matrix because different molecules can have different numbers of atoms and
bonds.

## What to Notice

1. Fingerprints and descriptors produce fixed-size arrays.
2. Graph featurization produces one graph object per molecule.
3. Fixed-size vectors are easier to plug into scikit-learn models.
4. Graph objects are richer, but usually require graph neural network models.
5. DeepChem makes these choices feel similar because each object has a
   `.featurize()` method.

## TDC Comparison

The TDC project used an explicit RDKit Morgan fingerprint helper. DeepChem
wraps similar ideas in featurizer classes:

```text
TDC helper function -> DeepChem featurizer object
```

This is more standardized, but it also means I need to inspect the output shape
and object type after every featurizer choice.

## Day 4 Questions

1. Which featurizers produce fixed-length arrays?
2. Which featurizer produces graph objects?
3. Why are descriptors easier to interpret than fingerprint bits?
4. Why should graph featurizers be introduced after the basic Dataset workflow?

## Day 4 Answers

1. Circular fingerprints, MACCS keys, and RDKit descriptors produce fixed-length
   arrays.
2. `MolGraphConvFeaturizer` produces graph objects.
3. Descriptors often correspond to named chemical concepts such as molecular
   weight or TPSA, while fingerprint bits are hashed or key-based structural
   indicators.
4. Graph features add object complexity and are usually paired with neural
   models, so they are easier to understand after `Dataset`, `X/y/w/ids`, and
   simple model workflows are clear.

## Completion Criteria

Day 4 is complete when:

- the featurizer script runs;
- the results JSON is created;
- fixed-length and graph-style outputs are compared;
- the difference from the TDC Morgan fingerprint helper is written down.

Current result:

```text
Day 4 complete. The featurizer comparison script ran and saved a results JSON file.
```
