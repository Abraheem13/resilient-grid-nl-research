# FR Gate 2 independent re-check of inverter-interfaced shares on the two main feeders
import simbench as sb, pandapower.networks as pn, numpy as np, warnings
warnings.filterwarnings("ignore")
net=sb.get_simbench_net("1-MV-rural--0-sw")
print("simbench", sb.__version__)
print(net.sgen.groupby("type").agg(n=("p_mw","size"),p_mw=("p_mw","sum"),sn=("sn_mva","sum")).round(2))
print("lv_RES profiles:", net.sgen[net.sgen.type=="lv_RES"].profile.value_counts().to_dict())
print("PV_MV profiles:", net.sgen[net.sgen.type=="PV_MV"].profile.value_counts().to_dict())
print("Wind profiles:", net.sgen[net.sgen.type=="Wind_MV"].profile.value_counts().to_dict())
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
L=prof[("load","p_mw")].sum(axis=1).values; G=prof[("sgen","p_mw")].values; t=net.sgen.type.values
pv=np.isin(t,["lv_RES","PV_MV"]); pvmv=t=="PV_MV"; wind=t=="Wind_MV"; sync=np.isin(t,["Biomass_MV","Hydro_MV"])
print(f"steps {len(L)}; peak load {L.max():.2f} MW; load energy {L.sum()*0.25:.0f} MWh")
print(f"unscaled energy/load: PV_MV {G[:,pvmv].sum()/L.sum():.3f}, lv_RES {G[:,t=='lv_RES'].sum()/L.sum():.3f}, wind {G[:,wind].sum()/L.sum():.3f}, sync {G[:,sync].sum()/L.sum():.3f}")
for k in (1,2,3):
    P=k*G[:,pv].sum(1); W=G[:,wind].sum(1); S=G[:,sync].sum(1)
    for lab,ibr,nonibr in (("wind=IBR",P+W,S),("wind=non-IBR",P,W+S)):
        print(f"PVx{k} [{lab:12s}] peakPV/peakLoad={P.max()/L.max():.2f} peakIBR/peakLoad={ibr.max()/L.max():.2f} "
              f"IBR share of local gen energy={ibr.sum()/(ibr+nonibr).sum():.2f} IBR energy/load={ibr.sum()/L.sum():.2f} "
              f"%steps IBR>load={100*np.mean(ibr>L):.0f} %steps PV>load={100*np.mean(P>L):.0f} %steps reverse flow (all gen>load)={100*np.mean(P+W+S>L):.0f}")
    # scaling PV_MV only (A10 caveat)
    Pm=G[:,t=='lv_RES'].sum(1)+k*G[:,pvmv].sum(1)
    print(f"   PV_MV-only x{k}: peakPV/peakLoad={Pm.max()/L.max():.2f}")
n=pn.case33bw(); Lc=n.load.p_mw.sum()
print(f"case33bw: sgen rows {len(n.sgen)}; peak load {Lc:.3f} MW; A5 pilot PV 6x0.6={3.6/Lc:.2f} x peak load; 6 x P for >=1.0: P>={Lc/6:.3f} MW")
