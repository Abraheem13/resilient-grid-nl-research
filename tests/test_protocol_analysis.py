"""Analysis driver end to end on synthetic runs with known truth (A10 B-1 item 3; D-027)."""
import numpy as np
import pytest

from cvvbench.protocol import analysis as A
from cvvbench.protocol import outcomes as O
from cvvbench.protocol import stats as S

import synth_runs as SR

CFG = A.load_config()
B = 999                    # bootstrap p >= 1/(B+1): B must allow 12 x p <= 0.05 for Holm


def run(data, tun=None, **kw):
    an = A.Analysis(data, CFG, tun or SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B, **kw)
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
