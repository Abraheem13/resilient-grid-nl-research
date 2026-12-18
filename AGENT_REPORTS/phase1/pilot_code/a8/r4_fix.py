"""I-014 fix test: AndesEnv on IEEE-39 with (A) stock, (B) end-time snap patch, (C) g_scale=0, (D) dyadic tstep/dt.
Compares GENROU omega at env step times with a continuous TDS of the same case and tstep."""
import sys, time, numpy as np, andes
from andes.routines.tds import TDS
from andes.rl import AndesEnv
andes.config_logger(stream_level=50)
CASE = andes.get_case(sys.argv[1] if len(sys.argv)>1 else "ieee39/ieee39_full.xlsx")
TF = 20.0
_orig = TDS.calc_h
def calc_h_snap(self, resume=False, eps=1e-9):
    """Snap dae.t to config.tf when the remaining span is a floating-point residue."""
    rem = self.config.tf - float(self.system.dae.t)
    if 0.0 < rem < eps:
        self.system.dae.t = np.array(float(self.config.tf)) if isinstance(self.system.dae.t, np.ndarray) else float(self.config.tf)
    return _orig(self, resume)

def continuous(tstep):
    ss = andes.load(CASE, default_config=True, no_output=True); ss.PFlow.run()
    ss.TDS.config.tf = TF; ss.TDS.config.tstep = tstep; ss.TDS.config.no_tqdm = 1
    ss.TDS.run(); a = np.array(ss.GENROU.omega.a)
    return ss.dae.ts.t, ss.dae.ts.x[:, a]

def episode(dt, tds_config, n_ep=2):
    env = AndesEnv(case=CASE, obs=[('GENROU','omega')], acts=[('SynGen','paux')],
                   reward_fn=lambda o,a,e: 0.0, dt=dt, tf=TF, tds_config=tds_config)
    out = []
    for ep in range(n_ep):
        obs, _ = env.reset(seed=ep); a = np.zeros(env.action_space.shape); ts, os_ = [], []
        t0 = time.time(); n = 0
        while True:
            obs, r, term, trunc, info = env.step(a); n += 1; ts.append(info['t']); os_.append(obs.copy())
            if term or trunc: break
        out.append((info['t'], term, trunc, n, time.time()-t0, np.array(ts), np.array(os_)))
    return out

variants = {
  'A_stock':        (False, {}),
  'B_snap_patch':   (True,  {}),
  'C_gscale0':      (False, {'g_scale': 0}),
}
for dt in (0.1, 0.01):
    for name, (patch, cfg) in variants.items():
        TDS.calc_h = calc_h_snap if patch else _orig
        res = episode(dt, cfg)
        TDS.calc_h = _orig
        tc, xc = continuous(cfg.get('tstep', 1/30))
        for k, (t, term, trunc, n, w, ts, os_) in enumerate(res):
            if len(ts) > 1:
                ref = np.stack([np.interp(ts, tc, xc[:, j]) for j in range(xc.shape[1])], 1)
                m = ts <= min(t, tc[-1])
                err = np.max(np.abs(os_[m] - ref[m])) * 60
            else: err = float('nan')
            print(f"dt={dt:<5} {name:<13} ep{k}: t_end={t:6.3f} term={term} trunc={trunc} steps={n} wall={w:5.2f}s ({1000*w/n:.2f} ms/step) max|f-f_cont|={err:.2e} Hz")
# D: dyadic grid, stock code
for dt, ts_ in ((0.125, 1/32), (1/64, 1/64)):
    res = episode(dt, {'tstep': ts_}, n_ep=1)
    t, term, trunc, n, w, *_ = res[0]
    print(f"D_dyadic dt={dt} tstep={ts_}: t_end={t:.4f} term={term} trunc={trunc} steps={n} wall={w:.2f}s")
