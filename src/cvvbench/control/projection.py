"""Projection onto the certified hull H = conv(V) (A1 §A5 item 1; D-017; FR Gate 3 §3 item 10).

The two algorithm files are kept BYTE-IDENTICAL to the ratified versions (their SHA-256 is in the freeze manifest):
- wolfe2.py v2  SHA-256 47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a (A5-ratified, conditions (a), (b))
- wolfe3.py     SHA-256 7f498a10b9986b8fedf309369adc960c024489e19a4348c57570c81cd224c6dc (A8 cut 3; RATIFIED by A5 for
                the two frozen vertex sets only, D-021 / A5 §14.9(c))
Run-time setting: abst = 1e-6 * ||X0||_2; certificate quantities use tight mode (abst = 0) offline only.

D-021 conditions, enforced here and in scripts/run_timing.py:
- wolfe3 runs only on a vertex set whose file SHA-256 is in WOLFE3_RATIFIED_SETS (a changed set needs A5's test again);
- cap hits are counted in every run: `cap_hits` = calls whose first (warm) Wolfe pass stopped at its iteration cap
  (counted by a transparent wrapper around the module's `wolfe`; the frozen files are not edited), `nonconverged` =
  A5's count (cap hit again after the cold retry or restart);
- any wolfe3 cap hit (either counter) at the 7-day timing checkpoint reverts every arm to wolfe2 v2 (run_timing.py).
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
RATIFIED = {"wolfe2", "wolfe3"}   # wolfe3: D-021 (A5 §14.9(c)), restricted to WOLFE3_RATIFIED_SETS
WOLFE3_RATIFIED_SETS = {
    "dc5fb111b50364fc25c777462c2e213911d21121a791fb79029dc6029211cde4",   # VC612.npy (case33bw, + X0 = 613)
    "b808ea2dcaf7840243a92c78443b6a7fba62101bbf2ca8c0520a19f8a095f7b3",   # VMV_mvr_x2.npy (874)
}
DEFAULT_METHOD = "wolfe3"         # cut 3 enabled (D-021); run_timing.py writes the checkpoint decision (revert rule)
_CAP = {"first": 0}


def _counting(fn):
    """Transparent wrapper: count warm/first passes (itmax = 500, the default) that end unconverged."""
    def wolfe(P, S=None, w=None, tol=1e-12, abst=0.0, itmax=500):
        out = fn(P, S, w, tol, abst, itmax)
        if itmax == 500 and not out[4]:
            _CAP["first"] += 1
        return out
    wolfe.__wrapped__ = fn
    return wolfe


for _m in (wolfe2, wolfe3):
    if not hasattr(_m.wolfe, "__wrapped__"):
        _m.wolfe = _counting(_m.wolfe)


def file_sha(method: str) -> str:
    return hashlib.sha256((_HERE / f"{method}.py").read_bytes()).hexdigest()


def verify(method: str) -> None:
    if file_sha(method) != FROZEN_SHA[method]:
        raise RuntimeError(f"{method}.py differs from the frozen file (SHA-256 mismatch)")


class Projector:
    """Warm-started Wolfe projection with the run-time state (S, w) exposed for checkpoints (A8 §2.1)."""

    def __init__(self, vertices: np.ndarray, x0_norm: float, method: str = "wolfe2", abst_rel: float = 1e-6,
                 allow_unratified: bool = False, vertex_set_sha: str | None = None):
        if method not in FROZEN_SHA:
            raise ValueError(method)
        if method not in RATIFIED and not allow_unratified:
            raise PermissionError(f"{method} is not ratified by A5; pass allow_unratified only in tests/timing")
        if method == "wolfe3" and vertex_set_sha not in WOLFE3_RATIFIED_SETS and not allow_unratified:
            raise PermissionError("wolfe3 is ratified only for the frozen vertex sets (D-021); this set needs A5's test")
        verify(method)
        mod = wolfe2 if method == "wolfe2" else wolfe3
        self.method = method
        self.V = np.ascontiguousarray(vertices, dtype=float)
        self.H = mod.Hull(self.V, x0_norm, abst_rel=abst_rel)
        self.n_calls = 0
        self.cap_hits = 0

    def __call__(self, X: np.ndarray) -> np.ndarray:
        c0 = _CAP["first"]
        Xc, S, w = self.H.proj(X)
        self.cap_hits += _CAP["first"] - c0
        self.n_calls += 1
        return Xc

    @property
    def active(self):
        return (self.H.S, self.H.w)

    @property
    def counters(self) -> dict:
        return dict(calls=self.H.ncall, nonconverged=self.H.nfail, kkt_restarts=self.H.nrestart, cap_hits=self.cap_hits)

    def state_dict(self) -> dict:
        S, w = self.H.S, self.H.w
        return {"S": None if S is None else np.asarray(S, dtype=np.int64), "w": None if w is None else np.asarray(w, float),
                "ncall": self.H.ncall, "nfail": self.H.nfail, "nrestart": self.H.nrestart, "cap_hits": self.cap_hits}

    def load_state_dict(self, st: dict) -> None:
        self.H.S = None if st["S"] is None else [int(i) for i in st["S"]]
        self.H.w = None if st["w"] is None else np.asarray(st["w"], float)
        self.H.ncall, self.H.nfail, self.H.nrestart = int(st["ncall"]), int(st["nfail"]), int(st["nrestart"])
        self.cap_hits = int(st.get("cap_hits", 0))
