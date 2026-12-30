"""EXPLORATORY headroom pilot for a possible new problem (Volt/VAR when communication is lost). Not part of the C-O2R plan.
Physical metrics: feeder losses + voltage-limit violations, AC truth, case33bw. Separate seeds."""
import sys, json, time, numpy as np, scipy.optimize as so
import cvvbench
from cvvbench.grid import feeders, configs
from cvvbench.data import simbench_io
from cvvbench.plants.fixed_point_ac import ACPlant
PV=float(sys.argv[1]); N=int(sys.argv[2]); t0=time.time()
F=feeders.build("case33bw"); lm,pm=simbench_io.aggregate_shapes(); T=len(lm)
cf=configs.load("case33bw"); fam=[None]+[c for c in cf if c.family=="ii"]
def cfgd(c): return None if c is None else c.spec
Sr=F.S*PV; qlim=0.44*Sr
class Pl:
    def __init__(s,c):
        s.P=ACPlant(F.apply_config(cfgd(c)),F.der_buses); s.X=None
    def base(s,t,rl,rg):
        L0p,L0q=F.net.load.p_mw.values,F.net.load.q_mvar.values
        ml=lm[t][:,None]*np.clip(1+0.10*rl,0.3,2); g=np.clip(0.65*PV*pm[t][:,None]*np.clip(1+0.25*rg,0,1.3),0,Sr)
        P=s.P; S=np.zeros((len(P.nr),len(t)),complex)
        for k,b in enumerate(P.lbus): S[b]-=(L0p[k]+1j*L0q[k])*ml[:,k]/P.base
        for k,b in enumerate(P.gbus): S[b]+=g[:,k]/P.base
        return S,g,np.minimum(qlim,np.sqrt(np.maximum(Sr**2-g**2,0)))
    def run(s,S,q,V0=None):
        P=s.P; S2=S.copy()
        for k,b in enumerate(P.dbus): S2[b]+=1j*q[:,k]/P.base
        V=P.solve_batch(S2,V0); I=P.Y[P.ref,P.nr]@V+P.Y[P.ref,P.ref]*P.Vs
        loss=(P.Vs*np.conj(I)).real*P.base+S2.real.sum(0)*P.base
        return V,loss,np.abs(V)
def viol(vm): return np.maximum(np.abs(vm-1)-0.05,0)
LAM=1000.
def J(loss,vm): return loss+LAM*(viol(vm)**2).sum(0)
def rule(pl,S,g,qm,th,it=60):
    a,c,k=th.reshape(3,6)*np.array([[.3],[1.],[10.]]); q=np.zeros_like(g); V=None
    for i in range(it):
        V,l,vm=pl.run(S,q,V); vd=vm[pl.P.dbus].T
        qn=np.clip(a*PV+c*g-k*(vd-1),-qm,qm); 
        if np.max(np.abs(qn-q))<1e-5: break
        q=q+0.35*(qn-q)
    return q,l,vm
def default(pl,S,g,qm):
    q=np.zeros_like(g); V=None
    for i in range(80):
        V,l,vm=pl.run(S,q,V); vd=vm[pl.P.dbus].T
        q=q+0.35*(np.interp(vd,[.92,.98,1.02,1.08],[1,0,0,-1])*qm-q)
    return q,l,vm
def opt(pl,S,qm,it=250):
    q=np.zeros_like(qm); V,l,vm=pl.run(S,q); f=J(l,vm); st=np.full(len(q),.5); V0=V
    for i in range(it):
        G=np.zeros_like(q); h=1e-3
        for k in range(6):
            d=q.copy(); d[:,k]+=h; _,l2,v2=pl.run(S,d,V); G[:,k]=(J(l2,v2)-f)/h
        qn=np.clip(q-st[:,None]*G*2,-qm,qm); Vn,ln,vn=pl.run(S,qn,V); fn=J(ln,vn); ok=fn<f
        st=np.where(ok,st*1.3,st*.5); q[ok]=qn[ok]; f[ok]=fn[ok]; V=np.where(ok[None,:],Vn,V)
    _,l,vm=pl.run(S,q,V); return q,l,vm
def train(sets,x0):
    def f(x): return np.mean([J(*rule(pl,S,g,qm,x)[1:]).mean() for pl,S,g,qm in sets])
    r=so.minimize(f,x0,method="L-BFGS-B",bounds=[(-3,3)]*12+[(0,1.5)]*6,options=dict(maxiter=15,eps=1e-3)); return r.x,r.fun
def scen(seed,n,tt=None):
    r=np.random.default_rng([777,seed]); t=r.integers(0,T,n) if tt is None else tt
    return t,r.standard_normal((n,len(F.net.load))),r.standard_normal((n,6))
pls=[Pl(c) for c in fam]; print("configs",len(fam),"PV",PV,flush=True)
x0=np.r_[np.zeros(12),np.full(6,.3)]
tr=[]; te=[]
for i,pl in enumerate(pls):
    tr.append((pl,*pl.base(*scen(100+i,N)))); te.append(scen(900+i,2*N))
xb,_=train(tr[:1],x0); xp,_=train(tr,xb); print("trained base+pooled",round(time.time()-t0),flush=True)
out={k:[] for k in "none default fixed_base fixed_pooled regime_rule hold1h hold4h hold1h_oldtopo optimum".split()}
def add(k,l,vm): out[k].append((l.mean(),100*(viol(vm)>1e-9).mean(),100*(viol(vm)>1e-9).any(0).mean(),J(l,vm).mean(),viol(vm).max()))
for i,pl in enumerate(pls):
    xi,_=train([tr[i]],xp); t,rl,rg=te[i]; S,g,qm=pl.base(t,rl,rg)
    V,l,vm=pl.run(S,np.zeros_like(g)); add("none",l,vm)
    add("default",*default(pl,S,g,qm)[1:])
    for k,x in (("fixed_base",xb),("fixed_pooled",xp),("regime_rule",xi)): add(k,*rule(pl,S,g,qm,x)[1:])
    q,l,vm=opt(pl,S,qm); add("optimum",l,vm)
    for k,d,o in (("hold1h",4,pl),("hold4h",16,pl),("hold1h_oldtopo",4,pls[0])):
        _,r1,r2=scen(5000+i+d,len(t)); S0,g0,qm0=o.base((t-d)%T,r1,r2); q0=opt(o,S0,qm0,120)[0]
        V,l,vm=pl.run(S,np.clip(q0,-qm,qm)); add(k,l,vm)
    print(i,round(time.time()-t0),flush=True)
print(f"{'':16s} loss kW | bus-viol % | any-viol % | J | worst pu")
res={}
for k,v in out.items():
    m=np.mean(v,0); res[k]=[list(map(float,x)) for x in v]; print(f"{k:16s} {1e3*m[0]:7.1f} {m[1]:8.2f} {m[2]:8.2f} {1e3*m[3]:9.1f} {np.max([x[4] for x in v]):7.4f}")
json.dump(res,open(f"./r_{PV}.json","w"))
