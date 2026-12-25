"""A6 §10: sustained-oscillation detector (control/oscillation.py). Synthetic linear loops only (no plant, no draw)."""
import math

import numpy as np
import pytest

from cvvbench.control import ofo
from cvvbench.control import oscillation as OS

M = 6


def _loop(alpha_bar, T=2880, seed=0, Xc_scale=1.0, box_offset=0.0):
    r = np.random.default_rng(seed)
    L = np.abs(r.standard_normal((M, M))) * 0.3 + np.eye(M)
    X = 0.3 * (L @ L.T) / np.linalg.norm(L @ L.T, 2)
    n2 = np.linalg.norm(X, 2) ** 2
    P = ofo.OFOParams(rho=0.25 * n2, alpha=alpha_bar / n2, v_ref=1.0, a_d=0.1)
    t = np.arange(T)
    v0 = 1.0 + box_offset + 0.03 * np.sin(2 * np.pi * t / 1440)
    qmax = 0.3 * (0.6 + 0.4 * np.cos(2 * np.pi * t / 1440))
    qc, out = np.zeros(M), np.zeros((T, M))
    for k in range(T):
        if k == T // 3:
            X = X * 1.2                                                   # a switch
        qc, q, d, _ = ofo.enter_tick(qc, np.full(M, qmax[k]), 0.1, r.uniform(-1, 1, M))
        v = v0[k] + X @ q + 1e-3 * r.standard_normal(M)
        out[k] = q - d
        qc = ofo.step(qc, Xc_scale * X, v, np.full(M, qmax[k]), P)
    return out, np.full((T, M), qmax[:, None])


def _count(qc, qmax):
    det = OS.OscDetector(M)
    for k in range(len(qc)):
        det.update(qc[k], qmax[k])
    return det


@pytest.mark.parametrize("case", [dict(alpha_bar=0.15), dict(alpha_bar=0.15, box_offset=0.15),
                                  dict(alpha_bar=0.15, Xc_scale=3.0)])
def test_no_event_in_stable_loop_with_dither_drift_switch_and_box(case):
    det = _count(*_loop(**case))
    assert det.n_osc == 0 and det.n_osc_ticks == 0


@pytest.mark.parametrize("case", [dict(alpha_bar=2.5), dict(alpha_bar=0.15, Xc_scale=20.0)])
def test_events_in_loop_with_too_much_gain(case):
    det = _count(*_loop(**case))
    assert det.n_osc >= 1 and det.n_osc_ticks > 0.5 * 2880


def test_pure_alternation_and_pinned_box():
    qmax = np.full((200, M), 0.3)
    alt = np.outer((-1.0) ** np.arange(200), np.full(M, 0.27))            # held at +-b by the box
    assert _count(alt, qmax).n_osc == 1
    pinned = np.full((200, M), 0.27)                                       # active box, no movement
    assert _count(pinned, qmax).n_osc == 0
    decay = np.outer((-0.9) ** np.arange(200), np.full(M, 0.27))         # stable alternating transient
    assert _count(decay, qmax).n_osc == 0


def _runs(f):
    return int(np.sum(f[1:] & ~f[:-1]) + f[0]), int(f.sum())


@pytest.mark.parametrize("case", [dict(alpha_bar=0.15), dict(alpha_bar=1.4), dict(alpha_bar=1.5), dict(alpha_bar=1.6),
                                  dict(alpha_bar=2.5), dict(alpha_bar=0.15, Xc_scale=12.0),
                                  dict(alpha_bar=0.15, box_offset=0.15)])
def test_fast_flags_equal_reference_flags(case):
    """The vectorised block evaluation gives the same per-tick flags as the per-window reference (A6 §10.4)."""
    qc, qmax = _loop(**case)
    ref = OS.reference_flags(qc, qmax, M)
    fast = np.zeros(len(qc), bool)
    fast[OS.W:] = OS.block_flags(qc, qmax.mean(1), M)
    assert np.array_equal(fast, ref)
    det = _count(qc, qmax)
    assert (det.n_osc, det.n_osc_ticks) == _runs(ref)
    assert OS.count_events(OS.trace_stats(qc, qmax)) == _runs(ref)


@pytest.mark.parametrize("cut", [5, 31, 1000, 1440, 1471, 2000])
def test_checkpoint_resume_gives_the_same_count(cut):
    qc, qmax = _loop(alpha_bar=1.6)
    det = _count(qc, qmax)
    a = OS.OscDetector(M)
    for k in range(cut):
        a.update(qc[k], qmax[k])
    b = OS.OscDetector(M)
    b.load_state_dict({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in a.state_dict().items()})
    for k in range(cut, len(qc)):
        b.update(qc[k], qmax[k])
    assert (b.n_osc, b.n_osc_ticks) == (det.n_osc, det.n_osc_ticks)


def test_degenerate_window_is_silent():
    qc = np.zeros((100, M)); qc[50, 0] = 1e-300; qc[51, 0] = 2e-300             # almost no signal
    with np.errstate(all="raise"):
        assert OS.block_flags(qc, np.full(100, 0.3), M).sum() == 0
        assert OS.ar2_radius(np.diff(qc, axis=0)[20:50]) == 0.0


def test_ar2_radius_known_cases():
    k = np.arange(30)
    for r_, th in ((1.0, math.pi), (0.8, math.pi), (1.05, 2.5), (0.9, 1.5)):
        u = (r_ ** k * np.cos(th * k))[:, None] * np.ones((1, M)) + (r_ ** k * np.sin(th * k))[:, None] * np.linspace(0, 1, M)
        assert OS.ar2_radius(u) == pytest.approx(r_, rel=1e-6)
