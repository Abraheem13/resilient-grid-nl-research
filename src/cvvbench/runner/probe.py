"""Estimator probe for the diagnostics D1 to D3 (plan §A9; prompt 2026-12-25_estimator_probe, A8; A7 D-1).
Format: A8_wave2_report.md §22.1. Owner A8.

Per run of an arm with an estimate: the raw and the projected estimate at the start and end of the run, at the end of
every schedule entry (visit, window or event) and at the tick before the next one starts; for F_IV arms the hourly
smallest and largest eigenvalue of the instrument matrix S_zz. Read-only (copies and eigvalsh of a copy-free view):
nothing feeds back, so trajectories and golden hashes are unchanged. Diagnostic only: never in a code or the abstract.
"""
from __future__ import annotations

import json
import os
import pathlib

import numpy as np

from . import checkpoint

PROBE_VERSION = "cvvbench-probe-v1"
PROBE_NAME = "probe.npz"
ROLES = ("start", "visit_end", "pre_next", "end")
HOUR = 60


def probe_points(entries, first_tick: int, last_tick: int) -> dict:
    """{tick: [(role, entry index)]} for the run's ticks first_tick..last_tick (inclusive), in role order."""
    pts: dict = {}

    def add(t, role, j):
        if first_tick <= t <= last_tick:
            pts.setdefault(int(t), []).append((role, int(j)))
    add(first_tick, 0, -1)
    for j, e in enumerate(entries):
        add(int(e["t"]) - 1, 2, j - 1)                        # the tick before entry j starts (after entry j - 1)
        add(int(e["end"]) - 1, 1, j)                          # the last tick of entry j
    add(last_tick, 3, -1)
    return {t: sorted(v) for t, v in pts.items()}


class ProbeRecorder:
    """tick(t, ci, Xh, Xc, fiv) once per tick after the projection; write(status) at the end of the run.
    out_dir None: nothing is written (timing runs without a folder, withheld runs)."""

    def __init__(self, entries, first_tick: int, last_tick: int, out_dir, meta: dict):
        self.entries = entries
        self.points = probe_points(entries, first_tick, last_tick)
        self.out_dir = None if out_dir is None else pathlib.Path(out_dir)
        self.meta = meta
        self.rows: list = []          # (t, role, entry, config, X_raw, X_proj)
        self.hours: list = []         # (t, lam_min, lam_max)
        self.has_fiv = None

    def tick(self, t: int, ci: int, Xh, Xc, fiv) -> None:
        if fiv is not None and t % HOUR == 0:
            w = np.linalg.eigvalsh(fiv.Szz)
            self.hours.append((t, float(w[0]), float(w[-1])))
        if self.has_fiv is None:
            self.has_fiv = fiv is not None
        pts = self.points.get(t)
        if pts:
            Xh = np.array(Xh, float); Xc = np.array(Xc, float)
            for role, j in pts:
                self.rows.append((t, role, j, ci, Xh, Xc))

    def arrays(self) -> dict:
        m = self.rows[0][4].shape[0] if self.rows else 0
        t = np.array([r[0] for r in self.rows], np.int64)
        ent = np.array([r[2] for r in self.rows], np.int64)
        get = lambda j, k, d: self.entries[j][k] if j >= 0 else d          # noqa: E731
        out = dict(t=t, day=t // 1440, minute=t % 1440, role=np.array([r[1] for r in self.rows], np.int8), entry=ent,
                   entry_cfg=np.array([int(get(j, "cfg", -1)) for j in ent], np.int64),
                   entry_family=np.array([str(get(j, "family", "")) for j in ent], dtype="<U8"),
                   entry_kind=np.array([str(get(j, "kind", "")) for j in ent], dtype="<U8"),
                   config=np.array([r[3] for r in self.rows], np.int64),
                   X_raw=np.array([r[4] for r in self.rows], float).reshape(-1, m, m),
                   X_proj=np.array([r[5] for r in self.rows], float).reshape(-1, m, m))
        out["proj_active"] = np.array([not np.array_equal(r[4], r[5]) for r in self.rows], bool)
        if self.has_fiv:
            out.update(h_t=np.array([h[0] for h in self.hours], np.int64),
                       lam_min=np.array([h[1] for h in self.hours], float),
                       lam_max=np.array([h[2] for h in self.hours], float))
        return out

    def write(self, status: str) -> None:
        if self.out_dir is None:
            return
        arr = self.arrays()
        meta = dict(self.meta, version=PROBE_VERSION, status=status, complete=status == "OK", roles=list(ROLES),
                    instrument="S_zz" if self.has_fiv else None, n_rows=len(self.rows),
                    n_hours=len(self.hours) if self.has_fiv else 0)
        arr["meta"] = np.array(json.dumps(meta, sort_keys=True, default=str))
        self.out_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.out_dir / ".probe.tmp.npz"
        np.savez_compressed(tmp, **arr)
        checkpoint.replace(tmp, self.out_dir / PROBE_NAME)

    # ---------------------------------------------------------------------------------------------- checkpoint
    def state_dict(self) -> dict:
        s = dict(n=len(self.rows), nh=len(self.hours), has_fiv=-1 if self.has_fiv is None else int(self.has_fiv))
        if self.rows:
            s.update(t=np.array([r[0] for r in self.rows], np.int64), role=np.array([r[1] for r in self.rows], np.int64),
                     entry=np.array([r[2] for r in self.rows], np.int64),
                     config=np.array([r[3] for r in self.rows], np.int64),
                     X_raw=np.array([r[4] for r in self.rows]), X_proj=np.array([r[5] for r in self.rows]))
        if self.hours:
            s["hours"] = np.array(self.hours, float)
        return s

    def load_state_dict(self, s: dict) -> None:
        n, nh = int(s.get("n", 0) or 0), int(s.get("nh", 0) or 0)
        hf = int(s.get("has_fiv", -1))
        self.has_fiv = None if hf < 0 else bool(hf)
        self.rows = []
        if n:
            t, ro, en, cf = (np.asarray(s[k]).reshape(n) for k in ("t", "role", "entry", "config"))
            Xr, Xp = np.asarray(s["X_raw"], float), np.asarray(s["X_proj"], float)
            m = int(round((Xr.size // n) ** 0.5))
            Xr, Xp = Xr.reshape(n, m, m), Xp.reshape(n, m, m)
            self.rows = [(int(t[i]), int(ro[i]), int(en[i]), int(cf[i]), Xr[i].copy(), Xp[i].copy()) for i in range(n)]
        H = np.asarray(s["hours"], float).reshape(nh, 3) if nh else np.zeros((0, 3))
        self.hours = [(int(h[0]), float(h[1]), float(h[2])) for h in H]


def read_probe(run_dir) -> dict | None:
    """The run's probe file as a dict of arrays plus 'meta'; None when there is none ('not stored', never 0)."""
    p = pathlib.Path(run_dir) / PROBE_NAME
    if not p.exists():
        return None
    with np.load(p, allow_pickle=False) as z:
        out = {k: z[k] for k in z.files if k != "meta"}
        out["meta"] = json.loads(str(z["meta"]))
    return out
