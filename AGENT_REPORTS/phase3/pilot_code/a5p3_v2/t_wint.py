# Interior/boundary behaviour of wolfe.py (I-042 check): random convex combinations of the frozen 613 vertices
import numpy as np, time, traceback, io, contextlib
from wolfe import Hull, wolfe
with contextlib.redirect_stdout(io.StringIO()):
    import deltaout as D
n0 = np.linalg.norm(D.X0m, 2); V = np.vstack([np.load('../VC612.npy'), (D.X0m/n0)[None]]); H = Hull(V); rng = np.random.default_rng(5)
res = []
for k in range(30):
    w = rng.dirichlet(np.ones(len(V))*(0.05 if k % 2 else 1.0)); X = np.tensordot(w, V, 1)
    t = time.time()
    try:
        P, S, ww = H.proj(X, warm=(k > 0)); res.append((k, time.time()-t, np.linalg.norm(P-X), len(S), 'ok'))
    except Exception as e: res.append((k, time.time()-t, np.nan, 0, repr(e)[:80]))
bad = [r for r in res if r[4] != 'ok']
print('interior points: %d, failures %d; time median %.1f ms max %.1f ms; |Pi(X)-X| max %.2e' % (len(res), len(bad), 1e3*np.median([r[1] for r in res]), 1e3*max(r[1] for r in res), np.nanmax([r[2] for r in res])))
for b in bad: print('  FAIL', b)
