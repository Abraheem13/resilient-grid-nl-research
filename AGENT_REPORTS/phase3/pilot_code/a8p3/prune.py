# extreme-point pruning of the certified-hull vertex set (vertex k redundant if it lies in conv of the others; LP feasibility)
import os, sys, time, pickle; os.environ['OPENBLAS_NUM_THREADS'] = '1'
sys.path.insert(0, '.'); os.environ['DEDUP'] = '1'
import numpy as np
from scipy.optimize import linprog
from episode_timing import vertices
for tag in ['case33bw', 'mvrural_x2']:
    V, X0 = vertices(tag); A = V.reshape(len(V), -1); t = time.perf_counter(); keep = []
    for k in range(len(A)):
        o = np.delete(A, k, 0)
        r = linprog(np.zeros(len(o)), A_eq=np.vstack([o.T, np.ones(len(o))]), b_eq=np.concatenate([A[k], [1]]), bounds=(0, None), method='highs')
        if r.status != 0: keep.append(k)
    np.save(f'extreme_{tag}.npy', V[keep])
    print(tag, 'vertices after dedup', len(V), 'extreme points', len(keep), 'LP time %.1f s' % (time.perf_counter() - t))
