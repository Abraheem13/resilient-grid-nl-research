# A6 P3 check S7: projection of X_hat onto the certified hull C = conv(declared vertex set), case33bw.
# (a) FISTA on simplex weights (Gram form) vs cvxpy/CLARABEL; (b) time per call; (c) is the AC-truth trajectory inside C?
import sys, time, pickle, copy, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3'); sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a6p3')
import cvxpy as cp
A7 = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/'
d12 = pickle.load(open(A7 + 'fam12_case33bw.pkl', 'rb')); d3 = pickle.load(open(A7 + 'fam3_case33bw.pkl', 'rb'))
V = list(d12['X1'].values()) + [d12['X0']] + list(d12['X2'].values()) + [v for k, v in d3['X'].items() if k[0] != 'base']
V = np.array(V); nv = len(V); X0 = d12['X0']; n0 = np.linalg.norm(X0, 2); print('vertices', nv, '(families i+X0, ii, iii)')
Vf = V.reshape(nv, -1); Gm = Vf@Vf.T; L = np.linalg.eigvalsh(Gm)[-1]
def proj_simplex(y):
    u = np.sort(y)[::-1]; css = np.cumsum(u) - 1; r = np.nonzero(u - css/np.arange(1, len(y) + 1) > 0)[0][-1]; return np.maximum(y - css[r]/(r + 1), 0)
def proj_hull(Xh, lam0=None, it=3000, tol=1e-12):
    x = Xh.ravel(); b = Vf@x; lam = np.full(nv, 1/nv) if lam0 is None else lam0.copy(); y = lam.copy(); tk = 1.0; f_old = np.inf
    for k in range(it):
        lam_new = proj_simplex(y - (Gm@y - b)/L); tn = (1 + np.sqrt(1 + 4*tk*tk))/2; y = lam_new + (tk - 1)/tn*(lam_new - lam); lam, tk = lam_new, tn
        if k % 25 == 0:
            f = 0.5*lam@Gm@lam - b@lam
            if abs(f_old - f) < tol*max(1, abs(f)): break
            f_old = f
    return (lam@Vf).reshape(Xh.shape), lam
rng = np.random.default_rng(1); errs = []; ts = []
for trial in range(20):
    Xh = X0 + rng.standard_normal(X0.shape)*rng.uniform(0.05, 1.0)*n0/6
    t1 = time.perf_counter(); P1, lam = proj_hull(Xh); ts.append(time.perf_counter() - t1)
    w = cp.Variable(nv, nonneg=True); prob = cp.Problem(cp.Minimize(cp.sum_squares(Vf.T@w - Xh.ravel())), [cp.sum(w) == 1]); prob.solve(solver=cp.CLARABEL)
    P2 = (w.value@Vf).reshape(X0.shape); errs.append(np.linalg.norm(P1 - P2, 2)/n0)
print('FISTA vs CLARABEL: max rel spectral diff %.2e; FISTA cold-start time per call median %.2f ms' % (max(errs), 1e3*np.median(ts)))
# warm start along a slowly varying estimate sequence
Xh = X0.copy(); lam = None; tw = []
for t in range(200):
    Xh = Xh + rng.standard_normal(X0.shape)*0.002*n0; t1 = time.perf_counter(); _, lam = proj_hull(Xh, lam); tw.append(time.perf_counter() - t1)
print('warm-started sequence: median %.2f ms, p95 %.2f ms per call' % (1e3*np.median(tw), 1e3*np.percentile(tw, 95)))
# (c) AC-truth sensitivities along a 2-day closed-loop run (base topology, late May; copy of A7 loop) -> distance to C
import frontend_check as fc
from g1lib import *
F = Feeder('case33bw'); net = F.set_op(copy.deepcopy(F.net), 'mean'); S = ACFP(net).set_der(F.der)
T = 2880; t0 = (F.t_maxrev//96)*96 - 3*96; lm = fc.interp15(F.lm[:, None], t0, T)[:, 0]; pm = fc.interp15(F.pm[:, None], t0, T)[:, 0]
Vc = None; dist = []
for t in range(0, T, 15):
    Vc, _ = S.solve(S.S_from(F.L0p*lm[t], F.L0q*lm[t], F.pv_mw*pm[t]*np.ones(6), np.zeros(6), extraQ=np.zeros(6)), Vc, tol=1e-11)
    Xt = S.sens(Vc); P, _ = proj_hull(Xt); dist.append(np.linalg.norm(Xt - P, 2)/n0)
dist = np.array(dist); print('AC-truth X(t) (base topology, 2 days, q=0) distance to C relative to ||X0||: max %.4f, median %.4f, share outside (>1e-4) %.2f' % (dist.max(), np.median(dist), (dist > 1e-4).mean()))
