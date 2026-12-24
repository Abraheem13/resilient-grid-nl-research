"""Checkpoint costing (D-025; A1 §A6.3): C, workers, wall time, escalations and the ladder step, from TIMING ONLY.

C = core (evaluation cells + safety pair) + tuning (TP-1/TP-2, 64-trial parity), counted from `runner/matrix.py`.
Per-arm CPU-s per simulated day: the checkpoint's measured medians (scripts/run_timing.py `timing.json`) wherever an
arm/feeder was timed, otherwise the container priors in `matrix.PRIOR_COST` (central) or the conservative learner
model (budget_v4: max(B2, B6) + 0.30 s/day, + D4). Every figure is labelled with its source.

Wall time: wall(C) = C / workers + the longest single run (ideal packing at run level; the runner resumes at run
level, so C may be split into sessions). Parallel slow-down (memory bandwidth) is not modelled; the checkpoint
measures CPU time, not contention (reading RL-19).
Workers: min(cores - reserve_cores, floor((RAM - reserve_gb) / (peak RSS per worker x headroom))) (D-025 §1.3).
"""
from __future__ import annotations

import math

from ..data import schedules
from . import matrix

CONSERVATIVE_LEARNER = {"case33bw": 1.013, "mvrural_x2": 1.087}    # budget_v4 max(B2, B6) + 0.30, + measured D4
CONSERVATIVE_OFFLINE = {"case33bw": {"N1": 110.1, "N2": 36.8, "N3": 130.4},   # A6 §3.1: max(C2 = 10, C2 = 15)
                        "mvrural_x2": {"N1": 133.2, "N2": 44.5, "N3": 100.7}}
PRIOR_PROJ = {"case33bw": 0.274, "mvrural_x2": 0.265}            # B2 projection part (s/day), safety pair runs unprojected
LEARNERS = ("B9", "B10", "N0", "N1", "N2", "N3")
TIMING_CELL = {"case33bw": "33-ii", "mvrural_x2": "MV-mix"}

LADDER = (  # D-025 §2; step 0 (exact speed-ups) only if adopted and ratified before the checkpoint (not adopted)
    (1, "U2 every 15 ticks on MV-mix (already applied)", dict(n_seeds=10, mv_months=12)),
    (2, "MV-mix shortened to 6 months", dict(n_seeds=10, mv_months=6)),
    (3, "seeds 10 -> 8 in every core cell", dict(n_seeds=8, mv_months=6)),
    (4, "seeds 8 -> 5 in every core cell", dict(n_seeds=5, mv_months=6)),
)


def tables(model: str = "central", timing: dict | None = None) -> tuple[dict, dict]:
    """(cost table in matrix.PRIOR_COST form + per-arm 'proj', source labels)."""
    if model not in ("central", "conservative"):
        raise ValueError(model)
    tab, src = {}, {}
    for f, c in matrix.PRIOR_COST.items():
        day = dict(c["day"]); off = dict(c["offline"])
        if model == "conservative":
            day.update({a: CONSERVATIVE_LEARNER[f] for a in LEARNERS}); off.update(CONSERVATIVE_OFFLINE[f])
        tab[f] = dict(day=day, setup=c["setup"], offline=off, proj={a: PRIOR_PROJ[f] for a in day})
        src[f] = {a: "prior" for a in day}
    for key, r in (timing or {}).get("results", {}).items():
        f, _, arm = key.split("/")
        tab[f]["day"][arm] = float(r["median"]); src[f][arm] = "measured"
        parts = r.get("parts_median_s_per_day") or {}
        if "proj" in parts:
            tab[f]["proj"][arm] = float(parts["proj"])
        if r.get("offline_init_cpu_s") is not None:
            tab[f]["offline"][arm] = float(r["offline_init_cpu_s"])
    return tab, src


def _run_s(r, tab) -> float:
    f, a = r["feeder"], r["arm"]
    c = tab[f]["day"][a] - (tab[f]["proj"][a] if r.get("projection") == "none" else 0.0)
    return c * int(r.get("days") or schedules.YEAR_DAYS) + tab[f]["setup"]


def cost(rows, tab) -> dict:
    """CPU-h of rows (loop + set-up, offline_init once per state) and the longest single run (h)."""
    tot = off = 0.0; longest = 0.0; states = set()
    for r in rows:
        s = _run_s(r, tab); tot += s; longest = max(longest, s)
        o = tab[r["feeder"]]["offline"]
        if r["arm"] in o:
            k = (r["feeder"], r["arm"], r.get("hp_key") or "frozen")
            if k not in states:
                off += o[r["arm"]]; states.add(k)
    return dict(cpu_h=(tot + off) / 3600.0, loop_setup_cpu_h=tot / 3600.0, offline_cpu_h=off / 3600.0,
                runs=len(rows), longest_run_h=longest / 3600.0)


SCREEN_S_PER_CANDIDATE = 33.0   # B1 droop screen, every dead-band pattern (prompt 2026-12-23_droop_screen.md; prior)


def screen_cost(candidates_per_feeder: dict | None = None) -> dict:
    """FR D-028 §4.2: the B1 screen is charged to C. Default: the parity count (64) per feeder; up to 4x if rejected."""
    n = candidates_per_feeder or {f: matrix.n_trials("B1") for f in matrix.TUNED if "B1" in matrix.TUNED[f]}
    h = SCREEN_S_PER_CANDIDATE * sum(n.values()) / 3600.0
    return dict(cpu_h=h, loop_setup_cpu_h=h, offline_cpu_h=0.0, runs=0, longest_run_h=0.0)


def b1_1547_cost(tab, n_seeds: int = 10, mv_months: int = 12) -> dict:
    """FR B24/B25 §8.11: B1-1547 rows, costed as if triggered on every feeder that tunes B1 (worst case; the rows
    exist only if B1's winner is outside the ranges)."""
    trig = {f: dict(arms=dict(B1=dict(selection=dict(hp={}), winner_inside_1547=False, selection_1547=dict(hp={}))))
            for f in matrix.TUNED if "B1" in matrix.TUNED[f]}
    return cost(matrix.b1_1547_rows(trig, n_seeds, mv_months), tab)


def C(tab, n_seeds: int = 10, mv_months: int = 12) -> dict:
    """C = core + safety pair + tuning + screen + B1-1547 (charged to C, FR §8.11). cpu_h_without_b1_1547 is the C
    that applies if B1-1547 must go outside the cap (ladder)."""
    mv_days = schedules.YEAR_DAYS if mv_months == 12 else matrix.MV_6M_DAYS
    core = matrix.core(n_seeds, mv_days)
    tun = [r for f in matrix.TUNED for r in matrix.tuning(f)]
    parts = {"evaluation": cost([r for r in core if r["cell_role"] == "core"], tab),
             "safety_pair": cost([r for r in core if r["cell_role"] == "safety_pair"], tab),
             "tuning": cost(tun, tab),
             "screen": screen_cost(),
             "b1_1547": b1_1547_cost(tab, n_seeds, mv_months)}
    esc = {c: cost(matrix.escalation(c, dict(seeds=n_seeds, mv_months=mv_months)), tab) for c in matrix.ESCALATION_ORDER}
    return dict(cpu_h=sum(p["cpu_h"] for p in parts.values()), parts=parts,
                cpu_h_without_b1_1547=sum(p["cpu_h"] for k, p in parts.items() if k != "b1_1547"),
                longest_run_h_without_b1_1547=max(p["longest_run_h"] for k, p in parts.items() if k != "b1_1547"),
                longest_run_h=max(p["longest_run_h"] for p in parts.values()),
                escalations={c: e["cpu_h"] for c, e in esc.items()},
                escalations_cpu_h=sum(e["cpu_h"] for e in esc.values()))


def workers(peak_rss_mb: float, ram_gb: float, cores: int, *, reserve_gb: float = 4.0, reserve_cores: int = 1,
            headroom: float = 1.25) -> dict:
    by_ram = int(math.floor((ram_gb - reserve_gb) * 1024.0 / (peak_rss_mb * headroom)))
    by_cores = cores - reserve_cores
    return dict(workers=max(1, min(by_ram, by_cores)), by_ram=by_ram, by_cores=by_cores, peak_rss_mb=peak_rss_mb,
                headroom=headroom, ram_gb=ram_gb, reserve_gb=reserve_gb, cores=cores, reserve_cores=reserve_cores,
                limited_by="RAM" if by_ram < by_cores else "cores")


def wall_h(cpu_h: float, n_workers: int, longest_run_h: float) -> float:
    return cpu_h / n_workers + longest_run_h


def ladder(tab, n_workers: int, cap: float = matrix.CAP_CPU_H, wall_cap: float = matrix.WALL_CAP_H) -> dict:
    """D-025 §2: first step with C <= cap AND wall(C) <= wall_cap; otherwise step 5 (KR-6 redirect)."""
    steps = []
    for k, label, kw in LADDER:
        c = C(tab, **kw)
        w = wall_h(c["cpu_h"], n_workers, c["longest_run_h"])          # B1-1547 is in the wall time either way
        if c["cpu_h"] <= cap:
            b15, c_cap = "in C", c["cpu_h"]
        else:                                                           # FR §8.11: outside the cap, runs last
            b15, c_cap = "outside the cap, runs last (KR-6)", c["cpu_h_without_b1_1547"]
        ok = c_cap <= cap and w <= wall_cap
        if not ok and b15 != "in C" and c_cap <= cap:                  # FR §8.9: the first item not run under KR-6
            w_wo = wall_h(c["cpu_h_without_b1_1547"], n_workers, c["longest_run_h_without_b1_1547"])
            if w_wo <= wall_cap:
                b15, w, ok = matrix.NOT_RUN_WALL, w_wo, True
        steps.append(dict(step=k, action=label, **kw, C_cpu_h=c_cap, C_with_b1_1547_cpu_h=c["cpu_h"], b1_1547=b15,
                          wall_h=w,
                          escalations_cpu_h=c["escalations_cpu_h"],
                          wall_with_all_escalations_h=wall_h(c["cpu_h"] + c["escalations_cpu_h"], n_workers, c["longest_run_h"]),
                          fits=ok))
        if ok:
            return dict(step=k, action=label, b1_1547=b15, steps=steps)
    return dict(step=5, action="KR-6 applies (redirect); no cap raise inside the ladder", steps=steps)


def checkpoint(timing: dict, *, peak_rss_mb: float, ram_gb: float, cores: int, kr6_wall_h: float | None = None,
               reserve_gb: float = 4.0, reserve_cores: int = 1, headroom: float = 1.25) -> dict:
    """The checkpoint record (timing fields only)."""
    wk = workers(peak_rss_mb, ram_gb, cores, reserve_gb=reserve_gb, reserve_cores=reserve_cores, headroom=headroom)
    out = dict(rule="D-025 (cap 250 CPU-h and <= 72 h; ladder §2; escalation §3)", cap_cpu_h=matrix.CAP_CPU_H,
               wall_cap_h=matrix.WALL_CAP_H, memory=dict(peak_rss_mb_per_worker=peak_rss_mb), workers=wk, models={})
    for model in ("central", "conservative"):
        tab, src = tables(model, timing)
        c = C(tab)
        lad = ladder(tab, wk["workers"])
        st = next(s for s in lad["steps"] if s["step"] == lad["step"]) if lad["step"] != 5 else lad["steps"][-1]
        rec = dict(C_cpu_h=c["cpu_h"], parts={k: v["cpu_h"] for k, v in c["parts"].items()},
                   wall_h=wall_h(c["cpu_h"], wk["workers"], c["longest_run_h"]),
                   escalations_cpu_h=c["escalations"], all_escalations_cpu_h=c["escalations_cpu_h"],
                   wall_with_all_escalations_h=wall_h(c["cpu_h"] + c["escalations_cpu_h"], wk["workers"], c["longest_run_h"]),
                   ladder=lad, sources=src,
                   learning_arms_timed=sorted({a for f in src for a in LEARNERS if src[f][a] == "measured"}))
        if kr6_wall_h is not None:
            esc = {k: v for k, v in C(tab, n_seeds=st["n_seeds"], mv_months=st["mv_months"])["escalations"].items()}
            rec["escalation_plan_worst_case"] = matrix.escalation_plan(
                list(matrix.ESCALATION_ORDER), esc, kr6_wall_h - st["wall_h"], wk["workers"])
        out["models"][model] = rec
    return out
