# A6 Gate-1 sanity check: value ceiling of disturbance feedforward / warm start (A7 redirect) in A5's projected OFO.
# LinDistFlow case33bw (A5 feeder.py), true X used by controller (isolates the feedforward value), SimBench MV-rural 2016 aggregate profiles.
import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase1/pilot_code/a5')
from feeder import build
import simbench as sb
net,R,X,pl,ql,base=build(); inv=np.array([8,13,17,24,29,32])-1
XI=X[np.ix_(inv,inv)]; print("base MVA",base,"||X_inv||2",round(np.linalg.norm(XI,2),3))
sbn=sb.get_simbench_net('1-MV-rural--0-sw'); prof=sb.get_absolute_values(sbn,profiles_instead_of_study_cases=True)
L=prof[('load','p_mw')].sum(1).values; P=prof[('sgen','p_mw')].sum(1).values
L=L/L.max(); P=P/P.max()
qbar=0.264/base; ppv=float(sys.argv[1]) if len(sys.argv)>1 else 0.6
def dist(Lt,Pt):  # voltage at inverter buses with q_inv=0 (LinDistFlow, V = 1 + R p_inj + X q_inj)
    pinj=-pl*Lt; qinj=-ql*Lt; pinj=pinj.copy(); pinj[inv]+=ppv/base*Pt
    return (1+R@pinj+X@qinj)[inv]
def run(Ls,Ps,rho,mode,day):
    A=np.array([dist(l,p) for l,p in zip(Ls,Ps)]); T=len(A)
    H=XI.T@XI+rho*np.eye(6); eps=1/np.linalg.eigvalsh(H).max()
    q=np.zeros(6); J=np.zeros(T); viol=0
    for k in range(T):
        a=A[k]; V=XI@q+a
        J[k]=0.5*np.sum((V-1)**2)+0.5*rho*np.sum(q**2); viol+=np.any(np.abs(V-1)>0.05)
        if k==T-1: break
        if mode=='none': continue
        if mode=='opt':   # instantaneous optimum for next disturbance (upper bound of any feedforward/warm start)
            an=A[k+1]; qn=q.copy()
            for _ in range(400): qn=np.clip(qn-eps*(XI.T@(XI@qn+an-1)+rho*qn),-qbar,qbar)
            q=qn; continue
        d=np.zeros(6)
        if mode=='preview': d=A[k+1]-a
        elif mode=='persist' and k>0: d=a-A[k-1]
        elif mode=='seasonal' and k>=day: d=A[k+1-day]-A[k-day]
        q=np.clip(q-eps*(XI.T@(XI@q+a+d-1)+rho*q),-qbar,qbar)
    return J.mean(), viol/T
day15=96
for rho in (0.01,0.05):
  for lab,Ls,Ps,day in [('15-min, full year 2016',L,P,day15)]:
    r={m:run(Ls,Ps,rho,m,day) for m in ('none','ofo','persist','seasonal','preview','opt')}
    Jn,Jo=r['none'][0],r['opt'][0]
    print(f"rho={rho} {lab}: ppv={ppv}")
    for m,(J,v) in r.items(): print(f"   {m:9s} J={J:.3e}  viol-share={v:.3f}  lost-share={(J-Jo)/(Jn-Jo):.4f}")
# 1-min month (June) with linear interpolation + synthetic AR(1) cloud noise on PV (DECLARED SYNTHETIC)
rng=np.random.default_rng(0); s=96*151; e=s+96*30
t15=np.arange(s,e); t1=np.linspace(s,e-1,(e-1-s)*15+1)
L1=np.interp(t1,t15,L[s:e]); P1=np.interp(t1,t15,P[s:e])
for sig in (0.0,0.05):
    n=np.zeros(len(t1))
    for k in range(1,len(t1)): n[k]=0.9*n[k-1]+sig*rng.standard_normal()
    P1n=np.clip(P1*(1+n),0,None)
    for rho in (0.05,):
        r={m:run(L1,P1n,rho,m,1440) for m in ('none','ofo','persist','seasonal','preview','opt')}
        Jn,Jo=r['none'][0],r['opt'][0]; print(f"1-min June, cloud sigma={sig}, rho={rho}")
        for m,(J,v) in r.items(): print(f"   {m:9s} J={J:.3e}  viol-share={v:.3f}  lost-share={(J-Jo)/(Jn-Jo):.4f}")
