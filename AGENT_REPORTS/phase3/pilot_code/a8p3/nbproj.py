# numba version of the FISTA simplex-weight hull projection (same algorithm as HullProj in episode_timing.py)
import numpy as np
from numba import njit
@njit(cache=True)
def _simplex(y):
    u = np.sort(y)[::-1]; c = np.cumsum(u) - 1.0; r = 0
    for k in range(len(y)):
        if u[k] - c[k]/(k + 1) > 0: r = k
    th = c[r]/(r + 1); return np.maximum(y - th, 0.0)
@njit(cache=True)
def fista(A, AtA, L, x, w0, iters):
    Atx = A.T @ x; w = w0.copy(); z = w0.copy(); tk = 1.0
    for _ in range(iters):
        wn = _simplex(z - (AtA @ z - Atx)/L)
        tn = 0.5*(1.0 + np.sqrt(1.0 + 4.0*tk*tk)); z = wn + (tk - 1.0)/tn*(wn - w); w = wn; tk = tn
    return w
class HullProjNB:
    def __init__(self, V, iters=30):
        self.A = np.ascontiguousarray(V.reshape(len(V), -1).T); self.AtA = self.A.T @ self.A
        self.L = np.linalg.norm(self.A, 2)**2; self.it = iters; self.w = np.full(len(V), 1.0/len(V))
    def __call__(self, X):
        self.w = fista(self.A, self.AtA, self.L, np.ascontiguousarray(X.ravel()), self.w, self.it)
        return (self.A @ self.w).reshape(X.shape)
