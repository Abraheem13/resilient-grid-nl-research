import sys, os, time, pickle, numpy as np
from multiprocessing import Pool
import mvr_sim as S
D24 = [7+15*k for k in range(24)]; D6 = [D24[k] for k in (1, 5, 9, 13, 17, 21)]
def job(a):
    fam, key, day, m0, n, sched, seed = a; o = S.run(day, m0, n, sched, seed=seed)
    return dict(fam=fam, key=key, day=day, m0=m0, ev=sched[-1][0], Jt=o['Jt'], VMt=o['VMt'], VIt=o['VIt'], idacc=o['idacc'], unstable=o['unstable'], sat=o['sat'])
if __name__ == '__main__':
    fams = sys.argv[1].split(','); ndays = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    S.XC, r = S.cheb_centre(); print(f'{S.TAG} VREF={S.VREF}: Chebyshev radius of bank {r:.3f}; rho={S.RHO:.3e} eps={S.EPS:.1f}', flush=True)
    J = []; sd = 0
    if 'i' in fams:
        for dd in D24: J.append(('i', 'T0 base', dd, 0, 1440, [(0, 'T0 base')], sd)); sd += 1
    if 'ii' in fams:
        for T in [n for n in S.NAMES if n.startswith('II ')]:
            for dd in D24: J.append(('ii', T, dd, 300, 1140, [(0, 'T0 base'), (60, T)], sd)); sd += 1
    if 'iii' in fams:
        for c in [n for n in S.NAMES if n.startswith('III')]:
            for dd in D6[:ndays]:
                for tm in (480, 720, 1020, 1200): J.append(('iii', c, dd, tm-60, 180, [(0, 'T0 base'), (60, c)], sd)); sd += 1
    t0 = time.time(); print(len(J), 'jobs', flush=True)
    with Pool(4) as p: res = p.map(job, J, chunksize=4)
    pickle.dump(dict(res=res, methods=S.METHODS), open(f"../mres_{S.TAG}_v{S.VREF:g}_{'_'.join(fams)}.pkl", 'wb')); print('done %.0f s' % (time.time()-t0), flush=True)
