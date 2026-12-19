import sys, json, numpy as np
sys.path.insert(0, '.')
from multiprocessing import Pool
import ivsim
jobs = [('case33bw', None, None, a, 2e-3, s, 7) for a in (0.1, 0.2) for s in range(3)]
if __name__ == '__main__':
    with Pool(4) as p: out = p.map(ivsim.run, jobs, chunksize=1)
    for a in (0.1, 0.2):
        rr = [r for r in out if r['a_d'] == a]
        print('a_d', a, {N: round(float(np.mean([r[f'err_{N}'] for r in rr])), 3) for N in ivsim.WIN}, 'n0', rr[0]['n0'], 'sat', max(r['sat_frac'] for r in rr))
