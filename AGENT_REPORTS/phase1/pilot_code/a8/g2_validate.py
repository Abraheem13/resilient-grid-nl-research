"""GFM case validation on Kundur two-area (ANDES 2.0.0): EIG + load-step TDS at several fixed steps.
usage: g2_validate.py MODEL 'json-pars' tstep1,tstep2,...   (MODEL may be 'none')"""
import sys, json, time, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0]); from g0_common import *
model = None if sys.argv[1] == 'none' else sys.argv[1]
pars = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
steps = [float(eval(s)) for s in sys.argv[3].split(',')] if len(sys.argv) > 3 else [1/30, 0.01, 0.001, 0.0005]
TF, TEV, DP = 20.0, 1.0, float(pars.pop('_dp', 1.0))
GSN, GP0 = float(pars.pop('_sn', 200.0)), float(pars.pop('_p0', 1.0))
pars.setdefault('Sn', GSN)

def mk():
    s0 = andes.load(andes.get_case("kundur/kundur_full.xlsx"), no_output=True, default_config=True)
    pq = s0.PQ.idx.v[0]
    alter = dict(idx='LS1', t=TEV, model='PQ', dev=pq, src='Ppf', attr='v', method='+', amount=DP)
    ss = andes.load(andes.get_case("kundur/kundur_full.xlsx"), setup=False, no_output=True, default_config=True)
    # constant-power loads in TDS so that an Alter on Ppf acts (default p2z=1 makes it a no-op)
    ss.PQ.config.p2p, ss.PQ.config.p2i, ss.PQ.config.p2z = 1.0, 0.0, 0.0
    ss.PQ.config.q2q, ss.PQ.config.q2i, ss.PQ.config.q2z = 1.0, 0.0, 0.0
    if model:
        vn = ss.Bus.Vn.v[ss.Bus.idx.v.index(7)]
        ss.add('PV', dict(idx='PV_GFM', name='PV_GFM', bus=7, Sn=GSN, Vn=vn, p0=GP0, q0=0.0, v0=1.0,
                          pmax=GSN/100, pmin=0, qmax=GSN/100, qmin=-GSN/100))
        d = dict(idx='GFM_1', bus=7, gen='PV_GFM'); d.update(pars); ss.add(model, d)
    ss.add('Alter', alter)
    ss.setup()
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0   # disable stock line-trip at t=2 s
    return ss, pq

# --- (a) eigenvalues (pre-disturbance operating point) ---
ss, pq = mk(); ss.PFlow.run(); ss.TDS.init(); ss.EIG.config.plot = 0; ss.EIG.run()
mu = np.array(ss.EIG.mu); osc = mu[np.abs(mu.imag) > 1e-3]
zeta = -osc.real / np.abs(osc)
print(f"MODEL={model} pars={pars} GFM Sn={GSN} p0={GP0*100:.0f} MW  dP_load=+{DP*100:.0f} MW at t={TEV}s")
print(f"EIG: n_states={len(mu)} max Re={mu.real.max():+.4f}  n(Re>1e-6)={(mu.real>1e-6).sum()}  n(|mu|<1e-6)={(np.abs(mu)<1e-6).sum()} "
      f"min zeta(osc)={zeta.min():.4f} at {abs(osc[np.argmin(zeta)].imag)/2/np.pi:.3f} Hz  max|mu|={np.abs(mu).max():.1f} 1/s")
lo = np.argsort(zeta)[:4]
print("     least-damped osc modes:", [f"{osc[i].real:+.3f}±j{abs(osc[i].imag):.2f} (f={abs(osc[i].imag)/2/np.pi:.2f} Hz, zeta={zeta[i]:.3f})" for i in lo[::2]])
for m in [mu[np.argmax(mu.real)]]:
    pass

# --- (b) TDS at several fixed steps ---
def metrics(t, f):
    tg = np.arange(0, TF, 0.001); fg = np.interp(tg, t, f)
    k = tg >= TEV; ff = fg[tg >= TF - 1].mean()
    nad = fg[k].min(); tn = tg[k][np.argmin(fg[k])]
    def rocof(win):
        n = int(round(win/0.001)); d = (fg[n:] - fg[:-n]) / win; tt = tg[n:]
        return np.min(d[(tt >= TEV) & (tt <= TEV + 2)])
    band = 0.01; out = np.where(np.abs(fg - ff) > band)[0]; ts = tg[out[-1]] - TEV if len(out) else 0.0
    return nad, tn - TEV, rocof(0.1), rocof(0.5), ts, ff
res = {}
for h in steps:
    ss, pq = mk(); ss.PFlow.run()
    ss.TDS.config.tf = TF; ss.TDS.config.tstep = h; ss.TDS.config.no_tqdm = 1; ss.TDS.config.criteria = 0
    w = time.time(); ok = ss.TDS.run(); w = time.time() - w
    t = np.array(ss.dae.ts.t); X = ss.dae.ts.x
    om = X[:, np.array(ss.GENROU.omega.a)]; Hw = ss.GENROU.M.v * ss.GENROU.Sn.v
    fcoi = 60 * (om * Hw).sum(1) / Hw.sum()
    m = metrics(t, fcoi)
    extra = ''
    if model:
        vb = ss.dae.ts.y[:, ss.Bus.v.a[ss.Bus.idx.v.index(7)]]
        pe = ss.dae.ts.y[:, getattr(ss, model).Pe.a[0]] if hasattr(getattr(ss, model), 'Pe') else np.zeros_like(t)
        k = t >= TEV
        extra = f" | V7 range [{vb[k].min():.4f},{vb[k].max():.4f}] GFM Pe(MW) {100*pe[0]:.1f}->{100*pe[-1]:.1f} max {100*pe.max():.1f}"
    res[h] = m
    print(f"h={h*1000:7.3f} ms ok={ok} t_end={t[-1]:.2f} n_steps={len(t)} wall={w:6.2f}s ({w/TF:.3f} s/sim-s) | "
          f"nadir={m[0]:.4f} Hz @+{m[1]:.2f}s  RoCoF100ms={m[2]:+.4f} RoCoF500ms={m[3]:+.4f} Hz/s  t_settle(±10mHz)={m[4]:.2f}s  f_final={m[5]:.4f}{extra}")
ref = res[min(steps)]
for h, m in res.items():
    print(f"  diff vs h={min(steps)*1000:g} ms @ h={h*1000:7.3f} ms: d_nadir={1000*(m[0]-ref[0]):+.2f} mHz  d_RoCoF100={1000*(m[2]-ref[2]):+.2f} mHz/s  d_RoCoF500={1000*(m[3]-ref[3]):+.2f} mHz/s  d_tsettle={m[4]-ref[4]:+.3f} s")
