# TIMING ONLY: exact Wolfe projection on estimates INSIDE and OUTSIDE the hull; original A5 code vs A8-patched copy (wpatch/wolfe.py)
import os, sys, importlib.util
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
os.environ.setdefault('OPENBLAS_CORETYPE', 'Haswell')
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a8p3')
import time, json, numpy as np
from urban_timing import build, n2
def load(path):
    sp = importlib.util.spec_from_file_location('w' + str(abs(hash(path))), path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
ORIG = load('/tmp/claude-0/s/127954732872/scratchpad/a5p3/code/wolfe.py'); PATCH = load('/tmp/claude-0/s/127954732872/scratchpad/a8p3/wpatch/wolfe.py')
reps = int(os.environ.get('REPS', '20'))
for feeder in sys.argv[1:]:
    F, cfgs, plants, V, X0, verr = build(feeder); n0 = n2(X0); out = dict(feeder=feeder, n_vert=len(V))
    for name, mod in (('orig', ORIG), ('patch', PATCH)):
        rng = np.random.default_rng(3)
        cases = []
        for k in (2, 10, 40):
            for r in range(reps):
                idx = rng.choice(len(V), k, replace=False); w = rng.dirichlet(np.ones(k)); cases.append(('in_k%d' % k, np.einsum('k,kij->ij', w, V[idx])))
        for s in (0.05, 0.5):
            for r in range(reps):
                G = rng.standard_normal((6, 6)); cases.append(('out_s%g' % s, X0 + s*n0*G/n2(G)))
        res = {}; Pref = {}
        for tag, X in cases:
            H = mod.Hull(V); a = time.process_time()
            try:
                P, S, w = H.proj(X, warm=False); ok = True; d = n2(P - X)/n0
            except Exception as e: ok = False; d = np.nan
            t = time.process_time() - a; r_ = res.setdefault(tag, dict(t=[], fail=0, act=[], dist=[]))
            r_['t'].append(t); r_['fail'] += (not ok)
            if ok: r_['act'].append(len(S)); r_['dist'].append(d)
        out[name] = {tag: dict(median_ms=round(1e3*np.median(r['t']), 3), max_ms=round(1e3*max(r['t']), 3), fails=r['fail'], n=len(r['t']),
                               active_median=float(np.median(r['act'])) if r['act'] else None, max_dist_rel=float(np.nanmax(r['dist'])) if r['dist'] else None)
                     for tag, r in res.items()}
    print(json.dumps(out), flush=True)
