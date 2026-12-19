# A10: does the hull certificate still fit when vertices include reactive set-points q in {-Qmax, 0, +Qmax}?
import sys, copy, pickle, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7')
from g1lib import *
D = '/tmp/claude-0/s/127954732872/scratchpad/a10p3/a7/'
d12 = pickle.load(open(D+'fam12_case33bw.pkl','rb')); d3 = pickle.load(open(D+'fam3_case33bw.pkl','rb'))
F = Feeder('case33bw'); X0 = d12['X0']; n0 = n2(X0)
cfgs = [None] + list(d3['cfgs'])
# family (ii) configurations: rebuild from fam12 keys
k2 = sorted(set(k[0] for k in d12['X2'])); print('family (ii) keys', k2[:2], '...', len(k2))
ops = ['peak_nopv', F.t_maxrev, 'mean']
def X_at(net_cfg, t, qv):
    net = F.set_op(copy.deepcopy(net_cfg), t); S = ACFP(net).set_der(F.der)
    Vn, _ = S.solve(S.S_from(*op_arrays(F, net)[:3], np.zeros(len(net.sgen)), extraQ=qv), tol=1e-11)
    return S.sens(Vn)/n0, np.abs(Vn).min(), np.abs(Vn).max()
V0, Vq, VR = [], [], []
nets = [copy.deepcopy(F.net)] + [F.apply_config(c) for c in d3['cfgs']] + [F.apply_config(d12['cfgs2'][k]) for k in sorted(d12['cfgs2'])]
print('configs', len(nets))
for net in nets:
    for t in ops:
        for qs in {'peak_nopv': (0, 1), 'mean': (0, -1, 1)}.get(t, (0, -1)):
            X, vmin, vmax = X_at(net, t, qs*F.qmax); VR.append((qs, vmin, vmax)) if qs else None
            (V0 if qs == 0 else Vq).append(X)
print('vertices: q=0', len(V0), ' q=+-Qmax', len(Vq))
need0 = max(0, -pair_lam(V0).min()); needq = max(0, -pair_lam(V0 + Vq).min())
V1 = [v/n0 for v in d12['X1'].values()]
print('union incl. (i) snapshots and (ii): rho_bar_need q=0 %.4f, with q-extremes %.4f' % (max(0,-pair_lam(V0+V1).min()), max(0,-pair_lam(V0+V1+Vq).min())))
print('rho_bar_need base+(iii), q=0 vertices: %.4f ; with q=+-Qmax vertices: %.4f' % (need0, needq))
# how far are the q-vertices from conv(q=0 vertices)?
import cvxpy as cp
Vf = np.array(V0).reshape(len(V0), -1)
def dist(X):
    w = cp.Variable(len(V0), nonneg=True); cp.Problem(cp.Minimize(cp.sum_squares(Vf.T@w - X.ravel())), [cp.sum(w) == 1]).solve(solver=cp.CLARABEL)
    return np.linalg.norm(X - (w.value@Vf).reshape(6, 6), 2)
dq = np.array([dist(X) for X in Vq]); print('q-extreme vertices outside conv(q=0 set): max %.4f median %.4f (rel ||X0||2)' % (dq.max(), np.median(dq)))

VR=np.array(VR); print('q-vertex voltage range: min %.3f max %.3f' % (VR[:,1].min(), VR[:,2].max()))
Vall = np.array(V0 + V1 + Vq)*n0*10.0       # A5 10-MVA per-unit
I6 = np.eye(6)
for rho, eps in ((0.1, 0.1), (0.1, 0.15), (0.12, 0.1)):
    M = np.einsum('iab,jac->ijbc', Vall, Vall) + rho*I6; c = np.linalg.norm(I6 - eps*M, ord=2, axis=(2, 3)).max()
    print('A5 units: rho=%.2f eps=%.2f -> max vertex-pair ||I - eps(Si^T Sj + rho I)||_2 = %.5f over %d vertices' % (rho, eps, c, len(Vall)))
Vn = np.array(V0 + V1)*n0*10.0
M = np.einsum('iab,jac->ijbc', Vn, Vn) + 0.1*I6; print('A5 units, q=0 vertices only (A7 ops incl. PV): rho=0.1 eps=0.1 -> %.5f over %d vertices' % (np.linalg.norm(I6 - 0.1*M, ord=2, axis=(2, 3)).max(), len(Vn)))
