import simbench as sb, pandapower.networks as pn, warnings
warnings.filterwarnings("ignore")
for code in ["1-MV-rural--0-sw","1-MV-rural--0-no_sw"]:
    try:
        net=sb.get_simbench_net(code); break
    except Exception as e: print(code,e)
pv=net.sgen[net.sgen.type.str.contains("PV",case=False)]
print("MV-rural sgen types:", net.sgen.type.value_counts().to_dict())
print("sgen total MW", round(net.sgen.p_mw.sum(),2), "PV MW", round(pv.p_mw.sum(),2), "load MW", round(net.load.p_mw.sum(),2))
print("ext_grid", len(net.ext_grid), "gen", len(net.gen))
# peak via profiles
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
L=prof[("load","p_mw")].sum(axis=1); S=prof[("sgen","p_mw")].sum(axis=1)
pvcols=[i for i in net.sgen.index if "PV" in str(net.sgen.type[i]).upper()]
P=prof[("sgen","p_mw")][pvcols].sum(axis=1)
print("peak load", round(L.max(),2), "peak sgen", round(S.max(),2), "peak PV", round(P.max(),2))
for k in (1,2,3):
    print(f"PVx{k}: peak PV/peak load = {k*P.max()/L.max():.2f}; max inst (k*PV+other sgen)/load = {((k*P+(S-P))/L).max():.2f}; annual energy share (k*PV+other)/load = {((k*P+(S-P)).sum()/L.sum()):.2f}")
n=pn.case33bw(); print("case33bw sgen:",len(n.sgen),"load MW",round(n.load.p_mw.sum(),3))
