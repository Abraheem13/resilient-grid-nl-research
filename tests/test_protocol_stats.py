"""protocol.stats (A1 v2.3 §A8.4, §A10.2-§A10.4) against hand-computed cases and synthetic data with known truth."""
import numpy as np
import pytest
from scipy import stats as st

from cvvbench.protocol import stats as S


def test_paired_from_runs_and_estimate():
    runs = {(0, 0): [1.0, 2.0], (0, 1): [3.0, 4.0], (1, 0): [0.0, 0.0], (1, 1): [2.0, 2.0]}
    p = S.Paired.from_runs(runs)
    assert p.draws[0].shape == (2, 2) and p.draws[0][:, 1].tolist() == [3.0, 4.0]
    assert p.estimate() == pytest.approx(14 / 8) and p.draw_means().tolist() == [2.5, 1.0]
    with pytest.raises(ValueError):
        S.Paired.from_runs({(0, 0): [1.0], (0, 1): [1.0, 2.0]})


def test_bootstraps_degenerate_constant():
    p = S.Paired({d: np.full((3, 4), 0.7) for d in range(5)})
    rng = np.random.default_rng(1)
    assert np.allclose(S.hier_bootstrap(p, 50, rng), 0.7) and np.allclose(S.two_stage_bootstrap(p, 50, rng), 0.7)


def test_hier_bootstrap_matches_hand_resampling():
    rng0 = np.random.default_rng(5)
    p = S.Paired({d: rng0.normal(size=(2, 3)) for d in range(5)})
    rm = [p.draws[d].mean(0) for d in range(5)]
    r1, r2 = np.random.default_rng(9), np.random.default_rng(9)
    got = S.hier_bootstrap(p, 3, r1)
    for b in range(3):
        di = r2.integers(5, size=5); vals = []
        for d in di:
            vals += list(rm[d][r2.integers(3, size=3)])
        assert got[b] == pytest.approx(np.mean(vals), abs=1e-15)


def test_two_stage_keeps_draws_as_strata():
    """Between-draw differences never enter a two-stage bootstrap: draws are fixed strata."""
    p = S.Paired({0: np.zeros((4, 3)), 1: np.full((4, 3), 10.0), 2: np.full((4, 3), 20.0)})
    assert np.allclose(S.two_stage_bootstrap(p, 20, np.random.default_rng(0)), 10.0)
    assert np.std(S.hier_bootstrap(S.Paired({d: p.draws[d % 3] for d in range(5)}), 200, np.random.default_rng(0))) > 1


def test_t_interval_hand():
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    h = 2.7764451051977987 * np.std(x, ddof=1) / np.sqrt(5)          # t_{0.975, 4}
    assert S.t_interval(x) == pytest.approx((3 - h, 3 + h), abs=1e-12)


def test_required_margin_factors_match_prereg():
    """§A10.4: 2.93 SE (normal) and 3.67 SE (t, df 4)."""
    assert S.required_margin(S.Interval("hier_boot", 0, (0, 0), (0, 0), 1.0)) == pytest.approx(2.926, abs=5e-4)
    assert S.required_margin(S.Interval("draw_t", 0, (0, 0), (0, 0), 1.0, 4)) == pytest.approx(3.665, abs=5e-4)


def test_tie_margin():
    assert S.tie_margin(0.188) == 0.25 and S.tie_margin(-0.188) == 0.25
    assert S.tie_margin(10.0) == pytest.approx(0.75)


def test_holm_textbook():
    rej, adj = S.holm([0.01, 0.04, 0.03, 0.005])
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02]) and rej.tolist() == [True, False, False, True]
    assert S.intersection_union([True, True]) and not S.intersection_union([True, False]) and not S.intersection_union([])


def test_tost_power_matches_required_margin():
    """Synthetic: true difference 0, SE such that margin = 2.93 SE -> TOST passes in ~80 % of replicates."""
    rng = np.random.default_rng(3); se = 0.25 / 2.926; z = st.norm.ppf(0.95); n = 20000
    est = rng.normal(0.0, se, n)
    ok = [S.tost(S.Interval("x", e, (0, 0), (e - z * se, e + z * se), se), 0.25) for e in est]
    assert np.mean(ok) == pytest.approx(0.80, abs=0.01)


def test_draw_t_coverage_synthetic():
    """Synthetic 5-draw x 10-seed x 6-window design with a schedule effect: the draw-level t-interval covers
    the true mean at about 95 %; the hierarchical bootstrap covers less (FR R5: 0.873 at s_u = 1)."""
    rng = np.random.default_rng(11); cov_t = cov_b = 0; R = 300
    for _ in range(R):
        draws = {d: rng.normal(0, 1.0) + rng.normal(0, 0.5, (6, 1)) + rng.normal(0, 0.3, (6, 10)) for d in range(5)}
        iv = S.intervals(S.Paired(draws), rng, B=300)
        cov_b += iv[0].ci95[0] < 0 < iv[0].ci95[1]; cov_t += iv[1].ci95[0] < 0 < iv[1].ci95[1]
    assert 0.91 <= cov_t / R <= 0.98 and 0.75 <= cov_b / R <= 0.93


def test_intervals_procedures_by_draw_count():
    rng = np.random.default_rng(0)
    p5 = S.Paired({d: rng.normal(size=(4, 3)) for d in range(5)})
    p3 = S.Paired({d: rng.normal(size=(4, 3)) for d in range(3)})
    assert [i.procedure for i in S.intervals(p5, rng, B=200)] == ["hier_boot", "draw_t"]
    iv3 = S.intervals(p3, rng, B=200)
    assert [i.procedure for i in iv3] == ["two_stage"] and iv3[0].df is None


def test_bca_close_to_percentile_on_symmetric_data():
    rng = np.random.default_rng(2)
    p = S.Paired({d: rng.normal(size=(6, 5)) for d in range(5)})
    bt = S.hier_bootstrap(p, 4000, np.random.default_rng(4))
    lo, hi = S.bca_ci(p, bt); plo, phi = S.percentile_ci(bt)
    assert abs(lo - plo) < 0.1 and abs(hi - phi) < 0.1


def test_analysis_rng_reproducible_and_distinct():
    a = S.analysis_rng("33-iii|OC-6").random(3); b = S.analysis_rng("33-iii|OC-6").random(3)
    c = S.analysis_rng("33-ii|OC-2").random(3)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def test_cluster_bootstrap_matches_a5_g2_algorithm():
    """Same algorithm as A5's an4.py (clusters in first-appearance order, concatenated, mean)."""
    v = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0]); k = ["a", "a", "b", "c", "c", "c"]
    r1, r2 = np.random.default_rng(0), np.random.default_rng(0)
    got = S.cluster_bootstrap_mean(v, k, 5, r1)
    G = [np.array([1.0, 2.0]), np.array([3.0]), np.array([4.0, 5.0, 6.0])]
    exp = [np.concatenate([G[i] for i in r2.integers(3, size=3)]).mean() for _ in range(5)]
    assert np.allclose(got, exp, atol=0)
