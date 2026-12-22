# Vertex-pair (both arguments in conv(H)) test on the frozen H = C612 + X0, and the hull-referenced margin lemma with measured delta_out
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import deltaout as D
n0 = np.linalg.norm(D.X0m, 2); V = np.vstack([np.load('../VC612.npy'), (D.X0m/n0)[None]]); I = np.eye(6)
sH = np.linalg.norm(V, 2, axis=(1, 2)).max(); lam = np.inf; GR = [(0.15, 0.1), (0.2, 0.1), (0.2, 0.15), (0.25, 0.1), (0.25, 0.15), (0.25, 0.2)]; con = np.zeros(len(GR))
for k in range(0, len(V), 100):
    M = np.einsum('iab,jac->ijbc', V[k:k+100], V); lam = min(lam, np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min())
    for g, (rb, ab) in enumerate(GR): con[g] = max(con[g], np.linalg.norm(I - ab*(M + rb*I), 2, axis=(2, 3)).max())
print(f"|H| = {len(V)}; sigma_H = {sH:.4f}; vertex-pair lambda_min = {lam:.4f} (rho_bar_need {-lam:.4f})")
for d in (0.0051, 0.0449):
    print(f"margin lemma with delta_out = {d}: lambda bound shift {sH*d:.4f}")
    for g, (rb, ab) in enumerate(GR):
        lb = rb + lam - sH*d; cb = con[g] + ab*sH*d
        print(f"   rho_bar {rb} alpha_bar {ab}: vertex-pair contraction {con[g]:.5f}; truth within delta: lambda+rho >= {lb:.4f}, contraction <= {cb:.5f} {'PASS' if (lb > 0 and cb < 1) else 'FAIL'}")
