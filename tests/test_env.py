"""Step 1: environment pins and lock file."""
import pathlib
import subprocess
import sys

import cvvbench._env as env

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_pins_effective():
    rec = env.check(strict=True)          # raises if any BLAS pool has >1 thread or OpenBLAS is not Haswell
    assert rec["pins"]["OPENBLAS_CORETYPE"] == "Haswell"


def test_pins_hold_in_spawned_worker():
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(1) as pool:
        rec = pool.apply(_worker_check)
    assert rec == []


def _worker_check():
    import cvvbench._env as e
    return e.check(strict=False)["problems"]


def test_import_numpy_first_is_detected():
    code = "import numpy, cvvbench._env as e; print(e.check(strict=False)['numpy_loaded_first'])"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
    assert out == "True"


def test_lock_matches_pyproject():
    """Every exact pin in pyproject.toml appears with that version in uv.lock."""
    import re
    import tomllib
    pj = tomllib.loads((ROOT / "pyproject.toml").read_text())
    lock = (ROOT / "uv.lock").read_text()
    for dep in pj["project"]["dependencies"]:
        name, ver = dep.split("==")
        pat = rf'name = "{re.escape(name.lower())}"\nversion = "{re.escape(ver)}"'
        assert re.search(pat, lock, flags=re.I), f"{name}=={ver} not in uv.lock"
