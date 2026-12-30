"""Tuning driver (A6_tuning_schedules.md §1, D-019 item 5, D-020 6, D-022; A10 B-1/F-5, A7 F-1). Owner A8.

Steps, per feeder (TP-1 = case33bw, TP-2 = mvrural_x2), per tuned arm (matrix.TUNED):
  1. trial i = Sobol point i of seeds.sobol_points(feeder, arm, d, T) (frozen ROOT, key (F, TP-n, 0, 300 + arm));
     `hp_from_unit(arm, u)` maps it to hyper-parameters by the ranges of configs/methods/arms.yaml (A6, generated
     from the code), dimensions in the file's order. B1 uses control.droop.hp_from_unit (its w_s and absolute V_c rules, v_ref of the feeder).
  2. the trial runs on the tuning draws 1000-1002 (seed 0, 30 days), with its own offline state (offline arms,
     re-initialised per trial from the REC recording, `prepare_offline`) and the REC Gamma_0 (F_IV arms);
     the references B_nc and U1 run once per draw.
  3. J_tune (§1.4): per draw k, the mean per-window excess of each family (ii: switch windows, iii: event
     windows, i: one window per day = the day's ticks outside every switch / event interval [t, max(end, t + W))),
     equal family weight, plus w_v * VM_k / 30; mean over the 3 draws. A KR-5 event (CERT_BREACH),
     ESTIMATOR_FAIL, or (after its one retry) SOLVER_FAIL / CRASH in any draw gives +inf; the trial counts and is
     not replaced; >= 10 % such trials flag "tuning failures: k". n_osc > 0 in any draw (FR D-028 §9.10 item 1,
     every arm, B1 and B0 included) also gives +inf; such trials are counted apart (n_infeasible_osc, per trial
     n_osc) and are not in the failure flag. A failed reference (B_nc, U1) stops the feeder's
     tuning (TuningStopped). Family (i) uses metrics.background_mask, the MV-mix background mask (D-028 §5.5).
  1b. arms with an admissibility screen (B1: droop stability screen, every dead-band pattern) skip rejected
     candidates and take the next Sobol point until T admissible trials, at most 4 T drawn (FR D-028 §4.3); the
     screen log is recorded; B1-1547 is selected from the same trials and recorded beside the winner.
  4. winner = lowest J_tune, ties to the lowest trial index; 'not converged' if the index >= 3T/4; if every trial
     is infeasible the arm reads 'no_feasible_configuration' (thresholds.yaml tuning.all_trials_infeasible).
  5. B7 (L = 0) and B8 (L = inf) reuse B8's L = 30 winner (matrix.REUSES_B8).
Resumable: runs go through pool.run_matrix (a finished run is skipped); `select` only reads run folders, and the
record is written atomically. Nothing here runs before the freeze: run_one and seeds.root refuse tuning draws.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import yaml

from ..data import schedules, seeds
from ..protocol import metrics as M
from . import checkpoint, loader, matrix, offline

W_V = 1.0                     # % J_nc per violation-minute, tuning only (A6 §1.4, ratified)
INFEASIBLE = ("CERT_BREACH", "ESTIMATOR_FAIL")   # KR-5 event or estimator failure -> J_tune = +inf
RUN_FAILURES = ("SOLVER_FAIL",)                  # + "CRASH:<type>": after the one retry, infeasible (D-028 §5.4)
FAILURE_FLAG_FRAC = 0.10                         # >= 10 % failed trials -> "tuning failures: k" (D-028 §5.4)
OSC_INFEASIBLE = "SUSTAINED_OSC"                 # FR D-028 §9.10 item 1: n_osc > 0 in any draw -> +inf, every arm


class TuningStopped(RuntimeError):
    """A reference arm (B_nc or U1) failed: the tuning of every arm normalised against it stops (D-028 §5.4)."""


def _trial_failure(st: str, man) -> str | None:
    """'infeasible' code for a final failed trial run, or None if st is OK; anything else (missing, stale,
    incomplete, a failure not yet retried) is an error: the run must be (re-)run, never scored."""
    if st == "OK":
        return None
    if st in INFEASIBLE or st in RUN_FAILURES or st.startswith("CRASH:"):
        if st in INFEASIBLE or (man or {}).get("final"):
            return st
        raise loader.IncompleteRunsError(f"{st} before its retry: run it again (pool.run_with_retry)")
    raise loader.IncompleteRunsError(st)
RECORD_VERSION = "cvvbench-tuning-v2"


# ------------------------------------------------------------------------------------------ 1. Sobol point -> hp
def _arm_decl(arm: str) -> dict:
    return matrix.arms_decl()[arm]          # cached: arms.yaml is read once per process


def _map_dim(spec, u: float):
    if spec[0] == "choice":
        opts = list(spec[1]); return opts[min(int(u * len(opts)), len(opts) - 1)]
    if spec[0] in ("zero_or_log", "inf_or_log"):
        kind, lo, hi = spec
        if u < 0.25:
            return 0.0 if kind == "zero_or_log" else math.inf
        return math.exp(math.log(lo) + (u - 0.25) / 0.75 * (math.log(hi) - math.log(lo)))
    lo, hi, scale = spec
    if scale == "log":
        return math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo)))
    if scale == "lin":
        return lo + u * (hi - lo)
    raise ValueError(f"unknown sampling {spec!r}")


def hp_from_unit(arm: str, u, feeder: str | None = None) -> dict:
    """One point u in [0, 1)^d -> the arm's hp, by configs/methods/arms.yaml `sampling` (order of `ranges`)."""
    u = np.asarray(u, float); dec = _arm_decl(arm); rng = dec["ranges"]
    if u.shape != (len(rng),) or len(rng) != int(dec["tuned_dims"]):
        raise ValueError(f"{arm}: point of dimension {u.shape} for {len(rng)} ranges / {dec['tuned_dims']} dims")
    if np.any(u < 0) or np.any(u >= 1):
        raise ValueError("Sobol point outside [0, 1)")
    if arm == "B1":
        from ..control import droop
        if feeder is None:
            raise ValueError("B1 needs the feeder: its curve-centre band is absolute (droop.hp_from_unit v_ref)")
        return droop.hp_from_unit(u, v_ref=M.v_ref_for(feeder))
    return {k: _map_dim(v, float(x)) for (k, v), x in zip(rng.items(), u)}


def trial_hps(feeder: str, arm: str) -> dict:
    """{'trial<i>': hp} for the first T Sobol points of the arm, before any screen (needs the frozen ROOT)."""
    T = matrix.n_trials(arm); d = int(_arm_decl(arm)["tuned_dims"])
    pts = seeds.sobol_points(feeder, arm, d, T)
    return {f"trial{i}": hp_from_unit(arm, pts[i], feeder) for i in range(T)}


# ------------------------------------------------------------------------------------------ 1b. stability screens
# FR D-028 §4.3 (FR_ruling_B24_B25.md §4): ONE path for every arm with an admissibility screen. Candidates are taken
# in Sobol order; a rejected candidate is skipped (logged) and the next point is taken, until the arm has its parity
# count T of admissible trials, drawing at most SCREEN_CAP x T points (seeds.sobol_points(extend=4); the first T points
# are unchanged). If the cap is reached the arm runs with fewer trials and the shortfall is recorded. Trial i is the
# i-th ADMISSIBLE point; its Sobol index is recorded.
SCREEN_CAP = 4


def screen_b1(feeder: str, hp: dict) -> dict:
    """D-026 / D-028 §4.1-4.2 screen of one B1 candidate: droop.admissible_adaptive (the old screen when T_v = inf)
    over the feeder's vertex set W.V at the largest Q limit 0.44 S (qmax_static), EVERY dead-band pattern."""
    from ..control import droop
    from . import world
    W = world.get(feeder)
    P = droop.DroopParams(**hp, v_ref=W.F.v_ref)
    ok, c = droop.admissible_adaptive(np.asarray(W.V), W.F.qmax_static(), P, patterns=True)
    return dict(ok=bool(ok), c=None if c is None else float(c))


SCREENS = {"B1": screen_b1}


def screened_trials(feeder: str, arm: str, *, cache_path=None, read_only: bool = False) -> dict:
    """dict(trials={'trial<i>': hp}, sobol_index={'trial<i>': j}, log=[{sobol_index, ok, c}], n_drawn, shortfall).
    Arms without a screen: the first T points. Screen results are cached by (index, hp hash) in cache_path (JSON)."""
    T = matrix.n_trials(arm); d = int(_arm_decl(arm)["tuned_dims"])
    if arm not in SCREENS:
        hp = trial_hps(feeder, arm)
        return dict(trials=hp, sobol_index={k: i for i, k in enumerate(hp)}, log=[], n_drawn=T, n_rejected=0, shortfall=0)
    cp = pathlib.Path(cache_path) if cache_path else None
    cache = json.loads(cp.read_text()) if cp is not None and cp.exists() else {}
    pts = seeds.sobol_points(feeder, arm, d, T, extend=SCREEN_CAP)
    trials, idx, log = {}, {}, []
    j = 0
    while len(trials) < T and j < SCREEN_CAP * T:
        hp = hp_from_unit(arm, pts[j], feeder); key = f"{j}:{offline.hp_sha(hp)}"
        if key not in cache:
            cache[key] = SCREENS[arm](feeder, hp)
        r = cache[key]; log.append(dict(sobol_index=j, ok=r["ok"], c=r["c"]))
        if r["ok"]:
            k = f"trial{len(trials)}"; trials[k] = hp; idx[k] = j
        j += 1
    if cp is not None and not read_only:                       # read_only: the analysis never writes into the results
        cp.parent.mkdir(parents=True, exist_ok=True); checkpoint.write_json_atomic(cp, cache)
    return dict(trials=trials, sobol_index=idx, log=log, n_drawn=j, n_rejected=sum(not x["ok"] for x in log),
                shortfall=T - len(trials))


def tuned_arms(feeder: str, extra_arms=()) -> tuple:
    """Arms tuned on the feeder's TP draws: matrix.TUNED, plus `extra_arms` (MV-mix escalation: matrix.MV_UNTUNED
    without B7, rows with cell_role 'escalation_tuning')."""
    return tuple(matrix.TUNED[feeder]) + tuple(a for a in extra_arms if a not in matrix.TUNED[feeder])


def _rows(feeder: str, extra_arms=()) -> list:
    rows = matrix.tuning(feeder)
    for a in tuned_arms(feeder, extra_arms)[len(matrix.TUNED[feeder]):]:
        rows += [matrix._tp_row(feeder, d, a, 30, f"trial{i}", "escalation_tuning")
                 for d in schedules.TP_DRAWS for i in range(matrix.n_trials(a))]
    return rows


def tuning_plan(feeder: str, *, cache_dir=None, extra_arms=(), read_only: bool = False) -> dict:
    """hp_table for matrix.to_runspec on the tuning rows, plus the screen record per arm."""
    tab, scr = {}, {}
    for a in tuned_arms(feeder, extra_arms):
        st = screened_trials(feeder, a, cache_path=None if cache_dir is None else
                             pathlib.Path(cache_dir) / feeder / f"screen_{a}.json", read_only=read_only)
        tab[a] = st.pop("trials"); scr[a] = st
    tab.update({a: {} for a in matrix.REFS + matrix.untuned_scored(feeder)})
    return dict(hp_table={feeder: tab}, screen=scr)


def hp_table_tuning(feeder: str, **kw) -> dict:
    return tuning_plan(feeder, **kw)["hp_table"]


def runnable_rows(feeder: str, plan: dict, extra_arms=()) -> list:
    """Tuning rows that have an admissible trial (a shortfall after the 4 T cap leaves trailing rows unrun)."""
    tab = plan["hp_table"][feeder]
    return [r for r in _rows(feeder, extra_arms) if not r["hp_key"] or r["hp_key"] in tab[r["arm"]]]


# B1-1547 (FR_ruling_B24_B25.md §2.3, D-028): descriptive secondary row, chosen among B1's admissible trials on the
# tuning draws, inside the transcribed IEEE 1547-2018 Category B ranges. The other transcribed ranges hold for every
# candidate (V_c absolute 0.95-1.05 by construction, D-028 §4.3), so only these two bounds filter.
B1_1547 = dict(w_s_min=0.02, gamma_r_min=0.785)


def in_1547(hp: dict) -> bool:
    tol = 1e-12                                 # bounds are inclusive; d_s - d_db is a float difference
    return (hp["d_s"] - hp["d_db"]) >= B1_1547["w_s_min"] - tol and hp["gamma_r"] >= B1_1547["gamma_r_min"] - tol


def select_1547(trials: list, hps: dict) -> dict:
    """Lowest J_tune among the compliant admissible trials, ties to the lowest index; none -> 'no compliant trial'."""
    js = [t["J_tune"] if in_1547(hps[f"trial{t['trial']}"]) else math.inf for t in trials]
    comp = sum(in_1547(hps[f"trial{t['trial']}"]) for t in trials)
    s = select(js)
    if comp == 0:
        s.update(status=f"no compliant trial among {len(trials)}", winner=None)
    s.update(n_compliant=comp, hp=hps[f"trial{s['winner']}"] if s["winner"] is not None else None)
    return s


# ------------------------------------------------------------------------------------------ 2. offline states
def prepare_offline(feeder: str, offline_dir, hp_tab: dict, arms=None) -> list:
    """Offline arms: one state per trial (<offline_dir>/<feeder>/<arm>/trial<i>) from the REC recording
    <offline_dir>/<feeder>/rec. Existing states with the same hp hash are kept (resumable). The hp is the run's
    (matrix.to_runspec): the table's entry with the feeder's declared sizes (budget.with_sizes, I-103)."""
    from ..estimators import base
    from ..protocol import budget as BU
    from . import run_one, world
    done = []
    rec = pathlib.Path(offline_dir) / feeder / "rec"
    W = world.get(feeder); lib, _, _ = world.library(feeder)
    ctx = base.Context(feeder=feeder, m=len(W.F.der_buses), X0=W.X0, R0=W.R0, vertices=W.V, bank=lib, S=W.F.S,
                       v_ref=W.F.v_ref, a_d=0.1, sigma_n=2e-3)
    for arm in (arms if arms is not None else matrix.TUNED[feeder]):
        if arm not in offline.OFFLINE_ARMS:
            continue
        cls = run_one.estimator_class(arm)
        for key, hp in hp_tab[feeder][arm].items():
            hp = BU.with_sizes(arm, feeder, hp)
            out = pathlib.Path(offline_dir) / feeder / arm / key
            meta = out.with_suffix(".json")
            if meta.exists() and json.loads(meta.read_text()).get("hp_sha256") == offline.hp_sha(hp):
                continue
            offline.make_offline_state(cls, ctx, hp, rec, out, feeder=feeder, arm=arm)
            done.append(str(out))
    return done


def run_trials(feeder: str, results_root, offline_dir, workers: int = 1, *, extra_arms=()) -> list:
    """Screen the candidates (B1; cached under results_root), build the offline states, then run every admissible
    tuning row of the feeder (resumable through pool)."""
    from . import pool
    plan = tuning_plan(feeder, cache_dir=results_root, extra_arms=extra_arms)
    tab = plan["hp_table"]
    prepare_offline(feeder, offline_dir, tab, tuned_arms(feeder, extra_arms))
    specs = [matrix.to_runspec(r, tab, offline_dir) for r in runnable_rows(feeder, plan, extra_arms)]
    return pool.run_matrix(specs, results_root, workers=workers)


# ------------------------------------------------------------------------------------------ 3. J_tune
def day_windows(entries, n_ticks: int, W: int = M.W_MIN) -> list:
    """Family (i): one tick mask per day = the day's ticks outside every entry's [t, max(end, t + W)); days with no
    such tick give no window."""
    keep = M.background_mask(entries, n_ticks, W)
    out = []
    for d in range(n_ticks // schedules.DAY):
        m = np.zeros(n_ticks, bool); m[d * schedules.DAY:(d + 1) * schedules.DAY] = keep[d * schedules.DAY:(d + 1) * schedules.DAY]
        if m.any():
            out.append(m)
    return out


def draw_terms(entries, c, c_orc, c_nc, vm_flag, W: int = M.W_MIN) -> dict:
    """Per-draw components of J_tune: m_ii, m_iii, m_i (% J_nc) and VM (violation-minutes over all minutes)."""
    n = len(c); c, c_orc, c_nc = (np.asarray(a, float) for a in (c, c_orc, c_nc))
    out = {}
    for fam, kind in (("ii", "switch"), ("iii", "event")):
        wins = M.windows_from_entries(entries, n, W, kind=kind, family=fam)
        out[f"m_{fam}"] = float(M.window_excess(c, c_orc, c_nc, wins).mean()) if wins else float("nan")
        out[f"n_{fam}"] = len(wins)
    dm = day_windows(entries, n, W)
    xi = [M.j_exc_run(c, c_orc, c_nc, m) for m in dm]
    out["m_i"] = float(np.mean(xi)) if xi else float("nan"); out["n_i"] = len(xi)
    out["VM"] = int(np.asarray(vm_flag, bool).sum())
    return out


def j_tune(terms: list, n_days: int = 30, w_v: float = W_V) -> float:
    """(1/3) sum_k [ (1/3)(m_ii + m_iii + m_i) + w_v VM_k / n_days ] over the 3 tuning draws."""
    if len(terms) != len(schedules.TP_DRAWS):
        raise ValueError(f"J_tune needs all {len(schedules.TP_DRAWS)} tuning draws, got {len(terms)}")
    vals = []
    for t in terms:
        fam = [t["m_ii"], t["m_iii"], t["m_i"]]
        if any(not np.isfinite(x) for x in fam):
            raise ValueError("a family has no window in a tuning draw (A6 §1.4 needs all three)")
        vals.append(sum(fam) / 3.0 + w_v * t["VM"] / n_days)
    return float(np.mean(vals))


def select(js: list) -> dict:
    """Winner over trial J_tune values (index = trial id): lowest, ties to the lowest index; flags."""
    T = len(js); a = np.asarray(js, float)
    if not np.isfinite(a).any():
        return dict(winner=None, status="no_feasible_configuration", not_converged=False, T=T)
    i = int(np.flatnonzero(a == a[np.isfinite(a)].min())[0])
    return dict(winner=i, status="OK", not_converged=bool(i >= 3 * T / 4), T=T, J_tune=float(a[i]))


def _cost(tr: dict, man: dict, feeder: str) -> np.ndarray:
    return loader.trace_cost(tr, man, feeder)          # compact trace: the stored per-tick cost (O-19d)


SCORE_KEYS = ("m_i", "m_ii", "m_iii", "VM")      # per-arm scores for the comparator ranking (A5; prompt 2026-12-24)


def _score(sel: dict, per: list) -> dict:
    """The winner's family means and VM over the 3 tuning draws (A5 ranks on m_ii / m_iii / m_i / their mean)."""
    if sel["winner"] is None:
        return dict(status=sel["status"], J_tune=math.inf, **{k: None for k in SCORE_KEYS})
    dr = next(t for t in per if t["trial"] == sel["winner"])["draws"]
    return dict(status="OK", J_tune=sel["J_tune"], **{k: float(np.mean([t[k] for t in dr])) for k in SCORE_KEYS})


def _score_trial(results_root, offline_dir, tab, by, refs, feeder, a, key, n_days):
    """(J_tune, infeasible code or None, per-draw terms, n_osc summed over the draws read). A run failure
    (_trial_failure) or n_osc > 0 (OSC_INFEASIBLE; FR D-028 §9.10 item 1, B1 included) in a draw gives +inf; the
    remaining draws are not read. A manifest without n_osc (older code, synthetic tests) reads as no event."""
    terms, bad, n_osc = [], None, 0
    for d in schedules.TP_DRAWS:
        spec = matrix.to_runspec(by[(d, a, key)], tab, offline_dir)
        st, man, tr = loader.read_run(results_root, spec)
        try:
            bad = _trial_failure(st, man)
        except loader.IncompleteRunsError as e:
            raise loader.IncompleteRunsError(f"{a} {key or 'run'} draw {d}: {e}") from None
        if bad:
            break                                               # infeasible, counted, not replaced (D-028 §5.4)
        if (man or {}).get("n_osc"):
            n_osc += int(man["n_osc"]); bad = OSC_INFEASIBLE
            break
        sched, rr = refs[d]
        terms.append(draw_terms(sched.entries, _cost(tr, man, feeder), rr["U1"], rr["B_nc"], tr["vm_flag"]))
    return (math.inf if bad else j_tune(terms, n_days)), bad, terms, n_osc


def evaluate(feeder: str, results_root, offline_dir, *, n_days: int = 30, extra_arms=(), read_only: bool = False) -> dict:
    """Read the tuning run folders; every trial's J_tune, the winners, the B7/B8 reuse, and `scores` (per arm:
    status, J_tune and the winner's m_i, m_ii, m_iii, VM averaged over the 3 draws) for every tuned arm and every
    untuned arm of a comparator set (B0). Format: docs/RUN_TABLES.md, "Tuning record"."""
    plan = tuning_plan(feeder, cache_dir=results_root, extra_arms=extra_arms, read_only=read_only)
    tab = plan["hp_table"]
    by = {}
    for r in _rows(feeder, extra_arms):
        by.setdefault((r["draw"], r["arm"], r["hp_key"]), r)
    refs, arms = {}, {}
    for d in schedules.TP_DRAWS:
        sched = loader.schedule_of(matrix.to_runspec(by[(d, "U1", "")], tab, offline_dir))
        rr = {}
        for a in matrix.REFS:
            st, man, tr = loader.read_run(results_root, matrix.to_runspec(by[(d, a, "")], tab, offline_dir))
            if st != "OK":
                exc = TuningStopped if (st in RUN_FAILURES or st in INFEASIBLE or st.startswith("CRASH:")) \
                    else loader.IncompleteRunsError
                raise exc(f"tuning reference {a} on draw {d}: {st} (D-028 §5.4: the tuning of {feeder} stops)")
            rr[a] = _cost(tr, man, feeder)
        refs[d] = (sched, rr)
    for a in tuned_arms(feeder, extra_arms):
        js, per = [], []
        for i in range(len(tab[feeder][a])):                         # admissible trials (screen, D-028 §4.3)
            J, bad, terms, n_osc = _score_trial(results_root, offline_dir, tab, by, refs, feeder, a, f"trial{i}", n_days)
            js.append(J); per.append(dict(trial=i, J_tune=J, infeasible=bad, draws=terms, n_osc=n_osc))
        sel = select(js)
        k_fail = sum(t["infeasible"] not in (None, OSC_INFEASIBLE) for t in per)     # run failures (D-028 §5.4)
        sel.update(n_infeasible=k_fail, n_infeasible_osc=sum(t["infeasible"] == OSC_INFEASIBLE for t in per),
                   infeasible_codes=sorted({t["infeasible"] for t in per if t["infeasible"] not in (None, OSC_INFEASIBLE)}),
                   flag=f"tuning failures: {k_fail}" if per and k_fail >= FAILURE_FLAG_FRAC * len(per) else None)
        sel["hp"] = tab[feeder][a][f"trial{sel['winner']}"] if sel["winner"] is not None else None
        arms[a] = dict(selection=sel, trials=per, screen=plan["screen"][a], tuned=True)
        if a == "B1":                                                   # FR B24/B25 §2.3: beside the winner
            arms[a]["selection_1547"] = select_1547(per, tab[feeder][a])
            arms[a]["winner_inside_1547"] = None if sel["hp"] is None else in_1547(sel["hp"])
    for a in matrix.untuned_scored(feeder):                              # B0: one run per draw, no trials
        J, bad, terms, n_osc = _score_trial(results_root, offline_dir, tab, by, refs, feeder, a, "", n_days)
        per = [dict(trial=0, J_tune=J, infeasible=bad, draws=terms, n_osc=n_osc)]
        osc_ = bad == OSC_INFEASIBLE
        sel = select([J]); sel.update(n_infeasible=int(bad is not None and not osc_), n_infeasible_osc=int(osc_),
                                      infeasible_codes=[bad] if bad and not osc_ else [],
                                      flag=None, hp={} if sel["winner"] is not None else None, not_converged=False)
        arms[a] = dict(selection=sel, trials=per, screen=None, tuned=False)
    for a, v in arms.items():
        sc = _score(v["selection"], v["trials"])
        v["selection"].update(sc)
        v["selection"]["terms"] = None if sc["m_i"] is None else {k: sc[k] for k in SCORE_KEYS}   # A5 reads this
        if not v["tuned"]:
            v["terms"] = v["selection"]["terms"]                                                 # B0 layout (A5)
    out = dict(version=RECORD_VERSION, feeder=feeder, w_v=W_V, arms=arms,
               scores={a: {k: v["selection"][k] for k in ("status", "J_tune") + SCORE_KEYS} for a, v in arms.items()})
    out["frozen_hp"] = frozen_hp(out)
    out["cpu_h"] = loader.tuning_cpu_h(feeder, results_root, offline_dir, extra_arms)   # Tab. S-ALL tuning CPU-h
    return out


def frozen_hp(record: dict) -> dict:
    """{arm: hp} for the evaluation rows: winners; B7 and B8 (both L) reuse B8's; untuned arms {}."""
    hp = {a: (v["selection"]["hp"] if v["selection"]["status"] == "OK" else None) for a, v in record["arms"].items()}
    if "B8" in hp:
        for a in matrix.REUSES_B8:
            hp[a] = hp["B8"]
    if matrix.b1_1547_status(record) == "rows":                         # FR B24/B25 §8.11: only outside the ranges
        hp[matrix.B1_1547_HP] = record["arms"]["B1"]["selection_1547"]["hp"]
    return hp


ESCALATION_KIND = "escalation_tuning"      # second record file: tuning_record/mvrural_x2_escalation.json


def mv_escalation_arms() -> tuple:
    """F's arms without TP-2 tuning, tuned only for an MV-mix escalation (B7 reuses B8's winner)."""
    return tuple(a for a in matrix.MV_UNTUNED if a not in matrix.REUSES_B8)


def _norm(x):
    import json
    return json.loads(json.dumps(x, sort_keys=True, default=str))


def escalation_record(feeder: str, results_root, offline_dir, core_record_path, read_only: bool = False) -> dict:
    """Plan §A6.3: the MV-mix escalation tunes F's untuned arms on TP-2 by the frozen rule. Their scores go into a
    SECOND file, so that the core record keeps its hash. The evaluation is re-run with the extra arms, and the core
    part must come out identical to the core record (else ValueError); the file holds only the extra arms, the
    core record's sha256 and the extra arms' frozen hp (B7 follows B8)."""
    import hashlib
    core_record_path = pathlib.Path(core_record_path)
    core = _norm(json.loads(core_record_path.read_text()))
    extra = mv_escalation_arms()
    full = _norm(evaluate(feeder, results_root, offline_dir, extra_arms=extra, read_only=read_only))
    changed = sorted(a for a in core["arms"] if full["arms"].get(a) != core["arms"][a])
    if changed:
        raise ValueError(f"escalation tuning changed the core record's arms {changed}: the core record is not reproduced")
    hp = frozen_hp(full)
    arms = {a: full["arms"][a] for a in extra}
    return dict(version=RECORD_VERSION, kind=ESCALATION_KIND, feeder=feeder,
                core_record_sha256=hashlib.sha256(core_record_path.read_bytes()).hexdigest(), arms=arms,
                scores={a: full["scores"][a] for a in extra},
                frozen_hp={a: hp[a] for a in extra + tuple(matrix.REUSES_B8)},
                cpu_h={a: v for a, v in full.get("cpu_h", {}).items() if a in extra})


def merge_escalation_record(core: dict, esc: dict, core_sha256: str) -> dict:
    """The core record with the escalation arms added. Refuses a record of another core file, another feeder, a
    wrong kind, or one that redefines a core arm."""
    if esc.get("kind") != ESCALATION_KIND or esc.get("version") != RECORD_VERSION:
        raise ValueError(f"escalation record: kind {esc.get('kind')!r} / version {esc.get('version')!r}")
    if esc.get("feeder") != core.get("feeder"):
        raise ValueError(f"escalation record of {esc.get('feeder')}, core record of {core.get('feeder')}")
    if esc.get("core_record_sha256") != core_sha256:
        raise ValueError("escalation record was made from another core record (sha256 differs)")
    clash = sorted(set(esc["arms"]) & set(core["arms"]))
    if clash:
        raise ValueError(f"escalation record redefines core arms {clash}")
    out = dict(core, arms=dict(core["arms"], **esc["arms"]), scores=dict(core["scores"], **esc["scores"]),
               cpu_h=dict(core.get("cpu_h") or {}, **(esc.get("cpu_h") or {})))
    out["frozen_hp"] = dict(core.get("frozen_hp") or {}, **esc["frozen_hp"])
    return out


def _enc(x):
    if isinstance(x, float) and not math.isfinite(x):
        return "inf" if x > 0 else ("-inf" if x < 0 else "nan")
    if isinstance(x, dict):
        return {k: _enc(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_enc(v) for v in x]
    return x


def write_record(record: dict, path) -> None:
    checkpoint.write_json_atomic(pathlib.Path(path), _enc(record))


def record_sha(record: dict) -> str:
    """sha256 of the bytes write_record writes for this record (checkpoint.write_json_atomic's serialisation)."""
    import hashlib
    return hashlib.sha256(json.dumps(_enc(record), indent=1, sort_keys=True, default=str).encode()).hexdigest()


def same_record(on_disk: dict, record: dict) -> bool:
    """A10 R-2: a record read back from disk equals a freshly derived one (after the file encoding)."""
    return _norm(on_disk) == _norm(_enc(record))


# ------------------------------------------------------------------------- S-T top-j table (FR D-028 §9.8)
ST_J = 4                       # matrix.secondary_st: top1..top4 per tuned arm, draw 1003, 90 days; reported only
ST_ROLE = "secondary_T"


def top_j(record: dict, arm: str, hps: dict, j: int = ST_J) -> dict:
    """FR §9.8: the arm's trials ranked by J_tune ascending, ties to the lower trial number (Sobol order); only
    finite J_tune; fewer than j finite trials -> fewer entries. hps: {'trial<i>': hp} (tuning_plan). Returns
    dict(hp={'top<k>': hp}, trials=[i, ...], note='<k> finite of <T> trials'). Never used for a selection."""
    from ..protocol.analysis import st_rank                   # A5's implementation of the rule: one function
    tune = trial_j(record, arm)
    top = st_rank(tune, j)
    return dict(hp={f"top{k + 1}": hps[f"trial{i}"] for k, i in enumerate(top)}, trials=top,
                note=f"{sum(math.isfinite(v) for v in tune.values())} finite of {len(tune)} trials")


def trial_j(record: dict, arm: str) -> dict:
    """{trial: J_tune} of an arm's tuning trials (the record writes +inf as 'inf')."""
    tr = (record.get("arms") or {}).get(arm, {}).get("trials") or []
    return {int(t["trial"]): float(t["J_tune"]) for t in tr}


def st_table(records: dict, tuning_root) -> tuple[dict, dict]:
    """({feeder: {arm: {'top<k>': hp}, 'B_nc': {}, 'U1': {}}}, {feeder: {arm: note}}) for the S-T rows. The trial
    hyper-parameters come from tuning_plan (the B1 screen cached under tuning_root)."""
    tab, notes = {}, {}
    for f, rec in records.items():
        hps = tuning_plan(f, cache_dir=tuning_root, read_only=True)["hp_table"][f]
        tab[f] = {a: {} for a in matrix.REFS}; notes[f] = {}
        for a in matrix.TUNED[f]:
            t = top_j(rec, a, hps[a])
            tab[f][a] = t["hp"]; notes[f][a] = t["note"]
    return tab, notes


def evaluation_rows(rows: list, records: dict, tuning_root) -> tuple[list, dict | None, dict | None]:
    """The launcher's and the analysis' one rule for S-T rows: a row top<k> is dropped when the arm has fewer than k
    finite trials (FR §9.8: fewer rows). Returns (rows, S-T hp table or None, notes or None)."""
    if not any(r.get("cell_role") == ST_ROLE for r in rows):
        return rows, None, None
    tab, notes = st_table(records, tuning_root)
    keep = [r for r in rows if r.get("cell_role") != ST_ROLE or r.get("hp_key", "") in tab[r["feeder"]].get(r["arm"], {})]
    return keep, tab, notes


def runspec(row: dict, hp_table: dict, st: dict | None, offline_dir):
    """matrix.to_runspec with the S-T table for S-T trial rows (hp_key top<k>), the frozen table otherwise."""
    if row.get("cell_role") == ST_ROLE and row.get("hp_key"):
        if st is None:
            raise matrix.MissingHyperparameters(f"{row['feeder']} {row['arm']} {row['hp_key']}: no S-T table")
        return matrix.to_runspec(row, st, offline_dir)
    return matrix.to_runspec(row, hp_table, offline_dir)


def j_one(t: dict, n_days: int, w_v: float = W_V) -> float:
    """One draw's term of J_tune (A6 §1.4): (1/3)(m_ii + m_iii + m_i) + w_v VM / n_days; a family without a
    window is an error, as in j_tune. S-T has one draw (1003), so its score is this term (issue O-20a)."""
    fam = [t["m_ii"], t["m_iii"], t["m_i"]]
    if any(not np.isfinite(x) for x in fam):
        raise ValueError("a family has no window in the S-T draw (A6 §1.4 needs all three)")
    return sum(fam) / 3.0 + w_v * t["VM"] / n_days


def st_scores(records: dict, runs_root, offline_dir, tuning_root) -> dict:
    """S-T, descriptive (FR §9.8, D-022 item 4), in A5's input format (`analysis.secondary_t`):
    {feeder: {arm: {"tune": {trial: J_tune}, "st": {"top<k>": J on the 90-day S-T episode of draw 1003},
    "st_n_osc": {"top<k>": n_osc of that run}}}} (FR §9.13 item 2: n_osc > 0 ranks last; None for a failed run).
    J on S-T: j_one with the S-T references B_nc and U1 of the same draw; a final failure reads +inf. Raises
    loader.IncompleteRunsError if a reference or a top-k run is missing, stale or not yet retried."""
    rows, st, _ = evaluation_rows(matrix.secondary_st(), records, tuning_root)
    hp = {f: frozen_hp(records[f]) for f in records}
    out = {}
    for f in records:
        refs, sched = {}, None
        for r in rows:
            if r["feeder"] == f and r["cell_role"] == "secondary_T_ref":
                sp = runspec(r, hp, st, offline_dir); stt, man, tr = loader.read_run(runs_root, sp)
                if stt != "OK":
                    raise loader.IncompleteRunsError(f"S-T reference {f} {r['arm']}: {stt}")
                refs[r["arm"]] = _cost(tr, man, f); sched = loader.schedule_of(sp)
        out[f] = {}
        for a in matrix.TUNED[f]:
            got, osc = {}, {}
            for r in (x for x in rows if x["feeder"] == f and x["arm"] == a and x["cell_role"] == ST_ROLE):
                sp = runspec(r, hp, st, offline_dir); stt, man, tr = loader.read_run(runs_root, sp)
                try:
                    bad = _trial_failure(stt, man)
                except loader.IncompleteRunsError as e:
                    raise loader.IncompleteRunsError(f"S-T {f} {a} {r['hp_key']}: {e}") from None
                osc[r["hp_key"]] = None if bad else (man or {}).get("n_osc")
                got[r["hp_key"]] = math.inf if bad else j_one(draw_terms(sched.entries, _cost(tr, man, f), refs["U1"],
                                                                         refs["B_nc"], tr["vm_flag"]), n_days=sp.days)
            out[f][a] = dict(tune=trial_j(records[f], a), st=got, st_n_osc=osc)
    return out
