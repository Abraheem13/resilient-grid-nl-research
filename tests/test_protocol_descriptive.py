"""O-19a, FR_ruling_B24_B25 §9.8: descriptive outputs (safety pair, S2, S3, S-T), KR-5 raised visibly, and Data
refusing duplicate keys (A8 §19.3). Synthetic data with known truth only."""
import warnings

import numpy as np
import pytest

from cvvbench.protocol import analysis as A
from cvvbench.protocol import stats as S

import synth_runs as SR

CFG = A.load_config()
B = 999
SP = A.SAFETY_PAIR


def run(data, **kw):
    an = A.Analysis(data, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B, **kw)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", A.KR5Event)
        return an, an.run()


def _est(row, m="cost"):
    return {p: v["estimate"] for p, v in row[m].items()}


def _covers(row, truth, m="cost"):
    return all(v["ci95"][0] <= truth <= v["ci95"][1] for v in row[m].values())


# ------------------------------------------------------------------------- A8 §19.3: one key, one run
def test_data_refuses_two_runs_with_one_key_and_repeated_windows():
    core = SR.make(CFG, rng=np.random.default_rng(1))
    runs = [r for rr in core.runs.values() for r in rr.values()]
    wins = [w for v in core.win.values() for w in v]
    days = [d for v in core.day.values() for d in v]
    sp = SR.role_runs(core, "safety_pair", ["33-ii"], ["N3"], SP["draws"], projection="none")
    with pytest.raises(ValueError, match="two runs with the key"):          # the bug: safety pair mixed into core
        A.Data(runs + sp["runs"], wins + sp["windows"], days)
    with pytest.raises(ValueError, match="window rows repeated"):
        A.Data(runs, wins + wins[:1], days)
    d = days[:1]
    with pytest.raises(ValueError, match="day rows repeated"):
        A.Data(runs, wins, days + d)
    A.Data(runs, wins, days)                                                  # the core alone is fine
    with pytest.raises(ValueError, match="only"):                            # a core row is never descriptive
        run(core, descriptive=dict(runs=runs[:1], windows=[], days=[]))


# ------------------------------------------------------------------------- safety pair, S2, S3 with known truth
def test_safety_pair_s2_s3_known_truth_and_never_in_a_code_or_the_abstract():
    core = SR.make(CFG, rng=np.random.default_rng(2))
    rng = np.random.default_rng(3)
    sp = SR.role_runs(core, "safety_pair", SP["metric_cells"], SP["arms"], SP["draws"], projection="none",
                      delta={"B2": 0.30, "N3": 0.10}, vm_delta={"N3": 2.0}, noise=0.02, rng=rng)
    s2_arms = sorted({a for (m, a) in core.runs if m == "33-iii"} - {"B_nc", "U1"})
    s2 = SR.role_runs(core, "secondary_2", ["33-iii"], s2_arms, (0, 1, 2), own_refs=True, ref_shift=0.5,
                      delta={"N3": 0.8}, a_d=0.20, noise=0.02, rng=rng)            # true change: delta - 0.5
    s3 = SR.role_runs(core, "secondary_3", A.S3_SPEC["metric_cells"], ["B0", "B5", "B6"], (0, 1, 2),
                      delta={"B0": -0.2, "B5": -0.4, "B6": -0.1}, a_d=0.0, noise=0.02, rng=rng)
    desc = SR.merge(sp, s2, s3)
    _, out = run(core, descriptive=desc)
    _, ref = run(core)
    d = out["descriptive"]
    # safety pair: unprojected - projected, both metric cells, both arms (H1(a), Fig. 8)
    for mc in SP["metric_cells"]:
        b2, n3 = d["safety_pair"][f"{mc}|B2"], d["safety_pair"][f"{mc}|N3"]
        assert b2["contrast"] == "unprojected - projected" and b2["pairs"] == 3 * len(CFG["seeds"])
        assert _covers(b2, 0.30) and _covers(n3, 0.10) and all(abs(e - 0.10) < 0.02 for e in _est(n3).values())
        assert _covers(n3, 2.0, "VM") and _covers(b2, 0.0, "VM")
        assert b2["status"]["unprojected"] == {"OK": 3 * len(CFG["seeds"])} and b2["D4"]["core"] == "not given"
        assert b2["n_osc"]["unprojected"] == "not in the run tables" and b2["label"] == A.DESC_LABEL
    # S2: change of cost relative to no control from a_d 0.10 to 0.20, own U1 and B_nc (x frames differ)
    assert _covers(d["S2"]["33-iii|N3"], 0.8 - 0.5) and _covers(d["S2"]["33-iii|B0"], -0.5)
    assert "headroom" in d["S2"]["33-iii|B0"]["note"]
    # S3: probe cost = dithered core - no dither
    assert _covers(d["S3"]["33-ii|B5"], 0.4) and _covers(d["S3"]["33-ii-T5|B0"], 0.2)
    assert d["S3"]["33-ii|U1"] == {"text": "not run"} and "not identifiable" in d["S3"]["33-ii|B6"]["split"]
    assert d["S_T"] == "not run" and ref["descriptive"] == "not given"
    # never in a code, a family or the abstract (FR §9.8 item 2)
    assert out["abstract"] == ref["abstract"]
    for f in ("F2", "F3", "F4", "F5", "E"):
        assert [(A.O.test_key(t), t.code if hasattr(t, "code") else t["code"]) for t, _ in out[f]] == \
               [(A.O.test_key(t), t.code if hasattr(t, "code") else t["code"]) for t, _ in ref[f]]
    # S2 rows must carry a_d 0.20; a failed safety-pair run is dropped and counted
    bad = SR.role_runs(core, "secondary_2", ["33-iii"], ["B0"], (0, 1, 2), own_refs=True, a_d=0.10)
    with pytest.raises(ValueError, match="a_d"):
        run(core, descriptive=bad)
    fl = SR.role_runs(core, "safety_pair", ["33-ii"], ["N3"], SP["draws"], projection="none",
                      status={("N3", 0, 0): "SOLVER_FAIL"})
    _, o2 = run(core, descriptive=fl)
    row = o2["descriptive"]["safety_pair"]["33-ii|N3"]
    assert row["dropped"] == 1 and row["status"]["unprojected"]["SOLVER_FAIL"] == 1
    assert o2["descriptive"]["safety_pair"]["33-ii|B2"] == {"text": "not run"}


# ------------------------------------------------------------------------- S-T (FR §9.8 item 1)
def test_st_rank_ties_infinite_and_fewer_than_four():
    assert A.st_rank({0: 2.0, 1: 1.0, 2: 1.0, 3: float("inf"), 4: 0.5, 5: 3.0}) == [4, 1, 2, 0]   # tie: lower trial
    assert A.st_rank({0: float("inf"), 1: 2.0, 2: None, 3: 1.0}) == [3, 1]
    st = {"case33bw": {"N3": dict(tune={0: 2.0, 1: 1.0, 2: 1.5, 3: 3.0, 4: 2.5},
                                  st={"top1": 0.9, "top2": 1.1, "top3": 1.0, "top4": 1.4}),
                       "B5": dict(tune={0: 1.0, 1: float("inf"), 2: 2.0}, st={"top1": 2.0, "top2": 1.0}),
                       "B6": dict(tune={0: 1.0, 1: 2.0, 2: 3.0, 3: 4.0},
                                  st={"top1": 1.0, "top2": 2.0, "top3": 3.0, "top4": float("inf")})}}
    r = A.secondary_t(st)
    n3 = r["case33bw|N3"]
    assert n3["trials"] == [1, 2, 0, 4] and n3["J_st"] == [0.9, 1.1, 1.0, 1.4] and n3["selected_stays_first"]
    assert n3["spearman"] == pytest.approx(0.8) and "text" not in n3
    b5 = r["case33bw|B5"]
    assert b5["text"] == "2 finite of 3 trials" and b5["spearman"] is None and not b5["selected_stays_first"]
    assert r["case33bw|B6"]["spearman"] == pytest.approx(1.0)                    # infinite S-T J ranks last
    with pytest.raises(ValueError, match="top3"):
        A.secondary_t({"case33bw": {"N3": dict(tune={0: 1.0, 1: 2.0, 2: 3.0}, st={"top1": 1.0, "top2": 1.0})}})


# ------------------------------------------------------------------------- KR-5 raised visibly (FR §9.8 item 2)
def test_kr5_breach_in_a_projected_arm_is_raised_wherever_it_occurs():
    core = SR.make(CFG, fail={("33-iii", "B4"): [(0, 0, "CERT_BREACH")]}, rng=np.random.default_rng(4))
    unproj = SR.role_runs(core, "safety_pair", ["33-ii"], ["N3"], SP["draws"], projection="none",
                          status={("N3", 1, 2): "CERT_BREACH"})                   # unprojected: not a KR-5 event
    s2 = SR.role_runs(core, "secondary_2", ["33-iii"], ["N3"], (0, 1, 2), own_refs=True, a_d=0.20,
                      status={("N3", 2, 1): "CERT_BREACH"})                       # projected secondary: KR-5
    tun = [dict(role="tuning", feeder="case33bw", cell="TP-1", arm="B9", draw=1001, seed=0, status="CERT_BREACH")]
    an = A.Analysis(core, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B,
                    descriptive=dict(SR.merge(unproj, s2), kr5_other=tun))
    with pytest.warns(A.KR5Event, match="KR-5 EVENT: 3 projected runs"):
        out = an.run()
    k = out["KR5"]
    assert k["n"] == 3 and {e["role"] for e in k["events"]} == {"core", "secondary_2", "tuning"}
    assert {(e["cell"], e["arm"]) for e in k["events"]} == {("33-iii", "B4"), ("33-iii", "N3"), ("TP-1", "B9")}
    assert all(e["kinds"] == ["certificate breach"] for e in k["events"])          # one entry per run, not per cell
    assert "H1(a)" in k["text"] and "not measured" in k["text"] and not k["oscillation_measured"]
    assert "KR-5" not in out["abstract"]["text"]                                    # descriptive, never the abstract
    _, clean = run(SR.make(CFG, rng=np.random.default_rng(4)))
    assert clean["KR5"]["n"] == 0 and clean["KR5"]["text"].startswith("KR-5: no certificate breach")
    # an oscillation column, where it exists, counts too
    with pytest.warns(A.KR5Event, match="sustained oscillation"):
        osc = A.kr5_events({}, other=[dict(role="core", cell="33-ii", arm="N3", draw=0, seed=0, status="OK", n_osc=1)])
    assert osc["n"] == 1 and osc["events"][0]["kinds"] == ["sustained oscillation"] and osc["oscillation_measured"]
