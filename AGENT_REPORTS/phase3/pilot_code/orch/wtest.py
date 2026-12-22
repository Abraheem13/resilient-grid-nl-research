import numpy as np, time
V=np.load('../a5p3/VC612.npy'); F=V.reshape(len(V),-1)
def aff(Q):
    if len(Q)==1: return np.ones(1),0
    D=(Q[1:]-Q[0]).T; c=np.linalg.lstsq(D,-Q[0],rcond=None)[0]; return np.r_[1-c.sum(),c],0
def wolfe(P,S=None,w=None,tol=1e-12,abst=1e-12,itmax=2000):
    nP=(P*P).sum(1); sc=nP.max()
    if S is None: S=[int(nP.argmin())]; w=np.ones(1)
    def minor(S,w):
        while True:
            a,_=aff(P[S])
            if (a>1e-15).all(): return S,a
            m=a<=1e-15; th=(w[m]/(w[m]-a[m])).min(); w=w+th*(a-w); k=w>1e-15
            if not k.any(): k[w.argmax()]=True
            S=[s for s,q in zip(S,k) if q]; w=w[k]; w=w/w.sum()
    if np.linalg.norm(w@P[S])>abst: S,w=minor(S,w)   # re-optimise warm weights for the new target
    x=w@P[S]; it=0
    for it in range(itmax):
        if np.sqrt(x@x)<=abst: break
        g=P@x; j=int(g.argmin())
        if x@x-g[j]<=tol*np.sqrt(max(x@x,1e-300)*sc) or j in S: break
        S=S+[j]; w=np.append(w,0.)
        S,w=minor(S,w)
        x=w@P[S]
    return x,S,w,it
rng=np.random.default_rng(3)
def mix(k):
    i=rng.choice(len(F),k,replace=False); return rng.dirichlet(np.ones(k))@F[i]
print('cold interior (convex mixtures)')
for k in (2,10,40):
    Y=[mix(k) for _ in range(25)]
    for t in (1e-12,1e-6,1e-4,1e-3):
        T=[];E=[]
        for y in Y:
            t0=time.process_time(); x,S,w,it=wolfe(F-y,abst=t); T.append(time.process_time()-t0); E.append(np.linalg.norm(x))
        print(f'k={k} abst={t:.0e} median {1e3*np.median(T):.2f} ms max {1e3*max(T):.1f} ms, max residual {max(E):.1e}')
print('drifting interior sequence, warm start with (S,w)')
for t in (1e-12,1e-6,1e-4,1e-3):
    rng=np.random.default_rng(5); i=rng.choice(len(F),20,replace=False); lam=rng.dirichlet(np.ones(20)); S=w=None; T=[];E=[];N=[]
    for n in range(400):
        lam=np.maximum(lam*np.exp(0.05*rng.standard_normal(20)),1e-9); lam/=lam.sum(); y=lam@F[i]
        t0=time.process_time(); x,S,w,it=wolfe(F-y,S,w,abst=t); T.append(time.process_time()-t0); E.append(np.linalg.norm(w@F[S]-y)); N.append(it)
    print(f'abst={t:.0e} mean {1e3*np.mean(T):.2f} ms ({1.44*np.mean(T)*1e3:.1f} s/day) iters {np.mean(N):.1f} max residual {max(E):.1e} weights ok {w.min()>=0 and abs(w.sum()-1)<1e-12}')

print('exterior points: early-stop vs tight, warm sequence')
rng=np.random.default_rng(7); y=F[10]+0.3*rng.standard_normal(36); S=w=S2=w2=None; d=[];T=[];kk=[]
for n in range(300):
    y=y+0.01*rng.standard_normal(36); P=F-y
    t0=time.process_time(); x,S,w,_=wolfe(P,S,w,abst=1e-6); T.append(time.process_time()-t0)
    x2,_,_,_=wolfe(P); d.append(np.linalg.norm(x-x2)); kk.append((x@x-(P@x).min())/np.linalg.norm(x)/np.linalg.norm(F,axis=1).max())
print(f'warm vs cold max diff {max(d):.1e}; KKT max {max(kk):.1e}; mean {1e3*np.mean(T):.2f} ms')
