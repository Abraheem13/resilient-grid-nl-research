"""Step 3: the estimator interface (estimators/base.py) and the two reference arms."""
import numpy as np
import pytest

from cvvbench.estimators import base
from cvvbench.estimators.reference_arms import B0, U2


def _ctx(m=6):
    X0 = np.diag(np.linspace(0.01, 0.02, m))
    return base.Context(feeder="case33bw", m=m, X0=X0, R0=0.3 * X0, vertices=X0[None], bank=None,
                        S=np.full(m, 0.715), v_ref=1.0, a_d=0.10, sigma_n=2e-3)


def _obs(t, m=6):
    z = np.zeros(m)
    return base.Obs(t=t, v=np.ones(m), q=z, q_c=z, d=z, p=z, qmax=np.full(m, 0.3), y=None, phi=None, z=None,
                    minute_of_day=t % 1440, day_of_year=t // 1440)


def test_hidden_sentinel_raises_on_every_use():
    h = base.Hidden("label")
    for f in (lambda: h + 1, lambda: 1 * h, lambda: bool(h), lambda: np.asarray(h) + 0, lambda: h == 3,
              lambda: h[0], lambda: h.shape, lambda: float(h), lambda: np.eye(2) @ h):
        with pytest.raises((base.HiddenFieldError, TypeError)):
            f()


def test_privileged_view_respects_access():
    X = np.eye(6)
    p = base.privileged_view(base.Access.NONE, label=3, X_true=X)
    assert isinstance(p.label, base.Hidden) and isinstance(p.X_true, base.Hidden)
    p = base.privileged_view(base.Access.TRUTH, label=3, X_true=X)
    assert isinstance(p.label, base.Hidden) and p.X_true is X
    p = base.privileged_view(base.Access.LABEL_DELAYED, label=3, label_tick=10, regime=4, X_true=X)
    assert p.label == 3 and p.label_tick == 10 and isinstance(p.regime, base.Hidden)


def test_b0_constant_and_label_free():
    ctx = _ctx(); e = B0({}, ctx, np.random.default_rng(0))
    X = e.step(_obs(0), base.privileged_view(base.Access.NONE))
    assert e.constant_estimate and np.array_equal(X, ctx.X0) and X is not ctx.X0
    base.check_output(X, 6)
    assert e.budget().persistent_floats == 36 and e.budget().writes_per_hour == 0


def test_u2_refresh_and_state_roundtrip():
    ctx = _ctx(); e = U2({"refresh": 15}, ctx, np.random.default_rng(0))
    assert e.access == base.Access.TRUTH and e.wants_truth(15) and not e.wants_truth(16)
    Xt = 2 * ctx.X0
    X = e.step(_obs(15), base.privileged_view(e.access, X_true=Xt))
    assert np.array_equal(X, Xt)
    X2 = e.step(_obs(16), base.privileged_view(e.access))        # X_true hidden on a non-refresh tick: not touched
    assert np.array_equal(X2, Xt)
    f = U2({"refresh": 15}, ctx, np.random.default_rng(0)); f.load_state_dict(e.state_dict())
    assert np.array_equal(f.step(_obs(17), base.privileged_view(f.access)), Xt)


def test_check_output_rejects_bad_estimates():
    with pytest.raises(FloatingPointError):
        base.check_output(np.full((6, 6), np.nan), 6)
    with pytest.raises(TypeError):
        base.check_output(np.zeros((6, 5)), 6)
