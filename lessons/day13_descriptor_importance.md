# DeepChem Day 13: Descriptor Importance

Date: 2026-07-12

## Goal

Day 12 showed that `RDKitDescriptors` performed better than ECFP in the same
Random Forest workflow. Day 13 asks a more specific question:

```text
Which descriptor columns does the fitted Random Forest rely on most strongly?
```

This is the first step from model performance toward model interpretation.

## Main idea

`RandomForestRegressor` exposes a `feature_importances_` array. It contains one
importance value for each input column. For this workflow:

```text
217 descriptor names -> 217 importance values -> ranked table
```

The script obtains the names from:

```python
list(featurizer.reqd_properties.keys())
```

The order must match the columns produced by the featurizer. Matching by order
is what lets us say which descriptor a number belongs to.

## Important distinction

Feature importance is not causality. A high importance means that the fitted
forest used that column heavily for its splits in this dataset and setup. It
does not prove that changing the descriptor would cause solubility to change.

Correlated descriptors can also share importance or make the ranking unstable.
The result is therefore an interpretation clue, not a scientific mechanism.

## Run

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day13_descriptor_importance.py
```

The script writes:

```text
DeepChem/reports/day13_descriptor_importance.json
DeepChem/reports/day13_descriptor_importance_report.md
```

## Questions to answer

1. Why must the number of descriptor names equal the length of
   `feature_importances_`?
2. What is the difference between “the model used this feature” and “this
   feature causes the target”?
3. Why is it useful to keep the same split and model as Day 12?
4. If the top descriptor changes after changing the random seed, what should
   we conclude?

## Completion criteria

Day 13 is complete when:

- the RDKit descriptor model runs;
- the importance vector has 217 entries;
- the top descriptor table is saved;
- the limitation of impurity-based importance is explained.
