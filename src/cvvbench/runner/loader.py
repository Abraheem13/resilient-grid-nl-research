"""Run folders -> run tables for the statistics (docs/RUN_TABLES.md, version TABLES_VERSION). Owner A8; consumer A5.

`read_run(root, spec)` reads one folder (pool.run_dir layout). `load_tables(root, rows, ...)` builds the two
tables of docs/RUN_TABLES.md (runs, windows) for evaluation rows of the run matrix, with references U1 / B_nc of
the same group, metrics by protocol.metrics.run_metrics, and the completeness check. FR D-027 §4: a run that failed
twice is a row with its status and no metric (never imputed); `completeness` counts it.
Reading evaluation runs needs the frozen ROOT (the schedule is rebuilt by data.schedules).
"""
from __future__ import annotations

import csv
import json
import pathlib

import numpy as np

from ..data import schedules
from ..protocol import metrics as M
from . import manifest, pool

TABLES_VERSION = "cvvbench-tables-v1"
METRIC_CELLS = {"33-i": ("33-i",), "33-ii": ("33-ii", "33-ii-T5"), "33-iii": ("33-iii",),
                "MV-mix": ("MV-mix:iii", "MV-mix:ii", "MV-mix:background")}
GROUP_KEYS = ("feeder", "cell", "draw", "seed", "days", "a_d", "cell_role")
RUN_COLS = ("run_id", "feeder", "cell", "metric_cell", "endpoint", "analysis_family", "cell_role", "draw", "seed", "arm",
            "variant", "label_latency", "a_d", "projection", "days", "status", "attempts", "n_ticks", "primary",
            "ratio_of_sums", "n_windows", "n_masked", "J_rev", "T_eps_censored_fraction", "VM_W", "VI_W", "VM_run",
            "VI_run", "J_ss_run", "J_mix", "J_mix_ratio_of_sums", "n_mix_visits", "n_box", "energised_min",
            "energised_max", "traj_sha256", "code_tree_sha256", "gamma0_sha256", "offline_state_sha256",
            "ref_orc_run_id", "ref_nc_run_id")
WIN_COLS = ("run_id", "metric_cell", "w", "kind", "family", "label", "cfg", "first", "t", "stop", "visit_end", "x", "VM",
            "VI", "T_eps", "T_eps_censored", "J_ss")


class IncompleteRunsError(RuntimeError):
    pass


def read_run(root, spec, *, need_trace: bool = True):
    """(status, manifest, trace) of one run folder. status: 'missing', 'stale', 'incomplete', or the manifest's."""
    d = pool.run_dir(root, spec)
    mp = d / "manifest.json"
    if not mp.exists():
        return "missing", None, None
    man = json.loads(mp.read_text())
    if man.get("run_id") != manifest.run_id(spec.canonical()):
        return "stale", man, None
    if man.get("status") != "OK":
        return man.get("status", "UNKNOWN"), man, None
    if not need_trace:
        return "OK", man, None
    days = sorted(d.glob("trace_day_*.npz"))
    if len(days) != spec.days or [int(p.stem[-3:]) for p in days] != list(range(spec.days)):
        return "incomplete", man, None
    tr = {}
    for p in days:
        with np.load(p) as z:
            for k in z.files:
                tr.setdefault(k, []).append(z[k])
    tr = {k: np.concatenate(v) if k != "d4" else np.vstack(v) for k, v in tr.items()}
    if len(tr["q"]) != spec.days * schedules.DAY:
        return "incomplete", man, None
    return "OK", man, tr


def _group(row: dict) -> tuple:
    return tuple(row.get(k) for k in GROUP_KEYS)


def _core_group(row: dict) -> tuple:
    return tuple(row.get(k) if k != "cell_role" else "core" for k in GROUP_KEYS[:-2]) + (0.10, "core")


def _num(x):
    if x is None:
        return ""
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return "" if not np.isfinite(x) else float(x)
    return x


def load_tables(root, rows: list, specs: list, *, frozen_code: str | None = None, require_complete: bool = True,
                W: int = M.W_MIN) -> dict:
    """rows: evaluation rows of the run matrix (dicts); specs: the RunSpecs made from them (matrix.to_runspec), same
    order. Returns dict(runs=[...], windows=[...], completeness={...}). frozen_code: the code-tree hash the runs must
    carry (default: the frozen one if prereg/SHA256SUMS lists it)."""
    if len(rows) != len(specs):
        raise ValueError("rows and specs differ in length")
    if frozen_code is None and manifest.frozen():
        frozen_code = manifest.frozen_code_sha()
    state, loaded = {}, {}
    for r, s in zip(rows, specs):
        st, man, tr = read_run(root, s)
        if st == "OK" and frozen_code is not None and man.get("code_tree_sha256") != frozen_code:
            st = "stale"
        rid = manifest.run_id(s.canonical())
        state[rid] = dict(status=st, arm=r["arm"], feeder=r["feeder"], cell=r["cell"], draw=r["draw"], seed=r["seed"],
                          cell_role=r.get("cell_role"), attempts=(man or {}).get("attempts", 1),
                          final=bool((man or {}).get("final")))
        loaded[rid] = (r, s, man, tr)
    groups = {}
    for rid, (r, s, man, tr) in loaded.items():
        if r["arm"] in ("U1", "B_nc"):
            groups.setdefault(_group(r), {})[r["arm"]] = rid
    runs, wins = [], []
    for rid, (r, s, man, tr) in loaded.items():
        g = groups.get(_group(r), {})
        if not {"U1", "B_nc"} <= set(g):
            g = groups.get(_core_group(r), {})
        if state[rid]["status"] == "OK" and not {"U1", "B_nc"} <= set(g):
            state[rid]["status"] = "no_reference"
        ok_refs = all(state.get(g.get(a), {}).get("status") == "OK" for a in ("U1", "B_nc"))
        base = dict(run_id=rid, feeder=r["feeder"], cell=r["cell"], analysis_family=r.get("analysis_family"),
                    cell_role=r.get("cell_role"), draw=r["draw"], seed=r["seed"], arm=r["arm"], variant=r.get("variant", ""),
                    label_latency=s.label_latency, a_d=s.a_d, projection=s.projection, days=s.days,
                    status=state[rid]["status"], attempts=state[rid]["attempts"],
                    traj_sha256=(man or {}).get("traj_sha256"), code_tree_sha256=(man or {}).get("code_tree_sha256"),
                    gamma0_sha256=(man or {}).get("gamma0_sha256"),
                    offline_state_sha256=(man or {}).get("offline_state_sha256"),
                    ref_orc_run_id=g.get("U1"), ref_nc_run_id=g.get("B_nc"))
        if state[rid]["status"] != "OK" or not ok_refs:
            for mc in METRIC_CELLS[r["cell"]]:
                runs.append(dict(base, metric_cell=mc, endpoint=M.ENDPOINTS[mc][0]))
            continue
        rho, v_ref = float(man["ofo"]["rho"]), M.v_ref_for(r["feeder"])
        c = M.cost_from_trace(tr, rho, v_ref)
        c_orc = M.cost_from_trace(loaded[g["U1"]][3], float(loaded[g["U1"]][2]["ofo"]["rho"]), v_ref)
        c_nc = M.cost_from_trace(loaded[g["B_nc"]][3], float(loaded[g["B_nc"]][2]["ofo"]["rho"]), v_ref)
        sched = schedule_of(s)
        en = (man.get("energised_buses") or {})
        for mc in METRIC_CELLS[r["cell"]]:
            m = M.run_metrics(mc, sched.entries, c, c_orc, c_nc, tr["vm_flag"], tr["v_int"],
                              tr["box_change"] if "box_change" in tr else None, W)
            row = dict(base, metric_cell=mc, endpoint=m["endpoint"], n_ticks=m["n_ticks"], primary=m["primary"],
                       ratio_of_sums=m["ratio_of_sums"], n_windows=m["n_windows"], n_masked=m.get("n_masked"),
                       J_rev=m.get("J_rev"), T_eps_censored_fraction=m.get("T_eps_censored_fraction"),
                       VM_W=m.get("VM_W"), VI_W=m.get("VI_W"), VM_run=m.get("VM_run"), VI_run=m.get("VI_run"),
                       J_ss_run=m.get("J_ss") if np.isscalar(m.get("J_ss")) else None, J_mix=m.get("J_mix"),
                       J_mix_ratio_of_sums=m.get("J_mix_ratio_of_sums"), n_mix_visits=m.get("n_mix_visits"),
                       n_box=m.get("n_box"), energised_min=en.get("min"), energised_max=en.get("max"))
            runs.append(row)
            wins += _window_rows(rid, mc, sched.entries, m, (c, c_orc, c_nc), W)
    _check_pairing(runs, wins)
    comp = completeness(state)
    if require_complete and comp["n_not_ok"]:
        raise IncompleteRunsError(f"{comp['n_not_ok']} of {comp['n_expected']} runs are not OK: {comp['by_status']}")
    return dict(version=TABLES_VERSION, runs=runs, windows=wins, completeness=comp)


def schedule_of(spec):
    """The schedule exactly as run_one.run builds it (cell_spec, optional episode_days)."""
    import dataclasses
    cs = schedules.cell_spec(spec.cell, spec.feeder, spec.draw)
    return schedules.generate(spec.cell, spec.draw, cs if spec.episode_days is None else
                              dataclasses.replace(cs, days=int(spec.episode_days)))


def _window_rows(rid, mc, entries, m, cs, W) -> list:
    n = len(cs[0])
    _, wl = M.cell_windows(mc, entries, n, W)
    out = []
    if wl is None:
        out.append(dict(run_id=rid, metric_cell=mc, w=0, kind="run", x=m["primary"], VM=m.get("VM_run"), VI=m.get("VI_run"),
                        J_ss=m.get("J_ss") if np.isscalar(m.get("J_ss")) else None))
        mw = M.windows_from_entries(entries, n, W, kind="mix_visit") if "x_mix" in m else []
        for i, w in enumerate(mw):
            out.append(dict(run_id=rid, metric_cell=mc, w=i + 1, kind=w.kind, family=w.family, label=w.label, cfg=w.cfg,
                            first=w.first, t=w.t, stop=w.stop, visit_end=w.visit_end, x=m["x_mix"][i],
                            VM=m["VM_mix_window"][i] if "VM_mix_window" in m else None,
                            VI=m["VI_mix_window"][i] if "VI_mix_window" in m else None))
        return out
    rp = [w for w in wl if not w.first]
    tau, cens = M.revisit_latency(*cs, rp) if rp else (np.zeros(0), np.zeros(0, bool))
    rep = iter(zip(tau, cens))
    for i, w in enumerate(wl):
        te, tc = (next(rep) if not w.first else (None, None))
        out.append(dict(run_id=rid, metric_cell=mc, w=i, kind=w.kind, family=w.family, label=w.label, cfg=w.cfg,
                        first=w.first, t=w.t, stop=w.stop, visit_end=w.visit_end, x=m["x_window"][i],
                        VM=m["VM_window"][i] if "VM_window" in m else None,
                        VI=m["VI_window"][i] if "VI_window" in m else None, T_eps=te, T_eps_censored=tc,
                        J_ss=m["J_ss"][i] if not np.isscalar(m.get("J_ss")) else None))
    return out


def _check_pairing(runs, wins) -> None:
    """Same (feeder, metric_cell, draw, seed, days): every OK arm has the same window list (onsets and kinds)."""
    rk = {r["run_id"]: r for r in runs}
    sig = {}
    for w in wins:
        r = rk[w["run_id"]]
        key = (r["feeder"], w["metric_cell"], r["draw"], r["seed"], r["days"], r["run_id"])
        sig.setdefault(key, []).append((w["w"], w["kind"], w.get("t")))
    ref = {}
    for (f, mc, d, s, dd, rid), v in sig.items():
        k = (f, mc, d, s, dd)
        if k in ref and ref[k] != v:
            raise AssertionError(f"window lists differ within {k}: pairing broken")
        ref.setdefault(k, v)


def completeness(state: dict) -> dict:
    by = {}
    for v in state.values():
        by[v["status"]] = by.get(v["status"], 0) + 1
    fails = {}
    for v in state.values():
        if v["status"] not in ("OK", "missing", "stale", "incomplete", "no_reference"):
            k = f"{v['feeder']}|{v['cell']}|{v['arm']}"
            fails[k] = fails.get(k, 0) + 1
    return dict(n_expected=len(state), by_status=by, n_not_ok=sum(n for s, n in by.items() if s != "OK"),
                failed_runs_by_cell_arm=fails,
                runs=[dict(run_id=k, **v) for k, v in sorted(state.items())])


def write_tables(tables: dict, out_dir) -> dict:
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    for name, cols in (("runs", RUN_COLS), ("windows", WIN_COLS)):
        with open(out / f"{name}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in tables[name]:
                w.writerow({k: _num(r.get(k)) for k in cols})
    (out / "completeness.json").write_text(json.dumps(dict(version=tables["version"], **tables["completeness"]),
                                                      indent=1, default=str))
    return {n: str(out / f"{n}.csv") for n in ("runs", "windows")}
