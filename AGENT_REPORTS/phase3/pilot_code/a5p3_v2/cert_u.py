import numpy as np
d = np.load('lib.npz'); S, AL, names = d['S'], d['AL'], list(d['names']); X0L=d['X0L']; I=np.eye(6)
ai = [list(AL).index(a) for a in (0.3, 0.5, 0.7, 1.0)]; ai_all=range(len(AL))
f3 = list(np.load('fam3_90.npy')); fam2 = [k for k, n in enumerate(names) if n.startswith('T')]; U = sorted(set(fam2+f3))
for lab, als in [('4 loads 0.3-1.0', ai), ('11 loads 0.2-1.2', ai_all)]:
    V = np.array([S[k, a] for k in U for a in als])
    L = np.array([[np.linalg.eigvalsh((A.T@B+B.T@A)/2)[0] for B in V] for A in V]); print(f"union (ii)+(iii, Vmin>=0.90): {len(U)} configs x {lab}: min lambda_min(sym) = {L.min():.4f}")
    for rho in (0.07, 0.08, 0.1):
        if L.min()+rho <= 0: print(f'  rho={rho}: fails'); continue
        r = [(max(np.linalg.norm(I-e*(A.T@B+rho*I),2) for A in V for B in V), e) for e in (0.05, 0.1, 0.15, 0.2, 0.3)]
        print(f"  rho={rho}: " + ", ".join(f"eps={e}: {c:.5f}" for c, e in r) + f"; X0_LDF vs union: {max(np.linalg.norm(I-0.1*(X0L.T@B+rho*I),2) for B in V):.5f}")
