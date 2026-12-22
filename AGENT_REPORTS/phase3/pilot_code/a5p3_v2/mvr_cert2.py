# MV-rural q-densified frozen vertex set + two-set certificate (same layers as case33bw §7). X0 = A7 annual-mean AC (base).
import os, sys, numpy as np, time
os.environ.setdefault('MVR', 'x2')
import mvr_sim as M
from wolfe import Hull
B, X0, nX = M.B, M.X0, M.nX; DS, SN, QM = M.DS, M.SN, M.QM; LP, LQ, GP = M.LP, M.LQ, M.GP; I = np.eye(6)
pvm = M.L['pvmask']; t_peak = int(np.argmax(LP.sum(1))); t_rev = int(np.argmax(GP[:, pvm].sum(1) - LP.sum(1)))
def solve(b, Lp, Lq, Gp, q):
    S = M.Svec(b, Lp, Lq, Gp); S[b['dbus']] += 1j*q/b['base']; V = b['Vnl'].copy()
    for _ in range(300):
        Vn = b['Vnl'] + b['Z']@np.conj(S/V)
        if np.max(np.abs(Vn-V)) < 1e-11: break
        V = Vn
    return Vn
def qmax_of(Gp): pd = np.array([Gp[x].sum() for x in DS]); return np.minimum(QM, np.sqrt(np.maximum(SN**2-pd**2, 0)))
def X_at(n, Lp, Lq, Gp, qs): b = B[n]; q = qs*qmax_of(Gp); return M.sens(b, solve(b, Lp, Lq, Gp, q))/nX
G0 = GP.copy(); OPS = {'peak_noPV': (LP[t_peak], LQ[t_peak], np.where(pvm, 0, GP[t_peak])), 'maxrev': (LP[t_rev], LQ[t_rev], GP[t_rev]), 'mean': (LP.mean(0), LQ.mean(0), GP.mean(0))}
t0 = time.time(); V = [X0/nX]
for n in M.BANK:
    for op in OPS.values():
        for qs in (-1.0, 0.0, 1.0): V.append(X_at(n, *op, qs*np.ones(6)))
V = np.array(V); np.save(f'../VMV_{M.TAG}.npy', V); sH = np.linalg.norm(V, 2, axis=(1, 2)).max()
print(f"MV-rural {M.TAG}: |V| = {len(V)} (X0 + {len(M.BANK)} configs x 3 ops x 3 common-mode q); sigma_H {sH:.4f}; {time.time()-t0:.0f}s", flush=True)
rng = np.random.default_rng(11); D24 = [7+15*k for k in range(24)]; main = []; hold = []
for n in M.BANK:
    for d in D24[::4]:
        for hr in (3, 9, 13, 19):
            t = d*96 + hr*4
            for qs in (np.zeros(6), np.ones(6), -np.ones(6), rng.uniform(-1, 1, 6), np.sign(rng.uniform(-1, 1, 6))): main.append(X_at(n, LP[t], LQ[t], GP[t], qs))
for _ in range(2000):
    n = M.BANK[rng.integers(len(M.BANK))]; t = int(rng.integers(len(LP))); qs = rng.uniform(-1, 1, 6) if rng.random() < .5 else np.sign(rng.uniform(-1, 1, 6))
    hold.append(X_at(n, LP[t], LQ[t], GP[t], qs))
main = np.array(main); hold = np.array(hold); np.savez(f'../envMV_{M.TAG}.npz', main=main, hold=hold)
print(f"truth samples: main {len(main)}, hold-out {len(hold)}; {time.time()-t0:.0f}s", flush=True)
GR = [(rb, ab) for rb in (0.1, 0.15, 0.2, 0.25) for ab in (0.1, 0.15, 0.2)]
def two(X, W):
    lam = np.inf; con = np.zeros(len(GR))
    for k in range(0, len(X), 200):
        Mx = np.einsum('iab,jac->ijbc', W, X[k:k+200]); lam = min(lam, np.linalg.eigvalsh(0.5*(Mx+np.swapaxes(Mx, 2, 3)))[..., 0].min())
        for g, (rb, ab) in enumerate(GR): con[g] = max(con[g], np.linalg.norm(I - ab*(Mx + rb*I), 2, axis=(2, 3)).max())
    return lam, con
for lab, X in (('L1 vertex-pair', V), ('L2 main', main), ('L2 hold-out', hold)):
    lam, con = two(X, V); print(f"{lab}: lambda_min {lam:.4f}; " + '; '.join(f"({rb},{ab}) {c:.5f}" for (rb, ab), c in zip(GR, con)), flush=True)
H = Hull(V)
for lab, X in (('main', main), ('hold-out', hold)):
    d = np.array([np.linalg.norm(x - H.proj(x)[0], 2) for x in X]); print(f"exact hull exit {lab}: max {d.max():.4f} p99 {np.percentile(d,99):.4f} median {np.median(d):.5f}", flush=True)
mf = main.reshape(len(main), -1); cov = [np.sqrt(((mf - h.ravel())**2).sum(1)).min() for h in hold]
print(f"covering radius hold-out -> nearest main (Frobenius): max {max(cov):.4f} p99 {np.percentile(cov,99):.4f} median {np.median(cov):.4f}; done {time.time()-t0:.0f}s")
