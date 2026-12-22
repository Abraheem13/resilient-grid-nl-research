"""Projection onto the certified hull H = conv(V) (A1 §A5 item 1; D-017; FR Gate 3 §3 item 10).

The two algorithm files are kept BYTE-IDENTICAL to the ratified versions (their SHA-256 is in the freeze manifest):
- wolfe2.py v2  SHA-256 47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a (A5-ratified, conditions (a), (b))
- wolfe3.py     SHA-256 7f498a10b9986b8fedf309369adc960c024489e19a4348c57570c81cd224c6dc (A8 cut 3; used ONLY if A5
                ratifies it before the timing checkpoint, D-019 item C4)
Run-time setting: abst = 1e-6 * ||X0||_2; certificate quantities use tight mode (abst = 0) offline only.
"""
from __future__ import annotations

import hashlib
import pathlib

import numpy as np

from . import wolfe2, wolfe3

FROZEN_SHA = {
    "wolfe2": "47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a",
    "wolfe3": "7f498a10b9986b8fedf309369adc960c024489e19a4348c57570c81cd224c6dc",
}
_HERE = pathlib.Path(__file__).resolve().parent
RATIFIED = {"wolfe2"}          # wolfe3 joins this set only when A5's ratification is logged (D-019); see select()


def file_sha(method: str) -> str:
    return hashlib.sha256((_HERE / f"{method}.py").read_bytes()).hexdigest()


def verify(method: str) -> None:
    if file_sha(method) != FROZEN_SHA[method]:
        raise RuntimeError(f"{method}.py differs from the frozen file (SHA-256 mismatch)")


class Projector:
    """Warm-started Wolfe projection with the run-time state (S, w) exposed for checkpoints (A8 §2.1)."""

    def __init__(self, vertices: np.ndarray, x0_norm: float, method: str = "wolfe2", abst_rel: float = 1e-6,
                 allow_unratified: bool = False):
        if method not in FROZEN_SHA:
            raise ValueError(method)
        if method not in RATIFIED and not allow_unratified:
            raise PermissionError(f"{method} is not ratified by A5 (D-019 C4); pass allow_unratified only in tests/timing")
        verify(method)
        mod = wolfe2 if method == "wolfe2" else wolfe3
        self.method = method
        self.V = np.ascontiguousarray(vertices, dtype=float)
        self.H = mod.Hull(self.V, x0_norm, abst_rel=abst_rel)
        self.n_calls = 0

    def __call__(self, X: np.ndarray) -> np.ndarray:
        Xc, S, w = self.H.proj(X)
        self.n_calls += 1
        return Xc

    @property
    def active(self):
        return (self.H.S, self.H.w)

    @property
    def counters(self) -> dict:
        return dict(calls=self.H.ncall, nonconverged=self.H.nfail, kkt_restarts=self.H.nrestart)

    def state_dict(self) -> dict:
        S, w = self.H.S, self.H.w
        return {"S": None if S is None else np.asarray(S, dtype=np.int64), "w": None if w is None else np.asarray(w, float),
                "ncall": self.H.ncall, "nfail": self.H.nfail, "nrestart": self.H.nrestart}

    def load_state_dict(self, st: dict) -> None:
        self.H.S = None if st["S"] is None else [int(i) for i in st["S"]]
        self.H.w = None if st["w"] is None else np.asarray(st["w"], float)
        self.H.ncall, self.H.nfail, self.H.nrestart = int(st["ncall"]), int(st["nfail"]), int(st["nrestart"])
