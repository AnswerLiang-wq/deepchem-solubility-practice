# DeepChem Day 12: Featurizer Comparison

Date: 2026-07-12

## Goal

Compare two molecular representations on the same Delaney/ESOL workflow.

Day 11 showed that the worst errors may involve molecules with higher LogP and
lower TPSA. Day 12 asks:

```text
Does changing the featurizer change what the model can learn?
```

## Featurizers

Day 12 compares:

```text
ECFP fingerprint
RDKitDescriptors
```

ECFP is a fingerprint representation. It encodes molecular substructure
patterns as a fixed-length vector.

RDKitDescriptors is a descriptor representation. It includes computed chemical
properties such as molecular weight, LogP, TPSA, and many other scalar
descriptors.

## Important API Detail

In this DeepChem environment, `load_delaney` accepts `"ECFP"` as a MoleculeNet
string shortcut.

It does not accept `"RDKitDescriptors"` as a string shortcut. Instead, pass a
featurizer object:

```python
dc.feat.RDKitDescriptors()
```

This is a useful DeepChem lesson:

```text
some featurizers are MoleculeNet shortcuts;
others must be passed as actual featurizer objects.
```

## Script

Run:

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day12_featurizer_comparison.py
```

The script writes:

```bash
DeepChem/reports/day12_featurizer_comparison.json
DeepChem/reports/day12_featurizer_comparison_report.md
```

## What To Interpret

Do not only ask which test MAE is lower.

Also ask:

- How many feature dimensions does each representation produce?
- Does each model beat the mean baseline?
- Is the train/test gap still large?
- What information does each featurizer make easy for the model to use?

## Completion Criteria

Day 12 is complete when:

- both featurizer variants run;
- both Random Forest test MAEs are recorded;
- feature dimensions are recorded;
- the API difference between string shortcut and featurizer object is explained.
