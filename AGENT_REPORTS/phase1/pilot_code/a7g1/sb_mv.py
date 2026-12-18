# SimBench MV-rural: PV(lv_RES+PV_MV) scaling for voltage stress; topology swaps via the 6 open ring switches; AC dV/dQ change
import numpy as np, pandapower as pp, pandapower.topology as top, simbench as sb, networkx as nx, warnings, json, copy
warnings.filterwarnings('ignore')
net=sb.get_simbench_net('1-MV-rural--0-sw'); prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
Lp=prof[('load','p_mw')].values; Lq=prof[('load','q_mvar')].values; Gp=prof[('sgen','p_mw')].values
pv=net.sgen.type.isin(['lv_RES','PV_MV']).values
tr=int(np.argmax(Gp[:,pv].sum(1)-Lp.sum(1))); tl=int(np.argmax(Lp.sum(1)-Gp.sum(1)))
J=list(dict.fromkeys(net.sgen.bus.values[np.argsort(-net.sgen.sn_mva.values*pv)].tolist()))[:6]; dq=0.1; base=net.sn_mva
def setp(n,t,s):
    n.load.p_mw=Lp[t]; n.load.q_mvar=Lq[t]; g=Gp[t].copy(); g[pv]*=s; n.sgen.p_mw=g
def Xm(n):
    pp.runpp(n); V0=n.res_bus.vm_pu.copy(); S=np.zeros((6,6))
    for c,j in enumerate(J):
        g=pp.create_sgen(n,j,p_mw=0,q_mvar=dq); pp.runpp(n)
        S[:,c]=(n.res_bus.vm_pu.loc[J].values-V0.loc[J].values)/(dq/base); n.sgen.drop(g,inplace=True)
    return S,V0
setp(net,tl,1); Xpk,V=Xm(net); nrm=np.linalg.norm(Xpk,2)
print('DER buses',J,'peak-load Vmin/Vmax %.3f/%.3f'%(V.min(),V.max()))
for s in [1,2,3,4]:
    setp(net,tr,s); S,V=Xm(net)
    print('PVx%d at max-reverse-flow t=%d: Vmax %.3f, buses>1.05: %d, >1.10: %d, dX vs peak-load %.1f%%'%(s,tr,V.max(),(V>1.05).sum(),(V>1.10).sum(),100*np.linalg.norm(S-Xpk,2)/nrm))
# topology swaps
opn=net.switch.index[~net.switch.closed].tolist()
for sw in opn:
    for pick in ['adjacent','middle']:
        n=copy.deepcopy(net); n.switch.at[sw,'closed']=True
        mg=top.create_nxgraph(n,respect_switches=True,include_trafos=False,multi=False)
        try: cyc=nx.find_cycle(mg,source=int(n.switch.at[sw,'bus']))
        except nx.NetworkXNoCycle: print('switch',sw,'no cycle'); break
        # map cycle edges to line indices
        lines=[]
        for a,b in cyc:
            l=n.line.index[((n.line.from_bus==a)&(n.line.to_bus==b))|((n.line.from_bus==b)&(n.line.to_bus==a))]
            if len(l): lines.append(int(l[0]))
        tie=int(n.switch.at[sw,'element']); cand=[l for l in lines if l!=tie]
        o=cand[0] if pick=='adjacent' else cand[len(cand)//2]
        n.line.at[o,'in_service']=False
        setp(n,tl,1)
        try: S,V=Xm(n)
        except Exception as e: print('switch',sw,pick,'PF fail',type(e).__name__); continue
        print('close sw%d (line %d), open line %d [%s, loop %d lines]: Vmin %.3f, dX vs base %.1f%%'%(sw,tie,o,pick,len(lines),V.min(),100*np.linalg.norm(S-Xpk,2)/nrm))
