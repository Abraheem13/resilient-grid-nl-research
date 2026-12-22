"""Step 4b: OFO step with the D-018 box, and B1 droop, against hand-computed cases."""
import numpy as np
import pytest

from cvvbench.control import droop, ofo


def test_ofo_params_normalisation():
    X0 = np.diag([2.0, 1.0])
    P = ofo.OFOParams.frozen(X0, 0.25, 0.15, 1.0, 0.1)
    assert P.rho == pytest.approx(0.25 * 4.0) and P.alpha == pytest.approx(0.15 / 4.0)


def test_ofo_step_hand_computed():
    X = np.array([[0.02, 0.01], [0.01, 0.03]]); q = np.array([0.1, -0.2]); v = np.array([1.03, 0.98])
    P = ofo.OFOParams(rho=0.5, alpha=2.0, v_ref=1.0, a_d=0.1); qmax = np.array([1.0, 1.0])
    # by hand: X^T (v - 1) = [0.02*0.03 + 0.01*(-0.02), 0.01*0.03 + 0.03*(-0.02)] = [0.0004, -0.0003]
    exp = q - 2.0 * (np.array([0.0004, -0.0003]) + 0.5 * q)
    assert np.allclose(ofo.step(q, X, v, qmax, P), exp, atol=0, rtol=1e-15)
    # saturation at the shrunken box (1 - a_d) Q_max
    P2 = ofo.OFOParams(rho=0.1, alpha=2.0, v_ref=1.0, a_d=0.1)
    assert np.array_equal(ofo.step(np.array([5.0, -5.0]), X, v, qmax, P2), np.array([0.9, -0.9]))


def test_d018_box_never_clips_and_flags_box_change():
    rng = np.random.default_rng(0)
    S = 0.715
    for _ in range(1000):
        p = rng.uniform(0, 0.65, 6); qmax = np.minimum(0.44 * S, np.sqrt(S**2 - p**2))
        qc_prev = rng.uniform(-0.4, 0.4, 6); u = rng.uniform(-1, 1, 6)
        qc, q, d, flag = ofo.enter_tick(qc_prev, qmax, 0.1, u)
        assert np.all(np.abs(q) <= qmax + 1e-15) and np.all(np.abs(qc) <= 0.9 * qmax)
        assert flag == bool(np.any(np.abs(qc_prev) > 0.9 * qmax))
        assert np.array_equal(d, 0.1 * qmax * u)


def test_droop_curve_breakpoints():
    P = droop.DroopParams(d_db=0.02, d_s=0.08, gamma_r=0.5, v_ref=1.0); qm = np.array([0.3])
    for v, q in ((0.92, 0.3), (0.95, 0.15), (0.98, 0.0), (1.0, 0.0), (1.02, 0.0), (1.05, -0.15), (1.08, -0.3), (1.2, -0.3)):
        assert droop.curve(np.array([v]), qm, P)[0] == pytest.approx(q, abs=1e-12)
    assert droop.step(np.array([0.1]), np.array([0.95]), qm, P)[0] == pytest.approx(0.1 + 0.5 * (0.15 - 0.1))
    with pytest.raises(ValueError):
        droop.DroopParams(d_db=0.05, d_s=0.04, gamma_r=0.5, v_ref=1.0)


def test_droop_admissibility_screen_hand_case():
    # X = c I: the norm is |1 - g - g k c| with k = Qmax/(d_s - d_db)
    P = droop.DroopParams(d_db=0.0, d_s=0.05, gamma_r=0.5, v_ref=1.0); qm = np.full(2, 0.3); k = 0.3 / 0.05
    ok = 0.5 * np.eye(2)[None] * (1.0 / (0.5 * k))      # g k c = 1 -> |1 - 0.5 - 1| = 0.5 < 1
    bad = np.eye(2)[None] * (3.5 / (0.5 * k))            # g k c = 3.5 -> |0.5 - 3.5| = 3 > 1
    assert droop.admissible(ok, qm, P) and not droop.admissible(bad, qm, P)
