"""Synthetic run tables in the docs/RUN_TABLES.md format (+ the proposed days table) with KNOWN truth, for the
analysis driver's end-to-end tests and A5's rate checks. No simulator, no learner, no outcome data (blinding)."""
from __future__ import annotations

import itertools

import numpy as np

from cvvbench.protocol import analysis as A

N_DAYS = {"33-i": 366, "MV-mix:background": 183}
N_WIN = 6
CEILINGS = {"33-ii": dict(mean=0.187, lo=0.028, hi=0.473), "33-ii-T5": dict(mean=0.524, lo=0.373, hi=0.713),
            "33-iii": dict(mean=0.077, lo=0.050, hi=0.114), "33-i": dict(mean=-0.006, lo=-0.011, hi=-0.001),
            "MV-mix:ii": dict(mean=0.025, lo=-0.001, hi=0.058), "MV-mix:iii": dict(mean=0.365, lo=0.228, hi=0.536),
            "MV-mix:background": dict(mean=0.02, lo=-0.01, hi=0.05)}


def arms_of(cfg) -> dict:
    out = {}
    for mc, cell in A.MATRIX_CELL.items():
        s = {"B0", "U1", "N3", "B_nc"} | set(cfg["comparator_set"][cell])
        for f in cfg["rosters"].values():
            for e in f:
                if e["cell"] == mc:
                    s |= {e["arm"]} | ({e["vs"]} if e["vs"] != "C" else set())
        out[mc] = sorted(s)
    return out


def _arm_cols(a):
    if a.endswith("_1547"):
        return a[:-5], "1547"
    if a.endswith("_30min"):
        return a[:-6], "L30"
    if a.endswith("_inf"):
        return a[:-4], "Linf"
    return a, ""


def make(cfg, *, excess=0.2, delta=None, vm_delta=None, draw_sd=0.02, seed_sd=0.02, noise=0.05, vm_noise=0.3,
         fail=None, drop=None, rng=None, sec_delta=None, vm_base=0.5, extra_arms=None, omit_arms=None) -> A.Data:
    """Per-window excess x = excess (all non-oracle arms) + delta[(mc, arm)] + arm x draw effect (draw_sd) +
    run effect (seed_sd, shared by the run's windows) + window noise; U1 x = 0. VM per window (window cells) or per
    day (whole-run cells) = 0.5 + vm_delta[(mc, arm)] + noise. fail: {(mc, arm): [(draw, seed, status)]};
    drop: {(mc, arm): [(draw, seed)]} rows removed from the tables."""
    rng = rng or np.random.default_rng(0); delta = delta or {}; vm_delta = vm_delta or {}
    fail = fail or {}; drop = drop or {}; sec_delta = sec_delta or {}
    runs, wins, days = [], [], []
    for mc, arms in arms_of(cfg).items():
        cell = A.MATRIX_CELL[mc]
        arms = list(arms) + list((extra_arms or {}).get(mc, ()))      # e.g. escalation F- arms, B1_1547
        arms = [a for a in arms if a not in (omit_arms or {}).get(cell, ())]   # e.g. no feasible configuration
        for a in arms:
            de = {d: rng.normal(0, draw_sd) for d in cfg["draws"][cell]}
            fl = {(d, s): st for d, s, st in fail.get((mc, a), [])}
            for d, s in itertools.product(cfg["draws"][cell], cfg["seeds"]):
                if (d, s) in drop.get((mc, a), []):
                    continue
                rid = f"{mc}|{a}|{d}|{s}"; arm, var = _arm_cols(a)
                st = fl.get((d, s), "OK")
                row = dict(run_id=rid, metric_cell=mc, cell=cell, arm=arm, variant=var, draw=d, seed=s, status=st)
                runs.append(row)
                if st != "OK":
                    continue
                sec = 1.0 + sec_delta.get((mc, a), 0.0)                  # secondary metrics: arm effect + noise
                row.update(n_box=int(rng.integers(0, 5)), J_rev=sec + rng.normal(0, 0.05),
                           T_eps_censored_fraction=float(rng.uniform(0, 0.2)))
                if mc == "33-i":
                    row.update(J_mix=sec + rng.normal(0, 0.05), J_ss_run=sec + rng.normal(0, 0.05))
                base = 0.0 if a == "U1" else excess + delta.get((mc, a), 0.0) + de[d] + rng.normal(0, seed_sd)
                vmb = vm_base + vm_delta.get((mc, a), 0.0)
                if mc in N_DAYS:
                    n = N_DAYS[mc]; den = np.full(n, 1000.0)
                    num = 0 * den if a == "U1" else (base + rng.normal(0, noise * 4, n)) / 100 * den
                    vm = vmb + rng.normal(0, vm_noise, n); vi = 0.01 * vm
                    for k in range(n):
                        days.append(dict(run_id=rid, metric_cell=mc, day=k, num=num[k], den=den[k], kept=1400.0,
                                         VM=vm[k], VI=vi[k]))
                    wins.append(dict(run_id=rid, metric_cell=mc, w=0, kind="run", x=base))
                else:
                    x = np.zeros(N_WIN) if a == "U1" else base + rng.normal(0, noise, N_WIN)
                    vm = vmb + rng.normal(0, vm_noise, N_WIN)
                    for w in range(N_WIN):
                        first = w < N_WIN // 2
                        wins.append(dict(run_id=rid, metric_cell=mc, w=w, kind="switch", x=x[w] - (0 if first else 1 - sec),
                                         VM=vm[w], VI=0.01 * vm[w], first=first,
                                         T_eps=None if first else 30 * sec + rng.normal(0, 2.0), J_ss=sec + rng.normal(0, 0.05)))
    return A.Data(runs, wins, days)


def tuning(cfg, first=None, scores=None) -> dict:
    """Tuning scores per matrix cell; `first` (e.g. 'N3' or 'B7') is given the lowest score of all arms."""
    out = {}
    for cell in ("33-i", "33-ii", "33-iii", "MV-mix"):
        sc = {a: dict(J=1.0 + 0.01 * i, excess=0.2) for i, a in enumerate(cfg["comparator_set"][cell])}
        sc.update({a: dict(J=2.0, excess=0.2) for a in ("N3", "B7", "U1")})
        if first:
            sc[first] = dict(J=0.0, excess=0.2)
        if scores and cell in scores:
            for a, j in scores[cell].items():
                sc[a] = dict(J=j, excess=0.2)
        out[cell] = sc
    return out


def infeasible(tun: dict, cell: str, *arms) -> dict:
    """Mark arms of a tuning-score dict as 'no feasible configuration' (as analysis.tuning_from_record does)."""
    for a in arms:
        tun[cell][a] = dict(J=float("inf"), excess={}, infeasible=True, status="no_feasible_configuration")
    return tun


def record(cfg, terms=None, infeasible=()) -> dict:
    """Synthetic A8 tuning records {feeder: record}: every arm of every C- (and N3, B7) with winner terms."""
    terms = terms or {}
    arms = sorted({a for v in cfg["comparator_set"].values() for a in v} | {"N3", "B7"})
    out = {}
    for feeder in ("case33bw", "mvrural_x2"):
        rec = {}
        for i, a in enumerate(arms):
            t = dict(m_i=1.0 + 0.01 * i, m_ii=1.0 + 0.01 * i, m_iii=1.0 + 0.01 * i, VM=0.0)
            t.update(terms.get((feeder, a), {}))
            if a in infeasible:
                rec[a] = dict(selection=dict(status="no_feasible_configuration"))
            elif a == "B0":
                rec[a] = dict(terms=t)                                   # untuned: one run per draw, no selection
            else:
                rec[a] = dict(selection=dict(status="OK", winner=0, terms=t))
        out[feeder] = dict(arms=rec)
    return out


def tie(data: A.Data, mc: str, arm: str, like: str, cost_only: bool = False) -> None:
    """Make `arm` identical to `like` in every run of `mc` (windows and days), e.g. B7 (L = 0) against U1."""
    for k, r in data.runs[(mc, arm)].items():
        o = data.runs[(mc, like)][k]
        for src in (data.win, data.day):
            a, b = src.get((r["run_id"], mc), []), src.get((o["run_id"], mc), [])
            for x, y in zip(a, b):
                for col in (("x", "num") if cost_only else ("x", "num", "VM", "VI", "T_eps", "J_ss")):
                    if col in y:
                        x[col] = y[col]


def budget(cfg, over=None, missing=()) -> dict:
    """Synthetic arms.csv S and U in the loader.extras_from_arms form, for audit part (b): every arm of every metric
    cell at N3's size (flag 'ok'); B1 and B_nc empty (no estimator). over: {(mc, arm): (S ratio, U ratio) to N3};
    missing: {(mc, arm)} left empty."""
    out = {"memory_S": {}, "writes_U": {}}
    for mc, arms in arms_of(cfg).items():
        for a in sorted(set(arms) | set(cfg["comparator_set"]["escalated_cell"])):
            if a in ("B1", "B_nc") or (mc, a) in missing:
                continue
            rs, ru = (over or {}).get((mc, a), (1.0, 1.0))
            out["memory_S"].setdefault(mc, {})[a] = 1000.0 * rs
            out["writes_U"].setdefault(mc, {})[a] = 50.0 * ru
    return out


def role_runs(core: A.Data, role: str, mcs, arms, draws, *, delta=None, vm_delta=None, own_refs=False,
              ref_shift=0.0, status=None, a_d=None, projection=None, noise=0.0, rng=None, extra=None) -> dict:
    """Run-table rows of one descriptive role (safety pair, S2, S3) copied from the core runs of the same (metric
    cell, arm, draw, seed) with KNOWN shifts: x + delta[arm] (+ noise), VM + vm_delta[arm]. own_refs: the role also
    has U1 (x = 0) and B_nc (x = core B_nc x + ref_shift), as S2 does; then the true change of cost relative to no
    control is delta - ref_shift, else delta. status: {(arm, draw, seed): code}. extra: added to every run row."""
    rng = rng or np.random.default_rng(0); delta = delta or {}; vm_delta = vm_delta or {}; status = status or {}
    runs, wins = [], []
    todo = [(a, a) for a in arms] + ([("U1", "U1"), ("B_nc", "B_nc")] if own_refs else [])
    for mc in mcs:
        for a, src in todo:
            for k, r in sorted(core.runs[(mc, src)].items()):
                if k[0] not in draws:
                    continue
                rid = f"{role}|{r['run_id']}"
                st = status.get((a, *k), "OK")
                row = dict(r, run_id=rid, cell_role=role, status=st, **(extra or {}))
                if a_d is not None:
                    row["a_d"] = a_d
                if projection is not None and a not in ("U1", "B_nc"):
                    row["projection"] = projection
                runs.append(row)
                if st != "OK":
                    continue
                for w in core.win[(r["run_id"], mc)]:
                    sh = 0.0 if a == "U1" else (ref_shift if a == "B_nc" else delta.get(a, 0.0) + rng.normal(0, noise))
                    wins.append(dict(w, run_id=rid, x=(0.0 if a == "U1" else w["x"] + sh),
                                     VM=w["VM"] + vm_delta.get(a, 0.0)))
    return dict(runs=runs, windows=wins, days=[])


def merge(*descs) -> dict:
    out = dict(runs=[], windows=[], days=[])
    for d in descs:
        for k in out:
            out[k] += d.get(k, [])
    return out
