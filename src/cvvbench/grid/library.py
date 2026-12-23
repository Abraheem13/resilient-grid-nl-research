"""Declared offline AC library (A1 §A7 "Library and budget knobs"; A6 §3.5; interface request IR-3).

Builds `estimators.common.Library` (A6's container; this module only fills it) from the frozen configuration lists and
configs/feeders/<feeder>_library.yaml, on the AC plant of each configuration, q = 0:

  case33bw   rule g1_vertices, N_b = 110: 10 family-(i) base snapshots (A7's 8 k-means representatives, peak load
             without PV, maximum reverse flow), X0 (annual mean), 5 (ii) x 3 operating points, 28 (iii) x 3 operating
             points (peak_nopv, max_reverse, mean) - A6 §2.3 / §6.2, A7 G1 `fam12.py`/`fam3.py`.
  mvrural_x2 rule one_per_config, N_b = 97: base + 7 (ii) + 89 (iii) at the annual-mean snapshot (reading RL-1).

Per entry: theta_j = [X_j, R_j] (m x 2m; X = d|V|/dQ p.u./MVAr, R = d|V|/dP p.u./MW), the configuration index
(configs.load order), the observable features (mean p_i/S_i, mean DER |V| - 1) and the true (load, PV) multipliers
(aggregate load / its annual profile peak, aggregate PV / its annual profile peak), which U1 compares with
`runner`'s per-tick multipliers computed by the same function. Nothing here is written to disk (ODbL).
"""
from __future__ import annotations

import numpy as np
import yaml

from . import operating
from .feeders import CONFIG_DIR


def decl(feeder: str) -> dict:
    return yaml.safe_load((CONFIG_DIR / f"{feeder}_library.yaml").read_text())


def mult_ref(F) -> tuple[float, float]:
    """Denominators of the (load, PV) multipliers: annual peak of the aggregate profile load and PV (15-min)."""
    from ..data import simbench_io
    if F.name == "case33bw":
        return float(F.net.load.p_mw.values.sum()), float(F.decl["pv"]["p_mw"] * len(F.net.sgen))
    r = simbench_io._raw(simbench_io.MV_RURAL)
    s = F.decl["pv"]["scale"]
    return float(r["Lp"].sum(1).max()), float(s * r["Gp"][:, r["pv"]].sum(1).max())


def multipliers(Lp, Gp, pv_mask, ref) -> np.ndarray:
    """True (load, PV) multipliers of one operating point; Lp, Gp element injections (MW). Also used per tick."""
    return np.array([float(np.sum(Lp)) / ref[0], float(np.sum(np.asarray(Gp)[pv_mask])) / ref[1]])


def _ops(F, d) -> list:
    tr = d["max_reverse"]
    m = {"peak_nopv": "peak_nopv", "max_reverse": tr, "mean": "mean"}
    return [m[o] for o in d["ops"]]


def entries(F, cfgs, d) -> list:
    """(config index, operating point) per library entry, in the frozen order."""
    excl = set(d.get("exclude") or [])
    out = []
    if d["rule"] == "g1_vertices":
        out += [(0, int(t)) for t in d["family_i_snapshots"]] + [(0, "peak_nopv"), (0, d["max_reverse"]), (0, "mean")]
        for c in cfgs:
            if c.family in ("ii", "iii"):
                out += [(c.index, t) for t in _ops(F, d)]
    elif d["rule"] == "one_per_config":
        out += [(c.index, t) for c in cfgs for t in _ops(F, d)]
    else:
        raise ValueError(d["rule"])
    out = [e for e in out if e[0] not in excl]
    if not excl and len(out) != d["n_b"]:
        raise AssertionError(f"{F.name}: library has {len(out)} entries, declared N_b = {d['n_b']}")
    return out


def build(W, d: dict | None = None):
    """Library for the world W (runner.world.World)."""
    from ..estimators.common import Library
    F = W.F; d = d or decl(F.name)
    ref = mult_ref(F)
    pv_mask = W.pv_mask
    th, cf, ft, mu, ops = [], [], [], [], []
    for ci, t in entries(F, W.cfgs, d):
        P = W.plants[ci]
        Lp, Lq, Gp = operating.injections(F, t)
        V = P.solve(P.S_from(Lp, Lq, Gp))
        th.append(np.hstack([P.sens(V, "q"), P.sens(V, "p")]))
        pd = operating.p_der(F, Gp)
        ft.append([float(np.mean(pd / F.S)), float(np.mean(P.vm_der(V) - 1.0))])
        mu.append(multipliers(Lp, Gp, pv_mask, ref))
        cf.append(ci); ops.append(str(t))
    lib = Library(thetas=np.ascontiguousarray(th), cfg=np.asarray(cf, int), feat=np.asarray(ft), mult=np.asarray(mu),
                  base_cfg=0)
    for a in (lib.thetas, lib.cfg, lib.feat, lib.mult):
        a.setflags(write=False)
    return lib, ops
