#!/usr/bin/env python
"""Exploratory checks after the confirmatory run: fixed, already fitted rules with imperfect measurements. Validation weeks only.

    python scripts/commloss_extra.py --task pcc0 --pv 1.5 --device cuda [--tag full]
Nothing is fitted here and no test week is read. The rules are those of the confirmatory run. Links, loads and PV power are those
of evaluation seed 0 of the validation run, so each condition can be compared with the stored run without errors. Conditions:
  meter05  voltage reading of every inverter: constant error, uniform in +-0.5 % of nominal, plus noise of 0.1 % (sd) each minute
  meter10  the same with +-1.0 % and 0.2 %
  late     commands and expected voltages are 15 min old when they arrive: computed for the state one period earlier
Files: results/commloss/<tag>_<condition>/..., same format as a validation run, so scripts/commloss_export.py reads them. What is
finished is kept when the script is started again.
"""
import argparse
import json
import pathlib
import sys
import time

import numpy as np
import torch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import commloss_run as run  # noqa: E402
from cvvbench.commloss import T_C, plant, policies, scenarios, simulate  # noqa: E402

CONDITIONS = {"meter05": dict(bias=0.005, noise=0.001), "meter10": dict(bias=0.010, noise=0.002), "late": dict(late=1)}
METHODS = ["hold", "default1547", "affdz_local", "switch_local", "switch_setpoint", "aware", "aware_sharp"]


class Meter(torch.nn.Module):
    """A rule that reads a wrong local voltage. The errors depend on the seed only, so every rule gets the same ones."""

    def __init__(self, rule, bias: float, noise: float, seed: int = 0):
        super().__init__()
        self.rule, self.bias, self.noise, self.seed = rule, float(bias), float(noise), int(seed)
        self._b = self._gen = None

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        if self._b is None:
            u = np.random.default_rng([20270102, 1, self.seed]).uniform(-1.0, 1.0, size=tuple(v.shape))
            self._b = torch.as_tensor(self.bias * u, dtype=v.dtype, device=v.device)
            self._gen = torch.Generator(device=v.device).manual_seed(20270102 + self.seed)
        e = torch.randn(v.shape, dtype=v.dtype, device=v.device, generator=self._gen)
        return self.rule.target(q0, v0, p0, age, v + self._b + self.noise * e, p, qmax, S)


class LateTable:
    """Central solutions that arrive `periods` command periods late (at the first instants of a block: not late)."""

    def __init__(self, table, periods: int):
        self.q_star, self.v_star, self._t, self._d = table.q_star, table.v_star, table, periods * T_C

    def k_of(self, minute):
        k = self._t.k_of(minute - self._d)
        return torch.where(k < 0, self._t.k_of(minute), k)


@torch.no_grad()
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", required=True, choices=("loss", "pcc0", "pccreq"))
    ap.add_argument("--pv", type=float, required=True)
    ap.add_argument("--tag", default="full")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--methods", nargs="+", default=METHODS)
    ap.add_argument("--conditions", nargs="+", default=list(CONDITIONS), choices=list(CONDITIONS))
    ap.add_argument("--weeks", type=int, default=0, help="first N weeks only (quick check)")
    a = ap.parse_args()
    torch.set_default_dtype(torch.float64)
    args = argparse.Namespace(**vars(a), feeder="case33bw", cap=None, seed=0, noise_seed=0, confirm=False)
    pv, cap, task = a.pv, run.slope_cap(args), run.make_task(a.task)
    mu = 0.0 if task is None else task.mu
    weeks = scenarios.weeks_of("val")
    weeks = weeks[:a.weeks] if a.weeks else weeks
    g0, n_steps = plant.Grid.build("case33bw", pv), scenarios.WEEK_MIN // T_C
    cells = run.comm_grid()
    traj = simulate.build_trajectories(len(weeks), np.arange(g0.n_cfg),
                                       run._links(cells, len(weeks) * g0.n_cfg, n_steps, (301, 0), 0.0, g0.n_der))
    base = dict(week=weeks[traj.week], cfg_true=traj.cfg_true, cfg_cmd=traj.cfg_cmd, group=traj.group, settings=np.array(cells, float))
    ids = run._policy_ids(args, pv, a.methods)
    world = None

    def rollout(name, cond):
        nonlocal world
        if world is None:
            grid, table = run.setup(args, pv, ("val",))
            world = grid, table, scenarios.stream(grid, weeks=weeks, seed=0, **({} if task is None else dict(task=task)))
        grid, table, stream = world
        rule, c, t0 = run.load_policy(args, pv, name, grid, cap), CONDITIONS.get(cond, {}), time.time()
        if "bias" in c:
            rule = Meter(rule, c["bias"], c["noise"])
        r = simulate.per_unit(simulate.rollout(rule, grid, LateTable(table, c["late"]) if "late" in c else table, stream, traj,
                                               device=a.device, mu=mu))
        run.log(f"pv {pv:g} {cond:8s} {name:16s} J_eval {r['j_eval'].mean() * 1e3:8.3f} kW  any-viol {100 * r['any_viol'].mean():6.3f} %  "
                f"osc {100 * r['osc'].mean():.3f} %  ({time.time() - t0:.0f} s, B={len(traj)})")
        return r

    src = run.rollout_file(args, pv, "main", "val", 0)
    stored = run._stored(src) if src.exists() and not a.weeks else None
    checked = False
    for cond in a.conditions:
        out = argparse.Namespace(**{**vars(args), "tag": f"{a.tag}_{cond}"})
        f = run.rollout_file(out, pv, "main", "val", 0)
        res = run._keep(out, pv, f, base, ids)                         # only results of the same rules on the same runs
        for n in [n for n in a.methods if n not in res]:
            if stored is not None and not checked:                    # same code and data as the stored validation run?
                j = stored["j_eval"][[str(x) for x in stored["names"]].index("switch_setpoint")]
                if not np.allclose(rollout("switch_setpoint", "check")["j_eval"], j, rtol=1e-6, atol=1e-12):
                    raise SystemExit("STOP: the stored validation run is not reproduced")
                run.log("stored validation run reproduced")
                checked = True
            res[n] = rollout(n, cond)
            names = [m for m in policies.ALL_METHODS if m in res]
            keys = sorted(set.intersection(*(set(res[m]) for m in names)))
            run.save_npz(f, names=np.array(names), lock="exploratory", policy_ids=json.dumps({m: ids[m] for m in names}), **base,
                         **{k: np.stack([res[m][k] for m in names]) for k in keys})
    print("== PART FINISHED")


if __name__ == "__main__":
    main()
