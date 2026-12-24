"""D-026: stronger B1 droop (curve centre d_c, autonomous V_ref adaptation T_v). SYNTHETIC linear plants only:
no feeder vertex set, no draw, no cost or voltage outcome of a tuned B1 (D-026 apply prompt)."""
import math

import numpy as np
import pytest

from cvvbench.control import droop
from cvvbench.protocol import budget as B


def _old_step(q_c, v, qmax_t, P):
    """Pre-D-026 droop, copied verbatim (reference for the bit-for-bit test)."""
    dv = np.asarray(v) - P.v_ref
    k = qmax_t / (P.d_s - P.d_db)
    q = np.where(dv < -P.d_db, k * (-P.d_db - dv), np.where(dv > P.d_db, -k * (dv - P.d_db), 0.0))
    return q_c + P.gamma_r * (np.clip(q, -qmax_t, qmax_t) - q_c)


def _plant(m=3, seed=0):
    r = np.random.default_rng(seed)
    A = r.uniform(0.0, 0.02, (m, m))
    return 0.05 * np.eye(m) + 0.5 * (A + A.T)          # positive sensitivity, diagonally dominant


def test_droop_d026_reduces_bitwise():
    m = 4
    P = droop.DroopParams(d_db=0.02, d_s=0.08, gamma_r=0.5, v_ref=1.0)          # d_c = 0, T_v = inf (defaults)
    ctl = droop.Droop(P, m)
    r = np.random.default_rng(1)
    q_a = q_b = np.zeros(m)
    for t in range(500):
        v = 1.0 + 0.06 * r.standard_normal(m); qm = r.uniform(0.1, 0.3, m)
        q_a = droop.step(q_a, v, qm, ctl)
        q_b = _old_step(q_b, v, qm, P)
        assert np.array_equal(q_a, q_b)
        assert np.array_equal(droop.step(q_b, v, qm, P), _old_step(q_b, v, qm, P))  # stateless entry point too
    assert np.array_equal(ctl.L, np.full(m, 1.0))


def _closed_loop(P, X, w, T=4000, qmax=0.3):
    m = len(w); ctl = droop.Droop(P, m); q_c = np.zeros(m)
    for _ in range(T):
        v = X @ droop.applied(q_c, np.full(m, qmax)) + w
        q_c = droop.step(q_c, v, np.full(m, qmax), ctl)
    return q_c, ctl


def test_adaptation_washes_out_steady_state_support():
    """With V_c following V, the steady-state VAR support decays to the offset term f(-d_c) (0 inside the dead band)."""
    X = _plant(); w = np.full(3, 1.03)                     # a persistent +3 % voltage
    base = dict(d_db=0.0, d_s=0.05, gamma_r=0.3, v_ref=1.0)
    q_fix, _ = _closed_loop(droop.DroopParams(**base), X, w)
    q_ad, ctl = _closed_loop(droop.DroopParams(**base, T_v_s=300.0), X, w)
    assert np.all(q_fix < -0.05)                           # fixed centre: sustained absorption
    assert np.abs(q_ad).max() < 1e-6                        # adaptive centre: support decays
    assert np.all(ctl.centre() > droop.V_C_ABS[0]) and np.all(ctl.centre() < droop.V_C_ABS[1])   # band not hit: full washout
    q_off, ctl2 = _closed_loop(droop.DroopParams(**base, d_c=-0.01, T_v_s=300.0), X, w)
    k = 0.3 / 0.05
    np.testing.assert_allclose(q_off, -k * 0.01, rtol=0, atol=1e-6)   # = f(V; L + d_c) at V = L: -k * |d_c|


def test_existing_screen_does_not_cover_the_adaptive_state():
    """Scalar counterexample inside the D-026 ranges: the old screen passes, the (q_c, L) loop is unstable."""
    qm = np.array([0.3]); w_s = 0.05; k = 0.3 / w_s
    g, a_target = 0.99, 1.0                                 # g (1 + a) = 1.98 -> old screen norm 0.98 < 1
    X = np.array([[[a_target / k]]])
    P = droop.DroopParams(d_db=0.0, d_s=w_s, gamma_r=g, v_ref=1.0, T_v_s=300.0)
    assert droop.admissible(X, qm, P)                                         # old screen: passes
    A = droop.augmented(X[0], np.array([k]), g, P.alpha)
    assert max(abs(np.linalg.eigvals(A))) > 1.0                               # augmented loop: unstable
    ok, c = droop.admissible_adaptive(X, qm, P)
    assert not ok and c is None                                               # D-026 screen rejects it
    # the same gains with T_v = inf are admissible and the loop is stable
    P0 = droop.DroopParams(d_db=0.0, d_s=w_s, gamma_r=g, v_ref=1.0)
    assert droop.admissible_adaptive(X, qm, P0)[0]


def test_adaptive_screen_is_sufficient_on_a_time_varying_hull():
    """Accepted by the screen (all dead-band patterns) -> two runs of the NONLINEAR controller (dead band, saturation,
    L clip, time-varying X in the hull) contract in the certificate norm D_c."""
    m = 3; r = np.random.default_rng(4)
    V = np.array([_plant(m, s) for s in range(6)])
    qm = np.full(m, 0.3)
    P = droop.DroopParams(d_db=0.01, d_s=0.06, gamma_r=0.4, v_ref=1.0, d_c=0.01, T_v_s=600.0)
    ok, c = droop.admissible_adaptive(V, qm, P, patterns=True)
    assert ok
    d = np.r_[np.ones(m), np.full(m, c)]
    A_, B_ = droop.Droop(P, m), droop.Droop(P, m)
    B_.L = B_.L + 0.03 * r.uniform(-1, 1, m)
    qa, qb = np.zeros(m), 0.2 * r.uniform(-1, 1, m)
    prev = np.linalg.norm(d * np.r_[qa - qb, A_.L - B_.L])
    for t in range(600):
        lam = r.dirichlet(np.ones(len(V))); X = np.tensordot(lam, V, 1)
        w = 1.0 + 0.04 * r.standard_normal(m)
        va, vb = X @ droop.applied(qa, qm) + w, X @ droop.applied(qb, qm) + w
        qa, qb = droop.step(qa, va, qm, A_), droop.step(qb, vb, qm, B_)
        cur = np.linalg.norm(d * np.r_[qa - qb, A_.L - B_.L])
        assert cur <= prev * (1 + 1e-12) + 1e-15
        prev = cur
    assert prev < 1e-3


def test_droop_state_checkpoint_round_trip():
    m = 3; X = _plant(m); P = droop.DroopParams(d_db=0.01, d_s=0.07, gamma_r=0.5, v_ref=1.0, d_c=0.005, T_v_s=900.0)
    r = np.random.default_rng(2); W = 1.0 + 0.03 * r.standard_normal((300, m)); qm = np.full(m, 0.3)
    a = droop.Droop(P, m); q = np.zeros(m); out = []
    for t in range(300):
        if t == 150:
            snap, q_snap = a.state_dict(), q.copy()
        q = droop.step(q, X @ q + W[t], qm, a); out.append(q)
    b = droop.Droop(P, m); b.load_state_dict(snap); q = q_snap
    for t in range(150, 300):
        q = droop.step(q, X @ q + W[t], qm, b)
        assert np.array_equal(q, out[t])
    assert set(a.state_dict()) == {"L"}


def test_tuning_map_respects_ranges_and_d_s_cap():
    u = np.random.default_rng(0).random((4096, 5))
    corners = np.array(np.meshgrid(*[[0.0, 0.2499, 0.25, 1 - 1e-12]] * 5)).reshape(5, -1).T
    for x, v_ref in [(x, vr) for x in np.vstack([u, corners]) for vr in (1.0, 1.025)]:
        hp = droop.hp_from_unit(x, v_ref=v_ref)
        P = droop.DroopParams(**hp, v_ref=v_ref)                              # validates every range and the band
        assert 0.95 - 1e-12 <= v_ref + hp["d_c"] <= 1.05 + 1e-12
        assert hp["d_s"] <= droop.D_S_MAX and hp["d_s"] - hp["d_db"] >= droop.RANGES["w_s"][0] - 1e-15
        assert math.isinf(hp["T_v_s"]) == (x[4] < 0.25)
        assert P.alpha == (0.0 if math.isinf(hp["T_v_s"]) else 1 - math.exp(-60.0 / hp["T_v_s"]))
    assert B.TUNED_DIMS["B1"] == 5 == len(droop.RANGES) and B.trials(5) == 64


def test_params_validation_and_stateless_guard():
    with pytest.raises(ValueError):
        droop.DroopParams(d_db=0.03, d_s=0.19, gamma_r=0.5, v_ref=1.0)       # d_s > 0.18 (A3 / 1547)
    with pytest.raises(ValueError):
        droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=1.0, d_c=0.0501)
    with pytest.raises(ValueError):
        droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=1.0, T_v_s=100.0)
    P = droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=1.0, T_v_s=600.0)
    with pytest.raises(ValueError):
        droop.step(np.zeros(2), np.ones(2), np.full(2, 0.3), P)              # stateful parameters need Droop


def test_methods_config_has_b1_from_droop_ranges():
    import pathlib
    import yaml
    cfg = yaml.safe_load(pathlib.Path(__file__).resolve().parents[1].joinpath("configs/methods/arms.yaml").read_text())
    row = cfg["arms"]["B1"]
    assert row["ranges"] == {k: list(v) for k, v in droop.hyperparameter_space().items()}
    assert row["tuned_dims"] == 5 and row["trials"] == 64 and row["d_s_max"] == droop.D_S_MAX
    assert "B1" in cfg["fixed"]["no_fiv_arms"]


def test_widened_box_and_curve_centre_band():
    """A3 widening: d_s up to 0.18; centre absolute 0.95..1.05 (D-028); the adapted centre V_c = L + d_c never leaves it."""
    assert droop.D_S_MAX == 0.18 and droop.RANGES["d_c"][:2] == (0.95, 1.05) and droop.RANGES["w_s"][:2] == (0.01, 0.18)
    droop.DroopParams(d_db=0.0, d_s=0.18, gamma_r=0.5, v_ref=1.0, d_c=-0.05)            # edges admitted
    m = 3; X = _plant(m)
    for d_c, w in ((0.05, 1.12), (-0.05, 0.88), (0.05, 0.88), (-0.05, 1.12)):
        P = droop.DroopParams(d_db=0.01, d_s=0.18, gamma_r=0.5, v_ref=1.0, d_c=d_c, T_v_s=300.0)
        ctl = droop.Droop(P, m); q = np.zeros(m)
        for _ in range(3000):
            q = droop.step(q, X @ q + np.full(m, w), np.full(m, 0.3), ctl)
            Vc = ctl.centre()
            assert np.all(Vc >= 0.95 - 1e-15) and np.all(Vc <= 1.05 + 1e-15)


def test_screen_on_wider_box_scalar_jury():
    """On the widened box the full-slope scalar screen equals the Jury condition; the all-pattern screen (D-028 default)
    is sufficient and stricter. Wider d_s only lowers k_q; d_c does not enter the incremental map."""
    qm = np.array([0.3])
    for d_db in (0.0, 0.03):
        for d_s in (d_db + 0.01, 0.10, 0.18):
            for g in (0.05, 0.5, 1.0):
                for T in (300.0, 5000.0):
                    for x in (0.01, 0.05, 0.2):
                        for d_c in (-0.05, 0.0, 0.05):
                            P = droop.DroopParams(d_db=d_db, d_s=d_s, gamma_r=g, v_ref=1.0, d_c=d_c, T_v_s=T)
                            k = 0.3 / (d_s - d_db); a = k * x; al = P.alpha
                            rho = max(abs(np.linalg.eigvals(droop.augmented(np.array([[x]]), np.array([k]), g, al)))) 
                            ok, _ = droop.admissible_adaptive(np.array([[[x]]]), qm, P)           # all patterns
                            ok_full, _ = droop.admissible_adaptive(np.array([[[x]]]), qm, P, patterns=False)
                            if ok:
                                assert rho < 1.0 and ok_full                             # sufficiency; patterns stricter
                            jury = 4 - 2 * g * (1 + a) - 2 * al + g * al > 1e-3 and abs((1 - g) * (1 - al) - g * a) < 1 - 1e-3
                            if jury:
                                assert ok_full, (d_db, d_s, g, T, x)                     # full slope: not conservative in 1-D
                            dc0 = droop.admissible_adaptive(np.array([[[x]]]), qm,
                                                            droop.DroopParams(d_db=d_db, d_s=d_s, gamma_r=g, v_ref=1.0,
                                                                              T_v_s=T))[0]
                            assert dc0 == ok                                             # d_c does not enter


@pytest.mark.parametrize("v_ref", [1.0, 1.025])
def test_curve_centre_band_is_absolute(v_ref):
    """The curve centre stays in 0.95..1.05 p.u. ABSOLUTE on both feeders (MV-rural v_ref = 1.025)."""
    lo, hi = droop.d_c_interval(v_ref)
    assert (lo, hi) == (pytest.approx(0.95 - v_ref), pytest.approx(1.05 - v_ref))          # absolute band ALONE
    if v_ref == 1.025:
        assert lo == pytest.approx(-0.075)                                                 # no +-0.05 offset limit
        hp = droop.hp_from_unit(np.array([0.5, 0.5, 0.5, 0.0, 0.5]), v_ref=v_ref)
        assert v_ref + hp["d_c"] == pytest.approx(0.95)                                    # MV centre reaches 0.95
        droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=v_ref, d_c=-0.075)       # admitted
    assert droop.hp_from_unit(np.array([0.5, 0.5, 0.5, 1 - 1e-12, 0.5]), v_ref=v_ref)["d_c"] <= hi + 1e-12
    if v_ref == 1.025:
        with pytest.raises(ValueError):
            droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=v_ref, d_c=0.03)     # centre 1.055
    with pytest.raises(TypeError):
        droop.hp_from_unit(np.full(5, 0.5))                                                # v_ref is required
    m = 3; X = _plant(m)
    for d_c in (lo, hi, 0.0):
        for w in (0.85, 1.15):
            P = droop.DroopParams(d_db=0.01, d_s=0.18, gamma_r=0.5, v_ref=v_ref, d_c=d_c, T_v_s=300.0)
            ctl = droop.Droop(P, m); q = np.zeros(m)
            for _ in range(2000):
                q = droop.step(q, X @ q + np.full(m, w), np.full(m, 0.3), ctl)
                assert np.all(ctl.centre() >= 0.95 - 1e-12) and np.all(ctl.centre() <= 1.05 + 1e-12)
            assert np.isclose(ctl.centre().max() if w > 1 else ctl.centre().min(), 1.05 if w > 1 else 0.95)
