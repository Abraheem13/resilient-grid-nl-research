"""Checks for the substation-exchange follow-up (PV scale on the command line, default 1.5; training / selection
weeks only): sign of Q_sub on a load-only case, cost gradient and Hessian-free central optimiser against finite
differences and multi-start SciPy L-BFGS-B, rule-parameter gradients against finite differences, age 0 = command."""
import sys, warnings

import numpy as np
import scipy.optimize as so

import hr2, common, pcc

warnings.filterwarnings("ignore")

if __name__ == "__main__":
    pls, shapes, labels = common.setup(); pv = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
    pl = pls[0]
    S0 = pl.base_inj(np.ones((1, len(pl.lb))), np.zeros((1, 6))); V = pl.pf(S0)
    print(f"load-only case: Q_sub {pcc.qsub(pl, V)[0]:.4f} MVAr, sum of load Q {pl.L0.imag.sum():.4f} MVAr, P_sub - sum load P = losses "
          f"{pl.loss(V, S0)[0]:.4f} MW (Q_sub positive = import)", flush=True)
    for mode in ("B1", "B2"):
        ds = [pcc.make_topo2(pls[k], shapes, pv, "train", 60, k, mode, mixed=True) for k in range(6)]
        dr = [pcc.make_topo2(pls[k], shapes, pv, "sel", 30, k, mode) for k in range(6)]
        d = dr[5]; pl = pls[5]; rng = np.random.default_rng(1)
        q = rng.uniform(-1, 1, d["qmax"].shape) * d["qmax"]
        S = pl.inj(d["S0"], q); V = pl.pf(S)
        f, g, X, H = pcc.cost_J2(pl, V, S, q, d["r"], need=2); err = 0
        for k in range(6):
            h = 1e-6; qp = q.copy(); qp[:, k] += h; qm_ = q.copy(); qm_[:, k] -= h
            Sp = pl.inj(d["S0"], qp); Sm = pl.inj(d["S0"], qm_)
            fd = (pcc.cost_J2(pl, pl.pf(Sp), Sp, qp, d["r"])[0] - pcc.cost_J2(pl, pl.pf(Sm), Sm, qm_, d["r"])[0]) / (2 * h)
            err = max(err, np.max(np.abs(fd - g[:, k])) / (np.max(np.abs(g[:, k])) + 1e-12))
        print(f"{mode} pv {pv}: J2 relative gradient error {err:.2e}", flush=True)
        qc = d["q0"][-1]; Sc = pl.inj(d["S0"], qc); fc = pcc.cost_J2(pl, pl.pf(Sc), Sc, qc, d["r"])[0]; worse = 0; better = 0
        for b in range(0, 30, 3):
            S0b = d["S0"][:, b:b + 1]; qmb = np.maximum(d["qmax"][b], 1e-12); rb = d["r"][b:b + 1]

            def fg(x):
                Sx = pl.inj(S0b, x[None]); Vx = pl.pf(Sx); f, g, _, _ = pcc.cost_J2(pl, Vx, Sx, x[None], rb, need=1); return f[0], g[0]
            best = min(so.minimize(fg, s, jac=True, method="L-BFGS-B", bounds=[(-a, a) for a in qmb],
                                   options=dict(maxiter=3000, ftol=1e-16, gtol=1e-13)).fun
                       for s in (np.zeros(6), qmb, -qmb, qmb * rng.uniform(-1, 1, 6), qmb * rng.uniform(-1, 1, 6)))
            worse = max(worse, fc[b] - best); better = max(better, best - fc[b])
        print(f"{mode} pv {pv}: central optimum of J2, batched minus best of 5 SciPy starts: at most {worse:.2e} worse, {better:.2e} better (MW); "
              f"multi-start spread {max(x['ms_spread'].max() for x in dr):.2e} MW, dq {max(x['ms_dq'].max() for x in dr):.2e} MVAr", flush=True)
        R = hr2.make_rules(pcc.CAP_MVAR / (hr2.DEF_SLOPE * 0.715 * pv)); rng = np.random.default_rng(2)
        sb = pcc.stack2([pcc.view_mixed2(x) for x in ds])
        for name in pcc.TRAINED2:
            r = R[name]; x = rng.uniform(0.2, 0.8, r.nx)
            f, g = pcc.rule_cost2(pls, sb, r, x, grad=True, steps=150, stol=1e-12)
            idx = rng.choice(r.nx, min(r.nx, 6), replace=False); errs = []
            for i in idx:
                h = 1e-6; xp = x.copy(); xp[i] += h; xm = x.copy(); xm[i] -= h
                errs.append(abs((pcc.rule_cost2(pls, sb, r, xp, steps=150) - pcc.rule_cost2(pls, sb, r, xm, steps=150)) / (2 * h) - g[i]))
            print(f"{mode} pv {pv} rule {name:13s}: |g|inf {np.max(np.abs(g)):.3e}, max abs error on 6 random parameters {max(errs):.2e}", flush=True)
        e = pcc.evaluate2(pls, [pcc.view2(x, 0) for x in dr], R["hold"], [])
        ref = np.concatenate([pcc.eval_q2(pls[x["k"]], x, x["q0"][-1])["J2m"] for x in dr])
        print(f"{mode} age 0: hold J2 {e['J2m'].mean():.9f}, central J2 {ref.mean():.9f}, largest fixed-point residual {e['resid'].max():.1e}; "
              f"central tracking RMS {np.sqrt(np.mean(np.concatenate([pcc.eval_q2(pls[x['k']], x, x['q0'][-1])['err'] for x in dr]) ** 2)):.4f} MVAr; "
              f"requests in sample: min {min(x['r'].min() for x in dr):.3f} max {max(x['r'].max() for x in dr):.3f}", flush=True)
