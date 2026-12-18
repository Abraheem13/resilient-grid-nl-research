import numpy as np, pandapower as pp, copy, time
from g1lib import *
for nm,s in [('case33bw',None),('mvrural',2.0)]:
    F=Feeder(nm,s); print(nm, 'der',F.der,'qmax',F.qmax.round(3),'t_peak',F.t_peak,'t_maxrev',F.t_maxrev, 'peakPV/peakL %.2f'%(F.tot_pv.max()/F.tot_l.max()))
    for t in ['mean','peak_nopv',F.t_maxrev]:
        X,err,S,vm=sens_at(F,F.net,t)
        net=F.set_op(copy.deepcopy(F.net),t); pp.runpp(net,tolerance_mva=1e-10); V0=net.res_bus.vm_pu.loc[F.der].values
        Xfd=np.zeros_like(X); dq=1e-3
        for c,b in enumerate(F.der):
            g=pp.create_sgen(net,b,p_mw=0,q_mvar=dq); pp.runpp(net,tolerance_mva=1e-10); Xfd[:,c]=(net.res_bus.vm_pu.loc[F.der].values-V0)/dq; net.sgen.drop(g,inplace=True)
        print(f'  op {t}: solver-vs-pp max|dV| {err:.1e}; Vmin {vm.min():.3f} Vmax {vm.max():.3f}; ||X||2 {n2(X):.4g} pu/MVAr; Jac vs FD rel {n2(X-Xfd)/n2(X):.1e}')
    t0=time.time(); 
    for _ in range(200): S.solve(S.S_from(*op_arrays(F,F.set_op(F.net,'mean'))))
    print('  fixed-point solve time %.0f us'%((time.time()-t0)/200*1e6))
