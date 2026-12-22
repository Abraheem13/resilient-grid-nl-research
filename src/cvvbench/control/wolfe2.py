# A8 implementation (2026-12-22) of the orchestrator's fix (I-042) to A5's Wolfe min-norm-point projection.
# Changes vs A5 code/wolfe.py: (1) warm start from (S, w), minor cycle re-run for the new target;
# (2) absolute stop ||Pi - Xhat||_F <= abst * scale (scale = ||X0||_2 passed by the caller; NOT raw units);
# (3) the active set is never emptied; (4) ratio test only over indices with w - a > 0 (no 0/0);
# (5) non-convergence is counted, never silent; (6) v2 after A5 ratification: KKT/gap cold restart for exterior points
# (gap > 1e-11 * dist * ||X0||) and assertion w >= 0, |sum w - 1| <= 1e-12; the returned point is always w @ V[S] with w >= 0, sum w = 1.
import numpy as np
EPS = 1e-15
def _affmin(Q):
    k = len(Q)
    if k == 1: return np.array([1.0])
    D = (Q[1:] - Q[0]).T; c = np.linalg.lstsq(D, -Q[0], rcond=None)[0]; return np.r_[1 - c.sum(), c]
def _minor(P, S, w):
    while True:
        a = _affmin(P[S])
        if np.all(a > EPS): return S, a
        m = (a <= EPS) & (w - a > 0)
        th = np.min(w[m]/(w[m] - a[m])) if m.any() else 1.0
        w = w + th*(a - w); keep = w > EPS
        if not keep.any(): keep[int(np.argmax(w))] = True
        S = [s for s, k in zip(S, keep) if k]; w = np.maximum(w[keep], 0.0); w = w/w.sum()
def wolfe(P, S=None, w=None, tol=1e-12, abst=0.0, itmax=500):
    """min ||x|| over conv(rows of P). Returns x = w @ P[S], S, w, iterations, converged flag."""
    nP = (P*P).sum(1); sc = nP.max()
    if S is None or len(S) == 0: S = [int(np.argmin(nP))]; w = np.array([1.0])
    else:
        S = list(S); w = np.asarray(w, float).copy()
        if np.linalg.norm(w @ P[S]) > abst: S, w = _minor(P, S, w)
    x = w @ P[S]; it = 0; conv = False
    for it in range(itmax):
        if np.sqrt(x @ x) <= abst: conv = True; break
        g = P @ x; j = int(np.argmin(g))
        if x @ x - g[j] <= tol*np.sqrt(max(x @ x, 1e-300)*sc) or j in S: conv = True; break
        S = S + [j]; w = np.append(w, 0.0); S, w = _minor(P, S, w); x = w @ P[S]
    return x, S, w, it, conv
class Hull:
    def __init__(self, V, scale, abst_rel=1e-6, tol=1e-12):
        self.V = np.asarray(V); self.F = self.V.reshape(len(V), -1); self.abst = abst_rel*scale; self.tol = tol
        self.S = None; self.w = None; self.nfail = 0; self.ncall = 0; self.nrestart = 0; self.scale = scale
    def proj(self, X, warm=True):
        y = X.ravel(); P = self.F - y
        x, S, w, it, conv = wolfe(P, self.S if warm else None, self.w if warm else None, self.tol, self.abst)
        self.ncall += 1
        if not conv:                                   # cold retry, then count; the point is still in the hull
            x, S, w, it, conv = wolfe(P, None, None, self.tol, self.abst, itmax=2000); self.nfail += (not conv)
        d = np.sqrt(x @ x)
        if d > self.abst and x @ x - (P @ x).min() > 1e-11*d*self.scale:   # A5 condition (a): gap/KKT test kept for exterior points
            self.nrestart += 1; x, S, w, it, conv = wolfe(P, None, None, self.tol, self.abst, itmax=2000); self.nfail += (not conv)
        w = np.asarray(w)
        assert w.min() >= 0.0 and abs(w.sum() - 1.0) <= 1e-12, 'projection weights invalid'   # A5 condition (b)
        self.S, self.w = S, w
        return (w @ self.F[S]).reshape(X.shape), S, w   # output = sum_s w_s v_s (A5 condition (b))
