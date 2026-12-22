# Driver: family (ii) G2 under K2 conditions on an MV feeder; ENTRY config x 5 seeds, the other ring configs x 1 seed (24 days each)
import os, sys, time, pickle, numpy as np
os.environ['OMP_NUM_THREADS'] = '1'
from multiprocessing import Pool
import gs5_sim as S
S.XC = S.cheb()
D24 = [7+15*k for k in range(24)]; ENTRY = os.environ.get('ENTRY', '')
def job(a):
    key, day, seed, m0 = a; o = S.run(day, m0, 180, [(0, 'T0 base'), (60, key)], 60, seed)
    return dict(fam='iii' if key.startswith('III') else 'ii', key=key, day=day, m0=m0, ev=60, seed=seed, Jt=o['Jt'], VMt=o['VMt'], VIt=o['VIt'], dU2=o['dU2'], dB0=np.zeros(1), idacc=o['idacc'], idacc_ho=0.0, nonfinite=o['nonfinite'], sat=o['sat'])
if __name__ == '__main__':
    jobs = [(k, d, 100+sd, 300) for k in S.BANK if k.startswith('II ') for d in D24 for sd in (range(5) if k == ENTRY else range(1))]
    D6 = [D24[k] for k in (1, 5, 9, 13, 17, 21)]
    if os.environ.get('FAM3'): jobs += [(k, d, 200, tm-60) for k in S.BANK if k.startswith('III') for d in D6 for tm in (480, 720, 1020, 1200)]
    print(S.F.FEED, len(jobs), 'jobs; rho_bar', S.RHOB, 'alpha_bar', S.ALB, 'V_ref', S.VREF, 'droop screen', S.droop_screen(), flush=True); t0 = time.time()
    with Pool(int(os.environ.get('NP', '2'))) as p: res = p.map(job, jobs, chunksize=2)
    pickle.dump(dict(res=res, methods=S.METHODS, HO=[], rho=S.RHO, alpha=S.ALPHA), open(f'../resK2_{S.F.FEED}_rb{S.RHOB:g}_ab{S.ALB:g}.pkl', 'wb')); print('done %.0f s' % (time.time()-t0))
