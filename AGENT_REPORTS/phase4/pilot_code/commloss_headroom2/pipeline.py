"""Orchestration with ONE worker pool per run: scenario sets, training, hard-constrained reference.

Training is the SAME search for every tuned rule:
  * R L-BFGS-B runs with exact gradients (start 0 = structured default; start 1 = nested warm start where a simpler
    trained rule is a special case, otherwise a perturbed default; then perturbed defaults; the last ones uniform in
    the box);
  * one differential-evolution run with a fixed population and generation count (identical number of cost evaluations
    for every rule, on a fixed subset of the training set), polished by one more L-BFGS-B run of the same length;
  * the candidate with the lowest cost on the SELECTION set is kept.
"""
import multiprocessing as mp
import pickle
import time

import numpy as np
import scipy.optimize as so
from scipy.stats import qmc

import hr2

_G = {}


def _winit(pls, shapes):
    _G.update(pls=pls, shapes=shapes)


def make_pool(pls, shapes, nproc=6):
    return mp.Pool(nproc, initializer=_winit, initargs=(pls, shapes))


def _data(path):
    if path not in _G:
        _G[path] = pickle.load(open(path, "rb"))
    return _G[path]


def _lb_task(a):
    name, capm, x0, maxit, costn, tr_path = a
    rule = hr2.make_rules(capm)[name]
    t = time.time()
    x, f, nfev = hr2.lbfgs(_G["pls"], _data(tr_path), rule, x0, hr2.COSTS[costn], maxit)
    return x, f, nfev, time.time() - t


def _de_task(a):
    name, capm, costn, pop, gens, seed, maxit, de_path, tr_path = a
    rule = hr2.make_rules(capm)[name]
    cost = hr2.COSTS[costn]
    t = time.time()
    init = qmc.LatinHypercube(rule.nx, seed=seed).random(pop)
    init[0] = rule.x_from_theta(np.tile(rule.default, (6, 1)))
    de = _data(de_path)
    r = so.differential_evolution(lambda x: hr2.rule_cost(_G["pls"], de, rule, x, cost), [(0.0, 1.0)] * rule.nx,
                                  init=init, maxiter=gens, tol=0.0, atol=0.0, polish=False, seed=seed, mutation=(0.5, 1.0),
                                  recombination=0.7, updating="immediate")
    x, f, nfev = hr2.lbfgs(_G["pls"], _data(tr_path), rule, r.x, cost, maxit)
    return x, f, nfev, time.time() - t, float(r.fun), int(r.nfev)


def _sel_task(a):
    name, capm, x, costn, sel_path = a
    rule = hr2.make_rules(capm)[name]
    return float(np.mean([hr2.rule_cost(_G["pls"], sb, rule, x, hr2.COSTS[costn], steps=150) for sb in _data(sel_path)]))


def starts(rule, R, warm, seed):
    rng = np.random.default_rng([hr2.ROOT, 7, seed])
    x_def = rule.x_from_theta(np.tile(rule.default, (6, 1)))
    pert = lambda: np.clip(x_def + 0.1 * rng.standard_normal(rule.nx), 0, 1)
    out = [x_def, rule.x_from_theta(warm) if warm is not None else pert()]
    n_uni = max(1, (R - 2) // 2) if R > 2 else 0
    while len(out) < R - n_uni:
        out.append(pert())
    while len(out) < R:
        out.append(rng.uniform(0, 1, rule.nx))
    return out[:R]


STAGES = [["droop_shared", "affine_local", "setpoint"], ["droop_local"], ["affdz_local"],
          ["aware", "aware_noage", "aware_nodrift", "aware_noanchor"]]


def warm_theta(name, best):
    """Nested warm start from already trained simpler rules (theta level). best: name -> (theta (6, 9), train cost)."""
    if name == "droop_local" and "droop_shared" in best:
        return best["droop_shared"][0]
    if name == "affdz_local" and "droop_local" in best and "affine_local" in best:
        a, b = best["droop_local"], best["affine_local"]
        return (a if a[1] <= b[1] else b)[0]
    if name.startswith("aware") and "affdz_local" in best and "setpoint" in best:
        th = best["affdz_local"][0].copy()
        th[:, 0:2] = best["setpoint"][0][:, 0:2]
        th[:, 7] = np.log(60.0); th[:, 8] = np.log(0.3)
        return th
    return None


def train_all(pool, tr_path, de_path, sel_path, capm, costn, names, R=4, maxit=100, pop=30, gens=25, best0=None, log=print):
    """Returns name -> dict(x, theta, chosen, candidates). The three paths hold pickled stacked batches (training set,
    its fixed DE subset, list of selection batches whose mean cost is the selection criterion). best0: already trained
    rules (name -> (theta, training cost)) available for nested warm starts."""
    rules = hr2.make_rules(capm)
    t0 = time.time()
    best = dict(best0 or {}); cands = {n: [] for n in names}
    de_async = {}
    for si, stage in enumerate(STAGES):
        stage = [n for n in stage if n in names]
        if not stage:
            continue
        tasks = []
        for n in stage:
            tasks += [(n, capm, x0, maxit, costn, tr_path) for x0 in starts(rules[n], R, warm_theta(n, best), hr2.TRAINED.index(n))]
        ar = pool.map_async(_lb_task, tasks, chunksize=1)
        if not de_async and gens > 0:                       # DE tasks queue behind the first stage's L-BFGS-B tasks
            de_async = {n: pool.apply_async(_de_task, ((n, capm, costn, pop, gens, 1000 + hr2.TRAINED.index(n), maxit, de_path, tr_path),))
                        for n in names}
        out = ar.get()
        for (n, *_), (x, f, nfev, dt) in zip(tasks, out):
            cands[n].append(dict(kind="lbfgs", x=x, train=f, nfev=nfev, sec=dt))
        for n in stage:
            c = min(cands[n], key=lambda c: c["train"])
            best[n] = (rules[n].theta(c["x"]), c["train"])
        log(f"  stage {stage} done {time.time() - t0:.0f}s: " + ", ".join(f"{n} {best[n][1] * 1e3:.4f}" for n in stage))
    for n, r in de_async.items():
        x, f, nfev, dt, fde, nde = r.get()
        cands[n].append(dict(kind="de+lbfgs", x=x, train=f, nfev=nfev, sec=dt, de_subset_cost=fde, de_nfev=nde))
    log(f"  DE done {time.time() - t0:.0f}s")
    tasks = [(n, capm, c["x"], costn, sel_path) for n in names for c in cands[n]]
    out = pool.map(_sel_task, tasks, chunksize=1)
    res = {}; i = 0
    for n in names:
        for c in cands[n]:
            c["sel"] = float(out[i]); i += 1
        c = min(cands[n], key=lambda c: c["sel"])
        res[n] = dict(x=c["x"], theta=rules[n].theta(c["x"]), chosen=[cc is c for cc in cands[n]].index(True), n_params=rules[n].n_params(),
                      train=c["train"], candidates=[{k: v for k, v in cc.items() if k != "x"} for cc in cands[n]])
        log(f"  {n:15s} n_par {rules[n].n_params():2d} train " + " ".join(f"{cc['train'] * 1e3:.4f}" for cc in cands[n])
            + " | sel " + " ".join(f"{cc['sel'] * 1e3:.4f}" for cc in cands[n]) + f" | chosen {res[n]['chosen']}")
    log(f"  selection done {time.time() - t0:.0f}s")
    return res


# ------------------------------------------------------------------ evaluation in the pool
def _eval_task(a):
    name, capm, x, path, key = a
    rule = hr2.make_rules(capm)[name]
    return hr2.evaluate(_G["pls"], _data(path)[key], rule, x)


def eval_many(pool, capm, path, jobs):
    """jobs: list of (rule name, x, batch key) -> list of metric dicts."""
    return pool.map(_eval_task, [(n, capm, x, path, key) for n, x, key in jobs], chunksize=1)


# ------------------------------------------------------------------ hard-constrained reference
def _hard_task(a):
    k, S0c, qmax, st, seed = a
    return hr2.hard_one(_G["pls"][k], S0c, qmax, st, seed)


def hard_refs(pool, sets):
    tasks = []
    for d in sets:
        for b in range(d["qmax"].shape[0]):
            tasks.append((d["k"], d["S0"][:, b], d["qmax"][b], [d["q0"][-1][b], d["q_pen0"][b]], d["k"] * 100000 + b))
    out = pool.map(_hard_task, tasks, chunksize=10)
    res = []; i = 0
    for d in sets:
        n = d["qmax"].shape[0]
        res.append(out[i:i + n]); i += n
    return res


# ------------------------------------------------------------------ scenario sets (one task per topology)
def _set_task(a):
    pv, split, n, k, with_refs, mismatch, mixed = a
    return hr2.make_topo(_G["pls"][0], _G["pls"][k], _G["shapes"], pv, split, n, k, with_refs, mismatch, mixed)


def build_set(pool, n_topo, pv, split, n, with_refs=False, mismatch=False, mixed=False, cache_dir=None, log=print):
    f = None
    if cache_dir is not None:
        f = cache_dir / f"set_{hr2.ROOT}_{pv}_{split}_{n}_{int(with_refs)}{int(mismatch)}{int(mixed)}.pkl"
        if f.exists():
            log(f"  set {split} pv {pv}: loaded from cache")
            return pickle.load(open(f, "rb"))
    out = pool.map(_set_task, [(pv, split, n, k, with_refs, mismatch, mixed) for k in range(n_topo)], chunksize=1)
    for d in out:
        log(f"  set {split} pv {pv} topo {d['k']}: n={n} cmd iters {d['cmd_iters']} max last QP step {d['cmd_pg']:.1e} MVAr, line-search stops {d['cmd_stalled']}")
    if f is not None:
        pickle.dump(out, open(f, "wb"))
    return out
