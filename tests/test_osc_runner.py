"""Sustained oscillation per run (FR D-028 §9.10; prompts 2026-12-25_oscillation and _oscillation_apply, A8):
n_osc / n_osc_ticks / n_br in run_one, the manifest and runs.csv, the event excerpts (A8_wave2_report.md §21.1), the
tuning rule. Synthetic loops on the timing draw (2000) with non-learning arms only: B1 with a droop gain far beyond
the screen (d_s = 0.01, gamma_r = 1) and B0 with a 20-fold OFO step. Independent reference: A6's per-window
oscillation.reference_flags on the returned trace. Nothing here prints a count."""
import json
import math

import numpy as np
import pytest

import test_a10_fix as A10
from test_a10_fix import fake_root  # noqa: F401  (fixture)
from cvvbench.control import ofo
from cvvbench.control import oscillation as O
from cvvbench.data import seeds
from cvvbench.protocol import analysis as AN
import test_e2e_tables as E
from cvvbench.runner import loader, manifest, matrix, osc_record, pool, tuning, world
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW
UNSTABLE_B1 = dict(d_db=0.0, d_s=0.01, gamma_r=1.0)


def b1(days=3, **kw):
    return RunSpec("case33bw", "33-ii", D, 0, "B1", days=days, ckpt_days=1, hp=dict(UNSTABLE_B1), **kw)


def _ref_counts(tr):
    f = O.reference_flags(tr["q"] - tr["d"], tr["qmax"], tr["q"].shape[1])
    starts = int(np.sum(f[1:] & ~f[:-1]) + f[0])
    return starts, int(f.sum()), np.flatnonzero(f[1:] & ~f[:-1]) + 1


def _same_npz(a, b):
    with np.load(a) as za, np.load(b) as zb:
        assert za.files == zb.files
        for k in za.files:
            assert np.array_equal(za[k], zb[k], equal_nan=za[k].dtype.kind in "fc"), (a.name, k)


def test_golden_hash_unchanged_with_detector():
    """The detector is read-only: the golden 1-day trajectories are bit-identical (all keys: tests/test_golden.py)."""
    import test_golden as G
    for key in sorted(G.G)[:2]:
        s = dict(G.G[key]["spec"])
        r = run(RunSpec(**s), first_day=int(G.G[key].get("first_day", 0)))
        assert r["status"] == "OK" and r["traj_sha256"] == G.G[key]["traj_sha256"]
        assert {"n_osc", "n_osc_ticks", "osc"} <= set(r) or "withheld" in r["osc"]


def test_unstable_loop_counted_run_not_aborted(tmp_path):
    d = tmp_path / "b1"
    r = run(b1(), d, return_trace=True)
    tr = r.pop("trace")
    n_ref, ticks_ref, starts_ref = _ref_counts(tr)
    assert r["status"] == "OK" and r["days"] == 3 and n_ref > O.W // 10        # many events; the run went on
    assert (r["n_osc"], r["n_osc_ticks"]) == (n_ref, ticks_ref) and r["n_br"] is None   # B1: no estimate
    m = json.loads((d / "manifest.json").read_text())
    assert m["n_osc"] == n_ref and m["osc"]["start_mismatch"] == 0
    assert m["osc"]["excerpts_stored"] == min(n_ref, osc_record.MAX_EXCERPTS)
    assert m["osc"]["excerpts_stored"] + m["osc"]["excerpts_not_stored"] == n_ref
    ex = osc_record.read_excerpts(d, m["n_osc"])
    assert len(ex) == n_ref and sum(e is not None for e in ex) == m["osc"]["excerpts_stored"]
    t_all = np.arange(3 * 1440)
    for k, e in enumerate(ex[:osc_record.MAX_EXCERPTS]):
        mt, ev = e["meta"], e["event"]
        s = mt["t_start"]
        assert s == starts_ref[k] and mt["k"] == k + 1 and mt["consistent"]
        lo, hi = max(0, s - osc_record.HALF), min(t_all[-1], s + osc_record.HALF)
        assert e["t"][0] == lo and e["t"][-1] == hi and mt["cut_before"] == (s - lo < osc_record.HALF)
        np.testing.assert_array_equal(e["q_c"], (tr["q"] - tr["d"])[lo:hi + 1])       # excerpt = the trajectory
        np.testing.assert_array_equal(e["qmax"], tr["qmax"][lo:hi + 1])
        assert e["t"][ev["t0"]] == s and e["flag"][ev["t0"]] and ev["t0"] <= ev["i_rmax"] <= ev["t1"]
        assert e["X"].shape == (len(e["t"]), 6, 6) and "Xc" not in e and mt["step"]["kind"] == "droop"
    assert any(e["t"][0] < 1440 <= e["t"][-1] for e in ex if e is not None)          # one excerpt crosses midnight


def test_resume_gives_same_counts_and_excerpts(tmp_path):
    a = run(b1(), tmp_path / "a")
    r1 = run(b1(), tmp_path / "b", stop_after_day=1)
    assert r1["status"] == "INTERRUPTED"
    ck = json.dumps(sorted(p.name for p in (tmp_path / "b").glob("ckpt_*.npz")))
    b = run(b1(), tmp_path / "b")
    assert b["traj_sha256"] == a["traj_sha256"] and ck != "[]"
    assert (b["n_osc"], b["n_osc_ticks"], b["osc"]) == (a["n_osc"], a["n_osc_ticks"], a["osc"]) and a["n_osc"] > 0
    fa = sorted(p.name for p in (tmp_path / "a").glob("osc_event_*.npz"))
    assert fa and fa == sorted(p.name for p in (tmp_path / "b").glob("osc_event_*.npz"))
    for n in fa:
        _same_npz(tmp_path / "a" / n, tmp_path / "b" / n)


def test_window_carries_over_midnight():
    """Day-end flushes do not change the flags: per-tick flags equal the one-pass reference over 3 days."""
    rng = np.random.default_rng(5); m = 6; n = 3 * 1440
    z = 1e-6 * rng.standard_normal(n)
    for a, b in ((1380, 1500), (2000, 2100), (2860, 2940)):        # three alternating episodes, two across midnight
        z[a:b] += 0.05 * (-1.0) ** np.arange(b - a)
    qc = np.outer(z, 0.5 + rng.random(m))
    qmax = np.ones((n, m))
    rec = osc_record.OscRecorder(m, 0.1, lambda c, v: np.eye(m), None, {}, {})
    for t in range(n):
        rec.tick(t, qc[t], np.zeros(m), qmax[t], 0, None)
        if (t + 1) % 1440 == 0:
            rec.end_block()
    out = rec.finish()
    f = O.reference_flags(qc, qmax, m)
    assert (out["n_osc"], out["n_osc_ticks"]) == (int(np.sum(f[1:] & ~f[:-1]) + f[0]), int(f.sum()))
    assert out["n_osc"] == 3 and f[1430:1450].all() and f[2875:2895].all()   # spans midnight: counted once
    assert out["osc"]["start_mismatch"] == 0


def test_projected_arm_excerpt_feeds_a5_audit(tmp_path, monkeypatch):
    real = ofo.OFOParams.frozen.__func__
    monkeypatch.setattr(ofo.OFOParams, "frozen",
                        classmethod(lambda cls, X0, rb, ab, vr, ad: real(cls, X0, rb, 20.0 * ab, vr, ad)))
    d = tmp_path / "b0"
    r = run(RunSpec("case33bw", "33-ii", D, 0, "B0", days=1), d)
    assert r["status"] == "OK" and r["n_osc"] > 0 and r["n_br"] == 0
    e = osc_record.read_excerpts(d, r["n_osc"])[0]
    W = world.get("case33bw")
    assert e["Xc"].shape == e["X"].shape == (len(e["t"]), 6, 6) and e["meta"]["step"]["kind"] == "ofo"
    np.testing.assert_array_equal(e["Xc"], np.broadcast_to(W.V[0], e["Xc"].shape))   # B0: the constant X0 vertex
    i = e["event"]["t0"]
    assert np.all(np.isfinite(e["X"])) and not np.array_equal(e["X"][i], e["Xc"][i])     # the true X, not X~
    P = ofo.OFOParams.frozen(W.X0, W.F.rho_bar, W.F.alpha_bar, W.F.v_ref, 0.1)      # patched: 20 x alpha_bar
    assert (e["alpha"], e["rho"]) == (P.alpha, P.rho) and e["meta"]["step"]["a_d"] == 0.1
    np.testing.assert_array_equal(e["box"], (1 - 0.1) * e["qmax"])
    assert AN.audit_osc_event(e)["verdict"] == AN.UNSTABLE                       # A5's audit reads the format


def test_learning_arm_withheld_before_freeze(tmp_path, monkeypatch):
    """Stand-in: B1 declared a learning arm. No count and no excerpt is stored (or returned) before the freeze."""
    monkeypatch.setattr(manifest, "LEARNING_ARMS", frozenset({"B1"}))
    d = tmp_path / "w"
    r = run(b1(days=1), d)
    m = json.loads((d / "manifest.json").read_text())
    for x in (r, m):
        assert not {"n_osc", "n_osc_ticks", "n_br"} & set(x) and set(x["osc"]) == {"withheld"}
    assert not list(d.glob("osc_event_*"))


def test_tuning_trial_with_n_osc_is_infeasible(tmp_path, fake_root, monkeypatch):     # noqa: F811
    monkeypatch.setattr(matrix, "TUNED", {"case33bw": ("B2",)})
    monkeypatch.setattr(matrix, "n_trials", lambda a: 3)
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T, extend=1: np.array([[0.1] * d, [0.6] * d, [0.3] * d]))
    tab = tuning.hp_table_tuning("case33bw")
    off = str(tmp_path / "off"); root = tmp_path / "res"
    rng = np.random.default_rng(2)
    for r in matrix.tuning("case33bw"):
        s = matrix.to_runspec(r, tab, off)
        A10._write_run(root, s, rng)
        if (r["arm"], r["hp_key"], r["draw"]) in (("B2", "trial1", 1001), ("B0", "", 1002)):
            mp = pool.run_dir(root, s) / "manifest.json"
            man = json.loads(mp.read_text()); man.update(n_osc=2, n_osc_ticks=70, n_br=0); mp.write_text(json.dumps(man))
    rec = tuning.evaluate("case33bw", root, off)
    tr = rec["arms"]["B2"]["trials"]; sel = rec["arms"]["B2"]["selection"]
    assert [math.isinf(t["J_tune"]) for t in tr] == [False, True, False]
    assert [t["n_osc"] for t in tr] == [0, 2, 0] and tr[1]["infeasible"] == tuning.OSC_INFEASIBLE
    assert sel["n_infeasible_osc"] == 1 and sel["n_infeasible"] == 0 and sel["flag"] is None
    assert sel["infeasible_codes"] == [] and sel["winner"] in (0, 2)
    b0 = rec["arms"]["B0"]["selection"]                                          # the untuned B0 too
    assert b0["n_infeasible_osc"] == 1 and b0["status"] == "no_feasible_configuration"


def test_run_table_columns_from_manifest(tmp_path, fake_root):                         # noqa: F811
    """runs.csv carries n_br, n_osc, n_osc_ticks from the manifest (on a failed run too), blank where absent."""
    assert loader.OSC_COLS == AN.KR5_RUN_COLS and set(loader.OSC_COLS) <= set(loader.RUN_COLS)
    n = E.n_days("33-ii", 0); rng = np.random.default_rng(1)
    base = (0.03 * rng.standard_normal((n * 1440, 3)), 0.1 * rng.standard_normal((n * 1440, 3)),
            np.where(rng.random(n * 1440) < 0.3, rng.random(n * 1440) * 0.01 + 1e-4, 0.0))
    rows, specs, res = [], [], tmp_path / "res"
    for a in ("U1", "B_nc", "B2", "N3", "B0"):
        sp = RunSpec("case33bw", "33-ii", 0, 0, a, days=n, cell_role="core", analysis_family="33-ii")
        rows.append(dict(feeder="case33bw", cell="33-ii", draw=0, seed=0, arm=a, variant="", days=n, cell_role="core",
                         analysis_family="33-ii")); specs.append(sp)
        E._write(res, sp, base, E._amp(a))
        mp = pool.run_dir(res, sp) / "manifest.json"; man = json.loads(mp.read_text())
        if a == "B2":
            man.update(n_osc=3, n_osc_ticks=95, n_br=0)
        if a == "N3":
            man.update(status="CERT_BREACH", final=True, attempts=2, n_osc=0, n_osc_ticks=0, n_br=1)
        mp.write_text(json.dumps(man))
    T = loader.load_tables(res, rows, specs, require_complete=False)
    loader.write_tables(T, tmp_path / "t")
    back = loader.read_tables(tmp_path / "t")
    got = {(r["arm"], r["metric_cell"]): r for r in back["runs"]}
    for mc in ("33-ii", "33-ii-T5"):
        assert [got[("B2", mc)][k] for k in loader.OSC_COLS] == [0, 3, 95]
        assert got[("N3", mc)]["status"] == "CERT_BREACH" and got[("N3", mc)]["n_br"] == 1
        assert all(np.isnan(float(got[("B0", mc)][k])) for k in loader.OSC_COLS)      # absent: blank, not 0
