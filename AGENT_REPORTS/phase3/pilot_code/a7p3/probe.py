import pandapower as pp, pandapower.networks as pn, simbench as sb, numpy as np, warnings; warnings.filterwarnings('ignore')
for net in [pn.case33bw(), sb.get_simbench_net('1-MV-rural--0-sw')]:
    pp.runpp(net, tolerance_mva=1e-10)
    I=net._ppc['internal']; print(list(I.keys()))
    lk=net._pd2ppc_lookups['bus']; print('lookup len',len(lk), 'nppc',net._ppc['bus'].shape, 'nppci', I['bus'].shape, 'ref',I['ref'],'npv',len(I['pv']),'npq',len(I['pq']))
    V=I['V']; vm=net.res_bus.vm_pu.values; idx=lk[net.bus.index.values]
    print('max diff vm via lookup', np.abs(np.abs(V[idx])-vm).max())
