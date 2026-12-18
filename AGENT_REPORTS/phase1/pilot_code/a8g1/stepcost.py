# per-control-step compute of the C-AC loop pieces for n=6 inverters (single thread)
import time, numpy as np
rng=np.random.default_rng(0); n=6; X0=np.abs(rng.normal(size=(n,n))); X0=X0@X0.T/n; r=0.2*np.linalg.norm(X0,2); rho=0.05
th=X0.ravel().copy(); P=np.eye(n*n)*10; lam=0.99
def rls(th,P,phi,y):   # IV/RLS-style update for vec(X): y = (phi^T kron I) vec(X)
    H=np.kron(phi[None,:],np.eye(n)); K=P@H.T@np.linalg.inv(lam*np.eye(n)+H@P@H.T); th=th+K@(y-H@th); P=(P-K@H@P)/lam; return th,P
def proj(X):           # spectral-ball projection onto B(X0,r)
    U,s,Vt=np.linalg.svd(X-X0); return X0+(U*np.minimum(s,r))@Vt
def ofo(q,X,v,vref):   # regularised projected gradient step
    g=X.T@(v-vref)+rho*q; return np.clip(q-0.5*g,-1,1)
q=np.zeros(n); N=20000; t=time.perf_counter()
for k in range(N):
    phi=rng.normal(size=n); y=X0@phi+1e-3*rng.normal(size=n); th,P=rls(th,P,phi,y); Xh=proj(th.reshape(n,n)); q=ofo(q,Xh,1+0.01*rng.normal(size=n),np.ones(n))
print(f'RLS(36 params)+spectral projection+OFO step: {(time.perf_counter()-t)/N*1e6:.0f} us/step')
