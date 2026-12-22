"""Operating points (element-level injections) for a feeder at a 15-min profile index, and the AC nominal X0.

case33bw (A1 §A3.1): every load = base load x normalised aggregate MV-rural load; every author-added PV =
0.65 MW x normalised aggregate PV. MV-rural x2: absolute SimBench element profiles, PV-type sgens x 2.
"""
from __future__ import annotations

import numpy as np

from ..data import simbench_io
from .feeders import Feeder


def n_steps15(F: Feeder) -> int:
    return simbench_io._raw(simbench_io.MV_RURAL)["Lp"].shape[0]


def injections(F: Feeder, t) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(Lp, Lq, Gp) per load / sgen element, MW / MVAr. t: int 15-min index, 'mean', or 'peak_nopv'."""
    if F.name == "case33bw":
        lm, pm = simbench_io.aggregate_shapes()
        L0p = F.net.load.p_mw.values; L0q = F.net.load.q_mvar.values
        if t == "mean":
            a, b = lm.mean(), pm.mean()
        elif t == "peak_nopv":
            a, b = lm.max(), 0.0
        else:
            a, b = lm[t], pm[t]
        return L0p * a, L0q * a, np.full(len(F.net.sgen), F.decl["pv"]["p_mw"] * b)
    r = simbench_io._raw(simbench_io.MV_RURAL)
    s = F.decl["pv"]["scale"]
    if t == "mean":
        Lp, Lq, G = r["Lp"].mean(0), r["Lq"].mean(0), r["Gp"].mean(0).copy()
    elif t == "peak_nopv":
        tp = int(np.argmax(r["Lp"].sum(1)))
        Lp, Lq, G = r["Lp"][tp], r["Lq"][tp], r["Gp"][tp].copy(); G[r["pv"]] = 0.0
    else:
        Lp, Lq, G = r["Lp"][t], r["Lq"][t], r["Gp"][t].copy()
    G = np.array(G, dtype=float); G[r["pv"]] *= s
    return np.array(Lp, float), np.array(Lq, float), G


def p_der(F: Feeder, Gp: np.ndarray) -> np.ndarray:
    """Active PV injection per DER inverter (MW), for the Q limit and the regression signal p_t."""
    return np.array([Gp[ix].sum() for ix in F.der_sgens])


def special_points(F: Feeder) -> dict:
    """Peak load without PV, maximum reverse flow and annual mean (A8 §3 coverage)."""
    if F.name == "case33bw":
        lm, pm = simbench_io.aggregate_shapes()
        tot = lm * F.net.load.p_mw.values.sum() - pm * F.decl["pv"]["p_mw"] * len(F.der_buses)
    else:
        r = simbench_io._raw(simbench_io.MV_RURAL)
        tot = r["Lp"].sum(1) - F.decl["pv"]["scale"] * r["Gp"][:, r["pv"]].sum(1)
    return {"peak_nopv": "peak_nopv", "max_reverse": int(np.argmin(tot)), "mean": "mean"}
