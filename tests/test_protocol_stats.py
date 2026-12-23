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
        iv = S.intervals(S.Paired(draws), rng, B=300, procs=("hier_boot", "draw_t"), expected_draws=range(5))
        cov_b += iv[0].ci95[0] < 0 < iv[0].ci95[1]; cov_t += iv[1].ci95[0] < 0 < iv[1].ci95[1]
    assert 0.91 <= cov_t / R <= 0.98 and 0.75 <= cov_b / R <= 0.93


def test_intervals_procedures_fixed_per_cell_and_missing_draw_is_an_error():
    """A10 F-4 / D-027 §1: the procedure list is given per cell, never chosen from n_draws; a missing draw raises."""
    rng = np.random.default_rng(0)
    p5 = S.Paired({d: rng.normal(size=(4, 3)) for d in range(5)})
    p4 = S.Paired({d: rng.normal(size=(4, 3)) for d in range(4)})
    p3 = S.Paired({d: rng.normal(size=(4, 3)) for d in range(3)})
    P5 = ("hier_boot", "draw_t"); P3 = ("two_stage", "draw_t")
    assert [i.procedure for i in S.intervals(p5, rng, B=200, procs=P5, expected_draws=range(5))] == list(P5)
    iv3 = S.intervals(p3, rng, B=200, procs=P3, expected_draws=range(3))
    assert [i.procedure for i in iv3] == list(P3) and iv3[1].df == 2 and iv3[0].boot is not None
    with pytest.raises(ValueError, match="missing draw"):
        S.intervals(p4, rng, B=200, procs=P5, expected_draws=range(5))          # 4 of 5 draws: error, not two_stage
    with pytest.raises(ValueError):
        S.intervals(p5, rng, B=200, expected_draws=range(5))                    # no procedure list
    with pytest.raises(ValueError):
        S.intervals(p5, rng, B=200, procs=P5)                                   # no expected draws
    with pytest.raises(ValueError, match="unbalanced"):
        S.intervals(S.Paired({0: np.zeros((2, 3)), 1: np.zeros((2, 2))}), rng, B=50, procs=P3, expected_draws=[0, 1])
    # BlockRatio: block7 + block28 + draw_t (df 2), draw_t on the per-draw estimates
    br = S.BlockRatio({d: (np.full((4, 366), 0.01 * (d + 1)), np.ones((4, 366))) for d in range(3)})
    ivb = S.intervals(br, rng, B=100, procs=("block7", "block28", "draw_t"), expected_draws=range(3))
    assert [i.procedure for i in ivb] == ["block7", "block28", "draw_t"] and ivb[2].df == 2
    assert np.isclose(ivb[2].estimate, 2.0) and np.isclose(ivb[2].ci95[0], 2.0 - 4.303 * 1.0 / np.sqrt(3), atol=1e-3)


def test_two_stage_one_seed_vector_per_draw_coverage():
    """A7 B-2 (a) / D-027 §8: with a run-level (draw, seed) component shared by all windows, resampling seeds per
    window under-covers; one seed vector per draw restores it. 3 draws x 12 windows x 10 seeds, no draw effect."""
    rng = np.random.default_rng(7); R = 200; cov = 0
    for _ in range(R):
        p = S.Paired({d: rng.normal(0, 0.3, (1, 10)) + rng.normal(0, 0.15, (12, 10)) for d in range(3)})
        lo, hi = S.intervals(p, rng, B=400, procs=("two_stage",), expected_draws=range(3))[0].ci95
        cov += lo < 0 < hi
    assert cov / R >= 0.88                                                      # per-window seeds gave 0.66 (A7)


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


# --------------------------------------------------------------- D-023 P-8 / D-026 §1: 33-i 7- and 28-day blocks
def test_block_assignment_and_sums():
    assert S.block_of_day([0, 6, 7, 357, 363, 364, 365]).tolist() == [0, 0, 1, 51, 51, 51, 51]
    assert S.block_of_day([0, 27, 28, 335, 336, 363, 364, 365], 28).tolist() == [0, 0, 1, 11, 12, 12, 12, 12]
    assert S.n_blocks(7) == 52 and S.n_blocks(28) == 13
    x = np.ones(366 * 1440); m = np.ones_like(x, bool); m[:1440] = False            # day 0 masked
    b = S.block_sums(x, m, block_days=7)
    assert len(b) == 52 and b[0] == 6 * 1440 and b[1] == 7 * 1440 and b[51] == 9 * 1440 and b.sum() == 365 * 1440
    b28 = S.block_sums(x, m, block_days=28)
    assert len(b28) == 13 and b28[0] == 27 * 1440 and b28[12] == 30 * 1440
    d = S.block_sums(x, m)
    assert len(d) == 366 and d[0] == 0 and d[1] == 1440


def test_block_ratio_hand_and_pairing():
    # 2 draws x 2 seeds x 366 days; D = 1 every day, N = 4 -> every run value 25 %, both CIs degenerate at 25
    D = np.ones((2, 366)); N = np.full((2, 366), 4.0)
    br = S.BlockRatio({0: (D, N), 1: (D, N)})
    assert np.allclose(br.run_values(), 25.0) and br.estimate() == 25.0
    ivs = S.block_intervals(br, np.random.default_rng(0), B=200)
    assert [iv.procedure for iv in ivs] == ["block7", "block28"]
    assert all(np.allclose(iv.ci95, 25.0) and iv.boot is not None for iv in ivs)
    bl = br.blocked(28)[0]
    assert bl[0].shape == (2, 13) and bl[0][0, 12] == 30 and bl[0].sum() == 2 * 366
    # pairing: a pure day effect common to the seeds is resampled jointly
    rng = np.random.default_rng(1); eff = rng.normal(0, 1, 366)
    br2 = S.BlockRatio({0: (np.vstack([eff, eff]), np.ones((2, 366)))})
    assert S.block_bootstrap(br2, 500, rng, 7).std() > 0 and np.isclose(br2.estimate(), 100 * eff.sum() / 366)
    # from_runs: masked ticks drop out of numerator and denominator
    n = 366 * 1440; ca = np.full(n, 2.0); cb = np.full(n, 1.0); cn = np.full(n, 4.0); msk = np.ones(n, bool)
    ca[:100] = 50.0; msk[:100] = False
    fr = S.BlockRatio.from_runs({(0, 0): (ca, cb, cn, msk), (0, 1): (ca, cb, cn, msk)})
    assert np.allclose(fr.run_values(), 25.0)
    # descriptive autocorrelations (D-026 §1 (2)): AR(1) 0.8 -> lag 1 near 0.8, lag 28 near 0
    e = np.empty(366); e[0] = 0
    for k in range(1, 366):
        e[k] = 0.8 * e[k - 1] + rng.normal()
    ac = S.BlockRatio({0: (e[None] / 100, np.ones((1, 366)))}).autocorr()
    assert 0.65 < ac[1] < 0.9 and abs(ac[28]) < 0.25


def _ar_days(rng, rho, s=1.0, ns=10):
    e = np.empty(366); e[0] = rng.normal()
    for k in range(1, 366):
        e[k] = rho * e[k - 1] + rng.normal() * np.sqrt(1 - rho ** 2)
    return s * (e[None, :] + 0.3 * rng.normal(size=(ns, 366)))


def test_block_ci_coverage_under_day_correlation():
    """AR(1) day effects (rho 0.8) shared by the seeds of a draw; truth 0. Pins the measured behaviour
    (scratchpad a5p4/block_cov_d026.txt): 7-day blocks under-cover, 28-day blocks are closer to nominal, and the
    'both procedures' rule (the wider interval) is at least as good as either."""
    rng = np.random.default_rng(20261223); R = 150; c7 = c28 = cboth = 0
    for _ in range(R):
        br = S.BlockRatio({d: (_ar_days(rng, 0.8) / 100, np.ones((10, 366))) for d in range(3)})
        i7, i28 = S.block_intervals(br, rng, B=400)
        a, b = i7.ci95[0] < 0 < i7.ci95[1], i28.ci95[0] < 0 < i28.ci95[1]
        c7 += a; c28 += b; cboth += a or b
    assert 0.70 <= c7 / R <= 0.92 and c28 / R >= c7 / R and cboth / R >= c28 / R
