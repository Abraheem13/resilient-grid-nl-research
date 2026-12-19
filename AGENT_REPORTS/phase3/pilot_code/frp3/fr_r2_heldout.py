# FR R2 check (a priori screen for a held-out-library stress cell, case33bw family iii; A5 bank, 10-MVA p.u., PV=0, q=0).
# For each admissible restoration configuration k (held out of the library):
#  (a) distance of its AC vertices to conv(all OTHER declared vertices)  -> is it still covered by a hull built without it?
#  (b) static OFO fixed-point excess cost when the best library entry WITHOUT k (nearest in spectral norm, i.e. an
#      optimistic identifier) is used instead of the truth, vs the same with the full library (= truth, 0).
import numpy as np
from scipy.optimize import nnls
d = np.load('a5_lib.npz'); S, AL, VMIN, names = d['S'], d['AL'], d['VMIN'], [str(x) for x in d['names']]
a1 = list(AL).index(1.0); nX = 1.0636      # annual-mean AC X0 norm (A7), 10-MVA p.u. (R3 ruling)
adm = [k for k, nm in enumerate(names) if nm.startswith('R') and VMIN[k, a1] >= 0.90]
print('admissible restoration configs (V_min>=0.90 at alpha=1):', len(adm))
def dist_to_hull(x, V, M=1e3):
    A_ = np.vstack([V.T, M*np.ones((1, V.shape[0]))]); b = np.concatenate([x, [M]])
    w, _ = nnls(A_, b, maxiter=50000); return np.linalg.norm(V.T@w - x)
rng = np.random.default_rng(1); W = 0.04*np.ones((6, 1)) + 0.01*rng.standard_normal((6, 400)); rho = 0.1
def J(q, X, w): v = w + X@q; return 0.5*(v**2).sum(0) + 0.5*rho*(q**2).sum(0)
def qfix(Xh, X, w): return -np.linalg.solve(Xh.T@X + rho*np.eye(6), Xh.T@w)
decl = [k for k in range(len(names)) if not names[k].startswith('R')] + adm
out = []
for k in adm:
    others = [j for j in decl if j != k]
    V = S[others].reshape(-1, 36)
    dh = max(dist_to_hull(S[k, a].ravel(), V) for a in (0, 5, 10))/nX        # Frobenius, rel. ||X0||2
    exs = []
    for a in (2, 5, 8, 10):
        X = S[k, a]
        cand = S[others].reshape(-1, 6, 6); j = np.argmin([np.linalg.norm(c - X, 2) for c in cand]); Xh = cand[j]
        Jnc = J(np.zeros((6, W.shape[1])), X, W); Jt = J(qfix(X, X, W), X, W); Jh = J(qfix(Xh, X, W), X, W)
        exs.append(np.mean((Jh - Jt)/Jnc)*100)
        jb = J(qfix(S[0, a], X, W), X, W)
    base_ex = np.mean((J(qfix(S[0, a1], S[k, a1], W), S[k, a1], W) - J(qfix(S[k, a1], S[k, a1], W), S[k, a1], W))/J(np.zeros((6, 400)), S[k, a1], W))*100
    out.append((names[k], dh, np.mean(exs), max(exs), base_ex))
out.sort(key=lambda r: -r[2])
for r in out[:8]: print('%-12s dist-to-hull-without-it %.4f | held-out static excess mean %.3f%% max %.3f%% | base-X excess %.3f%%' % r)
ex = np.array([r[2] for r in out]); dh = np.array([r[1] for r in out]); be = np.array([r[4] for r in out])
print('ALL %d: held-out static excess mean %.3f%%, median %.3f%%, max %.3f%%; configs >= 0.5%%: %d; base-X excess mean %.3f%%' % (len(out), ex.mean(), np.median(ex), ex.max(), (ex >= 0.5).sum(), be.mean()))
print('dist-to-hull-without-it: median %.4f, max %.4f; configs outside by >1%%: %d' % (np.median(dh), dh.max(), (dh > 0.01).sum()))
