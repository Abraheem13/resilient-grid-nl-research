# Build AC physics bank S_k(alpha) (PV=0,q=0) for families (ii) and (iii); vertex-pair tests; step-size certification.
import numpy as np, json, time
from f33 import *
AL = np.round(np.arange(0.2, 1.21, 0.1), 2)
R, _ = restoration_configs()
cfgs = dict(TOPO_II); 
for l, t, L in R: cfgs[f'R f{l} c{t}'] = L
names = list(cfgs); t0 = time.time()
S = np.zeros((len(names), len(AL), 6, 6)); VMIN = np.zeros((len(names), len(AL))); ZZ = {}
for k, n in enumerate(names):
    Z, _ = zmat(cfgs[n]); ZZ[n] = Z
    for a, al in enumerate(AL):
        s = (PL*al + 1j*QL*al).astype(complex); S[k, a] = sens(Z, s); VMIN[k, a] = np.abs(pf(Z, s[:, None])).min()
# LinDistFlow nominal X0 (base topology) and AC nominal (base, alpha=1)
_, Xl = zmat(BASE_LINES); X0L = Xl[np.ix_(II, II)]; XAC = S[0, list(AL).index(1.0)]; nX = np.linalg.norm(XAC, 2)
print(f"built {len(names)} configs x {len(AL)} loads in {time.time()-t0:.1f}s; ||X0_AC||2={nX:.4f}, ||X0_LDF||2={np.linalg.norm(X0L,2):.4f}, ||X0_LDF-X0_AC||/||X0_AC||={np.linalg.norm(X0L-XAC,2)/nX:.3f}")
np.savez('lib.npz', S=S, AL=AL, VMIN=VMIN, X0L=X0L, XAC=XAC, names=np.array(names))
json.dump({n: sorted(cfgs[n]) for n in names}, open('cfgs.json', 'w'))
