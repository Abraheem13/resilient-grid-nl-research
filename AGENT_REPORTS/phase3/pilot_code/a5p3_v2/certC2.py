import numpy as np, deltaout as D, sim as SM
from f33 import *
n0 = np.linalg.norm(D.X0m, 2); I = np.eye(6); QM = SM.QCAP; PVR = SM.PV_MW/BASE
def verts(als, pvs, qss):
    out = []
    for c in SM.BANK:
        Z = SM.ZB_[c]
        for al in als:
            for pv in pvs:
                for qs in qss:
                    qmax = min(QM, np.sqrt(max((SM.S_MVA/BASE)**2-pv**2, 0))); s = (PL*al+1j*QL*al).astype(complex); s[II] -= pv+1j*qs*qmax; out.append(sens(Z, s))
    return np.array(out)/n0
def test(lab, V):
    M = np.einsum('iab,jac->ijbc', V, V); lam = np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0]; smax = np.linalg.norm(V, 2, axis=(1, 2)).max()
    print(f"{lab}: {len(V)} vertices, min lam {lam.min():.4f}, sigma_H {smax:.3f}")
    return lam.min(), smax
for als in [(0.2, 0.6, 1.0), (0.3, 0.6, 1.0)]:
    for qss in [(-1, 0, 1), (-0.5, 0, 0.5)]:
        test(f"alpha {als}, PV {{0,rated}}, q {qss}", verts(als, (0, PVR), qss))
test("alpha (0.2,0.6,1.0), PV {0,rated}, q 0 only", verts((0.2, 0.6, 1.0), (0, PVR), (0,)))
