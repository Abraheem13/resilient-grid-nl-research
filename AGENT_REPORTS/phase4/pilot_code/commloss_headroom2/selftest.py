"""Checks (PV scale given on the command line, default 1.5; small sets from the training / selection weeks):
cost gradients and sensitivities against finite differences, the batched central optimiser against multi-start
SciPy L-BFGS-B, rule-parameter gradients (implicit function theorem) against finite differences, age 0 = fresh
command, and the hard-constrained SLSQP reference on a few snapshots."""
import sys, time, warnings

import numpy as np
import scipy.optimize as so

import hr2, common

warnings.filterwarnings("ignore")

if __name__ == "__main__":
    pls, shapes, labels = common.setup(); pv = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
    ds = [hr2.make_topo(pls[0], pls[k], shapes, pv, "train", 60, k, mixed=True) for k in range(6)]
    dr = [hr2.make_topo(pls[0], pls[k], shapes, pv, "sel", 40, k, with_refs=True, mismatch=True) for k in range(6)]
    d = dr[5]; pl = pls[5]; rng = np.random.default_rng(1)
    q = rng.uniform(-1, 1, d["qmax"].shape) * d["qmax"]
    S = pl.inj(d["S0"], q); V = pl.pf(S)
    for name, c in hr2.COSTS.items():
        f, g, X, H = c(pl, V, S, q, need=2); err = 0; herr = 0
        for k in range(6):
            h = 1e-6; qp = q.copy(); qp[:, k] += h; qm_ = q.copy(); qm_[:, k] -= h
            Sp = pl.inj(d["S0"], qp); Sm = pl.inj(d["S0"], qm_); Vp = pl.pf(Sp); Vm = pl.pf(Sm)
            fd = (c(pl, Vp, Sp, qp)[0] - c(pl, Vm, Sm, qm_)[0]) / (2 * h)
            err = max(err, np.max(np.abs(fd - g[:, k])) / (np.max(np.abs(g[:, k])) + 1e-12))
            Xfd = (np.abs(Vp[pl.db]) - np.abs(Vm[pl.db])).T / (2 * h)
            herr = max(herr, np.max(np.abs(Xfd - X[:, :, k])) / np.max(np.abs(X)))
        print(f"pv {pv} cost {name}: relative gradient error {err:.2e}, relative sensitivity error {herr:.2e}", flush=True)
    for name, key in (("J", "q0"), ("J0", "q_pen0"), ("ofo", "q_ofo")):
        c = hr2.COSTS[name]; qc = d[key][-1] if key == "q0" else d[key]
        Sc = pl.inj(d["S0"], qc); fc = c(pl, pl.pf(Sc), Sc, qc)[0]; worse = 0; better = 0
        for b in range(0, 40, 4):
            S0b = d["S0"][:, b:b + 1]; qmb = np.maximum(d["qmax"][b], 1e-12)

            def fg(x):
                Sx = pl.inj(S0b, x[None]); Vx = pl.pf(Sx); f, g, _, _ = c(pl, Vx, Sx, x[None], need=1); return f[0], g[0]
            best = min(so.minimize(fg, s, jac=True, method="L-BFGS-B", bounds=[(-a, a) for a in qmb],
                                   options=dict(maxiter=2000, ftol=1e-16, gtol=1e-13)).fun
                       for s in (np.zeros(6), qmb * rng.uniform(-1, 1, 6), qmb * rng.uniform(-1, 1, 6)))
            worse = max(worse, fc[b] - best); better = max(better, best - fc[b])
        print(f"pv {pv} central optimum of {name}: batched minus best of 3 SciPy starts: at most {worse:.2e} worse, {better:.2e} better (cost units)", flush=True)
    R = hr2.make_rules(2.0); rng = np.random.default_rng(2)
    batches = hr2.stack([hr2.view_mixed(x) for x in ds])
    for name in hr2.TRAINED:
        r = R[name]; x = rng.uniform(0.2, 0.8, r.nx)
        for cn in ("J", "ofo"):
            f, g = hr2.rule_cost(pls, batches, r, x, hr2.COSTS[cn], grad=True, steps=150, stol=1e-12)
            idx = rng.choice(r.nx, min(r.nx, 6), replace=False); errs = []
            for i in idx:
                h = 1e-6; xp = x.copy(); xp[i] += h; xm = x.copy(); xm[i] -= h
                gfd = (hr2.rule_cost(pls, batches, r, xp, hr2.COSTS[cn], steps=150) - hr2.rule_cost(pls, batches, r, xm, hr2.COSTS[cn], steps=150)) / (2 * h)
                errs.append(abs(gfd - g[i]))
            print(f"pv {pv} rule {name:15s} cost {cn}: |g|inf {np.max(np.abs(g)):.3e}, max abs error on 6 random parameters {max(errs):.2e}", flush=True)
    e = hr2.evaluate(pls, [hr2.view(x, 0) for x in dr], R["hold"], [])
    ref = np.concatenate([hr2.eval_q(pls[x["k"]], x, x["q0"][-1])["Jm"] for x in dr])
    print("age 0: hold J", e["Jm"].mean(), "central J", ref.mean(), "largest fixed-point residual", e["resid"].max(), flush=True)
    e = hr2.evaluate(pls, [hr2.view(x, 0) for x in dr], R["setpoint"], np.full(12, 0.6))
    print("age 0: setpoint (arbitrary gains) J", e["Jm"].mean(), flush=True)
    t1 = time.time()
    for b in range(10):
        h = hr2.hard_one(pl, d["S0"][:, b], d["qmax"][b], [d["q0"][-1][b], d["q_pen0"][b]], b)
        print("hard-constrained", {k: (round(v, 7) if isinstance(v, float) else v) for k, v in h.items() if k != "q"}, flush=True)
    print("seconds per hard-constrained snapshot", (time.time() - t1) / 10)
