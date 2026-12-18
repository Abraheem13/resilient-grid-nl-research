import simbench as sb, pandas as pd, sys, warnings; warnings.filterwarnings('ignore')
out=sys.argv[1]; res={}
for code in ['1-LV-rural1--0-sw','1-LV-semiurb4--0-sw','1-MV-rural--0-sw']:
    net=sb.get_simbench_net(code)
    prof=sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
    P=prof[('load','p_mw')].sum(axis=1); Q=prof[('load','q_mvar')].sum(axis=1)
    sg=prof[('sgen','p_mw')]; types=net.sgen.type
    pv=sg.loc[:, types[types.str.contains('PV',case=False)].index].sum(axis=1)
    other=sg.sum(axis=1)-pv
    print(code, len(net.bus), len(net.load), len(net.sgen), dict(types.value_counts()), 'peakP',round(P.max(),3),'peakPV',round(pv.max(),3))
    res[code]=pd.DataFrame({'P':P.values,'Q':Q.values,'PV':pv.values,'RESother':other.values})
pd.to_pickle(res,out)
