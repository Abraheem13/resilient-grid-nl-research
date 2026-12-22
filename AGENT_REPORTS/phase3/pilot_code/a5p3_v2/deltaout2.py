# I-035 (case33bw): hull C = per config {alpha in .2,.6,1.0} x {PV 0, rated} x {common-mode q -Qmax,0,+Qmax} (18 vertices/config, 612 total).
# Truth samples: 34 configs x 24 days x 4 hours x 4 q modes (0, +Qmax, -Qmax, uniform random box). Distances (spectral) to:
#  A = A6/A7 110-vertex hull (full projection); Bk = my G2 bank vertices of the same config (11); Ck = new vertices of the same config (18).
#  (Bk, Ck distances are upper bounds of the distance to the full hulls B, C.)
import sys, pickle, numpy as np, time
from multiprocessing import Pool
from f33 import *
import sim as SM, deltaout as D
QM = SM.QCAP; PVR = SM.PV_MW/BASE
def vC(cfg):
    Z = SM.ZB_[cfg]; out = []
    for al in (0.2, 0.6, 1.0):
        for pv in (0.0, PVR):
            for qs in (-1, 0, 1):
                qmax = min(QM, np.sqrt(max((SM.S_MVA/BASE)**2-pv**2, 0)))
                s = (PL*al+1j*QL*al).astype(complex); s[II] -= pv+1j*qs*qmax; out.append(sens(Z, s))
    return np.array(out)
VC = {c: vC(c) for c in SM.BANK}
VBk = {c: SM.SB[SM.NAMES.index(c)] for c in SM.BANK}
def dsub(X, V, it=3000):
    Vf = V.reshape(len(V), -1); G = Vf@Vf.T; L = np.linalg.eigvalsh(G)[-1]; b = Vf@X.ravel(); lam = np.full(len(Vf), 1/len(Vf)); y = lam.copy(); tk = 1.0
    for k in range(it):
        ln = D.proj_simplex(y-(G@y-b)/L); tn = (1+np.sqrt(1+4*tk*tk))/2; y = ln+(tk-1)/tn*(ln-lam); lam, tk = ln, tn
    return np.linalg.norm(X-(lam@Vf).reshape(6, 6), 2)
def job(a):
    cfg, day, hr, qm, seed = a; rng = np.random.default_rng(seed); pl, ql, pv = SM.exo(day, hr*60, 1)
    qmax = np.minimum(QM, np.sqrt(np.maximum((SM.S_MVA/BASE)**2-pv[:, 0]**2, 0)))
    q = {'0': 0*qmax, '+': qmax, '-': -qmax, 'r': rng.uniform(-1, 1, 6)*qmax}[qm]
    s = (pl[:, 0]+1j*ql[:, 0]).astype(complex); s[II] -= pv[:, 0]+1j*q; X = sens(SM.ZB_[cfg], s)
    return cfg, day, hr, qm, D.dist(X, 'A', 1500), dsub(X, VBk[cfg]), dsub(X, VC[cfg])
if __name__ == '__main__':
    J = []; sd = 0
    for c in SM.BANK:
        for day in range(7, 366, 15):
            for hr in (3, 9, 13, 19):
                for qm in ('0', '+', '-', 'r'): J.append((c, day, hr, qm, sd)); sd += 1
    t0 = time.time(); print(len(J), 'samples', flush=True)
    with Pool(int(sys.argv[1])) as p: R = p.map(job, J, chunksize=16)
    pickle.dump(dict(R=R, VC=VC), open('../deltaout2.pkl', 'wb')); print('done %.0f s' % (time.time()-t0), flush=True)
