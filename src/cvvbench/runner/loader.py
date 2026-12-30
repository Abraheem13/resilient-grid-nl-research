"""Run folders -> run tables for the statistics (docs/RUN_TABLES.md, version TABLES_VERSION). Owner A8; consumer A5.

`read_run(root, spec)` reads one folder (pool.run_dir layout). `load_tables(root, rows, ...)` builds the two
tables of docs/RUN_TABLES.md (runs, windows) for evaluation rows of the run matrix, with references U1 / B_nc of
the same group, metrics by protocol.metrics.run_metrics, and the completeness check. FR D-027 §4: a run that failed
twice is a row with its status and no metric (never imputed); `completeness` counts it.
Reading evaluation runs needs the frozen ROOT (the schedule is rebuilt by data.schedules).
"""
from __future__ import annotations

import csv
import functools
import json
import math
import pathlib

import numpy as np

from ..data import schedules, seeds
from ..protocol import metrics as M
from . import manifest, pool

TABLES_VERSION = "cvvbench-tables-v1"
METRIC_CELLS = {"33-i": ("33-i",), "33-ii": ("33-ii", "33-ii-T5"), "33-iii": ("33-iii",),
                "MV-mix": ("MV-mix:iii", "MV-mix:ii", "MV-mix:background")}
GROUP_KEYS = ("feeder", "cell", "draw", "seed", "days", "a_d", "cell_role")
RUN_COLS = ("run_id", "feeder", "cell", "metric_cell", "endpoint", "analysis_family", "cell_role", "draw", "seed", "arm",
            "variant", "label_latency", "a_d", "projection", "days", "status", "attempts", "n_ticks", "primary",
            "ratio_of_sums", "n_windows", "n_masked", "J_rev", "T_eps_censored_fraction", "VM_W", "VI_W", "VM_run",
            "VI_run", "J_ss_run", "J_mix", "J_mix_ratio_of_sums", "n_mix_visits", "n_box", "n_br", "n_osc", "n_osc_ticks",
            "energised_min",
            "energised_max", "traj_sha256", "code_tree_sha256", "gamma0_sha256", "offline_state_sha256",
            "ref_orc_run_id", "ref_nc_run_id")
WIN_COLS = ("run_id", "metric_cell", "w", "kind", "family", "label", "cfg", "first", "t", "stop", "visit_end", "x", "VM",
            "VI", "T_eps", "T_eps_censored", "J_ss")


OSC_COLS = ("n_br", "n_osc", "n_osc_ticks")   # P6 split (FR D-028 §9.10 item 1), from the manifest (run_one)


def osc_excerpts(root, spec, n_osc=None) -> list:
    """The run's n_osc event excerpts (A8_wave2_report.md §21.1; A5 analysis.audit_osc_event input)."""
    from . import osc_record
    return osc_record.read_excerpts(pool.run_dir(root, spec), n_osc)


def read_probe(root, spec) -> dict | None:
    """The run's D1-D3 probe file (A8_wave2_report.md §22.1), or None: 'not stored', never 0."""
    from . import probe
    return probe.read_probe(pool.run_dir(root, spec))


class IncompleteRunsError(RuntimeError):
    pass


def read_run(root, spec, *, need_trace: bool = True):
    """(status, manifest, trace) of one run folder. status: 'missing', 'stale' (another spec, or an OK run whose
    offline state / Gamma_0 hash differs from the file now beside the results: offline.stale_reason), 'incomplete',
    or the manifest's."""
    d = pool.run_dir(root, spec)
    mp = d / "manifest.json"
    if not mp.exists():
        return "missing", None, None
    man = json.loads(mp.read_text())
    if man.get("run_id") != manifest.run_id(spec.canonical()):
        return "stale", man, None
    if man.get("status") != "OK":
        return man.get("status", "UNKNOWN"), man, None
    from . import offline
    if offline.stale_reason(spec, man) is not None:             # O-18a: another offline state or Gamma_0 than the run's
        return "stale", man, None
    days = sorted(d.glob("trace_day_*.npz"))
    if len(days) != spec.days or [int(p.stem[-3:]) for p in days] != list(range(spec.days)):
        return "incomplete", man, None
    if not need_trace:
        return "OK", man, None
    tr = {}
    for p in days:
        with np.load(p) as z:
            for k in z.files:
                tr.setdefault(k, []).append(z[k])
    tr = {k: np.concatenate(v) if k != "d4" else np.vstack(v) for k, v in tr.items()}
    if len(tr["cost"] if "cost" in tr else tr["q"]) != spec.days * schedules.DAY:
        return "incomplete", man, None
    return "OK", man, tr


def _key(row: dict, k):
    v = row.get(k)
    if k == "a_d":                     # matrix rows leave a_d out for the default box (RunSpec a_d = 0.10)
        return 0.10 if v is None else float(v)
    return v


def _group(row: dict) -> tuple:
    return tuple(_key(row, k) for k in GROUP_KEYS)


def _core_group(row: dict) -> tuple:
    """The core group of a row without its own references (safety pair, S3): same feeder, cell, draw, seed, days;
    the default box; role core. Found by the dry run on the real matrix (2026-12-25): core rows carry no a_d, so the
    old key (a_d = 0.10 against None) never matched and every safety-pair run read 'no_reference'."""
    return tuple(_key(row, k) for k in GROUP_KEYS[:-2]) + (0.10, "core")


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


TRACE_USED = ("cost", "v_true", "q", "vm_flag", "v_int", "box_change", "d4")   # the loader keeps nothing else


def trace_cost(tr: dict, man: dict, feeder: str) -> np.ndarray:
    """c(t) of a run: the stored per-tick 'cost' (run_one.day_arrays, O-19d compact trace), else computed from
    v_true and q by the same function. A full trace has both, and they must agree bitwise."""
    if "cost" not in tr:
        return M.cost_from_trace(tr, float(man["ofo"]["rho"]), M.v_ref_for(feeder))
    c = np.asarray(tr["cost"], dtype=float)
    if "v_true" in tr and "q" in tr:
        ref = M.cost_from_trace(tr, float(man["ofo"]["rho"]), M.v_ref_for(feeder))
        if ref.shape != c.shape or ref.tobytes() != c.tobytes():
            raise ValueError("stored per-tick cost differs from cost_from_trace(v_true, q): trace is inconsistent")
    return c


def _cost_of(root, spec, man):
    st, _, tr = read_run(root, spec)
    if st != "OK":
        raise IncompleteRunsError(f"{spec.arm}: {st} while reading its trace")
    return trace_cost(tr, man, spec.feeder), {k: tr[k] for k in TRACE_USED if k in tr}


def load_tables(root, rows: list, specs: list, *, frozen_code: str | None = None, require_complete: bool = True,
                W: int = M.W_MIN) -> dict:
    """rows: evaluation rows of the run matrix (dicts); specs: the RunSpecs made from them (matrix.to_runspec), same
    order. Returns dict(runs=[...], windows=[...], days=[...], completeness={...}). frozen_code: the code-tree hash the
    runs must carry (default: the frozen one if prereg/SHA256SUMS lists it).
    Memory: pass 1 reads manifests only; pass 2 goes group by group, keeping only the group's U1 / B_nc cost arrays
    and one run's trace at a time (a 366-day trace is ~100 MB)."""
    if len(rows) != len(specs):
        raise ValueError("rows and specs differ in length")
    if frozen_code is None and manifest.frozen():
        frozen_code = manifest.frozen_code_sha()
    state, meta = {}, {}
    for r, s in zip(rows, specs):                                   # pass 1: manifests and file counts only
        st, man, _ = read_run(root, s, need_trace=False)
        if st == "OK" and frozen_code is not None and man.get("code_tree_sha256") != frozen_code:
            st = "stale"
        rid = manifest.run_id(s.canonical())
        state[rid] = dict(status=st, arm=r["arm"], feeder=r["feeder"], cell=r["cell"], draw=r["draw"], seed=r["seed"],
                          cell_role=r.get("cell_role"), attempts=(man or {}).get("attempts", 1),
                          final=bool((man or {}).get("final")))
        meta[rid] = (r, s, man)
    groups = {}
    for rid, (r, s, man) in meta.items():
        if r["arm"] in ("U1", "B_nc"):
            groups.setdefault(_group(r), {})[r["arm"]] = rid
    ref_of, todo = {}, {}
    for rid, (r, s, man) in meta.items():
        g = groups.get(_group(r), {})
        if not {"U1", "B_nc"} <= set(g):
            g = groups.get(_core_group(r), {})
        if state[rid]["status"] == "OK" and not {"U1", "B_nc"} <= set(g):
            state[rid]["status"] = "no_reference"
        ref_of[rid] = g
        todo.setdefault((g.get("U1"), g.get("B_nc")), []).append(rid)
    runs, wins, days = [], [], []
    d4 = {}                                                   # (role, feeder, cell, arm_id) -> D4 accumulators
    for (u1, bnc), rids in todo.items():                            # pass 2: one reference pair at a time
        ok_refs = u1 is not None and bnc is not None and all(state[x]["status"] == "OK" for x in (u1, bnc))
        if ok_refs:
            c_orc = _cost_of(root, meta[u1][1], meta[u1][2])[0]; c_nc = _cost_of(root, meta[bnc][1], meta[bnc][2])[0]
        for rid in rids:
            r, s, man = meta[rid]; g = ref_of[rid]
            base = dict(run_id=rid, feeder=r["feeder"], cell=r["cell"], analysis_family=r.get("analysis_family"),
                        cell_role=r.get("cell_role"), draw=r["draw"], seed=r["seed"], arm=r["arm"],
                        variant=r.get("variant", ""), label_latency=s.label_latency, a_d=s.a_d, projection=s.projection,
                        days=s.days, status=state[rid]["status"], attempts=state[rid]["attempts"],
                        traj_sha256=(man or {}).get("traj_sha256"), code_tree_sha256=(man or {}).get("code_tree_sha256"),
                        gamma0_sha256=(man or {}).get("gamma0_sha256"),
                        offline_state_sha256=(man or {}).get("offline_state_sha256"),
                        ref_orc_run_id=g.get("U1"), ref_nc_run_id=g.get("B_nc"),
                        **{k: (man or {}).get(k) for k in OSC_COLS})    # FR §9.10: on failed runs too (n_br)
            if state[rid]["status"] != "OK" or not ok_refs:
                for mc in METRIC_CELLS[r["cell"]]:
                    runs.append(dict(base, metric_cell=mc, endpoint=M.ENDPOINTS[mc][0]))
                continue
            c, tr = _cost_of(root, s, man)
            _d4_add(d4, (r.get("cell_role"), r["feeder"], r["cell"], arm_id(r)), tr.get("d4"))
            sched = schedule_of(s)
            en = (man.get("energised_buses") or {})
            for mc in METRIC_CELLS[r["cell"]]:
                m = M.run_metrics(mc, sched.entries, c, c_orc, c_nc, tr["vm_flag"], tr["v_int"], tr.get("box_change"), W)
                runs.append(dict(base, metric_cell=mc, endpoint=m["endpoint"], n_ticks=m["n_ticks"], primary=m["primary"],
                                 ratio_of_sums=m["ratio_of_sums"], n_windows=m["n_windows"], n_masked=m.get("n_masked"),
                                 J_rev=m.get("J_rev"), T_eps_censored_fraction=m.get("T_eps_censored_fraction"),
                                 VM_W=m.get("VM_W"), VI_W=m.get("VI_W"), VM_run=m.get("VM_run"), VI_run=m.get("VI_run"),
                                 J_ss_run=m.get("J_ss") if np.isscalar(m.get("J_ss")) else None, J_mix=m.get("J_mix"),
                                 J_mix_ratio_of_sums=m.get("J_mix_ratio_of_sums"), n_mix_visits=m.get("n_mix_visits"),
                                 n_box=m.get("n_box"), energised_min=en.get("min"), energised_max=en.get("max")))
                wins += _window_rows(rid, mc, sched.entries, m, (c, c_orc, c_nc), W)
                days += _day_rows(rid, mc, m)
            del tr, c
    _check_pairing(runs, wins)
    check_tables(runs, wins, days)
    comp = completeness(state)
    if require_complete and comp["n_not_ok"]:
        raise IncompleteRunsError(f"{comp['n_not_ok']} of {comp['n_expected']} runs are not OK: {comp['by_status']}")
    return dict(version=TABLES_VERSION, runs=runs, windows=wins, days=days, completeness=comp,
                d4=_d4_merge(d4),
                d4_role={k: _d4_summary(v) for k, v in d4.items()})


VARIANT_SUFFIX = {"L30": "_30min", "Linf": "_inf", "1547": "_1547"}   # = protocol.analysis.VARIANT_ARM (A1 roster
#                                                       names B8_30min, B8_inf; B1_1547 = "B1-1547", A7 N-2)


def arm_id(row: dict) -> str:
    return str(row["arm"]) + VARIANT_SUFFIX.get(str(row.get("variant") or ""), "")


D4_OWN_ROLES = ("safety_pair", "secondary_2", "secondary_3")   # same (feeder, cell, arm id) as core runs: kept apart


def _d4_merge(acc: dict) -> dict:
    """tables['d4'] (arms.csv): (feeder, cell, arm id) -> D4 of the runs of every role except D4_OWN_ROLES (the
    safety pair's unprojected B2 / N3 collided with the core here, A5 §16.5); per role in tables['d4_role']."""
    out = {}
    for (role, *key), a in acc.items():
        if role in D4_OWN_ROLES:
            continue
        m = out.setdefault(tuple(key), dict(n=0, n_active=0, n_act_rows=0, sum_dout=0.0, max_dout=0.0))
        for k in ("n", "n_active", "n_act_rows", "sum_dout"):
            m[k] += a[k]
        m["max_dout"] = max(m["max_dout"], a["max_dout"])
    return {k: _d4_summary(v) for k, v in out.items()}


def _d4_add(acc, key, d4):
    """D4 rows (t, delta_out, ||Xc - X_true||, projection active) of one run; rows from before 2026-12-24 have no
    'active' column and add nothing to the share."""
    a = acc.setdefault(key, dict(n=0, n_active=0, n_act_rows=0, sum_dout=0.0, max_dout=0.0))
    if d4 is None or len(d4) == 0:
        return
    d4 = np.asarray(d4, float)
    a["n"] += len(d4); a["sum_dout"] += float(d4[:, 1].sum()); a["max_dout"] = max(a["max_dout"], float(d4[:, 1].max()))
    if d4.shape[1] >= 4:
        a["n_act_rows"] += len(d4); a["n_active"] += int(d4[:, 3].sum())


def _d4_summary(a):
    return dict(D4_n=a["n"], D4_projection_active=(a["n_active"] / a["n_act_rows"]) if a["n_act_rows"] else None,
                D4_delta_out=(a["sum_dout"] / a["n"]) if a["n"] else None, D4_delta_out_max=a["max_dout"] if a["n"] else None)


WHOLE_RUN_CELLS = ("33-i", "MV-mix:background")    # = protocol.analysis.WHOLE_RUN: the cells with a day table


def _day_rows(rid, mc, m) -> list:
    """days.csv rows (DAY_COLS) of a whole-run metric cell, from run_metrics' day_* arrays (kept ticks only)."""
    if mc not in WHOLE_RUN_CELLS:
        return []
    if "day_num" not in m:
        raise IncompleteRunsError(f"{mc}: run_metrics returned no day sums")
    n = len(m["day_num"])
    col = lambda k: m[k] if k in m else [None] * n
    return [dict(run_id=rid, metric_cell=mc, day=k, num=float(m["day_num"][k]), den=float(m["day_den"][k]),
                 kept=int(m["day_kept"][k]), VM=_f(col("day_VM")[k]), VI=_f(col("day_VI")[k])) for k in range(n)]


def _f(x):
    return None if x is None else float(x)


def check_tables(runs, wins, days) -> None:
    """Table completeness (docs/RUN_TABLES.md): every OK row of a whole-run cell has n_ticks // 1440 day rows
    (days 0..n-1, kept ticks summing to n_ticks - n_masked) and one 'run' window row; every OK row of a window cell
    has n_windows window rows; no row of a failed run has windows or days."""
    from collections import Counter
    nw = Counter((w["run_id"], w["metric_cell"]) for w in wins if w["kind"] != "run")
    nr = Counter((w["run_id"], w["metric_cell"]) for w in wins if w["kind"] == "run")
    dd = {}
    for d in days:
        dd.setdefault((d["run_id"], d["metric_cell"]), []).append(d)
    for r in runs:
        k = (r["run_id"], r["metric_cell"])
        if r["status"] != "OK" or r.get("primary") is None:
            if nw.get(k) or nr.get(k) or k in dd:
                raise AssertionError(f"{k}: a run without metrics has window or day rows")
            continue
        if r["metric_cell"] in WHOLE_RUN_CELLS:
            ds = dd.get(k, [])
            if [d["day"] for d in ds] != list(range(r["n_ticks"] // schedules.DAY)) or nr.get(k) != 1:
                raise AssertionError(f"{k}: day table incomplete ({len(ds)} days for {r['n_ticks']} ticks)")
            if sum(d["kept"] for d in ds) != r["n_ticks"] - (r.get("n_masked") or 0):
                raise AssertionError(f"{k}: kept ticks of the day table differ from the run row")
        elif nw.get(k, 0) != r["n_windows"]:
            raise AssertionError(f"{k}: {nw.get(k, 0)} window rows for n_windows = {r['n_windows']}")


def schedule_of(spec):
    """The schedule exactly as run_one.run builds it (cell_spec, optional episode_days); cached per process."""
    return _schedule(spec.cell, spec.feeder, int(spec.draw), spec.episode_days, seeds.root(int(spec.draw)))


@functools.lru_cache(maxsize=64)
def _schedule(cell, feeder, draw, episode_days, _root):
    import dataclasses
    cs = schedules.cell_spec(cell, feeder, draw)
    return schedules.generate(cell, draw, cs if episode_days is None else dataclasses.replace(cs, days=int(episode_days)))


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


DAY_COLS = ("run_id", "metric_cell", "day", "num", "den", "kept", "VM", "VI")   # = protocol.analysis.DAY_COLS (A5)


def write_tables(tables: dict, out_dir) -> dict:
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    for name, cols in (("runs", RUN_COLS), ("windows", WIN_COLS), ("days", DAY_COLS)):
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in tables[name]:
                w.writerow({k: _num(r.get(k)) for k in cols})
    (out / "completeness.json").write_text(json.dumps(dict(version=tables["version"], **tables["completeness"]),
                                                      indent=1, default=str), encoding="utf-8", newline="\n")
    return {n: str(out / f"{n}.csv") for n in ("runs", "windows", "days")}


def read_tables(out_dir) -> dict:
    """The three tables back from disk as lists of dicts (pandas types: numbers float/int, empty cells NaN, strings
    kept), the form protocol.analysis.Data takes."""
    import pandas as pd
    out = pathlib.Path(out_dir); res = {}
    for name in ("runs", "windows", "days"):
        df = pd.read_csv(out / f"{name}.csv", dtype={"run_id": str, "status": str, "variant": str, "label": str,
                                                    "kind": str, "family": str, "metric_cell": str}, keep_default_na=True)
        if "variant" in df:
            df["variant"] = df["variant"].fillna("")
        res[name] = df.to_dict("records")
    res["completeness"] = json.loads((out / "completeness.json").read_text())
    return res


# ------------------------------------------------------------------------------------------ arms.csv (A5 `extras`)
ARM_COLS = ("feeder", "cell", "arm", "mult_adds", "memory_S", "writes_U", "wall_median", "wall_p99", "tuning_cpu_h",
            "offline_cpu_h", "D4_projection_active", "D4_delta_out", "D4_delta_out_max", "D4_n",
            "mult_adds_est", "mult_adds_common", "proj_mult_adds_per_iter",          # I-090 (A6): parts of mult_adds
            "status")                                   # OK, or 'no feasible configuration' (analyse gaps item 1)
EXTRA_METRICS = ("mult_adds", "memory_S", "writes_U", "wall_median", "wall_p99", "tuning_cpu_h", "offline_cpu_h",
                 "D4_projection_active", "D4_delta_out")
NO_ESTIMATOR = ("B_nc", "B1")       # no Estimator: S, U and mult-adds come from protocol.budget directly (I-090, A6)


def budget_of(feeder: str, arm: str, hp: dict | None, m: int, label_latency=None) -> dict:
    """memory S, writes U (per hour) and mult-adds per tick of one arm from its declared budget (= Estimator.budget():
    protocol.budget.formula / mult_adds with the frozen hp and the feeder's knobs; B0 / U2 S and U from their own
    budget()). mult_adds = mult_adds_est (learner-specific) + mult_adds_common (dither/box + OFO step; B1: droop law);
    proj_mult_adds_per_iter = |V| m^2 per Wolfe major iteration of Pi_H (data-dependent, not in mult_adds; its cost
    is in the measured wall time). B1: S = 7 + 2m (A6 §4.2), U = 0; B_nc: all 0 (I-090).
    I-103: the sizes (K, k_w, K_GP, C_GP, d_a) are those of budget.with_sizes, the function that gives every run its
    hp (matrix.to_runspec), so the reported budget is that of the estimator as built; a frozen hp that carries another
    size raises ValueError (tests/test_knobs_reach_estimators.py builds the estimators and compares)."""
    from types import SimpleNamespace
    from ..protocol import budget as BU
    from . import run_one
    hp = BU.with_sizes(arm, feeder, hp or {})
    k = BU.KNOBS[feeder]; C2 = int(hp.get("C2", 15))
    sz = BU.size_knobs(arm, feeder, hp)                    # only the arm's own sizes; the others are not in its formula
    tv = hp.get("T_v_s", math.inf)
    mk = dict(m=m, N_b=k["N_b"], C2=C2, **sz,
              W_pe=int(hp.get("W_pe", 15)), n_e=BU.LIB_ENTRIES_MAX[feeder], scale=bool(hp.get("scale", True)),
              output=str(hp.get("output", "mixture")), scale_fit=bool(hp.get("scale_fit", True)),
              C_key=int(hp.get("C_key", 15)), finite_T_v=tv is not None and math.isfinite(float(tv)),
              n_vert=BU.N_VERTICES[feeder])
    ma = BU.mult_adds(arm, **mk)
    mad = dict(mult_adds=int(round(ma["est"])) + int(round(ma["common"])), mult_adds_est=int(round(ma["est"])),
               mult_adds_common=int(round(ma["common"])), proj_mult_adds_per_iter=int(ma["proj_per_iter"]))
    if arm == "B_nc":
        return dict(memory_S=0, writes_U=0.0, **mad)
    if arm == "B1":
        return dict(memory_S=BU.B1_PARAMS + 2 * m, writes_U=0.0, **mad)
    cls = run_one.estimator_class(arm)
    if arm in ("B0", "U2"):
        ctx = SimpleNamespace(m=m, X0=np.zeros((m, m)))
        b = cls(dict(hp), ctx, None).budget()
        return dict(memory_S=int(b.persistent_floats), writes_U=float(b.writes_per_hour), **mad)
    kw = dict(m=m, N_b=k["N_b"] if getattr(cls, "uses_library", False) else 1, C2=C2, **sz)
    if arm == "B3":
        kw["W_pe"] = int(hp.get("W_pe", 15))
    if arm in ("B7", "B8"):
        L = label_latency
        kw.update(L=0 if (L is None or not np.isfinite(float(L))) else int(L), scale=bool(hp.get("scale", True)))
    S_, U_, _ = BU.formula(arm, **kw)
    return dict(memory_S=int(S_), writes_U=float(U_), **mad)


def tuning_cpu_h(feeder: str, results_root, offline_dir, extra_arms=()) -> dict:
    """{arm: CPU-h} summed over the arm's tuning-run manifests (cpu_setup_s + cpu_loop_s; every trial, failed ones
    included when their manifest carries CPU)."""
    from . import tuning
    plan = tuning.tuning_plan(feeder, cache_dir=results_root, extra_arms=extra_arms)
    out = {}
    for r in tuning.runnable_rows(feeder, plan, extra_arms):
        if r["arm"] in ("U1", "B_nc"):
            continue
        from . import matrix
        sp = matrix.to_runspec(r, plan["hp_table"], offline_dir)
        mp = pool.run_dir(results_root, sp) / "manifest.json"
        if not mp.exists():
            raise IncompleteRunsError(f"tuning run {r['arm']} {r['hp_key']} draw {r['draw']}: missing")
        man = json.loads(mp.read_text())
        out[r["arm"]] = out.get(r["arm"], 0.0) + (float(man.get("cpu_setup_s") or 0) + float(man.get("cpu_loop_s") or 0)) / 3600.0
    return out


def offline_cpu_h(feeder: str, offline_dir) -> dict:
    """{arm: CPU-h} summed over every offline state of the arm (tuning trials and the frozen state; meta cpu_s)."""
    out = {}
    for mp in sorted((pathlib.Path(offline_dir) / feeder).glob("*/*.json")):
        meta = json.loads(mp.read_text())
        if "arm" not in meta or "cpu_s" not in meta:
            continue
        out[meta["arm"]] = out.get(meta["arm"], 0.0) + float(meta["cpu_s"]) / 3600.0
    return out


def arms_table(tables: dict, *, m: dict, frozen_hp: dict, timing: dict | None, tuning_h: dict, offline_h: dict,
               arm_status: dict | None = None, dropped_rows=()) -> list:
    """One row per (feeder, cell, arm) of the run tables (docs/RUN_TABLES.md, Table 4). m: {feeder: DER count};
    frozen_hp: {feeder: {arm: hp}}; timing: run_timing.py timing.json (results['<feeder>/<cell>/<arm>'] with
    wall_tick_median_s / wall_tick_p99_s); tuning_h / offline_h: {feeder: {arm: CPU-h}} (tuning_cpu_h, offline_cpu_h).
    A value that is not available is left empty (None), never filled. arm_status ({feeder: {arm: text}},
    matrix.arm_status) and dropped_rows (the planned rows of those arms, which never run) add one row per (feeder,
    cell, arm id) with that `status` and only the tuning CPU-h it spent (analyse gaps item 1)."""
    seen = {}
    for r in tables["runs"]:
        seen.setdefault((r["feeder"], r["cell"], arm_id(r)), (r["arm"], r.get("label_latency")))
    wall = {}
    for key, v in ((timing or {}).get("results") or {}).items():
        f, _, a = key.split("/")
        wall[(f, a)] = (v.get("wall_tick_median_s"), v.get("wall_tick_p99_s"))
    rows = []
    for (f, cell, aid), (arm, lat) in sorted(seen.items()):
        b = budget_of(f, arm, (frozen_hp.get(f) or {}).get(arm), m[f], lat)
        w = wall.get((f, aid), wall.get((f, arm), (None, None)))
        d4 = tables.get("d4", {}).get((f, cell, aid), {})
        th_ = tuning_h.get(f) or {}
        tun = th_.get("B8" if arm == "B7" else arm)          # B7 and both B8 latencies use B8's tuning (A6 §1.4)
        if tun is None and arm in ("B_nc", "U1", "U2"):
            tun = 0.0                                        # references: never tuned by design
        rows.append(dict(feeder=f, cell=cell, arm=aid, **b, wall_median=w[0], wall_p99=w[1], tuning_cpu_h=tun,
                         offline_cpu_h=(offline_h.get(f) or {}).get(arm, 0.0 if arm not in OFFLINE_ARMS_ else None),
                         D4_projection_active=d4.get("D4_projection_active"), D4_delta_out=d4.get("D4_delta_out"),
                         D4_delta_out_max=d4.get("D4_delta_out_max"), D4_n=d4.get("D4_n"), status="OK"))
    done = set(seen)
    for r in dropped_rows:
        k = (r["feeder"], r["cell"], arm_id(r))
        if k in done:
            continue
        done.add(k)
        st = ((arm_status or {}).get(r["feeder"]) or {}).get(r["arm"])
        if st is None:
            raise ValueError(f"dropped row {k} has no arm status")
        rows.append(dict({c: None for c in ARM_COLS}, feeder=k[0], cell=k[1], arm=k[2], status=st,
                         tuning_cpu_h=(tuning_h.get(k[0]) or {}).get("B8" if r["arm"] == "B7" else r["arm"])))
    return rows


from .offline import OFFLINE_ARMS as OFFLINE_ARMS_  # noqa: E402


def write_arms(rows, out_dir) -> str:
    out = pathlib.Path(out_dir) / "arms.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ARM_COLS, extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow({k: _num(r.get(k)) for k in ARM_COLS})
    return str(out)


def read_arms(out_dir) -> list:
    import pandas as pd
    return pd.read_csv(pathlib.Path(out_dir) / "arms.csv", dtype={"arm": str, "cell": str, "feeder": str,
                                                                    "status": str}).to_dict("records")


METRIC_CELLS_OF = METRIC_CELLS


def extras_from_arms(rows) -> dict:
    """arms.csv rows -> A5's `extras` for Analysis.s_all_full: {metric: {metric cell: {arm: value}}}. Empty values
    are left out, so that A5 raises 'no value for [...]' on a metric that is not available."""
    out = {k: {} for k in EXTRA_METRICS}
    for r in rows:
        for k in EXTRA_METRICS:
            v = r.get(k)
            if v is None or (isinstance(v, float) and not np.isfinite(v)):
                continue
            for mc in METRIC_CELLS_OF[r["cell"]]:
                out[k].setdefault(mc, {})[r["arm"]] = float(v)
    return out
