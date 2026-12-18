"""Compute benchmark (idle, single process): Kundur + REGF1 (200 MVA, 100 MW, bus 7) — continuous TDS and
grid-rounded AndesEnv stepping (I-014 workaround) at several integration steps."""
import sys, time, os, numpy as np, pandas as pd, andes
sys.path.insert(0, __file__.rsplit('/',1)[0]); import andes_snap_patch as P
andes.config_logger(stream_level=50)
out = os.path.join(os.path.dirname(__file__), '..', 'out', 'kundur_regf1_bus7.xlsx')
x = pd.read_excel(andes.get_case("kundur/kundur_full.xlsx"), sheet_name=None)
pv = x['PV'].iloc[[0]].copy(); pv['idx'] = 'PV_GFM'; pv['name'] = 'PV_GFM'; pv['bus'] = 7; pv['Sn'] = 200; pv['Vn'] = 230
pv['p0'] = 1.0; pv['q0'] = 0; pv['v0'] = 1.0; pv['pmax'] = 2; pv['pmin'] = 0; pv['qmax'] = 2; pv['qmin'] = -2
x['PV'] = pd.concat([x['PV'], pv]); x['REGF1'] = pd.DataFrame([dict(idx='GFM_1', u=1, name='GFM_1', bus=7, gen='PV_GFM', Sn=200.0)])
x['Toggler']['u'] = 0
with pd.ExcelWriter(out) as w:
    for k, d in x.items(): d.to_excel(w, sheet_name=k, index=False)
TF = 10.0
ss0 = andes.load(out, no_output=True, default_config=True); assert ss0.PFlow.run(); print("GFM bus Vn", ss0.Bus.Vn.v[ss0.Bus.idx.v.index(7)], "REGF1 n", ss0.REGF1.n, flush=True)
for h in (1/30, 0.01, 0.001, 0.0005):
    ss = andes.load(out, no_output=True, default_config=True); ss.PFlow.run()
    ss.TDS.config.tf = TF; ss.TDS.config.tstep = h; ss.TDS.config.no_tqdm = 1
    w = time.time(); ok = ss.TDS.run(); w = time.time() - w
    print(f"continuous TDS h={h*1000:6.3f} ms: ok={ok} {w/TF:.3f} s wall per simulated s", flush=True)
P.apply(); Env = P.make_fixed_env_class()
for dt, h in ((0.1, 0.01), (0.1, 0.001), (0.02, 0.01)):
    env = Env(case=out, obs=[('GENROU', 'omega'), ('REGF1', 'Pe')], acts=[('SynGen', 'paux', [1, 2, 3, 4])],
              reward_fn=lambda o, a, e: 0.0, dt=dt, tf=TF, tds_config={'tstep': h})
    ws = []
    for ep in range(2):
        env.reset(seed=ep); a = np.zeros(env.action_space.shape); n = 0; w = time.time()
        while True:
            o, r, te, tr, info = env.step(a); n += 1
            if te or tr: break
        ws.append(time.time() - w)
    print(f"AndesEnvFixed dt={dt} h={h*1000:g} ms: t_end={info['t']:.2f} term={te} {1000*np.mean(ws)/n:.2f} ms/step, {np.mean(ws)/TF:.3f} s wall per simulated s", flush=True)
