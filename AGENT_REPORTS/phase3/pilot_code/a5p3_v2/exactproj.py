# exact Frobenius projection onto conv(V) (simplex-constrained LS via NNLS with a heavily weighted sum row), residual in spectral norm
import numpy as np, io, contextlib
from scipy.optimize import nnls
with contextlib.redirect_stdout(io.StringIO()):
    import env_gen as G, deltaout as D, deltaout2 as E
n0 = np.linalg.norm(D.X0m, 2)
def dex(X, V, w=1e4):
    A = np.vstack([V.reshape(len(V), -1).T, w*np.ones(len(V))]); b = np.r_[X.ravel(), w]; lam, _ = nnls(A, b, maxiter=5000)
    return np.linalg.norm(X - np.tensordot(lam, V, 1), 2)
VA = D.VA/n0; VC = np.load('../VC612.npy')
idx = np.arange(0, len(G.main), 5)                     # q modes cycle 0,+,-,r,sign: every 5th = q=0
q0 = G.main[idx]; base0 = q0[:24*4]                    # first config in BANK is T0 base
dA = np.array([dex(X, VA) for X in base0]); print(f"hull A, base topology, q=0, exact: max {dA.max():.4f} median {np.median(dA):.4f}  (n={len(base0)})")
rng = np.random.default_rng(0); sel = rng.choice(len(G.hold), 300, replace=False)
dC = np.array([dex(G.hold[i], VC) for i in sel]); dA2 = np.array([dex(G.hold[i], VA) for i in sel])
print(f"hold-out (random q incl. sign corners), exact: to C max {dC.max():.4f} p90 {np.percentile(dC,90):.4f} median {np.median(dC):.4f}; to A max {dA2.max():.4f} p90 {np.percentile(dA2,90):.4f} median {np.median(dA2):.4f}")
