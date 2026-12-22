# Measured micro-benchmarks for cost reductions that apply equally to all arms (CPU time, 1 BLAS thread). No control quantities.
import os, sys, time, pickle, json, numpy as np
os.environ.setdefault('A5V', '1'); sys.argv = ['x']
S_ = '/tmp/claude-0/s/127954732872/scratchpad/'
sys.path[:0] = [S_ + 'a7p3', S_ + 'a7/gscreen', S_ + 'a8p3']
import urban_timing as U
T = time.process_time; out = {}
def fast_sens(S, Vn):
    """same algebra as ACFP.sens with diagonal products done by broadcasting (no dense diag matmuls)"""
    V = np.empty(S.n, complex); V[S.nr] = Vn; V[S.ref] = S.Vs; Y = S.Y; nr = S.nr
    I = Y@V; Vn_ = V/np.abs(V)
    dS_dVm = V[:, None]*np.conj(Y*Vn_[None, :]) + (np.conj(I)*Vn_)[:, None]*np.eye(S.n)
    dS_dVa = 1j*V[:, None]*np.conj(np.diag(I) - Y*V[None, :])
    A = dS_dVa[np.ix_(nr, nr)]; B = dS_dVm[np.ix_(nr, nr)]
    J = np.block([[A.real, B.real], [A.imag, B.imag]]); m = len(nr)
    rhs = np.zeros((2*m, len(S.dbus))); rhs[m + S.dbus, np.arange(len(S.dbus))] = 1.0/S.base
    return np.linalg.solve(J, rhs)[m:][S.dbus, :]
for fd in ('case33bw', 'mvrural'):
    c0 = T(); B = U.build(fd); tb = T() - c0
    p = f'/tmp/claude-0/s/127954732872/scratchpad/a8p3/buildcache_{fd}.pkl'; pickle.dump(B, open(p, 'wb'), protocol=5)
    c0 = T(); B2 = pickle.load(open(p, 'rb')); tl = T() - c0
    F, cfgs, plants, V, X0, verr = B; S = plants[0]
    Vn, _ = S.solve(S.S_from(*U.op_arrays(F, S.net)) if hasattr(U, 'op_arrays') else S.Vnl)
    n = 300; c0 = T(); [S.sens(Vn) for _ in range(n)]; ts = (T() - c0)/n
    c0 = T(); [fast_sens(S, Vn) for _ in range(n)]; tf = (T() - c0)/n
    err = float(np.abs(fast_sens(S, Vn) - S.sens(Vn)).max()/np.abs(S.sens(Vn)).max())
    # batched fixed-point plant solve across 10 seeds (matrix right-hand side) vs 10 single solves
    Sx = S.S_from(*U.op_arrays(F, S.net)); rng = np.random.default_rng(1); SS = Sx[:, None]*(1 + 0.05*rng.standard_normal((len(Sx), 10)))
    n = 200; c0 = T()
    for _ in range(n):
        for j in range(10): S.solve(SS[:, j])
    t1 = (T() - c0)/n
    def solveB(Sm, tol=1e-12):
        V = np.repeat(S.Vnl[:, None], Sm.shape[1], 1)
        for k in range(200):
            Vn2 = S.Vnl[:, None] + S.Z@np.conj(Sm/V)
            if np.max(np.abs(Vn2 - V)) < tol: return Vn2
            V = Vn2
    c0 = T(); [solveB(SS) for _ in range(n)]; t10 = (T() - c0)/n
    eb = float(max(np.abs(solveB(SS)[:, j] - S.solve(SS[:, j])[0]).max() for j in range(10)))
    out[fd] = dict(build_cpu_s=tb, cached_load_cpu_s=tl, sens_ms=1e3*ts, fast_sens_ms=1e3*tf, fast_sens_rel_err=err,
                   plant_10_single_ms=1e3*t1, plant_10_batched_ms=1e3*t10, batched_max_abs_diff_pu=eb, nbus=S.n)
print(json.dumps(out, indent=1)); json.dump(out, open('speedups.json', 'w'), indent=1)
