"""AC annual-mean nominal X0 (A1 §A5, R3): base topology, annual-mean snapshot, q = 0, polar Jacobian."""
from __future__ import annotations

import copy

import numpy as np

from ..grid import operating
from ..grid.feeders import Feeder
from .fixed_point_ac import ACPlant


def plant_for(F: Feeder, cfg=None, t="mean") -> ACPlant:
    """ACPlant on configuration cfg, with pandapower's Ybus built at operating point t (Ybus does not depend on t)."""
    net = F.apply_config(None if cfg is None else cfg.spec)
    Lp, Lq, Gp = operating.injections(F, t)
    net.load["p_mw"] = Lp; net.load["q_mvar"] = Lq; net.sgen["p_mw"] = Gp; net.sgen["q_mvar"] = 0.0
    return ACPlant(net, F.der_buses)


def x0(F: Feeder) -> np.ndarray:
    P = plant_for(F)
    Lp, Lq, Gp = operating.injections(F, "mean")
    V = P.solve(P.S_from(Lp, Lq, Gp))
    return P.sens_q(V)
