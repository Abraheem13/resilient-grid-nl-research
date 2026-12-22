"""SimBench access. Everything SimBench-derived is rebuilt at run time from the pinned wheel (ODbL; never committed).

Profiles are kept in memory per process (A8 cut 1: build once per worker). The 2016 profiles are 15-min (35,136 steps).
"""
from __future__ import annotations

import copy
from functools import lru_cache

import numpy as np

MV_RURAL = "1-MV-rural--0-sw"
PV_TYPES = ("lv_RES", "PV_MV")


@lru_cache(maxsize=4)
def _raw(code: str):
    import simbench as sb
    net = sb.get_simbench_net(code)
    prof = sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    out = dict(net=net,
               Lp=np.ascontiguousarray(prof[("load", "p_mw")].values, dtype=float),
               Lq=np.ascontiguousarray(prof[("load", "q_mvar")].values, dtype=float),
               Gp=np.ascontiguousarray(prof[("sgen", "p_mw")].values, dtype=float),
               pv=net.sgen.type.isin(PV_TYPES).values.copy())
    for k in ("Lp", "Lq", "Gp", "pv"):
        out[k].setflags(write=False)
    return out


def mv_rural() -> dict:
    """net (deep copy, safe to modify), Lp/Lq/Gp absolute 15-min profiles (read-only), pv mask over sgens."""
    r = _raw(MV_RURAL)
    d = dict(r); d["net"] = copy.deepcopy(r["net"])
    return d


def aggregate_shapes() -> tuple[np.ndarray, np.ndarray]:
    """case33bw drivers (A1 §A3.1): normalised MV-rural aggregate load and aggregate lv_RES+PV_MV, each / its peak."""
    r = _raw(MV_RURAL)
    L = r["Lp"].sum(1); P = r["Gp"][:, r["pv"]].sum(1)
    return L / L.max(), P / P.max()
