# micro-benchmark: exact dVm/dQ via sparse polar Jacobian + splu, vs A7's dense version (MV-rural x2 and case33bw)
import os, sys, time, copy; os.environ['OPENBLAS_NUM_THREADS'] = '1'
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from g1lib import Feeder, ACFP, op_arrays
def sens_sparse(S, Vn, Ys):
    V = np.empty(S.n, complex); V[S.nr] = Vn; V[S.ref] = S.Vs
    Ibus = Ys@V; dV = sp.diags(V); dVn = sp.diags(V/np.abs(V)); dI = sp.diags(Ibus)
    dS_dVm = dV@(Ys@dVn).conj() + dI.conj()@dVn
    dS_dVa = 1j*dV@(dI - Ys@dV).conj()
    nr = S.nr; a = dS_dVa.tocsr()[nr][:, nr]; b = dS_dVm.tocsr()[nr][:, nr]
    J = sp.bmat([[a.real, b.real], [a.imag, b.imag]]).tocsc(); m = len(nr)
    rhs = np.zeros((2*m, len(S.dbus)))
    for c, k in enumerate(S.dbus): rhs[m + k, c] = 1.0/S.base
    return splu(J).solve(rhs)[m:][S.dbus, :]
for name, s in [('case33bw', None), ('mvrural', 2.0)]:
    F = Feeder(name, s); net = F.set_op(copy.deepcopy(F.net), 'mean'); S = ACFP(net).set_der(F.der)
    Vn, _ = S.solve(S.S_from(*op_arrays(F, net))); Ys = sp.csr_matrix(S.Y)
    Xd = S.sens(Vn); Xs = sens_sparse(S, Vn, Ys)
    t = time.perf_counter(); [S.sens(Vn) for _ in range(200)]; td = (time.perf_counter() - t)/200
    t = time.perf_counter(); [sens_sparse(S, Vn, Ys) for _ in range(200)]; ts = (time.perf_counter() - t)/200
    print(name, 'n=%d dense %.3f ms sparse %.3f ms  max rel diff %.1e' % (S.n, td*1e3, ts*1e3, np.abs(Xd - Xs).max()/np.abs(Xd).max()))
