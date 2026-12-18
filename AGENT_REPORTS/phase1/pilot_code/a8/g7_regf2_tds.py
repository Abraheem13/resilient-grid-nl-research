"""REGF2 unstable config (Sn=100 MVA, p0=100 MW, defaults) with a +100 MW load step at t=1 s: 1/30 s vs 10 ms vs 1 ms."""
import time, numpy as np, andes
andes.config_logger(stream_level=50)
for mf in (0.15, 1.0):
  for h in (1/30, 0.01, 0.001):
    ss = andes.load(andes.get_case("kundur/kundur_full.xlsx"), setup=False, no_output=True, default_config=True)
    ss.PQ.config.p2p, ss.PQ.config.p2z, ss.PQ.config.q2q, ss.PQ.config.q2z = 1.0, 0.0, 1.0, 0.0
    vn = ss.Bus.Vn.v[ss.Bus.idx.v.index(7)]
    ss.add('PV', dict(idx='PV_GFM', bus=7, Sn=100, Vn=vn, p0=1.0, q0=0, v0=1.0, pmax=2, pmin=0, qmax=2, qmin=-2))
    ss.add('REGF2', dict(idx='GFM_1', bus=7, gen='PV_GFM', Sn=100, mf=mf))
    ss.add('Alter', dict(idx='LS1', t=1.0, model='PQ', dev='PQ_0', src='Ppf', attr='v', method='+', amount=1.0)); ss.setup()
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0
    ss.PFlow.run(); ss.TDS.config.tf=3; ss.TDS.config.tstep=h; ss.TDS.config.no_tqdm=1; ss.TDS.config.criteria=0
    w=time.time(); ok=ss.TDS.run(); w=time.time()-w
    t=ss.dae.ts.t; v=ss.dae.ts.y[:, ss.Bus.v.a[ss.Bus.idx.v.index(7)]]; k=t>=1
    print(f"mf={mf} h={h*1000:6.3f} ms: ok={ok} t_end={t[-1]:.3f} V7 after step [{v[k].min():.4f}, {v[k].max():.4f}] wall {w:.1f}s")
