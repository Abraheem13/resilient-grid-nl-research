"""Contraction certificate of the local loop (docs/COMMLOSS_DESIGN.md §9, docs/COMMLOSS_STABILITY.md)."""
import itertools
import json

import numpy as np
import pytest

from cvvbench.commloss import certificate as C

G = C.GAMMA
M6 = 6


def _x_set(seed, n, spread=0.15):
    """Positive, nearly symmetric 6x6 'sensitivities' of the size seen on case33bw (p.u. per MVAr), not symmetric."""
    r = np.random.default_rng(seed)
    A = r.uniform(0.2, 1.0, (M6, M6))
    base = 0.02 * (A @ A.T) / M6 + 0.02 * np.diag(r.uniform(0.5, 1.5, M6))
    return np.abs(base[None] * (1.0 + spread * r.standard_normal((n, M6, M6))))


def _brute(K, X, g, T=None):
    T = np.eye(M6) if T is None else T
    Ti = np.linalg.inv(T)
    out = np.zeros((len(X), 2 ** M6))
    for s, Xs in enumerate(X):
        for d in itertools.product([0.0, 1.0], repeat=M6):
            p = sum(int(dj) << j for j, dj in enumerate(d))
            Mx = (1 - g) * np.eye(M6) - g * np.diag(d) @ np.diag(K) @ Xs
            out[s, p] = np.linalg.norm(T @ Mx @ Ti, 2)
    return out


def test_gamma_is_the_design_value():
    assert G == 0.35
    assert C.patterns(3).tolist() == [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1],
                                      [1, 1, 1]]


@pytest.mark.parametrize("mode", ["euclid", "diag", "full"])
def test_rate_matches_brute_force(mode):
    r = np.random.default_rng(1)
    X = _x_set(1, 7)
    K = r.uniform(2.0, 40.0, M6)
    kw, T = {}, None
    if mode == "diag":
        w = r.uniform(0.5, 2.0, M6); kw, T = {"W": w}, np.diag(w)
    elif mode == "full":
        T = np.eye(M6) + 0.2 * r.standard_normal((M6, M6)); kw = {"T": T}
    ref = _brute(K, X, G, T)
    out = C.rate(K, X, G, per_sample=True, **kw)
    assert out["rate"] == pytest.approx(ref.max(), abs=1e-12)
    np.testing.assert_allclose(out["per_pattern"], ref.max(0), atol=1e-12)
    np.testing.assert_allclose(out["per_sample"], ref.max(1), atol=1e-12)
    s, p = out["argmax"]
    assert ref[s, p] == pytest.approx(ref.max(), abs=1e-12)
    assert out["per_pattern_argmax"].tolist() == ref.argmax(0).tolist()
    np.testing.assert_array_equal(out["argmax_D"], C.patterns(M6)[p])
    assert out["per_pattern"][0] == pytest.approx(1 - G, abs=1e-13)        # every slope off: exactly 1 - gamma
    if mode == "diag":
        assert C.weighted_rate(K, X, kw["W"], G)["rate"] == out["rate"]


def test_rate_threads_and_chunks_agree():
    X = _x_set(2, 2500)
    K = np.full(M6, 12.0)
    a = C.rate(K, X, G, workers=1)
    b = C.rate(K, X, G, workers=4)
    assert a["rate"] == b["rate"] and a["argmax"] == b["argmax"]
    np.testing.assert_array_equal(a["per_pattern"], b["per_pattern"])


def test_convexity_interior_never_exceeds_corners():
    """Random D in [0,1]^6 and random convex combinations of the samples stay below the corner maximum."""
    r = np.random.default_rng(3)
    X = _x_set(3, 12)
    K = r.uniform(5.0, 60.0, M6)
    w = r.uniform(0.5, 2.0, M6)
    for kw, T in (({}, np.eye(M6)), ({"W": w}, np.diag(w))):
        top = C.rate(K, X, G, **kw)["rate"]
        Ti = np.linalg.inv(T)
        lam = r.dirichlet(np.full(len(X), 0.3), size=4000)
        Xc = np.einsum("ks,sij->kij", lam, X)
        D = r.uniform(0.0, 1.0, (4000, M6))
        D[:400] = np.round(D[:400])                                         # some exact corners of D
        Mx = (1 - G) * np.eye(M6) - G * (D * K)[:, :, None] * Xc
        nrm = np.linalg.norm(T @ Mx @ Ti, 2, axis=(1, 2))
        assert nrm.max() <= top + 1e-12


def test_switched_linear_loop_contracts_at_the_certified_rate():
    r = np.random.default_rng(4)
    X = _x_set(4, 20)
    K = r.uniform(5.0, 45.0, M6)
    sw = C.search_weight(K, X, G)
    for W in (np.ones(M6), sw["W"]):
        rho = C.rate(K, X, G, W=W)["rate"]
        assert rho < 1.0
        P = C.patterns(M6)
        for trial in range(20):
            dq = r.standard_normal(M6)
            n0 = np.linalg.norm(W * dq)
            for t in range(1, 80):
                d = P[r.integers(64)] if trial % 2 else r.uniform(0, 1, M6)
                Xt = X[r.integers(len(X))] if trial % 3 else r.dirichlet(np.ones(len(X))) @ X.reshape(len(X), -1)
                Xt = np.reshape(Xt, (M6, M6))
                dq = (1 - G) * dq - G * d * K * (Xt @ dq)
                assert np.linalg.norm(W * dq) <= rho ** t * n0 * (1 + 1e-9)


def test_nonlinear_loop_with_clip_dead_band_and_blend_contracts():
    """The actual rule: clip, dead band, age-dependent blend of two gains, switching grid, and (every other minute)
    the clip of the state to the current limit; two trajectories under the same inputs."""
    r = np.random.default_rng(5)
    X = _x_set(5, 15)
    k1, k2 = r.uniform(5.0, 40.0, M6), r.uniform(5.0, 40.0, M6)
    K = np.maximum(k1, k2)
    rho = C.rate(K, X, G)["rate"]
    assert rho < 1.0
    qbar = np.full(M6, 0.3146)
    qa, qb = r.uniform(-1, 1, M6) * qbar, r.uniform(-1, 1, M6) * qbar
    n0 = np.linalg.norm(qa - qb)
    for t in range(1, 70):
        Xt, c = X[r.integers(len(X))], 1.0 + 0.03 * r.standard_normal(M6)   # v = c + X q (same grid for both)
        w, q0, v0 = r.uniform(0, 1, M6), r.uniform(-1, 1, M6) * qbar, 1.0 + 0.02 * r.standard_normal(M6)
        db, qmax = r.uniform(0, 0.02, M6), qbar * r.uniform(0.2, 1.0, M6)

        def step(q):
            if t % 2:                                                       # the simulator's extra clip of the state
                q = np.clip(q, -qmax, qmax)
            v = c + Xt @ q
            dz = np.sign(v - 1.0) * np.maximum(np.abs(v - 1.0) - db, 0.0)
            target = w * (q0 - k1 * (v - v0)) + (1 - w) * (-k2 * dz)
            return q + G * (np.clip(target, -qmax, qmax) - q)
        qa, qb = step(qa), step(qb)
        assert np.linalg.norm(qa - qb) <= rho ** t * n0 * (1 + 1e-9)


def test_tight_bound_and_destabilising_gain_just_above_it():
    """One symmetric positive definite X: in the X^(1/2) norm the certificate is exact, K_crit = (2/gamma - 1) /
    lambda_max(X); 1 % above it the linear loop (no clipping active) diverges, 1 % below it converges."""
    r = np.random.default_rng(6)
    A = r.uniform(0.1, 1.0, (M6, M6))
    X1 = 0.03 * (A @ A.T) / M6 + 0.01 * np.eye(M6)
    lam, U = np.linalg.eigh(X1)
    k_crit = (2.0 / G - 1.0) / lam[-1]
    T = C.matrix_weight(X1)
    s1 = C.max_uniform_scale(np.ones(M6), X1[None], G, target_rate=1.0, T=T)
    assert s1 == pytest.approx(k_crit, rel=1e-6)
    assert C.necessary_scale(np.ones(M6), X1[None], G, 1.0) == pytest.approx(k_crit, rel=1e-12)
    for tg in (0.9, 0.98):                                                 # exact for every target
        st = C.max_uniform_scale(np.ones(M6), X1[None], G, target_rate=tg, T=T)
        assert st == pytest.approx(((1 + tg) / G - 1) / lam[-1], rel=1e-6)
    assert C.max_uniform_scale(np.ones(M6), X1[None], G, 1.0) <= s1 * (1 + 1e-9)   # Euclid: never above the tight one

    def run(k, n=400):
        q = U[:, -1].copy()
        for _ in range(n):
            q = q + G * (np.clip(-k * (X1 @ q), -1e12, 1e12) - q)
        return np.linalg.norm(q)
    assert run(1.01 * k_crit) > 100.0                                      # growth 1 + 0.01 (2 - gamma) per minute
    assert run(0.99 * k_crit) < 1e-2
    for kw in ({}, {"T": T}):                                              # and no norm certifies the unstable gain
        assert C.rate(np.full(M6, 1.01 * k_crit), X1[None], G, **kw)["rate"] > 1.0
    assert C.rate(np.full(M6, 0.99 * k_crit), X1[None], G, T=T)["rate"] < 1.0


def test_scalar_case_closed_form():
    X = 0.05 * np.eye(M6)[None]
    assert C.max_uniform_scale(np.ones(M6), X, G, 0.98) == pytest.approx(((1.98 / G) - 1) / 0.05, rel=1e-6)
    assert C.rate(np.full(M6, 10.0), X, G)["rate"] == pytest.approx(max(1 - G, abs(1 - G - G * 0.5)), abs=1e-13)
    assert C.max_uniform_scale(np.ones(M6), np.zeros((1, M6, M6)), G) == float("inf")
    with pytest.raises(ValueError):
        C.max_uniform_scale(np.ones(M6), X, G, target_rate=1 - G)


@pytest.mark.parametrize("shape", ["uniform", "inverse_diag"])
def test_cap_hits_the_target(shape):
    X = _x_set(7, 60)
    for tg in (0.9, 0.98):
        Kc = C.cap(X, G, tg, shape)
        assert Kc.shape == (M6,) and np.all(Kc > 0)
        rho = C.rate(Kc, X, G)["rate"]
        assert tg - 1e-5 <= rho <= tg + 1e-12
        assert C.rate(1.001 * Kc, X, G)["rate"] > tg
    if shape == "uniform":
        assert np.ptp(Kc) == 0.0
    else:
        d = np.einsum("nii->i", X) / len(X)
        np.testing.assert_allclose(Kc * d, (Kc * d)[0], rtol=1e-12)        # same own-bus loop gain
    delta = 1e-3                                                          # with a covering margin
    Km = C.cap(X, G, 0.98, shape, delta=delta)
    tot = C.rate_with_margin(C.rate(Km, X, G)["rate"], Km, G, delta)
    assert 0.98 - 1e-5 <= tot <= 0.98 + 1e-12 and np.all(Km < Kc)


def test_cap_bisection_equals_plain_bisection():
    X = _x_set(8, 30)
    ks = np.array([1.0, 0.5, 2.0, 1.5, 0.7, 1.2])
    lo, hi = 0.0, 1e4
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if C.rate(mid * ks, X, G)["rate"] <= 0.98 else (lo, mid)
    assert C.max_uniform_scale(ks, X, G, 0.98) == pytest.approx(lo, rel=1e-6)
    np.testing.assert_allclose(C.cap(X, G, 0.98, ks), lo * ks, rtol=1e-6)


def test_weighted_never_worse_than_unweighted():
    r = np.random.default_rng(9)
    X = _x_set(9, 24)
    gains = []
    for K in (np.full(M6, 15.0), r.uniform(2.0, 40.0, M6), np.array([80.0, 3.0, 40.0, 2.0, 10.0, 60.0]),
              np.array([0.0, 30.0, 30.0, 0.0, 5.0, 5.0])):
        un = C.rate(K, X, G)["rate"]
        sw = C.search_weight(K, X, G, rounds=2, maxiter=150)
        assert sw["rate_unweighted"] == un
        assert sw["rate"] <= un + 1e-15
        assert sw["rate"] == pytest.approx(C.weighted_rate(K, X, sw["W"], G)["rate"], abs=1e-12)   # W reproduces it
        assert np.all(sw["W"] > 0) and np.exp(np.log(sw["W"]).mean()) == pytest.approx(1.0)
        gains.append(un - sw["rate"])
    assert gains[2] > 1e-3                                                 # unequal slopes: the weight does help


def test_cap_diag_not_below_euclid():
    X = _x_set(10, 40)
    Ke = C.cap(X, G, 0.98, "inverse_diag")
    Kd, info = C.cap(X, G, 0.98, "inverse_diag", norm="diag", return_info=True)
    assert np.all(Kd >= Ke * (1 - 1e-9))
    assert C.rate(Kd, X, G, W=info["W"])["rate"] <= 0.98 + 1e-12
    assert info["rate"] == pytest.approx(0.98, abs=1e-5)


def test_covering_margin_and_rate_with_margin():
    r = np.random.default_rng(11)
    A = _x_set(11, 50)
    H = A[r.integers(50, size=20)] + 2e-3 * r.standard_normal((20, M6, M6))
    ref = np.array([[np.linalg.norm(h - a, 2) for a in A] for h in H]).min(1)
    d, per = C.covering_margin(A, H, k=len(A), return_all=True)
    np.testing.assert_allclose(per, ref, atol=1e-13)
    assert d == pytest.approx(ref.max(), abs=1e-13)
    assert C.covering_margin(A, H, k=4) >= d - 1e-13                       # fewer candidates: an upper bound
    assert C.covering_margin(A, H, k=16, mode="hull") <= C.covering_margin(A, H, k=16) + 1e-13
    assert C.covering_margin(A, A[::3], k=8) == pytest.approx(0.0, abs=1e-9)
    mid = 0.5 * (A[:10] + A[10:20])                                        # inside the hull, away from the samples
    assert C.covering_margin(A, mid, k=len(A), mode="hull") < 1e-4 < C.covering_margin(A, mid, k=len(A))
    w = r.uniform(0.5, 2.0, M6)                                            # weighted norm
    refw = np.array([[np.linalg.norm(np.diag(w) @ (h - a) @ np.diag(1 / w), 2) for a in A] for h in H]).min(1).max()
    assert C.covering_margin(A, H, k=len(A), W=w) == pytest.approx(refw, abs=1e-13)
    # the margin really bounds the rate of unsampled matrices within delta of a sample
    K = r.uniform(5.0, 30.0, M6)
    base = C.rate(K, A, G)["rate"]
    assert C.rate(K, H, G)["rate"] <= C.rate_with_margin(base, K, G, d) + 1e-12
    assert C.rate_with_margin(base, K, G, d) == pytest.approx(base + G * K.max() * d)
    T = np.eye(M6) + 0.2 * r.standard_normal((M6, M6))
    dT = C.covering_margin(A, H, k=len(A), T=T)
    assert C.rate(K, H, G, T=T)["rate"] <= C.rate_with_margin(C.rate(K, A, G, T=T)["rate"], K, G, dT, T=T) + 1e-12


def test_classical_conditions_and_default_slope():
    r = np.random.default_rng(12)
    X = _x_set(12, 25)
    K = r.uniform(2.0, 12.0, M6)
    c = C.classical(K, X)
    assert c["kx_2norm"] == pytest.approx(C.rate(K, X, 1.0)["rate"], abs=1e-12)       # gamma = 1 is the classical rule
    assert c["kx_2norm"] == pytest.approx(max(np.linalg.norm(np.diag(K) @ x, 2) for x in X), abs=1e-12)
    assert c["row_sum"] == pytest.approx(max((x @ K).max() for x in X), abs=1e-14)
    assert C.classical(K * 0.1 / c["row_sum"], X)["row_sum_pass"] and not C.classical(K * 2 / c["row_sum"], X)["row_sum_pass"]
    np.testing.assert_allclose(C.slope_1547(np.full(M6, 0.715)), 0.44 * 0.715 / 0.06)


def test_anchor_memory_gain_bounds_the_stored_voltage_feedback():
    """Stored local v0: dq(t+1) = M dq(t) + gamma K1 rows(X dq(t_c)); with rate + gamma kappa_F <= 1 the difference
    never exceeds its past maximum."""
    r = np.random.default_rng(13)
    X = _x_set(13, 10)
    K1 = np.full(M6, 3.0)
    rho = C.rate(K1, X, G)["rate"]
    a = C.anchor_memory_gain(K1, X, rho, G)
    assert a["ok"] and a["total"] == pytest.approx(rho + G * a["kappa_F"])
    assert a["kappa_F"] >= max(np.linalg.norm(np.diag(K1) @ x, "fro") for x in X) - 1e-12
    dq = r.standard_normal(M6); peak = np.linalg.norm(dq); dv0 = np.zeros(M6)
    for t in range(200):
        Xt = X[r.integers(len(X))]
        arrive = r.uniform(size=M6) < 0.1                                  # asynchronous command arrivals
        dv0 = np.where(arrive, Xt @ dq, dv0)
        dq = (1 - G) * dq - G * K1 * (Xt @ dq) + G * K1 * dv0
        assert np.linalg.norm(dq) <= peak * (1 + 1e-12)
        peak = max(peak, np.linalg.norm(dq))
    assert not C.anchor_memory_gain(np.full(M6, 40.0), X, 0.9, G)["ok"]


# ----------------------------------------------------------------------------------------- AC sensitivities (case33bw)
@pytest.fixture(scope="module")
def sampled():
    X, st = C.sample_sensitivities("case33bw", 1.5, n_states=2, seed=3, n_random_q=1, extremes=False,
                                   return_states=True)
    return X, st


def test_sample_sensitivities_shape_and_seed(sampled):
    X, st = sampled
    assert X.shape == (6 * 2 * 4, 6, 6) and np.all(X > 0)
    assert st["labels"] == ["base", "T1", "T2", "T3", "T4", "T5"]
    np.testing.assert_allclose(st["S"], 1.5 * 0.715)
    assert np.all(np.abs(st["q"]) <= st["qbar_static"] + 1e-15) and np.all(st["q"][0] == 0)     # zero pattern first
    assert np.all(st["p_pv"] >= 0) and np.all(st["p_pv"] <= st["S"] + 1e-12)
    assert st["load_mult"].min() >= 0.2 * 0.5 and st["load_mult"].max() <= 1.1 * 1.5
    X2 = C.sample_sensitivities("case33bw", 1.5, n_states=2, seed=3, n_random_q=1, extremes=False)
    np.testing.assert_array_equal(X, X2)
    X3 = C.sample_sensitivities("case33bw", 1.5, n_states=1, seed=4, n_random_q=0, extremes=False)
    assert X3.shape == (18, 6, 6) and not np.allclose(X3[1], X[1])
    with pytest.raises(NotImplementedError):
        C.sample_sensitivities("mvrural_x2")


def test_sample_sensitivities_match_finite_differences(sampled):
    """Independent rebuild of 3 random states (feeder, configuration, ACPlant.S_from) and central differences."""
    from cvvbench.grid import configs, feeders
    from cvvbench.plants.fixed_point_ac import ACPlant
    X, st = sampled
    F = feeders.build("case33bw")
    fam = [c for c in configs.load("case33bw") if c.family in ("base", "ii")]
    L0p, L0q = F.net.load.p_mw.values, F.net.load.q_mvar.values
    r = np.random.default_rng(np.random.SeedSequence(20261230, spawn_key=(9, 99)))
    h = 1e-3
    for i in r.choice(len(X), size=3, replace=False):
        P = ACPlant(F.apply_config(fam[int(st["config"][i])].spec), F.der_buses, tol=1e-13)
        mult, p, q = st["load_mult"][i], st["p_pv"][i], st["q"][i]

        def vm(qq):
            return P.vm_der(P.solve(P.S_from(L0p * mult, L0q * mult, p, q_der=qq)))
        fd = np.empty((6, 6))
        for j in range(6):
            e = np.zeros(6); e[j] = h
            fd[:, j] = (vm(q + e) - vm(q - e)) / (2 * h)
        assert np.max(np.abs(fd - X[i])) < 1e-6
        assert 0.85 < vm(q).min() and vm(q).max() < 1.15


def test_report_small_and_json(tmp_path):
    rep = C.report(pv_scales=(1.0,), n_states=3, n_holdout_states=2, norms=("euclid",), extremes=False)
    r = rep["pv"]["1"]
    k0 = 0.44 * 0.715 / 0.06
    np.testing.assert_allclose(r["slope_1547"], k0)
    for shp in ("uniform", "inverse_diag"):
        b = r["euclid"][shp]
        assert b["rate_at_cap"] == pytest.approx(0.98, abs=1e-5)
        assert b["rate_at_cap_with_margin"] >= b["rate_at_cap"] and np.all(b["K_cap_margin"] <= b["K_cap"])
    assert r["euclid"]["uniform"]["K_cap"][0] <= r["necessary_uniform_K"]
    d = r["euclid"]["default1547"]
    assert d["passes"] and d["rate"] < d["rate_with_margin"] < 1.0
    assert "kx_2norm" in r["classical_at_1547"]
    txt = C.format_table(rep)
    assert "PV scale 1" in txt and "default 1547 curve" in txt
    (tmp_path / "c.json").write_text(json.dumps(C._jsonable(rep)))
    assert json.loads((tmp_path / "c.json").read_text())["gamma"] == G
