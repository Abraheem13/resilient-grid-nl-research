# Exact Frobenius projection onto conv(V) by Wolfe's (1976) min-norm-point algorithm (finite, exact up to fp); warm start by active set.
import numpy as np
def wolfe(P, S0=None, tol=1e-12, itmax=500):
    """min ||x|| over conv(rows of P). Returns x, active indices S, weights w."""
    n = len(P); nP = (P*P).sum(1)
    if S0 is None or len(S0) == 0: S = [int(np.argmin(nP))]; w = np.array([1.0])
    else: S = list(S0); w = _affmin(P[S]);  
    if np.any(w < 0): S = [S[int(np.argmin(nP[S]))]]; w = np.array([1.0])
    x = w @ P[S]
    sig = np.sqrt(nP.max())
    for _ in range(itmax):
        if np.sqrt(x @ x) <= 1e-12*sig: break          # A8 PATCH: absolute floor, point is inside conv(V) to 1e-12 relative
        g = P @ x; j = int(np.argmin(g))
        if x @ x - g[j] <= tol*np.sqrt(max(x @ x, 1e-300)*nP.max()) or j in S: break
        S.append(j); w = np.append(w, 0.0)
        while True:
            a = _affmin(P[S])
            if np.all(a > 1e-15): w = a; break
            m = a <= 1e-15; th = np.min(w[m]/(w[m]-a[m])); w = w + th*(a-w)
            keep = w > 1e-15
            if not keep.any(): keep[int(np.argmax(w))] = True   # A8 PATCH: never empty the active set
            S = [s for s, k in zip(S, keep) if k]; w = w[keep]; w /= w.sum()
        x = w @ P[S]
    return x, S, w
def _affmin(Q):
    """affine min-norm weights: min ||a^T Q|| s.t. sum a = 1, via least squares on differences (no Gram squaring)."""
    k = len(Q)
    if k == 1: return np.array([1.0])
    D = (Q[1:] - Q[0]).T; c = np.linalg.lstsq(D, -Q[0], rcond=None)[0]; return np.r_[1 - c.sum(), c]
class Hull:
    def __init__(self, V): self.V = np.asarray(V); self.F = self.V.reshape(len(V), -1); self.S = None
    def proj(self, X, warm=True):
        y = X.ravel(); P = self.F - y; x, S, w = wolfe(P, self.S if warm else None)
        if warm and np.sqrt(x @ x) > 1e-12*np.sqrt((P*P).sum(1).max()) and x @ x - (P @ x).min() > 1e-11*np.sqrt(x @ x): x, S, w = wolfe(P, None)   # KKT check failed -> cold restart
        self.S = S
        return (x + y).reshape(X.shape), S, w
if __name__ == '__main__':
    import cvxpy as cp, time
    V = np.vstack([np.load('../VC612.npy')]); H = Hull(V); rng = np.random.default_rng(1); errs = []; tt = []
    for k in range(20):
        X = V[rng.integers(len(V))] + 0.3*rng.standard_normal((6, 6))*(k % 3)
        t = time.time(); P, S, w = H.proj(X, warm=False); tt.append(time.time()-t)
        lam = cp.Variable(len(V), nonneg=True); pr = cp.Problem(cp.Minimize(cp.sum_squares(H.F.T@lam - X.ravel())), [cp.sum(lam) == 1])
        pr.solve(solver=cp.CLARABEL, tol_gap_abs=1e-14, tol_gap_rel=1e-14, tol_feas=1e-14)
        Pc = (H.F.T@lam.value).reshape(6, 6)
        dW, dC = np.linalg.norm(P-X), np.linalg.norm(Pc-X)
        errs.append((np.linalg.norm(P-Pc)/max(1, np.linalg.norm(X)), dW-dC))
    e = np.array(errs); print(f"Wolfe vs CLARABEL (20 cases): max rel diff of projections {e[:,0].max():.2e}; max (dist_Wolfe - dist_QP) {e[:,1].max():.2e}; cold time median {np.median(tt)*1e3:.1f} ms")
    # KKT optimality certificate: p = Pi(X) iff max_i <v_i - p, X - p> <= 0 (variational inequality); report its max, scaled
    kk = []
    for k in range(200):
        X = V[rng.integers(len(V))] + 0.3*rng.standard_normal((6, 6))*(k % 4) + 0.2*rng.standard_normal((6, 6))*(k % 2)
        P, S, w = H.proj(X); dd = np.linalg.norm(X-P)
        if dd > 1e-9: kk.append(((H.F - P.ravel()) @ (X - P).ravel()).max()/max(1e-12, np.linalg.norm(X-P))/np.linalg.norm(H.F, axis=1).max())
    print(f"KKT certificate over {len(kk)} exterior cases of 200 (warm-started): max normalised violation {max(kk):.2e} (<=1e-8 required)")
