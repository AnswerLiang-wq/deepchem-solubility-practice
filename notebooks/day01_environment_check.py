"""Day 1 environment check for the DeepChem practice track."""

from __future__ import annotations

import importlib.util
import platform
import sys


def module_status(module_name: str) -> str:
    """Return a compact installed/missing status for a Python module."""
    return "installed" if importlib.util.find_spec(module_name) else "missing"


def main() -> int:
    print("DeepChem Day 1 Environment Check")
    print("=" * 36)
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")
    print(f"Machine: {platform.machine()}")
    print()

    for module_name in ["deepchem", "rdkit", "numpy", "pandas", "sklearn"]:
        print(f"{module_name:>8}: {module_status(module_name)}")

    print()
    if module_status("deepchem") == "missing":
        print("DeepChem import: missing")
        print("Next step: conda env create -f DeepChem/environment.yml")
        return 0

    import deepchem as dc

    print(f"DeepChem import: ok, version {dc.__version__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
