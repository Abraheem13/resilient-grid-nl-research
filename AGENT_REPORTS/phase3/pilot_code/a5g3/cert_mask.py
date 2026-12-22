# Gate-3 check: does the certificate cover clipping of the dithered input? Applied q = clip(q_c + d, +-Qmax) => plant increment X D (q1 - q2),
# D = diag in [0,1]^6. lambda_min(sym(Xh^T X D)) is concave and ||I - a(Xh^T X D + rho I)|| convex in D -> extremes at D in {0,1}^6 (64 masks).
import numpy as np, itertools, io, contextlib, time
with contextlib.redirect_stdout(io.StringIO()):
    import deltaout as D_
n0 = np.linalg.norm(D_.X0m, 2); V = np.vstack([np.load('../VC612.npy'), (D_.X0m/n0)[None]]); I = np.eye(6)
G = np.load('../envC_hold.npy') if False else None
masks = np.array(list(itertools.product([0, 1], repeat=6)), float); t0 = time.time()
rb, ab = 0.25, 0.15; lam_m = np.full(64, np.inf); con_m = np.zeros(64)
for k in range(0, len(V), 25):
    M = np.einsum('iab,jac->ijbc', V[k:k+25], V)                       # Xh^T X
    for mi, m in enumerate(masks):
        Mm = M*m[None, None, None, :]
        lam_m[mi] = min(lam_m[mi], np.linalg.eigvalsh(0.5*(Mm+np.swapaxes(Mm, 2, 3)))[..., 0].min())
        con_m[mi] = max(con_m[mi], np.linalg.norm(I - ab*(Mm + rb*I), 2, axis=(2, 3)).max())
o = np.argsort(-con_m)
print(f"L1 vertex pairs x 64 clip masks at (rho_bar, alpha_bar) = ({rb}, {ab}); {time.time()-t0:.0f}s")
print(f"  all-ones mask (no clipping): lambda {lam_m[-1]:.4f}, contraction {con_m[-1]:.5f}")
print(f"  worst mask by contraction: {masks[o[0]].astype(int)} -> {con_m[o[0]]:.5f}; min lambda over masks {lam_m.min():.4f} (mask {masks[np.argmin(lam_m)].astype(int)})")
print(f"  masks with contraction >= 1: {(con_m >= 1).sum()} of 64; rho_bar needed for lambda over all masks: {max(0, -lam_m.min()):.4f}")
