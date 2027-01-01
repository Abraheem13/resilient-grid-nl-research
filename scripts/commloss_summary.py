#!/usr/bin/env python
"""Short summary of the development results: both candidate rules against every baseline, all tasks, primary set.

    python scripts/commloss_summary.py [tag] [split]  split: val (default) or test (exists only after the confirmatory run)
Reads stored results, every stored seed; computes nothing new.
Each entry: difference in percent (negative = the candidate is lower = better); * = both 95 % intervals exclude zero.
"""
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cvvbench.commloss import analysis, policies  # noqa: E402

SHORT = {"j_eval": "cost", "loss_kw": "losses", "any_viol": "violations", "q_abs_err": "tracking"}


def load(f):
    with np.load(f, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def main() -> None:
    tag = sys.argv[1] if len(sys.argv) > 1 else "full"
    split = sys.argv[2] if len(sys.argv) > 2 else "val"
    for task in ("loss", "pcc0", "pccreq"):
        base = ROOT / "results" / "commloss" / tag / ("" if task == "loss" else task)
        runs = [(pv, s, load(f)) for pv in (1.0, 1.5) for s in range(20)
                if (f := base / f"pv{pv:g}" / f"rollout_main_{split}{f'_s{s}' if s else ''}.npz").exists()]
        if not runs:
            continue
        d = analysis.pool(runs)
        m = analysis.primary_mask(d)
        print(f"\n### {task}: {int(len(np.unique(d['week'])))} weeks ({split}), {int(len(np.unique(d['seed'])))} seed(s), PV scales {sorted({r[0] for r in runs})}; mean cost in kW: " + ", ".join(
            f"{n} {1e3 * d['j_eval'][d['names'].index(n)][m].mean():.3f}"
            for n in policies.PROPOSED + ["switch_setpoint"] if n in d["names"]))
        for prop in policies.PROPOSED:
            if prop not in d["names"]:
                continue
            for other in policies.ALL_BASELINES + policies.PROPOSED + policies.ABLATIONS:
                if other == prop or other not in d["names"]:
                    continue
                cells = []
                for key in analysis.endpoints(task):
                    r = analysis.compare(d, prop, other, key, m)
                    star = "*" if max(r["hi"], r["t_hi"]) < 0 or min(r["lo"], r["t_lo"]) > 0 else " "
                    cells.append(f"{SHORT[key]} {r['percent']:+7.1f}{star}")
                print(f"{prop:12s} vs {other:21s} " + "  ".join(cells))


if __name__ == "__main__":
    main()
