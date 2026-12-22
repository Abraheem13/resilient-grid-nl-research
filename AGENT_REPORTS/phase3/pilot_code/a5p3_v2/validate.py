import numpy as np, pandapower as pp, pandapower.networks as pn, warnings, itertools; warnings.filterwarnings('ignore')
from f33 import *
def pp_case(lines, lf, pv, q):
    net = pn.case33bw(); net.line.in_service = False; net.line.loc[list(lines), 'in_service'] = True
    net.load.p_mw *= lf; net.load.q_mvar *= lf
    for c, j in enumerate(INV): pp.create_sgen(net, j, p_mw=pv[c]*BASE, q_mvar=q[c]*BASE)
    pp.runpp(net, tolerance_mva=1e-11, max_iteration=50); return net.res_bus.vm_pu.values[1:]
rng = np.random.default_rng(1); worst = 0; R,_u = restoration_configs(); cfgs = list(TOPO_II.values()) + [c[2] for c in R[::4]]
for lines in cfgs:
    Z, _ = zmat(lines)
    for lf in (0.3, 1.0):
        pv = rng.uniform(0, 0.065, 6); q = rng.uniform(-0.03, 0.03, 6)
        s = (PL*lf + 1j*QL*lf).astype(complex); s[II] -= pv + 1j*q
        e = np.abs(np.abs(pf(Z, s[:, None])[:, 0]) - pp_case(lines, lf, pv, q)).max(); worst = max(worst, e)
print(f"max |V_ours - V_pandapower| over {len(cfgs)} configs x 2 loads with random PV/Q: {worst:.2e} pu")
