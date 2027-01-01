"""Minute-by-minute closed loop under an intermittent command link (docs/COMMLOSS_DESIGN.md sections 5 to 7).

One trajectory is one whole week of one split, on one true topology, with the central controller assuming one
topology (the same one unless stated), under one realisation of the link process. Every method is run on the same
trajectories (same weather noise, same links), so differences between methods are paired.

Order of events in minute m:
  1. at a command instant (m % T_C == 0) every inverter whose link is up stores the new command (q0, v0) and its own
     PV power p0; its command age returns to zero;
  2. the plant is solved with the reactive power the inverters currently inject (clipped to the current limit);
  3. the metrics of minute m are recorded;
  4. every inverter computes its target from local quantities only and moves a fraction GAMMA towards it.

Day 0 of each week is burn-in for the link process and is excluded from the reported numbers.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch

from . import GAMMA, T_C
from . import plant as _plant

DAY = 1440
SUM_KEYS = ("loss_kw", "bus_viol", "any_viol", "viol_int", "j_eval", "q_use", "osc")
OSC_STEP, OSC_RUN = 0.01, 20                  # sustained oscillation: 20 steps in a row that change direction, each above 1 % of rating
TRACK_KEYS = ("q_err2", "q_abs_err")          # only for tasks with a reactive-power request at the substation
MAX_KEYS = ("worst",)
AGE_BINS = (0.0, 15.0, 60.0, 240.0, 1440.0)   # left edges [min] of the command-age bins; the last bin also holds "never"
AGE_KEYS = ("age_j", "age_minutes")           # per bin: sum of J_eval over its minutes, and the number of minutes


@dataclass
class Trajectories:
    """B parallel trajectories. `week` indexes the week axis of the stream."""
    week: np.ndarray        # (B,) int
    cfg_true: np.ndarray    # (B,) int, topology of the network
    cfg_cmd: np.ndarray     # (B,) int, topology assumed by the central controller
    up: np.ndarray          # (n_cmd, B, n_der) bool, link state at each command instant
    group: np.ndarray       # (B,) int, index of the communication setting (for reporting)

    def __len__(self) -> int:
        return len(self.week)


def build_trajectories(n_weeks: int, cfgs, comm_links, cfg_cmd=None) -> Trajectories:
    """Cross product weeks x topologies x communication settings.

    comm_links: list of bool arrays (n_cmd, n_weeks * len(cfgs), n_der), one per communication setting, already
    sampled by `scenarios.link_chain`. cfg_cmd=None means the central controller knows the topology.
    """
    cfgs = np.asarray(cfgs, int)
    w, c = np.meshgrid(np.arange(n_weeks), cfgs, indexing="ij")
    w, c = w.ravel(), c.ravel()
    n = len(w)
    week, ct, up, group = [], [], [], []
    for g, links in enumerate(comm_links):
        if links.shape[1] != n:
            raise ValueError(f"link array {g} has {links.shape[1]} trajectories, expected {n}")
        week.append(w); ct.append(c); up.append(links); group.append(np.full(n, g))
    ct = np.concatenate(ct)
    return Trajectories(week=np.concatenate(week), cfg_true=ct,
                        cfg_cmd=ct.copy() if cfg_cmd is None else np.full(len(ct), int(cfg_cmd)),
                        up=np.concatenate(up, axis=1), group=np.concatenate(group))


@torch.no_grad()
def rollout(policy, grid, table, stream, traj: Trajectories, device="cpu", progress=None, mu: float = 0.0) -> dict:
    """Run `policy` on every trajectory. Returns per-trajectory, per-day arrays (B, n_days) for each metric.

    stream: dict with `minute0` (W,) first minute of the year of each week, `S` (W, T, n) complex injections without
    inverter reactive power, `p` (W, T, n_der) PV power in MW, `qmax` (W, T, n_der) in MVAr.
    table: central solutions; `table.k_of(minute)` gives the row of a command instant, `table.q_star[k, cfg]` and
    `table.v_star[k, cfg]` the command and the voltage the central controller expects.
    mu > 0 with `stream["r"]` (W, T) MVAr: the task has a reactive-power request at the substation; the plant then
    returns the task cost and the tracking error is recorded (`q_err2` = mean squared error, `q_abs_err`).
    """
    dev = torch.device(device)
    f64 = torch.float64
    B = len(traj)
    week = torch.as_tensor(traj.week, device=dev)
    cfg_true = torch.as_tensor(traj.cfg_true, device=dev)
    cfg_cmd = torch.as_tensor(traj.cfg_cmd, device=dev)
    up = torch.as_tensor(traj.up, device=dev)
    S_all, p_all, qmax_all = (stream[k].to(dev) for k in ("S", "p", "qmax"))
    minute0 = torch.as_tensor(stream["minute0"], device=dev)
    track = mu > 0.0 and stream.get("r") is not None
    r_all = stream["r"].to(dev) if track else None
    T = S_all.shape[1]
    n_days = T // DAY
    n_der = grid.n_der
    rating = grid.S.to(dev)
    q_star, v_star = table.q_star.to(dev), table.v_star.to(dev)
    policy = policy.to(dev).eval()

    q = torch.zeros(B, n_der, dtype=f64, device=dev)
    q0 = torch.zeros_like(q)
    v0 = torch.ones_like(q)
    p0 = torch.zeros_like(q)
    t_last = torch.full((B, n_der), -float("inf"), dtype=f64, device=dev)
    out_sum = {k: torch.zeros(B, n_days, dtype=f64, device=dev) for k in SUM_KEYS}
    out_max = {k: torch.zeros(B, n_days, dtype=f64, device=dev) for k in MAX_KEYS}
    if track:
        out_sum.update({k: torch.zeros(B, n_days, dtype=f64, device=dev) for k in TRACK_KEYS})
    age_sum = torch.zeros(B, n_days, dtype=f64, device=dev)
    age_cnt = torch.zeros(B, n_days, dtype=f64, device=dev)
    never = torch.zeros(B, n_days, dtype=f64, device=dev)
    edges = torch.tensor(AGE_BINS[1:], dtype=f64, device=dev)
    age_out = {k: torch.zeros(B, n_days, len(AGE_BINS), dtype=f64, device=dev) for k in AGE_KEYS}
    pb = None
    step, run = torch.zeros_like(q), torch.zeros_like(q)
    for m in range(T):
        S_b, p_b, qmax_b = S_all[week, m], p_all[week, m], qmax_all[week, m]
        if m % T_C == 0:
            k = table.k_of(minute0[week] + m)
            if bool((k < 0).any()):
                raise RuntimeError("command instant missing from the central table")
            u = up[m // T_C]
            q0 = torch.where(u, q_star[k, cfg_cmd], q0)
            v0 = torch.where(u, v_star[k, cfg_cmd], v0)
            p0 = torch.where(u, p_b, p0)
            t_last = torch.where(u, torch.full_like(t_last, float(m)), t_last)
        age = float(m) - t_last                                    # +inf where no command was ever received
        q = torch.minimum(torch.maximum(q, -qmax_b), qmax_b)
        if pb is None:
            pb = grid.bind(cfg_true, S_b)
        else:
            pb.set_injections(S_b)
        if track:
            pb.set_request(r_all[week, m], mu)
        vm, loss = pb.solve(q)
        mt = _plant.metrics(vm, loss, parts=pb.parts(q)) if track else _plant.metrics(vm, loss)
        d = m // DAY
        # age of the oldest command in the feeder (with a common-mode outage every inverter has this age)
        ib = torch.bucketize(age.amax(1), edges, right=True)[:, None]
        age_out["age_j"][:, d].scatter_add_(1, ib, mt["j_eval"][:, None])
        age_out["age_minutes"][:, d].scatter_add_(1, ib, torch.ones(B, 1, dtype=f64, device=dev))
        for key in SUM_KEYS:
            if key == "q_use":
                out_sum[key][:, d] += (q.abs() / rating).mean(1)
            elif key == "osc":                                     # share of inverters that oscillate in this minute
                out_sum[key][:, d] += (run >= OSC_RUN).to(f64).mean(1)
            else:
                out_sum[key][:, d] += mt[key]
        if track:
            out_sum["q_err2"][:, d] += mt["q_err"] ** 2
            out_sum["q_abs_err"][:, d] += mt["q_abs_err"]
        for key in MAX_KEYS:
            out_max[key][:, d] = torch.maximum(out_max[key][:, d], mt[key])
        fin = torch.isfinite(age)
        age_sum[:, d] += torch.where(fin, age, torch.zeros_like(age)).sum(1)
        age_cnt[:, d] += fin.sum(1)
        never[:, d] += (~fin).to(f64).mean(1)
        tgt = policy.target(q0, v0, p0, age, pb.vm_der(vm), p_b, qmax_b, rating)
        tgt = torch.minimum(torch.maximum(tgt, -qmax_b), qmax_b)
        new = GAMMA * (tgt - q)
        alt = (new * step < 0) & (torch.minimum(new.abs(), step.abs()) > OSC_STEP * rating)
        run, step = torch.where(alt, run + 1, torch.zeros_like(run)), new
        q = q + new
        if progress is not None and m % DAY == 0:
            progress(m // DAY, n_days)
    res = {k: (v / DAY).cpu().numpy() for k, v in out_sum.items()}
    res.update({k: v.cpu().numpy() for k, v in out_max.items()})
    res.update({k: v.cpu().numpy() for k, v in age_out.items()})
    res["mean_age_min"] = (age_sum / age_cnt.clamp_min(1.0)).cpu().numpy()
    res["never_share"] = (never / DAY).cpu().numpy()
    return res


@torch.no_grad()
def optimum_reference(grid, table, stream, traj: Trajectories, mu: float = 0.0, burn_in_days: int = 1,
                      batch: int = 8192) -> np.ndarray:
    """(B,) mean J_eval of the central optimum at the command instants after burn-in, for the true topology of each
    trajectory: what a controller with a perfect link and no waiting time would reach at those minutes. It does not
    depend on the links, so it is computed once per (week, topology)."""
    minutes = torch.arange(burn_in_days * DAY, stream["S"].shape[1], T_C)
    pairs, back = np.unique(np.stack([traj.week, traj.cfg_true], 1), axis=0, return_inverse=True)
    out = np.zeros(len(pairs))
    for i, (w, c) in enumerate(pairs):
        k = table.k_of(torch.as_tensor(int(stream["minute0"][w]) + minutes.numpy(), device=table.q_star.device))
        if bool((k < 0).any()):
            raise RuntimeError("command instant missing from the central table")
        tot = 0.0
        for lo in range(0, len(minutes), batch):
            sl = minutes[lo:lo + batch]
            pb = grid.bind(int(c), stream["S"][w, sl].to(grid.device))
            if mu > 0.0:
                pb.set_request(stream["r"][w, sl].to(grid.device), mu)
            q = table.q_star[k[lo:lo + batch], int(c)].to(grid.device)
            vm, loss = pb.solve(q)
            mt = _plant.metrics(vm, loss, parts=pb.parts(q)) if mu > 0.0 else _plant.metrics(vm, loss)
            tot += float(mt["j_eval"].sum())
        out[i] = tot / len(minutes)
    return out[back.reshape(-1)]


def per_unit(res: dict, burn_in_days: int = 1) -> dict:
    """Collapse the days after burn-in to one value per trajectory (mean, or max for `worst`); the age-bin arrays keep
    their bin axis and are summed over the days."""
    out = {}
    for k, v in res.items():
        v = v[:, burn_in_days:]
        out[k] = v.max(1) if k in MAX_KEYS else v.sum(1) if k in AGE_KEYS else v.mean(1)
    return out


def paired_bootstrap(a: np.ndarray, b: np.ndarray, blocks: np.ndarray, n_boot: int = 10000, seed: int = 0,
                     level: float = 0.95) -> dict:
    """Mean of (a - b) with a percentile interval from resampling whole blocks (weeks) with replacement.

    a, b: one value per trajectory, same trajectories in the same order. blocks: block label per trajectory.
    """
    a, b, blocks = np.asarray(a, float), np.asarray(b, float), np.asarray(blocks)
    if a.shape != b.shape or a.shape != blocks.shape:
        raise ValueError("a, b and blocks must have the same shape")
    labels = np.unique(blocks)
    d = a - b
    sums = np.array([d[blocks == l].sum() for l in labels])
    cnts = np.array([(blocks == l).sum() for l in labels], float)
    rng = np.random.default_rng(np.random.SeedSequence([20261230, 77, int(seed)]))
    pick = rng.integers(0, len(labels), size=(n_boot, len(labels)))
    boot = sums[pick].sum(1) / cnts[pick].sum(1)
    lo, hi = np.quantile(boot, [(1 - level) / 2, 1 - (1 - level) / 2])
    return dict(diff=float(d.mean()), lo=float(lo), hi=float(hi), n_blocks=int(len(labels)), n=int(len(d)))


def block_mean_ci(a: np.ndarray, blocks: np.ndarray, n_boot: int = 10000, seed: int = 0, level: float = 0.95) -> dict:
    r = paired_bootstrap(a, np.zeros_like(np.asarray(a, float)), blocks, n_boot, seed, level)
    return dict(mean=r["diff"], lo=r["lo"], hi=r["hi"], n_blocks=r["n_blocks"], n=r["n"])
