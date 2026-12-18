"""REGF2 ~77 Hz mode: which factor (rating/coupling reactance vs loading vs mf) and what the time step does."""
import sys, time, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0]); from g0_common import *
def rightmost(Sn, p0, extra=None):
    ss = andes.load(andes.get_case("kundur/kundur_full.xlsx"), setup=False, no_output=True, default_config=True)
    vn = ss.Bus.Vn.v[ss.Bus.idx.v.index(7)]
    ss.add('PV', dict(idx='PV_GFM', bus=7, Sn=Sn, Vn=vn, p0=p0, q0=0, v0=1.0, pmax=2*Sn/100, pmin=0, qmax=2*Sn/100, qmin=-2*Sn/100))
    d = dict(idx='GFM_1', bus=7, gen='PV_GFM', Sn=Sn); d.update(extra or {}); ss.add('REGF2', d); ss.setup()
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0
    ss.PFlow.run(); ss.TDS.init(); ss.EIG.config.plot=0; ss.EIG.run(); mu=np.array(ss.EIG.mu); i=int(np.argmax(mu.real))
    return ss, mu[i]
print("Sn[MVA] p0[MW] loading xf_sys   extra        -> rightmost eigenvalue")
for Sn, p0, ex in [(100,1.0,{}),(100,0.5,{}),(100,0.1,{}),(200,1.0,{}),(200,2.0,{}),(100,1.0,{'xf':0.1}),(200,2.0,{'xf':0.4}),
                   (100,1.0,{'mf':0.5}),(100,1.0,{'mf':1.0}),(100,1.0,{'mf':1.5})]:
    ss, m = rightmost(Sn, p0, ex); xf = ex.get('xf', 0.2)
    print(f"{Sn:6.0f} {100*p0:7.0f} {p0*100/Sn:6.2f} {xf*100/Sn:6.3f}  {str(ex):<12} -> {m.real:+8.3f} ± j{abs(m.imag):7.2f} ({abs(m.imag)/2/np.pi:6.2f} Hz)")
# numerical: trapezoidal amplification of lambda = 6.465 + j485.24 per unit time
lam = 6.465+485.24j
for h in (1/30, 0.01, 0.001, 0.0005):
    z = h*lam/2; g = abs((1+z)/(1-z)); ang = np.angle((1+z)/(1-z))
    print(f"ITM h={h*1000:6.3f} ms: |G|={g:.5f} -> numerical growth rate {np.log(g)/h:+.3f} 1/s (true {lam.real:+.3f}); "
          f"numerical freq {ang/h/2/np.pi:6.2f} Hz (true {lam.imag/2/np.pi:.2f})")
# time-domain: unstable config (Sn=100, p0=100 MW), no disturbance, 3 s
for h in (1/30, 0.01, 0.001):
    ss = andes.load(andes.get_case("kundur/kundur_full.xlsx"), setup=False, no_output=True, default_config=True)
    vn = ss.Bus.Vn.v[ss.Bus.idx.v.index(7)]
    ss.add('PV', dict(idx='PV_GFM', bus=7, Sn=100, Vn=vn, p0=1.0, q0=0, v0=1.0, pmax=2, pmin=0, qmax=2, qmin=-2))
    ss.add('REGF2', dict(idx='GFM_1', bus=7, gen='PV_GFM', Sn=100)); ss.setup()
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0
    ss.PFlow.run(); ss.TDS.config.tf=3; ss.TDS.config.tstep=h; ss.TDS.config.no_tqdm=1; ss.TDS.config.criteria=0
    w=time.time(); ok=ss.TDS.run(); w=time.time()-w
    v=ss.dae.ts.y[:, ss.Bus.v.a[ss.Bus.idx.v.index(7)]]
    print(f"TDS h={h*1000:6.3f} ms, no disturbance, 3 s: ok={ok} t_end={ss.dae.ts.t[-1]:.3f} V7 range [{v.min():.4f}, {v.max():.4f}] wall {w:.1f}s")
