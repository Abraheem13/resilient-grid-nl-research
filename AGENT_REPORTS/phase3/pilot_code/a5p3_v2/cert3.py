import numpy as np
d = np.load('lib.npz'); S, AL, VMIN, names = d['S'], d['AL'], d['VMIN'], list(d['names']); X0L = d['X0L']; XAC=d['XAC']; I = np.eye(6); nX=np.linalg.norm(XAC,2)
a1 = list(AL).index(1.0); ai = [list(AL).index(a) for a in (0.3, 0.5, 0.7, 1.0)]
fam2 = [k for k, n in enumerate(names) if n.startswith('T')]
def verts(ks): return np.array([S[k, a] for k in ks for a in ai])
def lam_pairs(V): return np.array([[np.linalg.eigvalsh((A.T@B+B.T@A)/2)[0] for B in V] for A in V])
def contr(V, rho, eps, W=None): W = V if W is None else W; return max(np.linalg.norm(I-eps*(A.T@B+rho*I), 2) for A in V for B in W)
V2 = verts(fam2)
print("eps=0.1, rho=0.06: family(ii) hull contraction %.5f; nominal X0_LDF vs family-(ii) truths %.5f; true-X only (diag pairs) %.5f" % (contr(V2,0.06,0.1), contr([X0L],0.06,0.1,V2), max(np.linalg.norm(I-0.1*(A.T@A+0.06*I),2) for A in V2)))
for vth in (0.90, 0.88):
    f3 = [k for k, n in enumerate(names) if n.startswith('R') and VMIN[k, a1] >= vth]
    V3 = verts([0]+f3); L = lam_pairs(V3)
    nrm = [np.linalg.norm(S[k,a1],2)/nX for k in f3]
    dist = [np.linalg.norm(S[k,a1]-S[0,a1],2)/nX for k in f3]
    print(f"Vmin>={vth}: {len(f3)} restoration configs; ||S_k||/||X0_AC|| range {min(nrm):.2f}-{max(nrm):.2f}; distance to base (alpha=1) median {np.median(dist):.3f} max {max(dist):.3f}")
    print(f"   vertex-pair min lambda_min(sym) = {L.min():.4f} -> needs rho > {max(-L.min(),0):.4f}; failing pairs at rho=0.06: {(L+0.06<=0).sum()}/{L.size}, rho=0.1: {(L+0.1<=0).sum()}")
    # configs whose 4 load-vertices fit with the family-(ii) hull at rho<=0.1 (pairwise with all fam2 vertices and themselves)
    fit = []
    for k in f3:
        W = np.concatenate([V2, verts([k])]); Lk = lam_pairs(W).min(); fit.append(Lk)
    fit = np.array(fit); print(f"   configs that can join the family-(ii) hull with rho=0.06: {(fit+0.06>0).sum()}, rho=0.1: {(fit+0.1>0).sum()} (of {len(f3)})")
    tx = max(np.linalg.norm(I-0.1*(A.T@A+0.06*I),2) for A in V3); print(f"   true-X loop eps=0.1: max ||I-eps(X^TX+rho I)|| = {tx:.4f}; nominal X0_LDF vs these truths: min lambda_min(sym)+rho = {min(np.linalg.eigvalsh((X0L.T@B+B.T@X0L)/2)[0] for B in V3)+0.06:.4f}")
    np.save(f'fam3_{int(vth*100)}.npy', np.array(f3))
