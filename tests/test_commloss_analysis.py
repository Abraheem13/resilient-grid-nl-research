"""The study's statistics (plan sections 7 and 10) on made-up numbers with known answers."""
import json
import pathlib

import numpy as np
import pytest

from cvvbench.commloss import analysis as A

SETTINGS = np.array([(1.0, 60.0), (0.7, 60.0), (0.2, 1440.0), (0.0, 60.0)])
WEEKS = np.array([3, 8, 13, 18, 23, 28, 33, 38, 43, 48])


def fake(pv, seed, effect=-0.001, names=("hold", "unity", "best", "aware"), noise=1e-5, weeks=WEEKS):
    w, c, g = (x.ravel() for x in np.meshgrid(weeks, np.arange(3), np.arange(4), indexing="ij"))
    rng = np.random.default_rng([int(10 * pv), seed])
    base = 0.02 + 0.001 * np.sin(w) + 0.002 * c + 0.003 * (3 - g)
    add = {"hold": 0.004 * (g > 0), "unity": 0.01 * (g > 0), "best": 0.0, "aware": effect}
    j = np.stack([base + add[n] + noise * rng.standard_normal(len(w)) for n in names])
    return dict(names=np.array(names), week=w, cfg_true=c, cfg_cmd=c, group=g, settings=SETTINGS, lock="None",
                j_eval=j, loss_kw=j * 900, any_viol=np.zeros_like(j), ref_j_eval=np.tile(base - 0.003, (len(names), 1)))


def pooled(effect=-0.001, seeds=(0, 1), **kw):
    return A.pool([(pv, s, fake(pv, s, effect, **kw)) for pv in (1.0, 1.5) for s in seeds])


def test_primary_set_leaves_out_the_limiting_cases_and_pools_both_pv_scales():
    d = pooled()
    m = A.primary_mask(d)
    assert set(d["settings"][d["group"][m], 0]) == {0.7, 0.2}
    r = A.primary(d, "aware", ["hold", "unity", "best"], [], "loss", {})
    assert r["n_cells"] == 2 * 2 * 3 and r["n_weeks"] == 10 and r["n_seeds"] == 2 and r["pv"] == [1.0, 1.5]
    assert len(r["comparisons"]) == 9                                       # one family: 3 baselines x 3 endpoints
    # a huge change in the limiting cases leaves the primary result alone
    e = pooled()
    e["j_eval"][0, ~m] += 100.0
    assert A.primary(e, "aware", ["hold"], [], "loss", {})["comparisons"]["hold/j_eval"]["diff"] == pytest.approx(
        A.primary(d, "aware", ["hold"], [], "loss", {})["comparisons"]["hold/j_eval"]["diff"])


def test_known_difference_units_and_verdicts():
    d = pooled(effect=-0.001)
    delta = {"j_eval": 0.5, "loss_kw": 0.5, "any_viol": 0.01}
    r = A.primary(d, "aware", ["best"], [], "loss", delta)
    j = r["comparisons"]["best/j_eval"]
    assert j["diff"] == pytest.approx(-1.0, abs=0.01) and j["verdict"] == "win" and j["weeks_better"] == 10
    assert r["comparisons"]["best/any_viol"]["verdict"] == "tie" and r["dominance"]["best"] == "dominates"
    big = A.primary(d, "aware", ["best"], [], "loss", {**delta, "j_eval": 2.0})["comparisons"]["best/j_eval"]
    assert big["verdict"] == "tie"                                          # significant but below the smallest effect
    up = A.primary(pooled(effect=0.001), "aware", ["best"], [], "loss", delta)
    assert up["comparisons"]["best/j_eval"]["verdict"] == "loss" and up["dominance"]["best"] == "is dominated"
    assert j["not_worse"] and big["not_worse"] and not up["comparisons"]["best/j_eval"]["not_worse"]
    none = A.primary(d, "aware", ["best"], [], "loss", {})
    assert none["comparisons"]["best/j_eval"]["verdict"] == "not set" and none["dominance"]["best"] == "not set"


def test_a_win_needs_both_intervals_and_the_adjusted_p():
    r = dict(diff=-1.0, lo=-1.5, hi=-0.5, t_lo=-1.6, t_hi=-0.4, p_holm=0.01)
    assert A.verdict(r, 0.2) == "win"
    assert A.verdict({**r, "t_hi": 0.1}, 0.2) == "inconclusive"
    assert A.verdict({**r, "hi": 0.1}, 0.2) == "inconclusive"
    assert A.verdict({**r, "p_holm": 0.06}, 0.2) == "inconclusive"
    assert A.verdict({**r, "diff": -0.1}, 0.2) == "inconclusive"


def test_holm_and_t_interval_against_references():
    from scipy import stats
    assert np.allclose(A.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    x = np.random.default_rng(1).normal(0.3, 1.0, 10)
    ref = stats.ttest_1samp(x, 0).confidence_interval(0.95)
    assert np.allclose(A.week_t(np.stack([x - 0.1, x + 0.1], 1)), (ref.low, ref.high))


def test_two_stage_bootstrap_width_and_p():
    rng = np.random.default_rng(2)
    D = rng.normal(0.0, 1.0, (10, 1)) + rng.normal(0.0, 0.01, (10, 5))
    r = A.two_stage(D)
    assert (r["hi"] - r["lo"]) == pytest.approx(2 * 1.96 * D.mean(1).std() / np.sqrt(10), rel=0.12)
    one = A.two_stage(D[:, :1])                                             # one seed: plain week bootstrap
    assert one["n_seeds"] == 1 and one["lo"] < one["diff"] < one["hi"]
    assert A.two_stage(np.full((10, 2), -1.0))["p"] == pytest.approx(2 / 10001)
    s = A.two_stage(D - D.mean())                                          # p and interval agree by construction
    assert (s["p"] < 0.05) == (s["lo"] > 0 or s["hi"] < 0)
    # seed noise alone widens the interval of the two-stage scheme
    noisy = np.tile(rng.normal(0, 1, 5), (10, 1))
    q = A.two_stage(noisy)
    assert q["hi"] - q["lo"] > 0.1


def test_unbalanced_design_raises():
    z = fake(1.0, 0)
    for k in ("week", "cfg_true", "cfg_cmd", "group"):
        z[k] = z[k][:-2]
    for k in ("j_eval", "loss_kw", "any_viol", "ref_j_eval"):
        z[k] = z[k][:, :-2]
    with pytest.raises(ValueError, match="unbalanced"):
        A.primary(A.pool([(1.0, 0, z)]), "aware", ["hold"], [], "loss", {})
    with pytest.raises(ValueError, match="unbalanced"):                     # the same seed given twice
        A.primary(A.pool([(1.0, 0, fake(1.0, 0)), (1.0, 0, fake(1.0, 0))]), "aware", ["hold"], [], "loss", {})


def test_methods_missing_in_one_file_are_dropped_and_named():
    d = A.pool([(1.0, 0, fake(1.0, 0)), (1.5, 0, fake(1.5, 0, names=("hold", "aware")))])
    assert d["names"] == ["hold", "aware"] and d["dropped"] == ["best", "unity"]


def test_per_cell_room_and_gap():
    d = pooled(effect=-0.001)
    c = A.per_cell(d, "aware", ["hold", "unity", "best"])
    assert c["n_primary"] == 12 and len(c["lowest"]) == 24 and c["lowest_counts"]["aware"] == 12
    assert c["below_proposed"] == {"hold": 0, "unity": 0, "best": 0}
    r = A.room(d)
    # reference: hold at availability 1 on the same week, topology, PV scale and seed
    a = d["settings"][d["group"], 0]
    J = d["j_eval"][0] * 1e3
    assert r["hold"]["diff"] == pytest.approx(J[(a > 0) & (a < 1)].mean() - J[a >= 1].mean())
    g = A.gap_closure(d, "aware", ["hold", "unity", "best"])
    assert g["best_baseline"] == "best" and g["closed_percent"] == pytest.approx(100 / 3, abs=0.5)


def test_settings_file_has_every_endpoint_of_every_task():
    s = A.load_settings(pathlib.Path(__file__).resolve().parents[1])
    for task in ("loss", "pcc0", "pccreq"):
        assert tuple(s["smallest_effect"][task]) == A.endpoints(task)
    assert {"proposed", "primary_tasks", "eval_seeds", "professor_approval"} <= set(s)
    json.dumps(s)


def test_one_week_gives_no_interval_and_no_small_p():
    r = A.primary(A.pool([(1.0, 0, fake(1.0, 0, weeks=[3]))]), "aware", ["best"], [], "loss", {"j_eval": 0.1, "loss_kw": 0.1, "any_viol": 0.1})
    j = r["comparisons"]["best/j_eval"]
    assert j["p"] == 1.0 and j["lo"] == float("-inf") and j["verdict"] == "inconclusive"


def test_fit_check_names_a_rule_that_loses_to_its_own_special_case():
    # the numbers of the first full run (2026-12-31), which led to the logarithmic time scale
    bad = A.fit_check({"unity": 0.32888, "hold": 0.16009, "hold_timeout": 0.16763})
    assert [b[:2] for b in bad] == [("hold", "hold_timeout")] and bad[0][2] == pytest.approx(0.0471, abs=1e-3)
    assert A.fit_check({"hold": 0.16009, "hold_timeout": 0.16040, "aware": 0.1}) == []


def test_nested_pairs_name_registered_methods():
    pytest.importorskip("torch")
    from cvvbench.commloss import policies as P
    assert {n for ab in A.NESTED for n in ab} <= set(P.ALL_METHODS)
