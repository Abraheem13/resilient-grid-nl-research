import sys, os, time, numpy as np, pickle
os.environ['OMP_NUM_THREADS'] = '1'
from multiprocessing import Pool
from sim import *
D24 = [7+15*k for k in range(24)]; D6 = [D24[k] for k in (1, 5, 9, 13, 17, 21)]
SIG = float(sys.argv[2]) if len(sys.argv) > 2 else 2e-3
OFF = int(sys.argv[3]) if len(sys.argv) > 3 else 0
RHO_ = float(os.environ.get("RHO", "0.1")); EPS_ = float(os.environ.get("EPS", "0.1"))
def island_inv(l):
    Pm = tree(BASE_LINES); return [c for c, j in enumerate(II) if Pm[j, l] == 1]
def job(a):
    fam, key, day, m0, n, sched, bank, rec, mstart, seed = a
    Xc = XC[fam]
    o = run(day, m0, n, sched, bank, Xc=Xc, reconnect=rec, mstart=mstart, seed=seed+OFF, sig_n=SIG, rho=RHO_, eps=EPS_)
    return dict(fam=fam, key=key, day=day, m0=m0, ev=sched[-1][0], Jt=o['Jt'], VMt=o['VMt'], VIt=o['VIt'], idacc=o['idacc'], immw=o['immw'],
                unstable=o['unstable'], Vmin=o['Vmin'], Vmax=o['Vmax'])
XC = {}
if __name__ == '__main__':
    fams = sys.argv[1].split(',')
    XC['i'], r1 = cheb_centre(['T0 base']); XC['ii'], r2 = cheb_centre(F2); XC['iii'], r3 = cheb_centre(BANK)
    print('Chebyshev radii (rel ||X0_AC||2): base-load bank %.3f, family-(ii) bank %.3f, union bank %.3f' % (r1, r2, r3), flush=True)
    jobs = []; sd = 0
    if 'i' in fams:
        for d in D24: jobs.append(('i', 'T0 base', d, 0, 1440, [(0, 'T0 base')], ['T0 base'], (), 60, sd)); sd += 1
    if 'ii' in fams:
        for T in F2[1:]:
            for d in D24: jobs.append(('ii', T, d, 300, 1140, [(0, 'T0 base'), (60, T)], F2, (), 0, sd)); sd += 1
    if 'iii' in fams:
        for c in F3:
            l = int(c.split()[1][1:])
            for d in D6:
                for tm in (480, 720, 1020, 1200): jobs.append(('iii', c, d, tm-60, 180, [(0, 'T0 base'), (60, c)], BANK, tuple(island_inv(l)), 0, sd)); sd += 1
    t0 = time.time(); print(len(jobs), 'jobs', flush=True)
    with Pool(int(os.environ.get("NP","4")), initializer=lambda: XC.update(XC)) as p: res = p.map(job, jobs, chunksize=4)
    pickle.dump(dict(res=res, methods=METHODS, sig=SIG), open(f"../res_{'_'.join(fams)}_{SIG:g}_s{OFF}_pv{PV_MW:g}_r{RHO_:g}_e{EPS_:g}.pkl", 'wb'))
    print('done in %.0f s' % (time.time()-t0), flush=True)
