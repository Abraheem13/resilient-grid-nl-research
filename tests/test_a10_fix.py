"""A10 / A7 findings fix and FR D-027 (A8 part): tuning driver, F-6 lock, m-3 listed draws, freeze script,
run loader, failed-run policy, F-1 trials, F-2 ladder inheritance. Synthetic run folders only: no arm runs on a
tuning or evaluation draw, the repository's prereg/ is never written (asserted), no outcome is printed."""
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

import numpy as np
import pytest
import yaml

from cvvbench.data import schedules, seeds
from cvvbench.protocol import metrics as M
from cvvbench.protocol import stats
from cvvbench.runner import loader, manifest, matrix, pool, tuning
from cvvbench.runner.run_one import RunSpec

REPO = pathlib.Path(__file__).resolve().parents[1]
ARMS = yaml.safe_load((REPO / "configs" / "methods" / "arms.yaml").read_text())["arms"]
TH = yaml.safe_load((REPO / "prereg" / "thresholds.yaml").read_text())


@pytest.fixture
def fake_root(monkeypatch):
    """Dummy ROOT entropy so that schedules of tuning / evaluation draws can be rebuilt (no run, no outcome)."""
    real = seeds.root
    monkeypatch.setattr(seeds, "root", lambda d: real(d) if d == seeds.TIMING_DRAW else 987654321)


# ------------------------------------------------------------------------------- A7 F-1: trials from arms.yaml
def test_matrix_trials_equal_arms_yaml_for_every_tuned_arm():
    tuned = set(matrix.TUNED["case33bw"]) | set(matrix.TUNED["mvrural_x2"]) | (set(matrix.MV_UNTUNED) - {"B7"})
    for a in tuned:
        assert matrix.n_trials(a) == ARMS[a]["trials"] > 0, a
    assert matrix.n_trials("B1") == 64 == ARMS["B1"]["trials"]
    for f in matrix.TUNED:
        rows = matrix.tuning(f)
        for a in matrix.TUNED[f]:
            n = sum(r["arm"] == a and r["cell_role"] == "tuning" for r in rows)
            assert n == len(schedules.TP_DRAWS) * ARMS[a]["trials"], (f, a)
    with pytest.raises(ValueError):
        matrix.n_trials("B7")                      # reuses B8
    with pytest.raises(ValueError):
        matrix.n_trials("U1")


# ------------------------------------------------------------------------------- A7 F-2 / D-027 §9: ladder record
def test_escalation_inherits_recorded_ladder_without_defaults(tmp_path):
    with pytest.raises(TypeError):
        matrix.escalation("33-iii")               # no default
    with pytest.raises(ValueError):
        matrix.escalation("33-iii", {"seeds": 10})
    with pytest.raises(ValueError):
        matrix.escalation("33-iii", {"seeds": 9, "mv_months": 12})
    p = tmp_path / "run_matrix.yaml"
    p.write_text(yaml.safe_dump({"ladder": {"seeds": 8, "mv_months": 6, "secondaries": []}}))
    lad = matrix.recorded_ladder(p)
    assert lad == {"seeds": 8, "mv_months": 6}
    ev = [r for r in matrix.escalation("MV-mix", lad) if r["cell_role"] == "escalation"]
    assert {r["seed"] for r in ev} == set(range(8)) and {r["days"] for r in ev} == {183}
    assert {r.get("episode_days") for r in ev} == {183}
    tun = [r for r in matrix.escalation("MV-mix", lad) if r["cell_role"] == "escalation_tuning"]
    assert "B7" not in {r["arm"] for r in tun}            # B7 reuses B8's TP-2 winner
    (tmp_path / "bad.yaml").write_text("runs: []\n")
    with pytest.raises(ValueError):
        matrix.recorded_ladder(tmp_path / "bad.yaml")


# ------------------------------------------------------------------------------- m-3: listed draws only
def test_listed_draws_and_audit_branch():
    L = lambda c, d, s: seeds.listed(c, d, s, TH)
    for c, ds in TH["draws"]["evaluation"].items():
        for d in ds:
            assert L(c, d, 0) and L(c, d, 9) and L(c, d, 10_000) and L(c, d, 10_004)
        assert not L(c, max(ds) + 1, 0) and not L(c, ds[0], 10) and not L(c, ds[0], 10_005)
    assert L("TP-1", 1000, 0) and L("TP-2", 1002, 0) and L("TP-1", 1003, 0)
    assert not L("TP-1", 1004, 0) and not L("TP-1", 1000, 1) and not L("33-ii", 1000, 0)
    assert L("REC", 1000, 0) and not L("REC", 1001, 0) and L("33-ii", 2000, 0) and not L("X", 0, 0)


# ------------------------------------------------------------------------------- F-6: the code lock
def _fake_prereg(tmp, code_sha, monkeypatch, root_entropy=42):
    (tmp / "thresholds.yaml").write_text(yaml.safe_dump(dict(TH, seeds=dict(TH["seeds"], root_entropy=root_entropy),
                                                            statistics=dict(TH["statistics"], analysis_entropy=77))))
    (tmp / "SHA256SUMS").write_text(f"{code_sha}  {manifest.CODE_TREE_KEY}\n")
    monkeypatch.setattr(manifest, "PREREG", tmp)


def test_code_lock_refuses_changed_code(tmp_path, monkeypatch):
    real = manifest.code_tree_sha()
    _fake_prereg(tmp_path, real, monkeypatch)
    assert manifest.frozen() and manifest.check_code() == real
    assert seeds.root(0) == 42 and stats.frozen_entropy() == 77
    _fake_prereg(tmp_path, "0" * 64, monkeypatch)
    assert manifest.frozen()                                          # files fine, code differs
    for f in (manifest.check_code, lambda: seeds.root(0), stats.frozen_entropy):
        with pytest.raises(manifest.CodeChangedError):
            f()
    assert seeds.root(seeds.TIMING_DRAW) == seeds.ROOT_TIMING          # timing is never locked
    (tmp_path / "SHA256SUMS").write_text("")                           # no @code_tree entry
    with pytest.raises(manifest.CodeChangedError):
        manifest.check_code()


def test_run_one_refuses_changed_code_and_unlisted_draw(tmp_path, monkeypatch):
    from cvvbench.runner import run_one
    _fake_prereg(tmp_path, "0" * 64, monkeypatch)
    with pytest.raises(manifest.CodeChangedError):
        run_one.run(RunSpec("case33bw", "33-ii", 0, 0, "B0", days=0))
    _fake_prereg(tmp_path, manifest.code_tree_sha(), monkeypatch)
    with pytest.raises(seeds.FreezeError):
        run_one.run(RunSpec("case33bw", "33-ii", 7, 0, "B0", days=0))   # draw 7 is not listed
    with pytest.raises(seeds.FreezeError):
        run_one.run(RunSpec("case33bw", "33-i", 0, 10, "B0", days=0))   # seed 10 is neither 0-9 nor audit


# ------------------------------------------------------------------------------- freeze script on a temp copy
FILL = dict(root_entropy=111111111111, g2_ho_holdout_seed=222222222, analysis_entropy=333333333333)


def _copy_tree(tmp):
    for d in ("src", "configs", "scripts", "prereg"):
        shutil.copytree(REPO / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "SHA256SUMS*"))
    for f in ("pyproject.toml", "uv.lock"):
        shutil.copy2(REPO / f, tmp / f)


def _fill(tmp):
    th = yaml.safe_load((tmp / "prereg" / "thresholds.yaml").read_text())
    th["status"] = "frozen"
    th["seeds"]["root_entropy"] = FILL["root_entropy"]; th["seeds"]["g2_ho_holdout_seed"] = FILL["g2_ho_holdout_seed"]
    th["statistics"]["analysis_entropy"] = FILL["analysis_entropy"]
    th["tuning"]["schedules_document_sha256"] = "a" * 64
    th["budget"]["expected_core_cpu_h"]["checkpoint"] = 180.0
    th["budget"]["wall_time_h_checkpoint"] = 26.0
    th["budget"]["ladder_step_applied"] = 1
    (tmp / "prereg" / "thresholds.yaml").write_text(yaml.safe_dump(th, sort_keys=False))
    (tmp / "prereg" / "run_matrix.yaml").write_text(yaml.safe_dump(dict(projection="wolfe3",
                                                                        ladder=dict(seeds=10, mv_months=12), runs=[])))


def _git(tmp, *a):
    """Git in the TEMPORARY copy only (a fixture repository; the project's repository is never touched)."""
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    r = subprocess.run(["git", "-C", str(tmp), *a], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def _commit_all(tmp):
    if not (tmp / ".git").exists():
        _git(tmp, "init", "-q"); (tmp / ".gitignore").write_text("__pycache__/\n*.pyc\n")
    _git(tmp, "add", "-A"); _git(tmp, "commit", "-q", "-m", "fixture", "--allow-empty")
    return _git(tmp, "rev-parse", "HEAD").strip()


def _freeze(tmp, *args):
    env = dict(os.environ, PYTHONPATH=str(tmp / "src"))
    return subprocess.run([sys.executable, str(tmp / "scripts" / "freeze.py"), *args], env=env, capture_output=True,
                          text=True, timeout=600, cwd=tmp)


CHECK = r'''
import json
from cvvbench.runner import manifest
from cvvbench.data import seeds
out = dict(root=str(manifest.ROOT), frozen=manifest.frozen())
try:
    manifest.check_code(); out["code"] = "ok"; out["root0"] = seeds.root(0)
except manifest.CodeChangedError as e:
    out["code"] = "refused"
print("RESULT " + json.dumps(out))
'''


def _check(tmp):
    env = dict(os.environ, PYTHONPATH=str(tmp / "src"))
    p = subprocess.run([sys.executable, "-c", CHECK], env=env, capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])


def test_freeze_script_dry_run_default_and_lock_on_temp_copy(tmp_path):
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    _copy_tree(tmp_path)
    sums = tmp_path / "prereg" / "SHA256SUMS"
    h = _freeze(tmp_path, "--help")
    assert h.returncode == 0 and "STOP all non-timing runs" in h.stdout and "post-results" in h.stdout
    r = _freeze(tmp_path)                                               # repository draft: refused, nothing written
    assert r.returncode == 2 and "REFUSED" in r.stdout and "placeholder" in r.stdout and not sums.exists()
    r = _freeze(tmp_path, "--write")
    assert r.returncode == 2 and not sums.exists()                      # refuses to write a draft even with --write
    _fill(tmp_path)
    r = _freeze(tmp_path)
    assert r.returncode == 2 and "not a git checkout" in r.stdout and not sums.exists()     # D-028: clean checkout
    head = _commit_all(tmp_path)
    (tmp_path / "src" / "cvvbench" / "untracked_note.py").write_text("x = 1\n")
    r = _freeze(tmp_path)
    assert r.returncode == 2 and "untracked_note.py" in r.stdout and not sums.exists()     # untracked file refused
    (tmp_path / "src" / "cvvbench" / "untracked_note.py").unlink()
    (tmp_path / "configs" / "local.ignored").write_text("x")
    (tmp_path / ".gitignore").write_text("__pycache__/\n*.pyc\n*.ignored\n")
    r = _freeze(tmp_path)
    assert r.returncode == 2 and "local.ignored" in r.stdout                               # ignored file refused too
    (tmp_path / "configs" / "local.ignored").unlink(); head = _commit_all(tmp_path)
    r = _freeze(tmp_path)
    assert r.returncode == 0 and "DRY RUN" in r.stdout and not sums.exists(), r.stdout
    assert f"# commit {head}" in r.stdout
    assert manifest.CODE_TREE_KEY in r.stdout and str(tmp_path) in r.stdout
    r = _freeze(tmp_path, "--write")
    assert r.returncode == 0 and sums.exists(), r.stdout
    out = _check(tmp_path)
    assert out["frozen"] and out["code"] == "ok" and out["root0"] == FILL["root_entropy"]
    assert pathlib.Path(out["root"]) == tmp_path
    r = _freeze(tmp_path, "--write")
    assert r.returncode == 2 and "amendment" in r.stdout                # a second freeze is an amendment
    f = tmp_path / "src" / "cvvbench" / "runner" / "matrix.py"
    f.write_text(f.read_text() + "\n# a post-freeze change\n")
    assert _check(tmp_path)["code"] == "refused"                       # changed code is refused
    r = _freeze(tmp_path, "--write", "--amend", "1", "--reason", "test fix")
    assert r.returncode == 2 and "matrix.py" in r.stdout                # modified, uncommitted: refused
    _commit_all(tmp_path)
    r = _freeze(tmp_path, "--write", "--amend", "1", "--reason", "test fix")
    assert r.returncode == 0 and (tmp_path / "prereg" / "SHA256SUMS.amendment0").exists()
    assert sums.read_text().startswith("# amendment 1: test fix\n# commit ") and _check(tmp_path)["code"] == "ok"
    assert not (REPO / "prereg" / "SHA256SUMS").exists()


# ------------------------------------------------------------------------------- D-027 §4: retry once, then record
def test_failed_twice_is_recorded_and_final(tmp_path, monkeypatch):
    from cvvbench.runner import checkpoint, run_one
    calls = []

    def fake(status_seq):
        def run(spec, d):
            st = status_seq[len(calls)]; calls.append(st)
            out = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status=st)
            d.mkdir(parents=True, exist_ok=True); checkpoint.write_json_atomic(d / "manifest.json", out)
            return out
        return run
    sp = RunSpec("case33bw", "33-ii", 2000, 0, "B2", days=1)
    d = pool.run_dir(tmp_path, sp)
    monkeypatch.setattr(run_one, "run", fake(["ESTIMATOR_FAIL", "ESTIMATOR_FAIL"]))
    r = pool.run_with_retry(sp, d)
    assert r["final"] and r["attempts"] == 2 and r["status"] == "ESTIMATOR_FAIL" and len(calls) == 2
    assert (d / "attempt1.json").exists() and pool._done(d, sp)            # final: never retried again
    calls.clear(); d2 = pool.run_dir(tmp_path / "b", sp)
    monkeypatch.setattr(run_one, "run", fake(["SOLVER_FAIL", "OK"]))
    r = pool.run_with_retry(sp, d2)
    assert r["status"] == "OK" and r["attempts"] == 2 and not r.get("final")
    calls.clear(); d3 = pool.run_dir(tmp_path / "c", sp)

    def crash(spec, d):
        calls.append(1); raise FloatingPointError("synthetic crash")
    monkeypatch.setattr(run_one, "run", crash)
    r = pool.run_with_retry(sp, d3)
    assert r["status"] == "CRASH:FloatingPointError" and r["final"] and len(calls) == 2

    def refuse(spec, d):
        raise seeds.FreezeError("refused")
    monkeypatch.setattr(run_one, "run", refuse)
    with pytest.raises(seeds.FreezeError):
        pool.run_with_retry(sp, pool.run_dir(tmp_path / "e", sp))      # a refusal is not a run failure


def test_run_dir_unique_per_spec(tmp_path):
    a = RunSpec("case33bw", "33-iii", 0, 0, "B8", label_latency=30)
    b = RunSpec("case33bw", "33-iii", 0, 0, "B8", label_latency=None)
    c = RunSpec("mvrural_x2", "REC", 1000, 0, "B0"); e = RunSpec("case33bw", "REC", 1000, 0, "B0")
    assert len({pool.run_dir(tmp_path, s) for s in (a, b, c, e)}) == 4


# ------------------------------------------------------------------------------- loader on synthetic folders
RHO = 0.37


def _write_run(root, spec, rng, *, status="OK", m=3, code="c" * 64, final=False, days_written=None):
    d = pool.run_dir(root, spec); d.mkdir(parents=True, exist_ok=True)
    man = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status=status, ofo=dict(rho=RHO, v_ref=1.0),
               code_tree_sha256=code, traj_sha256="t" * 64, energised_buses=dict(min=33, max=33))
    import test_e2e_tables as E                       # O-18a: the offline files and hashes a real run records
    man.update(E.fake_offline(spec))
    if final:
        man.update(final=True, attempts=2)
    (d / "manifest.json").write_text(json.dumps(man))
    if status != "OK":
        return None
    n = spec.days * 1440
    tr = dict(v_true=1.0 + 0.03 * rng.standard_normal((n, m)), q=0.1 * rng.standard_normal((n, m)))
    vi = np.where(rng.random(n) < 0.02, rng.random(n) * 0.01 + 1e-4, 0.0)
    tr.update(vm_flag=vi > 0, v_int=vi, box_change=np.zeros(n, bool))
    for k in range(days_written if days_written is not None else spec.days):
        sl = slice(k * 1440, (k + 1) * 1440)
        np.savez_compressed(d / f"trace_day_{k:03d}.npz", **{kk: v[sl] for kk, v in tr.items()})
    return tr


def _cost_ref(tr, v_ref=1.0):
    """Independent per-tick cost (explicit loops over DERs)."""
    v, q = tr["v_true"], tr["q"]; c = np.zeros(len(v))
    for i in range(v.shape[1]):
        c += 0.5 * (v[:, i] - v_ref) ** 2 + 0.5 * RHO * q[:, i] ** 2
    return c


def _rows_specs(cell, draw, seed, arms, days):
    rows = [dict(feeder="case33bw", cell=cell, draw=draw, seed=seed, arm=a, days=days, cell_role="core",
                 analysis_family=cell, variant="") for a in arms]
    specs = [RunSpec("case33bw", cell, draw, seed, a, days=days, cell_role="core", analysis_family=cell) for a in arms]
    return rows, specs


def test_loader_tables_against_independent_reference(tmp_path, fake_root):
    sched = schedules.generate("33-ii", 0, schedules.cell_spec("33-ii", "case33bw", 0))
    sw = [e for e in sched.entries if e["kind"] == "switch"]
    days = int(math.ceil((sw[2]["t"] + 121) / 1440))                    # at least 3 switch windows
    rows, specs = _rows_specs("33-ii", 0, 0, ["U1", "B_nc", "B2", "B5"], days)
    rng = np.random.default_rng(5)
    tr = {s.arm: _write_run(tmp_path, s, rng) for s in specs[:3]}
    _write_run(tmp_path, specs[3], rng, status="ESTIMATOR_FAIL", final=True)
    with pytest.raises(loader.IncompleteRunsError):
        loader.load_tables(tmp_path, rows, specs)
    T = loader.load_tables(tmp_path, rows, specs, require_complete=False)
    c, co, cn = (_cost_ref(tr[a]) for a in ("B2", "U1", "B_nc"))
    n = len(c); wins = [(e["t"], min(e["t"] + 120, n)) for e in sw if e["t"] < n]
    x_ref = [100 * (c[a:b].sum() - co[a:b].sum()) / cn[a:b].sum() for a, b in wins]
    rid = manifest.run_id(specs[2].canonical())
    row = next(r for r in T["runs"] if r["run_id"] == rid and r["metric_cell"] == "33-ii")
    wx = [w["x"] for w in T["windows"] if w["run_id"] == rid and w["metric_cell"] == "33-ii"]
    np.testing.assert_allclose(wx, x_ref, rtol=1e-10)
    assert row["n_windows"] == len(wins) and abs(row["primary"] - np.mean(x_ref)) < 1e-9
    vm_ref = [int(tr["B2"]["vm_flag"][a:b].sum()) for a, b in wins]
    assert [w["VM"] for w in T["windows"] if w["run_id"] == rid and w["metric_cell"] == "33-ii"] == vm_ref
    u1 = next(r for r in T["runs"] if r["arm"] == "U1" and r["metric_cell"] == "33-ii")
    assert abs(u1["primary"]) < 1e-12                                   # U1 against itself
    fail = [r for r in T["runs"] if r["arm"] == "B5"]
    assert {r["status"] for r in fail} == {"ESTIMATOR_FAIL"} and all(r.get("primary") is None for r in fail)
    assert not [w for w in T["windows"] if w["run_id"] == fail[0]["run_id"]]          # never imputed
    comp = T["completeness"]
    assert comp["by_status"] == {"OK": 3, "ESTIMATOR_FAIL": 1} and comp["failed_runs_by_cell_arm"] == {"case33bw|33-ii|B5": 1}
    out = loader.write_tables(T, tmp_path / "tables")
    import csv
    with open(out["runs"]) as fh:
        hdr = next(csv.reader(fh))
    assert tuple(hdr) == loader.RUN_COLS
    T2 = loader.load_tables(tmp_path, rows[:3], specs[:3], frozen_code="d" * 64, require_complete=False)
    assert T2["completeness"]["by_status"] == {"stale": 3}                # code differs from the frozen tree


def test_loader_incomplete_and_missing(tmp_path, fake_root):
    rows, specs = _rows_specs("33-iii", 0, 1, ["U1", "B_nc", "B2"], 2)
    rng = np.random.default_rng(1)
    _write_run(tmp_path, specs[0], rng); _write_run(tmp_path, specs[1], rng, days_written=1)
    T = loader.load_tables(tmp_path, rows, specs, require_complete=False)
    assert T["completeness"]["by_status"] == {"OK": 1, "incomplete": 1, "missing": 1}


# ------------------------------------------------------------------------------- tuning driver
def test_hp_from_unit_against_independent_reference():
    u = np.array([0.0, 0.5, 0.999])
    hp = tuning.hp_from_unit("B2", u)
    assert hp["one_minus_lambda"] == pytest.approx(1e-4) and hp["p0_tilde"] == pytest.approx(100.0)
    assert hp["pmax_ratio"] == pytest.approx(100.0 ** 0.999)
    hp = tuning.hp_from_unit("B5", np.array([0.26, 0.5, 0.51]))
    assert hp == dict(T_id=30, h_sw=pytest.approx(0.1), scale_fit=False)
    p = tuning.hp_from_unit("N1", np.array([0.5] * 7 + [0.1]))
    assert p["eta_c"] == 0.0 and p["T_h"] == 60 and p["C2"] == 15
    p = tuning.hp_from_unit("N1", np.array([0.5] * 7 + [0.625]))
    assert p["eta_c"] == pytest.approx(math.sqrt(1e-3 * 1e-1))       # midpoint of [1/4, 1) -> geometric mean
    p = tuning.hp_from_unit("B10", np.array([0.5, 0.5, 0.2, 0.5]))
    assert math.isinf(p["h_cs"]) and p["kappa_cs"] == pytest.approx(0.5)
    cap = yaml.safe_load((REPO / "configs" / "methods" / "arms.yaml").read_text())["arms"]["B1"]["d_s_max"]
    from cvvbench.control import droop
    for f in ("case33bw", "mvrural_x2"):
        b1 = tuning.hp_from_unit("B1", np.array([0.5] * 5), f)
        assert b1 == droop.hp_from_unit(np.array([0.5] * 5), v_ref=M.v_ref_for(f))     # A6's map with the feeder's v_ref
        assert set(b1) == {"d_db", "d_s", "gamma_r", "d_c", "T_v_s"} and b1["d_s"] <= cap + 1e-15
        assert 0.95 - 1e-12 <= M.v_ref_for(f) + b1["d_c"] <= 1.05 + 1e-12                 # absolute V_c band
    with pytest.raises(ValueError):
        tuning.hp_from_unit("B1", np.array([0.5] * 5))                                    # feeder required
    for bad in (np.array([0.5] * 4), np.array([0.5, 0.5, 1.0])):
        with pytest.raises(ValueError):
            tuning.hp_from_unit("B2" if len(bad) == 3 else "B1", bad)


def test_j_tune_select_and_b8_reuse():
    t = [dict(m_ii=3.0, m_iii=6.0, m_i=0.0, VM=30), dict(m_ii=0.0, m_iii=0.0, m_i=3.0, VM=0), dict(m_ii=1, m_iii=1, m_i=1, VM=60)]
    assert tuning.j_tune(t) == pytest.approx(((3 + 1) + (1 + 0) + (1 + 2)) / 3)
    with pytest.raises(ValueError):
        tuning.j_tune(t[:2])
    with pytest.raises(ValueError):
        tuning.j_tune([dict(t[0], m_i=float("nan"))] + t[1:])
    s = tuning.select([5.0, 2.0, math.inf, 2.0])
    assert s["winner"] == 1 and not s["not_converged"]                  # tie -> lowest index
    assert tuning.select([9, 9, 9, 1.0])["not_converged"]               # index 3 >= 3T/4
    assert tuning.select([math.inf] * 4)["status"] == "no_feasible_configuration"
    rec = dict(arms=dict(B8=dict(selection=dict(status="OK", hp={"x": 1})), B2=dict(selection=dict(status="no_feasible_configuration", hp=None))))
    fh = tuning.frozen_hp(rec)
    assert fh["B7"] == fh["B8"] == {"x": 1} and fh["B2"] is None


def test_draw_terms_day_windows_against_loops(fake_root):
    sched = schedules.generate("TP-1", 1000, schedules.cell_spec("TP-1", "case33bw", 1000))
    n = 30 * 1440; rng = np.random.default_rng(3)
    c, co, cn = rng.random(n) + 0.5, rng.random(n) * 0.5, rng.random(n) + 1.0
    vm = rng.random(n) < 0.01
    t = tuning.draw_terms(sched.entries, c, co, cn, vm)
    blocked = np.zeros(n, bool)
    for e in sched.entries:
        blocked[e["t"]:min(max(e["end"], e["t"] + 120), n)] = True
    xi = []
    for d in range(30):
        idx = [k for k in range(d * 1440, (d + 1) * 1440) if not blocked[k]]
        if idx:
            xi.append(100 * (c[idx].sum() - co[idx].sum()) / cn[idx].sum())
    assert t["n_i"] == len(xi) and t["m_i"] == pytest.approx(np.mean(xi), rel=1e-12)
    for fam, kind in (("ii", "switch"), ("iii", "event")):
        ws = [(e["t"], min(e["t"] + 120, n)) for e in sched.entries if e["kind"] == kind and e["t"] < n]
        ref = np.mean([100 * (c[a:b].sum() - co[a:b].sum()) / cn[a:b].sum() for a, b in ws])
        assert t[f"n_{fam}"] == len(ws) and t[f"m_{fam}"] == pytest.approx(ref, rel=1e-12)
    assert t["VM"] == int(vm.sum())


def test_tuning_evaluate_end_to_end_on_synthetic_folders(tmp_path, fake_root, monkeypatch):
    monkeypatch.setattr(matrix, "TUNED", {"case33bw": ("B2", "B8")})
    monkeypatch.setattr(matrix, "n_trials", lambda a: 2)
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T: np.array([[0.1] * d, [0.6] * d]))
    tab = tuning.hp_table_tuning("case33bw")
    rng = np.random.default_rng(11)
    for r in matrix.tuning("case33bw"):
        s = matrix.to_runspec(r, tab, str(tmp_path / "off"))
        bad = r["arm"] == "B2" and r["hp_key"] == "trial0" and r["draw"] == 1001
        _write_run(tmp_path / "res", s, rng, status="CERT_BREACH" if bad else "OK", final=bad)
    rec = tuning.evaluate("case33bw", tmp_path / "res", str(tmp_path / "off"))
    b2 = rec["arms"]["B2"]
    assert math.isinf(b2["trials"][0]["J_tune"]) and b2["trials"][0]["infeasible"] == "CERT_BREACH"
    assert b2["selection"]["winner"] == 1 and b2["selection"]["hp"] == tab["case33bw"]["B2"]["trial1"]
    assert rec["frozen_hp"]["B7"] == rec["frozen_hp"]["B8"] == rec["arms"]["B8"]["selection"]["hp"]
    tuning.write_record(rec, tmp_path / "rec.json")
    assert json.loads((tmp_path / "rec.json").read_text())["arms"]["B2"]["trials"][0]["J_tune"] == "inf"


# ------------------------------------------------------------------------------- D-028: screen, B1-1547, failures, masks
def test_screen_skips_rejected_until_parity_with_4T_cap(tmp_path, monkeypatch):
    T = matrix.n_trials("B1")
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T_, extend=1: np.tile(np.linspace(0.05, 0.95, d), (T_ * extend, 1))
                        + 1e-4 * np.arange(T_ * extend)[:, None] / (T_ * extend))
    rej = {0, 3, 4, 10}
    monkeypatch.setitem(tuning.SCREENS, "B1", lambda f, hp: dict(ok=True, c=1.0))
    seen = []

    def fake(f, hp):
        seen.append(hp); j = len(seen) - 1
        return dict(ok=j not in rej, c=None if j in rej else 2.0)
    monkeypatch.setitem(tuning.SCREENS, "B1", fake)
    st = tuning.screened_trials("case33bw", "B1", cache_path=tmp_path / "s.json")
    assert len(st["trials"]) == T and st["shortfall"] == 0 and st["n_rejected"] == len(rej) and st["n_drawn"] == T + len(rej)
    assert [st["sobol_index"][f"trial{i}"] for i in range(3)] == [1, 2, 5]           # skip, take the next point
    assert [x["sobol_index"] for x in st["log"] if not x["ok"]] == sorted(rej)         # every rejection logged
    n = len(seen)
    tuning.screened_trials("case33bw", "B1", cache_path=tmp_path / "s.json")
    assert len(seen) == n                                                               # cached: no re-screen
    monkeypatch.setitem(tuning.SCREENS, "B1", lambda f, hp: dict(ok=False, c=None))
    st = tuning.screened_trials("case33bw", "B1")
    assert st["trials"] == {} and st["n_drawn"] == 4 * T and st["shortfall"] == T        # cap 4T, shortfall recorded
    assert tuning.screened_trials("case33bw", "B2")["log"] == []                       # unscreened arm: first T


def test_screen_b1_calls_adaptive_screen_with_all_patterns(monkeypatch):
    from cvvbench.control import droop
    from cvvbench.runner import world
    calls = {}

    def spy(V, qm, P, patterns=False, **k):
        calls.update(V=np.shape(V), qm=qm, P=P, patterns=patterns); return False, None
    monkeypatch.setattr(droop, "admissible_adaptive", spy)
    hp = droop.hp_from_unit(np.full(5, 0.5), v_ref=1.0)
    r = tuning.screen_b1("case33bw", hp)
    W = world.get("case33bw")
    assert r == dict(ok=False, c=None) and calls["patterns"] is True and calls["V"] == np.shape(W.V)
    np.testing.assert_array_equal(calls["qm"], W.F.qmax_static())
    assert calls["P"].v_ref == W.F.v_ref and calls["P"].T_v_s == hp["T_v_s"]


def test_b1_1547_selection_from_same_trials():
    hps = {"trial0": dict(d_db=0.0, d_s=0.01, gamma_r=0.9), "trial1": dict(d_db=0.0, d_s=0.05, gamma_r=0.9),
           "trial2": dict(d_db=0.0, d_s=0.05, gamma_r=0.5), "trial3": dict(d_db=0.01, d_s=0.03, gamma_r=0.785)}
    tr = [dict(trial=i, J_tune=j) for i, j in enumerate([1.0, 4.0, 0.5, 4.0])]
    s = tuning.select_1547(tr, hps)
    assert s["winner"] == 1 and s["n_compliant"] == 2 and s["hp"] == hps["trial1"]   # tie -> lowest index
    s = tuning.select_1547(tr[:1] + tr[2:3], {"trial0": hps["trial0"], "trial2": hps["trial2"]})
    assert s["winner"] is None and s["status"] == "no compliant trial among 2"


def test_family_i_and_mv_background_share_one_mask(monkeypatch):
    ent = [dict(t=100, end=1500, kind="switch", family="ii"), dict(t=1400, end=1520, kind="event", family="iii"),
           dict(t=1450, end=1460, kind="event", family="iii"), dict(t=3000, end=3010, kind="event", family="iii")]
    n = 3 * 1440
    calls = []
    real = M.background_mask
    monkeypatch.setattr(M, "background_mask", lambda *a, **k: calls.append(a) or real(*a, **k))
    dm = tuning.day_windows(ent, n)
    assert calls                                                            # family (i) goes through the one function
    union = np.zeros(n, bool)
    for m in dm:
        assert not (union & m).any(); union |= m
    np.testing.assert_array_equal(union, real(ent, n))                      # equal on overlapping entries
    rng = np.random.default_rng(0); c = rng.random(n) + 1
    r = M.run_metrics("MV-mix:background", ent, c, 0.5 * c, c)
    assert r["n_masked"] == int((~real(ent, n)).sum())                     # the evaluated background mask


def test_tuning_failure_rules(tmp_path, fake_root, monkeypatch):
    monkeypatch.setattr(matrix, "TUNED", {"case33bw": ("B2",)})
    monkeypatch.setattr(matrix, "n_trials", lambda a: 3)
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T, extend=1: np.array([[0.1] * d, [0.6] * d, [0.3] * d]))
    tab = tuning.hp_table_tuning("case33bw")
    off = str(tmp_path / "off")

    def write(code_for):
        rng = np.random.default_rng(2); root = tmp_path / f"res{len(list(tmp_path.glob('res*')))}"
        for r in matrix.tuning("case33bw"):
            s = matrix.to_runspec(r, tab, off); st, fin = code_for(r)
            _write_run(root, s, rng, status=st, final=fin)
        return root
    root = write(lambda r: ("SOLVER_FAIL", True) if r["hp_key"] == "trial1" and r["draw"] == 1000 else
                 ("CRASH:MemoryError", True) if r["hp_key"] == "trial2" and r["draw"] == 1002 else ("OK", False))
    rec = tuning.evaluate("case33bw", root, off)
    sel = rec["arms"]["B2"]["selection"]
    assert [math.isinf(t["J_tune"]) for t in rec["arms"]["B2"]["trials"]] == [False, True, True]
    assert sel["winner"] == 0 and sel["n_infeasible"] == 2 and sel["flag"] == "tuning failures: 2"
    root = write(lambda r: ("SOLVER_FAIL", False) if r["hp_key"] == "trial1" else ("OK", False))
    with pytest.raises(loader.IncompleteRunsError):
        tuning.evaluate("case33bw", root, off)                              # not retried yet: never scored
    root = write(lambda r: ("SOLVER_FAIL", True) if r["arm"] == "U1" and r["draw"] == 1001 else ("OK", False))
    with pytest.raises(tuning.TuningStopped):
        tuning.evaluate("case33bw", root, off)                              # a reference failure stops the tuning


def test_b1_checkpoint_resume_bit_identical_with_adaptive_reference(tmp_path):
    """Review of A6's two checkpoint lines (D-026 L state): timing draw, classical arm, timing-only output."""
    from cvvbench.control import droop
    from cvvbench.runner.run_one import run
    hp = droop.hp_from_unit(np.array([0.3, 0.4, 0.6, 0.5, 0.6]), v_ref=1.0)
    assert math.isfinite(hp["T_v_s"])
    sp = RunSpec("case33bw", "33-ii", seeds.TIMING_DRAW, 0, "B1", days=3, ckpt_days=1, hp=hp)
    full = run(sp)["traj_sha256"]
    d = tmp_path / "b1"
    assert run(sp, d, stop_after_day=2)["status"] == "INTERRUPTED"
    ck = sorted(d.glob("ckpt_*.npz"))[-1]
    with np.load(ck) as z:
        assert any(k.startswith("droop/L") for k in z.files)                # L is saved
    assert run(sp, d)["traj_sha256"] == full                                # and restored bit-identically
