#!/usr/bin/env python
"""Volt/VAR optimisation under intermittent communication: one entry point (docs/COMMLOSS_DESIGN.md).

    python scripts/commloss_run.py certificate                 # slope caps (CPU, about 6 min, once)
    python scripts/commloss_run.py train   --tag dev           # every method, equal budget
    python scripts/commloss_run.py static  --tag dev           # by command age, validation weeks
    python scripts/commloss_run.py rollout --tag dev           # minute-by-minute weeks, validation weeks
    python scripts/commloss_run.py report  --tag dev           # tables with paired intervals
    python scripts/commloss_run.py all     --tag dev           # the five steps above in order
    python scripts/commloss_run.py lock --check --tag full     # what still stands in the way of the lock (writes nothing)
    python scripts/commloss_run.py lock --tag full             # hash plan, code, tests and trained parameter files
    python scripts/commloss_run.py static  --tag full --confirm    # TEST weeks, once; refuses without a valid lock
    python scripts/commloss_run.py rollout --tag full --confirm

Add `--device cuda` on a GPU machine. Results go to results/commloss/<tag>/ (git-ignored).
Development runs read training and validation weeks only. Test weeks are read by `--confirm` only.
`--add` keeps the methods already stored under the tag and computes the missing ones only; it also continues a run that
was cut off. Without it a step starts from zero and replaces what is stored. `scripts/commloss_full.sh` uses it.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import pathlib
import subprocess
import sys
import time

import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cvvbench.commloss import T_C  # noqa: E402
from cvvbench.commloss import analysis, central, plant, policies, scenarios, simulate, train  # noqa: E402
from cvvbench.commloss import lock as locking  # noqa: E402

AVAIL = (1.0, 0.9, 0.7, 0.5, 0.2, 0.0)
OUTAGE_MIN = (60.0, 240.0, 1440.0)
STATIC_AGES = (0.0, 5.0, 14.0, 30.0, 60.0, 120.0, 240.0, 720.0, 1440.0, float("inf"))
STRESS = ((1.0, 60.0), (0.7, 240.0), (0.2, 1440.0))      # settings of the topology-mismatch stress test
COMMON = ((0.9, 240.0), (0.7, 240.0), (0.5, 240.0), (0.2, 240.0), (0.2, 1440.0))   # all six links fail together
CONDITIONS = ("main", "stress", "common")
CHECK_METHOD = "hold"                                     # recomputed when methods are added to a stored file
REFERENCES = ("central_now",)                             # static only: the central optimum for the present state
CERT_PATH = ROOT / "results" / "commloss_certificate.json"           # main() sets the file of the chosen feeder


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


def save_npz(path: pathlib.Path, **arrays) -> None:
    """Write to a temporary file first, so that a power cut never leaves half a file under the final name."""
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def save_text(path: pathlib.Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def outdir(args, pv: float) -> pathlib.Path:
    p = tagdir(args) / f"pv{pv:g}"
    p.mkdir(parents=True, exist_ok=True)
    return p


# ------------------------------------------------------------------------------------------------------------ lock
def run_settings(args, tasks) -> dict:
    """Everything the confirmatory run depends on besides files (compared with the lock)."""
    return dict(tag=args.tag, tasks=sorted(tasks), feeder=args.feeder, pv=[float(x) for x in args.pv],
                methods=list(args.methods), seed=args.seed, noise_seed=args.noise_seed, eval_seeds=args.eval_seeds,
                n_static=args.n_static, cap=args.cap, weeks=args.weeks, no_stress=args.no_stress)


def cmd_lock(args) -> None:
    settings = analysis.load_settings(ROOT)
    run = run_settings(args, settings.get("primary_tasks") or [args.task])
    bad = locking.problems(ROOT, run, settings)
    for b in bad:
        log("open:", b)
    if args.check:
        log("nothing written.", "The study can be locked." if not bad else f"{len(bad)} point(s) open.")
        return
    if bad:
        raise SystemExit("refused: the study cannot be locked yet")
    log("running the tests of the study ...")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", *sorted(map(str, (ROOT / "tests").glob("test_commloss_*.py")))],
                       cwd=ROOT, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("refused: the tests do not pass\n" + r.stdout[-2000:])
    rec = locking.write(ROOT, run, amend=args.amend)
    log("locked", rec["total"])
    log("record this hash in DECISION_LOG.md and commit prereg/commloss_lock.json before the confirmatory run")


def confirm_lock(args) -> dict | None:
    return locking.check(ROOT, run_settings(args, [args.task]), args.task,
                         part=args.cmd in ("static", "rollout")) if args.confirm else None


def step_name(args, pv: float, what: str) -> str:
    return f"{args.task}/pv{pv:g}/{what}"


# ----------------------------------------------------------------------------------------------------- certificate
def cmd_certificate(args) -> None:
    from cvvbench.commloss import certificate
    if CERT_PATH.exists() and not args.force:
        log("certificate file exists:", CERT_PATH)
    else:
        certificate.main(["--feeder", args.feeder])
    log("uniform slope cap used by every method [MVAr per p.u.]:", slope_cap(args))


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
TRAIN_KEYS = ("steps", "restarts", "lr", "batch", "pool", "val_batches", "val_every", "seed", "noise_seed", "unroll", "feeder")


def stored_training(args, pv: float, cap: float) -> dict:
    """Methods already trained under this tag with the same settings ({} without --add)."""
    f = outdir(args, pv) / "train.json"
    if not args.add or not f.exists():
        return {}
    d = json.loads(f.read_text())
    now = vars(args)
    diff = [k for k in TRAIN_KEYS if k in d["args"] and d["args"][k] != now[k]]
    if diff or abs(d["cap"] - cap) > 1e-12 * cap:
        raise SystemExit(f"--add: {f} was trained with other settings ({', '.join(diff) or 'slope cap'}); use another --tag")
    pol = outdir(args, pv) / "policies"
    return {n: r for n, r in d["methods"].items() if (pol / f"{n}.pt").exists()}


def fit_problems(methods: dict) -> list:
    return analysis.fit_check({n: min(r["val_costs"]) for n, r in methods.items()})


def cmd_train(args) -> None:
    if args.confirm:
        raise SystemExit("refused: nothing is trained on test weeks")
    cap = slope_cap(args)
    for pv in args.pv:
        summary = stored_training(args, pv, cap)
        todo = [n for n in args.methods if n not in summary]
        if summary:
            log(f"pv {pv:g}: kept {len(summary)} trained method(s); to train: {' '.join(todo) or 'none'}")
        if not todo:
            continue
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
        for name in todo:
            pol = policies.make(name, grid.S.cpu(), cap).to(grid.device)
            res = train.fit(pol, pool, steps=args.steps, lr=args.lr, restarts=args.restarts, val_batches=val,
                            seed=args.seed, val_every=args.val_every, implicit=not args.unroll)
            torch.save({k: v.cpu() for k, v in res.policy.state_dict().items()}, out / f"{name}.tmp")
            os.replace(out / f"{name}.tmp", out / f"{name}.pt")
            summary[name] = dict(n_params=res.n_params, val_costs=[float(c) for c in res.val_costs],
                                 best_restart=res.best_restart, wall_time=res.wall_time,
                                 val_residual=[float(r) for r in res.val_residual],
                                 val_curve=[[(int(a), float(c)) for a, c in cv] for cv in res.val_curve],
                                 nonfinite_steps=list(map(int, res.nonfinite_steps)), settings=res.settings,
                                 slope_bound=_tolist(res.policy.slope_bound(grid.S)),
                                 physical={k: _tolist(v) for k, v in res.policy.physical().items()})
            log(f"  {name:16s} params {res.n_params:3d}  val J {res.val_cost:.5f} MW  "
                f"(restarts {' '.join(f'{c:.5f}' for c in res.val_costs)})  {res.wall_time:.0f} s")
            save_text(outdir(args, pv) / "train.json",             # after every method: a cut run loses one method
                      json.dumps(dict(cap=cap, methods=summary, args=vars(args)), indent=1, default=str))
        for sp, gen, x in fit_problems(summary):
            log(f"  UNDER-FITTED: {gen} is {100 * x:.1f} % worse than its special case {sp}; do not compare it before a refit")


# ---------------------------------------------------------------------------------------------------------- static
@torch.no_grad()
def cmd_static(args) -> None:
    split = "test" if args.confirm else "val"
    rec = confirm_lock(args)
    lock = rec["total"] if rec else None
    cap = slope_cap(args)
    for pv in args.pv:
        if rec:
            log("confirmatory step", step_name(args, pv, "static"), "attempt", locking.begin(ROOT, rec, step_name(args, pv, "static")))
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
        f = outdir(args, pv) / f"static_{split}.npz"
        save_npz(f, names=np.array(names), ages=np.array(STATIC_AGES), week=week, resid=resid, lock=str(lock), **data)
        if rec:
            locking.finish(ROOT, rec, step_name(args, pv, "static"), f)


# --------------------------------------------------------------------------------------------------------- rollout
def _links(settings, n_traj: int, n_steps: int, key: tuple, common: float = 0.0, n_der: int = 6) -> list:
    out = []
    for i, (a, d) in enumerate(settings):
        up = scenarios.link_chain(a, d, common, n_steps=n_steps, n_traj=n_traj, n_der=n_der,
                                  gen=scenarios.make_gen(*key, i))
        if a > 0:
            up[0] = True                                     # the system starts with a command (design section 6)
        out.append(up)
    return out


def rollout_file(args, pv: float, label: str, split: str, s: int) -> pathlib.Path:
    """Seed 0 keeps the plain name; further evaluation seeds get a suffix."""
    return outdir(args, pv) / f"rollout_{label}_{split}{'' if s == 0 else f'_s{s}'}.npz"


def _stored(f: pathlib.Path) -> dict:
    with np.load(f, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def _policy_ids(args, pv: float, names) -> dict:
    d = outdir(args, pv) / "policies"
    return {n: locking.sha(d / f"{n}.pt") if (d / f"{n}.pt").exists() else "-" for n in names}


def _keep(args, pv, f: pathlib.Path, base: dict, ids: dict) -> dict:
    """Results in file f that still hold for this run: {method: {metric: values}}. The trajectories must be identical
    and the parameter file must be the one that was evaluated (files written before this check existed: the parameter
    file must not be newer than the results)."""
    if not f.exists():
        return {}
    z = _stored(f)
    for k, v in base.items():
        if k not in z or not np.array_equal(z[k], v):
            return {}
    old = json.loads(str(z["policy_ids"])) if "policy_ids" in z else None
    keep, names = {}, [str(n) for n in z["names"]]
    pol = outdir(args, pv) / "policies"
    for i, n in enumerate(names):
        p = pol / f"{n}.pt"
        same = old.get(n) == ids.get(n) if old is not None else (not p.exists() or p.stat().st_mtime <= f.stat().st_mtime)
        if same:
            keep[n] = {k: v[i] for k, v in z.items() if k not in base and np.ndim(v) >= 2 and len(v) == len(names)}
    return keep


@torch.no_grad()
def cmd_rollout(args) -> None:
    split = "test" if args.confirm else "val"
    rec = confirm_lock(args)
    lock = rec["total"] if rec else None
    cap = slope_cap(args)
    weeks = scenarios.weeks_of(split)
    if args.weeks:
        weeks = weeks[:args.weeks]
    task = make_task(args.task)
    mu = 0.0 if task is None else task.mu
    for pv in args.pv:
        ids = _policy_ids(args, pv, args.methods)
        for s in range(args.eval_seeds):
            grid = table = stream = None
            g0 = plant.Grid.build(args.feeder, pv)
            n_cfg, n_der, n_steps = g0.n_cfg, g0.n_der, scenarios.WEEK_MIN // T_C
            cfgs, sk = np.arange(n_cfg), (() if s == 0 else (s,))        # seed 0 = the realisation of earlier runs
            nw = len(weeks)
            L = lambda st, n, stream_id, common=0.0: _links(st, n, n_steps, (stream_id, args.seed, *sk), common, n_der)
            plan = dict(main=(simulate.build_trajectories(nw, cfgs, L(comm_grid(), nw * n_cfg, 301)), comm_grid()))
            if not args.no_stress:
                plan["stress"] = (simulate.build_trajectories(nw, cfgs[1:], L(STRESS, nw * (n_cfg - 1), 302), cfg_cmd=0), STRESS)
                plan["common"] = (simulate.build_trajectories(nw, cfgs, L(COMMON, nw * n_cfg, 303, 1.0)), COMMON)
            for label, (traj, settings) in plan.items():
                f = rollout_file(args, pv, label, split, s)
                part = f.with_name(f.stem + ".part.npz")
                step = step_name(args, pv, f"{label}/s{s}")
                if rec and locking.finished(ROOT, rec, step):
                    log("confirmatory step", step, "already finished, not run again")
                    continue
                base = dict(week=weeks[traj.week], cfg_true=traj.cfg_true, cfg_cmd=traj.cfg_cmd, group=traj.group,
                            settings=np.array(settings, float))
                src = part if part.exists() and (args.add or rec) else f if args.add and not rec else None
                res = {} if src is None else _keep(args, pv, src, base, ids)
                if rec and res and str(_stored(src)["lock"]) != str(lock):
                    res = {}
                todo = [n for n in args.methods if n not in res]
                if src == f and res and not todo:
                    log(f"pv {pv:g} {label} seed {s}: complete, nothing to do")
                    continue
                if rec:
                    log("confirmatory step", step, "attempt", locking.begin(ROOT, rec, step))
                if stream is None:
                    ns = argparse.Namespace(**{**vars(args), "noise_seed": args.noise_seed + s})
                    grid, table = setup(ns, pv, (split,), allow_test=args.confirm)
                    skw = {} if task is None else dict(task=task)
                    stream = scenarios.stream(grid, weeks=weeks, seed=ns.noise_seed, allow_test=args.confirm, **skw)

                def run_one(n):
                    t0 = time.time()
                    r = simulate.per_unit(simulate.rollout(load_policy(args, pv, n, grid, cap), grid, table, stream, traj,
                                                           device=args.device, mu=mu))
                    log(f"pv {pv:g} {label:6s} s{s} {n:16s} J_eval {r['j_eval'].mean() * 1e3:8.3f} kW  loss "
                        f"{r['loss_kw'].mean():7.3f} kW  any-viol {100 * r['any_viol'].mean():6.3f} %  "
                        f"({time.time() - t0:.0f} s, B={len(traj)})")
                    return r

                if res and CHECK_METHOD in res and todo:           # same code and same inputs as the stored results?
                    r = run_one(CHECK_METHOD)
                    if not np.allclose(r["j_eval"], res[CHECK_METHOD]["j_eval"], rtol=1e-6, atol=1e-12):
                        raise SystemExit(f"--add: `{CHECK_METHOD}` recomputed differs from {src}: the stored results come "
                                         "from another code or data state. Run without --add or use another --tag.")
                    res[CHECK_METHOD] = r
                ref_j = simulate.optimum_reference(grid, table, stream, traj, mu=mu)

                def store(path):
                    names = [n for n in policies.ALL_METHODS if n in res]
                    keys = sorted(set.intersection(*(set(res[n]) for n in names)) - {"ref_j_eval"})
                    save_npz(path, names=np.array(names), lock=str(lock), eval_seed=s, noise_seed=args.noise_seed + s,
                             policy_ids=json.dumps({n: ids.get(n, "-") for n in names}), **base,
                             ref_j_eval=np.tile(ref_j, (len(names), 1)),
                             **{k: np.stack([res[n][k] for n in names]) for k in keys})

                for n in todo:
                    res[n] = run_one(n)
                    store(part)
                store(f)
                part.unlink(missing_ok=True)
                if rec:
                    locking.finish(ROOT, rec, step, f)


# ---------------------------------------------------------------------------------------------------------- report
def _fmt(x: float, unit: float = 1.0, nd: int = 2) -> str:
    return f"{x * unit:.{nd}f}"


def _table(lines, header, rows) -> None:
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "---|" * len(header))
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    lines.append("")


def _ci(lo: float, hi: float, nd: int) -> str:
    return f"[{lo:.{nd}f}, {hi:.{nd}f}]"


def _delta_text(delta: dict) -> str:
    return ", ".join(f"{analysis.TITLES[e]} " + ("not set" if v is None else f"{v:g} {analysis.UNIT_NAMES[e]}")
                     for e, v in delta.items())


def _comparison_rows(r: dict, keys) -> list:
    rows = []
    for k in keys:
        c = r[k]
        n, e = k.split("/") if "/" in k else (k, "j_eval")
        nd = 4 if e == "q_abs_err" else 3
        rows.append([n, f"{analysis.TITLES[e]}, {analysis.UNIT_NAMES[e]}", f"{c['diff']:.{nd}f}", f"{c['percent']:.1f} %",
                     _ci(c["lo"], c["hi"], nd), _ci(c["t_lo"], c["t_hi"], nd), f"{c['weeks_better']}/{c['n_weeks']}",
                     f"{c['p_holm']:.4f}", c["verdict"], {None: "not set", True: "yes", False: "no"}[c["not_worse"]]])
    return rows


def _study_section(lines, d: dict, proposed: str, args, delta: dict) -> dict:
    """The analysis of the plan (sections 7.2, 7.3 and 10) on the pooled main condition."""
    base = list(policies.ALL_BASELINES)
    abl = [n for n in policies.PROPOSED + policies.ABLATIONS if n != proposed]
    r = analysis.primary(d, proposed, base, abl, args.task, delta)
    head = ["other method", "endpoint", "difference", "relative", "95 % bootstrap", "95 % t (weeks)", "weeks better",
            "p (Holm)", "verdict", "not worse"]
    lines += [f"## Primary comparison (`{proposed}` minus each other method)", "",
              f"Primary set of the plan: {r['n_cells']} cells (availability strictly between 0 and 1, all outage durations "
              f"and topologies, PV scale {' and '.join(f'{x:g}' for x in r['pv'])}), {r['n_weeks']} weeks, {r['n_seeds']} "
              "seed(s). Negative = the proposed rule is better. Holm family: all rows of this table. Smallest effect of "
              f"interest: {_delta_text(delta)}.", ""]
    miss = [n for n in base if n not in d["names"]]
    if miss:
        lines += ["**Not in the stored results, so this comparison is incomplete: " + ", ".join(miss) + ".**", ""]
    if d["dropped"]:
        lines += ["Left out because not every file holds them: " + ", ".join(d["dropped"]) + ".", ""]
    if r["comparisons"]:
        _table(lines, head, _comparison_rows(r["comparisons"], r["comparisons"]))
        _table(lines, ["baseline", f"`{proposed}` on the physical endpoints (plan 7.2)"], [[n, v] for n, v in r["dominance"].items()])
    if r["ablation_comparisons"]:
        lines += ["Ablations (second Holm family, J_eval):", ""]
        _table(lines, head, _comparison_rows(r["ablation_comparisons"], r["ablation_comparisons"]))
    pc = analysis.per_cell(d, proposed, base)
    lines += [f"Cells of the primary set ({pc['n_primary']}): where each method has the lowest J_eval, and where a baseline "
              "is below the proposed rule.", ""]
    _table(lines, ["method", "lowest in cells", "below the proposed rule in cells"],
           [[n, str(pc["lowest_counts"][n]), "-" if n == proposed else str(pc["below_proposed"][n])] for n in pc["names"]])
    out = dict(primary=r, per_cell=dict(lowest_counts=pc["lowest_counts"], below_proposed=pc["below_proposed"], cells=[
        dict(pv=float(c[0]), setting=comm_label(*d["settings"][int(c[1])]), topology=int(c[2]), primary=bool(q), lowest=lo,
             j_eval_kw={n: float(pc["j_eval"][i, k]) for i, n in enumerate(pc["names"])})
        for k, (c, q, lo) in enumerate(zip(pc["cells"], pc["primary"], pc["lowest"]))]))
    if "hold" in d["names"]:
        out["room"] = analysis.room(d)
        lines += ["What an unreliable link costs: J_eval at availability 0.7 or lower minus the always connected controller "
                  "(`hold` at availability 1), kW:", ""]
        _table(lines, ["method", "extra cost", "95 % bootstrap", "95 % t (weeks)"],
               [[n, f"{x['diff']:.2f}", _ci(x["lo"], x["hi"], 2), _ci(x["t_lo"], x["t_hi"], 2)] for n, x in out["room"].items()])
    g = analysis.gap_closure(d, proposed, base)
    if g:
        out["gap"] = g
        lines += [f"Distance to the central optimum at every command instant ({g['optimum_mean']:.2f} kW): best baseline "
                  f"`{g['best_baseline']}` {g['best_mean']:.2f} kW, `{proposed}` {g['proposed_mean']:.2f} kW; the proposed "
                  f"rule closes {g['closed_percent']:.0f} % of the remaining gap of {g['gap']:.2f} kW.", ""]
    return out


def _age_section(lines, zs: list) -> dict:
    """Mean J_eval by age of the last command under common-mode outage (every inverter then has the same age)."""
    names = [n for n in policies.ALL_METHODS if all(n in [str(x) for x in z["names"]] for z in zs)]
    e = list(simulate.AGE_BINS)
    lab = [f"{a:g} to {b:g} min" for a, b in zip(e[:-1], e[1:])] + [f"{e[-1]:g} min or more"]
    J = np.zeros((len(names), len(e))); N = np.zeros_like(J)
    for z in zs:
        nl = [str(x) for x in z["names"]]
        for i, n in enumerate(names):
            J[i] += z["age_j"][nl.index(n)].sum(0); N[i] += z["age_minutes"][nl.index(n)].sum(0)
    M = np.divide(J, N, out=np.full_like(J, np.nan), where=N > 0) * 1e3
    lines += ["Mean J_eval (kW) by age of the last command:", ""]
    _table(lines, ["method"] + lab, [[n] + ["-" if np.isnan(x) else f"{x:.2f}" for x in M[i]] for i, n in enumerate(names)])
    return dict(bins=lab, j_eval_kw={n: [None if np.isnan(x) else float(x) for x in M[i]] for i, n in enumerate(names)})


def cmd_report(args) -> None:
    split = "test" if args.confirm else "val"
    settings = analysis.load_settings(ROOT)
    rec = confirm_lock(args)
    if rec:
        changed = locking.verify_outputs(ROOT, rec)
        if changed:
            raise SystemExit("refused: confirmatory files changed after they were written: " + ", ".join(changed))
    prop = args.proposed or settings.get("proposed") or policies.PROPOSED[0]
    delta = analysis.delta_of(settings, args.task)
    base = [n for n in policies.ALL_BASELINES]
    lines = [f"# Intermittent-communication study: results on {split} weeks (tag `{args.tag}`, task `{args.task}`)", "",
             (f"Confirmatory run under lock `{rec['total']}`." if rec else "Development results: exploratory, not results of "
              "the study."), ""]
    out_json = dict(split=split, task=args.task, proposed=prop, lock=rec["total"] if rec else None)
    runs = {label: [] for label in CONDITIONS}
    for pv in args.pv:
        for label in CONDITIONS:
            for s in range(args.eval_seeds):
                f = rollout_file(args, pv, label, split, s)
                if f.exists():
                    runs[label].append((pv, s, _stored(f)))
    if runs["main"]:
        d = analysis.pool(runs["main"])
        if prop in d["names"] and analysis.primary_mask(d).any():
            out_json["study"] = _study_section(lines, d, prop, args, delta)
    for pv in args.pv:
        lines += [f"## PV scale {pv:g}", ""]
        f = outdir(args, pv) / "train.json"
        if f.exists():
            bad = fit_problems(json.loads(f.read_text())["methods"])
            lines += ["Fitting check (a rule must not cost more than its own special case, tolerance 0.5 % on the validation batches): "
                      + ("passed." if not bad else "**FAILED:** " + "; ".join(f"`{g}` is {100 * x:.1f} % worse than `{sp}`" for sp, g, x in bad)
                         + ". Refit before these methods are compared."), ""]
        f = outdir(args, pv) / f"static_{split}.npz"
        if f.exists():
            z = _stored(f)
            names = [str(n) for n in z["names"]]
            ages = z["ages"]
            lab = [("never" if not np.isfinite(a) else f"{a:g} min") for a in ages]
            lines += ["### By command age (static fixed point, J_eval in kW)", ""]
            _table(lines, ["method"] + lab,
                   [[n] + [_fmt(z["j_eval"][i, ia].mean(), 1e3) for ia in range(len(ages))] for i, n in enumerate(names)])
            lines += ["Share of snapshots with any bus outside the limits (%):", ""]
            _table(lines, ["method"] + lab,
                   [[n] + [_fmt(z["any_viol"][i, ia].mean(), 100) for ia in range(len(ages))] for i, n in enumerate(names)])
            if prop in names:
                rows = []
                for ia, a in enumerate(ages):
                    cand = [n for n in base if n in names]
                    best = min(cand, key=lambda n: z["j_eval"][names.index(n), ia].mean())
                    r = simulate.paired_bootstrap(z["j_eval"][names.index(prop), ia], z["j_eval"][names.index(best), ia],
                                                  z["week"][ia])
                    rows.append([lab[ia], best, _fmt(r["diff"], 1e3, 3), _ci(r["lo"] * 1e3, r["hi"] * 1e3, 3)])
                lines += [f"`{prop}` minus the best baseline at each age (J_eval, kW; the best baseline is picked on the "
                          "same data, which favours the baseline):", ""]
                _table(lines, ["age", "best baseline", "difference", "95 % interval"], rows)
        for label in CONDITIONS:
            here = [x for x in runs[label] if x[0] == pv]
            if not here:
                continue
            d = analysis.pool(here)
            names, settings_, G = d["names"], d["settings"], range(len(d["settings"]))
            lines += [f"### Week-long runs, {label} condition ({len(here)} seed(s))", ""]
            head = ["method"] + [comm_label(*s) for s in settings_]
            if "q_err2" in d:
                lines += ["RMS error of the reactive-power exchange at the substation (MVAr):", ""]
                _table(lines, head, [[n] + [_fmt(np.sqrt(d["q_err2"][i][d["group"] == g].mean()), 1.0, 4) for g in G]
                                     for i, n in enumerate(names)])
            for key, unit, nd, title in (("j_eval", 1e3, 2, "J_eval (kW)"), ("loss_kw", 1.0, 2, "losses (kW)"),
                                         ("any_viol", 100.0, 3, "minutes with any bus outside limits (%)"),
                                         ("worst", 1.0, 4, "largest voltage excess (p.u.), mean over trajectories"),
                                         ("osc", 100.0, 4, "inverter-minutes in sustained oscillation (%)")):
                if key not in d:
                    continue
                lines += [f"{title}:", ""]
                _table(lines, head, [[n] + [_fmt(d[key][i][d["group"] == g].mean(), unit, nd) for g in G]
                                     for i, n in enumerate(names)])
            if prop in names:
                ip, rows = names.index(prop), []
                for g, s in enumerate(settings_):
                    m = d["group"] == g
                    cand = [n for n in base if n in names]
                    best = min(cand, key=lambda n: d["j_eval"][names.index(n)][m].mean())
                    r = analysis.compare(d, prop, best, "j_eval", m)
                    rows.append([comm_label(*s), best, f"{r['diff']:.3f}", _ci(r["lo"], r["hi"], 3), _ci(r["t_lo"], r["t_hi"], 3)])
                    out_json[f"pv{pv:g}/{label}/best@{comm_label(*s)}"] = dict(best=best, **r)
                lines += [f"`{prop}` minus the best baseline of each setting (J_eval, kW, unadjusted; best picked on the same "
                          "data):", ""]
                _table(lines, ["setting", "best baseline", "difference", "95 % bootstrap", "95 % t (weeks)"], rows)
            if label == "common" and all("age_j" in z for _, _, z in here):
                out_json[f"pv{pv:g}/age"] = _age_section(lines, [z for _, _, z in here])
    rep = tagdir(args) / f"report_{split}.md"
    save_text(rep, "\n".join(lines))
    save_text(rep.with_suffix(".json"), json.dumps(out_json, indent=1))
    log("report written:", rep)


# ------------------------------------------------------------------------------------------------------------ main
def use_feeder(feeder: str) -> None:
    global CERT_PATH
    locking.use(feeder)
    CERT_PATH = ROOT / locking.CERT_FILE
    analysis.SETTINGS_FILE = locking.SETTINGS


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
    ap.add_argument("--eval-seeds", type=int, default=1, help="realisations of noise and outages in the week-long runs")
    ap.add_argument("--add", action="store_true", help="keep the methods already stored; compute the missing ones only")
    ap.add_argument("--proposed", default=None, choices=policies.PROPOSED + policies.ABLATIONS,
                    help="report: the rule compared with every baseline (default: prereg/commloss_analysis.json, else aware)")
    ap.add_argument("--check", action="store_true", help="lock: list what is still open and write nothing")
    ap.add_argument("--amend", default=None, metavar="REASON", help="lock: replace an existing lock (plan section 14)")
    ap.add_argument("--confirm", action="store_true", help="read TEST weeks, once; needs a valid lock")
    args = ap.parse_args()
    use_feeder(args.feeder)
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
