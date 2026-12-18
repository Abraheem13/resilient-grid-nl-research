# A1 P3: testbed share row for case33bw under A7's PV declaration (FR2-1); reproduces FR Gate 2 MV-rural rows
import simbench as sb, pandapower.networks as pn, numpy as np, warnings, sys
warnings.filterwarnings("ignore")
net=sb.get_simbench_net("1-MV-rural--0-sw")
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
L=prof[("load","p_mw")].sum(axis=1).values; G=prof[("sgen","p_mw")].values; t=net.sgen.type.values
pv=np.isin(t,["lv_RES","PV_MV"]); wind=t=="Wind_MV"; sync=np.isin(t,["Biomass_MV","Hydro_MV"])
print("versions simbench", sb.__version__, "numpy", np.__version__)
for k in (2,3):
    P=k*G[:,pv].sum(1); W=G[:,wind].sum(1); S=G[:,sync].sum(1)
    print(f"MV-rural x{k}: peak load {L.max():.3f} MW; installed PV(lv_RES+PV_MV) scaled {k*net.sgen.p_mw[pv].sum():.2f} MW; wind {net.sgen.p_mw[wind].sum():.2f}; sync {net.sgen.p_mw[sync].sum():.2f}; "
          f"peakPV/peakL {P.max()/L.max():.2f}; IBR share (wind IBR) {(P+W).sum()/(P+W+S).sum():.2f}; (wind non-IBR) {P.sum()/(P+W+S).sum():.2f}; "
          f"%PV>L {100*np.mean(P>L):.1f}; %rev {100*np.mean(P+W+S>L):.1f}; PV energy/load {P.sum()/L.sum():.3f}")
n=pn.case33bw(); Lc=n.load.p_mw.sum()
lm=L/L.max(); pm=G[:,pv].sum(1)/G[:,pv].sum(1).max()
pvmw=0.65*6
Lt=lm*Lc; Pt=pm*pvmw
print(f"case33bw: peak load {Lc:.3f} MW; PV 6x0.65={pvmw:.2f} MW at buses 8,13,17,24,29,32; peakPV/peakL {Pt.max()/Lt.max():.3f}; "
      f"IBR share of local gen energy 1.00 (PV only); %PV>L {100*np.mean(Pt>Lt):.1f}; PV energy/load {Pt.sum()/Lt.sum():.3f}; "
      f"inverter S=1.1P={1.1*0.65:.3f} MVA, Qmax=0.44S={0.44*1.1*0.65:.4f} MVAr per unit; steps {len(Lt)}")
