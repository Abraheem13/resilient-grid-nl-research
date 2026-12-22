import simbench as sb, numpy as np, pandapower.topology as top, networkx as nx, warnings, copy; warnings.filterwarnings('ignore')
for code in ['1-MV-semiurb--0-sw','1-MV-urban--0-sw','1-MV-comm--0-sw']:
    net=sb.get_simbench_net(code); prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    G=prof[('sgen','p_mw')].values; L=prof[('load','p_mw')].sum(1).values; t=net.sgen.type.values
    print('=====',code,'sn_mva',net.sn_mva,'bus',len(net.bus),'line',len(net.line),'trafo',len(net.trafo),'sgen',len(net.sgen),'load',len(net.load),'ext vm',net.ext_grid.vm_pu.values)
    print(net.sgen.groupby('type').agg(n=('sn_mva','size'),sn=('sn_mva','sum')).round(2).to_dict())
    print('profiles by type:', {ty: net.sgen[net.sgen.type==ty].profile.value_counts().to_dict() for ty in set(t)})
    pv=np.array(['PV' in x or x=='lv_RES' for x in t])
    h=(np.arange(len(L))%96)/4; night=(h>=22)|(h<4)
    for ty in set(t): print(f'  {ty}: energy share 22-04h = {G[night][:,t==ty].sum()/max(G[:,t==ty].sum(),1e-9):.4f}, energy/load {G[:,t==ty].sum()/L.sum():.3f}')
    P=G[:,pv].sum(1); s=2.0*L.max()/P.max(); print(f'  peak load {L.max():.2f} MW; peak PV(unscaled) {P.max():.2f}; ratio {P.max()/L.max():.3f}; scale s for 2.0 = {s:.3f}')
    opn=net.switch[~net.switch.closed]; print('  open switches', len(opn), opn.et.value_counts().to_dict())
    c0=None
    g=top.create_nxgraph(net,respect_switches=True,multi=True); c0=g.number_of_edges()-g.number_of_nodes()+nx.number_connected_components(g)
    for i in opn.index:
        n=copy.deepcopy(net); n.switch.at[i,'closed']=True; g=top.create_nxgraph(n,respect_switches=True,multi=True)
        c=g.number_of_edges()-g.number_of_nodes()+nx.number_connected_components(g); print(f'    sw {i} et {opn.at[i,"et"]} bus {opn.at[i,"bus"]} el {opn.at[i,"element"]} -> cyclomatic {c0}->{c}', opn.at[i,'name'])
    sn=net.sgen.sn_mva.values*np.where(pv,s,1); bt={}
    for b,v,p in zip(net.sgen.bus.values,sn,pv):
        if p: bt[b]=bt.get(b,0)+v
    top6=sorted(bt,key=lambda b:(-bt[b],b))[:6]; order=net.sgen.bus.values[np.argsort(-net.sgen.sn_mva.values*pv,kind='stable')]
    g1=list(dict.fromkeys(order.tolist()))[:6]
    print('  DER bus-total rule:',top6,[round(bt[b],3) for b in top6],' | G1 largest-sgen rule:',g1, 'same set' if set(top6)==set(g1) else 'DIFFERENT')
    print('  unsupplied base:', len(top.unsupplied_buses(net)))
