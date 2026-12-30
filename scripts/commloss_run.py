#!/usr/bin/env python
"""Volt/VAR optimisation under intermittent communication: one entry point (docs/COMMLOSS_DESIGN.md).

    python scripts/commloss_run.py certificate                 # slope caps (CPU, about 6 min, once)
    python scripts/commloss_run.py train   --tag dev           # every method, equal budget
    python scripts/commloss_run.py static  --tag dev           # by command age, validation weeks
    python scripts/commloss_run.py rollout --tag dev           # minute-by-minute weeks, validation weeks
    python scripts/commloss_run.py report  --tag dev           # tables with paired intervals
    python scripts/commloss_run.py all     --tag dev           # the five steps above in order
    python scripts/commloss_run.py lock                        # record the hash of plan and code
    python scripts/commloss_run.py static  --tag final --confirm   # TEST weeks; refuses without a valid lock
    python scripts/commloss_run.py rollout --tag final --confirm

Add `--device cuda` on a GPU machine. Results go to results/commloss/<tag>/ (git-ignored).
Development runs read training and validation weeks only. Test weeks are read by `--confirm` only.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cvvbench.commloss import T_C  # noqa: E402
from cvvbench.commloss import central, plant, policies, scenarios, simulate, train  # noqa: E402

AVAIL = (1.0, 0.9, 0.7, 0.5, 0.2, 0.0)
OUTAGE_MIN = (60.0, 240.0, 1440.0)
STATIC_AGES = (0.0, 5.0, 14.0, 30.0, 60.0, 120.0, 240.0, 720.0, 1440.0, float("inf"))
STRESS = ((1.0, 60.0), (0.7, 240.0), (0.2, 1440.0))      # settings of the topology-mismatch stress test
REFERENCES = ("central_now",)                             # static only: the central optimum for the present state
LOCK_FILES = ("prereg/commloss_plan.md", "docs/COMMLOSS_DESIGN.md", "docs/COMMLOSS_STABILITY.md",
              "scripts/commloss_run.py")
LOCK_PATH = ROOT / "prereg" / "commloss_lock.json"
CERT_PATH = ROOT / "results" / "commloss_certificate.json"


def comm_grid() -> list:
    """(availability, mean outage in minutes). a = 1 and a = 0 do not depend on the outage length: one entry each."""
    out = [(1.0, OUTAGE_MIN[0])]
    out += [(a, d) for a in AVAIL[1:-1] for d in OUTAGE_MIN]
    out += [(0.0, OUTAGE_MIN[0])]
    return out


def comm_label(a: float, d: float) -> str:
    if a >= 1.0:
        return "a=1.0"
    if a <= 0.0:
        return "a=0.0"
    return f"a={a:g},D={d / 60:g}h"


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def make_task(name: str):
    """The study task: `loss` (losses and voltage limits) or a task with a reactive-power request at the substation."""
    if name == "loss":
        return None
    if name == "pcc0":
        return scenarios.Task("pcc0", mu=0.5)
    return scenarios.Task("pccreq", mu=0.5, block_min=60, amp=0.5)


def tagdir(args) -> pathlib.Path:
    base = ROOT / "results" / "commloss" / args.tag
    return base if args.task == "loss" else base / args.task


def bind(args, grid, b):
    return grid.bind(b.cfg, b.S1) if args.task == "loss" else scenarios.bind(grid, b)


def all_metrics(args, pb, q, vm, loss) -> dict:
    return plant.metrics(vm, loss) if args.task == "loss" else plant.metrics(vm, loss, parts=pb.parts(q))


def _tolist(v) -> list:
    """A tensor on any device, or an array, as a list of floats."""
    if isinstance(v, torch.Tensor):
        v = v.detach().cpu().numpy()
    return np.asarray(v, float).reshape(-1).tolist()


def outdir(args, pv: float) -> pathlib.Path:
    p = tagdir(args) / f"pv{pv:g}"
    p.mkdir(parents=True, exist_ok=True)
    return p


# ------------------------------------------------------------------------------------------------------------ lock
def tree_hash() -> dict:
    files = [ROOT / f for f in LOCK_FILES] + sorted((ROOT / "src" / "cvvbench" / "commloss").glob("*.py"))
    out = {}
    for f in files:
        out[str(f.relative_to(ROOT)).replace("\\", "/")] = hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return out


def cmd_lock(args) -> None:
    h = tree_hash()
    total = hashlib.sha256(json.dumps(h, sort_keys=True).encode()).hexdigest()
    LOCK_PATH.write_text(json.dumps(dict(locked_at=time.strftime("%Y-%m-%d %H:%M:%S"), total=total, files=h), indent=1))
    log("locked", total)
    log("record this hash in DECISION_LOG.md; any later change to plan or code invalidates the lock")


def require_lock() -> str:
    if not LOCK_PATH.exists():
        raise SystemExit("refused: no lock. Test weeks are read only after `commloss_run.py lock` (plan section on locking).")
    rec = json.loads(LOCK_PATH.read_text())
    now = tree_hash()
    changed = sorted(k for k in set(now) | set(rec["files"]) if now.get(k) != rec["files"].get(k))
    if changed:
        raise SystemExit("refused: plan or code changed after the lock: " + ", ".join(changed))
    return rec["total"]


# ----------------------------------------------------------------------------------------------------- certificate
def cmd_certificate(args) -> None:
    from cvvbench.commloss import certificate
    if CERT_PATH.exists() and not args.force:
        log("certificate file exists:", CERT_PATH)
    else:
        certificate.main([]) if _takes_argv(certificate.main) else certificate.main()
    log("uniform slope cap used by every method [MVAr per p.u.]:", slope_cap(args))


def _takes_argv(fn) -> bool:
    import inspect
    return len(inspect.signature(fn).parameters) > 0


def slope_cap(args) -> float:
    """One uniform cap for every method and both PV scales: the smallest margin-honouring cap in the certificate."""
    if args.cap is not None:
        return float(args.cap)
    if not CERT_PATH.exists():
        raise SystemExit("no certificate file; run `python scripts/commloss_run.py certificate` first")
    d = json.loads(CERT_PATH.read_text())
    caps = []
    for rec in d["pv"].values():
        u = rec["euclid"]["uniform"]
        caps.append(float(np.min(u.get("K_cap_margin", u["K_cap"]))))
    return float(min(caps))


# ---------------------------------------------------------------------------------------------------------- shared
def setup(args, pv: float, splits, allow_test: bool = False):
    grid = plant.Grid.build(args.feeder, pv, device=args.device)
    t0 = time.time()
    kw = {} if args.task == "loss" else dict(task=make_task(args.task))
    table = scenarios.Table.build(grid, splits=splits, seed=args.noise_seed, allow_test=allow_test, **kw)
    log(f"pv {pv:g}: central table for {splits} ready ({time.time() - t0:.0f} s, rows {len(table.k)})")
    return grid, table


def mixture_batch(args, table, grid, gen, split: str, per_setting: int, allow_test: bool = False):
    """One batch: `per_setting` samples from every communication setting of the grid (the training mixture)."""
    parts = [scenarios.draw(table, grid, per_setting, gen, split, ages=scenarios.age_sampler(a, d),
                            allow_test=allow_test) for a, d in comm_grid()]
    kw = {}
    for f in dataclasses.fields(parts[0]):
        v = getattr(parts[0], f.name)
        many = isinstance(v, torch.Tensor) and v.ndim >= 1 and v.shape[0] == len(parts[0]) and f.name != "S"
        kw[f.name] = torch.cat([getattr(b, f.name) for b in parts], 0) if many else v
    b = scenarios.Batch(**kw)
    return b, bind(args, grid, b)


def load_policy(args, pv: float, name: str, grid, cap: float):
    pol = policies.make(name, grid.S.cpu(), cap)
    f = outdir(args, pv) / "policies" / f"{name}.pt"
    if pol.n_params() > 0:
        if not f.exists():
            raise SystemExit(f"policy {name} not trained for pv {pv:g}: run the train step first")
        pol.load_state_dict(torch.load(f, map_location="cpu"))
    return pol.to(grid.device).eval()


# ----------------------------------------------------------------------------------------------------------- train
def cmd_train(args) -> None:
    cap = slope_cap(args)
    for pv in args.pv:
        grid, table = setup(args, pv, ("train",))            # one table per split: each has its own cache file
        _, table_val = setup(args, pv, ("val",))
        out = outdir(args, pv) / "policies"
        out.mkdir(exist_ok=True)
        per = max(1, args.batch // len(comm_grid()))
        g_tr, g_va = scenarios.make_gen(101, args.seed), scenarios.make_gen(102, args.seed)
        t0 = time.time()
        pool = [mixture_batch(args, table, grid, g_tr, "train", per) for _ in range(args.pool)]
        val = [mixture_batch(args, table_val, grid, g_va, "val", per) for _ in range(args.val_batches)]
        log(f"pv {pv:g}: {len(pool)} training and {len(val)} validation batches of {len(pool[0][0])} ({time.time() - t0:.0f} s)")
        summary = {}
        for name in args.methods:
            pol = policies.make(name, grid.S.cpu(), cap).to(grid.device)
            res = train.fit(pol, pool, steps=args.steps, lr=args.lr, restarts=args.restarts, val_batches=val,
                            seed=args.seed, val_every=args.val_every, implicit=not args.unroll)
            torch.save({k: v.cpu() for k, v in res.policy.state_dict().items()}, out / f"{name}.pt")
            summary[name] = dict(n_params=res.n_params, val_costs=[float(c) for c in res.val_costs],
                                 best_restart=res.best_restart, wall_time=res.wall_time,
                                 val_residual=[float(r) for r in res.val_residual],
                                 nonfinite_steps=list(map(int, res.nonfinite_steps)), settings=res.settings,
                                 slope_bound=_tolist(res.policy.slope_bound(grid.S)),
                                 physical={k: _tolist(v) for k, v in res.policy.physical().items()})
            log(f"  {name:16s} params {res.n_params:3d}  val J {res.val_cost:.5f} MW  "
                f"(restarts {' '.join(f'{c:.5f}' for c in res.val_costs)})  {res.wall_time:.0f} s")
        (outdir(args, pv) / "train.json").write_text(json.dumps(dict(cap=cap, methods=summary, args=vars(args)),
                                                                indent=1, default=str))


# ---------------------------------------------------------------------------------------------------------- static
@torch.no_grad()
def cmd_static(args) -> None:
    split = "test" if args.confirm else "val"
    lock = require_lock() if args.confirm else None
    cap = slope_cap(args)
    for pv in args.pv:
        grid, table = setup(args, pv, (split,), allow_test=args.confirm)
        pols = {n: load_policy(args, pv, n, grid, cap) for n in args.methods}
        names = list(pols) + list(REFERENCES)
        keys = ("loss_kw", "any_viol", "bus_viol", "viol_int", "worst", "j_eval")
        if args.task != "loss":
            keys += ("q_err",)
        data = {k: np.zeros((len(names), len(STATIC_AGES), args.n_static)) for k in keys}
        resid = np.zeros((len(names), len(STATIC_AGES)))
        week = np.zeros((len(STATIC_AGES), args.n_static), int)
        for ia, age in enumerate(STATIC_AGES):
            gen = scenarios.make_gen(201, args.seed, ia)
            b = scenarios.draw(table, grid, args.n_static, gen, split, ages=scenarios.fixed_age(age),
                               allow_test=args.confirm)
            pb = bind(args, grid, b)
            week[ia] = (b.t.cpu().numpy() // 1440) // 7
            for im, n in enumerate(names):
                if n == "central_now":
                    q, vm, loss = central.optimum(pb, b.qmax1)
                else:
                    eq = train.implicit_equilibrium(pols[n], pb, b)
                    q, vm, loss = eq.q, eq.vm_all, eq.loss_mw
                    resid[im, ia] = float(eq.residual.max())
                mt = all_metrics(args, pb, q, vm, loss)
                for k in keys:
                    data[k][im, ia] = mt[k].cpu().numpy()
            log(f"pv {pv:g} age {age:g}: " + "  ".join(f"{n}={data['j_eval'][i, ia].mean() * 1e3:.2f}" for i, n in enumerate(names)))
        np.savez_compressed(outdir(args, pv) / f"static_{split}.npz", names=np.array(names), ages=np.array(STATIC_AGES),
                            week=week, resid=resid, lock=str(lock), **data)


# --------------------------------------------------------------------------------------------------------- rollout
def _links(settings, n_traj: int, n_steps: int, key: tuple) -> list:
    out = []
    for i, (a, d) in enumerate(settings):
        up = scenarios.link_chain(a, d, 0.0, n_steps=n_steps, n_traj=n_traj, n_der=6, gen=scenarios.make_gen(*key, i))
        if a > 0:
            up[0] = True                                     # the system starts with a command (design section 6)
        out.append(up)
    return out


@torch.no_grad()
def cmd_rollout(args) -> None:
    split = "test" if args.confirm else "val"
    lock = require_lock() if args.confirm else None
    cap = slope_cap(args)
    weeks = scenarios.weeks_of(split)
    if args.weeks:
        weeks = weeks[:args.weeks]
    for pv in args.pv:
        grid, table = setup(args, pv, (split,), allow_test=args.confirm)
        task = make_task(args.task)
        skw = {} if task is None else dict(task=task)
        stream = scenarios.stream(grid, weeks=weeks, seed=args.noise_seed, allow_test=args.confirm, **skw)
        n_steps = stream["S"].shape[1] // T_C
        cfgs = np.arange(grid.n_cfg)
        main = simulate.build_trajectories(len(weeks), cfgs, _links(comm_grid(), len(weeks) * len(cfgs), n_steps,
                                                                    (301, args.seed)))
        stress = simulate.build_trajectories(len(weeks), cfgs[1:], _links(STRESS, len(weeks) * (len(cfgs) - 1), n_steps,
                                                                           (302, args.seed)), cfg_cmd=0)
        for label, traj, settings in (("main", main, comm_grid()), ("stress", stress, STRESS)):
            if label == "stress" and args.no_stress:
                continue
            res = {}
            for n in args.methods:
                t0 = time.time()
                pol = load_policy(args, pv, n, grid, cap)
                r = simulate.per_unit(simulate.rollout(pol, grid, table, stream, traj, device=args.device,
                                                       mu=0.0 if task is None else task.mu))
                res[n] = r
                log(f"pv {pv:g} {label:6s} {n:16s} J_eval {r['j_eval'].mean() * 1e3:8.3f} kW  loss {r['loss_kw'].mean():7.3f} kW  "
                    f"any-viol {100 * r['any_viol'].mean():6.3f} %  ({time.time() - t0:.0f} s, B={len(traj)})")
            keys = sorted(next(iter(res.values())))
            np.savez_compressed(outdir(args, pv) / f"rollout_{label}_{split}.npz", names=np.array(list(res)),
                                week=weeks[traj.week], cfg_true=traj.cfg_true, cfg_cmd=traj.cfg_cmd, group=traj.group,
                                settings=np.array(settings), lock=str(lock),
                                **{k: np.stack([res[n][k] for n in res]) for k in keys})


# ---------------------------------------------------------------------------------------------------------- report
def _holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj


def _boot_p(d: np.ndarray, blocks: np.ndarray, seed: int = 0, n_boot: int = 10000) -> float:
    """Two-sided bootstrap p-value of mean(d) = 0, resampling whole blocks, centred under the null."""
    labels = np.unique(blocks)
    sums = np.array([d[blocks == l].sum() for l in labels]); cnts = np.array([(blocks == l).sum() for l in labels], float)
    rng = np.random.default_rng(np.random.SeedSequence([20261230, 78, seed]))
    pick = rng.integers(0, len(labels), size=(n_boot, len(labels)))
    boot = sums[pick].sum(1) / cnts[pick].sum(1) - d.mean()
    return float((1 + (np.abs(boot) >= abs(d.mean())).sum()) / (n_boot + 1))


def _fmt(x: float, unit: float = 1.0, nd: int = 2) -> str:
    return f"{x * unit:.{nd}f}"


def _table(lines, header, rows) -> None:
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "---|" * len(header))
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    lines.append("")


def cmd_report(args) -> None:
    split = "test" if args.confirm else "val"
    prop = policies.PROPOSED[0]
    base = [n for n in policies.ALL_BASELINES]
    lines = [f"# Intermittent-communication study: results on {split} weeks (tag `{args.tag}`, task `{args.task}`)", "",
             "Exploratory unless the split is `test` and the lock hash is given. Intervals: 95 %, paired, resampling whole "
             "weeks. Negative difference = the proposed rule is better (lower).", ""]
    out_json = {}
    for pv in args.pv:
        d = outdir(args, pv)
        lines.append(f"## PV scale {pv:g}")
        lines.append("")
        f = d / f"static_{split}.npz"
        if f.exists():
            z = np.load(f, allow_pickle=False)
            names = [str(n) for n in z["names"]]
            lines.append(f"### By command age (static fixed point, J_eval in kW; lock: {z['lock']})")
            lines.append("")
            ages = z["ages"]
            _table(lines, ["method"] + [("never" if not np.isfinite(a) else f"{a:g} min") for a in ages],
                   [[n] + [_fmt(z["j_eval"][i, ia].mean(), 1e3) for ia in range(len(ages))] for i, n in enumerate(names)])
            lines.append("Share of snapshots with any bus outside the limits (%):")
            lines.append("")
            _table(lines, ["method"] + [("never" if not np.isfinite(a) else f"{a:g} min") for a in ages],
                   [[n] + [_fmt(z["any_viol"][i, ia].mean(), 100) for ia in range(len(ages))] for i, n in enumerate(names)])
            if prop in names:
                rows = []
                for ia, a in enumerate(ages):
                    cand = [n for n in base if n in names]
                    best = min(cand, key=lambda n: z["j_eval"][names.index(n), ia].mean())
                    r = simulate.paired_bootstrap(z["j_eval"][names.index(prop), ia], z["j_eval"][names.index(best), ia],
                                                  z["week"][ia])
                    rows.append([("never" if not np.isfinite(a) else f"{a:g} min"), best, _fmt(r["diff"], 1e3, 3),
                                 f"[{_fmt(r['lo'], 1e3, 3)}, {_fmt(r['hi'], 1e3, 3)}]"])
                lines.append(f"`{prop}` minus the best baseline at each age (J_eval, kW; the best baseline is picked on the "
                             "same data, which favours the baseline):")
                lines.append("")
                _table(lines, ["age", "best baseline", "difference", "95 % interval"], rows)
        for label in ("main", "stress"):
            f = d / f"rollout_{label}_{split}.npz"
            if not f.exists():
                continue
            z = np.load(f, allow_pickle=False)
            names = [str(n) for n in z["names"]]
            settings = z["settings"]
            lines.append(f"### Week-long runs, {label} condition (lock: {z['lock']})")
            lines.append("")
            if "q_err2" in z:
                lines.append("RMS error of the reactive-power exchange at the substation (MVAr):")
                lines.append("")
                _table(lines, ["method"] + [comm_label(*s) for s in settings] + ["all"],
                       [[n] + [_fmt(np.sqrt(z["q_err2"][i][z["group"] == g].mean()), 1.0, 4) for g in range(len(settings))]
                        + [_fmt(np.sqrt(z["q_err2"][i].mean()), 1.0, 4)] for i, n in enumerate(names)])
            for key, unit, nd, title in (("j_eval", 1e3, 2, "J_eval (kW)"), ("loss_kw", 1.0, 2, "losses (kW)"),
                                         ("any_viol", 100.0, 3, "minutes with any bus outside limits (%)"),
                                         ("worst", 1.0, 4, "largest voltage excess (p.u.), mean over trajectories")):
                lines.append(f"{title}:")
                lines.append("")
                _table(lines, ["method"] + [comm_label(*s) for s in settings] + ["all"],
                       [[n] + [_fmt(z[key][i][z["group"] == g].mean(), unit, nd) for g in range(len(settings))]
                        + [_fmt(z[key][i].mean(), unit, nd)] for i, n in enumerate(names)])
            if prop in names:
                ip = names.index(prop)
                rows, pvals, recs = [], [], []
                for n in names:
                    if n == prop:
                        continue
                    i = names.index(n)
                    rj = simulate.paired_bootstrap(z["j_eval"][ip], z["j_eval"][i], z["week"])
                    rl = simulate.paired_bootstrap(z["loss_kw"][ip], z["loss_kw"][i], z["week"])
                    rv = simulate.paired_bootstrap(z["any_viol"][ip], z["any_viol"][i], z["week"])
                    p = _boot_p(z["j_eval"][ip] - z["j_eval"][i], z["week"])
                    pvals.append(p); recs.append((n, rj, rl, rv))
                adj = _holm(np.array(pvals)) if pvals else []
                for (n, rj, rl, rv), p in zip(recs, adj):
                    rows.append([n, f"{_fmt(rj['diff'], 1e3, 3)} [{_fmt(rj['lo'], 1e3, 3)}, {_fmt(rj['hi'], 1e3, 3)}]",
                                 f"{_fmt(rl['diff'], 1, 3)} [{_fmt(rl['lo'], 1, 3)}, {_fmt(rl['hi'], 1, 3)}]",
                                 f"{_fmt(rv['diff'], 100, 3)} [{_fmt(rv['lo'], 100, 3)}, {_fmt(rv['hi'], 100, 3)}]", f"{p:.4f}"])
                    out_json[f"pv{pv:g}/{label}/{n}"] = dict(j_eval=rj, loss_kw=rl, any_viol=rv, p_holm=float(p))
                lines.append(f"`{prop}` minus each other method, all settings pooled ({rj['n_blocks']} weeks as blocks; "
                             "Holm-adjusted bootstrap p for J_eval):")
                lines.append("")
                _table(lines, ["other method", "J_eval, kW", "losses, kW", "any-violation, % points", "p (Holm)"], rows)
                rows = []
                for g, s in enumerate(settings):
                    m = z["group"] == g
                    cand = [n for n in base if n in names]
                    best = min(cand, key=lambda n: z["j_eval"][names.index(n)][m].mean())
                    r = simulate.paired_bootstrap(z["j_eval"][ip][m], z["j_eval"][names.index(best)][m], z["week"][m])
                    rows.append([comm_label(*s), best, _fmt(r["diff"], 1e3, 3), f"[{_fmt(r['lo'], 1e3, 3)}, {_fmt(r['hi'], 1e3, 3)}]"])
                    out_json[f"pv{pv:g}/{label}/best@{comm_label(*s)}"] = dict(best=best, **r)
                lines.append(f"`{prop}` minus the best baseline of each setting (J_eval, kW; best picked on the same data):")
                lines.append("")
                _table(lines, ["setting", "best baseline", "difference", "95 % interval"], rows)
    rep = tagdir(args) / f"report_{split}.md"
    rep.write_text("\n".join(lines), encoding="utf-8")
    rep.with_suffix(".json").write_text(json.dumps(out_json, indent=1))
    log("report written:", rep)


# ------------------------------------------------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("certificate", "train", "static", "rollout", "report", "all", "lock"))
    ap.add_argument("--tag", default="dev")
    ap.add_argument("--feeder", default="case33bw")
    ap.add_argument("--task", default="loss", choices=("loss", "pcc0", "pccreq"),
                    help="loss: losses and voltage limits; pcc0: plus zero reactive-power exchange at the substation; "
                         "pccreq: plus an hourly reactive-power request at the substation")
    ap.add_argument("--pv", type=float, nargs="+", default=[1.0, 1.5])
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--methods", nargs="+", default=list(policies.ALL_METHODS))
    ap.add_argument("--seed", type=int, default=0, help="seed of batches, restarts and link realisations")
    ap.add_argument("--noise-seed", type=int, default=0, help="realisation of the load and PV noise")
    ap.add_argument("--cap", type=float, default=None, help="override the slope cap (MVAr per p.u.); default: certificate")
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--restarts", type=int, default=4)
    ap.add_argument("--lr", type=float, default=0.03)
    ap.add_argument("--batch", type=int, default=448)
    ap.add_argument("--unroll", action="store_true", help="differentiate through 60 unrolled steps (slow; a check)")
    ap.add_argument("--pool", type=int, default=50, help="number of pre-drawn training batches (cycled)")
    ap.add_argument("--val-batches", type=int, default=8)
    ap.add_argument("--val-every", type=int, default=50)
    ap.add_argument("--n-static", type=int, default=3000)
    ap.add_argument("--weeks", type=int, default=0, help="use only the first N weeks of the split (quick checks)")
    ap.add_argument("--no-stress", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--confirm", action="store_true", help="read TEST weeks; needs a valid lock")
    args = ap.parse_args()
    torch.set_default_dtype(torch.float64)
    if args.cmd == "all":
        if args.confirm:
            raise SystemExit("run static, rollout and report separately with --confirm")
        for c in (cmd_certificate, cmd_train, cmd_static, cmd_rollout, cmd_report):
            c(args)
        return
    dict(certificate=cmd_certificate, train=cmd_train, static=cmd_static, rollout=cmd_rollout, report=cmd_report,
         lock=cmd_lock)[args.cmd](args)


if __name__ == "__main__":
    main()
