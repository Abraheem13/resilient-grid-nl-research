# A6 P3 sanity check S4: shared measurement front-end F_d (key = applied dither d_t, target = dV - X0*(planned control change))
# vs A7's differenced batch IV (z=[dd;dp], phi=[dq;dp]) on the same AC closed loop (copy of A7 ivsim loop; case33bw).
import sys, time, copy, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
from g1lib import *
def vv(V, qmax): return qmax*np.interp(V, [0.92, 0.98, 1.02, 1.08], [1, 0, 0, -1])
def ou(T, tau, rng, n):
    a = np.exp(-1/tau); z = np.zeros((T, n)); e = rng.standard_normal((T, n))*np.sqrt(1 - a*a)
    for t in range(1, T): z[t] = a*z[t-1] + e[t]
    return z
def interp15(A, t0, T):
    k = np.arange(T)/15.0; i = np.floor(k).astype(int); f = (k - i)[:, None]
    return A[t0 + i]*(1 - f) + A[t0 + i + 1]*f
def run(seed, a_d=0.10, sig=2e-3, days=2):
    F = Feeder('case33bw'); net = copy.deepcopy(F.net)
    X0 = sens_at(F, F.net, 'mean')[0]; n0 = n2(X0)
    net = F.set_op(net, 'mean'); S = ACFP(net).set_der(F.der)
    T = days*1440; t0 = (F.t_maxrev//96)*96 - 3*96; rng = np.random.default_rng(seed)
    lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]
    Lp = F.L0p[None, :]*lm[:, None]; Lq = F.L0q[None, :]*lm[:, None]; G = F.pv_mw*pm[:, None]*np.ones((1, 6))
    u = 1 + 0.03*ou(T, 15, rng, Lp.shape[1]); Lp = Lp*u; Lq = Lq*u
    G = G*np.clip(1 + 0.10*ou(T, 5, rng, 6), 0, 1.2)
    m = 6; qmax = F.qmax; dith = a_d*qmax*rng.uniform(-1, 1, (T, m)); noise = sig*rng.standard_normal((T, m))
    qc = np.zeros(m); q = np.zeros((T, m)); QC = np.zeros((T, m)); Vm = np.zeros((T, m)); Xs = []; Vc = None; vprev = None
    t1 = time.time()
    for t in range(T):
        if vprev is not None: qc = qc + 0.5*(vv(vprev, qmax) - qc)
        qt = np.clip(qc + dith[t], -qmax, qmax)
        Vc, _ = S.solve(S.S_from(Lp[t], Lq[t], G[t], np.zeros(6), extraQ=qt), Vc, tol=1e-11)
        Vm[t] = np.abs(Vc[S.dbus]) + noise[t]; q[t] = qt; QC[t] = qc; vprev = Vm[t]
        if t % 15 == 0: Xs.append(S.sens(Vc))
    tsim = time.time() - t1; Xs = np.array(Xs); ppv = G.copy()
    dap = q - QC                                     # applied dither (after clipping), known locally
    # A7 differenced IV
    y = np.diff(Vm, axis=0); Phi = np.hstack([np.diff(q, axis=0), np.diff(ppv, axis=0)]); Z = np.hstack([np.diff(dith, axis=0), np.diff(ppv, axis=0)])
    # F_d: nu_t = Vm_t - Vm_{t-1} - X0 (qc_t - q_{t-1}); key k_t = [d_t ; dp_t]
    nu = Vm[1:] - Vm[:-1] - (QC[1:] - q[:-1])@X0.T; K = np.hstack([dap[1:], np.diff(ppv, axis=0)])
    out = {}
    for N in (120, 1440):
        e1, e2 = [], []
        for a in range(0, T - 1 - N + 1, N):
            sl = slice(a, a + N); Xt = Xs[a//15:(a + N)//15 + 1].mean(0)
            Th = np.linalg.lstsq(Z[sl].T@Phi[sl], Z[sl].T@y[sl], rcond=1e-12)[0]; e1.append(n2(Th[:m].T - Xt)/n0)
            Th2 = np.linalg.lstsq(K[sl].T@K[sl], K[sl].T@nu[sl], rcond=1e-12)[0]; e2.append(n2(Th2[:m].T - Xt)/n0)
        out[N] = (np.median(e1), np.median(e2), len(e1))
    return out, tsim
if __name__ == '__main__':
    R = []
    for s in range(3):
        o, ts = run(s); R.append(o); print(f'seed {s}: AC loop {ts:.1f} s for 2 d', {k: tuple(round(x, 3) for x in v[:2]) + (v[2],) for k, v in o.items()})
    for N in (120, 1440):
        print(f'N={N} min: mean over seeds  A7-diff-IV {np.mean([r[N][0] for r in R]):.3f}   F_d-LS {np.mean([r[N][1] for r in R]):.3f}')
