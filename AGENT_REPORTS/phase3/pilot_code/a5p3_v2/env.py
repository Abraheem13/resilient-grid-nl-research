# I-035 fix check: two-set Prop. CERT. Estimates in hull H (projected); truth X in the operating envelope E
# (34 configs x year x Q box), sampled. Exact for the sampled X: lam_min(sym(Xh^T X)) is concave in Xh and ||I-a(Xh^T X+rho I)|| convex,
# so their extrema over H are at vertices of H.
import numpy as np, pickle, time
from f33 import *
import sim as SM, deltaout as D, certC2 as C2
n0 = np.linalg.norm(D.X0m, 2); I = np.eye(6); QM = SM.QCAP
def truth(cfg, day, minute, q):
    pl, ql, pv = SM.exo(day, minute, 1); qmax = np.minimum(QM, np.sqrt(np.maximum((SM.S_MVA/BASE)**2-pv[:, 0]**2, 0)))
    s = (pl[:, 0]+1j*ql[:, 0]).astype(complex); s[II] -= pv[:, 0]+1j*q*qmax; return sens(SM.ZB_[cfg], s)
rng = np.random.default_rng(7); t0 = time.time(); main = []; hold = []
for c in SM.BANK:
    for day in range(7, 366, 15):
        for hr in (3, 9, 13, 19):
            for q in (np.zeros(6), np.ones(6), -np.ones(6), rng.uniform(-1, 1, 6), np.sign(rng.uniform(-1, 1, 6))): main.append(truth(c, day, hr*60, q))
for _ in range(4000):
    c = SM.BANK[rng.integers(len(SM.BANK))]; hold.append(truth(c, int(rng.integers(366)), int(rng.integers(1440)), rng.uniform(-1, 1, 6) if rng.random() < .5 else np.sign(rng.uniform(-1, 1, 6))))
main = np.array(main)/n0; hold = np.array(hold)/n0; print(f"truth samples: main {len(main)}, hold-out {len(hold)} ({time.time()-t0:.0f}s)")
hulls = {'A (A6/A7, 110)': D.VA/n0, 'B (G2 bank, 374)': D.VB/n0, 'C (densified, 612)': C2.verts((0.2, 0.6, 1.0), (0, SM.PV_MW/BASE), (-1, 0, 1))}
def stats(V, X, rho, a):
    lam = np.inf; con = 0
    for k in range(0, len(X), 500):
        M = np.einsum('iab,jac->ijbc', V, X[k:k+500])
        lam = min(lam, np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min())
        if a is not None: con = max(con, np.linalg.norm(I - a*(M + rho*I), 2, axis=(2, 3)).max())
    return lam, con
out = {}
for h, V in hulls.items():
    lm, _ = stats(V, main, 0, None); lh, _ = stats(V, hold, 0, None)
    print(f"hull {h}: min over vertices x truth samples lambda_min(sym) = {lm:.4f} (hold-out {lh:.4f}) -> rho_bar needed > {-min(lm, lh):.4f}")
    for rb in (0.0884, 0.1, 0.12):
        for ab in (0.05, 0.1, 0.113):
            _, cm = stats(V, main, rb, ab); _, ch = stats(V, hold, rb, ab); out[(h, rb, ab)] = (cm, ch)
            print(f"   rho_bar={rb} alpha_bar={ab}: max ||I-alpha(Xh^T X+rho I)|| main {cm:.5f}, hold-out {ch:.5f}")
pickle.dump(out, open('../env.pkl', 'wb'))
