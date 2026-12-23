"""Frozen external inputs (A5 vertex sets, A7 X0 pickles) located by SHA-256, never committed (ODbL-derived).

Search order: $CVVBENCH_DATA, then the Phase-3 scratchpad folders (container only; disabled by CVVBENCH_NO_FALLBACK=1).
Each file is hash-checked. Missing files: transfer them and run scripts/build_inputs.py --install (I-054).
"""
from __future__ import annotations

import hashlib
import os
import pathlib

import numpy as np

_FALLBACK = [pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3"),
             pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a7p3")]


class FrozenInputError(RuntimeError):
    pass


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def locate(name: str, digest: str | None = None) -> pathlib.Path:
    dirs = ([pathlib.Path(os.environ["CVVBENCH_DATA"])] if os.environ.get("CVVBENCH_DATA") else [])
    if not os.environ.get("CVVBENCH_NO_FALLBACK"):         # set on the workstation / CI to ignore the container paths
        dirs += _FALLBACK
    for d in dirs:
        p = d / name
        if p.exists():
            if digest is not None and sha256(p) != digest:
                raise FrozenInputError(f"{p}: SHA-256 mismatch (expected {digest[:12]}...)")
            return p
    raise FrozenInputError(f"{name} not found in {[str(d) for d in dirs]} (set CVVBENCH_DATA)")


def vertex_set(decl: dict, X0: np.ndarray) -> np.ndarray:
    """Frozen hull vertices in p.u./MVAr, shape (|V|, m, m) (D-017: case33bw 613, MV-rural x2 874)."""
    vs = decl["vertex_set"]
    V = np.load(locate(vs["file"], vs["sha256"]))
    if vs["scale"] == "x0_norm":
        V = V * np.linalg.norm(X0, 2)
    else:
        V = V * float(vs["scale"])
    if vs.get("prepend_x0"):
        V = np.concatenate([X0[None], V], 0)      # vertex 0 = X0 on every feeder (A8 cut 2 relies on it)
    else:
        # The file's vertex 0 is A5's stored copy of X0 (MV-rural: X0/||X0||, rescaled here). It must agree with the
        # X0 computed at run time to <= 1e-12 relative; it is then replaced by that X0 bit for bit, so that B0's
        # constant estimate is exactly a vertex (deviation DV-2 in the wave-1 report; change ~1e-14 relative).
        dev = np.linalg.norm(V[0] - X0, 2) / np.linalg.norm(X0, 2)
        if dev > 1e-12:
            raise FrozenInputError(f"vertex 0 differs from X0 by {dev:.2e} relative")
        V = V.copy(); V[0] = X0
    return np.ascontiguousarray(V)
