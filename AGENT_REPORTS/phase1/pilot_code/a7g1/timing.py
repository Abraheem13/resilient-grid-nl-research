import time, numpy as np, pandapower as pp, pandapower.networks as pn, warnings; warnings.filterwarnings('ignore')
net=pn.case33bw(); p0=net.load.p_mw.values.copy(); rng=np.random.default_rng(0)
for kw,lab in [(dict(),'pandapower NR default'),(dict(lightsim2grid=True),'pandapower+lightsim2grid'),(dict(init='results'),'pandapower warm start')]:
    try:
        pp.runpp(net,**kw); t=time.time(); N=200
        for i in range(N): net.load.p_mw=p0*rng.uniform(0.3,1.0); pp.runpp(net,**kw)
        print(f'case33bw {lab}: {(time.time()-t)/N*1e3:.1f} ms/PF')
    except Exception as e: print(lab,'failed',type(e).__name__,str(e)[:100])
# LinDistFlow step cost
from ldf_feeder import build
_,R,X,p,q,_=build(); t=time.time(); N=20000
for i in range(N): v=1-R@(p*rng.uniform(0.3,1))-X@q
print(f'case33bw LinDistFlow: {(time.time()-t)/N*1e6:.1f} us/step')
import opendssdirect as dss
f='/tmp/claude-0/s/127954732872/scratchpad/a7/repos/edt/Version8/Distrib/IEEETestCases/123Bus/IEEE123Master.dss'
dss.Text.Command(f'compile "{f}"'); dss.Solution.Solve(); t=time.time(); N=500
for i in range(N): dss.Solution.LoadMult(float(rng.uniform(0.3,1.0))); dss.Solution.Solve()
print(f'IEEE-123 OpenDSS: buses {len(dss.Circuit.AllBusNames())}, converged {dss.Solution.Converged()}, {(time.time()-t)/N*1e3:.2f} ms/solve')
