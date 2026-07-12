# DeepChem Day 1 Learning Log

Date: 2026-06-30

## Status

| Check | Result |
| --- | --- |
| Official DeepChem install page reviewed | yes |
| Local Python environments checked | yes |
| DeepChem currently importable | yes, in `deepchem-practice` |
| Installation route selected | yes |
| New environment file created | yes |
| First conda-only install attempt | failed, documented |
| Final environment created | yes |

## Local Findings

- The base environment uses Python 3.13.9.
- The existing `tdc-practice` environment uses Python 3.10.20.
- DeepChem is not currently installed in `tdc-practice`.
- The machine is macOS arm64.
- Installing `deepchem` directly from conda-forge conflicted with Python 3.10.
- PyPI shows `deepchem==2.8.0` as available for Python 3.10.
- The final `deepchem-practice` environment uses Python 3.10.20.
- `import deepchem as dc` works and reports DeepChem version 2.8.0.

## Decision

Use a new conda environment named `deepchem-practice` from
`DeepChem/environment.yml`. Conda will install the base scientific stack, and
pip will install `deepchem==2.8.0` inside that environment.

This is better than installing into `base` because scientific ML packages often
lag behind the newest Python releases. It is also better than reusing
`tdc-practice` because the TDC benchmark project is already completed and should
remain reproducible.

## Verification

The Day 1 check script was run with:

```bash
/opt/anaconda3/envs/deepchem-practice/bin/python DeepChem/notebooks/day01_environment_check.py
```

Verified modules:

| Module | Status |
| --- | --- |
| DeepChem | installed, version 2.8.0 |
| RDKit | installed |
| numpy | installed |
| pandas | installed |
| scikit-learn | installed |

DeepChem printed warnings about missing TensorFlow, PyTorch, PyTorch Geometric,
PyTorch Lightning, and JAX. These are optional model backends for later days.
They are not required for Day 1 environment orientation.

A minimal `dc.data.NumpyDataset` smoke test also passed:

```text
dataset_shape (2, 2) (2,)
ids mol_a,mol_b
```

## What I Learned Today

DeepChem is not just another model library. Its workflow is organized around
scientific ML abstractions:

- `dc.data.Dataset` stores features, labels, weights, and IDs;
- `dc.feat` contains molecular featurizers;
- `dc.splits` provides splitters;
- `dc.models` contains model wrappers and neural models;
- `dc.metrics` standardizes evaluation.

Compared with the TDC project, DeepChem hides more workflow structure inside
library objects. This can make common molecular ML workflows faster to write,
but it also means I need to inspect the objects carefully instead of treating
them like pandas DataFrames.

## Day 1 Answer

Day 1 is about environment safety and orientation, not model performance. The
separate `deepchem-practice` environment has been created with Python 3.10, and
`import deepchem as dc` works. Day 2 can now run the first small DeepChem
tutorial.

## Useful Commands

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day01_environment_check.py
```

If the environment needs to be rebuilt or updated:

```bash
conda env update -f DeepChem/environment.yml --prune
```
