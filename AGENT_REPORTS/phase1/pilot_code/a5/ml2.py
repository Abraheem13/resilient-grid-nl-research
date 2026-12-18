import numpy as np
n2=np.linalg.norm
def run(rule, beta, eta, C=(1,4,16), d=4, H=60, trials=100, seed=0):
    rng=np.random.default_rng(seed); K=len(C); worst=[0]*H
    for _ in range(trials):
        P=np.eye(K*d)
        for t in range(1, C[-1]*H+1):
            k=rng.standard_normal(d); k/=n2(k); k*=np.sqrt(rng.uniform(0.2,1.0))
            A=[l for l in range(K) if t%C[l]==0]; s=sum(eta[l] for l in A)*(k@k); M=np.eye(K*d)
            for l in A:
                g=eta[l] if rule=='explicit' else eta[l]/(1+s)
                for j in range(K):
                    bj=beta[j] if j in A else 1.0
                    blk=-(g*(bj if rule!='explicit' else 1.0))*np.outer(k,k)
                    if j==l: blk+=beta[l]*np.eye(d)
                    M[l*d:(l+1)*d, j*d:(j+1)*d]=blk.T
            P=M@P
            if t%C[-1]==0: h=t//C[-1]-1; worst[h]=max(worst[h], n2(P,2))
    return worst
for rule,eta in [('implicit',[5,5,5]),('implicit',[1,.2,.05]),('explicit',[.6,.2,.05])]:
    w=run(rule,[0.95,0.98,0.995],eta); print(rule, eta, "worst ||product|| after 1,5,20,60 hyperperiods:", [round(w[i],3) for i in (0,4,19,59)], " max over all:", round(max(w),3))
