# Prop. CERT with outer margin: truth X in H (+) B(delta), estimate in H. Normalise by ||X0|| (A7/A6 AC nominal, annual mean).
import sys, numpy as np, deltaout2 as E, deltaout as D
n0 = np.linalg.norm(D.X0m, 2); I = np.eye(6)
for lab, V in [('B (G2 bank, 374)', D.VB), ('C (densified, 816)', np.concatenate([E.VC[c] for c in E.SM.BANK]))]:
    V = V/n0; M = np.einsum('iab,jac->ijbc', V, V); lam = np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0].min()
    smax = max(np.linalg.norm(v, 2) for v in V)
    print(f"hull {lab}: min vertex-pair lambda_min(sym) = {lam:.4f}; max vertex norm sigma_H = {smax:.3f} (rel ||X0||)")
    for delta in (0.0, 0.006, 0.01, 0.02):
        need = max(0.0, -lam + delta*smax); print(f"   delta={delta}: rho_bar_need = -lam + delta*sigma_H = {need:.4f}")
    for rb in (0.0884, 0.1):
        for ab in (0.05, 0.08, 0.1, 0.113, 0.15):
            c = np.linalg.norm(I - ab*(M + rb*I), 2, axis=(2, 3)).max()
            print(f"   rho_bar={rb} alpha_bar={ab}: vertex-pair contraction c_vp={c:.5f}; with margin delta=0.01: c_vp+alpha_bar*delta*sigma_H = {c+ab*0.01*smax:.5f}")
