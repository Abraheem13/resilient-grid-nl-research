import numpy as np
def M(beta, eta, act):
    K=len(eta); M=np.eye(K)
    for l in range(K):
        if act[l]: M[l,:]=-eta[l]; M[l,l]=beta[l]-eta[l]
    return M
b=np.full(3,0.9); e=np.full(3,0.94)  # each satisfies FR-E1 strict: 0.94 <= (1+0.9)/2 - 0.01
for act in ([1,0,0],[1,1,0],[1,1,1]):
    print(act, "spectral radius (single-shrinkage explicit, ||k||=1):", np.abs(np.linalg.eigvals(M(b,e,act))).max().round(3))
# implicit joint: effective eta/(1+sum)
for act in ([1,1,1],):
    s=e[np.array(act)==1].sum(); print("joint implicit, all fire:", np.abs(np.linalg.eigvals(M(b,e/(1+s),act))).max().round(3))
