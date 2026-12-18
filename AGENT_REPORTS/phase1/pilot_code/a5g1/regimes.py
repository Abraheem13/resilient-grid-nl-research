# A5 Gate-1 check: AC sensitivity regimes on case33bw vs certificate radius (I-026)
import sys, numpy as np, pandapower as pp, pandapower.networks as pn, pandapower.topology as top, warnings, json
warnings.filterwarnings('ignore'); sys.path.insert(0,'../a5p1')
from feeder import build
_, R, X, _, _, base = build(); inv=[8,13,17,24,29,32]; ii=np.array(inv)-1
XL=X[np.ix_(ii,ii)]; nX=np.linalg.norm(XL,2)
topos={'base':([],[]),'T1 close11-21 open10-11':([34],[10]),'T2 close17-32 open15-16':([35],[15]),
       'T3 close24-28 open26-27':([36],[26]),'T4 close8-14 open13-14':([33],[13]),
       'T5 opt (close32-35 open 6,8,13,31)':([32,33,34,35],[6,8,13,31])}
def sens(net):
    pp.runpp(net); V0=net.res_bus.vm_pu.values.copy(); S=np.zeros((6,6))
    for c,j in enumerate(inv):
        g=pp.create_sgen(net,j,p_mw=0,q_mvar=0.02); pp.runpp(net)
        S[:,c]=(net.res_bus.vm_pu.values[inv]-V0[inv])/(0.02/base); net.sgen.drop(g,inplace=True)
    return S, V0.min(), V0.max()
res={}
for name,(cl,op) in topos.items():
    for lf,pv in [(1.0,0),(0.75,0),(0.5,0),(0.3,0.6)]:
        net=pn.case33bw(); net.line.loc[cl,'in_service']=True; net.line.loc[op,'in_service']=False
        g=top.create_nxgraph(net); assert len(list(__import__('networkx').connected_components(g)))==1
        net.load.p_mw*=lf; net.load.q_mvar*=lf
        for j in inv:
            if pv: pp.create_sgen(net,j,p_mw=pv,q_mvar=0)
        S,vmin,vmax=sens(net); res[(name,lf,pv)]=S
        print(f"{name:38s} load x{lf:.2f} pv {pv:.1f}: Vmin {vmin:.3f} Vmax {vmax:.3f} ||S-X_LDF||/||X||={np.linalg.norm(S-XL,2)/nX:.3f} ||S||/||X||={np.linalg.norm(S,2)/nX:.3f}")
keys=list(res); n=len(keys)
D=np.array([[np.linalg.norm(res[a]-res[b],2)/nX for b in keys] for a in keys])
base_keys=[k for k in keys if k[0]=='base']
print("within-base-topology diameter (load 0.3..1.0, incl. PV):", D[np.ix_([keys.index(k) for k in base_keys],[keys.index(k) for k in base_keys])].max().round(3))
for name in topos:
    if name=='base': continue
    print(f"distance {name} vs base at same load x1.0: {D[keys.index(('base',1.0,0)),keys.index((name,1.0,0))]:.3f}; at x0.5: {D[keys.index(('base',0.5,0)),keys.index((name,0.5,0))]:.3f}")
import cvxpy as cp
def cheb(idx):
    X0=cp.Variable((6,6)); r=cp.Variable()
    cons=[cp.sigma_max(res[keys[i]]-X0)<=r for i in idx]
    cp.Problem(cp.Minimize(r),cons).solve(); return r.value/nX
print("Chebyshev radius (spectral) base topology, all loads:", round(cheb([keys.index(k) for k in base_keys]),3))
print("Chebyshev radius base topology loads 0.5-1.0 no PV:", round(cheb([keys.index(('base',l,0)) for l in (0.5,0.75,1.0)]),3))
print("Chebyshev radius all topologies x all loads:", round(cheb(range(n)),3))
print("max distance to X_LDF over all regimes:", round(max(np.linalg.norm(res[k]-XL,2)/nX for k in keys),3))
print("Diameter of whole set:", D.max().round(3))
print("rho -> r*=sqrt(rho+smin^2/2)/||X||:", {r: round(np.sqrt(r+np.linalg.svd(XL)[1][-1]**2/2)/nX,3) for r in (0.01,0.05,0.1)})
np.save('ac_sens.npy', np.array([res[k] for k in keys])); json.dump([list(map(str,k)) for k in keys], open('keys.json','w'))
