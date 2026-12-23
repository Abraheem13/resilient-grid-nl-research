"""Per-process cache of everything a run needs that does not depend on (draw, seed, arm): A8 cut 1, build once per
worker. Feeder, configurations, one ACPlant per configuration, X0, R0, frozen vertices, profile arrays."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ..data import frozen, simbench_io
from ..grid import configs, feeders, operating
from ..plants import nominal


@dataclass
class World:
    F: object
    cfgs: list
    plants: list
    X0: np.ndarray
    R0: np.ndarray
    V: np.ndarray
    x0_norm: float
    # profile drivers (15-min) and element ratings
    prof: dict
    pv_mask: np.ndarray          # sgens subject to PV OU / clip
    pv_rating: np.ndarray        # MW rating per sgen (clip at 1.1 x rating; A5 rule)
    n_load: int


@lru_cache(maxsize=2)
def get(feeder: str) -> World:
    F = feeders.build(feeder)
    cl = configs.load(feeder)
    plants = [nominal.plant_for(F, c) for c in cl]
    P0 = plants[0]
    Lp, Lq, Gp = operating.injections(F, "mean")
    V0 = P0.solve(P0.S_from(Lp, Lq, Gp))
    X0 = P0.sens(V0, "q"); R0 = P0.sens(V0, "p")
    V = frozen.vertex_set(F.decl, X0)
    if feeder == "case33bw":
        lm, pm = simbench_io.aggregate_shapes()
        prof = dict(lm=lm[:, None], pm=pm[:, None])
        pv_mask = np.ones(len(F.net.sgen), bool)
        pv_rating = np.full(len(F.net.sgen), F.decl["pv"]["p_mw"])
    else:
        r = simbench_io._raw(simbench_io.MV_RURAL)
        Gp = np.array(r["Gp"], float); Gp[:, r["pv"]] *= F.decl["pv"]["scale"]
        prof = dict(Lp=r["Lp"], Lq=r["Lq"], Gp=Gp)
        pv_mask = r["pv"].copy()
        pv_rating = F.net.sgen.sn_mva.values.copy()           # scaled ratings (feeders.build)
    return World(F=F, cfgs=cl, plants=plants, X0=X0, R0=R0, V=V, x0_norm=float(np.linalg.norm(X0, 2)), prof=prof,
                 pv_mask=pv_mask, pv_rating=pv_rating, n_load=len(F.net.load))


@lru_cache(maxsize=2)
def library(feeder: str):
    """Declared offline AC library (IR-3) for arms with O = N_b, built once per worker; plus the multiplier
    denominators used for U1's per-tick true multipliers. Returns (Library, op labels, mult_ref)."""
    from ..grid import library as glib
    W = get(feeder)
    lib, ops = glib.build(W)
    return lib, ops, glib.mult_ref(W.F)
