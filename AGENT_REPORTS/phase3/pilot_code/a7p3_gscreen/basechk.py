import simbench as sb, numpy as np, pandapower as pp, warnings, copy; warnings.filterwarnings('ignore')
# MV-rural: do the two DER rules coincide? (procedure check, G1 feeder)
net=sb.get_simbench_net('1-MV-rural--0-sw'); t=net.sgen.type.values; pv=np.isin(t,['lv_RES','PV_MV']); sn=net.sgen.sn_mva.values*np.where(pv,2,1)
bt={}
for b,v,p in zip(net.sgen.bus.values,sn,pv):
    if p: bt[b]=bt.get(b,0)+v
print('MV-rural bus-total top6', sorted(bt,key=lambda b:(-bt[b],b))[:6], 'G1 used [28, 17, 80, 12, 74, 82]')
for code,s in [('1-MV-semiurb--0-sw',3.600),('1-MV-urban--0-sw',6.791),('1-MV-comm--0-sw',6.366)]:
    net=sb.get_simbench_net(code); prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    Lp=prof[('load','p_mw')].values; Lq=prof[('load','q_mvar')].values; G=prof[('sgen','p_mw')].values
    pv=np.array(['PV' in x or x=='lv_RES' for x in net.sgen.type.values])
    tp=int(np.argmax(Lp.sum(1))); tr=int(np.argmax(s*G[:,pv].sum(1)-Lp.sum(1)))
    for lab,tt,pvon in [('peak, no PV',tp,0),('max reverse flow',tr,1)]:
        n=copy.deepcopy(net); n.load.p_mw=Lp[tt]; n.load.q_mvar=Lq[tt]; g=G[tt].copy(); g[pv]*=s*pvon; n.sgen.p_mw=g
        pp.runpp(n); print(f'{code} {lab} t={tt}: V {n.res_bus.vm_pu.min():.3f}-{n.res_bus.vm_pu.max():.3f}, max line {n.res_line.loading_percent.max():.0f}%, max trafo {n.res_trafo.loading_percent.max():.0f}%')
