import sys, copy, pickle, numpy as np, cvxpy as cp
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7')
from g1lib import *; from ivsim import interp15
D = '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7/'
d12 = pickle.load(open(D+'fam12_case33bw.pkl','rb')); d3 = pickle.load(open(D+'fam3_case33bw.pkl','rb'))
V = np.array(list(d12['X1'].values()) + [d12['X0']] + list(d12['X2'].values()) + [v for k, v in d3['X'].items() if k[0] != 'base'])
nv = len(V); X0 = d12['X0']; n0 = np.linalg.norm(X0, 2); Vf = V.reshape(nv, -1)
def clar(X):
    w = cp.Variable(nv, nonneg=True); cp.Problem(cp.Minimize(cp.sum_squares(Vf.T@w - X.ravel())), [cp.sum(w) == 1]).solve(solver=cp.CLARABEL, tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)
    P = (w.value@Vf).reshape(6, 6); return np.linalg.norm(X-P, 2)/n0, np.linalg.norm(X-P)/np.linalg.norm(X0)
from scipy.optimize import nnls
def nnls_proj(X, M=1e4):   # simplex-constrained LS via augmented NNLS (sum w = 1 enforced by heavy row)
    A = np.vstack([Vf.T, M*np.ones(nv)]); b = np.r_[X.ravel(), M]; w, _ = nnls(A, b, maxiter=50000); P = (w@Vf).reshape(6, 6); return np.linalg.norm(X-P, 2)/n0
F = Feeder('case33bw'); net = F.set_op(copy.deepcopy(F.net), 'mean'); S = ACFP(net).set_der(F.der)
t0 = (F.t_maxrev//96)*96 - 3*96; T = 2880; lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]; Vc = None; r = []
for t in range(0, T, 15):
    Vc, _ = S.solve(S.S_from(F.L0p*lm[t], F.L0q*lm[t], F.pv_mw*pm[t]*np.ones(6), np.zeros(6), extraQ=np.zeros(6)), Vc, tol=1e-11)
    X = S.sens(Vc); r.append((clar(X)[0], nnls_proj(X)))
r = np.array(r); print('2 d, q=0: CLARABEL tight max %.4f med %.4f | NNLS max %.4f med %.4f' % (r[:,0].max(), np.median(r[:,0]), r[:,1].max(), np.median(r[:,1])))
# realistic closed-loop-like q: absorb at high PV, inject at heavy load (q = -Qmax*pm + Qmax*(lm-0.5) clipped)
Vc = None; rr = []
for t in range(0, T, 15):
    q = np.clip(F.qmax*(-1.5*pm[t] + 1.0*(lm[t]-0.6)), -F.qmax, F.qmax)
    Vc, _ = S.solve(S.S_from(F.L0p*lm[t], F.L0q*lm[t], F.pv_mw*pm[t]*np.ones(6), np.zeros(6), extraQ=q), Vc, tol=1e-11)
    rr.append(clar(S.sens(Vc))[0])
rr = np.array(rr); print('2 d, schedule-like q: max %.4f med %.4f' % (rr.max(), np.median(rr)))
for qq in (-1, 1):
    Vc = None; z = []
    for t in range(0, T, 15):
        Vc, _ = S.solve(S.S_from(F.L0p*lm[t], F.L0q*lm[t], F.pv_mw*pm[t]*np.ones(6), np.zeros(6), extraQ=qq*F.qmax), Vc, tol=1e-11)
        z.append(clar(S.sens(Vc))[0])
    print('2 d, all q = %+d Qmax: max %.4f med %.4f' % (qq, max(z), np.median(z)))
