# DeepChem Day 13 Learning Log

Date: 2026-07-12

## Status

| Check | Result |
| --- | --- |
| Day 12 reviewed | yes |
| Day 13 topic | RDKit descriptor importance |
| Dataset | Delaney / ESOL |
| Splitter | scaffold |
| Model | RandomForestRegressor |
| Feature importance source | `estimator.feature_importances_` |
| Descriptor name source | `RDKitDescriptors.reqd_properties.keys()` |
| Script run | yes |
| Feature count | 217 |
| Random Forest test MAE | 0.6787 |
| Top descriptor in this run | `MolLogP` |
| Top descriptor importance | 0.7874 |
| JSON output | `DeepChem/reports/day13_descriptor_importance.json` |
| Markdown output | `DeepChem/reports/day13_descriptor_importance_report.md` |

## Core idea

Day 12 compared representations. Day 13 opens the winning descriptor
representation and asks which input columns the fitted model uses most.

## What I should remember

1. A feature importance vector has one value per input column.
2. Descriptor names and feature columns must stay in the same order.
3. Importance describes model behavior in this experiment.
4. Importance is not proof of causality or universal scientific relevance.

## My answers

1. Why must descriptor names and importance values have the same length?

   The descriptor names and their importance must correspond one-to-one, otherwise it will be impossible to determine which feature each numerical value belongs to.

2. Why is feature importance not the same as causality?

   _Explain what the model uses based on feature importance does not equate to proving that the feature has a causal effect.

3. Why do we keep the Day 12 split and model fixed?

   Maintaining the data and model settings from Day 12 is to control variables and interpret the results fairly.