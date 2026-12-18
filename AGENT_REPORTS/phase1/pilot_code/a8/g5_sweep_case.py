"""EIG sweep on a GFM case: for each 'k=v,k=v' set, alter GFM params (on the case file's device) and report
the rightmost eigenvalue and top participating states. usage: g5_sweep_case.py CASE MODEL 'k=v,..' ..."""
import sys, numpy as np, andes
andes.config_logger(stream_level=50)
case, gm = sys.argv[1], sys.argv[2]
for spec in sys.argv[3:] or ['']:
    ss = andes.load(case, setup=False, no_output=True, default_config=True)
    ss.setup()
    G = getattr(ss, gm)
    for kv in filter(None, spec.split(',')):
        k, v = kv.split('='); G.set(k, G.idx.v[0], float(v), base='device')
    for i in range(ss.Toggle.n): ss.Toggle.u.v[i] = 0
    ok = ss.PFlow.run(); ss.TDS.init(); ss.EIG.config.plot = 0; ss.EIG.run()
    mu = np.array(ss.EIG.mu); i = int(np.argmax(mu.real)); N = np.asarray(ss.EIG.N); W = np.asarray(ss.EIG.W)
    p = np.abs(W[:, i]*N[:, i]); p /= p.sum(); top = np.argsort(-p)[:5]
    npos = (mu.real > 1e-6).sum()
    print(f"{spec or 'defaults':<28} init|g|={np.abs(ss.dae.g).max():.1e} n_unstable={npos} max Re={mu[i].real:+8.3f} f={abs(mu[i].imag)/2/np.pi:6.2f} Hz | "
          + ", ".join(f"{ss.EIG.x_name[j].replace(' '+gm+' ','@')}:{p[j]:.2f}" for j in top))
