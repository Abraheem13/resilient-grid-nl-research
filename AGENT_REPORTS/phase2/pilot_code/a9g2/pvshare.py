# A9 Gate 2: inverter-interfaced generation share on the two main feeders (FR X6)
import simbench as sb, pandapower.networks as pn, numpy as np
net=sb.get_simbench_net('1-MV-rural--0-sw')
prof=sb.get_absolute_values(net,profiles_instead_of_study_cases=True)
print('sgen types:', net.sgen.type.value_counts().to_dict())
print('sgen MVA by type:', net.sgen.groupby('type').sn_mva.sum().round(2).to_dict())
print('sgen p_mw by type:', net.sgen.groupby('type').p_mw.sum().round(2).to_dict())
print('load p_mw sum (static):', round(net.load.p_mw.sum(),2), ' sn_mva sum', round(net.load.sn_mva.sum(),2) if 'sn_mva' in net.load else None)
L=prof[('load','p_mw')].sum(axis=1); G=prof[('sgen','p_mw')]
pvmask=net.sgen.type.str.contains('PV|RES').values
Gpv=G.loc[:,pvmask].sum(axis=1); Gall=G.sum(axis=1)
print('peak load MW', round(L.max(),2), ' min load', round(L.min(),2))
print('peak sgen(all) MW', round(Gall.max(),2), ' peak PV/RES MW', round(Gpv.max(),2))
print('energy share sgen/load', round(Gall.sum()/L.sum(),3), ' PV/RES', round(Gpv.sum()/L.sum(),3))
for k in [1,2,3]:
    print(f'x{k}: peakPV/peakLoad={k*Gpv.max()/L.max():.2f}  max instantaneous PV/load={np.nanmax((k*Gpv/L).values):.2f}  annual PV energy/load={k*Gpv.sum()/L.sum():.2f}')
n=pn.case33bw(); print('case33bw sgen rows:', len(n.sgen), ' load MW', round(n.load.p_mw.sum(),3))
