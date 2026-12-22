# Vertex-pair tests: (a) lambda_min(sym(Si^T Sj)) (Prop. CERT hull form); (b) exact Euclidean contraction
# max_{i,j} ||I - eps (Si^T Sj + rho I)||_2 (convex in each argument separately -> max over hull x hull at vertex pairs).
import numpy as np
d = np.load('lib.npz'); S, AL, VMIN, names = d['S'], d['AL'], d['VMIN'], list(d['names']); X0L = d['X0L']; I = np.eye(6)
fam2 = [k for k, n in enumerate(names) if n.startswith('T')]; fam3 = [0]+[k for k, n in enumerate(names) if n.startswith('R')]
ai = [list(AL).index(a) for a in (0.3, 0.5, 0.7, 1.0)]
def verts(ks, als=ai): return np.array([S[k, a] for k in ks for a in als])
def lam_pairs(V): return np.array([[np.linalg.eigvalsh((A.T@B+B.T@A)/2)[0] for B in V] for A in V])
def contr(V, rho, eps): return max(np.linalg.norm(I-eps*(A.T@B+rho*I), 2) for A in V for B in V)
for lab, ks in [('family (ii): 6 topologies x 4 loads', fam2), ('family (iii): base + 59 restoration configs x 4 loads', fam3), ('(ii)+(iii) union', sorted(set(fam2+fam3)))]:
    V = verts(ks); L = lam_pairs(V); lm = L.min()
    print(f"{lab}: {len(V)} vertices; min vertex-pair lambda_min(sym) = {lm:.4f} -> hull certificate needs rho > {max(-lm,0):.4f}; pairs failing at rho=0.06: {(L+0.06<=0).sum()}, at rho=0.1: {(L+0.1<=0).sum()}")
    for rho in (0.06, 0.1):
        if lm + rho <= 0: print(f"   rho={rho}: no contracting eps exists (vertex pair with lambda_min(sym)+rho<=0)"); continue
        best = min(((contr(V, rho, e), e) for e in (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)), key=lambda x: x[0])
        print(f"   rho={rho}: best eps on grid {best[1]} -> max vertex-pair ||I-eps H||_2 = {best[0]:.5f}; at eps=0.5: {contr(V, rho, 0.5):.5f}")
    # nominal LDF X0 as estimate against every vertex truth
    lx = min(np.linalg.eigvalsh((X0L.T@B+B.T@X0L)/2)[0] for B in V); print(f"   nominal X0_LDF vs all vertices: min lambda_min(sym) = {lx:.4f}")
print("no-control Vmin at alpha=1.0: base %.3f; restoration configs min %.3f median %.3f; #configs with Vmin<0.85: %d" % (VMIN[0, -3], VMIN[fam3[1:], -3].min(), np.median(VMIN[fam3[1:], -3]), (VMIN[fam3[1:], -3] < 0.85).sum()))
