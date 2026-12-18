import simbench as sb, numpy as np, warnings
warnings.filterwarnings("ignore")
net=sb.get_simbench_net("1-MV-rural--0-sw")
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
L=prof[("load","p_mw")].sum(axis=1).values; G=prof[("sgen","p_mw")].values
t=net.sgen.type.values
pv=np.isin(t,["lv_RES","PV_MV"]); wind=t=="Wind_MV"; sync=np.isin(t,["Biomass_MV","Hydro_MV"])
print("installed MW: PV",round(net.sgen.p_mw[pv].sum(),2),"wind",round(net.sgen.p_mw[wind].sum(),2),"sync",round(net.sgen.p_mw[sync].sum(),2),"| peak load",round(L.max(),2))
for k in (1,2,3):
    P=k*G[:,pv].sum(1); W=G[:,wind].sum(1); Sy=G[:,sync].sum(1)
    ibr=P+W; share=ibr/(ibr+Sy)
    print(f"PVx{k}: peakPV/peakLoad={P.max()/L.max():.2f}; hours with (PV+wind)>load: {100*np.mean(ibr>L):.0f}%; IBR share of local gen (energy)={ibr.sum()/(ibr+Sy).sum():.2f}; local IBR energy / load energy={ibr.sum()/L.sum():.2f}")
