# A6 P3 check S7b: exact nearest point in conv(V) via Wolfe's min-norm-point algorithm (warm-startable active set).
import sys, time, numpy as np, cvxpy as cp
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a6p3')
import importlib.util
spec = importlib.util.spec_from_file_location('pc', '/tmp/claude-0/s/127954732872/scratchpad/a6p3/proj_check.py')
src = open(spec.origin).read().split('rng = np.random.default_rng(1)')[0]; ns = {}; exec(src, ns)
V, Vf, X0, n0, nv = ns['V'], ns['Vf'], ns['X0'], ns['n0'], ns['nv']
def wolfe(x, S0=None, tol=1e-12, maxit=500):
    P = Vf - x                                    # nearest point of conv(P) to the origin (Wolfe 1976)
    S = list(S0) if S0 else [int(np.argmin(np.sum(P*P, 1)))]; lam = np.full(len(S), 1/len(S))
    for _ in range(maxit):
        y = lam@P[S]; j = int(np.argmin(P@y))
        if y@y - P[j]@y <= tol*np.max(np.sum(P[S]**2, 1)) or j in S: break
        S.append(j); lam = np.append(lam, 0.0)
        while True:                               # minor cycle: affine min-norm point on S, then stay convex
            Q = P[S]; k = len(S); M = np.block([[Q@Q.T, np.ones((k, 1))], [np.ones((1, k)), np.zeros((1, 1))]])
            al = np.linalg.lstsq(M, np.r_[np.zeros(k), 1.0], rcond=None)[0][:-1]
            if np.all(al > 1e-14): lam = al; break
            neg = al <= 1e-14; th = np.min(lam[neg]/(lam[neg] - al[neg]))
            lam = lam + th*(al - lam); keep = lam > 1e-14; S = [s_ for s_, kp in zip(S, keep) if kp]; lam = lam[keep]; lam = lam/lam.sum()
    return (lam@Vf[S]).reshape(X0.shape), S, lam
rng = np.random.default_rng(1); errs = []; ts = []
for trial in range(20):
    Xh = X0 + rng.standard_normal(X0.shape)*rng.uniform(0.05, 1.0)*n0/6
    t1 = time.perf_counter(); P1, S, lam = wolfe(Xh.ravel()); ts.append(time.perf_counter() - t1)
    w = cp.Variable(nv, nonneg=True); cp.Problem(cp.Minimize(cp.sum_squares(Vf.T@w - Xh.ravel())), [cp.sum(w) == 1]).solve(solver=cp.CLARABEL)
    P2 = (w.value@Vf).reshape(X0.shape); errs.append(np.linalg.norm(P1 - P2, 2)/n0)
print('Wolfe vs CLARABEL: max rel spectral diff %.2e; cold-start median %.2f ms; active-set size median %d' % (max(errs), 1e3*np.median(ts), len(S)))
Xh = X0.copy(); S = None; tw = []
for t in range(300):
    Xh = Xh + rng.standard_normal(X0.shape)*0.002*n0; t1 = time.perf_counter(); _, S, _ = wolfe(Xh.ravel(), S); tw.append(time.perf_counter() - t1)
print('warm-started sequence: median %.3f ms, p95 %.3f ms per call (pure numpy)' % (1e3*np.median(tw), 1e3*np.percentile(tw, 95)))
