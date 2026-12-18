# IEEE-123 in OpenDSS via two independent engines: DSS C-API (OpenDSSDirect.py) and EPRI C++ (py-dss-interface)
import sys, time, numpy as np
f=sys.argv[1]
import opendssdirect as dss
dss.Text.Command('clear'); dss.Text.Command(f'compile "{f}"'); dss.Solution.Solve()
nb=len(dss.Circuit.AllBusNames()); nn=len(dss.Circuit.AllNodeNames())
v1=dict(zip(dss.Circuit.AllNodeNames(), dss.Circuit.AllBusMagPu()))
print('ODD', dss.Basic.Version()[:60]); print(f'ODD buses {nb} nodes {nn} converged {dss.Solution.Converged()} iters {dss.Solution.Iterations()} regs {dss.RegControls.Count()} pv {dss.PVsystems.Count()} loads {dss.Loads.Count()}')
rng=np.random.default_rng(0); t=time.time(); N=300
for i in range(N): dss.Solution.LoadMult(float(rng.uniform(0.3,1.0))); dss.Solution.Solve()
print(f'ODD {(time.time()-t)/N*1e3:.2f} ms/solve (LoadMult random, regs active)')
dss.Text.Command('set controlmode=off'); dss.Solution.LoadMult(1.0); t=time.time()
for i in range(N): dss.Solution.LoadMult(float(rng.uniform(0.3,1.0))); dss.Solution.Solve()
print(f'ODD {(time.time()-t)/N*1e3:.2f} ms/solve (controlmode off)')
# determinism: same sequence twice
def seq():
    r=np.random.default_rng(1); out=[]
    dss.Text.Command('clear'); dss.Text.Command(f'compile "{f}"')
    for i in range(50): dss.Solution.LoadMult(float(r.uniform(0.3,1.0))); dss.Solution.Solve(); out.append(np.array(dss.Circuit.AllBusMagPu()))
    return np.array(out)
a=seq(); b=seq(); print('ODD repeat bitwise identical:', np.array_equal(a,b))
from py_dss_interface import DSS
d=DSS(); d.text(f'compile "{f}"'); d.solution.solve()
v2=dict(zip(d.circuit.nodes_names, d.circuit.buses_vmag_pu))
common=[k for k in v1 if k in v2]
diff=max(abs(v1[k]-v2[k]) for k in common)
print('PDI EPRI engine nodes', len(v2), 'converged', d.solution.converged, f'max |V_ODD - V_EPRI| over {len(common)} common nodes = {diff:.2e} pu')
