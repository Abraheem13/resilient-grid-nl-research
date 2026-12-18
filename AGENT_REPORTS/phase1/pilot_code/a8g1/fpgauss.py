# Independent fixed-point (implicit Z-bus Gauss / BFS-equivalent) AC solver on pandapower's Ybus;
# validates against pandapower NR at many operating points on case33bw, SimBench LV-rural1, MV-rural.
import sys, time, warnings, numpy as np, pandapower as pp, pandapower.networks as pn, simbench as sb
warnings.filterwarnings('ignore')
def prep(net):
    pp.runpp(net, tolerance_mva=1e-11, numba=NUMBA); ppci=net._ppc['internal']
    Y=ppci['Ybus'].toarray(); ref=ppci['ref']; assert len(ppci['pv'])==0
    L=np.setdiff1d(np.arange(Y.shape[0]),ref); Z=np.linalg.inv(Y[np.ix_(L,L)]); w=Z@(Y[np.ix_(L,ref)]@ppci['V'][ref])
    return Z,w,L,ppci
def solve(Z,w,S,V,tol=1e-12):
    for k in range(200):
        Vn=Z@np.conj(S/V)-w
        if np.max(np.abs(Vn-V))<tol: return Vn,k+1
        V=Vn
    raise RuntimeError('no conv')
NUMBA=bool(int(sys.argv[1])) if len(sys.argv)>1 else False
rng=np.random.default_rng(0)
for name in ['case33bw','1-LV-rural1--0-sw','1-MV-rural--0-sw']:
    net=pn.case33bw() if name=='case33bw' else sb.get_simbench_net(name)
    if name=='case33bw': Lp=net.load.p_mw.values[None]*rng.uniform(0.3,1,(24,1)); Lq=net.load.q_mvar.values[None]*Lp/net.load.p_mw.values[None]; Gp=None
    else:
        prof=sb.get_absolute_values(net,profiles_instead_of_study_cases=True); idx=rng.choice(len(prof[('load','p_mw')]),24,replace=False)
        Lp=prof[('load','p_mw')].values[idx]; Lq=prof[('load','q_mvar')].values[idx]; Gp=prof[('sgen','p_mw')].values[idx]*2.0  # PV x2 stress
    errs=[]; its=[]; tfp=0; tnr=0
    for t in range(len(Lp)):
        net.load.p_mw=Lp[t]; net.load.q_mvar=Lq[t]
        if Gp is not None: net.sgen.p_mw=Gp[t]
        t0=time.perf_counter(); Z,w,L,ppci=prep(net); tnr+=time.perf_counter()-t0
        S=ppci['Sbus'][L] if 'Sbus' in ppci else None
        if S is None:
            from pandapower.pypower.makeSbus import makeSbus
            S=makeSbus(ppci['baseMVA'],ppci['bus'],ppci['gen'])[L]
        t0=time.perf_counter(); V,k=solve(Z,w,S,np.ones(len(L),complex)); tfp+=time.perf_counter()-t0
        errs.append(np.max(np.abs(V-ppci['V'][L]))); its.append(k)
    print(f'{name}: nbus_int {len(L)+1}, max|V_fp - V_NR| over 24 pts = {max(errs):.1e} pu, iters {min(its)}-{max(its)}, fp solve {tfp/len(Lp)*1e6:.0f} us, pandapower runpp+extract {tnr/len(Lp)*1e3:.1f} ms (numba={NUMBA})')
