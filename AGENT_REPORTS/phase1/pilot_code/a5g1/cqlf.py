# Cross-regime stability of projected OFO when the estimate comes from the wrong regime, and common-Lyapunov (LMI) test
import numpy as np, json, cvxpy as cp
S=np.load('ac_sens.npy'); keys=json.load(open('keys.json')); n=len(S)
nX=1.014; I=np.eye(6)
sv=np.linalg.svd(S[0])[1]; print("singular values of AC base x1.0 block:", sv.round(3))
for rho in (0.0,0.05):
    lam_sym=[];re=[]
    for i in range(n):
        for j in range(n):
            H=S[i].T@S[j]+rho*I
            lam_sym.append(np.linalg.eigvalsh((H+H.T)/2)[0]); re.append(np.linalg.eigvals(H).real.min())
    lam_sym=np.array(lam_sym); re=np.array(re)
    print(f"rho={rho}: pairs with sym-part not PD: {np.mean(lam_sym<=0):.2f}; pairs with an eigenvalue Re<=0: {np.mean(re<=0):.3f}; min Re eig {re.min():.4f}")
# LMI: find P>0 with H^T P + P H >= 2 mu P for all pairs (continuous-time surrogate of discrete contraction for small eps)
for rho in (0.0,0.01,0.05):
    P=cp.Variable((6,6),symmetric=True); mu=cp.Variable()
    Hs=[S[i].T@S[j]+rho*I for i in range(n) for j in range(n)]
    cons=[P>>I, P<<100*I]+[H.T@P+P@H >> 2*mu*I for H in Hs]
    cp.Problem(cp.Maximize(mu),cons).solve(solver=cp.SCS, max_iters=20000)
    print(f"rho={rho}: common quadratic Lyapunov over all {n}x{n} (estimate-regime, true-regime) pairs: best mu={mu.value:.4g}, cond(P)={np.linalg.cond(P.value):.1f}")
    # same with Euclidean P=I
    print(f"   with P=I: min over pairs of lam_min(sym H) = {min(np.linalg.eigvalsh((H+H.T)/2)[0] for H in Hs):.4g}")
# diagonal P (box projection non-expansive in diagonal-weighted norms)
for rho in (0.0,0.05):
    p=cp.Variable(6); P=cp.diag(p); mu=cp.Variable()
    Hs=[S[i].T@S[j]+rho*I for i in range(n) for j in range(n)]
    cons=[p>=1,p<=100]+[H.T@P+P@H >> 2*mu*I for H in Hs]
    cp.Problem(cp.Maximize(mu),cons).solve(solver=cp.SCS, max_iters=20000)
    print(f"rho={rho}: DIAGONAL common Lyapunov: best mu={mu.value:.4g}")
