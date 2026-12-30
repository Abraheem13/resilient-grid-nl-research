"""Headroom pilot 2 (exploratory, development data only): library.

Plant: Z-bus fixed-point AC power flow (same equations as cvvbench.plants.fixed_point_ac.ACPlant, batched), exact
sensitivities by implicit differentiation of the fixed point. NumPy/SciPy only.

DATA SPLIT (design section 3): week = day // 7; week % 5 == 3 validation; week % 5 == 4 TEST.
This module can only sample 'train', 'sel' (validation weeks 3, 13, 23, 33, 43) and 'rep' (validation weeks
8, 18, 28, 38, 48). There is no code path that samples a test week; `sample_minutes` asserts it.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import scipy.optimize as so

ROOT = 20261231                      # own seed root (not COMMLOSS_ROOT, not the Part 1 tree)
LAM, MARGIN, GAMMA = 1000.0, 0.005, 0.35
RHO_OFO = 0.2828                     # prereg A5, q in 10-MVA per-unit
AGES = [0, 5, 14, 30, 60, 120, 240, 720, 1440, np.inf]
OFFS = [1440, 720, 240, 120, 60, 30, 14, 5, 0]          # chronological command instants before the evaluation instant
AGE_TO_J = {1440: 0, 720: 1, 240: 2, 120: 3, 60: 4, 30: 5, 14: 6, 5: 7, 0: 8}
YEAR_MIN = 366 * 1440
SPLIT_CODE = dict(train=1, sel=2, rep=3)


# ------------------------------------------------------------------ plant
class Plant:
    def __init__(self, F, spec):
        from cvvbench.plants.fixed_point_ac import ACPlant
        P = ACPlant(F.apply_config(spec), F.der_buses)
        assert P.n == 33 and P.n_energised == 33, "every bus must be energised"
        self.Z, self.Vnl, self.Vs, self.base = P.Z.copy(), P.Vnl.copy(), P.Vs, P.base
        self.db, self.lb, self.gb = P.dbus.copy(), P.lbus.copy(), P.gbus.copy()
        assert np.array_equal(self.db, self.gb)
        self.Ysn, self.Yss = P.Y[P.ref, P.nr].copy(), P.Y[P.ref, P.ref]
        self.G = P.Y[np.ix_(P.nr, P.nr)].real.copy()
        self.n = len(P.nr)
        self.L0 = (F.net.load.p_mw.values + 1j * F.net.load.q_mvar.values).copy()

    def base_inj(self, ml, g):
        """ml (B, n_load) load multipliers, g (B, 6) PV MW -> S0 (n, B) complex p.u. without inverter Q."""
        S = np.zeros((self.n, ml.shape[0]), complex)
        np.add.at(S, self.lb, -(self.L0[:, None] * ml.T) / self.base)
        S[self.gb] += g.T / self.base
        return S

    def inj(self, S0, q):
        S = S0.copy(); S[self.db] += 1j * q.T / self.base
        return S

    def pf(self, S, V0=None, tol=1e-11, max_iter=300):
        V = np.repeat(self.Vnl[:, None], S.shape[1], 1) if V0 is None else V0
        cS = np.conj(S)
        for _ in range(max_iter):
            Vn = self.Vnl[:, None] + self.Z @ (cS / np.conj(V))
            if np.max(np.abs(Vn - V)) < tol:
                return Vn
            V = Vn
        raise RuntimeError("power flow did not converge")

    def loss(self, V, S):
        I = self.Ysn @ V + self.Yss * self.Vs
        return (self.Vs * np.conj(I)).real * self.base + S.real.sum(0) * self.base      # MW, (B,)

    def sens(self, V, S, tol=1e-12):
        """dV/dq_k (complex, p.u. per MVAr) for the 6 inverters: (B, n, 6). Implicit derivative of
        V = Vnl + Z conj(S / V):  dV + Z D conj(dV) = Z conj(dS) / conj(V),  D = diag(conj(S) / conj(V)^2),
        solved by the same contraction as the power flow (checked against finite differences in selftest.py)."""
        n, B = V.shape
        D = (np.conj(S) / np.conj(V) ** 2)[:, :, None]
        r = self.Z[:, self.db][:, None, :] * ((-1j / self.base) / np.conj(V[self.db].T))[None, :, :]
        x = r; scale = np.max(np.abs(r))
        for _ in range(500):
            xn = r - (self.Z @ (D * np.conj(x)).reshape(n, B * 6)).reshape(n, B, 6)
            if np.max(np.abs(xn - x)) < tol * scale:
                return np.ascontiguousarray(xn.transpose(1, 0, 2))
            x = xn
        raise RuntimeError("sensitivity iteration did not converge")


def metrics(pl, V, S):
    vm = np.abs(V).T
    viol = np.maximum(np.abs(vm - 1) - 0.05, 0.0)
    return dict(loss=pl.loss(V, S), maxviol=viol.max(1), sumviol=viol.sum(1), sumviol2=(viol ** 2).sum(1), vm=vm)


# ------------------------------------------------------------------ costs (value, d/dq, Gauss-Newton Hessian)
def cost_J(pl, V, S, q, need=0, margin=MARGIN, stol=1e-12):
    vm = np.abs(V).T
    e = np.maximum(np.abs(vm - 1) - (0.05 - margin), 0.0)
    f = pl.loss(V, S) + LAM * (e ** 2).sum(1)
    if need == 0:
        return f, None, None, None
    dV = pl.sens(V, S, stol)
    dvm = (np.conj(V.T)[:, :, None] * dV).real / vm[:, :, None]
    g = pl.base * (pl.Vs * np.conj(np.einsum("n,bnk->bk", pl.Ysn, dV))).real
    g = g + np.einsum("bn,bnk->bk", 2 * LAM * e * np.sign(vm - 1), dvm)
    X = dvm[:, pl.db, :]
    H = None
    if need == 2:
        GdV = np.einsum("nm,bml->bnl", pl.G, dV)
        H = 2 * pl.base * np.einsum("bnk,bnl->bkl", np.conj(dV), GdV).real
        act = (e > 0).astype(float)
        H = H + 2 * LAM * np.einsum("bnk,bnl->bkl", dvm * act[:, :, None], dvm)
    return f, g, X, H


def cost_J0(pl, V, S, q, need=0, stol=1e-12):
    return cost_J(pl, V, S, q, need, margin=0.0, stol=stol)


def cost_ofo(pl, V, S, q, need=0, stol=1e-12):
    v = np.abs(V[pl.db]).T
    f = 0.5 * ((v - 1) ** 2).sum(1) + 0.5 * RHO_OFO * ((q / 10.0) ** 2).sum(1)
    if need == 0:
        return f, None, None, None
    dV = pl.sens(V, S, stol)
    Vd = V[pl.db].T
    X = (np.conj(Vd)[:, :, None] * dV[:, pl.db, :]).real / v[:, :, None]
    g = np.einsum("bi,bik->bk", v - 1, X) + RHO_OFO * q / 100.0
    H = None
    if need == 2:
        H = np.einsum("bik,bil->bkl", X, X) + (RHO_OFO / 100.0) * np.eye(6)[None]
    return f, g, X, H


COSTS = dict(J=cost_J, J0=cost_J0, ofo=cost_ofo)


# ------------------------------------------------------------------ central optimum of a penalised cost (batched)
def boxqp(H, g, lo, hi, iters=60):
    """min g.d + 0.5 d.H.d, lo <= d <= hi (lo <= 0 <= hi), batched. Bertsekas projected Newton: Newton step on the
    free variables, scaled-gradient step on the variables at a bound whose multiplier keeps them there, backtracking
    along the projection arc on the (cheap) quadratic; a few coordinate-descent sweeps at the end as a safeguard."""
    B = g.shape[0]
    d = np.zeros_like(g)
    eye = np.eye(6)[None]
    dg = np.einsum("bii->bi", H)
    qobj = lambda x: ((g + 0.5 * (H @ x[:, :, None])[:, :, 0]) * x).sum(1)
    fo = qobj(d)
    for _ in range(iters):
        r = g + (H @ d[:, :, None])[:, :, 0]
        act = ((d <= lo + 1e-12) & (r > 0)) | ((d >= hi - 1e-12) & (r < 0))
        fr = (~act).astype(float)
        Hm = H * fr[:, :, None] * fr[:, None, :] + eye * (1 - fr)[:, :, None]
        p = -np.linalg.solve(Hm, (r * fr)[:, :, None])[:, :, 0]
        p = np.where(act, -r / dg, p)
        dn = np.clip(d + p, lo, hi)
        if np.max(np.abs(dn - d)) < 1e-14:
            break
        s = np.ones(B); done = np.zeros(B, bool); best = d.copy(); fb = fo.copy()
        for _ls in range(30):
            dn = np.clip(d + s[:, None] * p, lo, hi)
            fn = qobj(dn)
            ok = (~done) & (fn <= fo + 1e-6 * np.einsum("bk,bk->b", r, dn - d))
            best[ok] = dn[ok]; fb[ok] = fn[ok]; done |= ok
            if done.all():
                break
            s = np.where(done, s, 0.5 * s)
        d, fo = best, fb
    for _ in range(5):
        for i in range(6):
            r = g[:, i] + np.einsum("bj,bj->b", H[:, i, :], d) - H[:, i, i] * d[:, i]
            d[:, i] = np.clip(-r / H[:, i, i], lo[:, i], hi[:, i])
    return d


def central(pl, S0, qmax, cost, q_init=None, iters=120, tol=1e-8, trace=None):
    """Sequential box-QP (Gauss-Newton Hessian, Armijo backtracking on the true cost) on the box |q| <= qmax.
    Converged cases leave the working set. Returns q, V, info: pg = size of the last QP step per case (MVAr; a
    Karush-Kuhn-Tucker residual), stalled = line search failed."""
    B = qmax.shape[0]
    q = np.zeros((B, 6)) if q_init is None else np.clip(q_init, -qmax, qmax)
    pg = np.full(B, np.inf); stalled = np.zeros(B, bool)
    idx = np.arange(B)
    eye = np.eye(6)[None]
    Vw = pl.pf(pl.inj(S0, q))
    Vall = Vw.copy()
    for it in range(iters):
        S0w, qw, qm = S0[:, idx], q[idx], qmax[idx]
        Sw = pl.inj(S0w, qw); Vw = pl.pf(Sw, Vall[:, idx])
        f, g, _, H = cost(pl, Vw, Sw, qw, need=2)
        H = H + eye * (1e-9 * np.trace(H, axis1=1, axis2=2) + 1e-12)[:, None, None]
        d = boxqp(H, g, -qm - qw, qm - qw)
        pgw = np.max(np.abs(d), 1); pg[idx] = pgw
        if trace is not None:
            trace.append((len(idx), float(pgw.max())))
        gd = np.einsum("bk,bk->b", g, d)
        acc = pgw <= tol
        s = np.ones(len(idx)); qn = qw.copy(); Vn_keep = Vw.copy()
        for ls in range(40):
            todo = ~acc
            if not todo.any():
                break
            qt = qw[todo] + s[todo, None] * d[todo]
            St = pl.inj(S0w[:, todo], qt); Vt = pl.pf(St, Vw[:, todo])
            ft = cost(pl, Vt, St, qt)[0]
            ok = ft <= f[todo] + 1e-4 * s[todo] * gd[todo]
            ti = np.flatnonzero(todo)
            qn[ti[ok]] = qt[ok]; Vn_keep[:, ti[ok]] = Vt[:, ok]; acc[ti[ok]] = True
            s[ti[~ok]] *= 0.5
        fail = ~acc
        stalled[idx[fail]] = True
        q[idx] = qn; Vall[:, idx] = Vn_keep
        keep = (pgw > tol) & ~fail
        idx = idx[keep]
        if len(idx) == 0:
            break
    S = pl.inj(S0, q); V = pl.pf(S, Vall)
    return q, V, dict(pg=pg, f=cost(pl, V, S, q)[0], iters=it + 1, stalled=stalled, n_left=len(idx))


# ------------------------------------------------------------------ hard-constrained optimum (one snapshot, SLSQP)
def hard_one(pl, S0c, qmax, starts, seed):
    """min losses s.t. 0.95 <= |V_b| <= 1.05 at every bus, |q| <= qmax. Lexicographic when infeasible: first the
    smallest achievable worst excess t*, then losses subject to excess <= t*. Returns dict."""
    qm = np.maximum(qmax, 1e-9)
    S0 = S0c[:, None]
    cache = {}

    def ev(q):
        key = q.tobytes()
        if key not in cache:
            if len(cache) > 4:
                cache.clear()
            S = pl.inj(S0, q[None]); V = pl.pf(S)
            dV = pl.sens(V, S)[0]
            vm = np.abs(V[:, 0])
            dvm = (np.conj(V[:, 0])[:, None] * dV).real / vm[:, None]
            loss = pl.loss(V, S)[0]
            dl = pl.base * (pl.Vs * np.conj(pl.Ysn @ dV)).real
            cache[key] = (loss, dl, vm, dvm)
        return cache[key]

    def maxviol(q):
        vm = ev(q)[2]
        return float(np.max(np.maximum(np.abs(vm - 1) - 0.05, 0)))

    bq = [(-a, a) for a in qm]
    rng = np.random.default_rng([ROOT, 99, seed])
    starts = [np.clip(s, -qm, qm) for s in starts] + [np.zeros(6)] + [rng.uniform(-qm, qm) for _ in range(2)]
    mv = [maxviol(s) for s in starts]
    tstar = 0.0; n_fail = 0; q_p1 = None
    if min(mv) > 1e-9:                                   # phase 1: smallest worst excess
        best = (min(mv), starts[int(np.argmin(mv))])
        for s0 in list(starts):
            z0 = np.r_[s0, maxviol(s0) + 1e-4]
            cons = [dict(type="ineq", fun=lambda z: 100 * np.r_[1.05 + z[6] - ev(z[:6])[2], ev(z[:6])[2] - 0.95 + z[6]],
                         jac=lambda z: 100 * np.block([[-ev(z[:6])[3], np.ones((pl.n, 1))], [ev(z[:6])[3], np.ones((pl.n, 1))]]))]
            r = so.minimize(lambda z: 100 * z[6], z0, jac=lambda z: np.r_[np.zeros(6), 100.0], method="SLSQP",
                            bounds=bq + [(0, 1)], constraints=cons, options=dict(maxiter=300, ftol=1e-14))
            qq = np.clip(r.x[:6], -qm, qm); m = maxviol(qq)
            if m < best[0]:
                best = (m, qq)
        tstar, q_p1 = best
        if tstar <= 1e-9:
            tstar = 0.0
        starts.append(q_p1)
    relax = tstar + (1e-8 if tstar > 0 else 0.0)
    cons = [dict(type="ineq", fun=lambda q: 100 * np.r_[1.05 + relax - ev(q)[2], ev(q)[2] - 0.95 + relax],
                 jac=lambda q: 100 * np.vstack([-ev(q)[3], ev(q)[3]]))]
    sols = []
    for s0 in starts:
        try:
            r = so.minimize(lambda q: 1e3 * ev(q)[0], s0, jac=lambda q: 1e3 * ev(q)[1], method="SLSQP", bounds=bq,
                            constraints=cons, options=dict(maxiter=400, ftol=1e-13))
        except Exception:
            n_fail += 1; continue
        qq = np.clip(r.x, -qm, qm)
        if maxviol(qq) <= relax + 1e-7 and np.isfinite(r.fun):
            sols.append((ev(qq)[0], qq, r.status))
        else:
            n_fail += 1
    fallback = False
    if not sols:                                         # no start produced a feasible point: best feasible start
        fallback = True
        cand = [(ev(s)[0], s, -1) for s in starts if maxviol(s) <= relax + 1e-7]
        if not cand:
            cand = [(ev(starts[int(np.argmin([maxviol(s) for s in starts]))])[0], starts[int(np.argmin([maxviol(s) for s in starts]))], -2)]
        sols = cand
    losses = np.array([s[0] for s in sols])
    k = int(np.argmin(losses)); q = sols[k][1]
    return dict(q=q, loss=float(losses[k]), tstar=float(tstar), infeasible=bool(tstar > 1e-6), n_fail=n_fail,
                n_ok=len(sols), spread=float(losses.max() - losses.min()), fallback=fallback, maxviol=maxviol(q))


# ------------------------------------------------------------------ scenarios
def split_weeks(split):
    w = np.arange(53)
    if split == "train":
        return w[(w % 5 != 3) & (w % 5 != 4)]
    val = w[w % 5 == 3]
    if split == "sel":
        return val[0::2]
    if split == "rep":
        return val[1::2]
    raise ValueError("this pilot never samples test weeks")


def sample_minutes(rng, split, n):
    """Evaluation instants t, uniform over the minutes of the split's weeks, first day of each week excluded so
    that the oldest command instant (t - 1440) lies in the same week (hence the same split)."""
    weeks = split_weeks(split)
    day = np.arange(366)
    ok_day = np.isin(day // 7, weeks) & (day % 7 >= 1)
    mins = (np.flatnonzero(ok_day)[:, None] * 1440 + np.arange(1440)[None, :]).ravel()
    t = rng.choice(mins, n, replace=True)
    for off in (0, 1440):
        wk = ((t - off) // 1440) // 7
        assert not np.any(wk % 5 == 4), "TEST week touched"
        assert np.all(np.isin(wk, weeks))
    return t


def interp15(x, m):
    i = m // 15; f = (m % 15) / 15.0
    return x[i % len(x)] * (1 - f) + x[(i + 1) % len(x)] * f


def ou_path(rng, N, m, sd, tau, gaps):
    x = rng.standard_normal((N, m)) * sd; out = [x]
    for g in gaps:
        a = np.exp(-g / tau)
        x = a * x + sd * np.sqrt(1 - a * a) * rng.standard_normal((N, m)); out.append(x)
    return out


def make_topo(pl0, pl, shapes, pv, split, n, k, with_refs=False, mismatch=False, mixed=False):
    """One topology: n snapshots at evaluation instants t and the state at t - off for off in OFFS (real time shift on
    the 1-min interpolated profile year; multiplicative OU noise per element, sampled exactly at the needed instants:
    load SD 3 % tau 15 min, PV SD 10 % tau 5 min). Central command q0 = argmin J (LAM 1000, MARGIN 0.005) on the
    state at the command instant; v0 / p0 are the inverter's own voltage / PV power there.
    mixed=True (training): one age per snapshot (equal counts over AGES), only that command is computed."""
    lm, pm = shapes
    Sr = 0.715 * pv
    rng = np.random.default_rng(np.random.SeedSequence(ROOT, spawn_key=(int(round(pv * 100)), SPLIT_CODE[split], k)))
    t = sample_minutes(rng, split, n)
    gaps = [OFFS[i] - OFFS[i + 1] for i in range(len(OFFS) - 1)]
    eL = ou_path(rng, n, len(pl.lb), 0.03, 15.0, gaps)
    eP = ou_path(rng, n, 6, 0.10, 5.0, gaps)
    mls, gs, qms = [], [], []
    for j, off in enumerate(OFFS):
        mls.append(interp15(lm, t - off)[:, None] * (1 + eL[j]))
        g = np.clip(0.65 * pv * interp15(pm, t - off)[:, None] * (1 + eP[j]), 0.0, Sr)
        gs.append(g); qms.append(np.minimum(0.44 * Sr, np.sqrt(np.maximum(Sr ** 2 - g ** 2, 0.0))))
    d = dict(k=k, t=t, Sr=Sr, pv=pv, S0=pl.base_inj(mls[-1], gs[-1]), g=gs[-1], qmax=qms[-1], g_cmd=np.stack(gs))
    if mixed:
        ai = rng.permutation(np.arange(n) % len(AGES))
        fin = ai < len(AGES) - 1
        jj = np.array([AGE_TO_J[int(AGES[i])] if i < len(AGES) - 1 else 0 for i in ai])
        b = np.arange(n)
        mlc = np.stack(mls)[jj, b]; gc = np.stack(gs)[jj, b]; qmc = np.stack(qms)[jj, b]
        q0, V, info = central(pl, pl.base_inj(mlc, gc), qmc, cost_J)
        v0 = np.abs(V[pl.db]).T
        f6 = fin[:, None]
        d["mix"] = dict(q0n=np.where(f6, q0 / Sr, 0.0), p0n=np.where(f6, gc / Sr, 0.0), v0=np.where(f6, v0, 1.0),
                        age=np.array([AGES[i] for i in ai], float)[:, None])
    else:
        q0, V, info = central(pl, np.concatenate([pl.base_inj(m, g) for m, g in zip(mls, gs)], 1), np.concatenate(qms, 0), cost_J)
        d["q0"] = q0.reshape(len(OFFS), n, 6); d["v0"] = np.abs(V[pl.db]).T.reshape(len(OFFS), n, 6)
    d["cmd_pg"] = float(info["pg"].max()); d["cmd_iters"] = info["iters"]; d["cmd_stalled"] = int(info["stalled"].sum())
    if mismatch and k > 0:                                # command computed on the base topology, same exogenous state
        qb, Vb, infb = central(pl0, np.concatenate([pl0.base_inj(m, g) for m, g in zip(mls, gs)], 1), np.concatenate(qms, 0), cost_J)
        d["q0_base"] = qb.reshape(len(OFFS), n, 6); d["v0_base"] = np.abs(Vb[pl0.db]).T.reshape(len(OFFS), n, 6)
        d["cmd_pg"] = max(d["cmd_pg"], float(infb["pg"].max()))
    if with_refs:
        qp, Vp, infp = central(pl, d["S0"], d["qmax"], cost_J0)
        d["q_pen0"] = qp; d["pen0_pg"] = float(infp["pg"].max())
        qo, Vo, info_o = central(pl, d["S0"], d["qmax"], cost_ofo)
        d["q_ofo"] = qo; d["ofo_pg"] = float(info_o["pg"].max())
    return d


def view(d, age, base_cmd=False):
    """Batch dict for one age (minutes or inf). Units inside rules: q, p / rating; v in p.u.; age in minutes."""
    Sr = d["Sr"]; B = d["g"].shape[0]
    o = dict(k=d["k"], S0=d["S0"], qmax=d["qmax"], Sr=Sr, pn=d["g"] / Sr)
    if np.isinf(age):
        o.update(q0n=np.zeros((B, 6)), p0n=np.zeros((B, 6)), v0=np.ones((B, 6)), age=np.full((B, 1), np.inf))
    else:
        j = AGE_TO_J[int(age)]
        q0 = d["q0_base"][j] if base_cmd else d["q0"][j]
        v0 = d["v0_base"][j] if base_cmd else d["v0"][j]
        o.update(q0n=q0 / Sr, p0n=d["g_cmd"][j] / Sr, v0=v0, age=np.full((B, 1), float(age)))
    return o


def view_mixed(d):
    """Training batch: one age per snapshot (make_topo(mixed=True))."""
    o = dict(k=d["k"], S0=d["S0"], qmax=d["qmax"], Sr=d["Sr"], pn=d["g"] / d["Sr"])
    o.update(d["mix"])
    return o


# ------------------------------------------------------------------ rules
PNAMES = ["c1", "k1", "a", "c2", "k2", "vc", "d", "lT", "lP"]
DEF_SLOPE = 0.44 / 0.06                                   # default-curve slope, q/S per p.u.


class Rule:
    """target/S = w * (q0 + c1 (p - p0) - k1 (v - v0)) + (1 - w) * (a + c2 p - k2 dz(v - vc; d)),
    w = exp(-age/T - |p - p0|/P) ('blend'), 1 ('one') or 0 ('zero'). Every rule of the study is a special case."""

    def __init__(self, name, wmode, free, fixed=None, tied=False, use_age=True, use_drift=True, cap_mult=2.0):
        self.name, self.wmode, self.tied, self.use_age, self.use_drift = name, wmode, tied, use_age, use_drift
        self.cap = cap_mult * DEF_SLOPE
        self.free = np.array([p in free for p in PNAMES])
        dflt = dict(c1=0.0, k1=0.0, a=0.0, c2=0.0, k2=min(DEF_SLOPE, self.cap), vc=1.0, d=0.02, lT=np.log(60.0), lP=np.log(0.3))
        if fixed:
            dflt.update(fixed)
        self.default = np.array([dflt[p] for p in PNAMES])
        self.lo = np.array([-2.0, 0.0, -0.5, -2.0, 0.0, 0.94, 0.0, 0.0, np.log(0.01)])
        self.hi = np.array([2.0, self.cap, 0.5, 2.0, self.cap, 1.06, 0.06, np.log(1e5), np.log(30.0)])
        self.nfree = int(self.free.sum())
        self.nx = self.nfree * (1 if tied else 6)

    def n_params(self):
        return self.nx

    def theta(self, x):
        th = np.tile(self.default, (6, 1))
        if self.nx:
            xx = np.asarray(x).reshape((1 if self.tied else 6), self.nfree)
            th[:, self.free] = self.lo[self.free] + (self.hi[self.free] - self.lo[self.free]) * xx
        return th

    def x_from_theta(self, th):
        xx = (th[:, self.free] - self.lo[self.free]) / (self.hi[self.free] - self.lo[self.free])
        xx = np.clip(xx, 0, 1)
        return (xx.mean(0) if self.tied else xx).ravel()

    def grad_x(self, gth):
        gx = gth[:, self.free] * (self.hi[self.free] - self.lo[self.free])
        return (gx.sum(0) if self.tied else gx).ravel()

    def tau(self, th, d, v, grad=False):
        c1, k1, a, c2, k2, vc, dd, lT, lP = [th[:, i][None, :] for i in range(9)]
        pn, p0n, q0n, v0, age = d["pn"], d["p0n"], d["q0n"], d["v0"], d["age"]
        dp = pn - p0n
        x = v - vc; ind = (np.abs(x) > dd).astype(float); sg = np.sign(x)
        dz = sg * np.maximum(np.abs(x) - dd, 0.0)
        rule = a + c2 * pn - k2 * dz
        anchor = q0n + c1 * dp - k1 * (v - v0)
        fin = np.isfinite(age)
        agef = np.where(fin, age, 0.0)
        if self.wmode == "zero":
            w = np.zeros_like(v)
        elif self.wmode == "one":
            w = np.ones_like(v)
        else:
            ex = np.zeros_like(v)
            if self.use_age:
                ex = ex - agef / np.exp(lT)
            if self.use_drift:
                ex = ex - np.abs(dp) / np.exp(lP)
            w = np.exp(ex) * fin
        t = w * anchor + (1 - w) * rule
        if not grad:
            return t, None, None
        dv = -w * k1 - (1 - w) * k2 * ind
        G = np.zeros(v.shape + (9,))
        G[..., 0] = w * dp; G[..., 1] = -w * (v - v0); G[..., 2] = 1 - w; G[..., 3] = (1 - w) * pn
        G[..., 4] = -(1 - w) * dz; G[..., 5] = (1 - w) * k2 * ind; G[..., 6] = (1 - w) * k2 * sg * ind
        if self.wmode == "blend":
            if self.use_age:
                G[..., 7] = (anchor - rule) * w * agef / np.exp(lT)
            if self.use_drift:
                G[..., 8] = (anchor - rule) * w * np.abs(dp) / np.exp(lP)
        return t, dv, G


def make_rules(cap_mult=2.0):
    R = {}
    z = dict(a=0.0, c2=0.0)
    R["none"] = Rule("none", "zero", [], dict(k2=0.0, **z), cap_mult=cap_mult)
    R["default1547"] = Rule("default1547", "zero", [], dict(k2=DEF_SLOPE, vc=1.0, d=0.02, **z), cap_mult=cap_mult)
    R["hold"] = Rule("hold", "one", [], cap_mult=cap_mult)
    R["droop_shared"] = Rule("droop_shared", "zero", ["k2", "vc", "d"], z, tied=True, cap_mult=cap_mult)
    R["droop_local"] = Rule("droop_local", "zero", ["k2", "vc", "d"], z, cap_mult=cap_mult)
    R["affine_local"] = Rule("affine_local", "zero", ["a", "c2", "k2"], dict(vc=1.0, d=0.0), cap_mult=cap_mult)
    R["affdz_local"] = Rule("affdz_local", "zero", ["a", "c2", "k2", "vc", "d"], cap_mult=cap_mult)      # = aware, no command
    R["setpoint"] = Rule("setpoint", "one", ["c1", "k1"], cap_mult=cap_mult)
    R["aware"] = Rule("aware", "blend", PNAMES, cap_mult=cap_mult)
    R["aware_noage"] = Rule("aware_noage", "blend", [p for p in PNAMES if p != "lT"], use_age=False, cap_mult=cap_mult)
    R["aware_nodrift"] = Rule("aware_nodrift", "blend", [p for p in PNAMES if p != "lP"], use_drift=False, cap_mult=cap_mult)
    R["aware_noanchor"] = Rule("aware_noanchor", "blend", [p for p in PNAMES if p not in ("c1", "k1")], cap_mult=cap_mult)
    return R


TRAINED = ["droop_shared", "droop_local", "affine_local", "affdz_local", "setpoint", "aware", "aware_noage",
           "aware_nodrift", "aware_noanchor"]
LOCAL_ONLY = ["none", "default1547", "droop_shared", "droop_local", "affine_local", "affdz_local"]


# ------------------------------------------------------------------ local loop: static fixed point
def stack(batches):
    """List of view dicts with equal batch size -> one stacked batch (K slices; slice i lives on plant ks[i])."""
    if isinstance(batches, dict):
        return batches
    o = dict(ks=[d["k"] for d in batches], Sr=batches[0]["Sr"], S0=np.stack([d["S0"] for d in batches]))
    for key in ("qmax", "pn", "q0n", "p0n", "v0", "age"):
        o[key] = np.concatenate([d[key] for d in batches], 0)
    return o


def fixed_point(pls, sb, rule, th, steps=60, sweeps=1, tol=None):
    """Damped iteration q <- q + GAMMA (clip(target, +-qmax) - q) from q = 0 for every snapshot of the stacked batch,
    with `sweeps` power-flow sweeps per step (joint fixed point); then the power flow is converged at the final q.
    tol: early exit on the largest step (MVAr). Returns q (K*B, 6), V (K, n, B), S (K, n, B)."""
    S0, qmax, Sr = sb["S0"], sb["qmax"], sb["Sr"]
    K, n, B = S0.shape
    pl0 = pls[0]; db = pl0.db; base = pl0.base
    Zs = np.stack([pls[k].Z for k in sb["ks"]]); Vnl = np.stack([pls[k].Vnl for k in sb["ks"]])[:, :, None]
    q = np.zeros((K * B, 6)); V = np.repeat(Vnl, B, 2)
    S = S0.copy()

    def setq():
        S[:, db, :] = S0[:, db, :] + 1j * q.reshape(K, B, 6).transpose(0, 2, 1) / base

    for it in range(steps):
        setq(); cS = np.conj(S)
        for _ in range(sweeps):
            V = Vnl + Zs @ (cS / np.conj(V))
        t, _, _ = rule.tau(th, sb, np.abs(V[:, db, :]).transpose(0, 2, 1).reshape(K * B, 6))
        dq = GAMMA * (np.clip(Sr * t, -qmax, qmax) - q)
        q = q + dq
        if tol is not None and np.max(np.abs(dq)) < tol:
            break
    setq(); cS = np.conj(S)
    for _ in range(300):
        Vn = Vnl + Zs @ (cS / np.conj(V))
        done = np.max(np.abs(Vn - V)) < 1e-11
        V = Vn
        if done:
            break
    else:
        raise RuntimeError("power flow did not converge")
    return q, V, S


def rule_cost(pls, batches, rule, x, cost, grad=False, steps=40, stol=1e-8):
    """Mean cost over a stacked batch at the fixed point; exact gradient w.r.t. x by the implicit function theorem:
    dq = (I - D X)^-1 Phi_theta dtheta, D = diag(unclipped * S * dtau/dv)."""
    sb = stack(batches)
    th = rule.theta(x)
    q, V, S = fixed_point(pls, sb, rule, th, steps=steps)
    K, n, B = V.shape
    f = np.empty(K * B); g = np.empty((K * B, 6)); X = np.empty((K * B, 6, 6))
    for i, k in enumerate(sb["ks"]):
        sl = slice(i * B, (i + 1) * B)
        if grad:
            f[sl], g[sl], X[sl], _ = cost(pls[k], V[i], S[i], q[sl], need=1, stol=stol)
        else:
            f[sl] = cost(pls[k], V[i], S[i], q[sl])[0]
    if not grad:
        return f.mean()
    t, dv, G = rule.tau(th, sb, np.abs(V[:, pls[0].db, :]).transpose(0, 2, 1).reshape(K * B, 6), grad=True)
    m = (np.abs(sb["Sr"] * t) < sb["qmax"]).astype(float)
    A = np.eye(6)[None] - (m * sb["Sr"] * dv)[:, :, None] * X
    lam = np.linalg.solve(np.transpose(A, (0, 2, 1)), g[:, :, None])[:, :, 0]
    gth = np.einsum("bi,bip->ip", lam * m * sb["Sr"], G) / (K * B)
    return f.mean(), rule.grad_x(gth)


def evaluate(pls, batches, rule, x, steps=400, tol=1e-10):
    """Per-snapshot physical metrics at the converged fixed point; resid = max |clip(target) - q| (MVAr)."""
    sb = stack(batches)
    th = rule.theta(x)
    q, V, S = fixed_point(pls, sb, rule, th, steps=steps, sweeps=2, tol=tol)
    K, n, B = V.shape
    t, _, _ = rule.tau(th, sb, np.abs(V[:, pls[0].db, :]).transpose(0, 2, 1).reshape(K * B, 6))
    out = dict(loss=[], maxviol=[], sumviol=[], sumviol2=[], Jm=[], ofo=[])
    for i, k in enumerate(sb["ks"]):
        sl = slice(i * B, (i + 1) * B)
        m = metrics(pls[k], V[i], S[i])
        for key in ("loss", "maxviol", "sumviol", "sumviol2"):
            out[key].append(m[key])
        out["Jm"].append(cost_J(pls[k], V[i], S[i], q[sl])[0]); out["ofo"].append(cost_ofo(pls[k], V[i], S[i], q[sl])[0])
    out = {k: np.concatenate(v) for k, v in out.items()}
    out["qabs"] = np.abs(q).mean(1) / sb["Sr"]
    out["resid"] = np.max(np.abs(np.clip(sb["Sr"] * t, -sb["qmax"], sb["qmax"]) - q), 1)
    return out


def eval_q(pl, d, q):
    """Metrics for a given reactive dispatch (references)."""
    S = pl.inj(d["S0"], q); V = pl.pf(S)
    m = metrics(pl, V, S)
    return dict(loss=m["loss"], maxviol=m["maxviol"], sumviol=m["sumviol"], sumviol2=m["sumviol2"],
                qabs=np.abs(q).mean(1) / d["Sr"], resid=np.zeros(q.shape[0]), Jm=cost_J(pl, V, S, q)[0],
                ofo=cost_ofo(pl, V, S, q)[0])


# ------------------------------------------------------------------ training (identical procedure for every rule)
def lbfgs(pls, batches, rule, x0, cost, maxiter):
    fun = lambda x: rule_cost(pls, batches, rule, x, cost, grad=True)
    r = so.minimize(fun, np.clip(x0, 0, 1), jac=True, method="L-BFGS-B", bounds=[(0.0, 1.0)] * rule.nx,
                    options=dict(maxiter=maxiter, maxfun=int(1.3 * maxiter) + 10, maxcor=20, ftol=1e-13, gtol=1e-10))
    return r.x, float(r.fun), int(r.nfev)
