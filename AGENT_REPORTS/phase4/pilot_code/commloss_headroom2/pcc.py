"""Follow-up to headroom pilot 2 (exploratory, development data only): reactive-power exchange at the substation
(TSO-DSO interface). Library on top of hr2.py; the plant, the split, the instants, the noise, the rules, the local
loop and the search are those of hr2.py / pipeline.py.

Q_sub = Im(Vs conj(I_slack)) * base, MVAr: reactive power the upstream grid feeds into the feeder at the slack bus
(positive = import; checked with a load-only case in selftest_pcc.py).
J2 = loss_MW + 1000 * sum_buses max(|V-1| - 0.045, 0)^2 + MU * (Q_sub - r)^2,  MU = 0.5 MW per MVAr^2.
Request models: B1 r = 0; B2 r piecewise constant over clock-aligned 60-minute blocks, i.i.d. uniform in
[-0.5, 0.5] MVAr, one series for the year from SeedSequence(ROOT, spawn_key=(4242,)).
A command computed at t - age is the minimiser of J2 for the state AND the request valid at t - age; the cost at t
uses the request valid at t. TEST weeks are never sampled (hr2.sample_minutes asserts it).
"""
from __future__ import annotations

import multiprocessing as mp
import pickle
import time

import numpy as np
import scipy.optimize as so
from scipy.stats import qmc

import hr2
import pipeline
from hr2 import LAM, MARGIN, AGES, OFFS, AGE_TO_J, ROOT, SPLIT_CODE

MU = 0.5
R_HALF = 0.5
BLOCK = 60
N_BLOCKS = hr2.YEAR_MIN // BLOCK
CAP_MVAR = 19.1
TRAINED2 = ["droop_local", "affine_local", "affdz_local", "setpoint", "aware", "aware_noage"]
FIXED2 = ["none", "default1547", "hold"]
LOCAL2 = ["none", "default1547", "droop_local", "affine_local", "affdz_local"]


def qsub(pl, V):
    I = pl.Ysn @ V + pl.Yss * pl.Vs
    return (pl.Vs * np.conj(I)).imag * pl.base               # MVAr, (B,)


def request(mode, t):
    t = np.asarray(t)
    if mode == "B1":
        return np.zeros(t.shape)
    if mode == "B2":
        rs = np.random.default_rng(np.random.SeedSequence(ROOT, spawn_key=(4242,))).uniform(-R_HALF, R_HALF, N_BLOCKS)
        return rs[(t // BLOCK) % N_BLOCKS]
    raise ValueError(mode)


def cost_J2(pl, V, S, q, r, need=0, margin=MARGIN, stol=1e-12):
    vm = np.abs(V).T
    e = np.maximum(np.abs(vm - 1) - (0.05 - margin), 0.0)
    err = qsub(pl, V) - r
    f = pl.loss(V, S) + LAM * (e ** 2).sum(1) + MU * err ** 2
    if need == 0:
        return f, None, None, None
    dV = pl.sens(V, S, stol)
    dvm = (np.conj(V.T)[:, :, None] * dV).real / vm[:, :, None]
    dS = pl.base * pl.Vs * np.conj(np.einsum("n,bnk->bk", pl.Ysn, dV))      # d(slack complex power)/dq, MVA per MVAr
    gQ = dS.imag
    g = dS.real + np.einsum("bn,bnk->bk", 2 * LAM * e * np.sign(vm - 1), dvm) + 2 * MU * err[:, None] * gQ
    X = dvm[:, pl.db, :]
    H = None
    if need == 2:
        GdV = np.einsum("nm,bml->bnl", pl.G, dV)
        H = 2 * pl.base * np.einsum("bnk,bnl->bkl", np.conj(dV), GdV).real
        act = (e > 0).astype(float)
        H = H + 2 * LAM * np.einsum("bnk,bnl->bkl", dvm * act[:, :, None], dvm) + 2 * MU * gQ[:, :, None] * gQ[:, None, :]
    return f, g, X, H


def central_r(pl, S0, qmax, r, q_init=None, iters=150, tol=1e-8, margin=MARGIN):
    """hr2.central for J2 (sequential box-QP, Gauss-Newton Hessian, Armijo on the true cost), request r per case."""
    B = qmax.shape[0]
    q = np.zeros((B, 6)) if q_init is None else np.clip(q_init, -qmax, qmax)
    pg = np.full(B, np.inf); stalled = np.zeros(B, bool)
    idx = np.arange(B); eye = np.eye(6)[None]
    Vall = pl.pf(pl.inj(S0, q))
    for it in range(iters):
        S0w, qw, qm, rw = S0[:, idx], q[idx], qmax[idx], r[idx]
        Sw = pl.inj(S0w, qw); Vw = pl.pf(Sw, Vall[:, idx])
        f, g, _, H = cost_J2(pl, Vw, Sw, qw, rw, need=2, margin=margin)
        H = H + eye * (1e-9 * np.trace(H, axis1=1, axis2=2) + 1e-12)[:, None, None]
        d = hr2.boxqp(H, g, -qm - qw, qm - qw)
        pgw = np.max(np.abs(d), 1); pg[idx] = pgw
        gd = np.einsum("bk,bk->b", g, d)
        acc = pgw <= tol
        s = np.ones(len(idx)); qn = qw.copy(); Vk = Vw.copy()
        for _ls in range(40):
            todo = ~acc
            if not todo.any():
                break
            qt = qw[todo] + s[todo, None] * d[todo]
            St = pl.inj(S0w[:, todo], qt); Vt = pl.pf(St, Vw[:, todo])
            ft = cost_J2(pl, Vt, St, qt, rw[todo], margin=margin)[0]
            ok = ft <= f[todo] + 1e-4 * s[todo] * gd[todo]
            ti = np.flatnonzero(todo)
            qn[ti[ok]] = qt[ok]; Vk[:, ti[ok]] = Vt[:, ok]; acc[ti[ok]] = True
            s[ti[~ok]] *= 0.5
        fail = ~acc
        stalled[idx[fail]] = True
        q[idx] = qn; Vall[:, idx] = Vk
        idx = idx[(pgw > tol) & ~fail]
        if len(idx) == 0:
            break
    S = pl.inj(S0, q); V = pl.pf(S, Vall)
    return q, V, dict(pg=pg, f=cost_J2(pl, V, S, q, r, margin=margin)[0], iters=it + 1, stalled=stalled, n_left=len(idx))


def central_multi(pl, S0, qmax, r, seed, margin=MARGIN):
    """Four starts (zero, uniform in the box, all at +qmax, all at -qmax); best cost per case. Returns q, V, info with
    spread = largest cost of a start minus the best (MW) and dq = largest distance of a start's solution (MVAr)."""
    rng = np.random.default_rng([ROOT, 98, seed])
    st = [None, rng.uniform(-1, 1, qmax.shape) * qmax, qmax.copy(), -qmax.copy()]
    outs = [central_r(pl, S0, qmax, r, q_init=s, margin=margin) for s in st]
    F = np.stack([o[2]["f"] for o in outs]); best = F.argmin(0); b = np.arange(len(best))
    q = np.stack([o[0] for o in outs])[best, b]
    V = np.stack([o[1] for o in outs])[best, :, b].T
    dq = np.max(np.abs(np.stack([o[0] for o in outs]) - q[None]), axis=(0, 2))
    return q, V, dict(pg=np.stack([o[2]["pg"] for o in outs])[best, b], f=F.min(0), spread=F.max(0) - F.min(0), dq=dq,
                      stalled=np.stack([o[2]["stalled"] for o in outs])[best, b], iters=max(o[2]["iters"] for o in outs))


def make_topo2(pl, shapes, pv, split, n, k, mode, mixed=False):
    """Same random stream as hr2.make_topo (same instants, noise and training ages as pilot 2), commands = argmin J2
    for the state and the request at the command instant."""
    lm, pm = shapes
    Sr = 0.715 * pv
    rng = np.random.default_rng(np.random.SeedSequence(ROOT, spawn_key=(int(round(pv * 100)), SPLIT_CODE[split], k)))
    t = hr2.sample_minutes(rng, split, n)
    gaps = [OFFS[i] - OFFS[i + 1] for i in range(len(OFFS) - 1)]
    eL = hr2.ou_path(rng, n, len(pl.lb), 0.03, 15.0, gaps)
    eP = hr2.ou_path(rng, n, 6, 0.10, 5.0, gaps)
    mls, gs, qms = [], [], []
    for j, off in enumerate(OFFS):
        mls.append(hr2.interp15(lm, t - off)[:, None] * (1 + eL[j]))
        g = np.clip(0.65 * pv * hr2.interp15(pm, t - off)[:, None] * (1 + eP[j]), 0.0, Sr)
        gs.append(g); qms.append(np.minimum(0.44 * Sr, np.sqrt(np.maximum(Sr ** 2 - g ** 2, 0.0))))
    r_now = request(mode, t)
    d = dict(k=k, t=t, Sr=Sr, pv=pv, mode=mode, S0=pl.base_inj(mls[-1], gs[-1]), g=gs[-1], qmax=qms[-1], g_cmd=np.stack(gs), r=r_now)
    if mixed:
        ai = rng.permutation(np.arange(n) % len(AGES))
        fin = ai < len(AGES) - 1
        jj = np.array([AGE_TO_J[int(AGES[i])] if i < len(AGES) - 1 else 0 for i in ai])
        b = np.arange(n)
        mlc = np.stack(mls)[jj, b]; gc = np.stack(gs)[jj, b]; qmc_ = np.stack(qms)[jj, b]
        r_cmd = request(mode, t - np.array(OFFS)[jj])
        q0, V, info = central_r(pl, pl.base_inj(mlc, gc), qmc_, r_cmd)
        v0 = np.abs(V[pl.db]).T
        f6 = fin[:, None]
        d["mix"] = dict(q0n=np.where(f6, q0 / Sr, 0.0), p0n=np.where(f6, gc / Sr, 0.0), v0=np.where(f6, v0, 1.0),
                        age=np.array([AGES[i] for i in ai], float)[:, None])
        d["cmd_pg"] = float(info["pg"].max()); d["cmd_stalled"] = int(info["stalled"].sum())
    else:
        r_cmd = np.stack([request(mode, t - off) for off in OFFS])
        m = len(OFFS) - 1                                    # older commands: one start
        q0, V, info = central_r(pl, np.concatenate([pl.base_inj(a, g) for a, g in zip(mls[:m], gs[:m])], 1),
                                np.concatenate(qms[:m], 0), r_cmd[:m].ravel())
        qn, Vn, infn = central_multi(pl, d["S0"], d["qmax"], r_now, k * 1000 + SPLIT_CODE[split])     # present: four starts
        d["q0"] = np.concatenate([q0.reshape(m, n, 6), qn[None]]); d["r_cmd"] = r_cmd
        d["v0"] = np.concatenate([np.abs(V[pl.db]).T.reshape(m, n, 6), np.abs(Vn[pl.db]).T[None]])
        d["cmd_pg"] = float(max(info["pg"].max(), infn["pg"].max())); d["cmd_stalled"] = int(info["stalled"].sum() + infn["stalled"].sum())
        d["ms_spread"] = infn["spread"]; d["ms_dq"] = infn["dq"]
        d["qs_lo"] = qsub(pl, pl.pf(pl.inj(d["S0"], d["qmax"]))); d["qs_hi"] = qsub(pl, pl.pf(pl.inj(d["S0"], -d["qmax"])))
    return d


def view2(d, age):
    o = hr2.view(d, age); o["r"] = d["r"]
    return o


def view_mixed2(d):
    o = hr2.view_mixed(d); o["r"] = d["r"]
    return o


def stack2(batches):
    if isinstance(batches, dict):
        return batches
    o = hr2.stack(batches); o["r"] = np.concatenate([d["r"] for d in batches])
    return o


def rule_cost2(pls, batches, rule, x, grad=False, steps=40, stol=1e-8):
    """hr2.rule_cost for J2: mean cost at the fixed point of the local loop, exact gradient (implicit function theorem)."""
    sb = stack2(batches)
    th = rule.theta(x)
    q, V, S = hr2.fixed_point(pls, sb, rule, th, steps=steps)
    K, n, B = V.shape
    f = np.empty(K * B); g = np.empty((K * B, 6)); X = np.empty((K * B, 6, 6))
    for i, k in enumerate(sb["ks"]):
        sl = slice(i * B, (i + 1) * B)
        if grad:
            f[sl], g[sl], X[sl], _ = cost_J2(pls[k], V[i], S[i], q[sl], sb["r"][sl], need=1, stol=stol)
        else:
            f[sl] = cost_J2(pls[k], V[i], S[i], q[sl], sb["r"][sl])[0]
    if not grad:
        return f.mean()
    t, dv, G = rule.tau(th, sb, np.abs(V[:, pls[0].db, :]).transpose(0, 2, 1).reshape(K * B, 6), grad=True)
    m = (np.abs(sb["Sr"] * t) < sb["qmax"]).astype(float)
    A = np.eye(6)[None] - (m * sb["Sr"] * dv)[:, :, None] * X
    lam = np.linalg.solve(np.transpose(A, (0, 2, 1)), g[:, :, None])[:, :, 0]
    gth = np.einsum("bi,bip->ip", lam * m * sb["Sr"], G) / (K * B)
    return f.mean(), rule.grad_x(gth)


def _pack(pl, V, S, q, r, Sr):
    m = hr2.metrics(pl, V, S)
    return dict(loss=m["loss"], maxviol=m["maxviol"], sumviol2=m["sumviol2"], err=qsub(pl, V) - r,
                J2m=cost_J2(pl, V, S, q, r)[0], qabs=np.abs(q).mean(1) / Sr)


def evaluate2(pls, batches, rule, x, steps=400, tol=1e-10):
    sb = stack2(batches)
    th = rule.theta(x)
    q, V, S = hr2.fixed_point(pls, sb, rule, th, steps=steps, sweeps=2, tol=tol)
    K, n, B = V.shape
    t, _, _ = rule.tau(th, sb, np.abs(V[:, pls[0].db, :]).transpose(0, 2, 1).reshape(K * B, 6))
    parts = [_pack(pls[k], V[i], S[i], q[i * B:(i + 1) * B], sb["r"][i * B:(i + 1) * B], sb["Sr"]) for i, k in enumerate(sb["ks"])]
    out = {key: np.concatenate([p[key] for p in parts]) for key in parts[0]}
    out["resid"] = np.max(np.abs(np.clip(sb["Sr"] * t, -sb["qmax"], sb["qmax"]) - q), 1)
    return out


def eval_q2(pl, d, q):
    S = pl.inj(d["S0"], q); V = pl.pf(S)
    o = _pack(pl, V, S, q, d["r"], d["Sr"]); o["resid"] = np.zeros(q.shape[0])
    return o


def lbfgs2(pls, batches, rule, x0, maxiter):
    r = so.minimize(lambda x: rule_cost2(pls, batches, rule, x, grad=True), np.clip(x0, 0, 1), jac=True, method="L-BFGS-B",
                    bounds=[(0.0, 1.0)] * rule.nx, options=dict(maxiter=maxiter, maxfun=int(1.3 * maxiter) + 10, maxcor=20, ftol=1e-13, gtol=1e-10))
    return r.x, float(r.fun), int(r.nfev)


# ------------------------------------------------------------------ worker pool (same search as pipeline.py)
_G = {}


def _winit(pls, shapes):
    _G.update(pls=pls, shapes=shapes)


def make_pool(pls, shapes, nproc=3):
    return mp.Pool(nproc, initializer=_winit, initargs=(pls, shapes))


def _data(path):
    if path not in _G:
        _G[path] = pickle.load(open(path, "rb"))
    return _G[path]


def _lb_task(a):
    name, capm, x0, maxit, tr_path = a
    t = time.time()
    x, f, nfev = lbfgs2(_G["pls"], _data(tr_path), hr2.make_rules(capm)[name], x0, maxit)
    return x, f, nfev, time.time() - t


def _de_task(a):
    name, capm, pop, gens, seed, maxit, de_path, tr_path = a
    rule = hr2.make_rules(capm)[name]
    t = time.time()
    init = qmc.LatinHypercube(rule.nx, seed=seed).random(pop)
    init[0] = rule.x_from_theta(np.tile(rule.default, (6, 1)))
    de = _data(de_path)
    r = so.differential_evolution(lambda x: rule_cost2(_G["pls"], de, rule, x), [(0.0, 1.0)] * rule.nx, init=init, maxiter=gens,
                                  tol=0.0, atol=0.0, polish=False, seed=seed, mutation=(0.5, 1.0), recombination=0.7, updating="immediate")
    x, f, nfev = lbfgs2(_G["pls"], _data(tr_path), rule, r.x, maxit)
    return x, f, nfev, time.time() - t, float(r.fun), int(r.nfev)


def _sel_task(a):
    name, capm, x, sel_path = a
    rule = hr2.make_rules(capm)[name]
    sbs = _data(sel_path)
    if name in LOCAL2:                                       # no command used: the cost is the same at every age
        sbs = sbs[-1:]
    return float(np.mean([rule_cost2(_G["pls"], sb, rule, x, steps=150) for sb in sbs]))


def _eval_task(a):
    name, capm, x, path, key = a
    return evaluate2(_G["pls"], _data(path)[key], hr2.make_rules(capm)[name], x)


def _set_task(a):
    pv, split, n, k, mode, mixed = a
    return make_topo2(_G["pls"][k], _G["shapes"], pv, split, n, k, mode, mixed)


def build_set2(pool, pv, split, n, mode, mixed=False, cache_dir=None, log=print):
    f = cache_dir / f"set2_{ROOT}_{mode}_{pv}_{split}_{n}_{int(mixed)}.pkl"
    if f.exists():
        log(f"  set {split} {mode} pv {pv}: loaded from cache")
        return pickle.load(open(f, "rb"))
    out = pool.map(_set_task, [(pv, split, n, k, mode, mixed) for k in range(6)], chunksize=1)
    for d in out:
        log(f"  set {split} {mode} pv {pv} topo {d['k']}: n={n} max last QP step {d['cmd_pg']:.1e} MVAr, line-search stops {d['cmd_stalled']}"
            + ("" if mixed else f", multi-start spread {1e3 * d['ms_spread'].max():.2e} kW, dq {d['ms_dq'].max():.1e} MVAr"))
    pickle.dump(out, open(f, "wb"))
    return out
