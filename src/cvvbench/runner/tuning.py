"""Tuning driver (A6_tuning_schedules.md §1, D-019 item 5, D-020 6, D-022; A10 B-1/F-5, A7 F-1). Owner A8.

Steps, per feeder (TP-1 = case33bw, TP-2 = mvrural_x2), per tuned arm (matrix.TUNED):
  1. trial i = Sobol point i of seeds.sobol_points(feeder, arm, d, T) (frozen ROOT, key (F, TP-n, 0, 300 + arm));
     `hp_from_unit(arm, u)` maps it to hyper-parameters by the ranges of configs/methods/arms.yaml (A6, generated
     from the code), dimensions in the file's order. B1 uses control.droop.hp_from_unit (its w_s rule).
  2. the trial runs on the tuning draws 1000-1002 (seed 0, 30 days), with its own offline state (offline arms,
     re-initialised per trial from the REC recording, `prepare_offline`) and the REC Gamma_0 (F_IV arms);
     the references B_nc and U1 run once per draw.
  3. J_tune (§1.4): per draw k, the mean per-window excess of each family (ii: switch windows, iii: event
     windows, i: one window per day = the day's ticks outside every switch / event interval [t, max(end, t + W))),
     equal family weight, plus w_v * VM_k / 30; mean over the 3 draws. A KR-5 event (CERT_BREACH) or
     ESTIMATOR_FAIL in any draw gives +inf.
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
from . import checkpoint, matrix, offline

W_V = 1.0                     # % J_nc per violation-minute, tuning only (A6 §1.4, ratified)
INFEASIBLE = ("CERT_BREACH", "ESTIMATOR_FAIL")   # KR-5 event or estimator failure -> J_tune = +inf
RECORD_VERSION = "cvvbench-tuning-v1"


# ------------------------------------------------------------------------------------------ 1. Sobol point -> hp
def _arm_decl(arm: str) -> dict:
    return yaml.safe_load(matrix.ARMS_YAML.read_text())["arms"][arm]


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


def hp_from_unit(arm: str, u) -> dict:
    """One point u in [0, 1)^d -> the arm's hp, by configs/methods/arms.yaml `sampling` (order of `ranges`)."""
    u = np.asarray(u, float); dec = _arm_decl(arm); rng = dec["ranges"]
    if u.shape != (len(rng),) or len(rng) != int(dec["tuned_dims"]):
        raise ValueError(f"{arm}: point of dimension {u.shape} for {len(rng)} ranges / {dec['tuned_dims']} dims")
    if np.any(u < 0) or np.any(u >= 1):
        raise ValueError("Sobol point outside [0, 1)")
    if arm == "B1":
        from ..control import droop
        return droop.hp_from_unit(u)
    return {k: _map_dim(v, float(x)) for (k, v), x in zip(rng.items(), u)}


def trial_hps(feeder: str, arm: str) -> dict:
    """{'trial<i>': hp} for every trial of the arm (needs the frozen ROOT: seeds.sobol_seed)."""
    T = matrix.n_trials(arm); d = int(_arm_decl(arm)["tuned_dims"])
    pts = seeds.sobol_points(feeder, arm, d, T)
    return {f"trial{i}": hp_from_unit(arm, pts[i]) for i in range(T)}


def hp_table_tuning(feeder: str) -> dict:
    """hp_table for matrix.to_runspec on the tuning rows of the feeder."""
    tab = {a: trial_hps(feeder, a) for a in matrix.TUNED[feeder]}
    tab.update({a: {} for a in matrix.REFS})
    return {feeder: tab}


# ------------------------------------------------------------------------------------------ 2. offline states
def prepare_offline(feeder: str, offline_dir, hp_tab: dict) -> list:
    """Offline arms: one state per trial (<offline_dir>/<feeder>/<arm>/trial<i>) from the REC recording
    <offline_dir>/<feeder>/rec. Existing states with the same hp hash are kept (resumable)."""
    from ..estimators import base
    from . import run_one, world
    done = []
    rec = pathlib.Path(offline_dir) / feeder / "rec"
    W = world.get(feeder); lib, _, _ = world.library(feeder)
    ctx = base.Context(feeder=feeder, m=len(W.F.der_buses), X0=W.X0, R0=W.R0, vertices=W.V, bank=lib, S=W.F.S,
                       v_ref=W.F.v_ref, a_d=0.1, sigma_n=2e-3)
    for arm in matrix.TUNED[feeder]:
        if arm not in offline.OFFLINE_ARMS:
            continue
        cls = run_one.estimator_class(arm)
        for key, hp in hp_tab[feeder][arm].items():
            out = pathlib.Path(offline_dir) / feeder / arm / key
            meta = out.with_suffix(".json")
            if meta.exists() and json.loads(meta.read_text()).get("hp_sha256") == offline.hp_sha(hp):
                continue
            offline.make_offline_state(cls, ctx, hp, rec, out, feeder=feeder, arm=arm)
            done.append(str(out))
    return done


def run_trials(feeder: str, results_root, offline_dir, workers: int = 1) -> list:
    """Build the offline states, then run every tuning row of the feeder (resumable through pool)."""
    from . import pool
    tab = hp_table_tuning(feeder)
    prepare_offline(feeder, offline_dir, tab)
    specs = [matrix.to_runspec(r, tab, offline_dir) for r in matrix.tuning(feeder)]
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
    return M.cost_from_trace(tr, float(man["ofo"]["rho"]), M.v_ref_for(feeder))


def evaluate(feeder: str, results_root, offline_dir, *, n_days: int = 30) -> dict:
    """Read the tuning run folders and compute every trial's J_tune, the winners and the B7/B8 reuse."""
    from . import loader
    tab = hp_table_tuning(feeder)
    rows = matrix.tuning(feeder)
    by = {}
    for r in rows:
        by.setdefault((r["draw"], r["arm"], r["hp_key"]), r)
    refs, arms = {}, {}
    for d in schedules.TP_DRAWS:
        sched = schedules.generate(seeds.TP_CELL[feeder], d, schedules.cell_spec(seeds.TP_CELL[feeder], feeder, d))
        rr = {}
        for a in matrix.REFS:
            st, man, tr = loader.read_run(results_root, matrix.to_runspec(by[(d, a, "")], tab, offline_dir))
            if st != "OK":
                raise loader.IncompleteRunsError(f"tuning reference {a} on draw {d}: {st}")
            rr[a] = _cost(tr, man, feeder)
        refs[d] = (sched, rr)
    for a in matrix.TUNED[feeder]:
        js, per = [], []
        for i in range(matrix.n_trials(a)):
            terms, bad = [], None
            for d in schedules.TP_DRAWS:
                spec = matrix.to_runspec(by[(d, a, f"trial{i}")], tab, offline_dir)
                st, man, tr = loader.read_run(results_root, spec)
                if st in INFEASIBLE:
                    bad = st; break
                if st != "OK":
                    raise loader.IncompleteRunsError(f"{a} trial{i} draw {d}: {st} (only KR-5 / ESTIMATOR_FAIL "
                                                     "make a trial infeasible; other failures need a ruling)")
                sched, rr = refs[d]
                terms.append(draw_terms(sched.entries, _cost(tr, man, feeder), rr["U1"], rr["B_nc"], tr["vm_flag"]))
            J = math.inf if bad else j_tune(terms, n_days)
            js.append(J); per.append(dict(trial=i, J_tune=J, infeasible=bad, draws=terms))
        sel = select(js)
        sel["hp"] = tab[feeder][a][f"trial{sel['winner']}"] if sel["winner"] is not None else None
        arms[a] = dict(selection=sel, trials=per)
    out = dict(version=RECORD_VERSION, feeder=feeder, w_v=W_V, arms=arms)
    out["frozen_hp"] = frozen_hp(out)
    return out


def frozen_hp(record: dict) -> dict:
    """{arm: hp} for the evaluation rows: winners; B7 and B8 (both L) reuse B8's; untuned arms {}."""
    hp = {a: (v["selection"]["hp"] if v["selection"]["status"] == "OK" else None) for a, v in record["arms"].items()}
    if "B8" in hp:
        for a in matrix.REUSES_B8:
            hp[a] = hp["B8"]
    return hp


def write_record(record: dict, path) -> None:
    def enc(x):
        if isinstance(x, float) and not math.isfinite(x):
            return "inf" if x > 0 else ("-inf" if x < 0 else "nan")
        if isinstance(x, dict):
            return {k: enc(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [enc(v) for v in x]
        return x
    checkpoint.write_json_atomic(pathlib.Path(path), enc(record))
