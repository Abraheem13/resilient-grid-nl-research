# Driver: G2 under K2 run conditions. Families: ii (T1-T5; T5 x 5 seeds, others x 1), iii (28 configs x 6 days x 4 times x NSEED seeds)
import sys, os, time, numpy as np, pickle
os.environ['OMP_NUM_THREADS'] = '1'
from multiprocessing import Pool
import sim2 as S
from f33 import tree, BASE_LINES, II
XC = {'ii': S.cheb(S.F2), 'iii': S.cheb(S.BANK)}          # module level: spawn-safe
D24 = [7+15*k for k in range(24)]; D6 = [D24[k] for k in (1, 5, 9, 13, 17, 21)]
def island_inv(l): Pm = tree(BASE_LINES); return tuple(c for c, j in enumerate(II) if Pm[j, l] == 1)
def job(a):
    fam, key, day, m0, n, sched, bank, rec, ev, seed = a
    o = S.run(day, m0, n, sched, bank, seed, XC[fam], ev, reconnect=rec)
    return dict(fam=fam, key=key, day=day, m0=m0, ev=ev, seed=seed, Jt=o['Jt'], VMt=o['VMt'], VIt=o['VIt'], dU2=o['dout_U2'],
                dB0=o['dout_B0'][::5], idacc=o['idacc'], idacc_ho=o['idacc_ho'], nonfinite=o['nonfinite'], sat=o['sat'])
if __name__ == '__main__':
    fams = sys.argv[1].split(','); NSEED = int(os.environ.get('NSEED', '2')); jobs = []
    if 'ii' in fams:
        for T in S.F2[1:]:
            for d in D24:
                for sd in (range(5) if T.startswith('T5') else range(1)): jobs.append(('ii', T, d, 300, 180, [(0, 'T0 base'), (60, T)], S.F2, (), 60, 100+sd))
    if 'iii' in fams:
        for c in S.F3:
            l = int(c.split()[1][1:])
            for d in D6:
                for tm in (480, 720, 1020, 1200):
                    for sd in range(NSEED): jobs.append(('iii', c, d, tm-60, 180, [(0, 'T0 base'), (60, c)], S.BANK, island_inv(l), 60, 200+sd))
    t0 = time.time(); print(len(jobs), 'jobs; rho %.4f alpha %.4f rho_bar %.3f alpha_bar %.3f a_d %.2f; HO %s' % (S.RHO, S.ALPHA, S.RHOB, S.ALB, S.AD, S.HO), flush=True)
    with Pool(int(os.environ.get('NP', '3'))) as p: res = p.map(job, jobs, chunksize=4)
    pickle.dump(dict(res=res, methods=S.METHODS, HO=S.HO, rho=S.RHO, alpha=S.ALPHA), open(f"../resK2_{'_'.join(fams)}_rb{S.RHOB:g}_ab{S.ALB:g}.pkl", 'wb'))
    print('done in %.0f s' % (time.time()-t0), flush=True)
