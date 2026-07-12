# DeepChem Day 1: Environment and Orientation

Date: 2026-06-30

## Goal

Set up the DeepChem learning track carefully before running models. The aim is
to understand what DeepChem adds beyond the completed TDC workflow and choose a
clean environment strategy.

## Official Starting Points

- DeepChem website: https://deepchem.io/
- DeepChem installation docs: https://deepchem.readthedocs.io/en/latest/get_started/installation.html
- DeepChem tutorials: https://deepchem.readthedocs.io/en/latest/get_started/tutorials.html
- DeepChem GitHub: https://github.com/deepchem/deepchem

The official installation page lists stable installation through either
`pip install deepchem` or `conda install -c conda-forge deepchem`. On this
macOS arm64 machine, solving `deepchem` directly from conda-forge conflicted
with the Python 3.10 environment plan, so this project uses conda for the base
scientific stack and pip for `deepchem==2.8.0`.

## Local Environment Check

Current machine observations:

| Item | Result |
| --- | --- |
| Platform | macOS arm64 |
| Base Python | 3.13.9 |
| Existing TDC environment | `tdc-practice`, Python 3.10.20 |
| DeepChem in `tdc-practice` | not installed |
| conda-forge DeepChem solve | incompatible with Python 3.10 on this machine |
| PyPI DeepChem for Python 3.10 | `deepchem==2.8.0` available |
| Final DeepChem environment | `deepchem-practice`, Python 3.10.20 |
| DeepChem verification | import works, version 2.8.0 |

Decision:

```text
Use a new environment named deepchem-practice.
Install scientific dependencies with conda.
Install DeepChem with pip inside that environment.
Do not install DeepChem into base.
Do not reuse tdc-practice unless the new environment fails.
```

Why:

- `base` uses Python 3.13, which is a risk for scientific package compatibility.
- `tdc-practice` should remain stable for the finished TDC benchmark project.
- A separate environment makes DeepChem dependency problems easier to debug.
- The conda-forge DeepChem package metadata is currently less suitable for this
  macOS arm64 + Python 3.10 setup than the PyPI package.
- PyTorch, TensorFlow, JAX, and related graph backends are intentionally not
  installed yet. They can be added later when a specific tutorial requires one.

## Environment File

The planned environment is recorded in:

```bash
DeepChem/environment.yml
```

Create it with:

```bash
conda env create -f DeepChem/environment.yml
conda activate deepchem-practice
python DeepChem/notebooks/day01_environment_check.py
```

If the environment already exists, update it with:

```bash
conda env update -f DeepChem/environment.yml --prune
conda activate deepchem-practice
python DeepChem/notebooks/day01_environment_check.py
```

## Concept Map

Use the TDC project as the reference point:

| TDC project | DeepChem concept to learn |
| --- | --- |
| `ADME(name="Caco2_Wang").get_split()` | MoleculeNet loaders or custom loaders |
| pandas train/valid/test DataFrames | `dc.data.Dataset` objects |
| RDKit Morgan fingerprint helper | `dc.feat` featurizers |
| manual train/valid/test split | `dc.splits` splitters |
| scikit-learn model object | DeepChem model wrappers or neural models |
| sklearn metrics | `dc.metrics.Metric` and model evaluation |

The first important DeepChem abstraction is `dc.data.Dataset`. It stores
features, labels, weights, and identifiers rather than just a table.

## Day 1 Reading Questions

1. Why should DeepChem use a separate environment?
2. What are the main objects in a DeepChem workflow?
3. What is the closest DeepChem equivalent of the TDC pandas split?
4. What should be avoided on Day 1?

## Day 1 Answers

1. Use a separate environment because DeepChem can bring heavier scientific and
   deep learning dependencies. Keeping it separate protects the completed TDC
   project and avoids Python 3.13 compatibility risk.
2. The main workflow objects are dataset, featurizer, splitter, model, metric,
   and transformer.
3. The closest equivalent is a DeepChem `Dataset` or a tuple of train, valid,
   and test `Dataset` objects returned by a loader.
4. Avoid starting with graph neural networks or performance chasing. The first
   task is reliable installation and a clear mental model.

## Day 1 Completion Criteria

Day 1 is complete when:

- the installation route is chosen;
- the environment check script exists;
- the reason for using a separate environment is documented;
- either `import deepchem as dc` works, or the blocker is clearly recorded.

Current result:

```text
Day 1 complete. DeepChem 2.8.0 imports successfully in deepchem-practice.
```
