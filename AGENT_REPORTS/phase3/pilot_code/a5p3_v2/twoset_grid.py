# Contraction grid on frozen C (+X0 as vertex) x truth samples (main + hold-out), shared Gram blocks; also nominal-pair rate
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import env_gen as G, deltaout as D
n0 = np.linalg.norm(D.X0m, 2); X0n = D.X0m/n0
V = np.vstack([np.load('../VC612.npy'), X0n[None]]); I = np.eye(6)
GR = [(rb, ab) for rb in (0.15, 0.2, 0.25) for ab in (0.1, 0.15, 0.2, 0.3)]
for nm, X in (('main', G.main), ('hold', G.hold)):
    lam = np.inf; con = np.zeros(len(GR))
    for k in range(0, len(X), 400):
        M = np.einsum('iab,jac->ijbc', V, X[k:k+400]); lam = min(lam, np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min())
        for g, (rb, ab) in enumerate(GR): con[g] = max(con[g], np.linalg.norm(I - ab*(M + rb*I), 2, axis=(2, 3)).max())
    print(f"{nm}: vertices {len(V)} (C612 + X0), truths {len(X)}; lambda_min {lam:.4f}", flush=True)
    for g, (rb, ab) in enumerate(GR): print(f"   rho_bar {rb:.2f} alpha_bar {ab:.2f}: worst-case contraction {con[g]:.5f}  tau {-1/np.log(con[g]) if con[g]<1 else np.inf:7.0f} min  c^120 {con[g]**120:.3f}", flush=True)
for rb, ab in GR:
    c = np.linalg.norm(I - ab*(X0n.T@X0n + rb*I), 2); print(f"nominal pair X0,X0 rho_bar {rb} alpha_bar {ab}: {c:.5f} tau {-1/np.log(c):.0f} min")
