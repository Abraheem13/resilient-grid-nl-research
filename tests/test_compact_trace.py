"""Compact traces (O-19d; prompt 2026-12-25_last_gaps, A8 item 1). The per-tick cost is stored at run time by the
same function the loader used (metrics.tick_cost via run_one.day_arrays); v_true and q are kept only for seed 0 of
the evaluation draws (run_one.full_trace). Tables and tuning scores from compact, full and old-format folders must be
bitwise identical (pickle bytes), and the trajectory hash is unchanged (golden test). Synthetic data only."""
import dataclasses
import pickle

import numpy as np
import pytest

import test_e2e_tables as E
from test_e2e_tables import fake_root  # noqa: F401  (fixture)
from cvvbench.data import schedules, seeds
from cvvbench.runner import loader, run_one, tuning
from cvvbench.runner.run_one import RunSpec

ARMS = ("U1", "B_nc", "B2", "N3", "B0")


def _folders(tmp_path, cell="33-i", draws=(0,), n_seeds=2):
    f = E.FEEDER[cell]; rows, specs = [], []
    for d in draws:
        n = E.n_days(cell, d)
        for s in range(n_seeds):
            rng = np.random.default_rng([d, s, len(cell)])
            base = (0.03 * rng.standard_normal((n * 1440, 3)), 0.1 * rng.standard_normal((n * 1440, 3)),
                    np.where(rng.random(n * 1440) < 0.3, rng.random(n * 1440) * 0.01 + 1e-4, 0.0))
            for a in ARMS:
                sp = RunSpec(f, cell, d, s, a, days=n, cell_role="core", analysis_family=cell)
                rows.append(dict(feeder=f, cell=cell, draw=d, seed=s, arm=a, variant="", days=n, cell_role="core",
                                 analysis_family=cell))
                specs.append(sp)
                for fmt in ("old", "full", "compact"):
                    E._write(tmp_path / fmt, sp, base, E._amp(a) if a in E.ALL or a in E.AMP else 1.0,
                             own=0.01 if a != "U1" else 0.0, fmt=fmt)
    return rows, specs


def test_tables_bitwise_identical_old_full_compact(tmp_path, fake_root):
    rows, specs = _folders(tmp_path)
    T = {fmt: loader.load_tables(tmp_path / fmt, rows, specs) for fmt in ("old", "full", "compact")}
    for k in ("runs", "windows", "days", "completeness", "d4"):
        ref = pickle.dumps(T["old"][k])
        assert pickle.dumps(T["full"][k]) == ref, k
        assert pickle.dumps(T["compact"][k]) == ref, k
    assert T["old"]["runs"] and T["old"]["windows"] and T["old"]["days"]
    for fmt in ("old", "full", "compact"):                    # the CSV files on disk too
        loader.write_tables(T[fmt], tmp_path / f"tab_{fmt}")
    for name in ("runs.csv", "windows.csv", "days.csv"):
        b = (tmp_path / "tab_old" / name).read_bytes()
        assert (tmp_path / "tab_full" / name).read_bytes() == b and (tmp_path / "tab_compact" / name).read_bytes() == b
    f = next(iter((tmp_path / "compact").rglob("trace_day_000.npz")))
    assert set(np.load(f).files) == {"cost", "vm_flag", "v_int", "box_change", "config", "d4"}


def test_tuning_terms_bitwise_identical(tmp_path, fake_root):
    rows, specs = _folders(tmp_path, n_seeds=1)
    by = {s.arm: s for s in specs}
    out = {}
    for fmt in ("old", "full", "compact"):
        tr = {a: loader.read_run(tmp_path / fmt, by[a]) for a in ARMS}
        c = {a: tuning._cost(tr[a][2], tr[a][1], by[a].feeder) for a in ARMS}
        sched = loader.schedule_of(by["N3"])
        out[fmt] = pickle.dumps(tuning.draw_terms(sched.entries, c["N3"], c["U1"], c["B_nc"], tr["N3"][2]["vm_flag"]))
    assert out["full"] == out["old"] and out["compact"] == out["old"]


def test_full_trace_rule():
    sp = RunSpec("case33bw", "33-ii", 0, 0, "B0")
    assert run_one.full_trace(sp)                                         # seed 0, evaluation draw: figures
    assert not run_one.full_trace(dataclasses.replace(sp, seed=1))
    assert not run_one.full_trace(dataclasses.replace(sp, seed=seeds.AUDIT_BASE))
    assert not run_one.full_trace(dataclasses.replace(sp, draw=seeds.TUNING_DRAW_MIN))   # tuning seed 0: compact
    assert not run_one.full_trace(dataclasses.replace(sp, draw=seeds.TIMING_DRAW))


def test_inconsistent_full_trace_refused():
    rng = np.random.default_rng(1)
    tr = dict(v_true=1 + 0.01 * rng.standard_normal((1440, 3)), q=rng.standard_normal((1440, 3)))
    man = dict(ofo=dict(rho=E.RHO))
    c = loader.trace_cost(tr, man, "case33bw")
    assert loader.trace_cost(dict(tr, cost=c), man, "case33bw").tobytes() == c.tobytes()
    bad = c.copy(); bad[7] = np.nextafter(bad[7], 2.0)
    with pytest.raises(ValueError, match="differs"):
        loader.trace_cost(dict(tr, cost=bad), man, "case33bw")


def test_real_run_compact_cost_equals_full(tmp_path, monkeypatch):
    """A real post-freeze run (non-learning arm, 2 days, timing draw; the freeze faked in this process only): the
    compact file's cost equals tick_cost on the full trace of the same run, and the trajectory hash does not depend on
    the file format (full_trace forced either way)."""
    monkeypatch.setattr(run_one.manifest, "frozen", lambda: True)
    sp = RunSpec("case33bw", "33-ii", seeds.TIMING_DRAW, 0, "B0", days=2)
    hashes, costs = {}, {}
    for full in (True, False):
        monkeypatch.setattr(run_one, "full_trace", lambda s, f=full: f)
        d = tmp_path / f"full_{full}"
        r = run_one.run(sp, d)
        hashes[full] = r["traj_sha256"]
        tr = {}
        for p in sorted(d.glob("trace_day_*.npz")):
            with np.load(p) as z:
                for k in z.files:
                    tr.setdefault(k, []).append(z[k])
        tr = {k: np.concatenate(v) if k != "d4" else np.vstack(v) for k, v in tr.items()}
        costs[full] = loader.trace_cost(tr, r, sp.feeder)                 # full: checks cost == cost_from_trace
        if not full:
            assert "v_true" not in tr and "q" not in tr
    assert hashes[True] == hashes[False]
    assert costs[True].tobytes() == costs[False].tobytes() and len(costs[True]) == 2 * schedules.DAY
