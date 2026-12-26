"""B1-1547 evaluation rows (FR B24/B25 §8.11, A7 recheck N-2), the 6-month MV-mix assertion (A7 m-c) and
scripts/analyse.py (A10 recheck N-1). Synthetic data only; the repository's prereg/ is never written."""
import copy
import importlib.util
import pathlib

import pytest
import yaml

from cvvbench.runner import costing, loader, matrix, tuning

REPO = pathlib.Path(__file__).resolve().parents[1]
HP_W = dict(d_s=0.04, d_db=0.03, gamma_r=0.5)        # winner: w_s = 0.01 < 0.02 -> outside the ranges
HP_C = dict(d_s=0.06, d_db=0.02, gamma_r=0.9)        # compliant


def _rec(inside, hp1547=HP_C, status="OK"):
    sel15 = dict(status=status, hp=hp1547)
    return dict(arms=dict(B1=dict(selection=dict(hp=HP_C if inside else HP_W, status="OK"), winner_inside_1547=inside,
                                  selection_1547=sel15),
                          B8=dict(selection=dict(hp=dict(x=1), status="OK"))))


def test_rows_only_when_winner_outside_and_paired_with_b1():
    assert matrix.b1_1547_rows({"case33bw": _rec(True), "mvrural_x2": _rec(True)}) == []
    assert matrix.b1_1547_status(_rec(True)) == "B1-1547 = B1"
    none = _rec(False, hp1547=None, status="no compliant trial among 64")
    assert matrix.b1_1547_status(none) == "no compliant trial among 64" and matrix.b1_1547_rows({"case33bw": none}) == []
    for seeds_, months in ((10, 12), (8, 6)):
        rows = matrix.b1_1547_rows({"case33bw": _rec(False), "mvrural_x2": _rec(False)}, seeds_, months)
        mv = 366 if months == 12 else 183
        b1 = [r for r in matrix.core(seeds_, mv) if r["arm"] == "B1" and r["cell_role"] == "core"]
        key = lambda r: (r["feeder"], r["cell"], r["draw"], r["seed"], r.get("days"), r.get("episode_days"))
        assert sorted(map(key, rows)) == sorted(map(key, b1))                      # paired: same draws, seeds, months
        assert {r["cell"] for r in rows} == {"33-i", "33-ii", "33-iii", "MV-mix"}
        assert all(r["variant"] == "1547" and r["cell_role"] == "b1_1547" for r in rows)
    only33 = matrix.b1_1547_rows({"case33bw": _rec(False), "mvrural_x2": _rec(True)})
    assert {r["feeder"] for r in only33} == {"case33bw"}
    for c in matrix.ESCALATION_ORDER:                                               # none in escalated cells
        assert all(r.get("variant") != "1547" for r in matrix.escalation(c, dict(seeds=10, mv_months=12)))


def test_hp_runspec_and_arm_id():
    rec = _rec(False)
    hp = tuning.frozen_hp(rec)
    assert hp["B1"] == HP_W and hp["B1_1547"] == HP_C and hp["B7"] == hp["B8"]
    assert "B1_1547" not in tuning.frozen_hp(_rec(True))
    row = matrix.b1_1547_rows({"case33bw": rec})[0]
    sp15 = matrix.to_runspec(row, {"case33bw": hp})
    sp1 = matrix.to_runspec(dict(row, variant="", cell_role="core"), {"case33bw": hp})
    assert sp15.hp == HP_C and sp1.hp == HP_W and sp15.canonical() != sp1.canonical()     # distinct run ids
    with pytest.raises(KeyError):
        matrix.to_runspec(row, {"case33bw": tuning.frozen_hp(_rec(True))})
    assert loader.arm_id(dict(arm="B1", variant="1547")) == "B1_1547" and loader.arm_id(dict(arm="B1", variant="")) == "B1"


def test_cost_in_C_and_ladder_rule():
    tab, _ = costing.tables("central", None)
    c = costing.C(tab)
    b = c["parts"]["b1_1547"]
    assert b["runs"] == 160 and 3.3 < b["cpu_h"] < 3.9                               # A7: about 3.6 CPU-h
    assert c["cpu_h"] == pytest.approx(c["cpu_h_without_b1_1547"] + b["cpu_h"])
    assert costing.ladder(tab, 8)["b1_1547"] == "in C"
    lo = c["cpu_h"] - b["cpu_h"] / 2                                               # C > cap only with B1-1547
    lad = costing.ladder(tab, 8, cap=lo)
    assert lad["step"] == 1 and lad["b1_1547"].startswith("outside the cap")
    w = lad["steps"][0]["wall_h"]
    lad2 = costing.ladder(tab, 8, cap=lo, wall_cap=w - 1e-9)                       # wall fails only with B1-1547
    assert lad2["step"] == 1 and lad2["b1_1547"] == matrix.NOT_RUN_WALL


def test_run_order():
    rows = [dict(cell_role=r) for r in ("escalation", "b1_1547", "audit", "core", "safety_pair")]
    assert [r["cell_role"] for r in matrix.run_order(rows)] == ["core", "b1_1547", "safety_pair", "escalation", "audit"]
    assert [r["cell_role"] for r in matrix.run_order(rows, b1_1547_last=True)][-1] == "b1_1547"
    with pytest.raises(ValueError):
        matrix.run_order([dict(cell_role="other")])


def test_mv_6_months_matches_thresholds():
    th = yaml.safe_load((REPO / "prereg" / "thresholds.yaml").read_text())
    assert matrix.check_mv_6_months(th) == dict(profile_days=[0, 182], faults=6, days_per_ii_config=12)
    bad = copy.deepcopy(th); bad["schedules"]["ladder_mv_mix_6_months"]["profile_days"] = [0, 181]
    with pytest.raises(AssertionError, match="profile_days"):
        matrix.check_mv_6_months(bad)
    rows = [r for r in matrix.core(10, matrix.MV_6M_DAYS) if r["cell"] == "MV-mix"]
    assert {(r["days"], r["episode_days"]) for r in rows} == {(183, 183)}


def _analyse():
    spec = importlib.util.spec_from_file_location("analyse", REPO / "scripts" / "analyse.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_analyse_refuses_before_the_freeze(tmp_path):
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    an = _analyse()
    with pytest.raises(an.AnalysisRefused, match="not frozen"):
        an.run(tmp_path / "res", tmp_path / "out")
    assert not (tmp_path / "out").exists()
    assert an.main([str(tmp_path / "res"), "--out", str(tmp_path / "out")]) == 3


def test_analyse_has_no_option_that_changes_a_number():
    an = _analyse()
    import argparse
    seen = {}
    real = argparse.ArgumentParser.add_argument
    def rec(self, *a, **k):
        seen[a[0]] = k; return real(self, *a, **k)
    argparse.ArgumentParser.add_argument = rec
    try:
        with pytest.raises(SystemExit):
            an.main(["--help"])
    finally:
        argparse.ArgumentParser.add_argument = real
    assert set(seen) - {"-h"} == {"results", "--out"}                              # -h: argparse help


# ------------------------------------------------------------------------------ dry run after a TEMPORARY freeze
CHILD = r'''
import json, os, pathlib, sys
TMP = pathlib.Path(sys.argv[1]); RES = TMP / "results"; OUT = TMP / "out"
opened = set()
def hook(ev, args):
    if ev == "open" and isinstance(args[0], (str, os.PathLike)):
        opened.add(os.path.realpath(os.fspath(args[0])))
import numpy as np, yaml
from cvvbench.data import seeds
from cvvbench.runner import manifest, matrix, pool, tuning, offline
from cvvbench.protocol import analysis as A
sys.path.insert(0, sys.argv[2])                       # the repository's tests/ (synthetic writers only)
import test_e2e_tables as E
assert manifest.frozen() and pathlib.Path(manifest.PREREG).is_relative_to(TMP)
code = manifest.frozen_code_sha()
rm = yaml.safe_load((manifest.PREREG / "run_matrix.yaml").read_text())
recs = E._synthetic_records()
for f, r in recs.items():
    r.update(version=tuning.RECORD_VERSION, feeder=f, cpu_h={a: 0.1 for a in matrix.SET_F})
    for a, v in r["arms"].items():
        v["selection"]["hp"] = {}
    for a in matrix.SET_F:                             # every arm of the matrix has frozen hp (no silent default)
        if a not in matrix.UNTUNABLE and a not in matrix.REUSES_B8:
            r["arms"].setdefault(a, dict(selection=dict(status="OK", hp={}, terms=dict(m_i=0.9, m_ii=0.9, m_iii=0.9, VM=0.0)), tuned=True))
    r["arms"]["B1"]["winner_inside_1547"] = True
    (RES / "tuning_record").mkdir(parents=True, exist_ok=True)
    tuning.write_record(r, RES / "tuning_record" / f"{f}.json")
hp = {f: tuning.frozen_hp(recs[f]) for f in recs}
for f in hp:
    for a in matrix.SET_F:
        hp[f].setdefault(a, {})
for f, r in recs.items():
    tuning.write_record(dict(r, frozen_hp=hp[f]), RES / "tuning_record" / f"{f}.json")
    recs[f]["frozen_hp"] = hp[f]
for r in rm["runs"]:
    sp = matrix.to_runspec(r, hp, str(RES / "offline"))
    n = sp.days * 1440
    rng = np.random.default_rng([r["draw"], r["seed"], len(r["cell"])])
    base = (0.03 * rng.standard_normal((n, 3)), 0.1 * rng.standard_normal((n, 3)),
            np.where(rng.random(n) < 0.3, rng.random(n) * 0.01 + 1e-4, 0.0))
    name = r["arm"] + {"L30": "_30min", "Linf": "_inf"}.get(r.get("variant") or "", "")
    amp = 1.3 if name == "N3" else E._amp(name)       # N3 not below every comparator: the escalation rule does not trigger
    E._write(RES / "runs", sp, base, amp, own=0.01 if r["arm"] != "U1" else 0.0, zero_vm=True, code=code)
(RES / "timing").mkdir(parents=True)
arms = sorted({r["arm"] for r in rm["runs"]})
(RES / "timing" / "timing.json").write_text(json.dumps(dict(results={f"{f}/x/{a}": dict(wall_tick_median_s=1e-3,
    wall_tick_p99_s=2e-3) for f in recs for a in arms})))
for f in recs:
    for a in arms:
        d = RES / "offline" / f / a; d.mkdir(parents=True, exist_ok=True)
        (d / "frozen.json").write_text(json.dumps(dict(arm=a, cpu_s=36.0)))
import importlib.util
spec = importlib.util.spec_from_file_location("analyse", pathlib.Path(manifest.ROOT) / "scripts" / "analyse.py")
an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
an.SYNTHETIC_SESSION = True
sys.addaudithook(hook)
man = an.run(RES, OUT)
print("RESULT " + json.dumps(dict(status=man["status"], outputs=sorted(man["outputs"]), inputs=man["inputs"],
                                  escalation=man.get("escalation"),
                                  lock=man["lock"], opened=sorted(opened), b1_1547=man.get("b1_1547"))))
'''


DAYS_CHILD = r'''
import json, math
from cvvbench.data import schedules
from cvvbench.protocol import analysis as A, metrics as M
out = {}
for cell, draws in (("33-ii", range(5)), ("33-iii", range(5)), ("33-i", range(3)), ("MV-mix", range(3))):
    first_rep = {}
    for d in draws:
        sc = schedules.generate(cell, d); n = len(sc.config); need = 0
        for mc in [m for m, c in A.MATRIX_CELL.items() if c == cell]:
            _, wl = M.cell_windows(mc, sc.entries, n)
            if wl is None:
                continue
            assert len(wl), (cell, d, mc)
            need = max(need, wl[0].t)
            rep = [w.t for w in wl if not w.first]
            if rep:
                first_rep.setdefault(d, []).append(rep[0])
        out[f"{cell}|{d}"] = need
    if first_rep:                                                    # one draw long enough for a repeat window
        d = min(first_rep, key=lambda k: max(first_rep[k]))
        out[f"{cell}|{d}"] = max(out[f"{cell}|{d}"], max(first_rep[d]))
print("RESULT " + json.dumps(out))
'''


def _copy_frozen(tmp, rm_doc):
    import hashlib, shutil
    from cvvbench.runner import manifest
    for d in ("src", "configs", "scripts", "prereg"):
        shutil.copytree(REPO / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "SHA256SUMS"))
    for f in ("pyproject.toml", "uv.lock"):
        shutil.copy2(REPO / f, tmp / f)
    th = tmp / "prereg" / "thresholds.yaml"; txt = th.read_text()
    txt = txt.replace("  root_entropy: null", "  root_entropy: 123456789012345", 1)
    txt = txt.replace("  analysis_entropy: null", "  analysis_entropy: 987654321098765", 1)
    doc = yaml.safe_load(txt)
    doc["draws"]["evaluation_seed_ids"] = [0, 1]                       # 2 seeds keep the dry run small
    for k in ("bootstrap_5draw", "bootstrap_3draw", "bootstrap_33i"):
        doc["statistics"][k]["B"] = 199                                 # DRY RUN ONLY: B and the code constant together
    th.write_text(yaml.safe_dump(doc, sort_keys=False))
    st = tmp / "src" / "cvvbench" / "protocol" / "stats.py"
    s = st.read_text(); assert "B_MAIN = 10_000" in s; st.write_text(s.replace("B_MAIN = 10_000", "B_MAIN = 199", 1))
    assert (tmp / "configs" / "analysis" / "g2_inputs.yaml").exists()   # A5's hashed G2 file, copied unchanged
    _freeze(tmp, rm_doc)


def _freeze(tmp, rm_doc):
    import hashlib
    from cvvbench.runner import manifest
    (tmp / "prereg" / "run_matrix.yaml").write_text(yaml.safe_dump(rm_doc, sort_keys=False))
    names = ("prereg/thresholds.yaml", "prereg/preregistration.md", "prereg/run_matrix.yaml")
    lines = [f"{hashlib.sha256((tmp / n).read_bytes()).hexdigest()}  {n}" for n in names]
    real = manifest.ROOT
    try:
        manifest.ROOT = tmp; lines.append(f"{manifest.code_tree_sha()}  {manifest.CODE_TREE_KEY}")
    finally:
        manifest.ROOT = real
    (tmp / "prereg" / "SHA256SUMS").write_text("\n".join(lines) + "\n")


def _small_matrix(days=None):
    import test_e2e_tables as E
    from cvvbench.protocol import analysis as A
    import synth_runs as SR
    th = yaml.safe_load((REPO / "prereg" / "thresholds.yaml").read_text())
    cfg = A.load_config(dict(th, draws=dict(th["draws"], evaluation_seed_ids=[0, 1])))
    arms = {}
    for mc, a in SR.arms_of(cfg).items():
        arms.setdefault(A.MATRIX_CELL[mc], set()).update(a)
    rows = []
    for cell, aset in arms.items():
        for d in cfg["draws"][cell]:
            for s in cfg["seeds"]:
                for name in sorted(aset):
                    arm, var, lat = E._arm_spec(name)
                    rows.append(dict(feeder=E.FEEDER[cell], cell=cell, draw=d, seed=s, arm=arm, variant=var,
                                     label_latency=lat, days=(days or {}).get((cell, d), E.n_days(cell, d)),
                                     cell_role="core", analysis_family=cell))
    return dict(version=matrix.VERSION, projection="wolfe3", ladder=dict(seeds=2, mv_months=12, secondaries=[]), runs=rows)


def test_analyse_dry_run_after_temporary_freeze(tmp_path):
    """The whole chain on synthetic folders after a freeze of a TEMPORARY copy; then: which files outside the hashed
    tree and the results folder did the analysis open?"""
    import json, os, subprocess, sys
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    import math
    _copy_frozen(tmp_path, _small_matrix())
    env = dict(os.environ, PYTHONPATH=str(tmp_path / "src"))
    p0 = subprocess.run([sys.executable, "-c", DAYS_CHILD], env=env, capture_output=True, text=True, timeout=600)
    assert p0.returncode == 0, p0.stderr[-3000:]
    need = json.loads(next(l for l in p0.stdout.splitlines() if l.startswith("RESULT "))[7:])
    import test_e2e_tables as E                    # the frozen copy's own schedules: days to the first window (+ 1 day)
    days = {(k.split("|")[0], int(k.split("|")[1])): max(E.DAYS[k.split("|")[0]], math.ceil((t + 1440) / 1440))
            for k, t in need.items()}
    _freeze(tmp_path, _small_matrix(days))
    p = subprocess.run([sys.executable, "-c", CHILD, str(tmp_path), str(REPO / "tests")], env=env, capture_output=True,
                       text=True, timeout=3000)
    assert p.returncode == 0, p.stderr[-4000:]
    out = json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])
    assert out["status"] == "complete", out["status"]
    assert {"codes.json", "abstract.json", "s_all.json", "tables/runs.csv", "tables/windows.csv", "tables/days.csv",
            "tables/arms.csv", "tables/completeness.json"} <= set(out["outputs"])
    assert set(out["inputs"]["tuning_record"]) == {"case33bw", "mvrural_x2"} and out["b1_1547"]["case33bw"] == "B1-1547 = B1"
    assert out["inputs"]["analysis"]["g2"]["path"].replace("\\", "/").endswith("configs/analysis/g2_inputs.yaml")
    assert out["inputs"]["analysis"]["entropy"] == "frozen" and out["inputs"]["analysis"]["B"] == 199
    assert out["escalation"] and not any("escalated" in v for v in out["escalation"].values()), out["escalation"]
    hashed = [tmp_path / d for d in ("src", "configs", "scripts", "prereg")] + [tmp_path / "pyproject.toml", tmp_path / "uv.lock"]
    allowed = hashed + [tmp_path / "results", tmp_path / "out"]
    py = [pathlib.Path(sys.prefix).resolve(), pathlib.Path(sys.base_prefix).resolve()]
    outside = [o for o in out["opened"] if not any(pathlib.Path(o).is_relative_to(a) for a in allowed + py)
               and not o.startswith(("/proc", "/dev", "/sys", "/etc/localtime", "/usr/share/zoneinfo"))]
    assert outside == [], outside
    assert any(pathlib.Path(o).is_relative_to(tmp_path / "results" / "runs") for o in out["opened"])   # the hook saw reads
    assert any(o.replace("\\", "/").endswith("configs/analysis/g2_inputs.yaml") for o in out["opened"])
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
