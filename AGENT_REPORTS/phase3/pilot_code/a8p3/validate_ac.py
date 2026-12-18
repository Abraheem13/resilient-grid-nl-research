# AC-solver validation protocol pilot: fixed-point Z-bus vs pandapower NR, every configuration x operating points; timing for CI sizing
import os, sys, time, pickle, copy, json
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
import numpy as np
from g1lib import Feeder, sens_at
A7 = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/'
feeder, tag, nrand, maxcfg = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
F = Feeder(feeder, 2.0 if feeder == 'mvrural' else None)
D = pickle.load(open(A7 + f'fam3_{tag}.pkl', 'rb')); E = pickle.load(open(A7 + f'fam12_{tag}.pkl', 'rb'))
cfgs = [('base', None)] + [(f'ii_{k}', c) for k, c in E['cfgs2'].items()] + [(f'iii_{k}', c) for k, c in enumerate(D['cfgs'])]
cfgs = cfgs[:maxcfg]
rng = np.random.default_rng(12345); ops = ['peak_nopv', F.t_maxrev, 'mean'] + list(rng.integers(0, F.T, nrand))
t0 = time.perf_counter(); worst = 0.0; n = 0
for name, c in cfgs:
    net = F.net if c is None else F.apply_config(c)
    for op in ops:
        try:
            _, err, _, _ = sens_at(F, net, op); worst = max(worst, err); n += 1
        except Exception as e: print('FAIL', name, op, repr(e)[:80])
el = time.perf_counter() - t0
print(json.dumps(dict(feeder=tag, n_cfg=len(cfgs), n_ops=len(ops), n_checks=n, max_abs_dV_pu=worst, seconds=el, s_per_check=el/max(n, 1))))
