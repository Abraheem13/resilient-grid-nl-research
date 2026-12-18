# dV/dQ sensitivity at the most remote bus of SimBench feeders across the year (hourly), via finite differences
import simbench as sb, pandapower as pp, numpy as np, pandas as pd, sys, time, warnings; warnings.filterwarnings('ignore')
out=sys.argv[1]; step=int(sys.argv[2]); res={}
for code in ['1-LV-rural1--0-sw','1-MV-rural--0-sw']:
    net=sb.get_simbench_net(code); prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    pp.runpp(net); 
    # remote bus = max electrical distance proxy: lowest voltage under base PF with loads only
    tb=net.res_bus.vm_pu.idxmin()
    dq=0.01 if 'LV' in code else 0.1  # MVAr
    sg=pp.create_sgen(net,tb,p_mw=0,q_mvar=0,name='probe')
    rows=[]; t0=time.time()
    for t in range(0,35136,step):
        net.load.p_mw=prof[('load','p_mw')].iloc[t].values; net.load.q_mvar=prof[('load','q_mvar')].iloc[t].values
        net.sgen.loc[net.sgen.index!=sg,'p_mw']=prof[('sgen','p_mw')].iloc[t].values
        net.sgen.at[sg,'q_mvar']=0; pp.runpp(net); v0=net.res_bus.vm_pu.at[tb]
        net.sgen.at[sg,'q_mvar']=dq; pp.runpp(net); v1=net.res_bus.vm_pu.at[tb]
        rows.append((t,v0,(v1-v0)/dq))
    print(code,'bus',tb,'n',len(rows),'sec',round(time.time()-t0,1))
    res[code]=pd.DataFrame(rows,columns=['t','v','dvdq']).set_index('t')
pd.to_pickle(res,out)
