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
    assert f2(out)[("33-ii", "tost")].code == "inconclusive (run failures: N3, 10)"
    assert f2(out)[("33-ii", "vm_ni")]["code"] == "inconclusive (run failures: N3, 10)"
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
    no_b5 = SR.make(CFG, omit_arms={c: ("B5",) for c in A.FEEDER_CELLS["case33bw"] + A.FEEDER_CELLS["mvrural_x2"]})
    an2 = A.Analysis(no_b5, CFG, tun2, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
    assert an2.comparator["33-ii"] != "B5"                               # infeasible: excluded, not an error
    with pytest.raises(ValueError, match="has evaluation runs"):          # no rows by rule (launcher = analysis)
        A.Analysis(SR.make(CFG), CFG, tun2, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99)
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
    assert (ab["a"], ab["m1"], ab["v"], ab["r"]) == (6, 6, 0, 0) and ab["vm_clause"] == "Violation-minutes: non-inferior in all 6."
    assert ab["droop_clause"].endswith("violation-minutes fell in none of 6.")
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
    assert t[("33-ii", "tost")].code == "inconclusive (run failures: N3, 50)"
    assert t[("33-ii", "vm_ni")]["code"] == "inconclusive (run failures: N3, 50)"
    f3 = [x for x, _ in out["F3"] if "N3" in (x["arm"], x["vs"])]
    assert all(x["code"].startswith("inconclusive (run failures") for x in f3)
    assert out["abstract"]["b"] >= 1 and not out["holm_resolution"]["ok"] and out["holm_resolution"]["needed"]["F5"] == 1399
    tie = SR.tuning(CFG, scores={"33-iii": {"B4": 0.5, "B2": 0.5}})        # equal J: the C- order decides
    assert A.Analysis(SR.make(CFG), CFG, tie, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=99).comparator["33-iii"] == "B2"


# ------------------------------------------------------- A10 recheck N-1: the freeze binds the analysis inputs
@pytest.fixture
def frozen(monkeypatch):
    monkeypatch.setattr(A.manifest, "frozen", lambda: True)
    monkeypatch.setattr(S, "frozen_entropy", lambda: 4242)


def test_after_freeze_inputs_come_from_the_frozen_sources(frozen, tmp_path):
    from cvvbench.protocol import g2_inputs as G
    data, tun = SR.make(CFG), SR.tuning(CFG)
    an = A.Analysis(data, CFG, tun)                                   # everything from the files
    fc, fo, _, sha = G.load()
    assert an.ceilings == fc and an.entropy == 4242 and an.B == CFG["B"] == 10000
    assert an.inputs["g2"]["sha256"] == sha and an.inputs["entropy"] == "frozen"
    assert an.other == {"33-ii": (fo["33-ii"]["pooled_windows"]["mean"], fo["33-ii"]["equal_config_weights"]["mean"])}
    A.Analysis(data, CFG, tun, fc, other_weightings=fo, entropy=4242, B=10000)       # equal values are accepted
    for kw, msg in ((dict(entropy=S.STATS_ENTROPY), "entropy"), (dict(B=999), "B = 999"),
                    (dict(audits={"33-ii": "passed"}), "audit's result file")):
        with pytest.raises(A.FrozenInputError, match=msg):
            A.Analysis(data, CFG, tun, **kw)
    with pytest.raises(A.FrozenInputError, match="ceilings differ"):
        A.Analysis(data, CFG, tun, SR.CEILINGS)
    with pytest.raises(A.FrozenInputError, match="other weightings"):
        A.Analysis(data, CFG, tun, other_weightings={"33-ii": (0.5,)})
    p = tmp_path / "g2.yaml"; p.write_text(G.PATH.read_text())
    with pytest.raises(A.FrozenInputError, match="only"):
        A.Analysis(data, CFG, tun, g2_file=p)


def test_before_freeze_none_reads_the_file():
    an = A.Analysis(SR.make(CFG), CFG, SR.tuning(CFG), entropy=S.STATS_ENTROPY, B=B)
    assert an.ceilings["33-ii"]["mean"] == pytest.approx(0.187, abs=5e-4) and an.inputs["g2"]["path"]


# ------------------------------------------------- escalation from the point-form rule, never an argument (N-1)
ESC = {"33-iii": ["B3", "B9", "B10"]}


def test_escalation_follows_from_the_rule_and_prints_the_r_contrast():
    d = {("33-iii", "N3"): -1.0}
    tun = SR.tuning(CFG, scores={"33-iii": {"B3": 0.1, "B9": 1.5, "B10": 1.5}})
    an = A.Analysis(SR.make(CFG, delta=d), CFG, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B)
    assert an.escalation["33-iii"]["status"].startswith("triggered, not run") and an.comparator["33-iii"] == "B0"
    an, out = run(SR.make(CFG, delta=d, extra_arms=ESC), tun)
    assert an.escalated == {"33-iii"} and an.comparator["33-iii"] == "B3" and out["comparator_R"] == {"33-iii": "B0"}
    rc = out["F2_beside"]["33-iii"]["r_comparator"]
    assert rc["vs"] == "B0" and rc["label"].startswith(A.R_LABEL)
    c = f2(out)[("33-iii", "tost")]
    assert c.vs == "B3" and set(c.vs_R) == set(CFG["comparator_set"]["escalated_cell"])
    assert any("code from the F comparator B3" in f for f in c.flags)
    with pytest.raises(ValueError, match="did not trigger"):                  # F- runs without the trigger
        A.Analysis(SR.make(CFG, delta={("33-iii", "N3"): +0.5}, extra_arms=ESC), CFG, tun, SR.CEILINGS,
                   entropy=S.STATS_ENTROPY, B=B)
    with pytest.raises(ValueError, match="have no runs"):
        A.Analysis(SR.make(CFG, delta=d, extra_arms={"33-iii": ["B3"]}), CFG, tun, SR.CEILINGS,
                   entropy=S.STATS_ENTROPY, B=B)


# -------------------------------------- FR §8.12 rank on the evaluation draws; §8.3 draw SD; §8.11 B1-1547; N-10
SL = ("33-i", "33-ii", "33-iii", "MV-mix:background", "MV-mix:ii", "MV-mix:iii")


def test_beside_rows_rank_draw_sd_bca_and_b1_1547():
    data = SR.make(CFG, delta={("33-ii", "B4"): -0.3}, extra_arms={m: [A.B1_1547] for m in SL},
                   rng=np.random.default_rng(3))
    an, out = run(data)
    b = out["F2_beside"]["33-ii"]
    assert b["eval_rank"][0]["arm"] == "B4" and b["eval_rank"][0]["rank"] == 1 and an.comparator["33-ii"] == "B0"
    assert b["eval_best"]["vs"] == "B4" and b["eval_best"]["label"].endswith(A.EVAL_BEST_LABEL)
    c = f2(out)[("33-ii", "tost")]
    assert c.vs == "B0" and any(A.EVAL_BEST_LABEL in f for f in c.flags)           # code still from B0
    for mc in SL:
        bb = out["F2_beside"][mc]
        assert bb["simulated"]["text"].startswith("measured draw SD") and np.isfinite(bb["draw_sd"])
        kinds = set(bb["bca"].values())
        assert (kinds == {"not computed (block bootstrap)"}) if mc in A.WHOLE_RUN else all(isinstance(v, tuple) for v in kinds)
    for t, _ in out["F2"]:
        if isinstance(t, O.Contrast) and t.code == "T":
            assert any(f.startswith("measured draw SD") for f in t.flags)
            assert any(f.startswith("worse under ") and f.endswith(f"of {len(t.cost)} procedures") for f in t.flags)
    bt = out["b1_1547"]
    assert set(bt["slots"]) == set(SL) and bt["clause"].startswith("the best droop within the standard's ranges gave")
    assert all(r["cost"]["label"].endswith("descriptive, outside every family") for r in bt["slots"].values())
    col = an.s_all_column("33-ii", "cost")
    assert col["marks"][A.B1_1547] == "descriptive (B1-1547)" and A.B1_1547 in col["point"]


def test_b1_1547_clause_without_rows_and_draw_sd_rule():
    an = A.Analysis(SR.make(CFG), CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B,
                    b1_1547_status={"case33bw": "B1-1547 = B1", "mvrural_x2": "B1-1547 = B1"})
    assert an.b1_1547(list(SL))["clause"] == A.B1_1547_CLAUSE["same"]
    an.b1_1547_status = {"case33bw": "rows"}
    with pytest.raises(ValueError, match="no B1_1547 runs"):
        an.b1_1547(list(SL))
    def p(sd):                                                     # per-draw means with sample SD exactly `sd`
        x = np.array([-1.0, 0.0, 1.0]) * sd
        return S.Paired({d: np.full((2, 3), v) for d, v in enumerate(x)})
    for sd, g in ((0.0, 0.0), (0.01, 0.02), (0.035, 0.05), (0.075, 0.10), (0.03, 0.02)):
        assert an.draw_sd("MV-mix:ii", p(sd))[1]["nearest"] == g, sd             # 0.01 and 0.035: ties go up
    assert an.draw_sd("MV-mix:ii", p(0.2))[1]["text"].endswith("outside the simulated range")
    assert an.draw_sd("MV-mix:ii", p(0.05))[1]["false_T"] == CFG["simulated_rates"]["false_T"]["three_draw_windows"][2]


# ---------------------------------------------- FR §8.1, §8.2, §8.6: failure-rule slots never give a number
def test_failure_rule_slots_in_abstract_and_droop_clause():
    fl = {("33-ii", "N3"): [(4, s, "SOLVER_FAIL") for s in range(10)],            # whole draw lost: failure rule
          ("33-i", "B1"): [(0, s, "SOLVER_FAIL") for s in range(10)]}
    _, out = run(SR.make(CFG, delta={("33-ii", "N3"): -0.3}, fail=fl, rng=np.random.default_rng(5)))
    ab = out["abstract"]
    assert ab["f"] == 1 and ab["failed_slots"] == ["33-ii"] and ab["classes"]["33-ii"] == "b"
    assert "33-ii" not in ab["d_cells"] and "(1 with run failures)" in ab["cost_clause"]          # §8.2: never in [d]
    c = f2(out)[("33-ii", "tost")]
    assert any(f.startswith("item 9 on 4 of 5 draws; slot under the failure rule; not counted") for f in c.flags)
    assert ab["n_d"] == 5 and ab["droop_failed_slots"] == ["33-i"] and ab["droop_clause"].endswith("of 5.")
    allb1 = {(m, "B1"): [(d, s, "SOLVER_FAIL") for d in CFG["draws"][A.MATRIX_CELL[m]] for s in range(10)] for m in SL}
    _, out2 = run(SR.make(CFG, fail=allb1, rng=np.random.default_rng(6)))
    assert out2["abstract"]["n_d"] == 0 and out2["abstract"]["droop_clause"] == "the droop comparison failed (run failures)."


# ---------------------------------------------------------- audits from the audit's result file (N-1)
def test_audit_parts_b_c_d_computed_and_only_a_from_the_file(tmp_path):
    """Item 9: (a) from the audit file (cvvbench.audits/2), (b) from arms.csv S/U, (c) from the audit runs, (d) from
    the evaluation data. Never 'passed' unless every part was done (A8 §18.1; prompt 2026-12-25 A5)."""
    import json
    delta = {("33-ii", "N3"): -0.15}                     # beats every C- arm (point (iii)); N3 above U1: (d) holds
    data = SR.make(CFG, delta=delta, rng=np.random.default_rng(5))
    acfg = dict(CFG, seeds=[10000 + i for i in range(5)])                     # branch `audit`, ids 0-4
    same = SR.make(acfg, delta=delta, rng=np.random.default_rng(55))           # the gain reproduces
    gone = SR.make(acfg, rng=np.random.default_rng(56))                        # it does not
    bud = SR.budget(CFG, over={("33-ii", "B10"): (1.0, 0.9), ("33-ii", "B9"): (1.2, 1.0)})
    p = tmp_path / "audits.json"
    p.write_text(json.dumps(dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True)})))
    _, out = run(data, audits=p, audit_data=same, arm_budget=bud)
    det, c = out["audit_detail"]["33-ii"], f2(out)[("33-ii", "tost")]
    assert out["audits"]["33-ii"] == "passed" and det["reproduces"] and det["c_audit_estimate"] < -0.1
    fl = det["b_budget_flags"]                                                  # (b): flags, never exclusion
    assert fl["B10"]["U"] == "L" and fl["B10"]["S"] == "ok" and fl["B9"]["S"] == "H" and fl["B1"] == {"text": "no estimator"}
    assert fl["B6"] == dict(S="ok", U="ok", S_ratio=1.0, U_ratio=1.0) and list(fl) == CFG["comparator_set"]["33-ii"]
    assert any(f.startswith("budget flags vs N3 (S/U, +-5 %): B0 ok/ok, B1 no estimator") and "B10 ok/L" in f
               for f in c.flags)
    pp = det["d_u1"]["per_procedure"]
    assert set(pp) == {n for n, _ in CFG["procedures"]["33-ii"]}
    assert det["d_u1"]["h"] == min(min(v["u1_half_width"], v["paired_half_width"]) for v in pp.values())   # FR §9.7
    assert all(v["ok"] and v["n3_minus_u1"] > 0 < v["u1_half_width"] for v in pp.values())
    assert "exploratory, audited)" in out["abstract"]["cost_clause"]
    # (d) fails: N3 about 0.1 below U1, U1's 95 % half-width (B_nc - U1) about 0.03
    deep = {("33-ii", "N3"): -0.3}
    _, out = run(SR.make(CFG, delta=deep, rng=np.random.default_rng(5)), audits=p, arm_budget=bud,
                 audit_data=SR.make(acfg, delta=deep, rng=np.random.default_rng(55)))
    det = out["audit_detail"]["33-ii"]
    assert out["audits"]["33-ii"] == "failed" and det["verdict"] == "defect: (d) not below U1 by more than U1's CI half-width"
    h = det["d_u1"]["h"]
    assert all(v["ok"] == (v["n3_minus_u1"] >= -h) and not v["ok"] for v in det["d_u1"]["per_procedure"].values())
    assert "exploratory; 1 audit-failed)" in out["abstract"]["cost_clause"]
    # (c) fails; (b) not reportable (a C- arm without S/U); (a) fails
    _, out = run(data, audits=p, audit_data=gone, arm_budget=bud)
    assert out["audits"]["33-ii"] == "failed" and out["audit_detail"]["33-ii"]["verdict"].startswith("defect: (c)")
    _, out = run(data, audits=p, audit_data=same, arm_budget=SR.budget(CFG, missing={("33-ii", "B6")}))
    det = out["audit_detail"]["33-ii"]
    assert out["audits"]["33-ii"] == "failed" and det["verdict"] == "defect: (b) budget flags reported"
    assert "['B6']" in det["b_note"]
    p.write_text(json.dumps(dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=False)})))
    _, out = run(data, audits=p, audit_data=same, arm_budget=bud)
    assert out["audit_detail"]["33-ii"]["verdict"] == "defect: (a) test_no_label_leak"
    # never 'passed' without every part: each missing part is named
    p.write_text(json.dumps(dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True)})))
    for kw, why in ((dict(audits=p, arm_budget=bud), "no audit runs"),
                    (dict(audit_data=same, arm_budget=bud), "part (a) not in the audit file"),
                    (dict(audits=p, audit_data=same), "part (b): no arms table")):
        _, out = run(data, **kw)
        c = f2(out)[("33-ii", "tost")]
        assert out["audits"]["33-ii"] == "not run" and any(why in f for f in c.flags), why
        assert "exploratory, not audited)" in out["abstract"]["cost_clause"]      # FR §9.6 item 2
    # the file holds part (a) only: format /1, a computed part, another key or a non-bool are refused
    for doc, m in ((dict(format="cvvbench.audits/1", audits={}), "format"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True, b_budget_flags_reported=True)}), "computed"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True, d_not_below_u1_beyond_ci=True)}), "computed"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True, c_audit_estimate=-9.0)}), "computed"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak="yes")}), "exactly"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True, note="x")}), "exactly"),
                   (dict(format=A.AUDIT_FORMAT, audits={"33-x": dict(a_no_label_leak=True)}), "metric cell")):
        p.write_text(json.dumps(doc))
        with pytest.raises(ValueError, match=m):
            run(data, audits=p)
    with pytest.raises(A.FrozenInputError):
        run(data, audits={"33-ii": "passed"})                                  # a status is never an input


def test_audit_d_uses_the_smaller_half_width_old_rule_passes_new_fails(tmp_path):
    """FR_ruling_B24_B25 §9.7 item 1: h = min(half-width of B_nc - U1, half-width of the paired N3 - U1), over every
    procedure. B_nc's window spread is widened (it carries the control benefit's spread, which cancels in the paired
    contrast): N3 is 0.04 below U1, inside U1's half-width (old rule passes) but outside the paired one (fails)."""
    import json
    delta = {("33-ii", "N3"): -0.25}
    acfg = dict(CFG, seeds=[10000 + i for i in range(5)])
    data = SR.make(CFG, delta=delta, rng=np.random.default_rng(5))
    for r in data.runs[("33-ii", "B_nc")].values():
        for w in data.win[(r["run_id"], "33-ii")]:
            w["x"] = 0.2 + 6.0 * (w["x"] - 0.2)
    p = tmp_path / "audits.json"
    p.write_text(json.dumps(dict(format=A.AUDIT_FORMAT, audits={"33-ii": dict(a_no_label_leak=True)})))
    _, out = run(data, audits=p, audit_data=SR.make(acfg, delta=delta, rng=np.random.default_rng(55)),
                 arm_budget=SR.budget(CFG))
    det = out["audit_detail"]["33-ii"]; d = det["d_u1"]; pp = d["per_procedure"]
    assert all(v["n3_minus_u1"] < 0 for v in pp.values())
    assert all(v["n3_minus_u1"] >= -v["u1_half_width"] for v in pp.values())                  # old rule: met
    assert all(v["paired_half_width"] < v["u1_half_width"] for v in pp.values())              # both reported
    assert d["h"] == min(v["paired_half_width"] for v in pp.values()) and d["h_from"].startswith("paired_half_width")
    assert not any(v["ok"] for v in pp.values()) and det["reproduces"]                       # new rule: not met
    assert out["audits"]["33-ii"] == "failed"
    assert det["verdict"] == "defect: (d) not below U1 by more than U1's CI half-width"
    assert det["d_note"].startswith("part (d) not met (h = ")


def test_arm_status_argument_marks_arms_infeasible_on_every_cell_of_the_feeder():
    st = {"case33bw": {"B5": O.NO_FEASIBLE}, "mvrural_x2": {}}
    tun = SR.tuning(CFG, scores={"33-iii": {"B5": 0.1}})
    data = SR.make(CFG, omit_arms={c: ("B5",) for c in ("33-i", "33-ii", "33-iii")}, rng=np.random.default_rng(23))
    an, out = run(data, tun, arm_status=st)
    assert an.comparator["33-iii"] != "B5" and all("B5" in an.infeasible(c) for c in ("33-i", "33-ii", "33-iii"))
    assert "B5" not in an.infeasible("MV-mix")
    assert {t["cell"] for t, p in out["F5"] if t["arm"] == "B5" and t["code"] == O.NO_FEASIBLE and p == 1.0} == \
        {e["cell"] for e in CFG["rosters"]["F5"] if e["arm"] == "B5" and A.MATRIX_CELL[e["cell"]] != "MV-mix"}
    with pytest.raises(ValueError, match="unknown feeder"):
        A.Analysis(data, CFG, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B, arm_status={"x": {}})


# ------------------------------------------------ known truth through the driver (A7 recheck §3; codes, not shape)
def test_known_truth_codes_through_the_driver():
    for seed in (11, 12):                                               # truth: N3 = every arm
        _, out = run(SR.make(CFG, rng=np.random.default_rng(seed)))
        cs = [t for t, _ in out["F2"] if isinstance(t, O.Contrast)]
        assert all(c.code == "T" and abs(c.cost[0].estimate) < 0.06 for c in cs)       # ~3 SE at draw SD 0.02
        assert out["abstract"]["k"] <= out["abstract"]["k_any"] and out["abstract"]["a"] == 6
    data = SR.make(CFG, delta={("MV-mix:ii", "N3"): 0.35}, seed_sd=0.3, rng=np.random.default_rng(13))
    an, out = run(data)                                                 # truth: N3 worse by 0.35 > margin 0.25
    c = f2(out)[("MV-mix:ii", "tost")]
    assert c.code != "T"
    comp = an.comparator["MV-mix"]
    raw = np.mean([np.mean([w["x"] for w in data.win[(r["run_id"], "MV-mix:ii")]])
                   - np.mean([w["x"] for w in data.win[(data.runs[("MV-mix:ii", comp)][k]["run_id"], "MV-mix:ii")]])
                   for k, r in data.runs[("MV-mix:ii", "N3")].items()])
    assert c.cost[0].estimate == pytest.approx(raw, abs=1e-12)        # the driver's estimate is the tables' mean
    tun = SR.tuning(CFG, scores={"33-i": {"B1": 0.5}, "MV-mix": {"B1": 0.5}})
    an = A.Analysis(SR.make(CFG), CFG, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B)
    assert an.comparator["33-i"] == an.comparator["MV-mix"] == "B1" and an.comparator["33-iii"] == "B0"


# ------------------------------------- arms without a feasible configuration (analyse_gaps item 1; FR §9 pending)
def test_infeasible_baseline_keeps_its_place_with_p_one():
    B8F = ("B8", "B7", "B8_30min", "B8_inf")
    tun = SR.infeasible(SR.infeasible(SR.tuning(CFG, scores={"33-iii": {"B5": 0.1}}), "33-iii", "B5", "B8"), "33-i", "B1")
    data = SR.make(CFG, omit_arms={"33-iii": ("B5",) + B8F, "33-i": ("B1",)}, rng=np.random.default_rng(21))
    an, out = run(data, tun)
    assert an.comparator["33-iii"] != "B5" and an.comparator["33-i"] != "B1"        # excluded from the choice
    for f in ("F3", "F4", "F5", "E"):
        assert len(out[f]) == len(CFG["rosters"][f])                                  # every hypothesis keeps its place
    nf = [(t, p) for f in ("F4", "F5") for t, p in out[f] if t["code"] == O.NO_FEASIBLE]
    assert {(t["cell"], t["arm"], t["vs"]) for t, _ in nf} >= {("33-iii", "B5", "B0"), ("33-iii", "B8_30min", "B0"),
                                                               ("33-i", "B0", "B1")}
    assert all(p == 1.0 and not t.get("holm_pass") for t, p in nf)
    c = f2(out)[("33-iii", "tost")]
    assert "B5" not in c.vs_R and any("counted as not beating N3: B5" in x for x in c.flags)
    rk = {r["arm"]: r for r in out["F2_beside"]["33-iii"]["eval_rank"]}
    assert rk["B5"]["rank"] is None and O.NO_FEASIBLE in rk["B5"]["note"]
    ab = out["abstract"]
    assert "33-i" in out["F2_beside"] and ab["n_d"] == 5 and "of 5" in ab["droop_clause"]
    col = an.s_all_column("33-iii", "cost")
    assert col["marks"]["B5"] == O.NO_FEASIBLE and col["point"]["B5"] is None
    with pytest.raises(ValueError, match="has evaluation runs"):
        A.Analysis(SR.make(CFG), CFG, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B)


def test_infeasible_n3_in_mv_mix_fills_its_f2_slots():
    tun = SR.infeasible(SR.tuning(CFG), "MV-mix", "N3")
    an, out = run(SR.make(CFG, omit_arms={"MV-mix": ("N3",)}, rng=np.random.default_rng(22)), tun)
    mv = [t for t, p in out["F2"] if isinstance(t, O.Contrast) and t.cell.startswith("MV-mix")]
    assert len(mv) == 3 and all(c.code == c.label == O.NO_FEASIBLE and not c.holm_pass for c in mv)
    assert all(p == 1.0 for t, p in out["F2"] if (t.no_feasible if isinstance(t, O.Contrast) else t.get("no_feasible")))
    ab = out["abstract"]
    assert ab["a"] + ab["b"] + ab["c"] + ab["e"] == 6 and ab["no_feasible_slots"] == ["MV-mix:background", "MV-mix:ii", "MV-mix:iii"]
    assert all(ab["classes"][m] == "e" for m in ab["no_feasible_slots"]) and (ab["e"], ab["n_m"]) == (3, 3)
    assert "infeasible in 3" in ab["cost_clause"] and ab["vm_clause"].startswith("Violation-minutes: ")
    assert "of 3" in ab["vm_clause"] or "all 3" in ab["vm_clause"]
    assert not any(m in ab["d_cells"] for m in ab["no_feasible_slots"])
    assert an.escalation["MV-mix"]["status"].startswith("not applicable")
    assert len(ab["text"].split()) <= 200 and ab["text"].startswith(O.ABSTRACT_FIXED)


# ---------------------------------------------- A10 R-1: a voided label names whose runs failed, never "0"
def test_voided_labels_name_the_failed_arm_and_never_print_zero_failures():
    import json
    an0, _ = run(SR.make(CFG, rng=np.random.default_rng(31)))
    comp = an0.comparator["33-iii"]                                        # the cell's frozen comparator
    seeds = list(range(len(CFG["seeds"])))
    fl = {("33-iii", comp): [(d, s, "SOLVER_FAIL") for d in (0, 1) for s in seeds],            # whole draws lost
          ("33-ii", "B1"): [(0, s, "SOLVER_FAIL") for s in seeds]}
    _, out = run(SR.make(CFG, fail=fl, rng=np.random.default_rng(31)))
    texts = []
    for f in ("F2", "F3", "F4", "F5", "E"):
        for t, _ in out[f]:
            for v in ((t.code, t.base_code, t.label) if isinstance(t, O.Contrast) else (t.get("code"), t.get("label"))):
                if isinstance(v, str):
                    texts.append(v)
    blob = json.dumps(texts)
    assert "run failures: 0" not in blob
    void = [x for x in texts if x.startswith("inconclusive (run failures")]
    assert void and all(x != "inconclusive (run failures)" for x in void)
    c = f"comparator {comp}, {2 * len(seeds)}"
    f5 = [t for t, _ in out["F5"] if t["cell"] == "33-iii" and t["arm"] != comp]
    assert f5 and all(t["code"] == f"inconclusive (run failures: {c})" for t in f5)     # B4-B8 VM NI rows (A10 R-1)
    b1 = [t for t, _ in out["F4"] if t["cell"] == "33-ii" and t["vs"] == "B1"]
    assert b1 and all(t["code"] == f"inconclusive (run failures: B1, {len(seeds)})" for t in b1)
    with pytest.raises(ValueError, match="run failures: 0"):
        O.failure_code("", 0)
