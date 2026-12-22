import pickle, numpy as np, deltaout as D
d = pickle.load(open('../deltaout2.pkl', 'rb')); R = d['R']; n0 = np.linalg.norm(D.X0m, 2)
A = np.array([r[4] for r in R])/n0; Bk = np.array([r[5] for r in R])/n0; Ck = np.array([r[6] for r in R])/n0
qm = np.array([r[3] for r in R]); base = np.array([r[0] == 'T0 base' for r in R])
print(f"{len(R)} samples (34 configs x 24 days x 4 h x 4 q modes); distances rel ||X0|| (A7 annual-mean AC nominal, {n0:.4f})")
for lab, x in [('A: A6/A7 110-vertex hull (full)', A), ('B_k: my G2 bank, same config (upper bound)', Bk), ('C_k: densified, same config (upper bound)', Ck)]:
    s = f"  {lab}: max {x.max():.4f}, p99 {np.percentile(x,99):.4f}, median {np.median(x):.4f}"
    for m in '0+-r': s += f"; q={m}: max {x[qm==m].max():.4f}"
    s += f"; base topology q=0: max {x[base&(qm=='0')].max():.4f}"
    print(s)
