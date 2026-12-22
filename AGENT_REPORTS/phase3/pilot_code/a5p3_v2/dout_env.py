# Exact (Wolfe) truth-to-hull distances over the whole sampled envelope, frozen H = C612 + X0; spectral, rel ||X0||
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import env_gen as G, deltaout as D
from wolfe import Hull
n0 = np.linalg.norm(D.X0m, 2); V = np.vstack([np.load('../VC612.npy'), (D.X0m/n0)[None]]); H = Hull(V)
for nm, X in (('main (34 cfg x 24 d x 4 h x 5 q-modes)', G.main), ('hold-out (4000 random cfg/day/minute/q)', G.hold)):
    d = np.array([np.linalg.norm(x - H.proj(x)[0], 2) for x in X])
    print(f"{nm}: n={len(d)} max {d.max():.4f} p99 {np.percentile(d,99):.4f} p90 {np.percentile(d,90):.4f} median {np.median(d):.4f}; frac inside (<1e-9) {(d<1e-9).mean():.3f}")
    if nm.startswith('main'):
        qm = np.arange(len(d)) % 5
        for k, lab in enumerate(['q=0', 'q=+Qmax', 'q=-Qmax', 'q random', 'q sign corners']): print(f"    {lab:15s} max {d[qm==k].max():.4f} median {np.median(d[qm==k]):.4f}")
