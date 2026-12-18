# Balanced radial AC power flow by backward/forward sweep (numpy), validated against pandapower on case33bw
import numpy as np, pandapower as pp, pandapower.networks as pn, time, warnings; warnings.filterwarnings('ignore')
net=pn.case33bw(); base=net.sn_mva; zb=net.bus.vn_kv.values[0]**2/base; nb=len(net.bus)
ln=net.line[net.line.in_service]; par=-np.ones(nb,int); z=np.zeros(nb,complex)
for _,l in ln.iterrows(): par[int(l.to_bus)]=int(l.from_bus); z[int(l.to_bus)]=(l.r_ohm_per_km+1j*l.x_ohm_per_km)*l.length_km/zb
# B: bus->branch incidence (branch k = edge into bus k); T[k,i]=1 if bus i downstream of (or equal to) k
T=np.zeros((nb,nb))
for i in range(1,nb):
    j=i
    while j>0: T[j,i]=1; j=par[j]
T=T[1:,1:]; Z=z[1:]
def bfs(S, v0=1.0, tol=1e-10, it=50):
    V=np.full(nb-1, v0, complex)
    for k in range(it):
        I=np.conj(S/V)                    # load current (S = consumption, pu)
        Ib=T@I                            # branch currents
        Vn=v0 - (T.T@(Z*Ib))              # voltage drops along path
        if np.max(np.abs(Vn-V))<tol: V=Vn; break
        V=Vn
    return V,k
S=np.zeros(nb,complex)
for _,L in net.load.iterrows(): S[int(L.bus)]+= (L.p_mw+1j*L.q_mvar)/base
S=S[1:]; rng=np.random.default_rng(0); err=0; t=time.time(); N=2000; its=[]
for n in range(N):
    V,k=bfs(S*rng.uniform(0.3,1.0)); its.append(k)
tb=(time.time()-t)/N
for lf in [0.3,1.0]:
    net.load.p_mw*=lf/ (1 if lf==0.3 else 1); 
net=pn.case33bw(); pp.runpp(net,tolerance_mva=1e-10); V,k=bfs(S)
err=np.max(np.abs(np.abs(V)-net.res_bus.vm_pu.values[1:]))
print(f"BFS case33bw: {tb*1e6:.0f} us/PF, mean iters {np.mean(its):.1f}, max |V_bfs - V_pandapower| at full load = {err:.2e} pu")
