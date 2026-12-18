"""Validate a GFM case file: EIG at the operating point + load step (+DP MW on PQ_0, bus 7, at t=1 s) at several
fixed steps; constant-power loads in TDS. usage: g4_validate_case.py CASE.xlsx GFMMODEL tsteps [DP_pu] [TF]"""
import sys, time, numpy as np, andes
andes.config_logger(stream_level=50)
case, gm = sys.argv[1], sys.argv[2]
steps = [float(eval(s)) for s in sys.argv[3].split(',')]
DP = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
TF = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
TEV = 1.0
def mk():
    ss = andes.load(case, setup=False, no_output=True, default_config=True)
    ss.PQ.config.p2p, ss.PQ.config.p2i, ss.PQ.config.p2z = 1.0, 0.0, 0.0
    ss.PQ.config.q2q, ss.PQ.config.q2i, ss.PQ.config.q2z = 1.0, 0.0, 0.0
    ss.add('Alter', dict(idx='LS1', t=TEV, model='PQ', dev='PQ_0', src='Ppf', attr='v', method='+', amount=DP))
    ss.setup()
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0
    return ss
ss = mk(); assert ss.PFlow.run(); ss.TDS.init()
print(f"CASE={case.rsplit('/',1)[-1]} GFM={gm} init max|g|={np.abs(ss.dae.g).max():.2e}  dP=+{DP*100:.0f} MW at t={TEV}s  Toggle disabled")
ss.EIG.config.plot = 0; ss.EIG.run(); mu = np.array(ss.EIG.mu)
osc = mu[np.abs(mu.imag) > 1e-3]; zeta = -osc.real/np.abs(osc); lo = np.argsort(zeta)
print(f"EIG: n={len(mu)} max Re={mu.real.max():+.2e} n(Re>1e-6)={(mu.real>1e-6).sum()} n(|mu|<1e-6)={(np.abs(mu)<1e-6).sum()} max|mu|={np.abs(mu).max():.1f}")
seen=set()
for i in lo:
    key=round(abs(osc[i].imag),2)
    if key in seen: continue
    seen.add(key); print(f"     mode {osc[i].real:+9.3f} ± j{abs(osc[i].imag):8.2f}  f={abs(osc[i].imag)/2/np.pi:7.2f} Hz  zeta={zeta[i]:.3f}")
    if len(seen) >= 4: break
def metrics(t, f):
    tg = np.arange(0, TF, 0.001); fg = np.interp(tg, t, f); k = tg >= TEV; ff = fg[tg >= TF-1].mean()
    nad = fg[k].min(); tn = tg[k][np.argmin(fg[k])] - TEV
    def rocof(win):
        n = int(round(win/0.001)); d = (fg[n:]-fg[:-n])/win; tt = tg[n:]; return d[(tt>=TEV)&(tt<=TEV+2)].min()
    out = np.where(np.abs(fg-ff) > 0.01)[0]; ts = tg[out[-1]]-TEV if len(out) else 0.0
    return nad, tn, rocof(0.1), rocof(0.5), ts, ff
res = {}
for h in steps:
    ss = mk(); ss.PFlow.run()
    ss.TDS.config.tf = TF; ss.TDS.config.tstep = h; ss.TDS.config.no_tqdm = 1; ss.TDS.config.criteria = 0
    w = time.time(); ok = ss.TDS.run(); w = time.time()-w
    t = np.array(ss.dae.ts.t); X = ss.dae.ts.x; Y = ss.dae.ts.y
    om = X[:, np.array(ss.GENROU.omega.a)]; Hw = ss.GENROU.M.v*ss.GENROU.Sn.v
    fcoi = 60*(om*Hw).sum(1)/Hw.sum()
    G = getattr(ss, gm); fg = 60 + Y[:, G.dw_y.a[0]]/(2*np.pi) if G.dw_y.v_code == 'y' else 60 + X[:, G.dw_y.a[0]]/(2*np.pi)
    pe = Y[:, G.Pe.a[0]]*100; vb = Y[:, ss.Bus.v.a[ss.Bus.idx.v.index(2)]]
    m = metrics(t, fcoi); mg = metrics(t, fg); res[h] = (m, mg)
    k = t >= TEV
    print(f"h={h*1000:7.3f} ms ok={ok} steps={len(t)} wall={w:6.2f}s ({w/TF:.3f} s/sim-s) | COI: nadir={m[0]:.4f} Hz (+{m[1]:.2f}s) "
          f"RoCoF100={m[2]:+.4f} RoCoF500={m[3]:+.4f} Hz/s ts={m[4]:.2f}s ff={m[5]:.4f} | GFM: nadir={mg[0]:.4f} RoCoF100={mg[2]:+.4f} "
          f"Pe {pe[0]:.1f}->{pe[-1]:.1f} (max {pe[k].max():.1f}) MW V2 [{vb[k].min():.4f},{vb[k].max():.4f}]")
r = min(steps); (m0, g0) = res[r]
for h, (m, g) in res.items():
    print(f"  vs {r*1000:g} ms @h={h*1000:7.3f}: COI d_nadir={1000*(m[0]-m0[0]):+.2f} mHz d_RoCoF100={1000*(m[2]-m0[2]):+.2f} d_RoCoF500={1000*(m[3]-m0[3]):+.2f} mHz/s d_ts={m[4]-m0[4]:+.3f}s | "
          f"GFM d_nadir={1000*(g[0]-g0[0]):+.2f} mHz d_RoCoF100={1000*(g[2]-g0[2]):+.2f} mHz/s")
