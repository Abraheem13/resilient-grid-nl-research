"""Step 2: AC plant vs pandapower NR (<= 1e-8 p.u., <= 1e-8 rad), exact sensitivities vs pandapower finite
differences (<= 1e-3 relative), fast vs reference Jacobian algebra, X0 vs A7's frozen pickles and A5's vertex 0.

Fast suite: every case33bw configuration (34) x 7 points; MV-rural x2 base + all 7 (ii) + 8 sampled (iii) x 4 points.
The full MV-rural suite (97 configurations x 7 points) is marked slow (nightly / release, A8 §3)."""
import pickle

import numpy as np
import pytest

from cvvbench.data import frozen
from cvvbench.grid import configs, feeders, operating
from cvvbench.plants import nominal, validate

TOL_V, TOL_A = 1e-8, 1e-8


@pytest.fixture(scope="module")
def c33():
    return feeders.build("case33bw")


@pytest.fixture(scope="module")
def mvr():
    return feeders.build("mvrural_x2")


def _points(F, n_random=2, seed=7):
    sp = operating.special_points(F)
    rng = np.random.default_rng(seed)
    pts = [(sp["peak_nopv"], None), (sp["max_reverse"], None), (sp["mean"], None)]
    pts += [(int(t), None) for t in rng.integers(0, operating.n_steps15(F), n_random)]
    qm = F.qmax_static()
    pts += [(sp["mean"], +qm), (sp["mean"], -qm)]
    return pts


def _run(F, cfg_list, pts):
    worst = dict(dv=0.0, dtheta=0.0, resid=0.0); n = 0
    for c in cfg_list:
        for t, q in pts:
            r = validate.check_point(F, c, t, q)
            for k in worst:
                worst[k] = max(worst[k], r[k])
            n += 1
    return n, worst


def test_config_sets_match_a7_counts(c33, mvr):
    a = configs.load("case33bw"); b = configs.load("mvrural_x2")
    assert [sum(c.family == f for c in a) for f in ("base", "ii", "iii")] == [1, 5, 28]
    assert [sum(c.family == f for c in b) for f in ("base", "ii", "iii")] == [1, 7, 89]
    assert len(configs.event_admissible("mvrural_x2")) == 87 and len(configs.event_admissible("case33bw")) == 28


def test_case33bw_all_configs_vs_pandapower(c33):
    n, w = _run(c33, configs.load("case33bw"), _points(c33))
    print(f"case33bw: {n} checks, max|dV| {w['dv']:.2e} p.u., max|dth| {w['dtheta']:.2e} rad, max resid {w['resid']:.2e}")
    assert n == 34 * 7 and w["dv"] <= TOL_V and w["dtheta"] <= TOL_A and w["resid"] <= 1e-8


def test_mvrural_subset_vs_pandapower(mvr):
    cl = configs.load("mvrural_x2"); rng = np.random.default_rng(3)
    sub = cl[:8] + [cl[i] for i in sorted(rng.choice(np.arange(8, len(cl)), 8, replace=False))]
    pts = _points(mvr, n_random=0)[1:]           # max reverse, mean, +Q, -Q
    n, w = _run(mvr, sub, pts)
    print(f"mvrural_x2 subset: {n} checks, max|dV| {w['dv']:.2e}, max|dth| {w['dtheta']:.2e}, resid {w['resid']:.2e}")
    assert w["dv"] <= TOL_V and w["dtheta"] <= TOL_A and w["resid"] <= 1e-8


@pytest.mark.slow
def test_mvrural_full_vs_pandapower(mvr):
    n, w = _run(mvr, configs.load("mvrural_x2"), _points(mvr))
    print(f"mvrural_x2 full: {n} checks, max|dV| {w['dv']:.2e}, max|dth| {w['dtheta']:.2e}")
    assert n == 97 * 7 and w["dv"] <= TOL_V and w["dtheta"] <= TOL_A


@pytest.mark.parametrize("fname,cidx", [("case33bw", 0), ("case33bw", 5), ("case33bw", 20), ("mvrural_x2", 0), ("mvrural_x2", 40)])
def test_sensitivity_vs_finite_differences(fname, cidx, c33, mvr):
    F = c33 if fname == "case33bw" else mvr
    cfg = configs.load(fname)[cidx]
    t = operating.special_points(F)["max_reverse"]
    P = nominal.plant_for(F, cfg, t)
    Lp, Lq, Gp = operating.injections(F, t)
    X = P.sens_q(P.solve(P.S_from(Lp, Lq, Gp)))
    Xfd = validate.fd_sens(F, cfg, t)
    rel = np.abs(X - Xfd).max() / np.abs(Xfd).max()
    print(f"{fname} cfg {cidx}: dV/dQ vs FD rel {rel:.2e}")
    assert rel <= 1e-3


def test_fast_sensitivity_equals_reference(c33, mvr):
    for F in (c33, mvr):
        P = nominal.plant_for(F)
        Lp, Lq, Gp = operating.injections(F, "mean")
        V = P.solve(P.S_from(Lp, Lq, Gp))
        a, b = P.sens_q(V), P.sens_q_reference(V)
        assert np.abs(a - b).max() <= 1e-12 * np.abs(b).max()


def test_x0_matches_frozen_inputs(c33, mvr):
    """X0 equals A7's frozen X0 (pickles) and A5's vertex sets are consistent with it."""
    for F, tag in ((c33, "case33bw"), (mvr, "mvrural_x2")):
        X0 = nominal.x0(F)
        try:
            p = frozen.locate(f"fam3_{tag}.pkl")
        except frozen.FrozenInputError:
            pytest.skip("A7 pickles not available")
        X0_a7 = pickle.load(open(p, "rb"))["X0"]
        rel = np.abs(X0 - X0_a7).max() / np.abs(X0_a7).max()
        V = frozen.vertex_set(F.decl, X0)
        d0 = np.linalg.norm(V[0] - X0, 2) / np.linalg.norm(X0, 2)
        print(f"{tag}: X0 vs A7 rel {rel:.2e}; |V| = {len(V)}; ||V[0] - X0||/||X0|| = {d0:.2e}")
        assert rel <= 1e-10 and d0 <= 1e-10
        assert len(V) == (613 if tag == "case33bw" else 874)
