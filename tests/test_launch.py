"""scripts/launch.py (O-18c) and portable run ids (O-18a); prompt 2026-12-25_launcher_run_ids, A8 items 1-3.

The chain on a TEMPORARY frozen copy (the dry-run ladder: 5 seeds, MV-mix 6 months, days cut): launch, interrupt,
a reboot's leftover locks, continue, status, analyse -> 'complete'; the results folder copied to another path gives
the same codes; one offline file changed -> the analysis reads the runs 'stale' and the launcher refuses. Only the
simulator parts are replaced (the recording, the tuning runs and evaluation, the offline states, run_one.run); the
bookkeeping (pool: skip, claim, retry; loader; the decisions) is the real code. Synthetic data only; no learner; the
repository's prereg/ is never written."""
import dataclasses
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tests"))
import test_analyse_dry_runs as DRY  # noqa: E402

MARK = "recs = write_records(RES)\n"
PREFIX = "import cvvbench\n" + DRY.CHILD[:DRY.CHILD.index(MARK)]     # CUT, the to_runspec wrapper, the records

CHAIN = r'''
import contextlib, io, importlib.util
from cvvbench.runner import offline, pool, run_one, loader
from cvvbench.data import seeds as SD
sp_ = importlib.util.spec_from_file_location("launch", pathlib.Path(manifest.ROOT) / "scripts" / "launch.py")
LA = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(LA)
an = LA.AN
an.SYNTHETIC_SESSION = True
assert pathlib.Path(LA.ROOT) == TMP

# ---- simulator parts replaced (synthetic files with the real formats)
def record_feeder(f, out):
    offline._write(out, {"q": np.zeros((1, 2))}, dict(version=offline.RECORDING_VERSION, feeder=f, cell="REC",
                   draw=SD.TUNING_DRAW_MIN, seed=0, days=[0], draw_class="tuning", status=["OK"]))
    g0 = np.eye(2) * (1 + len(f))
    offline._write(offline.gamma0_path(out), {"gamma0": g0}, dict(version=offline.GAMMA0_VERSION, feeder=f,
                   recording_sha256="x", draw_class="tuning", recording_draw=SD.TUNING_DRAW_MIN, recording_cell="REC",
                   gamma0_sha256=offline.gamma0_sha(g0)))
LA.record_feeder = record_feeder
LA.MB_FULL = LA.MB_COMPACT = 1e-4                                                   # synthetic traces (the check itself runs)
LA.run_tuning = lambda f, P, w, extra_arms=(): None
def evaluate_feeder(f, P):
    r = core_record(f); r["frozen_hp"] = tuning.frozen_hp(r); return r
LA.evaluate_feeder = evaluate_feeder
def escalation_record(P):
    sha = hashlib.sha256(P.record("mvrural_x2").read_bytes()).hexdigest()
    extra = record("mvrural_x2", tuning.mv_escalation_arms())
    return dict(version=tuning.RECORD_VERSION, kind=tuning.ESCALATION_KIND, feeder="mvrural_x2", core_record_sha256=sha,
                arms=extra, scores={a: {k: v["selection"].get(k) for k in ("status", "J_tune") + tuning.SCORE_KEYS}
                                    for a, v in extra.items()},
                frozen_hp=dict({a: {} for a in extra}, B7={}), cpu_h={a: 0.1 for a in extra})
LA.escalation_record = escalation_record
STATES = []
def make_states(f, P, tab):
    for a, keys in tab.items():
        for k, hp in keys.items():
            STATES.append((f, a, k))
            offline.write_state(P.offline / f / a / k, {"w": np.zeros(1)}, dict(arm=a, feeder=f, cpu_s=36.0,
                                hp_sha256=offline.hp_sha(hp)))
LA.make_states = make_states
CALLS = []; STOP = {"at": 40}
def name(spec):
    if spec.arm == "B8" and spec.cell == "33-iii":
        return "B8_30min" if spec.label_latency == 30 else "B8_inf"
    return spec.arm
def amp_s(spec):
    if spec.arm == "N3":
        return 0.6 if spec.cell in LOW else 1.3
    n = name(spec)
    return E._amp(n) if n in E.ALL or n in E.AMP else 1.0
def fake_run(spec, d=None, **kw):
    CALLS.append(manifest.run_id(spec.canonical()))
    if STOP["at"] is not None and len(CALLS) == STOP["at"]:
        (pool.run_dir(RES / "runs", spec)).mkdir(parents=True, exist_ok=True)
        raise KeyboardInterrupt                                       # a stop in the middle of a run
    n = spec.days * 1440
    g = np.random.default_rng([spec.draw, spec.seed, len(spec.cell)])
    base = (0.03 * g.standard_normal((n, 3)), 0.1 * g.standard_normal((n, 3)),
            np.where(g.random(n) < 0.3, g.random(n) * 0.01 + 1e-4, 0.0))
    E._write(RES / "runs", spec, base, amp_s(spec), own=0.01 if spec.arm != "U1" else 0.0, zero_vm=True, code=code)
    return json.loads((pool.run_dir(RES / "runs", spec) / "manifest.json").read_text())
run_one.run = fake_run
LOW = ("33-i", "33-iii", "MV-mix")

def main(*a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = LA.main([str(x) for x in a])
    return rc, buf.getvalue()

# A10 W-1: the launcher needs a passing post-freeze golden check next to the results. Built through the normal
# functions (golden.postfreeze_result / write_result), here with a synthetic post-freeze reference compared with itself
# (the Linux pre-freeze values with nothing withheld): no golden episode is run in this chain.
from cvvbench.runner import golden as GD
REF_ = json.loads((pathlib.Path(sys.argv[2]) / "golden" / GD.TOLERANCE_NAME).read_text(encoding="utf-8"))
for e_ in REF_["episodes"].values():
    e_["withheld"] = []
def postcheck(res_dir):
    r_ = GD.postfreeze_result(REF_, REF_, hashlib.sha256(json.dumps(REF_, sort_keys=True).encode()).hexdigest())
    assert r_["passed"], r_["differences"]
    GD.write_result(GD.result_path(res_dir), r_)
out = {}
out["plan"] = main(RES, "--plan")
postcheck(RES)
r1 = main(RES, "--workers", 1); out["first"] = r1[0]
if r1[0] != 130:
    sys.stderr.write("FIRST LAUNCH: " + r1[1][-4000:])
out["lock_after_stop"] = (RES / "launch" / "LOCK").exists()
done1 = set(CALLS[:-1])
# a reboot: the launcher's lock of a dead process, and a run LOCK left in a folder that is not finished
(RES / "launch" / "LOCK").write_text("4194000 x")
P = LA.Paths(RES)
specs, _ = LA._specs(P, LA.stage_rows(P, "core"))
todo = [s for s in specs if loader.read_run(P.runs, s, need_trace=False)[0] != "OK"]
d = pool.run_dir(P.runs, todo[-1]); d.mkdir(parents=True, exist_ok=True); (d / "LOCK").write_text("1")
out["status_mid"] = main(RES, "--status")
STOP["at"] = None; n1 = len(CALLS)
out["second"] = main(RES, "--workers", 1)
second = CALLS[n1:]
out["repeated"] = len(done1 & set(second))
out["n_calls_second"] = len(second); out["n_unique"] = len(set(CALLS))
out["status_end"] = main(RES, "--status")
out["decisions"] = json.loads((RES / "launch" / "decisions.json").read_text())
out["states"] = sorted(set(STATES))
(RES / "timing").mkdir(parents=True, exist_ok=True)
arms = sorted({s for s in ("B_nc", "B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2",
                             "N3", "U1", "U2")})
(RES / "timing" / "timing.json").write_text(json.dumps(dict(results={f"{f}/x/{a}": dict(wall_tick_median_s=1e-3,
    wall_tick_p99_s=2e-3) for f in ("case33bw", "mvrural_x2") for a in arms})))
m = an.run(RES, TMP / "out"); out["analyse"] = {k: m.get(k) for k in ("status", "escalation_triggered", "audit_cells")}
import shutil
MOVED = TMP / "elsewhere" / "deep" / "results"; shutil.copytree(RES, MOVED)
m2 = an.run(MOVED, TMP / "out_moved"); out["moved_status"] = m2["status"]
out["same_codes"] = json.loads((TMP / "out" / "codes.json").read_text()) == json.loads((TMP / "out_moved" / "codes.json").read_text())
st = MOVED / "offline" / "case33bw" / "N3" / "frozen"
meta = json.loads(st.with_suffix(".json").read_text())
offline.write_state(st, {"w": np.ones(1)}, {k: v for k, v in meta.items() if k not in ("sha256", "file", "version")})
m3 = an.run(MOVED, TMP / "out_stale"); out["stale_status"] = m3["status"]
postcheck(MOVED)
out["launch_stale"] = main(MOVED, "--workers", 1)
print("RESULT " + json.dumps(out, default=str))
'''


@pytest.fixture(scope="module")
def chain(tmp_path_factory):
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    tmp = tmp_path_factory.mktemp("launch")
    DRY._copy_frozen(tmp)
    env = dict(os.environ, PYTHONPATH=str(tmp / "src"))
    p = subprocess.run([sys.executable, "-c", PREFIX + CHAIN, str(tmp), str(REPO / "tests")], env=env,
                       capture_output=True, text=True, timeout=7200)
    assert p.returncode == 0, p.stderr[-5000:]
    out = json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    return tmp, out


ARM_WORD = re.compile(r"\b(B\d{1,2}|N\d|U\d|B_nc|B\d_\w+)\b")
OUTCOME_WORD = re.compile(r"(?i)\b(cost|J_\w+|VM|violation|breach|CERT_|SOLVER|ESTIMATOR_FAIL|CRASH|excess|ratio)\b")


def test_chain_interrupt_continue_complete(chain):
    _, out = chain
    assert out["plan"][0] == 0 and "escalation" in out["plan"][1]
    assert out["first"] == 130 and not out["lock_after_stop"]          # stopped; the lock released
    rc, text = out["second"]
    assert rc == 0, text[-3000:]
    assert "run locks of a stopped launcher removed" in text
    assert "post-freeze golden check passed on" in text and "sha256" in text     # A10 W-1: logged
    assert out["repeated"] == 0                                         # finished runs are not repeated
    assert out["n_calls_second"] > 0
    dec = out["decisions"]
    assert dec["escalation"] == dict(triggered=["33-i", "33-iii", "MV-mix"], runnable=["33-i", "MV-mix"],
                                     not_run=["33-iii"])
    assert {"33-i", "MV-mix"} <= set(dec["audit"]["cells"])
    assert ("mvrural_x2", "N3", "frozen") in [tuple(x) for x in out["states"]]
    a = out["analyse"]
    assert a["status"] == "complete", a["status"]
    assert a["escalation_triggered"] == dec["escalation"]["triggered"]


def test_status_prints_no_outcome(chain):
    _, out = chain
    for key in ("status_mid", "status_end"):
        rc, text = out[key]
        assert rc == 0
        assert not ARM_WORD.search(text), (key, ARM_WORD.search(text))
        assert not OUTCOME_WORD.search(text), (key, OUTCOME_WORD.search(text))
        assert "estimated time" in text
    assert re.search(r"core\s+\d+ done, \d+ failed, \d+ left of \d+", out["status_mid"][1])
    assert re.search(r"core\s+(\d+) done, 0 failed, 0 left of \1", out["status_end"][1])
    rc, text = out["second"]                                            # the run log: decisions and counts only
    assert not ARM_WORD.search(text) and not OUTCOME_WORD.search(text), text[-2000:]


def test_portable_ids_and_stale(chain):
    _, out = chain
    assert out["moved_status"] == "complete"
    assert out["same_codes"]                                            # O-18a: the ids hold no absolute path
    assert out["stale_status"].startswith("incomplete: runs {'stale':"), out["stale_status"]
    rc, text = out["launch_stale"]
    assert rc == 3 and "stale" in text, text[-2000:]


B1LAST = r'''
import importlib.util
from cvvbench.runner import offline, pool, loader
sp_ = importlib.util.spec_from_file_location("launch", pathlib.Path(manifest.ROOT) / "scripts" / "launch.py")
LA = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(LA)
an = LA.AN
an.SYNTHETIC_SESSION = True
d_ = RES / "tuning_record"; d_.mkdir(parents=True, exist_ok=True); recs = {}
for f in ("case33bw", "mvrural_x2"):                    # B1's winner outside the 1547 ranges: B1-1547 rows exist
    r = core_record(f); r["arms"]["B1"]["winner_inside_1547"] = False
    r["arms"]["B1"]["selection_1547"] = dict(status="OK", hp={"x": 1.0})
    r["frozen_hp"] = tuning.frozen_hp(r); LA.write_record(LA.Paths(RES), r, d_ / f"{f}.json"); recs[f] = r
core, info = matrix.core_rows(rm, recs)
hp = {f: tuning.frozen_hp(recs[f]) for f in recs}
def write(rows):
    for r in rows:
        sp = matrix.to_runspec(r, hp, str(RES / "offline")); n = sp.days * 1440
        g = np.random.default_rng([r["draw"], r["seed"], len(r["cell"])])
        base = (0.03 * g.standard_normal((n, 3)), 0.1 * g.standard_normal((n, 3)),
                np.where(g.random(n) < 0.3, g.random(n) * 0.01 + 1e-4, 0.0))
        name = r["arm"] + {"L30": "_30min", "Linf": "_inf"}.get(r.get("variant") or "", "")
        amp = 1.3 if r["arm"] == "N3" else (E._amp(name) if name in E.ALL or name in E.AMP else 1.0)
        E._write(RES / "runs", sp, base, amp, own=0.01 if r["arm"] != "U1" else 0.0, zero_vm=True, code=code)
b15 = [r for r in core if r["cell_role"] == "b1_1547"]
write([r for r in core if r["cell_role"] != "b1_1547"])
(RES / "timing").mkdir(parents=True)
arms = sorted({r["arm"] for r in core})
(RES / "timing" / "timing.json").write_text(json.dumps(dict(results={f"{f}/x/{a}": dict(wall_tick_median_s=1e-3,
    wall_tick_p99_s=2e-3) for f in recs for a in arms})))
P = LA.Paths(RES)
LA.stage_escalation_decision(P, 1); LA.stage_audit_decision(P, 1)      # B1-1547 not run yet
dec = json.loads((RES / "launch" / "decisions.json").read_text())
m1 = an.run(RES, TMP / "out1")                                          # the final analysis requires the rows
write(b15)
if dec["audit"]["cells"]:
    write(matrix.audit_rows(dec["audit"]["comparators"], rm))
m2 = an.run(RES, TMP / "out2")
print("RESULT " + json.dumps(dict(info_b15=info["b1_1547"], ck=info["checkpoint"], dec=dec, m1=m1["status"],
                                  m2=m2["status"], m2_b15=m2.get("b1_1547"), n_b15=len(b15)), default=str))
'''


@pytest.mark.slow
def test_b1_1547_last_decisions_then_required(tmp_path):
    """O-19b: with 'outside the cap, runs last' the launcher's decisions are made before the B1-1547 rows run (the
    Analysis reads them as 'not run yet'); the final analysis refuses without them and completes with them."""
    import test_b1_1547_analyse as B1T
    from cvvbench.runner import matrix
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    DRY._copy_frozen(tmp_path)
    rm = matrix.generate(str(tmp_path / "decision.json"), 5, 6, (), escalation_not_run=("33-iii",),
                         b1_1547="outside the cap, runs last (KR-6)")
    B1T._freeze(tmp_path, rm)
    env = dict(os.environ, PYTHONPATH=str(tmp_path / "src"))
    p = subprocess.run([sys.executable, "-c", PREFIX + B1LAST, str(tmp_path), str(REPO / "tests")], env=env,
                       capture_output=True, text=True, timeout=7200)
    assert p.returncode == 0, p.stderr[-5000:]
    out = json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    assert out["info_b15"] == {"case33bw": "rows", "mvrural_x2": "rows"} and out["n_b15"] > 0
    assert out["ck"]["b1_1547"].startswith("outside the cap")
    assert "escalation" in out["dec"] and "audit" in out["dec"]
    assert out["m1"].startswith("incomplete: runs {'missing': %d}" % out["n_b15"]), out["m1"]
    assert out["m2"] == "complete", out["m2"]
    assert out["m2_b15"] == {"case33bw": "rows", "mvrural_x2": "rows"}


# ------------------------------------------------------------------ fast parts (the repository, not frozen)
def _launch():
    sp = importlib.util.spec_from_file_location("launch_t", REPO / "scripts" / "launch.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def test_refused_without_freeze(tmp_path, capsys):
    LA = _launch()
    assert LA.main([str(tmp_path / "res"), "--workers", "1"]) == 3
    assert "not frozen" in capsys.readouterr().err
    assert not (tmp_path / "res").exists()                              # nothing written before the lock


def test_plan_before_freeze(capsys):
    LA = _launch()
    assert LA.main(["--plan"]) == 0
    text = capsys.readouterr().out
    for st in LA.STAGES:
        assert st in text
    assert not (REPO / "prereg" / "SHA256SUMS").exists()


def test_run_id_independent_of_offline_root(tmp_path):
    """O-18a unit: the same row under two offline roots has one run id; paths resolve under each root."""
    from cvvbench.runner import manifest, matrix, run_one
    row = dict(feeder="case33bw", cell="33-ii", draw=0, seed=0, arm="N3", cell_role="core", analysis_family="33-ii")
    hp = {"case33bw": {"N3": {"a": 1.0}}}
    s1 = matrix.to_runspec(row, hp, str(tmp_path / "x" / "offline"))
    s2 = matrix.to_runspec(row, hp, str(tmp_path / "y" / "z" / "offline"))
    assert manifest.run_id(s1.canonical()) == manifest.run_id(s2.canonical())
    assert "offline_root" not in s1.canonical() and s1.canonical()["offline_state"] == "case33bw/N3/frozen"
    assert s2.offline_path("offline_state") == tmp_path / "y" / "z" / "offline" / "case33bw" / "N3" / "frozen"
    plain = run_one.RunSpec("case33bw", "33-ii", 0, 0, "B0")
    assert "offline_root" not in plain.canonical()                     # ids of specs without offline files unchanged
    with pytest.raises(ValueError):
        dataclasses.replace(s1, offline_state="/abs/path")
    with pytest.raises(ValueError):
        dataclasses.replace(s1, offline_state="../out")


def test_resources_refused(tmp_path):
    LA = _launch()
    with pytest.raises(LA.LaunchRefused, match="free disk"):
        LA.check_resources(LA.Paths(tmp_path / "r"), 1, 1e12)
    with pytest.raises(LA.LaunchRefused, match="memory"):
        LA.check_resources(LA.Paths(tmp_path / "r"), 10**6, 0.0)


def test_stale_reason_unit(tmp_path):
    import numpy as np
    from cvvbench.runner import matrix, offline
    row = dict(feeder="case33bw", cell="33-ii", draw=0, seed=0, arm="N3", cell_role="core", analysis_family="33-ii")
    s = matrix.to_runspec(row, {"case33bw": {"N3": {}}}, str(tmp_path / "off"))
    assert offline.stale_reason(s, {}) is not None                      # files missing
    offline.write_state(s.offline_path("offline_state"), {"w": np.zeros(1)}, dict(arm="N3", feeder="case33bw"))
    g0 = np.eye(2)
    offline._write(s.offline_path("gamma0"), {"gamma0": g0}, dict(version=offline.GAMMA0_VERSION, feeder="case33bw",
                   gamma0_sha256=offline.gamma0_sha(g0)))
    man = dict(offline_state_sha256=offline._sha_file(s.offline_path("offline_state").with_suffix(".npz")),
               gamma0_sha256=offline.gamma0_sha(g0))
    assert offline.stale_reason(s, man) is None
    offline._write(s.offline_path("gamma0"), {"gamma0": 2 * g0}, dict(version=offline.GAMMA0_VERSION, feeder="case33bw",
                   gamma0_sha256=offline.gamma0_sha(2 * g0)))
    assert "gamma0" in offline.stale_reason(s, man)


def test_top_j_rule_fr_9_8():
    """FR D-028 §9.8: ascending J_tune, ties to the lower trial number, finite only, fewer rows if fewer trials."""
    from cvvbench.runner import tuning
    hps = {f"trial{i}": {"i": i} for i in range(6)}
    rec = dict(arms=dict(B2=dict(trials=[dict(trial=0, J_tune=2.0), dict(trial=1, J_tune="inf"), dict(trial=2, J_tune=1.0),
                                         dict(trial=3, J_tune=1.0), dict(trial=4, J_tune=0.5), dict(trial=5, J_tune=3.0)]),
                         N3=dict(trials=[dict(trial=0, J_tune=float("inf")), dict(trial=1, J_tune=0.7),
                                         dict(trial=2, J_tune="inf")])))
    t = tuning.top_j(rec, "B2", hps)
    assert t["trials"] == [4, 2, 3, 0] and t["hp"]["top1"] == {"i": 4} and t["hp"]["top4"] == {"i": 0}
    assert t["note"] == "5 finite of 6 trials"
    n = tuning.top_j(rec, "N3", hps)
    assert n["trials"] == [1] and list(n["hp"]) == ["top1"] and n["note"] == "1 finite of 3 trials"


def test_st_rows_fewer_and_runspec(monkeypatch):
    from cvvbench.runner import matrix, tuning
    rows = [r for r in matrix.secondary_st() if r["feeder"] == "case33bw"]
    st = {"case33bw": {"B_nc": {}, "U1": {}, **{a: {"top1": {}, "top2": {}} for a in matrix.TUNED["case33bw"]}}}
    monkeypatch.setattr(tuning, "st_table", lambda recs, root: (st, {}))
    keep, tab, _ = tuning.evaluation_rows(rows, {"case33bw": {}}, None)
    assert tab is st and all(r["hp_key"] in ("", "top1", "top2") for r in keep)
    assert len(keep) == len(rows) - 2 * len(matrix.TUNED["case33bw"])
    assert [r["cell_role"] for r in matrix.run_order(keep)][:2] == ["secondary_T_ref"] * 2
    r = next(x for x in keep if x["hp_key"] == "top2" and x["arm"] == "B2")
    assert tuning.runspec(r, {"case33bw": {}}, st, "/off").hp == {}
    with pytest.raises(matrix.MissingHyperparameters):
        tuning.runspec(r, {"case33bw": {}}, None, "/off")


def test_edited_tuning_record_refused(tmp_path, monkeypatch):
    """A10 R-2: the launcher records each record's full sha256 in launch/decisions.json when it writes it; an
    edited record, or one without a recorded hash, is refused by the launcher and by analyse.py; analyse also
    re-derives the record from the tuning folders (tuning.evaluate) and refuses a difference."""
    import json as J
    import math
    from cvvbench.runner import tuning
    LA = _launch(); AN = LA.AN
    P = LA.Paths(tmp_path)
    rec = {"version": tuning.RECORD_VERSION, "feeder": "case33bw", "arms": {"B2": {"selection": {"J_tune": math.inf,
           "terms": {"m_i": 1.0, "m_ii": 2.0, "m_iii": 3.0, "VM": 0.0}}}}}
    LA.write_record(P, rec, P.record("case33bw"))
    LA.write_record(P, dict(rec, feeder="mvrural_x2"), P.record("mvrural_x2"))
    dec = J.loads(P.decisions.read_text())["records"]
    assert dec["case33bw.json"] == AN._sha(P.record("case33bw")) and len(dec["case33bw.json"]) == 64
    LA.check_records(P)
    recs, _ = AN.tuning_records(tmp_path)                                      # equal: accepted
    edited = J.loads(P.record("case33bw").read_text())
    edited["arms"]["B2"]["selection"]["terms"]["m_ii"] = 0.5                   # a comparator term changed by hand
    P.record("case33bw").write_text(J.dumps(edited, indent=1, sort_keys=True))
    with pytest.raises(LA.LaunchRefused, match="differs"):
        LA.check_records(P)
    with pytest.raises(AN.AnalysisRefused, match="differs"):
        AN.tuning_records(tmp_path)
    LA.write_record(P, rec, P.record("case33bw"))                                # restored by the launcher path
    tuning.write_record(dict(rec, feeder="mvrural_x2", note=1), P.esc_record)    # written outside the launcher
    with pytest.raises(LA.LaunchRefused, match="no sha256"):
        LA.check_records(P)
    P.esc_record.unlink()
    (tmp_path / "tuning" / "case33bw").mkdir(parents=True)                       # re-derivation from the folders
    monkeypatch.setattr(tuning, "evaluate", lambda f, root, off, **k: dict(rec, feeder=f))
    with pytest.raises(AN.AnalysisRefused, match="P2-2"):                        # a feeder's folder is missing
        AN.rederive_records(tmp_path, recs, None)
    monkeypatch.setattr(AN, "SYNTHETIC_SESSION", True)
    assert AN.rederive_records(tmp_path, recs, None) == {"case33bw.json": "equal", "mvrural_x2.json": "no tuning folder"}
    monkeypatch.setattr(AN, "SYNTHETIC_SESSION", False)
    (tmp_path / "tuning" / "mvrural_x2").mkdir()
    monkeypatch.setattr(tuning, "evaluate", lambda f, root, off, **k: dict(rec, feeder=f))
    assert AN.rederive_records(tmp_path, recs, None) == {"case33bw.json": "equal", "mvrural_x2.json": "equal"}
    monkeypatch.setattr(tuning, "evaluate", lambda f, root, off, **k: dict(edited, feeder=f))
    with pytest.raises(AN.AnalysisRefused, match="tuning.evaluate"):
        AN.rederive_records(tmp_path, recs, None)


def test_real_freeze_needs_launch_and_tuning_folders(tmp_path, monkeypatch):
    """A10 R-2 residue: outside a synthetic session, a results folder without launch/ or tuning/ is refused (the
    lock is replaced here: no freeze in the repository)."""
    AN = _launch().AN
    monkeypatch.setattr(AN, "lock", lambda out: {})
    assert AN.SYNTHETIC_SESSION is False
    res = tmp_path / "res"; res.mkdir()
    m = AN.run(res, tmp_path / "o1")
    assert m["status"].startswith("refused:") and "decisions.json is missing" in m["status"]
    (res / "launch").mkdir(); (res / "launch" / "decisions.json").write_text("{}")
    m = AN.run(res, tmp_path / "o2")
    assert m["status"].startswith("refused:") and "tuning is missing" in m["status"]
    (res / "tuning").mkdir()
    m = AN.run(res, tmp_path / "o3")
    assert "A10 R-2" not in m["status"]                                         # passes this check (then stops later)
    AN.SYNTHETIC_SESSION = True
    m = AN.run(tmp_path / "res2", tmp_path / "o4")
    assert "A10 R-2" not in m["status"]


def test_launcher_needs_a_passing_post_freeze_check(tmp_path):
    """A10 W-1: missing, failed, other platform, other code tree -> refused; passing -> accepted (reference sha kept)."""
    import copy
    from cvvbench.runner import golden
    LA = _launch()
    P = LA.Paths(tmp_path / "results")
    with pytest.raises(LA.LaunchRefused, match="no post-freeze golden check result"):
        LA.check_postfreeze(P)
    R = golden.load(golden.GOLDEN_DIR / golden.TOLERANCE_NAME)
    for e in R["episodes"].values():
        e["withheld"] = []
    sha = "a" * 64
    path = golden.result_path(P.results)
    assert path == tmp_path / golden.POSTFREEZE_RESULT
    g = copy.deepcopy(R); k = sorted(g["episodes"])[0]; g["episodes"][k]["cost"][0]["sum"] *= 1 + 1e-8
    golden.write_result(path, golden.postfreeze_result(R, g, sha))                 # failed through the normal function
    with pytest.raises(LA.LaunchRefused, match="did not pass"):
        LA.check_postfreeze(P)
    ok = golden.postfreeze_result(R, R, sha)
    assert ok["passed"]
    golden.write_result(path, dict(ok, platform="windows-x86_64" if golden.platform_tag() != "windows-x86_64"
                                   else "linux-x86_64"))
    with pytest.raises(LA.LaunchRefused, match="checked on"):
        LA.check_postfreeze(P)
    golden.write_result(path, dict(ok, code_tree_sha256="0" * 64))
    with pytest.raises(LA.LaunchRefused, match="another code tree"):
        LA.check_postfreeze(P)
    golden.write_result(path, dict(ok, reference_sha256=None))
    with pytest.raises(LA.LaunchRefused, match="SHA-256 of the post-freeze reference"):
        LA.check_postfreeze(P)
    golden.write_result(path, ok)
    assert LA.check_postfreeze(P)["reference_sha256"] == sha
