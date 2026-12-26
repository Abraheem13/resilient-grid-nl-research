"""Per-run sustained-oscillation count and event excerpts (FR D-028 §9.10; prompts 2026-12-25_oscillation and
_oscillation_apply, A8; A6_tuning_schedules.md §10; format: A8_wave2_report.md §21.1). Owner A8.

The count is A6's `control.oscillation.OscDetector` (block version), fed once per tick with the dither-free set-point
q_c,t = q_t - d_t and Q_max,t. It is read-only: nothing here feeds back into the run, so trajectories and golden hashes
are unchanged. An event never aborts the run.

The runner calls `end_block()` at every day end (before the checkpoint), so the detector's 1440-tick block coincides
with the day; the detector's 30-value window carries over midnight and over checkpoints (`state_dict`), so a resumed
run gives the same counts and the same excerpts.

Excerpts: when a block-end flush finds new events, their start ticks are found with the same function on the same
values (`oscillation.block_flags` on the detector's carry + the block), and for each of the first MAX_EXCERPTS events
the ticks s - HALF .. s + HALF (cut at the ends of the run) are written to `osc_event_<k>.npz`. The excerpt needs
ticks after the block end; those are collected by `tick()` until s + HALF. The last HALF ticks (the 'tail') and the
open excerpts are part of the checkpoint state.
"""
from __future__ import annotations

import json
import os
import pathlib

import numpy as np

from ..control import oscillation as O
from . import checkpoint

EXCERPT_VERSION = "cvvbench-osc-excerpt-v1"
HALF = 120                    # ticks before and after the event start (prompt _oscillation_apply A8 item 1)
MAX_EXCERPTS = 20             # per run; counts are always complete, the manifest says how many were not stored
_FIELDS = ("t", "q", "d", "qmax", "ci", "Vn", "Xc", "Xh")


def excerpt_name(k: int) -> str:
    return f"osc_event_{int(k):03d}.npz"


class OscRecorder:
    """tick() once per tick, end_block() at every day end, finish() once at the end of the run (OK or aborted).
    sens(ci, Vn) -> the true m x m sensitivity of configuration ci at the solved voltage (only at excerpt ticks).
    out_dir None: nothing is written (timing runs, withheld runs); counts are still kept."""

    def __init__(self, m: int, a_d: float, sens, out_dir: pathlib.Path | None, meta: dict, step: dict):
        self.m, self.a_d, self.sens = int(m), float(a_d), sens
        self.out_dir = None if out_dir is None else pathlib.Path(out_dir)
        self.meta, self.step = meta, step
        self.det = O.OscDetector(self.m)
        self._blk: list = []                  # rows of the current block (one row per tick, _FIELDS order)
        self._tail: list = []                 # the last HALF rows before the current block
        self._pend: list = []                 # open excerpts: dict(k, s, rows)
        self._n_prev, self._ev_prev = 0, False   # detector counts / in_event at the last block end
        self.stored = 0; self.not_stored = 0; self.mismatch = 0

    # ---------------------------------------------------------------------------------------------- per tick
    def tick(self, t, q, d, qmax, ci, Vn, Xc=None, Xh=None) -> None:
        """q, d, qmax, Vn are kept by reference: the caller passes arrays it does not modify afterwards (run_one
        makes new ones every tick). Xc and Xh are copied (an arm may update its estimate in place)."""
        self.det.update(q - d, qmax)
        row = (t, q, d, qmax, ci, Vn, None if Xc is None else Xc.copy(), None if Xh is None else Xh.copy())
        self._blk.append(row)
        if self._pend:
            done = []
            for p in self._pend:
                p["rows"].append(row)
                if row[0] >= p["s"] + HALF:
                    done.append(p)
            for p in done:
                self._pend.remove(p); self._write(p, cut_after=False)

    # ---------------------------------------------------------------------------------------------- block end
    def end_block(self) -> None:
        blk = self._blk
        if not blk:
            return
        self.det.flush()
        n1, ev1 = self.det.n_osc, self.det.in_event
        dn = n1 - self._n_prev
        if dn > 0:
            hist = self._tail[-O.W:] + blk                  # = the detector's carry (last W values) + the block
            starts = []
            if len(hist) >= O.W + 1:
                V = np.array([r[1] - r[2] for r in hist])
                qbar = np.array([r[3] for r in hist]).mean(1)
                f = O.block_flags(V, qbar, self.m)          # windows ending at hist[W:]
                prev = self._ev_prev
                for i, fi in enumerate(f):
                    if fi and not prev:
                        starts.append(hist[O.W + i][0])
                    prev = bool(fi)
            if len(starts) != dn:
                self.mismatch += 1                          # recorded in the manifest; never aborts the run
            both = self._tail + blk
            pos = {r[0]: i for i, r in enumerate(both)}
            for j, s in enumerate(starts[:dn]):
                k = self._n_prev + j + 1
                if self.stored >= MAX_EXCERPTS:
                    self.not_stored += 1; continue
                self.stored += 1
                i = pos[s]
                p = dict(k=k, s=int(s), rows=list(both[max(0, i - HALF):i + HALF + 1]))
                if p["rows"][-1][0] >= s + HALF:
                    self._write(p, cut_after=False)
                else:
                    self._pend.append(p)
            self.not_stored += max(0, dn - len(starts))     # starts not found: counted, no excerpt
        self._n_prev, self._ev_prev = n1, ev1
        self._tail = (self._tail + blk)[-HALF:]
        self._blk = []

    def finish(self) -> dict:
        self.end_block()
        for p in self._pend:
            self._write(p, cut_after=True)
        self._pend = []
        return dict(n_osc=int(self.det.n_osc), n_osc_ticks=int(self.det.n_osc_ticks),
                    osc=dict(excerpts_stored=int(self.stored), excerpts_not_stored=int(self.not_stored),
                             max_excerpts=MAX_EXCERPTS, half=HALF, start_mismatch=int(self.mismatch),
                             excerpt_version=EXCERPT_VERSION, detector=_detector()))

    # ---------------------------------------------------------------------------------------------- excerpt
    def _write(self, p: dict, cut_after: bool) -> None:
        if self.out_dir is None:
            return
        rows = p["rows"]
        t = np.array([r[0] for r in rows], np.int64)
        q = np.array([r[1] for r in rows]); d = np.array([r[2] for r in rows]); qmax = np.array([r[3] for r in rows])
        qc = q - d
        box = (1.0 - self.a_d) * qmax
        arr = dict(t=t, q_c=qc, q=q, d=d, qmax=qmax, box=box, at_box=(np.abs(qc) >= box) & (box > 0),
                   config=np.array([r[4] for r in rows], np.int64),
                   X=np.array([self.sens(r[4], r[5]) for r in rows], float))
        if all(r[6] is not None for r in rows):
            arr["Xc"] = np.array([r[6] for r in rows]); arr["Xh"] = np.array([r[7] for r in rows])
        st = O.trace_stats(qc, qmax, r_gate=O.R_HAT_MIN) if len(rows) >= O.W + 1 else np.full((len(rows), 3), np.nan)
        arr["E"], arr["r_hat"], arr["R2max"] = st[:, 0], st[:, 1], st[:, 2]
        with np.errstate(invalid="ignore"):
            flag = (np.nan_to_num(st[:, 1]) >= O.R_HAT_MIN) & (np.nan_to_num(st[:, 2], nan=-1.0) >= O.R2_MIN)
        arr["flag"] = flag
        i0 = int(np.flatnonzero(t == p["s"])[0])
        i1 = i0
        while i1 + 1 < len(t) and flag[i1 + 1]:
            i1 += 1
        seg = slice(i0, i1 + 1)
        i_rmax = i0 + int(np.argmax(np.nan_to_num(st[seg, 1], nan=-1.0)))
        r2 = st[seg, 2]
        event = dict(t0=i0, t1=i1, ends_inside=bool(i1 + 1 < len(t)), i_rmax=i_rmax,
                     r_hat=float(np.nanmax(st[seg, 1])) if np.isfinite(st[seg, 1]).any() else None,
                     R2max=float(np.nanmax(r2)) if np.isfinite(r2).any() else None, ticks_in_excerpt=i1 - i0 + 1)
        meta = dict(self.meta, version=EXCERPT_VERSION, k=int(p["k"]), t_start=int(p["s"]), t_first=int(t[0]),
                    t_last=int(t[-1]), cut_before=bool(p["s"] - t[0] < HALF), cut_after=bool(cut_after), half=HALF,
                    event=event, step=self.step, detector=_detector(), consistent=bool(flag[i0]))
        arr["meta"] = np.array(json.dumps(meta, sort_keys=True, default=_jdefault))
        self.out_dir.mkdir(parents=True, exist_ok=True)
        final = self.out_dir / excerpt_name(p["k"])
        tmp = self.out_dir / f".{final.stem}.tmp.npz"
        np.savez_compressed(tmp, **arr)
        checkpoint.replace(tmp, final)

    # ---------------------------------------------------------------------------------------------- checkpoint
    def state_dict(self) -> dict:
        """Called at a block end (the block is empty): detector, tail, open excerpts, counters."""
        if self._blk:
            raise RuntimeError("OscRecorder.state_dict inside a block (call end_block first)")
        return dict(det=self.det.state_dict(), tail=_rows_state(self._tail),
                    pend={str(i): dict(k=p["k"], s=p["s"], rows=_rows_state(p["rows"])) for i, p in enumerate(self._pend)},
                    n_prev=int(self._n_prev), ev_prev=bool(self._ev_prev), stored=int(self.stored),
                    not_stored=int(self.not_stored), mismatch=int(self.mismatch))

    def load_state_dict(self, s: dict) -> None:
        d = s["det"]
        self.det.load_state_dict(dict(V=np.asarray(d["V"], float).reshape(-1, self.m),
                                      Q=np.asarray(d["Q"], float).reshape(-1, self.m), seen=d["seen"],
                                      in_event=d["in_event"], n_osc=d["n_osc"], n_osc_ticks=d["n_osc_ticks"]))
        self._tail = _rows_load(s.get("tail") or {}, self.m)
        pend = s.get("pend") or {}
        self._pend = [dict(k=int(pend[i]["k"]), s=int(pend[i]["s"]), rows=_rows_load(pend[i]["rows"], self.m))
                      for i in sorted(pend, key=int)]
        self._blk = []
        self._n_prev, self._ev_prev = int(s["n_prev"]), bool(s["ev_prev"])
        self.stored, self.not_stored, self.mismatch = int(s["stored"]), int(s["not_stored"]), int(s["mismatch"])


def _detector() -> dict:
    return dict(W=O.W, R2_MIN=O.R2_MIN, R_HAT_MIN=O.R_HAT_MIN, EPS=O.EPS, BLOCK=O.BLOCK)


def _jdefault(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    return str(x)


def _rows_state(rows: list) -> dict:
    """Rows -> checkpoint arrays (Vn per row: its length can differ between configurations)."""
    out = dict(n=len(rows))
    if not rows:
        return out
    out.update(t=np.array([r[0] for r in rows], np.int64), q=np.array([r[1] for r in rows]),
               d=np.array([r[2] for r in rows]), qmax=np.array([r[3] for r in rows]),
               ci=np.array([r[4] for r in rows], np.int64), Vn={str(i): r[5] for i, r in enumerate(rows)})
    if all(r[6] is not None for r in rows):
        out.update(Xc=np.array([r[6] for r in rows]), Xh=np.array([r[7] for r in rows]))
    return out


def _rows_load(s: dict, m: int) -> list:
    n = int(s.get("n", 0) or 0)
    if not n:
        return []
    Xc, Xh = s.get("Xc"), s.get("Xh")
    t = np.asarray(s["t"]).reshape(n); ci = np.asarray(s["ci"]).reshape(n)
    q, d, qm = (np.asarray(s[k], float).reshape(n, m) for k in ("q", "d", "qmax"))
    return [(int(t[i]), q[i].copy(), d[i].copy(), qm[i].copy(), int(ci[i]), np.asarray(s["Vn"][str(i)]),
             None if Xc is None else np.asarray(Xc, float).reshape(n, m, m)[i].copy(),
             None if Xh is None else np.asarray(Xh, float).reshape(n, m, m)[i].copy()) for i in range(n)]


def read_excerpts(run_dir, n_osc: int | None = None) -> list:
    """The run's excerpts as dicts (A5's audit_osc_event input): arrays, 'alpha', 'rho', 'event', 'meta'.
    With n_osc: a list of length n_osc, None for an event without an excerpt (events > MAX_EXCERPTS)."""
    run_dir = pathlib.Path(run_dir)
    got = {}
    for p in sorted(run_dir.glob("osc_event_*.npz")):
        with np.load(p, allow_pickle=False) as z:
            ex = {k: z[k] for k in z.files if k != "meta"}
            meta = json.loads(str(z["meta"]))
        st = meta.get("step") or {}
        ex.update(meta=meta, event=meta["event"], alpha=st.get("alpha"), rho=st.get("rho"))
        got[int(meta["k"])] = ex
    if n_osc is None:
        return [got[k] for k in sorted(got)]
    return [got.get(k) for k in range(1, int(n_osc) + 1)]
