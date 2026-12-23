"""A6 estimators: every test checks against an independent reference (batch algebra, brute-force argmin, dense GP
posterior, central finite differences) on SYNTHETIC LINEAR DATA ONLY (D-019 item 7: no feeder, schedule or tuning
draw is used; no cost, violation or comparison quantity is computed)."""
import copy

import numpy as np
import pytest

from cvvbench.estimators import base
from cvvbench.estimators.common import FIV, Library, Recorded, joint_implicit, prox_step
from cvvbench.estimators.registry import ARMS, LEARNING_ARMS
from cvvbench.estimators.meta import window_forward_backward
from cvvbench.protocol import budget as B


# ----------------------------------------------------------------------------------------------- synthetic world

def world(m=3, ncfg=4, nop=3, seed=0):
    r = np.random.default_rng(seed)
    n = 2 * m
    X0 = 0.05 * np.eye(m) + 0.01 * r.standard_normal((m, m))
    R0 = 0.02 * np.eye(m) + 0.005 * r.standard_normal((m, m))
    Th0 = np.hstack([X0, R0])
    th = np.array([Th0 + 0.01 * r.standard_normal((m, n)) for _ in range(ncfg * nop)])
    th[0] = Th0
    cfg = np.repeat(np.arange(ncfg), nop)
    lib = Library(thetas=th, cfg=cfg, feat=r.uniform(-1, 1, (len(th), 2)), mult=r.uniform(0.2, 1, (len(th), 2)), base_cfg=0)
    ctx = base.Context(feeder="synthetic", m=m, X0=X0, R0=R0, vertices=th[:, :, :m], bank=lib, S=np.full(m, 0.7),
                       v_ref=1.0, a_d=0.1, sigma_n=1e-3)
    return ctx, r


def stream(ctx, T, seed=1, theta=None):
    """Synthetic linear plant y = theta phi + e with an instrument z (phi = z + correlated part)."""
    r = np.random.default_rng(seed)
    m, n = ctx.m, 2 * ctx.m
    theta = ctx.bank.thetas[1] if theta is None else theta
    obs = []
    for t in range(T):
        if t == 0:
            obs.append(base.Obs(t=0, v=np.ones(m), q=np.zeros(m), q_c=np.zeros(m), d=np.zeros(m), p=np.full(m, .3),
                                qmax=np.full(m, .3), y=None, phi=None, z=None, minute_of_day=0, day_of_year=0))
            continue
        z = r.standard_normal(n) * 0.05
        phi = z + 0.3 * r.standard_normal(n) * 0.02
        y = theta @ phi + 1e-4 * r.standard_normal(m)
        p = np.abs(0.3 + 0.05 * r.standard_normal(m))
        obs.append(base.Obs(t=t, v=1 + 0.01 * r.standard_normal(m), q=phi[:m], q_c=phi[:m], d=z[:m], p=p,
                            qmax=np.full(m, .3), y=y, phi=phi, z=z, minute_of_day=t % 1440, day_of_year=t // 1440))
    return obs


def recorded(ctx, T=120, seed=3):
    r = np.random.default_rng(seed)
    m, n = ctx.m, 2 * ctx.m
    return Recorded(kappa=0.05 * r.standard_normal((T, n)), resid=1e-4 * r.standard_normal((T, m)),
                    p=np.abs(0.3 + 0.05 * r.standard_normal((T, m))), v=1 + 0.01 * r.standard_normal((T, m)),
                    minute=np.arange(T) % 1440)


SMALL = {"N1": dict(K=4, k_w=3, C2=10, eta_c=0.05), "N3": dict(K=4, k_w=3, C2=10, eta_c=0.05),
         "N0": dict(C2=10), "N2": dict(C2=10), "B9": dict(K_GP=3, C_GP=10), "B10": dict(d_a=3),
         "B8": dict(L=30), "U2": {}}


def make(aid, ctx, seed=5, offline=True, **hp):
    h = dict(SMALL.get(aid, {}))
    h.update(hp)
    a = ARMS[aid](h, ctx, np.random.default_rng(seed))
    if offline and hasattr(a, "offline_init"):
        a.offline_init(recorded(ctx), np.random.default_rng(11), E_off=2, N_pass=1)
    return a


def priv_for(a, t):
    return base.privileged_view(a.access, label=t % 4, label_tick=t, regime=1, multipliers=np.array([.5, .5]),
                                X_true=np.eye(a.ctx.m) * 0.05)


# ----------------------------------------------------------------------------------------------- building blocks

def test_fiv_matches_batch_2sls():
    ctx, r = world()
    n = 6
    f = FIV(n, lam=0.99, refresh=5)
    Z, P, Y = r.standard_normal((40, n)), r.standard_normal((40, n)), r.standard_normal((40, 3))
    G_prev = np.eye(n)
    for t in range(1, 40):
        kap, nu = f.step(t, P[t], Z[t], Y[t])
        assert np.allclose(kap, G_prev @ Z[t]) and np.array_equal(nu, Y[t])
        if t % 5 == 0:
            w = 0.99 ** (t - np.arange(1, t + 1))
            Szz = (w[:, None, None] * np.einsum("ti,tj->tij", Z[1:t + 1], Z[1:t + 1])).sum(0)
            Spz = (w[:, None, None] * np.einsum("ti,tj->tij", P[1:t + 1], Z[1:t + 1])).sum(0)
            G_prev = Spz @ np.linalg.pinv(Szz)
            assert np.allclose(f.Gamma, G_prev, rtol=1e-9, atol=1e-12)


def test_prox_step_is_argmin():
    r = np.random.default_rng(0)
    th, k, nu, eta = r.standard_normal((3, 6)), r.standard_normal(6), r.standard_normal(3), 0.7
    ref = np.linalg.solve(np.outer(k, k) + np.eye(6) / eta, (np.outer(nu, k) + th / eta).T).T
    assert np.allclose(prox_step(th, k, nu, eta), ref, atol=1e-12)


def test_joint_implicit_vs_stacked_solve():
    r = np.random.default_rng(1)
    m, n, L = 2, 4, 3
    om, eta = r.uniform(.2, 1, L), r.uniform(.1, 2, L)
    Psib = r.standard_normal((L, m, n))
    kap, nu = r.standard_normal((7, n)), r.standard_normal((7, m))
    S, C = kap.T @ kap, nu.T @ kap
    Gm = joint_implicit(np.tensordot(om, Psib, 1), S, C, float((eta * om ** 2).sum()))
    new = Psib - (eta * om)[:, None, None] * Gm
    # brute force: residuals affine in x = vec(Psi_l); least squares
    def res(x):
        Ps = x.reshape(L, m, n)
        th = np.tensordot(om, Ps, 1)
        return np.r_[(kap @ th.T - nu).ravel(), *[((Ps[l] - Psib[l]) / np.sqrt(eta[l])).ravel() for l in range(L)]]
    x0 = np.zeros(L * m * n)
    b = res(x0)
    A = np.array([res(np.eye(L * m * n)[i]) - b for i in range(L * m * n)]).T
    x = np.linalg.lstsq(A, -b, rcond=None)[0]
    assert np.allclose(new.ravel(), x, atol=1e-10)


# ----------------------------------------------------------------------------------------------- recursive arms

@pytest.mark.parametrize("lam", [1.0, 0.99])
def test_b2_equals_weighted_batch_iv(lam):
    ctx, _ = world()
    a = make("B2", ctx, one_minus_lambda=1 - lam, p0_tilde=50.0, pmax_ratio=1e12)
    obs = stream(ctx, 60)
    for o in obs:
        a.step(o, base.Privileged())
    z1 = obs[1].z
    p0 = 50.0 / float(z1 @ z1)
    T = len(obs) - 1
    w = lam ** (T - np.arange(1, T + 1))
    Yz = lam ** T * a.Theta0 / p0 + sum(wi * np.outer(o.y, o.z) for wi, o in zip(w, obs[1:]))
    Pz = lam ** T * np.eye(6) / p0 + sum(wi * np.outer(o.phi, o.z) for wi, o in zip(w, obs[1:]))
    assert np.allclose(a.theta, Yz @ np.linalg.inv(Pz), rtol=1e-8, atol=1e-10)


def test_b3_rls_and_excitation_hand_case():
    ctx, _ = world()
    a = make("B3", ctx, one_minus_lambda=0.01, p0_tilde=20.0, W_pe=15, gamma_pe=0.5)
    obs = stream(ctx, 40)
    for o in obs:
        a.step(o, base.Privileged())
    lam, T = 0.99, len(obs) - 1
    p0 = 20.0 / float(obs[1].phi @ obs[1].phi)
    w = lam ** (T - np.arange(1, T + 1))
    Yp = lam ** T * a.Theta0 / p0 + sum(wi * np.outer(o.y, o.phi) for wi, o in zip(w, obs[1:]))
    Pp = lam ** T * np.eye(6) / p0 + sum(wi * np.outer(o.phi, o.phi) for wi, o in zip(w, obs[1:]))
    assert np.allclose(a.theta, Yp @ np.linalg.inv(Pp), rtol=1e-8, atol=1e-10)
    # hand case: Delta q confined to e_0 over the window -> lambda_min = 0 -> xi along a null direction, |xi| = a_x Qbar
    G = sum(np.outer(o.phi[:3], o.phi[:3]) for o in obs[-15:])
    wmin = np.linalg.eigvalsh(G)[0]
    thr = 0.5 * 15 * (0.1 * 0.3) ** 2
    assert (np.linalg.norm(a.excitation()) > 0) == (wmin < thr)
    a2 = make("B3", ctx, W_pe=15, gamma_pe=0.5, a_x=0.1)
    for t, o in enumerate(obs):
        if o.y is not None:
            ph = np.zeros(6); ph[0] = 0.01
            o = base.Obs(**{**o.__dict__, "phi": ph})
        a2.step(o, base.Privileged())
    xi = a2.excitation()
    assert np.isclose(np.linalg.norm(xi), 0.1 * 0.3) and abs(xi[0]) < 1e-12


def test_b4_filters_are_weighted_ls_and_mix_gradient():
    ctx, r = world()
    a = make("B4", ctx, offline=False, lambda_f=0.95, lambda_s=0.999, mu_a=0.0)
    kap, nu = 0.05 * r.standard_normal((50, 6)), 1e-3 * r.standard_normal((50, 3))
    a.ebar = 1.0
    for t in range(50):
        a._core(base.Obs(t=t, v=np.ones(3), q=0, q_c=0, d=0, p=np.full(3, .3), qmax=np.full(3, .3), y=0, phi=0, z=0,
                         minute_of_day=t, day_of_year=0), None, kap[t], nu[t])
    for lam, th in ((0.95, a.f.theta), (0.999, a.s.theta)):
        w = lam ** (49 - np.arange(50))
        p0 = 100.0
        A = lam ** 50 * np.eye(6) / p0 + (w[:, None, None] * np.einsum("ti,tj->tij", kap, kap)).sum(0)
        Bm = lam ** 50 * a.Theta0 / p0 + (w[:, None, None] * np.einsum("ti,tj->tij", nu, kap)).sum(0)
        assert np.allclose(th, Bm @ np.linalg.inv(A), rtol=1e-7, atol=1e-10)
    # mixing step = gradient of 1/2||e_c||^2 in a (central differences)
    sg = lambda x: 1 / (1 + np.exp(-x))
    k, v, x = kap[3], nu[3], 0.3
    L = lambda x: 0.5 * np.sum(((sg(x) * a.f.theta + (1 - sg(x)) * a.s.theta) @ k - v) ** 2)
    ec = (sg(x) * a.f.theta + (1 - sg(x)) * a.s.theta) @ k - v
    g = float(ec @ ((a.f.theta - a.s.theta) @ k)) * sg(x) * (1 - sg(x))
    assert np.isclose(g, (L(x + 1e-6) - L(x - 1e-6)) / 2e-6, rtol=1e-6)


# ----------------------------------------------------------------------------------------------- library arms

def test_b5_selects_true_entry_and_scale_and_scores_are_residual_energy():
    ctx, r = world()
    a = make("B5", ctx, T_id=1e12, h_sw=0.0)          # beta = 1: scores = plain window sums
    j, c = 7, 1.2
    ks, vs = [], []
    for t in range(1, 80):
        k = 0.05 * r.standard_normal(6)
        v = c * ctx.bank.thetas[j] @ k
        a._core(None, None, k, v)
        ks.append(k); vs.append(v)
    assert a.j == j and np.isclose(a.c, c)
    ch, s = a.scores()
    for i in (0, 3, j):
        direct = sum(np.sum((v - ch[i] * ctx.bank.thetas[i] @ k) ** 2) for k, v in zip(ks, vs))
        assert np.isclose(s[i], direct, rtol=1e-8, atol=1e-14)
    assert np.allclose(a.out, c * ctx.bank.X[j])


def test_b6_single_mode_kf_equals_batch_posterior():
    ctx, r = world()
    lib1 = Library(thetas=ctx.bank.thetas[:1], cfg=ctx.bank.cfg[:1], feat=ctx.bank.feat[:1], mult=ctx.bank.mult[:1])
    c1 = base.Context(**{**ctx.__dict__, "bank": lib1})
    a = make("B6", c1, q_c=0.0, P0=0.04, zeta=1.0)
    hs, vs = [], []
    for t in range(60):
        k = 0.05 * r.standard_normal(6)
        v = 0.9 * lib1.thetas[0] @ k + 1e-3 * r.standard_normal(3)
        a._core(None, None, k, v)
        hs.append(lib1.thetas[0] @ k); vs.append(v)
    R = np.array(a.log_se2)
    prec = 1 / 0.04 + sum(h @ h / s for h, s in zip(hs, R))
    mean = (1 / 0.04 + sum(h @ v / s for h, v, s in zip(hs, vs, R))) / prec
    assert np.isclose(a.c[0], mean, rtol=1e-10) and np.isclose(a.P[0], 1 / prec, rtol=1e-10)


def test_b6_mode_probability_concentrates_on_generating_mode():
    ctx, r = world()
    a = make("B6", ctx, p_s=1e-4, zeta=1.0, se2_0=1e-6)
    for t in range(200):
        k = 0.05 * r.standard_normal(6)
        a._core(None, None, k, ctx.bank.thetas[5] @ k + 1e-4 * r.standard_normal(3))
    assert int(np.argmax(a.mu)) == 5 and a.mu[5] > 0.9


def test_b7_uses_delivered_label_and_u1_uses_true_regime():
    ctx, _ = world()
    a = make("B7", ctx, scale=False)
    o = stream(ctx, 3)[2]
    a.step(o, base.privileged_view(a.access, label=2, label_tick=1))
    assert ctx.bank.cfg[a.e] == 2 and np.allclose(a.out, ctx.bank.X[a.e])
    b8 = make("B8", ctx, L=float("inf"), scale=False)
    b8.step(o, base.privileged_view(b8.access, label=None, label_tick=None))
    assert ctx.bank.cfg[b8.e] == ctx.bank.base_cfg
    u = make("U1", ctx)
    mult = ctx.bank.mult[10] + 1e-3
    u.step(o, base.privileged_view(u.access, regime=int(ctx.bank.cfg[10]), multipliers=mult))
    assert np.allclose(u.out, ctx.bank.X[10])


# ----------------------------------------------------------------------------------------------- B9 exact GP algebra

def test_b9_chunked_shared_precision_equals_dense_posterior():
    ctx, r = world()
    a = make("B9", ctx, offline=False, K_GP=3, C_GP=5, one_minus_lambda_gp=0.0, se2=1e-3, sf2_rel=0.1, ell_h=1.5)
    a.Z = r.standard_normal((3, 8)); a._set_kernel(); a.Lam = a.Lam0.copy()
    m, n, K = 3, 6, 3
    X, Y, = [], []
    a.psi = a.psi_of(a.kp.h)
    for t in range(30):
        psi = a.psi.copy()
        k, v = 0.05 * r.standard_normal(6), 1e-3 * r.standard_normal(3)
        X.append(np.kron(psi, k)); Y.append(v - a.Theta0 @ k)
        a._ingest(t, k, v, np.full(3, .3), np.ones(3), t)
    Phi, Y = np.array(X), np.array(Y)
    Kuu = a.kern(a.Z, a.Z) + 1e-8 * a.sf2 * np.eye(K)
    Sig0 = np.kron(Kuu, np.eye(n))                               # prior covariance of the inducing values
    for i in range(m):                                           # dense posterior per row, covariance form
        Sp = np.linalg.inv(np.linalg.inv(Sig0) + Phi.T @ Phi / 1e-3)
        mu_i = Sp @ Phi.T @ Y[:, i] / 1e-3
        assert np.allclose(a.mu[i], mu_i, rtol=1e-6, atol=1e-10)


# ----------------------------------------------------------------------------------------------- B10 adjoint

def test_b10_window_gradient_matches_finite_differences():
    r = np.random.default_rng(4)
    d, m, n, T = 3, 2, 4, 12
    Bt = 0.3 * r.standard_normal((d, 9, m, n))
    kap, nu0, hs = r.standard_normal((T, n)), r.standard_normal((T, m)), 0.5 * r.standard_normal((T, 8))
    a0, P0 = 0.1 * r.standard_normal(d), np.eye(d) * 0.7
    _, g = window_forward_backward(Bt, a0, P0, kap, nu0, hs, 0.97)
    for _ in range(25):
        idx = tuple(r.integers(s) for s in Bt.shape)
        E = np.zeros_like(Bt); E[idx] = 1e-6
        fd = (window_forward_backward(Bt + E, a0, P0, kap, nu0, hs, .97, False)[0]
              - window_forward_backward(Bt - E, a0, P0, kap, nu0, hs, .97, False)[0]) / 2e-6
        assert np.isclose(g[idx], fd, rtol=1e-5, atol=1e-8)


# ----------------------------------------------------------------------------------------------- NL arms

def _drive(a, kap, nu, t0=1):
    for i, (k, v) in enumerate(zip(kap, nu)):
        a._ingest(t0 + i, k, v, np.full(a.m, .3), np.ones(a.m), t0 + i)


def _brute(objective_res, x_dim):
    b = objective_res(np.zeros(x_dim))
    A = np.array([objective_res(np.eye(x_dim)[i]) - b for i in range(x_dim)]).T
    return np.linalg.lstsq(A, -b, rcond=None)[0]


def test_nl_level1_is_proximal_argmin():
    ctx, r = world()
    a = make("N0", ctx, offline=False, eta1_tilde=0.8, one_minus_beta1=0.05)
    a.ebar = 0.01
    a.U[0] = 0.01 * r.standard_normal(a.U[0].shape); a.F = 0.01 * r.standard_normal(a.F.shape)
    k, v = 0.05 * r.standard_normal(6), 1e-3 * r.standard_normal(3)
    pi, Fb, eta = a.Theta0 + a.U[0], 0.95 * a.F, 0.8 / 0.01
    a._ingest(1, k, v, np.full(3, .3), np.ones(3), 1)
    ref = np.linalg.solve(np.outer(k, k) + np.eye(6) / eta, (np.outer(v - pi @ k, k) + Fb / eta).T).T
    assert np.allclose(a.F, ref, atol=1e-12)


@pytest.mark.parametrize("aid", ["N0", "N1"])
def test_nl_fit_write_is_joint_argmin(aid):
    ctx, r = world()
    a = make(aid, ctx, offline=False, one_minus_beta2=0.01, eta2_tilde=2.0)
    a.ebar = 0.01
    if a.keyed:
        a.keys = r.standard_normal(a.keys.shape); a._select(a.kp.h)
    a.U = 0.01 * r.standard_normal(a.U.shape)
    if a.keyed:
        a.Mc = np.tensordot(a.wfull, a.U, 1)
    kap, nu = 0.05 * r.standard_normal((9, 6)), 1e-3 * r.standard_normal((9, 3))
    _drive(a, kap, nu)                                          # ticks 1..9 of chunk 0 (C2 = 10)
    idx, w = a.weights()
    U0, eta2 = a.U.copy(), 2.0 / (10 * 0.01)
    a._boundary(10)
    Ub = 0.99 * U0[idx]
    def res(x):
        Uk = x.reshape(len(idx), 3, 6)
        th = a.Theta0 + np.tensordot(w, Uk, 1)
        return np.r_[(kap @ th.T - nu).ravel(), ((Uk - Ub) / np.sqrt(eta2)).ravel()]
    x = _brute(res, len(idx) * 18)
    assert np.allclose(a.U[idx].ravel(), x, atol=1e-10)


def _meta_loss(Theta0, pi, kap, nu, b1, etas):
    F, L = np.zeros_like(pi), 0.0
    for k, v, eta1 in zip(kap, nu, etas):
        e = (pi + F) @ k - v
        L += 0.5 * e @ e
        etap = eta1 / (1 + eta1 * k @ k)
        Fb = b1 * F
        F = Fb - etap * np.outer((pi + Fb) @ k - v, k)
    return L


@pytest.mark.parametrize("aid", ["N2", "N3"])
def test_nl_meta_gradient_and_meta_write(aid):
    ctx, r = world()
    a = make(aid, ctx, offline=False, eta1_tilde=0.5, one_minus_beta1=0.05, one_minus_beta2=0.01, eta2_tilde=2.0)
    a.ebar = 0.01
    if a.keyed:
        a.keys = r.standard_normal(a.keys.shape); a._select(a.kp.h)
    a.U = 0.01 * r.standard_normal(a.U.shape)
    if a.keyed:
        a.Mc = np.tensordot(a.wfull, a.U, 1)
    kap, nu = 0.05 * r.standard_normal((9, 6)), 1e-3 * r.standard_normal((9, 3))
    _drive(a, kap, nu)
    etas = [0.5 / 0.01] * 9
    pi0 = a.Theta0 + a.M()
    # (1) E = dL_meta/dpi, central differences
    for _ in range(10):
        i, j = r.integers(3), r.integers(6)
        Ep = np.zeros_like(pi0); Ep[i, j] = 1e-6
        fd = (_meta_loss(a.Theta0, pi0 + Ep, kap, nu, .95, etas) - _meta_loss(a.Theta0, pi0 - Ep, kap, nu, .95, etas)) / 2e-6
        assert np.isclose(a.E[i, j], fd, rtol=1e-6, atol=1e-12)
    # (2) implicit meta-step = argmin L_meta(Theta0 + sum w U) + sum 1/(2 eta2)||U - beta2 U_old||^2
    idx, w = a.weights()
    U0, eta2 = a.U.copy(), 2.0 / (10 * 0.01)
    a._boundary(10)
    Ub = 0.99 * U0[idx]
    others = 0.0                                                # unselected slots have weight 0 in this chunk
    def res(x):
        Uk = x.reshape(len(idx), 3, 6)
        pi = a.Theta0 + others + np.tensordot(w, Uk, 1)
        F, out = np.zeros_like(pi), []
        for k, v, eta1 in zip(kap, nu, etas):
            out.append((pi + F) @ k - v)
            etap = eta1 / (1 + eta1 * k @ k)
            Fb = 0.95 * F
            F = Fb - etap * np.outer((pi + Fb) @ k - v, k)
        return np.r_[np.ravel(out), ((Uk - Ub) / np.sqrt(eta2)).ravel()]
    x = _brute(res, len(idx) * 18)
    assert np.allclose(a.U[idx].ravel(), x, atol=1e-10)
    assert np.all(a.F == 0) and np.array_equal(a.A, np.eye(6))          # scheduled reset


# ----------------------------------------------------------------------------------------------- contract

A6_ARMS = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3", "U1"]


@pytest.mark.parametrize("aid", A6_ARMS)
def test_checkpoint_round_trip_bit_identical(aid):
    ctx, _ = world()
    obs = stream(ctx, 90)
    a = make(aid, ctx)
    for o in obs[:50]:
        a.step(o, priv_for(a, o.t))
    st = copy.deepcopy(a.state_dict())
    b = make(aid, ctx, seed=999)
    b.load_state_dict(st)
    for o in obs[50:]:
        xa, xb = a.step(o, priv_for(a, o.t)), b.step(o, priv_for(b, o.t))
        base.check_output(xa, ctx.m)
        assert np.array_equal(xa, xb)


@pytest.mark.parametrize("aid", [x for x in A6_ARMS if x not in ("B7", "B8", "U1")])
def test_label_free_arms_never_touch_privileged_fields(aid):
    ctx, _ = world()
    a, b = make(aid, ctx), make(aid, ctx)
    assert a.access == base.Access.NONE
    for o in stream(ctx, 40):
        xa = a.step(o, base.Privileged())                      # every field Hidden: any use raises
        xb = b.step(o, base.privileged_view(base.Access.NONE, label=3, regime=2, X_true=np.eye(3)))
        assert np.array_equal(xa, xb)


@pytest.mark.parametrize("aid", ["B7", "B8"])
def test_labelled_banks_see_only_the_label(aid):
    ctx, _ = world()
    a = make(aid, ctx)
    for o in stream(ctx, 20):
        a.step(o, base.privileged_view(a.access, label=1, label_tick=o.t, regime=2, multipliers=np.ones(2), X_true=np.eye(3)))
    assert base.Access.TRUTH not in a.access and base.Access.ORACLE_REGIME not in a.access


@pytest.mark.parametrize("aid", A6_ARMS)
def test_declared_floats_equal_counted(aid):
    ctx, _ = world()
    a = make(aid, ctx)
    assert a.budget().persistent_floats == a.counted_floats()


def test_declared_floats_equal_counted_at_frozen_case33bw_knobs():
    ctx, _ = world(m=6, ncfg=10, nop=11)                         # N_b = 110 synthetic entries
    kn = B.KNOBS["case33bw"]
    hp = {"N1": dict(K=kn["K"], k_w=kn["k_w"][15]), "N3": dict(K=kn["K"], k_w=kn["k_w"][15]),
          "B9": dict(K_GP=kn["K_GP"], C_GP=kn["C_GP"]), "B10": dict(d_a=kn["d_a"])}
    for aid in A6_ARMS:
        a = ARMS[aid]({**SMALL.get(aid, {}), **hp.get(aid, {}), "C2": 15}, ctx, np.random.default_rng(0))
        assert a.budget().persistent_floats == a.counted_floats(), aid
        tab = {row[0]: row[1] for row in B.table("case33bw")}
        if aid != "B8":
            assert a.budget().persistent_floats == tab[aid], aid


@pytest.mark.parametrize("aid", ["B2", "B3", "B4", "B6", "B9", "B10", "N0", "N1", "N2", "N3"])
def test_declared_writes_equal_counted(aid):
    ctx, _ = world()
    a = make(aid, ctx, C_GP=10, eta_c=0.05, se2=1e-6, ell_h=10.0)   # B9: no kernel weight so small that float64 absorbs the write
    obs = stream(ctx, 121)
    for o in obs[:61]:
        a.step(o, priv_for(a, o.t))
    keys = a.all_learned_keys()
    cnt, prev = 0, copy.deepcopy(a.state_dict())
    for o in obs[61:121]:
        a.step(o, priv_for(a, o.t))
        cur = a.state_dict()
        for k in keys:
            cnt += int(np.sum(np.asarray(cur[k]) != np.asarray(prev[k])))
        prev = copy.deepcopy(cur)
    assert cnt == int(a.budget().writes_per_hour)


def test_trial_rule_and_tuned_dims():
    assert [B.trials(d) for d in (1, 2, 3, 4, 5, 8)] == [32, 32, 32, 32, 64, 64]
    for aid, cls in ARMS.items():
        if aid in ("B0", "U1", "U2"):
            continue
        assert len(cls.hyperparameter_space()) == B.TUNED_DIMS[aid], aid
    assert set(LEARNING_ARMS) <= set(ARMS)


def test_methods_config_equals_code():
    import pathlib
    import yaml
    cfg = yaml.safe_load(pathlib.Path(__file__).resolve().parents[1].joinpath("configs/methods/arms.yaml").read_text())
    assert cfg["feeders"] == B.KNOBS
    for aid, cls in ARMS.items():
        row = cfg["arms"][aid]
        assert row["ranges"] == {k: list(v) for k, v in cls.hyperparameter_space().items()}, aid
        assert row["trials"] == B.trials(B.TUNED_DIMS[aid]) and row["tuned_dims"] == B.TUNED_DIMS[aid]


def test_oe_passes_repeat_the_same_days_and_bootstrap_recorded_residuals():
    from cvvbench.estimators.common import oe_passes
    ctx, _ = world()
    rec = recorded(ctx, T=300)
    days = list(oe_passes(ctx.bank, rec, 3, 42, 2))
    assert len(days) == 6
    for d0, d1 in zip(days[:3], days[3:]):
        assert np.array_equal(d0[1], d1[1]) and np.array_equal(d0[5], d1[5])
    kap, nu, *_, ent = days[0]
    e = nu - np.einsum("tij,tj->ti", ctx.bank.thetas[ent], kap)
    assert all(any(np.allclose(e[s], rec.resid[b]) for b in range(len(rec.resid))) for s in (0, 77, 299))
    seg = np.flatnonzero(np.diff(ent) != 0) + 1
    lengths = np.diff(np.r_[0, seg, len(ent)])
    assert np.all(lengths[:-1] >= 120) and np.all(lengths[:-1] <= 360 * 2)   # adjacent equal draws may merge


# ----------------------------------------------------------------------------------------------- D-020 items 8, 9, 11

OFFLINE_ARMS = ["B4", "B9", "B10", "N0", "N1", "N2", "N3"]


@pytest.mark.parametrize("aid", ["B4", "B9"])
def test_exact_accumulators_use_one_pass(aid):
    """D-020 item 8: B4's pooled LS and B9's posterior precision see each OE day once, whatever N_pass says."""
    ctx, _ = world()
    rec = recorded(ctx)
    a, b = make(aid, ctx, offline=False), make(aid, ctx, offline=False)
    a.offline_init(rec, np.random.default_rng(11), E_off=3, N_pass=1)
    b.offline_init(rec, np.random.default_rng(11), E_off=3, N_pass=3)
    sa, sb = a.state_dict(), b.state_dict()
    for k in sa:
        np.testing.assert_array_equal(np.asarray(sa[k]), np.asarray(sb[k]))


def test_iterative_arm_uses_n_pass():
    ctx, _ = world()
    rec = recorded(ctx)
    a, b = make("N0", ctx, offline=False), make("N0", ctx, offline=False)
    a.offline_init(rec, np.random.default_rng(11), E_off=2, N_pass=1)
    b.offline_init(rec, np.random.default_rng(11), E_off=2, N_pass=3)
    assert not np.array_equal(a.U, b.U)


def test_b3_uniform_scaling_and_cap():
    """D-020 item 9: |xi_i| <= a_d Q_max,i by uniform scaling (direction kept), counted; a_x <= a_d."""
    B3 = ARMS["B3"]
    xi = np.array([0.03, -0.01, 0.002])
    cap = np.array([0.01, 0.05, 0.05])
    s, scaled = B3.scale_to_box(xi, cap)
    assert scaled and np.isclose(np.max(np.abs(s) / cap), 1.0)
    np.testing.assert_allclose(s / np.linalg.norm(s), xi / np.linalg.norm(xi), rtol=0, atol=1e-15)
    s2, sc2 = B3.scale_to_box(0.5 * s, cap)
    assert not sc2 and np.array_equal(s2, 0.5 * s)
    ctx, _ = world()
    assert make("B3", ctx, a_x=0.5).ax == ctx.a_d                   # hard cap
    # in-loop: unequal Q_max forces scaling; the count is logged and is not counted as estimator memory
    a = make("B3", ctx, W_pe=15, gamma_pe=0.5, a_x=0.1)
    qm = np.array([0.3, 0.003, 0.003])
    n0 = a.n_state_floats()
    for o in stream(ctx, 40):
        if o.y is not None:
            ph = np.zeros(6); ph[0] = 0.01
            o = base.Obs(**{**o.__dict__, "phi": ph, "qmax": qm})
        a.step(o, base.Privileged())
        assert np.all(np.abs(a.excitation()) <= ctx.a_d * qm * (1 + 1e-12))
    assert a.n_scaled > 0 and a.state_dict()["_log_n_scaled"] == a.n_scaled and a.n_state_floats() == n0


@pytest.mark.parametrize("aid", OFFLINE_ARMS)
def test_offline_state_required(aid):
    """D-020 item 11 / I-055: an arm with an offline phase refuses to start without a valid offline state."""
    from cvvbench.estimators.arm import OfflineStateError
    ctx, _ = world()
    a = make(aid, ctx, offline=False)
    with pytest.raises(OfflineStateError):
        a.require_offline()
    rec = recorded(ctx)
    a.offline_init(rec, np.random.default_rng(11), E_off=2, N_pass=1)
    a.require_offline()
    a.require_offline(a.offline_sig)
    with pytest.raises(OfflineStateError):
        a.require_offline("0" * 64)
    b = make(aid, ctx, offline=False)
    b.offline_init(recorded(ctx, seed=4), np.random.default_rng(11), E_off=2, N_pass=1)
    assert b.offline_sig != a.offline_sig                        # a different recording gives a different hash


def test_online_arms_need_no_offline_state():
    ctx, _ = world()
    for aid in ["B2", "B3", "B5", "B6", "U1"]:
        make(aid, ctx).require_offline()


# ----------------------------------------------------------------------------------------------- D-022 item 3

def _rec_days(ctx, R, T=120):
    days = []
    for r in range(R):
        g = np.random.default_rng(100 + r)
        n = 2 * ctx.m
        Z = 0.05 * g.standard_normal((T, n))
        Ph = Z + 0.01 * g.standard_normal((T, n))
        days.append(Recorded(kappa=0.05 * g.standard_normal((T, n)), resid=1e-4 * g.standard_normal((T, ctx.m)),
                             p=np.abs(0.3 + 0.05 * g.standard_normal((T, ctx.m))),
                             v=1 + 0.01 * g.standard_normal((T, ctx.m)), minute=np.arange(T) % 1440,
                             S_phiz=Ph.T @ Z, S_zz=Z.T @ Z))
    return days


def test_oe_day_e_uses_recorded_day_e_mod_R():
    from cvvbench.estimators.common import oe_days
    ctx, _ = world()
    R, E = 36, 80
    days = _rec_days(ctx, R)
    for e, (kap, nu, p, v, minute, ent) in enumerate(oe_days(ctx.bank, days, E, np.random.default_rng(0))):
        d = days[e % R]
        assert kap is d.kappa and p is d.p and v is d.v and minute is d.minute
        res = nu - np.einsum("tij,tj->ti", ctx.bank.thetas[ent], d.kappa)     # bootstrap rows of THAT day only
        dist = lambda D: np.abs(D.resid[None] - res[:, None]).max(2).min(1)    # noqa: E731
        assert dist(d).max() < 1e-15
        assert dist(days[(e + 1) % R]).max() > 1e-6                            # another day's residuals do not fit
    assert e == E - 1


def test_single_recorded_equals_one_day_list():
    from cvvbench.estimators.common import oe_days
    ctx, _ = world()
    d = _rec_days(ctx, 1)[0]
    a = list(oe_days(ctx.bank, d, 5, np.random.default_rng(3)))
    b = list(oe_days(ctx.bank, [d], 5, np.random.default_rng(3)))
    for x, y in zip(a, b):
        for u, w in zip(x, y):
            np.testing.assert_array_equal(u, w)


def test_pooled_gamma0_pools_sums():
    from cvvbench.estimators.common import pooled_gamma0
    ctx, _ = world()
    days = _rec_days(ctx, 4)
    Sp = sum(d.S_phiz for d in days); Sz = sum(d.S_zz for d in days)
    np.testing.assert_allclose(pooled_gamma0(days), Sp @ np.linalg.inv(Sz), rtol=1e-9, atol=1e-12)
    per_day = np.mean([d.S_phiz @ np.linalg.inv(d.S_zz) for d in days], axis=0)
    assert not np.allclose(pooled_gamma0(days), per_day, rtol=1e-6, atol=0)     # pooled, not averaged
    G = np.random.default_rng(1).standard_normal((6, 6))                        # exact case: S_phiz = G S_zz
    ex = [Recorded(**{**d.__dict__, "S_phiz": G @ d.S_zz}) for d in days]
    np.testing.assert_allclose(pooled_gamma0(ex), G, rtol=1e-8, atol=1e-10)
    with pytest.raises(ValueError):
        pooled_gamma0([Recorded(**{**days[0].__dict__, "S_zz": None})])


@pytest.mark.parametrize("aid", OFFLINE_ARMS)
def test_offline_signature_covers_every_recorded_day(aid):
    ctx, _ = world()
    days = _rec_days(ctx, 36)
    a = make(aid, ctx, offline=False)
    a.offline_init(days, np.random.default_rng(11), E_off=2, N_pass=1)
    sig = a.offline_sig
    last = days[-1]
    changed = days[:-1] + [Recorded(**{**last.__dict__, "resid": last.resid + 1e-12})]
    full = a.offline_signature(days, E_off=2, N_pass=1)
    assert a.offline_signature(changed, E_off=2, N_pass=1) != full          # a change in day 36 alone is seen
    assert a.offline_signature(days[:-1], E_off=2, N_pass=1) != full        # a missing day is seen
    a.require_offline(sig)
    with pytest.raises(Exception):
        a.require_offline(a.offline_signature(changed, E_off=2, N_pass=1))


def test_rec_streams_differ_from_tuning_day0(monkeypatch):
    """D-022 item 3: the REC recording streams are disjoint from TP-n day 0 (and from the timing draw)."""
    from cvvbench.data import seeds
    if "REC" not in seeds.CELL_ID:
        pytest.skip("REC cell key not yet in seeds.CELL_ID (A8)")
    monkeypatch.setattr(seeds, "root", lambda draw: 12345)                     # fixed test entropy, no prereg read
    for feeder, tp in (("case33bw", "TP-1"), ("mvrural_x2", "TP-2")):
        assert not np.array_equal(seeds.schedule_rng(feeder, "REC", 1000).random(64),
                                  seeds.schedule_rng(feeder, tp, 1000).random(64))
        for s in seeds.STREAM:
            if s == "schedule":
                continue
            rec = seeds.stream_rng(feeder, "REC", 1000, 0, s, 0).random(64)
            for cell, draw in ((tp, 1000), (tp, 1001), (tp, 1002), ("33-i", 0), ("33-i", seeds.TIMING_DRAW)):
                assert not np.array_equal(rec, seeds.stream_rng(feeder, cell, draw, 0, s, 0).random(64))
