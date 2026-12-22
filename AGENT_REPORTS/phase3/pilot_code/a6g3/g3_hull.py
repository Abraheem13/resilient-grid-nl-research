# A6 Gate 3 check (no learning arm is run). Where do estimates of the learning arms land relative to the frozen hull,
# and what does wolfe2 cost there? Synthetic estimator outputs only: truth + noise, convex read-outs of truths.
import sys, io, contextlib, time, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a6g3/code')
sys.path.insert(0, '/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase3/pilot_code/a8p3_v2')
from wolfe2 import Hull
with contextlib.redirect_stdout(io.StringIO()):
    import sim as SM, deltaout as D
    from f33 import sens, BASE, II
rng = np.random.default_rng(20261222)
n0 = np.linalg.norm(D.X0m, 2); QM = SM.QCAP
def truth(cfg, day, minute, q):   # same construction as A5 env_gen.truth
    pl, ql, pv = SM.exo(day, minute, 1); qmax = np.minimum(QM, np.sqrt(np.maximum((SM.S_MVA/BASE)**2-pv[:, 0]**2, 0)))
    s = (pl[:, 0]+1j*ql[:, 0]).astype(complex); s[II] -= pv[:, 0]+1j*q*qmax; return sens(SM.ZB_[cfg], s)/n0
V33 = np.vstack([np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/VC612.npy'), (D.X0m/n0)[None]])
VMV = np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/VMV_mvr_x2.npy')
EMV = np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/envMV_x2.npz')
def affdim(V):
    F = V.reshape(len(V), -1); s = np.linalg.svd(F - F.mean(0), compute_uv=False); return int((s > 1e-9*s[0]).sum()), s
def dist(H, X):
    Hc = Hull(H.V, 1.0, abst_rel=0.0); P, _, _ = Hc.proj(X, warm=False); return np.linalg.norm(X - P, 2), np.linalg.norm(X - P)
def noise(s):
    E = rng.standard_normal((6, 6)); return s*E/np.linalg.norm(E, 2)
for nm, V in (('case33bw 613', V33), ('MV-rural x2 874', VMV)):
    d, s = affdim(V); print(f"{nm}: |V|={len(V)} affine dim {d}/36; sigma_H {np.linalg.norm(V,2,axis=(1,2)).max():.4f}; "
          f"smallest singular values {s[-3:]}; asym max ||X-X^T||/||X|| {max(np.linalg.norm(x-x.T,2)/np.linalg.norm(x,2) for x in V):.3e}")
# --- case33bw truths: 400 random (cfg, day, minute, q) as A5 hold-out
T = []
for _ in range(400):
    c = SM.BANK[rng.integers(len(SM.BANK))]
    q = rng.uniform(-1, 1, 6) if rng.random() < .5 else (np.zeros(6) if rng.random() < .5 else np.sign(rng.uniform(-1, 1, 6)))
    T.append(truth(c, int(rng.integers(366)), int(rng.integers(1440)), q))
T = np.array(T)
TMV = EMV['hold'][rng.choice(len(EMV['hold']), 300, replace=False)]
print("MV truth norms (check normalisation): median", np.median(np.linalg.norm(TMV, 2, axis=(1, 2))))
res = {}
for nm, V, TT in (('case33bw', V33, T), ('MV-rural x2', VMV, TMV)):
    H = Hull(V, 1.0)
    dt = np.array([dist(H, x)[0] for x in TT]); print(f"\n{nm}: truth exterior frac (d>1e-6) {(dt>1e-6).mean():.3f}; d max {dt.max():.4f} median {np.median(dt):.4f}")
    for s in (0.002, 0.01, 0.05):
        dd = np.array([dist(H, x + noise(s))[0] for x in TT[:150]]); print(f"  truth + noise ||E||2={s}: exterior frac {(dd>1e-6).mean():.3f}; median d {np.median(dd):.4f}")
    # keyed read-out: convex (Dirichlet) combination of k truths, then fast-level correction of size s
    for k in (2, 8, 48):
        for s in (0.0, 0.002, 0.01):
            dd = []
            for _ in range(80):
                idx = rng.choice(len(TT), k, replace=False); w = rng.dirichlet(np.ones(k)); X = np.tensordot(w, TT[idx], 1) + (noise(s) if s else 0)
                dd.append(dist(H, X)[0])
            dd = np.array(dd); print(f"  convex read-out k={k:2d} + noise {s}: exterior frac {(dd>1e-6).mean():.3f}; median d {np.median(dd):.4f}")
    # convex read-out of vertices (bank-like output, e.g. IMM, GP prior mean on bank entries)
    dd = []
    for _ in range(80):
        idx = rng.choice(len(V), 8, replace=False); w = rng.dirichlet(np.ones(8)); dd.append(dist(H, np.tensordot(w, V[idx], 1))[0])
    print(f"  convex combination of 8 vertices (bank-type output): exterior frac {(np.array(dd)>1e-6).mean():.3f}")
    # timing: 1440-tick warm-started sequence, slowly drifting estimate (AR(1) error, 30-min correlation)
    for lab, inside in (('exterior: truth path + AR(1) error 0.01', False), ('interior: drifting convex comb. of 8 vertices', True)):
        Hh = Hull(V, 1.0); tt = []; idx = rng.choice(len(V), 8, replace=False); w = rng.dirichlet(np.ones(8)); E = noise(0.01); x0 = TT[0]
        for t in range(1440):
            if inside:
                w = np.abs(w + 0.002*rng.standard_normal(8)); w /= w.sum(); X = np.tensordot(w, V[idx], 1)
            else:
                E = np.exp(-1/30)*E + np.sqrt(1-np.exp(-2/30))*noise(0.01); X = x0 + E
            t0 = time.perf_counter(); P, S, ww = Hh.proj(X); tt.append(time.perf_counter() - t0)
            assert ww.min() >= 0 and abs(ww.sum()-1) <= 1e-12
        tt = np.array(tt)*1e3; print(f"  wolfe2 warm, {lab}: median {np.median(tt):.3f} ms, p99 {np.percentile(tt,99):.3f}, max {tt.max():.2f}; "
                                      f"CPU-s/day {tt.sum()/1e3:.3f}; cap hits {Hh.nfail}")
