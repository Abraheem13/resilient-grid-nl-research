# Truth-in-hull over a full closed-loop year (base topology, K2 run conditions): arms B0 (X0) and U2 (projected true X), exact Wolfe.
# delta_out(t) = ||X_true(t) - Pi_H X_true(t)||_2 / ||X0||_2 every minute for U2's operating point, every 15 min for B0's.
import sys, os, numpy as np, pickle, time
import sim2 as S
from f33 import *
def day_run(day, seed=300):
    ss = np.random.SeedSequence([seed, day]); rl, rp, rn, rd = [np.random.default_rng(s) for s in ss.spawn(4)]
    n = 1440; pl, ql, pv = S.exo(day, 0, n, rl, rp); noise = 2e-3*rn.standard_normal((n, 6)); dith = rd.uniform(-1, 1, (n, 6))*S.AD
    Z = S.ZB_['T0 base']; qc = np.zeros((6, 2)); Hu = S.Hull(S.VH); Hb = S.Hull(S.VH); Vw = None; dU = np.zeros(n); dB = []; J = np.zeros((n, 2))
    for t in range(n):
        pvt = pv[:, t]; qmax = np.minimum(S.QCAP, np.sqrt(np.maximum((S.S_MVA/BASE)**2-pvt**2, 0)))
        q = np.clip(qc + (dith[t]*qmax)[:, None], -qmax[:, None], qmax[:, None])
        s = np.repeat((pl[:, t]+1j*ql[:, t])[:, None], 2, 1).astype(complex); s[II] -= pvt[:, None] + 1j*q
        Vw = pf(Z, s, Vw); vi = np.abs(Vw)[II]; J[t] = 0.5*((vi-1)**2).sum(0) + 0.5*S.RHO*(q**2).sum(0)
        Xt = sens(Z, s[:, 1]); P = Hu.proj(Xt)[0]; dU[t] = np.linalg.norm(Xt-P, 2)/S.N0
        if t % 15 == 0: Xb = sens(Z, s[:, 0]); dB.append(np.linalg.norm(Xb-Hb.proj(Xb)[0], 2)/S.N0)
        meas = vi + noise[t][:, None]; Xh = np.stack([S.X0, P])
        g = np.einsum('mji,jm->im', Xh, meas-1) + S.RHO*qc; qc = np.clip(qc - S.ALPHA*g, -qmax[:, None], qmax[:, None])
    return day, dU, np.array(dB), J.sum(0)
if __name__ == '__main__':
    from multiprocessing import Pool
    t0 = time.time()
    with Pool(int(os.environ.get('NP', '1'))) as p: R = p.map(day_run, range(366), chunksize=8)
    dU = np.concatenate([r[1] for r in R]); dB = np.concatenate([r[2] for r in R])
    pickle.dump(R, open(f'../yr_rb{S.RHOB:g}.pkl', 'wb'))
    for nm, d in (('U2 arm, every minute', dU), ('B0 arm, every 15 min', dB)):
        print(f"{nm}: n={len(d)}; delta_out max {d.max():.4f} p99.9 {np.percentile(d,99.9):.4f} p99 {np.percentile(d,99):.4f} median {np.median(d):.5f}; frac > 1e-6: {(d>1e-6).mean():.3f}; frac > 0.01: {(d>0.01).mean():.4f}")
    k = int(np.argmax(dU)); print('worst minute: day %d minute %d' % (k//1440, k % 1440)); print('done %.0f s' % (time.time()-t0))
