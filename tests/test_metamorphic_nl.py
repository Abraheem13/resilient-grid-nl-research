"""Orchestrator's independent check of the NL arms (synthetic linear data only, D-019 item 7).

With one slot (K = k_w = 1) the readout weight is 1 whatever the key, so the keyed arms must reproduce the key-free
arms exactly: N1 = N0 and N3 = N2. This uses no internal formula of nl.py.
A second check: outputs up to tick t must not change when data after t change (causality), for every A6 arm.
"""
import numpy as np
import pytest

from cvvbench.estimators import base, registry
from test_estimators_a6 import stream, world

HP = {"eta1_tilde": 0.4, "one_minus_beta1": 0.02, "eta2_tilde": 1.5, "one_minus_beta2": 1e-3, "C2": 10}


def _run(arm, hp, ctx, obs):
    e = registry.ARMS[arm](hp, ctx, np.random.default_rng(0))
    return np.stack([e.step(o, base.Privileged()) for o in obs])


@pytest.mark.parametrize("keyed,free", [("N1", "N0"), ("N3", "N2")])
def test_one_slot_keyed_equals_key_free(keyed, free):
    ctx = world()[0]
    obs = stream(ctx, 400, seed=7)
    a = _run(keyed, {**HP, "K": 1, "k_w": 1}, ctx, obs)
    b = _run(free, HP, ctx, obs)
    assert np.abs(b - b[0]).max() > 1e-3          # the arm really learns, so the comparison is not vacuous
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-13)


@pytest.mark.parametrize("arm", ["B2", "B3", "B4", "B5", "B6", "B9", "B10", "N0", "N1", "N2", "N3"])
def test_causality(arm):
    ctx = world()[0]
    o1 = stream(ctx, 200, seed=3)
    o2 = o1[:120] + stream(ctx, 200, seed=99)[120:]
    a, b = _run(arm, {}, ctx, o1), _run(arm, {}, ctx, o2)
    np.testing.assert_array_equal(a[:120], b[:120])
    if arm != "B10":                                # B10 has no features before offline_init: constant X0 (I-055)
        assert not np.array_equal(a[120:], b[120:])
