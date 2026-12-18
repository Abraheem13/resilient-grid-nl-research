import sys,warnings,hashlib,numpy as np,pandapower as pp,simbench as sb; warnings.filterwarnings('ignore')
sys.argv[1:]  # threads set via env
net=sb.get_simbench_net('1-MV-rural--0-sw'); prof=sb.get_absolute_values(net,profiles_instead_of_study_cases=True)
rng=np.random.default_rng(int(sys.argv[1])); idx=rng.choice(35136,20,replace=False); h=hashlib.sha256()
for t in idx:
    net.load.p_mw=prof[('load','p_mw')].values[t]; net.load.q_mvar=prof[('load','q_mvar')].values[t]; net.sgen.p_mw=prof[('sgen','p_mw')].values[t]
    pp.runpp(net,tolerance_mva=1e-11); h.update(net.res_bus.vm_pu.values.tobytes()); h.update(net._ppc['internal']['V'].tobytes())
    ppci=net._ppc['internal']; Y=ppci['Ybus'].toarray(); L=np.setdiff1d(np.arange(len(Y)),ppci['ref']); Z=np.linalg.inv(Y[np.ix_(L,L)]); h.update((Z@np.ones(len(L))).tobytes())
print(h.hexdigest()[:16])
