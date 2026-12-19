# A10 independent check of A6 S7: distance of AC-truth X(t) to the declared hull (exact QP via CLARABEL), case33bw
import sys, copy, pickle, numpy as np, cvxpy as cp
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7')
from g1lib import *
from ivsim import interp15
D = '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7/'
d12 = pickle.load(open(D+'fam12_case33bw.pkl','rb')); d3 = pickle.load(open(D+'fam3_case33bw.pkl','rb'))
V = np.array(list(d12['X1'].values()) + [d12['X0']] + list(d12['X2'].values()) + [v for k, v in d3['X'].items() if k[0] != 'base'])
nv = len(V); X0 = d12['X0']; n0 = np.linalg.norm(X0, 2); Vf = V.reshape(nv, -1); print('vertices', nv)
w = cp.Variable(nv, nonneg=True); xp = cp.Parameter(36)
prob = cp.Problem(cp.Minimize(cp.sum_squares(Vf.T@w - xp)), [cp.sum(w) == 1])
def dist(X):
    xp.value = X.ravel(); prob.solve(solver=cp.CLARABEL); P = (w.value@Vf).reshape(6, 6); return np.linalg.norm(X - P, 2)/n0
F = Feeder('case33bw'); net = F.set_op(copy.deepcopy(F.net), 'mean'); S = ACFP(net).set_der(F.der)
def sample(t0, T, step, qfun):
    lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]; Vc = None; out = []
    for t in range(0, T, step):
        Vc, _ = S.solve(S.S_from(F.L0p*lm[t], F.L0q*lm[t], F.pv_mw*pm[t]*np.ones(6), np.zeros(6), extraQ=qfun(t)), Vc, tol=1e-11)
        out.append(dist(S.sens(Vc)))
    return np.array(out)
t0 = (F.t_maxrev//96)*96 - 3*96
a = sample(t0, 2880, 15, lambda t: np.zeros(6)); print('A6 replica (2 d late May, q=0): max %.4f median %.4f' % (a.max(), np.median(a)))
b = sample(0, 365*1440 - 2000, 360, lambda t: np.zeros(6)); print('full year every 6 h, q=0: max %.4f median %.4f p99 %.4f n %d' % (b.max(), np.median(b), np.percentile(b, 99), len(b)))
rng = np.random.default_rng(0)
c = sample(0, 365*1440 - 2000, 360, lambda t: F.qmax*rng.uniform(-1, 1, 6)); print('full year every 6 h, random q in box: max %.4f median %.4f p99 %.4f' % (c.max(), np.median(c), np.percentile(c, 99)))
print('Q_max', F.qmax)
