import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import certC2 as C2, sim as SM
from f33 import BASE
V = C2.verts((0.2, 0.6, 1.0), (0, SM.PV_MW/BASE), (-1, 0, 1)); np.save('../VC612.npy', V); I = np.eye(6)
M = np.einsum('iab,jac->ijbc', V, V); lam = np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min(); sH = np.linalg.norm(V, 2, axis=(1, 2)).max()
print(f"frozen set C (612): vertex-pair min lambda {lam:.4f}, sigma_H {sH:.3f}")
for rb in (0.12, 0.13, 0.15):
    for ab in (0.05, 0.08, 0.1):
        c = max(np.linalg.norm(I - ab*(M[k:k+100] + rb*I), 2, axis=(2, 3)).max() for k in range(0, len(V), 100))
        print(f"  rho_bar={rb} alpha_bar={ab}: vertex-pair contraction {c:.5f}")
