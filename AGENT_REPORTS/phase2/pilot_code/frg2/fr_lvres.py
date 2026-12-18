import simbench as sb, numpy as np, warnings; warnings.filterwarnings("ignore")
net=sb.get_simbench_net("1-MV-rural--0-sw")
prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
G=prof[("sgen","p_mw")]; t=net.sgen.type.values
lv=G.loc[:,t=="lv_RES"].sum(axis=1).values; hod=(np.arange(len(lv))%96)/4
night=(hod<4)|(hod>=22)
print(f"lv_RES energy share produced 22:00-04:00: {lv[night].sum()/lv.sum():.4f}; max night output / peak: {lv[night].max()/lv.max():.3f}")
