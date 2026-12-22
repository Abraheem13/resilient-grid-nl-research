# Extract real SimBench 1-MV-rural--0-sw profiles (2016, 15-min) for case33bw mapping
import simbench as sb, numpy as np, warnings, sys; warnings.filterwarnings('ignore')
net=sb.get_simbench_net('1-MV-rural--0-sw')
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
lp=prof[('load','p_mw')]; lq=prof[('load','q_mvar')]; sg=prof[('sgen','p_mw')]
print('steps',lp.shape, 'loads',net.load.shape[0], 'profiles', net.load.profile.value_counts().head(8).to_dict())
print('sgen types', net.sgen.type.value_counts().to_dict(), 'sgen profiles', net.sgen.profile.value_counts().head(10).to_dict())
# per-load normalised shapes (divide by each load's max)
L=lp.values; Q=lq.values; keep=L.max(0)>0
Ln=L[:,keep]/L[:,keep].max(0); Qn=Q[:,keep]/np.maximum(np.abs(L[:,keep]).max(0),1e-9)
pvidx=net.sgen.index[net.sgen.type.str.contains('PV')|(net.sgen.type=='lv_RES')]
S=sg[pvidx].values; S=S[:,S.max(0)>0]; Sn=S/S.max(0)
# distinct PV shapes
_,u=np.unique(np.round(Sn[48::97],4),axis=1,return_index=True)
print('distinct PV shapes', len(u), 'distinct load shapes', len(np.unique(np.round(Ln[48::97],4),axis=1,return_index=True)[1]))
np.savez_compressed(sys.argv[1], Ln=Ln, Qn=Qn, PVn=Sn[:,sorted(u)], loadprof=net.load.profile.values[keep].astype(str))
