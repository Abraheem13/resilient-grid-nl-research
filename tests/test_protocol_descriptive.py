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
    assert d["S3"]["33-ii|U1"] == {"text": "not run"} and d["S3"]["33-ii|B6"]["split"] == A.S3_TEXT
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
    b6 = r["case33bw|B6"]
    assert b6["spearman"] == pytest.approx(1.0)                                  # infinite S-T J ranks last
    assert b6["shown"] == ["1", "2", "3", "failed"] and b6["failed"] == ["top4"]   # FR §9.9 item 1: shown as failed
    assert r["caption"] == b6["caption"] == A.ST_CAPTION and n3["failed"] == []
    th = __import__("yaml").safe_load((A.manifest.PREREG / "thresholds.yaml").read_text())
    assert th["tuning"]["s_t"]["caption"] == A.ST_CAPTION and th["tuning"]["s_t"]["final_failure"]["shown_as"] == A.ST_FAILED
    assert th["descriptive_outputs"]["s3_probe_cost"]["methods_text"] == A.S3_TEXT
    with pytest.raises(ValueError, match="top3"):
        A.secondary_t({"case33bw": {"N3": dict(tune={0: 1.0, 1: 2.0, 2: 3.0}, st={"top1": 1.0, "top2": 1.0})}})


def test_st_run_with_oscillation_ranks_last_and_keeps_its_score():        # FR §9.13 item 2
    t = dict(tune={0: 1.0, 1: 2.0, 2: 3.0, 3: 4.0}, st={"top1": 0.5, "top2": 2.0, "top3": 3.0, "top4": 4.0})
    calm = A.secondary_t({"case33bw": {"N3": dict(t, st_n_osc={"top1": 0, "top2": None})}})["case33bw|N3"]
    assert calm["spearman"] == pytest.approx(1.0) and calm["selected_stays_first"] and calm["n_osc"] == [0] * 4
    r = A.secondary_t({"case33bw": {"N3": dict(t, st_n_osc={"top1": 2})}})["case33bw|N3"]
    assert r["J_st"][0] == 0.5 and r["n_osc"] == [2, 0, 0, 0] and not r["selected_stays_first"]
    assert r["shown"][0] == "0.5 (oscillation, n_osc = 2)" and r["failed"] == []
    assert r["spearman"] == pytest.approx(-0.2)                                  # ranks 4, 1, 2, 3


# ------------------------------------------------------------------------- KR-5 raised visibly (FR §9.8 item 2)
def _cols(data, n_osc=0, n_br=0):
    for rr in data.runs.values():
        for r in rr.values():
            r.update(n_br=n_br, n_osc=n_osc, n_osc_ticks=0)
    return data


def test_kr5_breach_in_a_projected_arm_is_raised_wherever_it_occurs():
    core = _cols(SR.make(CFG, fail={("33-iii", "B4"): [(0, 0, "CERT_BREACH")]}, rng=np.random.default_rng(4)))
    unproj = SR.role_runs(core, "safety_pair", ["33-ii"], ["N3"], SP["draws"], projection="none",
                          status={("N3", 1, 2): "CERT_BREACH"})                   # unprojected: not a KR-5 event
    s2 = SR.role_runs(core, "secondary_2", ["33-iii"], ["N3"], (0, 1, 2), own_refs=True, a_d=0.20,
                      status={("N3", 2, 1): "CERT_BREACH"})                       # projected secondary: KR-5
    tun = [dict(role="tuning", feeder="case33bw", cell="TP-1", arm="B9", draw=1001, seed=0, status="CERT_BREACH")]
    an = A.Analysis(core, CFG, SR.tuning(CFG), SR.CEILINGS, entropy=S.STATS_ENTROPY, B=B,
                    descriptive=dict(SR.merge(unproj, s2), kr5_other=tun))
    with pytest.warns(A.KR5Event, match="KR-5 EVENT: certificate breach in 3 projected runs"):
        out = an.run()
    k = out["KR5"]
    assert k["fires"] and len(k["breaches"]) == 3 and not k["oscillation"]
    assert {b["role"] for b in k["breaches"]} == {"core", "secondary_2", "tuning"}
    assert {(b["cell"], b["arm"]) for b in k["breaches"]} == {("33-iii", "B4"), ("33-iii", "N3"), ("TP-1", "B9")}
    assert "H1(a)" in k["text"] and "FR rules on the abstract" in k["text"]
    assert out["H1a"]["status"] == "not shown" and out["H1a"]["text"].startswith("H1(a) not shown: certificate breach in 2 runs")
    assert "KR-5" not in out["abstract"]["text"]                                    # descriptive, never the abstract
    _, clean = run(_cols(SR.make(CFG, rng=np.random.default_rng(4))))
    assert not clean["KR5"]["fires"] and clean["H1a"]["status"] == "holds"
    assert clean["H1a"]["text"].startswith("H1(a) holds: no certificate breach (n_br = 0) and no sustained")
    _, nocol = run(SR.make(CFG, rng=np.random.default_rng(4)))                    # no n_osc column: never 'holds'
    assert nocol["H1a"]["status"] == "not shown" and nocol["H1a"]["text"].startswith(
        "H1(a) not shown: no certificate breach (n_br = 0); sustained oscillation not measured in ")
    assert "not measured" in nocol["KR5"]["text"]


# ------------------------------------------------------------------------- FR §9.10: audit of n_osc events
def _loop(eig, T=400, seed=0, clip=None):
    """Synthetic OFO-like loop q+ = M q + noise with M = I - alpha (Xc^T X + rho I) = diag(eig) (Xc = X)."""
    rng = np.random.default_rng(seed)
    m = len(eig); X = np.vstack([np.diag(np.sqrt(1.0 - np.asarray(eig, float))), np.zeros((1, m))])   # X^T X = 1 - eig
    q = np.zeros((T, m)); M = np.diag(eig)
    for t in range(T - 1):
        q[t + 1] = M @ q[t] + rng.normal(0, 0.01, m)
        if clip is not None:
            q[t + 1] = np.clip(q[t + 1], -clip, clip)
    return dict(q_c=q, Xc=X, X=X, alpha=1.0, rho=0.0, event=dict(t0=T - 60, t1=T - 1, R2max=0.8, r_hat=0.98))


def test_audit_osc_event_ringing_unstable_and_not_audited():
    ring = A.audit_osc_event(_loop([-0.85, 0.5, 0.3]))
    assert ring["radius"] == pytest.approx(0.85) and ring["r_hat_120"] < 1 and ring["verdict"] == A.RINGING
    uns = A.audit_osc_event(_loop([-1.05, 0.5, 0.3], clip=0.5))                     # held at the box: still unstable
    assert uns["radius"] == pytest.approx(1.05) and uns["verdict"] == A.UNSTABLE
    box = _loop([-1.05, 0.5, 0.3], clip=0.5); del box["Xc"]       # box-held limit cycle, no map: r_hat re-fit just
    b = A.audit_osc_event(box)                                     # below 1 (issue 17-c), so never 'ringing'
    assert b["radius"] is None and 0.999 < b["r_hat_120"] < 1 and b["verdict"] == A.NOT_AUDITED
    grow = _loop([-1.05, 0.5, 0.3]); del grow["Xc"]                # growing (no box): the re-fit alone is >= 1
    assert A.audit_osc_event(grow)["r_hat_120"] >= 1 and A.audit_osc_event(grow)["verdict"] == A.UNSTABLE
    part = _loop([-0.85, 0.5, 0.3]); del part["Xc"]                               # one part < 1, other missing
    assert A.audit_osc_event(part)["verdict"] == A.NOT_AUDITED
    short = _loop([-0.85, 0.5, 0.3], T=100)                                       # fewer than 120 ticks
    assert A.audit_osc_event(short)["verdict"] == A.NOT_AUDITED and "120" in A.audit_osc_event(short)["why"]
    assert A.audit_osc_event(None) == dict(verdict=A.NOT_AUDITED, why="no excerpt", radius=None, r_hat_120=None,
                                           text="not audited [no excerpt]")
    assert A.increment_radius(np.eye(2), np.eye(2), 0.5, 0.1) == pytest.approx(0.45)


def test_h1a_branches_and_kr5_rule_for_oscillation_events():
    def with_osc(n_osc=1, ticks=40):
        d = _cols(SR.make(CFG, rng=np.random.default_rng(7)))
        r = d.runs[("33-ii", "N3")][(0, 0)]; r.update(n_osc=n_osc, n_osc_ticks=ticks)
        b1 = d.runs[("33-ii", "B1")][(0, 1)]; b1.update(n_osc=3, n_osc_ticks=99)     # droop: not a projected arm
        return d, r["run_id"]
    d, rid = with_osc()
    with pytest.warns(A.KR5Event, match="KR-5 not fired"):                         # ringing: shown, not fired
        k = A.kr5_events({"core": d}, excerpts={rid: [_loop([-0.85, 0.5, 0.3])]})
    assert not k["fires"] and k["audit_counts"] == {A.RINGING: 1} and len(k["oscillation"]) == 1
    assert k["H1a"] == dict(status="not shown", text="H1(a) not shown: no certificate breach (n_br = 0); sustained "
                            "coherent set-point oscillation observed in 1 runs (40 ticks); audit: "
                            f"{A.RINGING} (1).")
    with pytest.warns(A.KR5Event, match="KR-5 EVENT"):                             # audited instability: fires
        k = A.kr5_events({"core": d}, excerpts={rid: [_loop([-1.05, 0.5, 0.3], clip=0.5)]})
    assert k["fires"] and k["audit_counts"] == {A.UNSTABLE: 1} and k["H1a"]["status"] == "not shown"
    with pytest.warns(A.KR5Event, match="cannot be read as ringing"):              # no excerpt: not audited
        k = A.kr5_events({"core": d})
    assert not k["fires"] and k["audit_counts"] == {A.NOT_AUDITED: 1} and "not audited (1)" in k["H1a"]["text"]
    assert k["events_without_excerpt"] == 1                                        # FR §9.13 item 3
    assert all("events without an excerpt: 1" in x for x in (k["text"], k["H1a"]["text"]))
    d2, rid2 = with_osc(n_osc=2, ticks=70)                                         # two events, one excerpt
    with pytest.warns(A.KR5Event):
        k = A.kr5_events({"core": d2}, excerpts={rid2: [_loop([-0.85, 0.5, 0.3])]})
    assert k["audit_counts"] == {A.RINGING: 1, A.NOT_AUDITED: 1} and "(70 ticks)" in k["H1a"]["text"]
    d3 = _cols(SR.make(CFG, rng=np.random.default_rng(7)))                         # n_br > 0 without abort
    d3.runs[("33-ii", "B2")][(1, 1)]["n_br"] = 5
    with pytest.warns(A.KR5Event, match="KR-5 EVENT"):
        k = A.kr5_events({"core": d3})
    assert k["fires"] and k["H1a"]["text"] == ("H1(a) not shown: certificate breach in 1 runs (n_br = 1, KR-5); "
                                               "no sustained coherent set-point oscillation (n_osc = 0).")
    _, out = run(d, descriptive=dict(runs=[], windows=[], days=[], osc_excerpts={rid: [_loop([-0.85, 0.5, 0.3])]}))
    assert out["H1a"]["status"] == "not shown" and not out["KR5"]["fires"]


def test_tuning_trials_removed_by_n_osc_per_arm():
    rows = [dict(feeder="case33bw", arm=a, hp_key=f"trial{i}", draw=d, n_osc=int(a == "B1" and i < 2 and d == 1000))
            for a in ("B1", "N3") for i in range(4) for d in (1000, 1001, 1002)]
    r = A.tuning_osc_removed(rows)
    assert r["case33bw"]["B1"] == dict(removed=2, of=4, text="2 of 4 trials removed (n_osc > 0)")
    assert r["case33bw"]["N3"]["removed"] == 0


# ------------------------------------------------------------------------- coordinator check of §17: every OK run
def test_h1a_needs_n_osc_in_every_ok_projected_run_and_names_failed_runs_without_count():
    d = SR.make(CFG, rng=np.random.default_rng(8))                              # no counts at all
    one = next(iter(d.runs[("33-ii", "N3")].values())); one.update(n_osc=0, n_br=0, n_osc_ticks=0)   # one value only
    k = A.kr5_events({"core": d})
    n_ok = sum(1 for rr in d.runs.values() for r in rr.values() if A._is_projected_arm(r) and A._ok(r))
    assert not k["oscillation_measured"] and k["H1a"]["status"] == "not shown"
    assert k["H1a"]["text"] == ("H1(a) not shown: no certificate breach (n_br = 0); sustained oscillation not "
                                f"measured in {n_ok - 1} of {n_ok} runs.")
    f = _cols(SR.make(CFG, fail={("33-iii", "N3"): [(1, 3, "SOLVER_FAIL")]}, rng=np.random.default_rng(8)))
    bad = f.runs[("33-iii", "N3")][(1, 3)]
    for key in ("n_osc", "n_br", "n_osc_ticks"):
        bad[key] = None                                                         # failed: no count
    k = A.kr5_events({"core": f})
    assert k["oscillation_measured"] and k["H1a"]["status"] == "holds"
    assert k["H1a"]["text"].endswith("; 1 failed projected run without an n_osc count (oscillation before the failure "
                                     "was not measured: core 33-iii N3 d1 s3 (SOLVER_FAIL)).")
    assert "1 failed projected run without an n_osc count" in k["text"] and len(k["failed_without_count"]) == 1
    bad.update(n_osc=0, n_br=0, n_osc_ticks=0)                                  # A10 P2-1: counted up to the failure
    k = A.kr5_events({"core": f})
    named = "1 failed projected run counted only up to the failure (core 33-iii N3 d1 s3 (SOLVER_FAIL))"
    assert k["H1a"]["status"] == "holds" and k["H1a"]["text"].endswith("; " + named + ".")
    assert named in k["text"] and k["failed_without_count"] == [] and len(k["failed_with_count"]) == 1


# ------------------------------------------------------------------------- A8 excerpt format v1 (§21.1)
def _v1(eig, ends_inside=True, clip=None, consistent=True, kind="ofo", seed=0):
    import json
    T, s0 = 241, 120
    base = _loop(eig, T=T, seed=seed, clip=clip)
    m = len(eig); X = np.diag(np.sqrt(1.0 - np.asarray(eig, float)))
    t1 = T - 1 if not ends_inside else s0 + 60
    meta = dict(version="cvvbench-osc-excerpt-v1", k=1, half=120, step=dict(kind=kind, alpha=1.0, rho=0.0),
                detector=dict(W=30, consistent=consistent),
                event=dict(t0=s0, t1=t1, ends_inside=ends_inside, i_rmax=s0 + 5, r_hat=0.99, R2max=0.8))
    return dict(t=np.arange(T), q_c=base["q_c"], Xc=np.repeat(X[None], T, 0), X=np.repeat(X[None], T, 0),
                alpha=1.0, rho=0.0, event=meta["event"], meta=json.dumps(meta))


def test_audit_reads_excerpt_v1_and_says_when_only_the_first_120_ticks_were_audited():
    a = A.audit_osc_event(_v1([-0.85, 0.5, 0.3, 0.2, 0.1, 0.0], ends_inside=False))
    assert a["verdict"] == A.RINGING and a["radius"] == pytest.approx(0.85) and a["ends_inside"] is False
    assert a["text"] == f"{A.RINGING} (only the first 120 ticks of the event were audited (it continues past the excerpt))"
    inside = A.audit_osc_event(_v1([-0.85, 0.5, 0.3, 0.2, 0.1, 0.0]))
    assert inside["verdict"] == A.RINGING and inside["note"] == "" and inside["text"] == A.RINGING
    u = A.audit_osc_event(_v1([-1.05, 0.5, 0.3, 0.2, 0.1, 0.0], ends_inside=False, clip=0.5))
    assert u["verdict"] == A.UNSTABLE and "only the first 120 ticks" in u["text"]
    bad = A.audit_osc_event(_v1([-0.85, 0.5, 0.3, 0.2, 0.1, 0.0], consistent=False))
    assert bad["verdict"] == A.NOT_AUDITED and "defect" in bad["why"]                  # never 'ringing'
    dr = A.audit_osc_event(_v1([-0.85, 0.5, 0.3, 0.2, 0.1, 0.0], kind="droop"))
    assert dr["verdict"] == A.NOT_AUDITED and dr["radius"] is None and "no OFO increment map" in dr["why"]
    d = _cols(SR.make(CFG, rng=np.random.default_rng(9)))
    r = d.runs[("33-ii", "N3")][(0, 0)]; r.update(n_osc=1, n_osc_ticks=121)
    with pytest.warns(A.KR5Event, match="KR-5 not fired"):
        k = A.kr5_events({"core": d}, excerpts={r["run_id"]: [_v1([-0.85, 0.5, 0.3, 0.2, 0.1, 0.0], ends_inside=False)]})
    assert k["oscillation"][0]["audits"][0]["note"].startswith("only the first 120 ticks")
