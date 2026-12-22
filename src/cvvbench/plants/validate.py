"""AC validation against pandapower Newton-Raphson (A8 §3; FR1-8). Acceptance: max |dV| <= 1e-8 p.u. and
max |d theta| <= 1e-8 rad at every check."""
from __future__ import annotations

import numpy as np

from ..grid import operating
from ..grid.feeders import Feeder
from .fixed_point_ac import ACPlant


def check_point(F: Feeder, cfg, t, q_der=None) -> dict:
    """Solve one configuration x operating point x DER-Q setting with both solvers; return the deviations."""
    import pandapower as pp
    net = F.apply_config(None if cfg is None else cfg.spec)
    Lp, Lq, Gp = operating.injections(F, t)
    net.load["p_mw"] = Lp; net.load["q_mvar"] = Lq; net.sgen["p_mw"] = Gp; net.sgen["q_mvar"] = 0.0
    P = ACPlant(net, F.der_buses)
    q = np.zeros(len(F.der_buses)) if q_der is None else np.asarray(q_der, float)
    S = P.S_from(Lp, Lq, Gp, q_der=q)
    Vn = P.solve(S)
    # reference: the same injection with the DER Q placed on the first sgen of each DER inverter
    for i, ix in enumerate(F.der_sgens):
        net.sgen.at[ix[0], "q_mvar"] = net.sgen.at[ix[0], "q_mvar"] + q[i]
    pp.runpp(net, tolerance_mva=1e-10, max_iteration=50)
    Vpp = net._ppc["internal"]["V"]
    dv = np.max(np.abs(np.abs(Vn) - np.abs(Vpp[P.nr])))
    da = np.max(np.abs(np.angle(Vn) - np.angle(Vpp[P.nr])))
    return dict(dv=float(dv), dtheta=float(da), resid=P.balance_residual(Vn, S))


def fd_sens(F: Feeder, cfg, t, h=1e-4) -> np.ndarray:
    """d|V_der|/dQ_der by pandapower central finite differences (+-h MVAr), the A8 §3 independent reference."""
    import pandapower as pp
    m = len(F.der_buses); X = np.zeros((m, m))
    Lp, Lq, Gp = operating.injections(F, t)
    for j in range(m):
        vs = []
        for sgn in (+1, -1):
            net = F.apply_config(None if cfg is None else cfg.spec)
            net.load["p_mw"] = Lp; net.load["q_mvar"] = Lq; net.sgen["p_mw"] = Gp; net.sgen["q_mvar"] = 0.0
            net.sgen.at[F.der_sgens[j][0], "q_mvar"] = sgn * h
            pp.runpp(net, tolerance_mva=1e-10, max_iteration=50)
            vs.append(net.res_bus.vm_pu.loc[F.der_buses].values)
        X[:, j] = (vs[0] - vs[1]) / (2 * h)
    return X
