# Unit tests for wpatch/wolfe2.py (A8): interior, boundary, exterior, the A5 crash case; numerical agreement and timing only.
import os, sys, importlib.util
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
os.environ.setdefault('OPENBLAS_CORETYPE', 'Haswell')
S_ = '/tmp/claude-0/s/127954732872/scratchpad/'; sys.path.insert(0, S_ + 'a8p3')
import time, pickle, json, numpy as np, cvxpy as cp
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A5 = load(S_ + 'a5p3/code/wolfe.py', 'a5w'); W2 = load(S_ + 'a8p3/wpatch/wolfe3.py', 'w2')
n2 = lambda A: np.linalg.norm(A, 2)
def case33():
    X0 = pickle.load(open(S_ + 'a7p3/fam3_case33bw.pkl', 'rb'))['X0']
    V = np.load(S_ + 'a5p3/VC612.npy')/10.0                      # A5 10-MVA p.u. -> p.u. per MVAr (x 1/10)
    return np.vstack([X0[None], V]), X0
def qp(F, y):
    lam = cp.Variable(len(F), nonneg=True)
    cp.Problem(cp.Minimize(cp.sum_squares(F.T@lam - y)), [cp.sum(lam) == 1]).solve(solver=cp.CLARABEL, tol_gap_abs=1e-14, tol_gap_rel=1e-14, tol_feas=1e-14)
    return F.T@lam.value
def check(V, X0, tag, out, nrand=40):
    F = V.reshape(len(V), -1); n0 = n2(X0); rng = np.random.default_rng(11); R = {}
    def rec(key, d, t, ok):
        r = R.setdefault(key, dict(n=0, max_dist_rel=0.0, max_ms=0.0, t=[], bad=0)); r['n'] += 1
        r['max_dist_rel'] = max(r['max_dist_rel'], d); r['t'].append(t); r['bad'] += (not ok)
    for k in (2, 10, 40):                                           # interior: target is inside, so Pi(X) = X
        for _ in range(nrand):
            i = rng.choice(len(V), k, replace=False); X = np.einsum('k,kij->ij', rng.dirichlet(np.ones(k)), V[i])
            H = W2.Hull(V, n0); a = time.process_time(); P, S, w = H.proj(X, warm=False); t = time.process_time() - a
            rec(f'interior_k{k}', np.linalg.norm(P - X)/n0, t, w.min() >= 0 and abs(w.sum() - 1) < 1e-12 and H.nfail == 0)
    for idx in range(len(V)):                                       # boundary 1: every vertex
        H = W2.Hull(V, n0); a = time.process_time(); P, S, w = H.proj(V[idx], warm=False); t = time.process_time() - a
        rec('boundary_vertex', np.linalg.norm(P - V[idx])/n0, t, H.nfail == 0)
    ext = []
    for s in (0.01, 0.05, 0.5):                                     # exterior vs CLARABEL; boundary 2: re-project the projection
        for _ in range(nrand//2):
            G = rng.standard_normal((6, 6)); X = X0 + s*n0*G/np.linalg.norm(G); y = X.ravel()
            H = W2.Hull(V, n0); a = time.process_time(); P, S, w = H.proj(X, warm=False); t = time.process_time() - a
            Pq = qp(F, y).reshape(6, 6); Pa = A5.Hull(V).proj(X, warm=False)[0]
            Ht = W2.Hull(V, n0, abst_rel=0.0); Pt = Ht.proj(X, warm=False)[0]
            kkt = ((F - Pt.ravel()) @ (y - Pt.ravel())).max()/max(1e-300, np.linalg.norm(y - Pt.ravel()))/np.linalg.norm(F, axis=1).max()
            rec(f'exterior_s{s}', np.linalg.norm(P - Pq)/n0, t, H.nfail == 0)
            ext.append(dict(vsQP_1e6=np.linalg.norm(P - Pq)/n0, vsQP_tight=np.linalg.norm(Pt - Pq)/n0, vsA5_tight=np.linalg.norm(Pt - Pa)/n0, kkt=kkt))
            H2 = W2.Hull(V, n0); P2 = H2.proj(P, warm=False)[0]; rec('boundary_projected', np.linalg.norm(P2 - P)/n0, 0.0, H2.nfail == 0)
    for key, r in R.items(): r['median_ms'] = 1e3*float(np.median(r.pop('t')))
    E = {k: float(max(e[k] for e in ext)) for k in ext[0]}
    out[tag] = dict(n_vert=len(V), tests=R, exterior_agreement_rel=E)
out = {}
V, X0 = case33(); check(V, X0, 'case33bw_A5_VC612', out)
# the A5 crash case: same generator as wolfe_interior.py (rng 3, urban proxy hull, interior k = 2, first 10 cases)
from urban_timing import build
F_, cfgs, plants, VU, X0U, verr = build('urban'); rng = np.random.default_rng(3); crash = []
for r in range(10):
    idx = rng.choice(len(VU), 2, replace=False); w = rng.dirichlet(np.ones(2)); X = np.einsum('k,kij->ij', w, VU[idx])
    try: A5.Hull(VU).proj(X, warm=False); a5ok = True
    except Exception as e: a5ok = False
    H = W2.Hull(VU, n2(X0U)); P, S, ww = H.proj(X, warm=False)
    crash.append(dict(case=r, a5_ok=a5ok, fix_dist_rel=float(np.linalg.norm(P - X)/n2(X0U)), fix_fail=H.nfail))
out['urban_crash_case'] = [c for c in crash if not c['a5_ok']] or 'A5 crash not reproduced'
check(VU, X0U, 'urban_proxy217', out, nrand=20)
print(json.dumps(out, indent=1, default=float))
