import numpy as np, warnings; warnings.filterwarnings('ignore')
from pilot import Xc, Qmax
n2 = np.linalg.norm
print("||X_JJ||_2 = %.3f pu, sigma_min = %.4f, cond = %.1f" % (n2(Xc,2), np.linalg.svd(Xc)[1][-1], np.linalg.cond(Xc)))
print("C-A slope bound kbar < 1/||X|| = %.3f pu/pu ; 1547-like curve slope used k = %.3f" % (1/n2(Xc,2), Qmax/0.06))
# C-C: robust OFO lemma: H = Xh^T W X + rho I ; delta* = (lam_min(X^T W X)+rho)/||W X||, W=I
for rho in [0, 0.01, 0.05, 0.1]:
    ds = (np.linalg.eigvalsh(Xc.T@Xc)[0]+rho)/n2(Xc,2)
    # empirical: worst relative perturbation direction search (random) at which sym part loses PD
    rng=np.random.default_rng(0); worst=np.inf
    for _ in range(20000):
        E=rng.standard_normal(Xc.shape); E/=n2(E,2)
        # find smallest t with lam_min(sym(H)) <= 0 along E, by bisection
        lo,hi=0,50
        f=lambda t: np.linalg.eigvalsh(((Xc+t*E).T@Xc + Xc.T@(Xc+t*E))/2 + rho*np.eye(6))[0]
        if f(hi)>0: continue
        for _ in range(40):
            mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid)>0 else (lo,mid)
        worst=min(worst,hi)
    print("rho=%.2f: delta*(sufficient)=%.4f (%.1f%% of ||X||), random-search sym-PD loss at %.4f (%.1f%%)" % (rho, ds, 100*ds/n2(Xc,2), worst, 100*worst/n2(Xc,2)))
# structured perturbation: uniform scaling X_hat=(1+s)X is always fine; diag-only error
# implicit update with retention-to-prior: closed form check
rng=np.random.default_rng(1); th=rng.standard_normal((3,4)); pr=rng.standard_normal((3,4)); k=rng.standard_normal(4); v=rng.standard_normal(3); eta=2.7; beta=0.8
tb=beta*th+(1-beta)*pr
# direct minimisation: grad = (th k - v)k^T + (th - tb)/eta = 0 -> th (k k^T + I/eta) = v k^T + tb/eta
thd=(np.outer(v,k)+tb/eta)@np.linalg.inv(np.outer(k,k)+np.eye(4)/eta)
ep=eta/(1+eta*k@k); thc=tb@(np.eye(4)-ep*np.outer(k,k))+ep*np.outer(v,k)
print("implicit closed form max abs diff:", np.abs(thd-thc).max())
# multi-level shared residual: fixed-direction K x K analysis
def M_explicit(beta, eta, act):
    K=len(eta); M=np.eye(K)
    for l in range(K):
        if act[l]: M[l,:] = -eta[l]; M[l,l] = beta[l]-eta[l]
    return M
beta=np.array([0.9,0.9]); eta=np.array([0.95,0.95])   # each level alone: |beta-eta|=0.05 <=1 fine; FR-E1 (double) would need eta<=0.95
print("two levels firing together, each eta||k||^2=0.95, beta=0.9: spectral radius =", np.abs(np.linalg.eigvals(M_explicit(beta,eta,[1,1]))).max().round(3))
# random-trial check: K=3, C=(1,4,16), d=4, random unit-norm keys, hyperperiod products
def hyper(rule, beta, eta, C=(1,4,16), d=4, trials=2000, seed=0):
    rng=np.random.default_rng(seed); K=len(C); worst_rho=0; worst_norm=0
    for _ in range(trials):
        P=np.eye(K*d)
        for t in range(1, C[-1]+1):
            k=rng.standard_normal(d); k/=n2(k); k*=np.sqrt(rng.uniform(0.2,1.0))
            act=[t % c == 0 for c in C]; A=[l for l in range(K) if act[l]]
            # linear map on stacked difference states (each theta^l a row vector in R^d): delta^l+ = ...
            M=np.eye(K*d); s=sum(eta[l] for l in A)*(k@k)
            for l in A:
                for j in range(K):
                    blk=np.zeros((d,d))
                    bj = beta[j] if j in A else 1.0
                    if rule=='explicit': g=eta[l]
                    else: g=eta[l]/(1+s)
                    blk -= g*bj*np.outer(k,k) if rule!='explicit' else g*np.outer(k,k)
                    if j==l: blk += beta[l]*np.eye(d)
                    M[l*d:(l+1)*d, j*d:(j+1)*d]=blk.T   # right-multiplication -> transpose for column-stack
            P=M@P
        worst_rho=max(worst_rho, np.abs(np.linalg.eigvals(P)).max()); worst_norm=max(worst_norm, n2(P,2))
    return worst_rho, worst_norm
for rule in ['explicit','implicit']:
    for eta in [np.array([0.9,0.9,0.9]), np.array([5.,5.,5.]), np.array([1.,0.2,0.05])]:
        r=hyper(rule, np.array([0.95,0.98,0.995]), eta)
        print(f"{rule:8s} eta={eta}: max spectral radius of 16-tick product {r[0]:.3f}, max 2-norm {r[1]:.3f}")
