# FR R3 check: the three candidate X0 objects on case33bw and what each does to rho_bar and to distances.
import sys, pickle, numpy as np
d = np.load('a5_lib.npz'); XAC1 = d['XAC']; XLDF = d['X0L']          # A5: AC base alpha=1 PV=0 ; LinDistFlow (10-MVA p.u.)
A = pickle.load(open('/tmp/claude-0/s/127954732872/scratchpad/a7p3/fam12_case33bw.pkl', 'rb'))
X0m = np.asarray(A['X0'])*10.0                                       # A7 annual-mean AC nominal, p.u./MVAr -> 10-MVA p.u.
n = lambda M: np.linalg.norm(M, 2)
print('||X0||2 (10-MVA p.u.): AC annual-mean (A7) %.4f | AC alpha=1, PV=0 (A5) %.4f | LinDistFlow %.4f' % (n(X0m), n(XAC1), n(XLDF)))
print('relative gaps vs AC annual-mean: A5-X0 %.3f, LDF %.3f' % (n(XAC1-X0m)/n(X0m), n(XLDF-X0m)/n(X0m)))
for rho in (0.1, 0.12):
    print('rho=%.2f -> rho_bar = %.4f (annual-mean X0) | %.4f (A5 X0) | %.4f (LDF)' % (rho, rho/n(X0m)**2, rho/n(XAC1)**2, rho/n(XLDF)**2))
# is the LDF nominal inside the hull spanned by the AC bank? (distance to conv of A5 bank vertices, Frobenius, exact QP)
import scipy.optimize as so
V = d['S'][:, :, :, :].reshape(-1, 36)
from scipy.optimize import nnls
def dist_to_hull(x, V):
    # min ||V^T w - x|| s.t. w>=0, sum w = 1 via NNLS with a heavy sum-to-one row
    M = 1e3
    A_ = np.vstack([V.T, M*np.ones((1, V.shape[0]))]); b = np.concatenate([x, [M]])
    w, _ = nnls(A_, b, maxiter=20000); return np.linalg.norm(V.T@w - x)
print('dist(LDF X0, conv(A5 AC bank, 715 vertices)) / ||X0_mean||F-scale: %.4f (Frobenius, relative to ||X0_mean||2)' % (dist_to_hull(XLDF.ravel(), V)/n(X0m)))
print('dist(annual-mean X0, conv(A5 AC bank)) : %.4f' % (dist_to_hull(X0m.ravel(), V)/n(X0m)))
