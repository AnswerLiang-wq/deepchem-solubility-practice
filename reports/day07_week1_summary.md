# DeepChem Week 1 Summary

Date: 2026-07-09

## Summary

DeepChem Week 1 is complete. The week established a working environment and
walked through the core DeepChem workflow objects using a controlled five-
molecule toy dataset.

The purpose was not to build a real ADMET model. The purpose was to understand
how DeepChem organizes molecular ML workflows.

## What Was Completed

| Day | Output |
| --- | --- |
| Day 1 | environment check and DeepChem 2.8.0 setup |
| Day 2 | first runnable DeepChem toy workflow |
| Day 3 | Dataset internals inspection |
| Day 4 | featurizer comparison |
| Day 5 | first DeepChem-wrapped sklearn model |
| Day 6 | TDC vs DeepChem comparison |
| Day 7 | Week 1 summary and next-step decision |

## Core Understanding

The central DeepChem workflow is:

```text
SMILES
-> featurizer
-> Dataset
-> splitter
-> model
-> Metric
-> report
```

The most important object is `Dataset`, because it packages:

```text
X: model-ready features
y: labels
w: weights
ids: sample identifiers
```

## TDC vs DeepChem

The completed TDC project remains the stronger portfolio artifact because it
uses a real benchmark task, official splits, metrics, plots, and reports.

DeepChem Week 1 is different. It is a framework-fluency scaffold. It taught how
DeepChem represents molecular data and how its model/evaluation interfaces work.

## Current Limitation

The DeepChem examples still use five artificial toy molecules. The MAE values
are sanity checks only. They are not scientific, chemical, ADMET, or benchmark
claims.

## Decision

Move to a real DeepChem tutorial or small MoleculeNet-style dataset next.

Continuing with toy molecules would now give diminishing returns. The next
learning step should introduce realistic DeepChem dataset loading, tasks,
transformers, and splits.

## Recommended Next Step

Start the next session with:

```text
DeepChem Day 8: Official Dataset Workflow
```

The target should be small, reliable, and beginner-friendly. The goal should be
to load one official dataset, inspect its tasks and splits, and train a simple
baseline without chasing leaderboard performance.
