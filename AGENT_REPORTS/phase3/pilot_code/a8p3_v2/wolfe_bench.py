# TIMING ONLY: cost of A5's exact Wolfe projection on exterior estimates (stress case for the per-tick budget).
# Points: X0 + s*||X0||*G/||G|| (random direction), s in {0.05, 0.2, 0.5}; warm-started along a slow random walk and cold.
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
os.environ.setdefault('OPENBLAS_CORETYPE', 'Haswell')
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a8p3')
import time, json, numpy as np
from urban_timing import build, Hull, n2
for feeder in sys.argv[1:]:
    F, cfgs, plants, V, X0, verr = build(feeder); H = Hull(V); n0 = n2(X0); rng = np.random.default_rng(7); out = dict(feeder=feeder, n_vert=len(V))
    for s in (0.05, 0.2, 0.5):
        G = rng.standard_normal((6, 6)); X = X0 + s*n0*G/n2(G); tc = []; tw = []; act = []
        for k in range(300):
            G = G + 0.05*rng.standard_normal((6, 6)); X = X0 + s*n0*G/n2(G)      # slowly moving exterior target
            a = time.process_time(); H.proj(X, warm=True); tw.append(time.process_time() - a); act.append(len(H.S))
            if k % 10 == 0:
                H2 = Hull(V); a = time.process_time(); H2.proj(X, warm=False); tc.append(time.process_time() - a)
        out[f's{s}'] = dict(warm_median_ms=1e3*np.median(tw), warm_p99_ms=1e3*np.percentile(tw, 99), cold_median_ms=1e3*np.median(tc),
                            cold_max_ms=1e3*max(tc), active_median=float(np.median(act)))
    print(json.dumps(out))
