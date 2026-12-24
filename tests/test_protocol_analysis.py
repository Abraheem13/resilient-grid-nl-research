"""Analysis driver end to end on synthetic runs with known truth (A10 B-1 item 3; D-027)."""
import numpy as np
import pytest

from cvvbench.protocol import analysis as A
from cvvbench.protocol import outcomes as O
from cvvbench.protocol import stats as S

import synth_runs as SR

CFG = A.load_config()
B = 999                    # bootstrap p >= 1/(B+1): B must allow 12 x p <= 0.05 for Holm


def run(data, tun=None, b=None, **kw):
    an = A.Analysis(data, CFG, tun or SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=b or B, **kw)
    return an, an.run()


def f2(out):
    return {(t.cell if isinstance(t, O.Contrast) else t["cell"], O.test_key(t)[3]): t for t, _ in out["F2"]}


def test_config_from_thresholds_and_constants_equal():
    assert {k: len(v) for k, v in CFG["rosters"].items()} == dict(F2=12, F3=4, F4=20, F5=35, E=5)
    assert A.check_constants() == []
    assert CFG["procedures"]["MV-mix:background"] == [("block7", None), ("block28", None), ("draw_t", 2)]
    th = __import__("yaml").safe_load((A.manifest.PREREG / "thresholds.yaml").read_text())
    th["families"]["F2"] = th["families"]["F2"][:-1]
    with pytest.raises(ValueError, match="holm_sizes"):
        A.load_config(th)                                                # any other roster is refused
    th = __import__("yaml").safe_load((A.manifest.PREREG / "thresholds.yaml").read_text())
    th["statistics"]["comparator_set"]["33-iii"].append("N3")
    with pytest.raises(ValueError, match="comparator_set"):
        A.load_config(th)
    th = __import__("yaml").safe_load((A.manifest.PREREG / "thresholds.yaml").read_text())
    th["statistics"]["tost"]["abs_margin_pct_Jnc"] = 0.3
    assert [m[0] for m in A.check_constants(th)] == ["TIE_ABS"]


def test_no_gap_gives_T_everywhere_and_full_rosters():
    an, out = run(SR.make(CFG, rng=np.random.default_rng(1)))
    assert len(out["F2"]) == 12 and len(out["F3"]) == 4 and len(out["F4"]) == 20 and len(out["F5"]) == 35
    codes = {k: (t.code if isinstance(t, O.Contrast) else t["code"]) for k, t in f2(out).items()}
    assert all(v == "T" for (c, k), v in codes.items() if k == "tost"), codes
    assert all(v == "NI" for (c, k), v in codes.items() if k == "vm_ni"), codes
    mv = [t for t, _ in out["F2"] if isinstance(t, O.Contrast) and t.cell.startswith("MV-mix")]
    assert all("3 schedule draws; draw-level t, df 2" in t.flags and "conditional on the drawn schedules" in t.flags for t in mv)
    c33i = next(t for t, _ in out["F2"] if isinstance(t, O.Contrast) and t.cell == "33-i")
    assert [i.procedure for i in c33i.cost] == ["block7", "block28", "draw_t"] and c33i.cost[2].df == 2
    assert all(t["code"] == "no difference shown" for t, _ in out["F4"])
    assert out["wording_ofo_droop"]["MV-mix"].startswith("trade-off")


def test_true_gain_true_harm_and_vm_harm():
    d = {("33-ii", "N3"): -0.6, ("33-iii", "N3"): +1.0}
    vm = {("MV-mix:ii", "N3"): +3.0}
    an, out = run(SR.make(CFG, delta=d, vm_delta=vm, rng=np.random.default_rng(2)))
    t = f2(out)
    assert t[("33-ii", "tost")].code == "exceeds prediction" and t[("33-ii", "tost")].audit      # gain: audited
    assert any("item 9" in f for f in t[("33-ii", "tost")].flags)
    assert t[("33-iii", "tost")].code == "L"                                                       # harm
    assert t[("MV-mix:ii", "tost")].code == "L" and t[("MV-mix:ii", "vm_ni")]["code"] == "harm"     # VM harm
    assert t[("33-i", "tost")].code == "T"


def test_ofo_beats_droop_wording():
    d = {(mc, "B1"): +1.0 for mc in A.MATRIX_CELL}
    an, out = run(SR.make(CFG, delta=d, rng=np.random.default_rng(3)))
    f4 = {(t["cell"], t["arm"], t["vs"], t["metric"]): t["code"] for t, _ in out["F4"]}
    assert all(f4[(mc, "B0", "B1", "cost")] == "W" for mc in A.MATRIX_CELL if mc != "33-ii-T5")
    assert out["wording_ofo_droop"]["MV-mix"] == O.OFO_DROOP and out["wording_ofo_droop"]["33-i"] == O.OFO_DROOP


def test_missing_draw_is_an_error_and_failed_runs_follow_the_rule():
    with pytest.raises(ValueError, match="missing"):
        run(SR.make(CFG, drop={("33-ii", "N3"): [(4, s) for s in range(10)]}))
    lost = SR.make(CFG, fail={("33-ii", "N3"): [(4, s, "SOLVER_FAIL") for s in range(10)]}, rng=np.random.default_rng(4))
    an, out = run(lost)
    assert f2(out)[("33-ii", "tost")].code == "inconclusive (run failures: 10)"
    assert f2(out)[("33-ii", "vm_ni")]["code"] == "inconclusive (run failures: 10)"
    one = SR.make(CFG, fail={("33-iii", "N3"): [(1, 3, "ESTIMATOR_FAIL")], ("33-iii", "B4"): [(0, 0, "CERT_BREACH")]},
                  rng=np.random.default_rng(5))
    an, out = run(one)
    c = f2(out)[("33-iii", "tost")]
    assert c.code == "T" and any("1 (draw, seed) pairs" in f for f in c.flags)        # dropped pairwise, printed
    b4 = next(t for t, _ in out["F5"] if t["cell"] == "33-iii" and t["arm"] == "B4")
    assert b4["code"] == "not shown (certificate breach)"
    comp = an.comparator["33-iii"]
    bad = SR.make(CFG, fail={("33-iii", comp): [(d, s, "SOLVER_FAIL") for d in range(5) for s in range(2)]},
                  rng=np.random.default_rng(6))
    an, out = run(bad)                                                    # comparator fails 20 %: every contrast
    assert f2(out)[("33-iii", "tost")].code.startswith("inconclusive (run failures")


def test_n3_ranked_first_in_tuning_is_never_the_comparator():
    an, out = run(SR.make(CFG, rng=np.random.default_rng(7)), SR.tuning(CFG, first="N3"))
    assert set(an.comparator.values()) <= {"B0", "B1", "B2", "B3", "B4", "B5", "B6", "B9", "B10"}
    assert an.comparator["33-ii"] == "B0" and "N3" not in an.comparator.values()
    an2 = A.Analysis(SR.make(CFG), CFG, SR.tuning(CFG, scores={"33-iii": {"B5": 0.5}}), SR.CEILINGS,
                     entropy=S.STATS_ENTROPY, B=B)
    assert an2.comparator["33-iii"] == "B5"
    an3 = A.Analysis(SR.make(CFG), CFG, SR.tuning(CFG, scores={"33-iii": {"B3": 0.1, "B9": 1.5, "B10": 1.5}}), SR.CEILINGS,
                     entropy=S.STATS_ENTROPY, B=B, escalated=("33-iii",))          # D-027 §9: F- in an escalated cell
    assert an3.comparator["33-iii"] == "B3"
    for t, _ in out["F2"]:
        if isinstance(t, O.Contrast):
            assert set(t.vs_R) == set(CFG["comparator_set"][A.MATRIX_CELL[t.cell]])   # reference set from the yaml


def test_s_all_marks_on_synthetic_cell():
    an = A.Analysis(SR.make(CFG, delta={("33-iii", "B5"): -1.0}, rng=np.random.default_rng(8)), CFG, SR.tuning(CFG),
                    SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B)
    m = an.s_all("33-iii")
    assert m["B5"] == "best" and m["U1"] == m["B7"] == "reference" and m["B8_30min"] == "reference"


def test_abstract_counts_from_the_driver():
    an, out = run(SR.make(CFG, delta={("33-iii", "N3"): +1.0}, rng=np.random.default_rng(9)))
    r = out["abstract"]
    assert r["a"] + r["b"] + r["c"] == 6 and r["m1"] + r["m2"] + r["m3"] == 6 and r["c"] >= 1


# --------------------------------------------------------------- 2026-12-24: tuning input; complete Tab. S-ALL
def test_tuning_from_record_ranks_by_the_cells_own_family():
    rec = SR.record(CFG, terms={("case33bw", "B5"): dict(m_ii=0.1), ("case33bw", "B4"): dict(m_iii=0.2, VM=99.0),
                                ("case33bw", "B2"): dict(m_i=0.3),
                                ("mvrural_x2", "B6"): dict(m_i=0.0, m_ii=2.0, m_iii=2.0),      # mean 1.33: not best
                                ("mvrural_x2", "B1"): dict(m_i=0.6, m_ii=0.6, m_iii=0.6),      # mean 0.6: best
                                ("case33bw", "N3"): dict(m_i=-5, m_ii=-5, m_iii=-5)})
    tun = A.tuning_from_record(rec)
    an = A.Analysis(SR.make(CFG), CFG, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    assert an.comparator == {"33-ii": "B5", "33-iii": "B4", "33-i": "B2", "MV-mix": "B1"}     # no VM penalty (B4)
    assert an.excess("MV-mix:background", "B1") == 0.6 and an.excess("33-ii", "B5") == 0.1
    tun2 = A.tuning_from_record(SR.record(CFG, terms={("case33bw", "B5"): dict(m_ii=0.1)}, infeasible=("B5",)))
    assert tun2["33-ii"]["B5"]["infeasible"]
    an2 = A.Analysis(SR.make(CFG), CFG, tun2, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    assert an2.comparator["33-ii"] != "B5"                               # infeasible: excluded, not an error
    bad = SR.record(CFG); del bad["case33bw"]["arms"]["B3"]["selection"]["terms"]["m_ii"]
    with pytest.raises(ValueError, match="lacks"):
        A.tuning_from_record(bad)
    nob0 = SR.record(CFG); del nob0["case33bw"]["arms"]["B0"]
    with pytest.raises(ValueError, match="no tuning score"):
        A.Analysis(SR.make(CFG), CFG, A.tuning_from_record(nob0), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)


def _extras(arms):
    v = {a: 100.0 + i for i, a in enumerate(sorted(arms))}
    return {k: {"*": dict(v)} for k in A.NOT_IN_RUN_TABLES}


def test_s_all_full_every_metric_every_cell():
    data = SR.make(CFG, sec_delta={("33-ii", "B5"): -0.5}, rng=np.random.default_rng(11))
    an = A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    arms = {a for mc in A.MATRIX_CELL for a in data.arms(mc)}
    with pytest.raises(ValueError, match="no data"):
        an.s_all_column("33-ii", "mult_adds")                            # not in the run tables: must be passed
    t = an.s_all_full(_extras(arms), cells=["33-ii", "33-i", "MV-mix:background"])
    assert set(t["33-ii"]) == set(A.SALL_METRICS)
    for m in ("J_rev", "T_eps", "J_ss"):
        assert t["33-ii"][m]["marks"]["B5"] == "best", m
        assert t["33-ii"][m]["marks"]["U1"] == "reference" and t["33-ii"][m]["direction"] == "lower"
    assert t["33-ii"]["J_mix"]["note"] == "not defined in this cell" and t["33-i"]["J_mix"]["marks"]
    assert t["33-i"]["J_rev"]["note"] == "not defined in this cell"
    assert t["33-ii"]["n_box"]["marks"] == {} and t["33-ii"]["wall_p99"]["marks"] == {}       # reported, never marked
    assert t["33-ii"]["mult_adds"]["marks"]["B0"] == "best"                                   # exact ranking
    cpu = t["33-ii"]["wall_median"]["marks"]
    assert sum(v.startswith("joint best") for v in cpu.values()) >= 2                        # 10 % band
    assert [i.procedure for i in an._metric_intervals("MV-mix:background", "B2", "B4", ("day", "VI"))] == \
        ["block7", "block28", "draw_t"]


def test_s_all_draw_rule_fr_section_7():
    """FR_ruling_B24_B25 §7 item 2: 'n of N draws' printed; marked only with equal draw sets and n >= 3."""
    data = SR.make(CFG, sec_delta={("33-ii", "B5"): -0.5}, rng=np.random.default_rng(12))
    an = A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    full = an.s_all_column("33-ii", "J_rev")
    assert full["marks"]["B5"] == "best" and full["draws"]["B5"] == "5 of 5 draws"
    for k, r in data.runs[("33-ii", "B5")].items():                     # B5 has no repeat window in draw 4
        if k[0] == 4:
            for w in data.win[(r["run_id"], "33-ii")]:
                w["first"] = True
    col = A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).s_all_column("33-ii", "J_rev")
    assert col["draws"]["B5"] == "4 of 5 draws" and col["draws"]["B0"] == "5 of 5 draws"
    assert col["marks"] == {} and col["note"].endswith("unmarked: unequal or < 3 draws")
    # a whole draw lost through failed runs (D-027 §4) follows the same path
    lost = SR.make(CFG, fail={("33-iii", "B4"): [(2, s, "SOLVER_FAIL") for s in range(10)]}, rng=np.random.default_rng(13))
    c = A.Analysis(lost, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).s_all_column("33-iii", "VM")
    assert c["draws"]["B4"] == "4 of 5 draws" and c["marks"] == {} and "unmarked" in c["note"]
    # only 2 draws in the cell
    cfg2 = dict(CFG, draws=dict(CFG["draws"], **{"33-iii": [0, 1]}))
    two = SR.make(cfg2, delta={("33-iii", "B5"): -1.0}, rng=np.random.default_rng(14))
    c2 = A.Analysis(two, cfg2, SR.tuning(cfg2), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).s_all_column("33-iii", "cost")
    assert c2["draws"]["B5"] == "2 of 2 draws" and c2["marks"] == {} and "unmarked" in c2["note"]


# -------------------------------------------------- 2026-12-24: zero variance, empty metrics, ordinary ties
def test_zero_violation_minutes_everywhere_through_the_driver():
    """The expected real case: 0 VM and 0 VI for every arm in every run (se = 0 in the draw-level t)."""
    data = SR.make(CFG, vm_base=0.0, vm_noise=0.0, delta={(mc, "B1"): +1.0 for mc in A.MATRIX_CELL},
                   rng=np.random.default_rng(21))
    an, out = run(data, b=2999)        # bootstrap NI p >= 2/(B+1): F5 (35 tests) needs B >= 1,400 under Holm
    t = f2(out)
    assert all(t[(c, "vm_ni")]["code"] == "NI" and O.IDENTICAL in t[(c, "vm_ni")]["flags"] for c in O_SLOTS)
    assert all(t[(c, "tost")].code == "T" and any(O.IDENTICAL in f for f in t[(c, "tost")].flags) for c in O_SLOTS)
    vm4 = [x for x, _ in out["F4"] if x["metric"] in ("VM", "VI")]
    assert all(x["code"] == "no difference shown" and x["all_zero"] and x["p"] == 1.0 for x in vm4)
    assert all(x["code"] == "NI" for x, _ in out["F5"])
    ab = out["abstract"]
    assert (ab["a"], ab["m1"], ab["v"], ab["r"]) == (6, 6, 0, 0) and ab["vm_clause"] == "Violation-minutes were non-inferior."
    assert ab["droop_clause"].endswith("violation-minutes fell in none.")
    assert out["wording_ofo_droop"]["33-i"].endswith("the claim rests on cost alone)")
    col = an.s_all_column("33-ii", "VM")
    nonref = [v for v in col["marks"].values() if v != "reference"]
    assert len(set(nonref)) == 1 and nonref[0] == f"joint best ({len(nonref)} of {len(nonref)})"   # no "best"


O_SLOTS = ("33-i", "33-ii", "33-iii", "MV-mix:background", "MV-mix:ii", "MV-mix:iii")


def test_cell_without_repeat_windows_and_missing_repeat_data():
    data = SR.make(CFG, rng=np.random.default_rng(22))
    for (rid, mc), ws in data.win.items():
        if mc == "MV-mix:iii":
            for w in ws:
                w["first"] = True                                        # like the timing draw: 12 first events
    an = A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    for m in ("J_rev", "T_eps", "T_eps_censored_fraction"):
        assert an.s_all_column("MV-mix:iii", m)["note"] == A.NO_REPEATS
    for (rid, mc), ws in data.win.items():
        if mc == "33-ii":
            for w in ws:
                w["T_eps"] = None                                        # repeats exist, data missing: still raises
    with pytest.raises(ValueError, match="no data"):
        A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).s_all_column("33-ii", "T_eps")


def test_ordinary_ties_b7_equals_u1_n3_equals_comparator():
    """B7 (L = 0) identical to U1; N3 identical to its comparator (B0 here, so N3 - C and N3 - B0 coincide)."""
    data = SR.make(CFG, rng=np.random.default_rng(23))
    SR.tie(data, "33-ii", "B7", "U1", cost_only=True)
    for mc in ("33-iii", "MV-mix:ii", "33-i"):
        SR.tie(data, mc, "N3", "B0")
    an, out = run(data)
    assert set(an.comparator.values()) == {"B0"}
    t = f2(out)
    for mc in ("33-iii", "MV-mix:ii", "33-i"):
        c = t[(mc, "tost")]
        assert c.code == "T" and any(O.IDENTICAL in f for f in c.flags) and O.IDENTICAL in t[(mc, "vm_ni")]["flags"]
        assert not c.escalation and not c.audit                          # Δ = 0 is not "below every arm of C-"
    b7 = next(x for x, _ in out["F4"] if x["arm"] == "B7")
    assert b7["code"] in ("W", "L", "no difference shown")
    m = an.s_all("33-ii")
    assert m["B7"] == m["U1"] == "reference"


def test_arm_with_every_run_failed_and_tuning_ties():
    allfail = SR.make(CFG, fail={("33-ii", "N3"): [(d, s, "SOLVER_FAIL") for d in range(5) for s in range(10)]},
                      rng=np.random.default_rng(24))
    an, out = run(allfail)
    t = f2(out)
    assert t[("33-ii", "tost")].code == "inconclusive (run failures: 50)"
    assert t[("33-ii", "vm_ni")]["code"] == "inconclusive (run failures: 50)"
    f3 = [x for x, _ in out["F3"] if "N3" in (x["arm"], x["vs"])]
    assert all(x["code"].startswith("inconclusive (run failures") for x in f3)
    assert out["abstract"]["b"] >= 1 and not out["holm_resolution"]["ok"] and out["holm_resolution"]["needed"]["F5"] == 1399
    tie = SR.tuning(CFG, scores={"33-iii": {"B4": 0.5, "B2": 0.5}})        # equal J: the C- order decides
    assert A.Analysis(SR.make(CFG), CFG, tie, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).comparator["33-iii"] == "B2"
