"""Statistics of the intermittent-communication study, as written in prereg/commloss_plan.md sections 7 and 10.

NumPy and SciPy only. Input: the arrays that `scripts/commloss_run.py rollout` stores, one value per trajectory. A
trajectory is one week x one topology x one communication setting x one PV scale x one seed; its value is the mean over
the six reported days (day 0 is burn-in). Every method runs on the same trajectories, so all comparisons are paired.

* Primary set (plan 7.3): availability strictly between 0 and 1, all outage durations, topologies and PV scales, equal
  weight per cell. Availability 1 and 0 are limiting cases and are never pooled into it.
* Two intervals per comparison: a two-stage bootstrap (weeks, then seeds inside each drawn week) and a week-level
  paired t-interval (seeds averaged inside the week).
* p-value: the smallest level at which the bootstrap percentile interval excludes zero, two-sided. Holm adjustment over
  the whole pre-listed family (every baseline x every endpoint); the ablations are a second family (J_eval only).
* Verdict (plan 10.5): win only if both intervals exclude zero, the adjusted p is below 0.05 and the difference is
  larger than the smallest effect of interest. That effect is read from prereg/commloss_analysis.json; while it is not
  set, no comparison gets a verdict.

Signs: differences are proposed minus other; negative = the proposed rule is better (every endpoint is a cost).
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

SETTINGS_FILE = "prereg/commloss_analysis.json"
N_BOOT = 10000
ALPHA = 0.05
LEVEL = 0.95
UNITS = {"j_eval": 1e3, "loss_kw": 1.0, "any_viol": 100.0, "q_abs_err": 1.0}        # stored value -> reported unit
UNIT_NAMES = {"j_eval": "kW", "loss_kw": "kW", "any_viol": "% points", "q_abs_err": "MVAr"}
TITLES = {"j_eval": "J_eval", "loss_kw": "losses", "any_viol": "minutes with a violation", "q_abs_err": "tracking error"}


def endpoints(task: str) -> tuple:
    """Primary endpoints of a task; the first is the scalar cost, the others are the physical ones of the dominance
    rule. The substation tasks add the mean absolute tracking error: tracking and losses pull in opposite directions."""
    return ("j_eval", "loss_kw", "any_viol") + (() if task == "loss" else ("q_abs_err",))


def load_settings(root) -> dict:
    return json.loads((pathlib.Path(root) / SETTINGS_FILE).read_text(encoding="utf-8"))


def delta_of(settings: dict, task: str) -> dict:
    """Smallest effects of interest of a task in reported units ({endpoint: value or None})."""
    d = (settings.get("smallest_effect") or {}).get(task) or {}
    return {e: d.get(e) for e in endpoints(task)}


# ------------------------------------------------------------------------------------------------------------- data
def pool(runs) -> dict:
    """Stack rollout files. `runs`: iterable of (pv, seed, mapping) with `names`, `week`, `cfg_true`, `group`,
    `settings` and one (methods, trajectories) array per metric. Methods missing in any file are dropped and listed
    under `dropped`."""
    runs = list(runs)
    if not runs:
        raise ValueError("no rollout file")
    lists = [[str(n) for n in z["names"]] for _, _, z in runs]
    names = [n for n in lists[0] if all(n in x for x in lists)]
    ref = np.asarray(runs[0][2]["settings"], float)
    meta = {"names", "week", "cfg_true", "cfg_cmd", "group", "settings", "lock", "meta"}
    metrics = [k for k in runs[0][2] if k not in meta and np.ndim(runs[0][2][k]) == 2
               and np.shape(runs[0][2][k])[0] == len(lists[0])]
    out = {k: [] for k in ("week", "cfg", "group", "pv", "seed", *metrics)}
    for (pv, seed, z), nl in zip(runs, lists):
        if not np.array_equal(np.asarray(z["settings"], float), ref):
            raise ValueError("rollout files with different communication settings cannot be pooled")
        n = len(z["week"])
        out["week"].append(np.asarray(z["week"])); out["group"].append(np.asarray(z["group"]))
        out["cfg"].append(np.asarray(z["cfg_true"]))
        out["pv"].append(np.full(n, float(pv))); out["seed"].append(np.full(n, int(seed)))
        ix = [nl.index(m) for m in names]
        for k in metrics:
            out[k].append(np.asarray(z[k])[ix])
    res = {k: np.concatenate(v, axis=-1) for k, v in out.items()}
    res.update(names=names, settings=ref, metrics=metrics, dropped=sorted({n for x in lists for n in x} - set(names)))
    return res


def primary_mask(d: dict) -> np.ndarray:
    a = d["settings"][d["group"], 0]
    return (a > 0.0) & (a < 1.0)


def cells(d: dict, mask=None) -> tuple:
    """(cell index per trajectory, table of (pv, group, cfg)) over the trajectories of `mask`."""
    key = np.stack([d["pv"], d["group"].astype(float), d["cfg"].astype(float)], 1)
    if mask is not None:
        key = key[mask]
    tab, ix = np.unique(key, axis=0, return_inverse=True)
    return ix.reshape(-1), tab


def week_seed_matrix(x, week, seed, cell) -> np.ndarray:
    """(weeks, seeds) means of x with equal weight per cell. The design must be balanced: a missing or doubled run
    raises, because it would change the weights silently."""
    W, S, C = np.unique(week), np.unique(seed), np.unique(cell)
    iw, js, kc = np.searchsorted(W, week), np.searchsorted(S, seed), np.searchsorted(C, cell)
    cnt = np.zeros((len(W), len(S), len(C)), int)
    np.add.at(cnt, (iw, js, kc), 1)
    if (cnt != 1).any():
        raise ValueError("unbalanced design: every week x seed x cell must hold exactly one trajectory")
    tot = np.zeros((len(W), len(S)))
    np.add.at(tot, (iw, js), np.asarray(x, float))
    return tot / len(C)


# ------------------------------------------------------------------------------------------------------- statistics
def two_stage(D: np.ndarray, n_boot: int = N_BOOT, seed: int = 0, level: float = LEVEL) -> dict:
    """Bootstrap of the mean of D (weeks, seeds): weeks with replacement, then seeds with replacement inside each drawn
    week. With one seed this is the plain week bootstrap."""
    D = np.asarray(D, float)
    nw, ns = D.shape
    rng = np.random.default_rng(np.random.SeedSequence([20261230, 79, int(seed)]))
    w = rng.integers(0, nw, size=(n_boot, nw))
    if ns == 1:
        boot = D[w, 0].mean(1)
    else:
        s = rng.integers(0, ns, size=(n_boot, nw, ns))
        boot = D[w[:, :, None], s].mean((1, 2))
    lo, hi = np.quantile(boot, [(1 - level) / 2, (1 + level) / 2])
    p = min(1.0, 2.0 * (1 + min((boot <= 0).sum(), (boot >= 0).sum())) / (n_boot + 1))
    if nw < 2:                                                             # one week says nothing about other weeks
        lo, hi, p = float("-inf"), float("inf"), 1.0
    return dict(diff=float(D.mean()), lo=float(lo), hi=float(hi), p=float(p), n_weeks=nw, n_seeds=ns)


def week_t(D: np.ndarray, level: float = LEVEL) -> tuple:
    """Week-level paired t-interval: seeds averaged inside the week, weeks - 1 degrees of freedom."""
    from scipy.stats import t
    x = np.asarray(D, float).mean(1)
    n = len(x)
    if n < 2:
        return float("-inf"), float("inf")
    h = float(t.ppf(0.5 + level / 2, n - 1) * x.std(ddof=1) / np.sqrt(n))
    return float(x.mean() - h), float(x.mean() + h)


def holm(p) -> np.ndarray:
    p = np.asarray(p, float)
    order = np.argsort(p, kind="stable")
    adj, run = np.empty_like(p), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj


def verdict(r: dict, delta) -> str:
    """win | loss | tie | inconclusive | not set, for a record with diff, lo, hi, t_lo, t_hi, p_holm (plan 10.5)."""
    if delta is None:
        return "not set"
    lo, hi = min(r["lo"], r["t_lo"]), max(r["hi"], r["t_hi"])
    if r["p_holm"] < ALPHA and hi < 0 and r["diff"] < -delta:
        return "win"
    if r["p_holm"] < ALPHA and lo > 0 and r["diff"] > delta:
        return "loss"
    return "tie" if -delta <= lo and hi <= delta else "inconclusive"


def compare(d: dict, a: str, b: str, key: str, mask=None, seed: int = 0) -> dict:
    """a minus b on one metric in reported units: bootstrap and t-interval, raw p."""
    m = np.ones(len(d["week"]), bool) if mask is None else mask
    x = (d[key][d["names"].index(a)] - d[key][d["names"].index(b)])[m] * UNITS.get(key, 1.0)
    D = week_seed_matrix(x, d["week"][m], d["seed"][m], cells(d, m)[0])
    r = two_stage(D, seed=seed)
    r["t_lo"], r["t_hi"] = week_t(D)
    r["weeks_better"] = int((D.mean(1) < 0).sum())
    base = float(d[key][d["names"].index(b)][m].mean() * UNITS.get(key, 1.0))
    r["other_mean"] = base
    r["percent"] = 100.0 * r["diff"] / base if base > 0 else float("nan")
    return r


def dominance(recs: dict, delta: dict) -> str:
    """Plan 7.2 on the physical endpoints (everything but J_eval). recs: {endpoint: record with `verdict`}."""
    keys = [k for k in recs if k != "j_eval"]
    if any(delta.get(k) is None for k in keys):
        return "not set"
    v = [recs[k]["verdict"] for k in keys]
    not_worse = all(max(recs[k]["hi"], recs[k]["t_hi"]) <= delta[k] for k in keys)
    not_better = all(min(recs[k]["lo"], recs[k]["t_lo"]) >= -delta[k] for k in keys)
    if not_worse and "win" in v:
        return "dominates"
    if not_better and "loss" in v:
        return "is dominated"
    return "trade-off" if "win" in v and "loss" in v else "none"


def primary(d: dict, proposed: str, baselines, ablations, task: str, delta: dict) -> dict:
    """The pre-listed comparisons on the primary set: one Holm family for baselines x endpoints, one for ablations."""
    m = primary_mask(d)
    base = [n for n in baselines if n in d["names"] and n != proposed]
    abl = [n for n in ablations if n in d["names"] and n != proposed]
    E = endpoints(task)
    fam = {(n, e): compare(d, proposed, n, e, m) for n in base for e in E}
    fam2 = {(n, "j_eval"): compare(d, proposed, n, "j_eval", m) for n in abl}
    for f in (fam, fam2):
        for r, p in zip(f.values(), holm([r["p"] for r in f.values()]) if f else ()):
            r["p_holm"] = float(p)
        for (n, e), r in f.items():
            r["verdict"] = verdict(r, delta.get(e))
            r["not_worse"] = None if delta.get(e) is None else bool(max(r["hi"], r["t_hi"]) <= delta[e])
    dom = {n: dominance({e: fam[n, e] for e in E}, delta) for n in base}
    pvs = sorted(set(d["pv"].tolist()))
    return dict(proposed=proposed, task=task, baselines=base, ablations=abl, endpoints=list(E), delta=delta,
                n_cells=int(len(cells(d, m)[1])), n_weeks=int(len(np.unique(d["week"]))),
                n_seeds=int(len(np.unique(d["seed"]))), pv=pvs,
                comparisons={f"{n}/{e}": r for (n, e), r in fam.items()},
                ablation_comparisons={n: r for (n, _), r in fam2.items()}, dominance=dom)


def per_cell(d: dict, proposed: str, baselines) -> dict:
    """Mean J_eval of every method in every cell of the whole grid, who is lowest, and how often each baseline is lower
    than the proposed rule. The lowest is taken among the baselines and the proposed rule (ablations do not compete)."""
    names = [n for n in d["names"] if n in baselines or n == proposed]
    ix, tab = cells(d)
    J = np.zeros((len(names), len(tab)))
    cnt = np.bincount(ix, minlength=len(tab))
    for i, n in enumerate(names):
        J[i] = np.bincount(ix, d["j_eval"][d["names"].index(n)] * 1e3, minlength=len(tab)) / cnt
    a = d["settings"][tab[:, 1].astype(int), 0]
    prim = (a > 0) & (a < 1)
    ip = names.index(proposed)
    low = J.argmin(0)
    return dict(names=names, cells=tab, j_eval=J, primary=prim, lowest=[names[i] for i in low],
                lowest_counts={n: int(((low == i) & prim).sum()) for i, n in enumerate(names)},
                below_proposed={n: int(((J[i] < J[ip]) & prim).sum()) for i, n in enumerate(names) if i != ip},
                n_primary=int(prim.sum()))


def room(d: dict, methods=("hold", "unity"), max_avail: float = 0.7) -> dict:
    """H1: cost of each method at availability in (0, max_avail] minus `hold` at availability 1 (the always connected
    controller) on the same week, topology, PV scale and seed. J_eval, kW."""
    a = d["settings"][d["group"], 0]
    J = d["j_eval"] * 1e3
    ref = {}
    ih = d["names"].index("hold")
    for i in np.nonzero(a >= 1.0)[0]:
        ref[d["pv"][i], d["seed"][i], d["week"][i], d["cfg"][i]] = J[ih, i]
    m = (a > 0) & (a <= max_avail)
    r0 = np.array([ref[d["pv"][i], d["seed"][i], d["week"][i], d["cfg"][i]] for i in np.nonzero(m)[0]])
    out = {}
    for n in methods:
        if n in d["names"]:
            D = week_seed_matrix(J[d["names"].index(n)][m] - r0, d["week"][m], d["seed"][m], cells(d, m)[0])
            r = two_stage(D)
            r["t_lo"], r["t_hi"] = week_t(D)
            out[n] = r
    return out


def gap_closure(d: dict, proposed: str, baselines) -> dict:
    """Share of the gap between the best baseline (lowest mean on the primary set) and the central optimum computed at
    every command instant that the proposed rule closes. Needs the metric `ref_j_eval` stored by the rollout step."""
    if "ref_j_eval" not in d:
        return {}
    m = primary_mask(d)
    base = [n for n in baselines if n in d["names"] and n != proposed]
    mean = {n: float(d["j_eval"][d["names"].index(n)][m].mean() * 1e3) for n in base + [proposed]}
    best = min(base, key=mean.get)
    ref = float(d["ref_j_eval"][0][m].mean() * 1e3)
    gap = mean[best] - ref
    return dict(best_baseline=best, best_mean=mean[best], proposed_mean=mean[proposed], optimum_mean=ref, gap=gap,
                closed_percent=100.0 * (mean[best] - mean[proposed]) / gap if gap > 0 else float("nan"))


# (special case, general rule): the general rule can reproduce the special case, so a good fit cannot cost more
NESTED = [("hold", "hold_timeout"), ("unity", "hold_timeout"), ("hold", "setpoint_droop"), ("droop_shared", "droop_local"),
          ("affine_local", "affdz_local"), ("hold", "switch_local"), ("affdz_local", "switch_local"),
          ("switch_local", "switch_setpoint"), ("aware_noage", "aware"), ("aware_nodrift", "aware"),
          ("aware_nocommand", "aware"), ("aware_noanchor", "aware"),
          ("aware", "aware_sharp"), ("switch_setpoint", "aware_sharp"),
          ("aware_sharp_nodrift", "aware_sharp"), ("aware_sharp_noanchor", "aware_sharp")]


def fit_check(cost: dict, tol: float = 0.005) -> list:
    """Under-fitted methods: (special case, general rule, relative excess) where the general rule's validation cost is
    more than ``tol`` above that of its own special case. Fitting reached the wrong place, not a property of the rule."""
    return [(a, b, cost[b] / cost[a] - 1.0) for a, b in NESTED if a in cost and b in cost and cost[b] > (1.0 + tol) * cost[a]]
