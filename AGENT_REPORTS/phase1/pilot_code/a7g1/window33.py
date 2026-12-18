# Regime-window audit on case33bw (A1 pre-check 5 / I-026): AC dV/dQ matrix at 6 inverter buses per regime
import numpy as np, pandapower as pp, pandapower.networks as pn, networkx as nx, time, warnings, json
warnings.filterwarnings('ignore')
INV=[8,13,17,24,29,32]; DQ=0.05
def ldf_X(net):
    # LinDistFlow X restricted to INV for the in-service radial topology
    base=net.sn_mva; zb=net.bus.vn_kv.values[0]**2/base; nb=len(net.bus)
    G=nx.Graph(); 
    for i,l in net.line[net.line.in_service].iterrows(): G.add_edge(int(l.from_bus),int(l.to_bus),x=l.x_ohm_per_km*l.length_km/zb)
    paths={j:nx.shortest_path(G,0,j) for j in INV}
    edges={j:set(frozenset(e) for e in zip(paths[j][:-1],paths[j][1:])) for j in INV}
    X=np.zeros((6,6))
    for a,i in enumerate(INV):
        for b,j in enumerate(INV):
            X[a,b]=sum(G.edges[tuple(e)]['x'] for e in edges[i]&edges[j])
    return X
def ac_X(net):
    base=net.sn_mva; pp.runpp(net); V0=net.res_bus.vm_pu.values.copy(); S=np.zeros((6,6))
    for c,j in enumerate(INV):
        g=pp.create_sgen(net,j,p_mw=0,q_mvar=DQ); pp.runpp(net)
        S[:,c]=(net.res_bus.vm_pu.values[INV]-V0[INV])/(DQ/base); net.sgen.drop(g,inplace=True)
    return S,V0
def radial(net):
    G=nx.Graph(); G.add_nodes_from(net.bus.index)
    for i,l in net.line[net.line.in_service].iterrows(): G.add_edge(int(l.from_bus),int(l.to_bus))
    return nx.is_tree(G)
net0=pn.case33bw(); p0=net0.load.p_mw.copy(); q0=net0.load.q_mvar.copy()
X0=ldf_X(net0); n0=np.linalg.norm(X0,2)
def mk(lf=1.0,pv=0.0,vext=1.0,opn=(),cls=()):
    net=pn.case33bw(); net.load.p_mw=p0*lf; net.load.q_mvar=q0*lf; net.ext_grid.vm_pu=vext
    for l in cls: net.line.at[l,'in_service']=True
    for l in opn: net.line.at[l,'in_service']=False
    assert radial(net)
    for j in INV: pp.create_sgen(net,j,p_mw=pv,q_mvar=0)
    return net
# radial single-swap reconfigurations: close tie t, open the loop line that is mid-loop
reg={}
for lf in [0.3,0.5,0.7,1.0]: reg[f'load{lf}']=dict(lf=lf)
for pv in [0.3,0.6,1.0]: reg[f'pv{pv}@load0.3']=dict(lf=0.3,pv=pv)
reg['vext1.05@load0.5']=dict(lf=0.5,vext=1.05)
reg['BaranWu_opt(open 6,8,13,31,36)@load1.0']=dict(lf=1.0,opn=(6,8,13,31,36),cls=(32,33,34,35))
ties=[32,33,34,35,36]
for t in ties:
    net=pn.case33bw(); net.line.at[t,'in_service']=True
    G=nx.Graph()
    for i,l in net.line[net.line.in_service].iterrows(): G.add_edge(int(l.from_bus),int(l.to_bus),idx=i)
    cyc=nx.find_cycle(G,source=int(net.line.at[t,'from_bus']))
    lines=[G.edges[e]['idx'] for e in cyc if G.edges[e]['idx']!=t]
    o=lines[len(lines)//2]
    reg[f'swap(close{t},open{o})@load1.0']=dict(lf=1.0,cls=(t,),opn=(o,))
res={}; Xs={}; t0=time.time()
for k,kw in reg.items():
    net=mk(**kw); S,V=ac_X(net); Xs[k]=S
    Xl=ldf_X(net)
    res[k]=dict(Vmin=float(V.min()),Vmax=float(V.max()),d_LDF0=float(np.linalg.norm(S-X0,2)/n0),
                d_ownLDF=float(np.linalg.norm(S-Xl,2)/n0))
ref=Xs['load0.5']
for k in res: res[k]['d_ACref']=float(np.linalg.norm(Xs[k]-ref,2)/n0)
print(f"||X0_LDF||2={n0:.3f}; {len(reg)} regimes, {time.time()-t0:.1f}s")
print(f"{'regime':44s} Vmin  Vmax  d(AC,LDF0) d(AC,ownLDF) d(AC,AC@load0.5)")
for k,v in res.items(): print(f"{k:44s} {v['Vmin']:.3f} {v['Vmax']:.3f}  {v['d_LDF0']*100:6.1f}%   {v['d_ownLDF']*100:6.1f}%    {v['d_ACref']*100:6.1f}%")
keys=list(Xs); D=np.array([[np.linalg.norm(Xs[a]-Xs[b],2)/n0 for b in keys] for a in keys])
cont=[k for k in keys if 'swap' not in k and 'Baran' not in k]; topo=[k for k in keys if k not in cont]
ci=[keys.index(k) for k in cont]; ti=[keys.index(k) for k in topo]
print("pairwise AC distance: within continuous regimes max %.1f%%; topology vs load1.0 min/max %.1f/%.1f%%; between topologies min %.1f%%"%(
 D[np.ix_(ci,ci)].max()*100, D[ti,keys.index('load1.0')].min()*100, D[ti,keys.index('load1.0')].max()*100,
 min(D[a,b] for a in ti for b in ti if a!=b)*100))
json.dump(dict(res=res,keys=keys,D=D.tolist()),open('window33.json','w'),indent=1)
