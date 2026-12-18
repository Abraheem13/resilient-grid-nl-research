# SimBench: PV scaling needed for voltage stress (I-b); AC sensitivity change between regimes; PF timing; switch inventory
import numpy as np, pandapower as pp, simbench as sb, time, warnings, json; warnings.filterwarnings('ignore')
out={}
for code in ['1-LV-rural1--0-sw','1-MV-rural--0-sw']:
    net=sb.get_simbench_net(code); prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    Lp=prof[('load','p_mw')]; Lq=prof[('load','q_mvar')]; Gp=prof[('sgen','p_mw')]
    pv=net.sgen.type.astype(str).str.contains('PV').values
    tr=int(np.argmax(Gp.values[:,pv].sum(1)-Lp.values.sum(1)))   # max reverse-flow quarter-hour
    tl=int(np.argmax(Lp.values.sum(1)-Gp.values.sum(1)))          # max net-load quarter-hour
    base=net.sn_mva
    # candidate DER buses: buses of the largest PV units (up to 6)
    order=np.argsort(-net.sgen.sn_mva.values*pv)[:6]; J=list(dict.fromkeys(net.sgen.bus.values[order].tolist()))[:6]
    dq=0.01 if 'LV' in code else 0.1
    def setp(t,s):
        net.load.p_mw=Lp.values[t]; net.load.q_mvar=Lq.values[t]
        g=Gp.values[t].copy(); g[pv]*=s; net.sgen.p_mw=g
    def Xm():
        pp.runpp(net); V0=net.res_bus.vm_pu.copy(); S=np.zeros((len(J),len(J)))
        for c,j in enumerate(J):
            g=pp.create_sgen(net,j,p_mw=0,q_mvar=dq,name='probe'); pp.runpp(net)
            S[:,c]=(net.res_bus.vm_pu.loc[J].values-V0.loc[J].values)/(dq/base); net.sgen.drop(g,inplace=True)
        return S,V0
    r={'n_bus':len(net.bus),'n_pv':int(pv.sum()),'DER_buses':J,'t_revflow':tr,'t_peakload':tl,
       'switch_open':int((~net.switch.closed).sum()),'switch_total':len(net.switch),'switch_types':net.switch.et.value_counts().to_dict()}
    setp(tl,1.0); Xpk,V=Xm(); r['peak_load']=dict(Vmin=float(V.min()),Vmax=float(V.max()))
    rows=[]
    for s in [1,2,3,4,6]:
        setp(tr,s); S,V=Xm(); n=np.linalg.norm(Xpk,2)
        rows.append(dict(s=s,Vmax=float(V.max()),n_over105=int((V>1.05).sum()),n_over110=int((V>1.10).sum()),
                         d_vs_peak=float(np.linalg.norm(S-Xpk,2)/n)))
    r['pv_scale']=rows
    setp(tr,1.0); t0=time.time()
    for k in range(40): pp.runpp(net)
    r['runpp_ms']=(time.time()-t0)/40*1e3
    out[code]=r
    print(code, json.dumps({k:v for k,v in r.items() if k!='pv_scale'}))
    for x in rows: print('   PVx%-2d Vmax %.3f  buses>1.05 %3d  >1.10 %3d  ||X-X_peakload||/||X|| %.1f%%'%(x['s'],x['Vmax'],x['n_over105'],x['n_over110'],100*x['d_vs_peak']))
json.dump(out,open('sb_stress.json','w'),indent=1,default=str)
