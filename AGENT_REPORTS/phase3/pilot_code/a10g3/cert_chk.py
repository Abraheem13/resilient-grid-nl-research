# A10 Gate 3: independent recompute of L1 vertex-pair numbers on A5's frozen 613-vertex set, using A10's own regenerated A7 X0
import pickle, numpy as np, sys
S='/tmp/claude-0/s/127954732872/scratchpad/'
d12=pickle.load(open(S+'a10p3/a7/fam12_case33bw.pkl','rb')); X0=d12['X0']*10.0; n0=np.linalg.norm(X0,2)
print(f"||X0||_2 (10-MVA pu) = {n0:.4f}")
C=np.load(S+'a5p3/VC612.npy'); print('VC612 shape',C.shape,'max norm',np.linalg.norm(C,2,axis=(1,2)).max())
V=np.vstack([C,(X0/n0)[None]]); I=np.eye(6)
lam=np.inf; GR=[(0.15,0.10),(0.20,0.10),(0.20,0.15),(0.25,0.10),(0.25,0.15),(0.20,0.12),(0.22,0.15)]; con=np.zeros(len(GR))
for k in range(0,len(V),50):
    M=np.einsum('iab,jac->ijbc',V[k:k+50],V); Ms=0.5*(M+np.swapaxes(M,2,3))
    lam=min(lam,np.linalg.eigvalsh(Ms)[...,0].min())
    for g,(rb,ab) in enumerate(GR): con[g]=max(con[g],np.linalg.norm(I-ab*(M+rb*I),2,axis=(2,3)).max())
sH=np.linalg.norm(V,2,axis=(1,2)).max()
print(f"|V|={len(V)} sigma_H={sH:.4f} L1 lambda_min={lam:.4f}")
for g,(rb,ab) in enumerate(GR):
    print(f" rb {rb} ab {ab}: L1 contraction {con[g]:.5f}; tau={-1/np.log(con[g]):.0f} min; c^120={con[g]**120:.3f}")
X0n=X0/n0; print(f"nominal pair (0.25,0.15): {np.linalg.norm(I-0.15*(X0n.T@X0n+0.25*I),2):.5f}")
# L3 bound check from A5's stated L2 values and covering radius 0.0305
for rb,ab,c2,l2 in [(0.25,0.15,0.98451,-0.1169),(0.20,0.10,0.99351,-0.1169),(0.25,0.10,None,-0.1169)]:
    lb=l2+rb-sH*0.0305; print(f" L3 from A5 L2: rb {rb} ab {ab}: lambda+rho >= {lb:.4f}", '' if c2 is None else f"contraction <= {c2+ab*sH*0.0305:.5f}")
