import numpy as np, json, itertools, warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
import pilot
def job(a):
    s, ad, mode, seed, sn = a
    r = pilot.estimate(pilot.simulate(s, ad, mode, seed, sig_n=sn)); r.update(s=s, a=ad, mode=mode, seed=seed, sn=sn); return r
if __name__ == "__main__":
    grid = [(s,ad,mode,seed,5e-4) for mode in ['static','lagged'] for s in [0.25,1,4] for ad in [0,0.02,0.05,0.1] for seed in range(5)]
    grid += [(1,ad,mode,seed,2e-3) for mode in ['static','lagged'] for ad in [0,0.05] for seed in range(5)]
    with Pool(4) as p: res = p.map(job, grid)
    json.dump(res, open('results.json','w'))
