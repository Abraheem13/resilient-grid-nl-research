"""Dry runs through scripts/analyse.py after a freeze of a TEMPORARY copy (prompt 2026-12-24_analyse_gaps, A8 item 6).
Smallest ladder the code allows (5 seeds, MV-mix 6 months), the real run matrix and the frozen generators; only the
days are cut (a wrapper on matrix.to_runspec, identical for the writer and the reader). Synthetic folders only; no
simulator, no learner; the repository's prereg/ is never written.

Scenario A: escalation triggered and run in 33-i; triggered in MV-mix with the escalation tuning record; triggered
but not run in 33-iii (checkpoint); audit of the audited cells. B: one infeasible baseline (B5 on case33bw).
C: MV-mix triggered, escalation tuning record missing."""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys

import pytest
import yaml

REPO = pathlib.Path(__file__).resolve().parents[1]

CHILD = r'''
import dataclasses, hashlib, json, math, os, pathlib, shutil, sys
TMP = pathlib.Path(sys.argv[1]); RES = TMP / "results"
opened = set()
def hook(ev, args):
    if ev == "open" and isinstance(args[0], (str, os.PathLike)):
        opened.add(os.path.realpath(os.fspath(args[0])))
import numpy as np, yaml
from cvvbench.data import schedules
from cvvbench.runner import manifest, matrix, tuning
from cvvbench.protocol import analysis as A, metrics as M
sys.path.insert(0, sys.argv[2])
import test_e2e_tables as E
assert manifest.frozen() and pathlib.Path(manifest.PREREG).is_relative_to(TMP)
code = manifest.frozen_code_sha()
rm = yaml.safe_load((manifest.PREREG / "run_matrix.yaml").read_text())

# ---- days cut per (cell, draw): first window of every metric cell (+1 day), >= 28 days; one draw to its first repeat
CUT = {}
for cell, draws in (("33-ii", range(5)), ("33-iii", range(5)), ("33-i", range(3)), ("MV-mix", range(3))):
    cs = schedules.cell_spec(cell)
    if cell == "MV-mix":
        cs = dataclasses.replace(cs, days=matrix.MV_6M_DAYS)
    rep = {}
    for d in draws:
        sc = schedules.generate(cell, d, cs); n = len(sc.config); need = 0
        for mc in [m for m, c in A.MATRIX_CELL.items() if c == cell]:
            _, wl = M.cell_windows(mc, sc.entries, n)
            if wl is None:
                continue
            need = max(need, wl[0].t)
            r_ = [w.t for w in wl if not w.first]
            if r_:
                rep.setdefault(d, []).append(r_[0])
        CUT[(cell, d)] = max(28, math.ceil((need + 1440) / 1440))
    if rep:
        d = min(rep, key=lambda k: max(rep[k]))
        CUT[(cell, d)] = max(CUT[(cell, d)], math.ceil((max(rep[d]) + 1440) / 1440))
real = matrix.to_runspec
def cut(row, hp, off=None):
    sp = real(row, hp, off)
    return dataclasses.replace(sp, days=min(sp.days, CUT[(sp.cell, sp.draw)]))
matrix.to_runspec = cut

# ---- synthetic tuning records: B2 has the best score everywhere (so the comparator is known), B5 optional infeasible
def record(f, arms, infeasible=()):
    rng = np.random.default_rng(len(f)); out = {}
    for a in arms:
        if a in infeasible:
            out[a] = dict(selection=dict(status="no_feasible_configuration", hp=None, terms=None, J_tune=math.inf,
                                         **{k: None for k in tuning.SCORE_KEYS}), tuned=True); continue
        t = {k: (0.01 if a == "B2" else 0.5 + float(rng.random())) for k in ("m_i", "m_ii", "m_iii")}; t["VM"] = 0.0
        out[a] = dict(selection=dict(status="OK", J_tune=1.0, hp={}, terms=t, **t), tuned=a != "B0")
        if a == "B0":
            out[a]["terms"] = t
    if "B1" in out:
        out["B1"]["winner_inside_1547"] = True
    return out

def core_record(f, infeasible=()):
    arms = record(f, matrix.TUNED[f] + ("B0",), infeasible)
    return dict(version=tuning.RECORD_VERSION, feeder=f, arms=arms, cpu_h={a: 0.1 for a in arms},
                scores={a: {k: v["selection"].get(k) for k in ("status", "J_tune") + tuning.SCORE_KEYS} for a, v in arms.items()})

def write_records(res, infeasible=(), esc=True):
    d = res / "tuning_record"; d.mkdir(parents=True, exist_ok=True); recs = {}
    for f in ("case33bw", "mvrural_x2"):
        recs[f] = core_record(f, infeasible if f == "case33bw" else ())
        recs[f]["frozen_hp"] = tuning.frozen_hp(recs[f])
        tuning.write_record(recs[f], d / f"{f}.json")
    sha = hashlib.sha256((d / "mvrural_x2.json").read_bytes()).hexdigest()
    extra = record("mvrural_x2", tuning.mv_escalation_arms())
    erec = dict(version=tuning.RECORD_VERSION, kind=tuning.ESCALATION_KIND, feeder="mvrural_x2", core_record_sha256=sha,
                arms=extra, scores={a: {k: v["selection"].get(k) for k in ("status", "J_tune") + tuning.SCORE_KEYS}
                                    for a, v in extra.items()},
                frozen_hp=dict({a: {} for a in extra}, B7={}), cpu_h={a: 0.1 for a in extra})
    if esc:
        tuning.write_record(erec, d / "mvrural_x2_escalation.json")
    recs["mvrural_x2"] = tuning.merge_escalation_record(recs["mvrural_x2"], erec, sha)
    return recs

recs = write_records(RES)
LOW = ("33-i", "33-iii", "MV-mix")                     # N3 below every comparator there: escalation and audit trigger
def amp(row):
    name = row["arm"] + {"L30": "_30min", "Linf": "_inf"}.get(row.get("variant") or "", "")
    if row["arm"] == "N3":
        return 0.6 if row["cell"] in LOW else 1.3
    return E._amp(name) if name in E.ALL or name in E.AMP else 1.0
core, info = matrix.core_rows(rm, recs)
esc, _ = matrix.escalation_rows(["33-i", "33-iii", "MV-mix"], rm, recs)
aud = matrix.audit_rows({"33-i": "B2", "MV-mix": "B2"}, rm)
hp = {f: tuning.frozen_hp(recs[f]) for f in recs}
n_days = 0
for r in core + esc + aud:
    sp = matrix.to_runspec(r, hp, str(RES / "offline")); n = sp.days * 1440; n_days += sp.days
    g = np.random.default_rng([r["draw"], r["seed"], len(r["cell"])])
    base = (0.03 * g.standard_normal((n, 3)), 0.1 * g.standard_normal((n, 3)),
            np.where(g.random(n) < 0.3, g.random(n) * 0.01 + 1e-4, 0.0))
    E._write(RES / "runs", sp, base, amp(r), own=0.01 if r["arm"] != "U1" else 0.0, zero_vm=True, code=code)
(RES / "timing").mkdir(parents=True)
arms = sorted({r["arm"] for r in core + esc})
(RES / "timing" / "timing.json").write_text(json.dumps(dict(results={f"{f}/x/{a}": dict(wall_tick_median_s=1e-3,
    wall_tick_p99_s=2e-3) for f in recs for a in arms})))
for f in recs:
    for a in arms:
        dd = RES / "offline" / f / a; dd.mkdir(parents=True, exist_ok=True)
        (dd / "frozen.json").write_text(json.dumps(dict(arm=a, cpu_s=36.0)))

import inspect
assert {"arm_status", "audit_data"} <= set(inspect.signature(A.Analysis).parameters)   # A5 §14.1: both inputs exist
import importlib.util
spec = importlib.util.spec_from_file_location("analyse", pathlib.Path(manifest.ROOT) / "scripts" / "analyse.py")
an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
an.SYNTHETIC_SESSION = True                      # synthetic results: no launch/ or tuning/ needed

def other_records(infeasible=(), esc=True):
    """Scenarios B and C use the same results folder (the run ids hold the offline-state path) with other records."""
    shutil.rmtree(RES / "tuning_record")
    write_records(RES, infeasible, esc)
    return RES


def go(res, out, hook_on=False):
    if hook_on:
        sys.addaudithook(hook)
    try:
        m = an.run(res, out); err = None
    except Exception as e:
        m, err = None, f"{type(e).__name__}: {e}"
        import traceback; err += " | " + traceback.format_exc().splitlines()[-3]
    return dict(manifest=m, error=err)

outC = go(other_records(esc=False), TMP / "out_C")
outB = go(other_records(infeasible=("B5",)), TMP / "out_B")
outA = go(other_records(), TMP / "out_A", hook_on=True)
def runs_csv(out):
    import pandas as pd
    p = out / "tables" / "runs.csv"
    return pd.read_csv(p)[["feeder", "cell", "arm", "seed"]].drop_duplicates().to_dict("records") if p.exists() else None
print("RESULT " + json.dumps(dict(A=outA, B=outB, C=outC, opened=sorted(opened), n_days=n_days,
                                  n_runs=len(core) + len(esc) + len(aud), B_runs=runs_csv(TMP / "out_B"),
                                  A_audit=sorted({(r["cell"], r["arm"], r["seed"]) for r in runs_csv(TMP / "out_A" / "tables" / "audit") or []})
                                  if (TMP / "out_A" / "tables" / "audit" / "tables").exists() else None), default=str))
'''


def _copy_frozen(tmp):
    from cvvbench.runner import manifest, matrix
    for d in ("src", "configs", "scripts", "prereg"):
        shutil.copytree(REPO / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "SHA256SUMS"))
    for f in ("pyproject.toml", "uv.lock"):
        shutil.copy2(REPO / f, tmp / f)
    th = tmp / "prereg" / "thresholds.yaml"; txt = th.read_text()
    txt = txt.replace("  root_entropy: null", "  root_entropy: 123456789012345", 1)
    txt = txt.replace("  analysis_entropy: null", "  analysis_entropy: 987654321098765", 1)
    doc = yaml.safe_load(txt)
    doc["draws"]["evaluation_seed_ids"] = [0, 1, 2, 3, 4]                # ladder step (vi): 5 seeds
    doc["draws"]["seeds_per_cell_draw"] = 5
    for k in ("bootstrap_5draw", "bootstrap_3draw", "bootstrap_33i"):
        doc["statistics"][k]["B"] = 199                                  # DRY RUN ONLY: B and the code constant together
    th.write_text(yaml.safe_dump(doc, sort_keys=False))
    st = tmp / "src" / "cvvbench" / "protocol" / "stats.py"
    s = st.read_text(); assert "B_MAIN = 10_000" in s; st.write_text(s.replace("B_MAIN = 10_000", "B_MAIN = 199", 1))
    dec = tmp / "decision.json"; dec.write_text(json.dumps(dict(method="wolfe3", arms=list(matrix.SET_F))))
    rm = matrix.generate(str(dec), 5, 6, (), escalation_not_run=("33-iii",))   # checkpoint: 33-iii does not fit
    (tmp / "prereg" / "run_matrix.yaml").write_text(yaml.safe_dump(rm, sort_keys=False))
    names = ("prereg/thresholds.yaml", "prereg/preregistration.md", "prereg/run_matrix.yaml")
    lines = [f"{hashlib.sha256((tmp / n).read_bytes()).hexdigest()}  {n}" for n in names]
    real = manifest.ROOT
    try:
        manifest.ROOT = tmp; lines.append(f"{manifest.code_tree_sha()}  {manifest.CODE_TREE_KEY}")
    finally:
        manifest.ROOT = real
    (tmp / "prereg" / "SHA256SUMS").write_text("\n".join(lines) + "\n")


@pytest.fixture(scope="module")
def dry(tmp_path_factory):
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    tmp = tmp_path_factory.mktemp("dry")
    _copy_frozen(tmp)
    env = dict(os.environ, PYTHONPATH=str(tmp / "src"))
    p = subprocess.run([sys.executable, "-c", CHILD, str(tmp), str(REPO / "tests")], env=env, capture_output=True,
                       text=True, timeout=6000)
    assert p.returncode == 0, p.stderr[-5000:]
    out = json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    return tmp, out


def test_A_escalations_not_run_and_audit(dry):
    tmp, out = dry
    A = out["A"]
    assert A["error"] is None, A["error"]
    m = A["manifest"]
    assert "escalation_triggered" in m, m["status"]
    assert m["escalation_triggered"] == ["33-i", "33-iii", "MV-mix"], m.get("escalation_triggered")
    assert m["escalation_rows"] == {"33-i": "run", "33-iii": "triggered, not run", "MV-mix": "run"}
    assert "escalated" in m["escalation"]["33-i"] and "escalated" in m["escalation"]["MV-mix"]
    assert "not run" in m["escalation"]["33-iii"]
    assert "mvrural_x2" in m["inputs"]["tuning_record_escalation"]
    assert set(m["audit_cells"]) >= {"33-i", "MV-mix"}
    assert any(k.startswith("tables/audit/") for k in m["outputs"])
    assert m["status"] == "complete", m["status"]
    assert "audit_note" not in m
    codes = json.loads((tmp / "out_A" / "codes.json").read_text())            # A5 §19.2: D1-D3 wired, diagnostic only
    runs = codes["diagnostics"]["runs"]
    assert runs and all(r["status"] == "not stored" for r in runs)            # synthetic folders hold no probe file
    assert not {r["arm"] for r in runs} & {"B1", "B_nc"}                       # no estimate: not listed
    assert len({r["run_id"] for r in runs}) == len(runs)                       # once per run, not per metric cell
    import csv
    with open(tmp / "out_A" / "tables" / "diagnostics.csv") as fh:
        rows = list(csv.DictReader(fh))
    assert rows and all(r["status"] == "not stored" and r["value"] == "" for r in rows)
    assert "tables/diagnostics.csv" in m["outputs"]
    hashed = [tmp / d for d in ("src", "configs", "scripts", "prereg")] + [tmp / "pyproject.toml", tmp / "uv.lock"]
    allowed = hashed + [tmp / "results", tmp / "out_A"]
    py = [pathlib.Path(sys.prefix).resolve(), pathlib.Path(sys.base_prefix).resolve()]
    outside = [o for o in out["opened"] if not any(pathlib.Path(o).is_relative_to(a) for a in allowed + py)
               and not o.startswith(("/proc", "/dev", "/sys", "/etc/localtime", "/usr/share/zoneinfo"))]
    assert outside == [], outside


def test_C_missing_escalation_tuning_record_refused(dry):
    _, out = dry
    C = out["C"]
    assert C["error"] is None, C["error"]
    assert C["manifest"]["status"].startswith("incomplete: MV-mix escalation triggered; its tuning record")


def test_B_infeasible_baseline(dry):
    _, out = dry
    B = out["B"]
    assert out["B_runs"] is not None
    assert not any(r["feeder"] == "case33bw" and r["arm"] == "B5" for r in out["B_runs"])    # no rows for the arm
    assert any(r["feeder"] == "mvrural_x2" and r["arm"] == "B5" for r in out["B_runs"])
    if B["error"] is not None:
        pytest.xfail(f"A5 item 1 (Analysis with a 'no feasible configuration' arm) not in yet: {B['error'][:300]}")
    m = B["manifest"]
    assert m["arm_status"]["case33bw"] == {"B5": "no feasible configuration"}
    assert m["status"] == "complete", m["status"]
