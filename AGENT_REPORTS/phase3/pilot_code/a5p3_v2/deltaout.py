# I-035: distance of AC-truth X(t) to the certified hull, case33bw, over a year sample x all bank configs x q range.
# Hull A = A6/A7 vertex set (110, pu/MVAr -> x BASE to 10-MVA pu); Hull B = my G2 bank (34 configs x 11 loads, PV=0, q=0).
import sys, pickle, numpy as np, time
from multiprocessing import Pool
from f33 import *
import sim as SM
A7 = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/'
d12 = pickle.load(open(A7+'fam12_case33bw.pkl', 'rb')); d3 = pickle.load(open(A7+'fam3_case33bw.pkl', 'rb'))
VA = np.array(list(d12['X1'].values()) + [d12['X0']] + list(d12['X2'].values()) + [v for k, v in d3['X'].items() if k[0] != 'base'])*BASE
X0m = d12['X0']*BASE                      # A7/A6 AC nominal (base topology, annual-mean op)
VB = np.array([SM.SB[SM.NAMES.index(n), a] for n in SM.BANK for a in range(len(SM.AL))])
def mk(V):
    Vf = V.reshape(len(V), -1); G = Vf@Vf.T; return Vf, G, np.linalg.eigvalsh(G)[-1]
H = {'A': mk(VA), 'B': mk(VB)}
def proj_simplex(y):
    u = np.sort(y)[::-1]; css = np.cumsum(u)-1; r = np.nonzero(u-css/np.arange(1, len(y)+1) > 0)[0][-1]; return np.maximum(y-css[r]/(r+1), 0)
def dist(X, h, it=4000):
    Vf, G, L = H[h]; b = Vf@X.ravel(); lam = np.full(len(Vf), 1/len(Vf)); y = lam.copy(); tk = 1.0
    for k in range(it):
        ln = proj_simplex(y-(G@y-b)/L); tn = (1+np.sqrt(1+4*tk*tk))/2; y = ln+(tk-1)/tn*(ln-lam); lam, tk = ln, tn
    P = (lam@Vf).reshape(6, 6); return np.linalg.norm(X-P, 2)
def job(a):
    cfg, day, hr, qmode, seed = a; rng = np.random.default_rng(seed)
    pl, ql, pv = SM.exo(day, hr*60, 1); Z = SM.ZB_[cfg]
    qmax = np.minimum(SM.QCAP, np.sqrt(np.maximum((SM.S_MVA/BASE)**2-pv[:, 0]**2, 0)))
    q = {'0': 0*qmax, '+': qmax, '-': -qmax, 'r': rng.uniform(-1, 1, 6)*qmax}[qmode]
    s = (pl[:, 0]+1j*ql[:, 0]).astype(complex); s[II] -= pv[:, 0]+1j*q
    X = sens(Z, s); return cfg, day, hr, qmode, dist(X, 'A'), dist(X, 'B')
if __name__ == '__main__':
    jobs = []; sd = 0
    for cfg in SM.BANK:
        for day in range(3, 366, 9):
            for hr in (3, 9, 13, 19):
                for qm in ('0', '+', '-'): jobs.append((cfg, day, hr, qm, sd)); sd += 1
    t0 = time.time(); print(len(jobs), 'samples', flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p: R = p.map(job, jobs, chunksize=20)
    pickle.dump(dict(R=R, nX0m=np.linalg.norm(X0m, 2), nXAC=np.linalg.norm(SM.XAC, 2)), open('../deltaout.pkl', 'wb')); print('done %.0f s' % (time.time()-t0))
