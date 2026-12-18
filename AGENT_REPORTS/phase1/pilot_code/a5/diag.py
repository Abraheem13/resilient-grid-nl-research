import numpy as np, warnings; warnings.filterwarnings('ignore')
import pilot
from pilot import Xc
def exc_invcond(sim):
    dq = np.diff(sim['q'],axis=0); V = sim['V']
    slope = ((V>0.92)&(V<0.98))|((V>1.02)&(V<1.08)); ex = np.where(slope.mean(0)>0.05)[0]
    rc=[]
    for k0 in range(0, len(dq)-60, 60):
        B = dq[k0:k0+60][:,ex]; ev = np.linalg.eigvalsh(B.T@B/60); rc.append(ev[0]/max(ev[-1],1e-30))
    rc = np.array(rc); return np.median(rc), np.mean(rc<1e-3), np.mean(rc<1e-2)
for mode in ['static','lagged']:
    for sn in [0.0, 5e-4]:
        for T in [4320, 4*4320]:
            out=[]
            for seed in range(3):
                sim = pilot.simulate(1.0, 0.0, mode, seed, T=T, sig_n=sn); r = pilot.estimate(sim); out.append(r['rls_exc'])
            ic = exc_invcond(sim)
            print(f"{mode:6s} sn={sn:.0e} T={T//1440:2d}d a=0 s=1: RLS(exc) err {np.mean(out):.3f}±{np.std(out):.3f} | excited-block invcond med {ic[0]:.1e}, frac<1e-3 {ic[1]:.2f}, frac<1e-2 {ic[2]:.2f}")
# single inverter, linear droop, no deadband, static: LS -> -1/k ?
rng = np.random.default_rng(0); j=2; x=Xc[j,j]; k=0.44
for mode in ['static','lag']:
    e = np.cumsum(rng.standard_normal(20000))*1e-4  # random-walk disturbance voltage (white increments)
    V=np.zeros_like(e); q=np.zeros_like(e)
    for t in range(len(e)):
        if mode=='static': q[t] = -k*(e[t])/(1+k*x)
        else: q[t] = -k*(V[t-1] if t else 0)
        V[t] = e[t] + x*q[t]
    dy=np.diff(V); dq=np.diff(q); xh = (dq@dy)/(dq@dq)
    print(f"single inverter linear droop ({mode}), white-increment disturbance: x_true={x:.3f}, LS x_hat={xh:.3f}, -1/k={-1/k:.3f}")
    # OU (coloured increments) for lag case
e = pilot.ou(20000, 30, rng)[:,0]*1e-2; V=np.zeros_like(e); q=np.zeros_like(e)
for t in range(len(e)):
    q[t] = -k*(V[t-1] if t else 0); V[t] = e[t]+x*q[t]
dy=np.diff(V); dq=np.diff(q); print(f"single inverter lag, OU(30) level disturbance: LS x_hat={(dq@dy)/(dq@dq):.3f}")
