"""Diagnostics D1-D3 (plan §A9; FR_ruling_B24_B25 §9.12; probe format A8_wave2_report §22.1) on synthetic probes
with a KNOWN answer: an estimator that keeps one estimate and one that follows the current regime."""
import json

import numpy as np
import pytest

from cvvbench.protocol import analysis as A

X0 = np.diag([1.0, 2.0])
XJ = {0: X0.copy(), 1: np.diag([1.5, 2.0]), 2: np.diag([1.0, 3.0])}
TRUTH = {"case33bw": A.SyntheticTruth(XJ, X0)}
CFGS = [1, 2, 1, 2]                                # entries 0..3: regime 1, 2, then re-entries
X0N = 2.0                                          # ||X0||_2


def _probe(kind, scale=1.0, lam=False, complete=True):
    """Rows: start, then per entry e: pre_next (entry e-1), visit_end (entry e); end. 'keep': the estimate stays X_A;
    'follow': the estimate equals X_j at the end of a visit to j and on the tick before the next entry. The raw
    estimate is X + scale * D off the truth; X_proj = truth + D / 2, so the compression ratio is 0.5."""
    D = np.array([[0.0, 0.2], [0.2, 0.0]]) * scale
    XA = np.diag([1.2, 2.4])
    t, role, entry, ecfg, Xr, Xp = [], [], [], [], [], []

    def add(tk, ro, en, cf, X, j):
        t.append(tk); role.append(ro); entry.append(en); ecfg.append(cf)
        Xr.append(X + D); Xp.append(XJ[j] + 0.5 * (X + D - XJ[j]))      # ||Xp - X_j|| = 0.5 ||Xr - X_j||
    add(0, 0, -1, -1, XA if kind == "keep" else X0, 0)
    prev = None
    for e, j in enumerate(CFGS):
        cur = XA if kind == "keep" else (X0 if prev is None else XJ[prev])
        add(100 * e + 9, 2, e - 1, CFGS[e - 1] if e else -1, cur, CFGS[e - 1] if e else 0)
        cur = XA if kind == "keep" else XJ[j]
        add(100 * e + 59, 1, e, j, cur, j)
        prev = j
    add(999, 3, -1, -1, XA if kind == "keep" else XJ[CFGS[-1]], CFGS[-1])
    pr = dict(t=np.array(t), role=np.array(role, np.int8), entry=np.array(entry), entry_cfg=np.array(ecfg),
              X_raw=np.array(Xr), X_proj=np.array(Xp),
              meta=json.dumps(dict(version="cvvbench-probe-v1", complete=complete, status="OK" if complete else "CRASH")))
    if lam:
        pr.update(h_t=np.array([0, 60, 120]), lam_min=np.array([0.1, 0.2, 0.3]), lam_max=np.array([1.0, 2.0, 3.0]))
    return pr


def _run(arm, draw, seed, cell_role="core"):
    return dict(feeder="case33bw", cell="33-ii", arm=arm, variant="", draw=draw, seed=seed,
                run_id=f"{arm}|{draw}|{seed}", cell_role=cell_role)


def test_d2_known_answer_keep_versus_follow_and_d1_compression():
    E = lambda X, j: np.linalg.norm(X - XJ[j], 2) / X0N
    XA = np.diag([1.2, 2.4])
    keep = A.probe_run(_probe("keep", scale=0.0), TRUTH["case33bw"])
    fol = A.probe_run(_probe("follow", scale=0.0), TRUTH["case33bw"])
    # keep: the estimate before re-entry equals the one at the end of the last visit -> BWT_X = 0 exactly
    assert keep["D2"]["raw"]["BWT"] == pytest.approx(0.0) and keep["D2"]["raw"]["n_BWT"] == 2
    b = {j: E(X0, j) for j in (1, 2)}
    assert keep["D2"]["raw"]["FWT"] == pytest.approx(np.mean([E(XA, 1) - b[1], E(XA, 2) - b[2]]))
    # follow: before re-entering j the estimate is the other regime's truth -> BWT_X = mean ||X_j' - X_j|| / ||X0||
    bwt = np.mean([E(XJ[2], 1), E(XJ[1], 2)])
    assert fol["D2"]["raw"]["BWT"] == pytest.approx(bwt) and bwt > 0
    assert fol["D2"]["raw"]["FWT"] == pytest.approx(np.mean([E(X0, 1) - b[1], E(XJ[1], 2) - b[2]]))
    # D1: every regime of the run, own regime 0 for 'follow'; compression ratio 0.5 by construction
    off = A.probe_run(_probe("follow", scale=1.0), TRUTH["case33bw"])
    assert fol["regimes"] == [1, 2] and all(x["E"]["raw"][x["entry_cfg"]] == pytest.approx(0) for x in fol["D1"])
    assert fol["D1"][0]["E"]["raw"][2] == pytest.approx(E(XJ[1], 2))
    assert all(x["compression"] == pytest.approx(0.5) for x in off["D1"])
    assert all(x["E"]["proj"][x["entry_cfg"]] == pytest.approx(0.5 * x["E"]["raw"][x["entry_cfg"]]) for x in off["D1"])
    assert keep["D3"] == "not applicable (no F_IV instrument matrix)"


def test_diagnostics_per_arm_draw_spread_not_stored_d3_and_wording(tmp_path):
    probes = []
    for d in range(3):
        for s in range(2):
            probes.append(dict(run=_run("B5", d, s), probe=_probe("keep", scale=0.0)))
            probes.append(dict(run=_run("N3", d, s), probe=_probe("follow", scale=0.5 * d, lam=True)))
    probes.append(dict(run=_run("N3", 0, 9), probe=None))                                  # no probe file
    probes.append(dict(run=_run("N3", 1, 9), probe=_probe("follow", complete=False)))      # aborted run
    probes.append(dict(run=_run("B6", 0, 0), probe=None))
    dg = A.diagnostics(probes, TRUTH)
    keep, fol, none = dg["arms"]["core|case33bw|33-ii|B5"], dg["arms"]["core|case33bw|33-ii|N3"], dg["arms"]["core|case33bw|33-ii|B6"]
    assert keep["D2"]["raw"]["BWT"]["mean"] == pytest.approx(0.0) and keep["D2"]["raw"]["BWT"]["draw_sd"] == pytest.approx(0.0)
    assert fol["n_runs"] == 8 and fol["n_not_stored"] == 1 and fol["n_not_complete"] == 1
    assert set(fol["D2"]["raw"]["BWT"]["draw_means"]) == {0, 1, 2} and fol["D2"]["raw"]["BWT"]["n_runs"] == 6
    assert fol["D1"]["compression_ratio"]["median"] == pytest.approx(0.5)
    assert none == dict(n_runs=1, n_not_stored=1, n_not_complete=0, D1=A.NOT_STORED, D2=A.NOT_STORED, D3=A.NOT_STORED)
    assert fol["D3"]["lam_min"]["min"] == 0.1 and fol["D3"]["lam_max"]["max"] == 3.0 and fol["D3"]["lam_min"]["n"] == 18
    assert fol["D3"]["not_produced"]["IV_error"] == A.D3_NOT_PRODUCED and keep["D3"] == "not applicable (no F_IV instrument matrix)"
    assert [r["status"] for r in dg["runs"] if r["run_id"] == "N3|0|9"] == [A.NOT_STORED]       # never 0
    # one CSV; a run without a probe has an empty value, never 0
    p = A.write_diagnostics_csv(dg, tmp_path / "diagnostics.csv")
    import csv
    rows = list(csv.DictReader(open(p)))
    ns = [r for r in rows if r["status"] == A.NOT_STORED]
    assert len(ns) == 2 and all(r["value"] == "" for r in ns)
    assert {r["diagnostic"] for r in rows} == {"", "D1", "D2", "D3"} and list(rows[0]) == list(A.DIAG_CSV_COLS)
    # wording fixed by FR §9.12 and thresholds.yaml; banned words never printed
    th = __import__("yaml").safe_load((A.manifest.PREREG / "thresholds.yaml").read_text())["metrics"]["diagnostics"]
    assert th["d1"]["text"] == A.D1_TEXT == dg["D1_text"] and th["d2"]["text"] == A.D2_TEXT == dg["D2_text"]
    assert th["d1_d2_mandatory_sentence"] == A.DIAG_SENTENCE == dg["sentence"] and th["d3"]["label"] == A.D3_NOT_PRODUCED
    blob = json.dumps(dg).lower()
    for w in ("remember", "retain", "forget", "memory of regimes", "continual learning works", "mitigates", "best"):
        assert w not in blob, w


def test_diagnostics_through_analysis_never_touch_codes_or_abstract():
    import synth_runs as SR
    from cvvbench.protocol import stats as S
    cfg = A.load_config()
    data = SR.make(cfg, rng=np.random.default_rng(3))
    kw = dict(entropy=S.STATS_ENTROPY, B=999)
    ref = A.Analysis(data, cfg, SR.tuning(cfg), SR.CEILINGS, **kw).run()
    out = A.Analysis(data, cfg, SR.tuning(cfg), SR.CEILINGS, probes=[dict(run=_run("N3", 0, 0), probe=_probe("follow"))],
                     probe_truth=TRUTH, **kw).run()
    assert ref["diagnostics"] == "not given" and out["diagnostics"]["arms"]["core|case33bw|33-ii|N3"]["n_runs"] == 1
    assert out["abstract"] == ref["abstract"] and [t.code for t, _ in out["F2"] if hasattr(t, "code")] == \
        [t.code for t, _ in ref["F2"] if hasattr(t, "code")]


def test_regime_truth_from_the_frozen_feeder_code():
    T = A.RegimeTruth("case33bw")
    assert np.array_equal(T.X(0), T.X0) and T.X(1).shape == T.X0.shape            # X0 is regime 0's truth
    assert np.linalg.norm(T.X(1) - T.PX(1), 2) / T.x0_norm < 0.01                 # truth near the hull
