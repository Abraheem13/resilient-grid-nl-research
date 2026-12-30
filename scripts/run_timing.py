"""7-day timing checkpoint (A1 §A6.3 ladder step 1, §A17 item 3; D-019 C3; D-021 revert rule). Prints TIMING ONLY.

Every arm: 1 seed x 7 d on the timing draw 2000, `--repeats` runs (default 3), median reported with the maximum, on
33-ii (case33bw) and MV-mix (MV-rural x2). Numerical-health counters (projection calls, cap hits, non-converged,
restarts) are printed; no cost, voltage, violation or box-change field exists before the freeze.

D-021 revert rule (automatic, not a manual step): pass 1 times every arm with wolfe3. If ANY wolfe3 run of ANY arm logs
a cap hit (first-pass cap hit or A5's non-converged count), every arm is re-timed with wolfe2 v2 and the decision file
says "wolfe2"; otherwise it says "wolfe3". `runner/matrix.py` reads that file, so production runs use the decision.

Offline arms (B4, B9, B10, N0-N3; D-020 item 7): one B0 recording per feeder on the timing draw, then the arm's
offline_init is timed (timing-only state, refused on any other draw) before its run. Learning arms (PHASE4_BRIEF list)
are timed only with --include-learning (not run in wave 2: the orchestrator asks first).

    python scripts/run_timing.py --out <dir> [--arms ...] [--repeats 3] [--days 7] [--hp-json hp.json]
           [--include-learning] [--ram-gb 32] [--cores N] [--kr6-wall-h H]

Default arms: every arm of set F except the learning arms (added by --include-learning). After timing it writes
timing.json, projection_decision.json and checkpoint.json (D-025, `runner/costing.py`): C central / conservative
(measured arms replace the priors; sources listed), peak RSS per worker, the worker count RAM and cores allow,
wall(C) and wall(C + all escalations), the D-025 ladder step, and, with --kr6-wall-h, the escalation plan.
"""
import argparse
import json
import pathlib
import statistics
import time

LABEL = {"B7": 0, "B8": 30}


def _hp(arm, cell, hps, feeder):
    from cvvbench.protocol import budget
    hp = budget.with_sizes(arm, feeder, hps.get(arm, {}))  # I-103: timed at the feeder's declared sizes, as the runs
    if arm == "U2" and cell == "MV-mix":
        hp.setdefault("refresh", 15)                       # ladder step (ii), already applied (A1 §A6.2)
    return hp


def _peak_rss_mb() -> float:
    """Peak resident memory of this process so far (MB). The timing process holds both feeders' worlds and libraries,
    as a production worker does, so its peak is the memory per worker. Linux and Windows (_env.peak_rss_mb)."""
    from cvvbench import _env
    return _env.peak_rss_mb()


def _ram_gb() -> float:
    from cvvbench import _env
    return _env.ram_total_mb() / 1024.0


def _loadavg() -> float:
    """1-minute load average; NaN where the platform has none (Windows: reported as not available)."""
    from cvvbench import _env
    v = _env.loadavg_1min()
    return float("nan") if v is None else v


def time_all(arms, method, a, hps, out):
    from cvvbench.data import seeds
    from cvvbench.runner import offline, run_one, world
    from cvvbench.runner.run_one import RunSpec, run
    res, health = {}, {}
    recs = {}
    for f, c in (("case33bw", "33-ii"), ("mvrural_x2", "MV-mix")):
        for arm in arms:
            hp = _hp(arm, c, hps, f)
            kw = dict(projection=method, label_latency=LABEL.get(arm))
            cls = run_one.estimator_class(arm)
            off_cpu = None
            if getattr(cls, "uses_fiv", False):            # I-070: every F_IV arm starts at the timing recording's Gamma_0
                if f not in recs:
                    recs[f] = out / f"rec_{f}"
                    offline.record(f, seeds.TIMING_DRAW, recs[f])
                kw["gamma0"] = str(offline.gamma0_path(recs[f]))
            if offline.has_offline_phase(cls):
                if f not in recs:                          # D-022 rule on the timing draw: 36 REC days, timing only
                    recs[f] = out / f"rec_{f}"
                    offline.record(f, seeds.TIMING_DRAW, recs[f])
                W = world.get(f); lib, _, _ = world.library(f)
                from cvvbench.estimators import base
                ctx = base.Context(feeder=f, m=len(W.F.der_buses), X0=W.X0, R0=W.R0, vertices=W.V, bank=lib, S=W.F.S,
                                   v_ref=W.F.v_ref, a_d=0.1, sigma_n=2e-3)
                t0 = time.process_time()
                offline.make_offline_state(cls, ctx, hp, recs[f], out / f"off_{f}_{arm}_{method}", feeder=f, arm=arm,
                                           timing_only=True)
                off_cpu = time.process_time() - t0
                kw["offline_state"] = str(out / f"off_{f}_{arm}_{method}")
            xs, hl, parts, load, ticks = [], [], [], [], []
            for _ in range(a.repeats):
                load.append(_loadavg())
                run_one._tick_wall = ticks                # prompt 2026-12-24 item 6: wall time per tick, timing draw only
                try:
                    r = run(RunSpec(f, c, seeds.TIMING_DRAW, 0, arm, days=a.days, hp=hp, **kw))
                finally:
                    run_one._tick_wall = None
                xs.append(r["cpu_loop_s_per_day"]); hl.append(r["projection"] or {})
                parts.append({k: v / max(r["days"], 1) for k, v in r["cpu_parts_s"].items()})
                load.append(_loadavg())
            key = f"{f}/{c}/{arm}"
            res[key] = dict(peak_rss_mb=_peak_rss_mb(),
                            median=statistics.median(xs), min=min(xs), max=max(xs), runs=xs, method=method,
                            offline_init_cpu_s=off_cpu, setup_cpu_s=r["cpu_setup_s"],
                            parts_median_s_per_day={k: statistics.median(p_.get(k, 0.0) for p_ in parts) for k in set().union(*parts)},
                            loadavg_1min=load, **tick_wall_stats(ticks))
            health[key] = {k: sum(int(h.get(k, 0)) for h in hl) for k in ("calls", "cap_hits", "nonconverged", "kkt_restarts")}
            print(f"[{method}] {f:10s} {c:7s} {arm:4s} median {statistics.median(xs):.3f}  max {max(xs):.3f} CPU-s/day"
                  f"  cap_hits {health[key]['cap_hits']}  nonconv {health[key]['nonconverged']}"
                  + (f"  offline_init {off_cpu:.1f} CPU-s" if off_cpu is not None else ""), flush=True)
    return res, health


def tick_wall_stats(ticks) -> dict:
    """Median and p99 wall time per tick (s) over every tick of every repeat (single thread, draw 2000)."""
    import numpy as np
    x = np.asarray(ticks, float)
    if x.size == 0:
        return dict(wall_tick_median_s=None, wall_tick_p99_s=None, wall_tick_n=0)
    return dict(wall_tick_median_s=float(np.median(x)), wall_tick_p99_s=float(np.percentile(x, 99)), wall_tick_n=int(x.size))


def decide(health_w3: dict) -> tuple[str, list]:
    """D-021: any wolfe3 cap hit in any arm -> wolfe2 for every arm."""
    hits = [k for k, h in health_w3.items() if h.get("cap_hits", 0) or h.get("nonconverged", 0)]
    return ("wolfe2" if hits else "wolfe3"), hits


if __name__ == "__main__":
    import cvvbench  # noqa: F401  -- pins first
    from cvvbench.runner import manifest

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--arms", nargs="+", default=None)
    ap.add_argument("--ram-gb", type=float, default=None, help="RAM for workers (default: MemTotal)")
    ap.add_argument("--cores", type=int, default=None, help="cores for workers (default: os.cpu_count())")
    ap.add_argument("--reserve-gb", type=float, default=4.0); ap.add_argument("--reserve-cores", type=int, default=1)
    ap.add_argument("--headroom", type=float, default=1.25, help="factor on the peak RSS per worker")
    ap.add_argument("--kr6-wall-h", type=float, default=None,
                    help="workstation hours available before the KR-6 date (core + escalations); enables the escalation plan")
    ap.add_argument("--repeats", type=int, default=3); ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--hp-json", default=None); ap.add_argument("--include-learning", action="store_true")
    a = ap.parse_args()
    from cvvbench.data import seeds as _seeds
    if a.arms is None:                                     # default: every arm of set F; learners only with the flag
        a.arms = [x for x in _seeds.ARMS if a.include_learning or x not in manifest.LEARNING_ARMS]
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    learn = [x for x in a.arms if x in manifest.LEARNING_ARMS]
    if learn and not a.include_learning:
        raise SystemExit(f"learning arms {learn} are timed only with --include-learning (timing draw, timing output only)")
    hps = json.loads(pathlib.Path(a.hp_json).read_text(encoding="utf-8")) if a.hp_json else {}
    from cvvbench import _env as _e
    _e.keep_awake()                                        # Windows: no sleep during the timing (own request)
    res3, h3 = time_all(a.arms, "wolfe3", a, hps, out)
    method, hits = decide(h3)
    res, h = (res3, h3)
    if method == "wolfe2":
        print(f"D-021 revert: wolfe3 cap hits in {hits}; re-timing every arm with wolfe2 v2", flush=True)
        res, h = time_all(a.arms, "wolfe2", a, hps, out)
    (out / "timing.json").write_text(json.dumps(dict(results=res, health=h, wolfe3_pass=dict(results=res3, health=h3)), indent=1), encoding="utf-8", newline="\n")
    (out / "projection_decision.json").write_text(json.dumps(dict(method=method, rule="D-021", wolfe3_hits=hits,
                                                                  arms=a.arms, days=a.days, repeats=a.repeats), indent=1), encoding="utf-8", newline="\n")
    print(f"projection decision: {method}")
    # D-025 checkpoint record: C, memory, workers, wall time, escalations, ladder step (timing fields only)
    import os
    from cvvbench.runner import costing
    ck = costing.checkpoint(dict(results=res), peak_rss_mb=max(r["peak_rss_mb"] for r in res.values()),
                            ram_gb=a.ram_gb or _ram_gb(), cores=a.cores or os.cpu_count(), kr6_wall_h=a.kr6_wall_h,
                            reserve_gb=a.reserve_gb, reserve_cores=a.reserve_cores, headroom=a.headroom)
    ck.update(projection=method, arms_timed=a.arms, days=a.days, repeats=a.repeats,
              learning_arms_included=bool(set(a.arms) & manifest.LEARNING_ARMS))
    (out / "checkpoint.json").write_text(json.dumps(ck, indent=1, default=str), encoding="utf-8", newline="\n")
    w = ck["workers"]
    print(f"workers {w['workers']} (RAM allows {w['by_ram']}, cores allow {w['by_cores']}; peak RSS {w['peak_rss_mb']:.0f} MB)")
    for m, r in ck["models"].items():
        print(f"[{m}] C = {r['C_cpu_h']:.1f} CPU-h, wall {r['wall_h']:.1f} h; with all escalations "
              f"{r['C_cpu_h'] + r['all_escalations_cpu_h']:.1f} CPU-h, wall {r['wall_with_all_escalations_h']:.1f} h; "
              f"ladder step {r['ladder']['step']} ({r['ladder']['action']})")
