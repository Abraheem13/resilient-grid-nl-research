# Two-set test on the frozen set C (612): estimates in conv(C); truths = 16,320 grid samples + 4,000 random hold-out (per-inverter q incl. sign corners)
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import env_gen as G
V = np.load('../VC612.npy'); I = np.eye(6)
def st(X, rb, ab):
    lam = np.inf; con = 0
    for k in range(0, len(X), 400):
        M = np.einsum('iab,jac->ijbc', V, X[k:k+400]); lam = min(lam, np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min())
        con = max(con, np.linalg.norm(I - ab*(M + rb*I), 2, axis=(2, 3)).max())
    return lam, con
for rb, ab in [(0.15, 0.08), (0.15, 0.1), (0.13, 0.08)]:
    lm, cm = st(G.main, rb, ab); lh, ch = st(G.hold, rb, ab)
    print(f"C x truth samples: lambda_min min main {lm:.4f} hold-out {lh:.4f}; rho_bar={rb} alpha_bar={ab}: contraction main {cm:.5f} hold-out {ch:.5f}", flush=True)
