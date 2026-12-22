"""Environment pins. Imported by ``cvvbench/__init__.py`` before anything else, so it runs before numpy is loaded.

A8 §4: one BLAS/OpenMP/numba thread and OPENBLAS_CORETYPE=Haswell. The OpenBLAS kernel choice changes trajectories at
~1e-14 relative (I-A8-1), so the pin is part of the golden-hash contract. Under the ``spawn`` start method every worker
re-imports this module before numpy, so the pins hold in workers too (FR R7).
"""
from __future__ import annotations

import os
import sys

PINS = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "NUMBA_NUM_THREADS": "1",
    "OPENBLAS_CORETYPE": "Haswell",
}

_NUMPY_WAS_LOADED = "numpy" in sys.modules
for _k, _v in PINS.items():
    os.environ[_k] = _v          # forced, not setdefault: a different value would break the golden hashes


class EnvPinError(RuntimeError):
    pass


def check(strict: bool = True) -> dict:
    """Verify the pins took effect. Returns a record for env.json. Raises EnvPinError if strict and a pin failed."""
    import numpy as np  # noqa: F401  (imported here so threadpoolctl can see its BLAS)
    from threadpoolctl import threadpool_info

    info = threadpool_info()
    problems = []
    if _NUMPY_WAS_LOADED:
        problems.append("numpy was imported before cvvbench._env; OPENBLAS_CORETYPE may not have applied")
    for lib in info:
        if lib.get("num_threads", 1) != 1:
            problems.append(f"{lib.get('internal_api')} has {lib.get('num_threads')} threads")
        if lib.get("internal_api") == "openblas":
            core = str(lib.get("architecture", ""))
            if core.lower() != "haswell":
                problems.append(f"OpenBLAS core type is {core!r}, not Haswell")
    rec = {"pins": dict(PINS), "threadpools": info, "numpy_loaded_first": _NUMPY_WAS_LOADED, "problems": problems}
    if strict and problems:
        raise EnvPinError("; ".join(problems))
    return rec


def env_record() -> dict:
    """Machine/software record written into every run directory as env.json (A8 §4)."""
    import platform
    import importlib.metadata as md

    rec = check(strict=False)
    pk = {}
    for p in ("numpy", "scipy", "pandas", "pandapower", "simbench", "numba", "llvmlite", "threadpoolctl", "pyarrow"):
        try:
            pk[p] = md.version(p)
        except md.PackageNotFoundError:
            pk[p] = None
    cpu = platform.processor()
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.startswith("model name"):
                    cpu = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    rec.update(python=sys.version, platform=platform.platform(), cpu=cpu, packages=pk)
    return rec
