import numpy as np, json, sys
sys.path.insert(0,'../a5p1')
S=np.load('ac_sens.npy'); keys=json.load(open('keys.json')); n=len(S); nX=1.014; I=np.eye(6)
n2=lambda A: np.linalg.norm(A,2)
# (a) scale/direction split of cross-regime differences: S_j = c S_i + E
rows=[]
for i in range(n):
    for j in range(n):
        if i==j: continue
        cs=np.linspace(0.5,2,301); e=[n2(S[j]-c*S[i]) for c in cs]; k=int(np.argmin(e))
        rows.append((keys[i][0]==keys[j][0], n2(S[j]-S[i])/nX, cs[k], e[k]/nX))
rows=np.array(rows,dtype=float)
for same,lab in [(1,'same topology (load/PV)'),(0,'different topology')]:
    R=rows[rows[:,0]==same]
    print(f"{lab}: median total dist {np.median(R[:,1]):.3f}, median directional residual {np.median(R[:,3]):.3f}, ratio {np.median(R[:,3]/R[:,1]):.2f}, c range {R[:,2].min():.2f}-{R[:,2].max():.2f}")
# (b) vertex lemma: sym(Xh^T X)+rho I bilinear -> PD on conv x conv iff PD at vertex pairs
lam=np.array([[np.linalg.eigvalsh((S[i].T@S[j]+S[j].T@S[i])/2)[0] for j in range(n)] for i in range(n)])
print("min over vertex pairs of lam_min(sym(Xh^T X)) =", lam.min().round(4), "-> all-pairs certificate needs rho >", (-lam.min()).round(4))
bad=np.argwhere(lam<-0.0); print("violating pairs at rho=0.05:", [(keys[i][0][:2],keys[i][1],keys[j][0][:2],keys[j][1]) for i,j in np.argwhere(lam+0.05<=0)])
rng=np.random.default_rng(0); worst=np.inf
for _ in range(20000):
    a=rng.dirichlet(np.ones(n)*0.3); b=rng.dirichlet(np.ones(n)*0.3)
    Xh=np.tensordot(a,S,1); X=np.tensordot(b,S,1); worst=min(worst,np.linalg.eigvalsh((Xh.T@X+X.T@Xh)/2)[0])
print("random interior pairs of the hull: min lam_min =", round(worst,4), "(>= vertex min, as the lemma says)")
# ball comparison: Chebyshev radius of set was 0.519||X|| -> ball needs rho >= (0.519*1.014)^2
print("ball-based rho needed for this set:", round((0.519*nX)**2,3), " vs vertex-based:", round(-lam.min(),3))
# (c) static value of memory: excess cost of OFO fixed point with wrong-regime estimate, rho=0.05
def cost(X,q,w,rho): return 0.5*np.sum((X@q+w)**2)+0.5*rho*q@q
rho=0.05; ex_same=[]; ex_diff=[]
for _ in range(400):
    w=rng.standard_normal(6)*0.02  # voltage deviation a-Vref (pu)
    j=rng.integers(n); i=rng.integers(n)
    if i==j: continue
    qs=-np.linalg.solve(S[j].T@S[j]+rho*I, S[j].T@w); qh=-np.linalg.solve(S[i].T@S[j]+rho*I, S[i].T@w)
    J0=cost(S[j],np.zeros(6),w,rho); r=(cost(S[j],qh,w,rho)-cost(S[j],qs,w,rho))/(J0-cost(S[j],qs,w,rho))
    (ex_same if keys[i][0]==keys[j][0] else ex_diff).append(r)
print(f"excess cost / achievable reduction, wrong estimate same topology: median {np.median(ex_same):.3f} p90 {np.percentile(ex_same,90):.3f}; other topology: median {np.median(ex_diff):.3f} p90 {np.percentile(ex_diff,90):.3f}")
# (d) two-point ball tightness: Xh, X in B(X0,r): worst lam_min(sym) = smin^2/2 - r^2 (construction E_i = b_i v^T)
from pilot import Xc
U,s,Vt=np.linalg.svd(Xc); v=Vt[-1]; a=Xc@v; sm=s[-1]
for r in (0.1,0.2236,0.25):
    u=a/np.linalg.norm(a); w=np.linalg.svd(np.outer(a,a))[0][:,1]  # unit vector orthogonal to a
    c=-min(sm/2,r)*u; ww=np.sqrt(max(r**2-np.dot(c,c),0))*w
    Xh=Xc+np.outer(c-ww,v); X=Xc+np.outer(c+ww,v)
    print(f"r={r}: constructed lam_min(sym)={np.linalg.eigvalsh((Xh.T@X+X.T@Xh)/2)[0]:.5f}, formula smin^2/2-r^2={sm**2/2-r**2:.5f}; ||Xh-X0||={n2(Xh-Xc):.4f} ||X-X0||={n2(X-Xc):.4f}")
# (e) K3-L special case: common per-tick retention b on all levels + joint implicit update -> sum s contracts, levels driven: UES
K,d,C=3,4,(1,4,16); eta=np.array([5.,1.,0.2]); b=0.99; worst=0
for _ in range(300):
    Th=rng.standard_normal((K,d)); g0=np.linalg.norm(Th)
    for t in range(1,641):
        k=rng.standard_normal(d); k*=rng.uniform(0.2,1)/np.linalg.norm(k); A=[l for l in range(K) if t%C[l]==0]
        Th=b*Th; r=(Th.sum(0)@k)/(1+eta[A].sum()*k@k)
        for l in A: Th[l]-=eta[l]*r*k
        worst=max(worst,np.linalg.norm(Th)/g0/ (b**t*(1+np.sqrt(K)*t)))
print("uniform-retention case: max ||Theta_t||/(b^t (1+sqrt(K) t) ||Theta_0||) =", round(worst,3), "(<=1 confirms bound)")
