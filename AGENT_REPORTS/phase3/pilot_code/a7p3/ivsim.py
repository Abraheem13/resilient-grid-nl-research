# Pooled IV estimator error on the AC plant (fixed-point AC truth, 1-min quasi-static steps, 7 days),
# closed-loop Volt/VAR droop + independent dither a_d, measurement noise sigma_n; dither voltage signature.
import numpy as np, pickle, json, sys, time, copy, itertools
from multiprocessing import Pool
from g1lib import *
WIN = [30, 120, 480, 1440, 4320, 10079]
def vv(V, qmax): return qmax*np.interp(V, [0.92, 0.98, 1.02, 1.08], [1, 0, 0, -1])
def ou(T, tau, rng, n):
    a = np.exp(-1/tau); z = np.zeros((T, n)); e = rng.standard_normal((T, n))*np.sqrt(1 - a*a)
    for t in range(1, T): z[t] = a*z[t-1] + e[t]
    return z
def interp15(A, t0, T):  # 15-min profile rows -> 1-min, linear
    k = np.arange(T)/15.0; i = np.floor(k).astype(int); f = (k - i)[:, None]
    return A[t0 + i]*(1 - f) + A[t0 + i + 1]*f
def run(args):
    fname, s, cfg, a_d, sig, seed, days = args
    F = Feeder(fname, s); net = F.apply_config(cfg) if cfg is not None else copy.deepcopy(F.net)
    n0 = n2(sens_at(F, F.net, 'mean')[0])
    net = F.set_op(net, 'mean'); S = ACFP(net).set_der(F.der)
    T = days*1440; t0 = (F.t_maxrev//96)*96 - 3*96
    rng = np.random.default_rng(seed); d = sb_mv()
    if fname == 'case33bw':
        lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]
        Lp = F.L0p[None, :]*lm[:, None]; Lq = F.L0q[None, :]*lm[:, None]; G = F.pv_mw*pm[:, None]*np.ones((1, 6))
        der_cols = [[i] for i in range(6)]
    else:
        Lp = interp15(d['Lp'], t0, T); Lq = interp15(d['Lq'], t0, T); G = interp15(d['Gp'], t0, T); G[:, d['pv']] *= F.s
        der_cols = F.der_sgen
    nl = Lp.shape[1]; u = 1 + 0.03*ou(T, 15, rng, nl)              # synthetic sub-15-min load variability
    Lp = Lp*u; Lq = Lq*u
    cl = np.clip(1 + 0.10*ou(T, 5, rng, G.shape[1]), 0, 1.2)       # synthetic sub-15-min PV variability
    G = G*cl
    m = 6; qmax = F.qmax; dith = a_d*qmax*rng.uniform(-1, 1, (T, m)); noise = sig*rng.standard_normal((T, m))
    qc = np.zeros(m); q = np.zeros((T, m)); V = np.zeros((T, m)); Vm = np.zeros((T, m)); ppv = np.zeros((T, m))
    Xs = []; Vc = None; vm_prev = None; sat = 0
    for t in range(T):
        if vm_prev is not None: qc = qc + 0.5*(vv(vm_prev, qmax) - qc)
        qt = np.clip(qc + dith[t], -qmax, qmax); sat += np.mean(np.abs(qc + dith[t]) > qmax)
        Sn = S.S_from(Lp[t], Lq[t], G[t], np.zeros(G.shape[1]), extraQ=qt)
        Vc, _ = S.solve(Sn, Vc, tol=1e-11)
        V[t] = np.abs(Vc[S.dbus]); Vm[t] = V[t] + noise[t]; q[t] = qt; vm_prev = Vm[t]
        ppv[t] = [G[t, c].sum() for c in der_cols]
        if t % 15 == 0: Xs.append(S.sens(Vc))
    Xs = np.array(Xs)
    y = np.diff(Vm, axis=0); Phi = np.hstack([np.diff(q, axis=0), np.diff(ppv, axis=0)]); Z = np.hstack([np.diff(dith, axis=0), np.diff(ppv, axis=0)])
    res = dict(f=fname, s=s, cfg=None if cfg is None else str(sorted(map(str, cfg[0] | cfg[1]))), a_d=a_d, sig=sig, seed=seed)
    for N in WIN:
        errs = []
        for a in range(0, T - 1 - N + 1, N):
            sl = slice(a, a + N)
            try: Th = np.linalg.solve(Z[sl].T@Phi[sl], Z[sl].T@y[sl])
            except np.linalg.LinAlgError: errs.append(np.inf); continue
            Xh = Th[:m].T; Xt = Xs[a//15:(a + N)//15 + 1].mean(0)
            errs.append(n2(Xh - Xt)/n0)
        if not errs: continue
        res[f'err_{N}'] = float(np.median(errs)); res[f'err_{N}_p90'] = float(np.percentile(errs, 90)); res[f'nwin_{N}'] = len(errs)
    res['sat_frac'] = sat/T; res['V'] = V; res['q'] = q
    res['Vrange'] = (float(V.min()), float(V.max())); res['n0'] = n0
    res['Xvar'] = float(max(n2(x - Xs.mean(0)) for x in Xs)/n0)   # within-week AC sensitivity variation
    return res
if __name__ == '__main__':
    jobs = []
    for fname, s, tag in [('case33bw', None, 'case33bw'), ('mvrural', 2.0, 'mvrural_x2'), ('mvrural', 3.0, 'mvrural_x3')]:
        D = pickle.load(open(f'fam3_{tag}.pkl', 'rb')); X = D['X']; n0 = n2(D['X0'])
        sc = {cfg: dir_residual(X[(cfg, 'mean')], X[('base', 'mean')])[0]/n0 for cfg in D['cfgs']}
        vals = np.array(list(sc.values())); p90 = np.percentile(vals, 90)
        rep = min(sc, key=lambda c: abs(sc[c] - p90))
        print(tag, 'representative restoration config', sorted(map(str, rep[0] | rep[1])), 'dir-res %.3f' % sc[rep], flush=True)
        for cfg in [None, rep]:
            for a_d in [0.0, 0.1, 0.2]:
                for sig in [5e-4, 2e-3, 5e-3]:
                    for seed in range(3):
                        if a_d == 0.0 and sig != 2e-3: continue
                        if tag == 'mvrural_x3' and cfg is not None: continue
                        jobs.append((fname, s, cfg, a_d, sig, seed, 7))
    print(len(jobs), 'jobs', time.strftime('%H:%M:%S'), flush=True)
    with Pool(4) as p: out = p.map(run, jobs, chunksize=1)
    # dither voltage signature: paired difference (same seed, a_d vs 0, sigma 2e-3)
    sig_rows = []
    base0 = {(r['f'], r['s'], r['cfg'], r['seed']): r for r in out if r['a_d'] == 0.0}
    for r in out:
        if r['a_d'] > 0 and r['sig'] == 2e-3:
            b = base0[(r['f'], r['s'], r['cfg'], r['seed'])]; dV = r['V'] - b['V']; dq = r['q'] - b['q']
            sig_rows.append(dict(f=r['f'], s=r['s'], cfg=r['cfg'], a_d=r['a_d'], seed=r['seed'], dV_rms=float(np.sqrt(np.mean(dV**2))),
                                 dV_p99=float(np.percentile(np.abs(dV), 99)), dV_max=float(np.abs(dV).max()),
                                 dVstep_max=float(np.abs(np.diff(dV, axis=0)).max()), dQ_abs_mean=float(np.mean(np.abs(dq)))))
    for r in out: r.pop('V'); r.pop('q')
    json.dump(dict(iv=out, sig=sig_rows), open('ivsim.json', 'w'), indent=0)
    print('done', time.strftime('%H:%M:%S'))
