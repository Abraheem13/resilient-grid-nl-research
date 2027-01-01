#!/usr/bin/env python
"""Pack the stored results of the communication-loss study into one small JSON file for the figures and tables.

    python scripts/commloss_export.py [tag] [split] [output]     split: val (default) or test
Reads stored results only; simulates and fits nothing. Writes no load or PV data, only means, intervals and fitted parameters.
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cvvbench.commloss import analysis, policies  # noqa: E402

METRICS = ("j_eval", "loss_kw", "any_viol", "q_abs_err")
PROPOSED = "aware_sharp"


def load(f):
    with np.load(f, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def means(d: dict, mask) -> dict:
    """{method: {metric: mean in reported units}} over the trajectories of `mask`."""
    return {n: {k: float(d[k][i][mask].mean() * analysis.UNITS[k]) for k in METRICS if k in d} for i, n in enumerate(d["names"])}


def weight_sensitivity(d: dict, mask, task: str, names, mu: float = 0.5) -> dict:
    """Plan section 9: cost with the voltage penalty ten times smaller and larger. The voltage term is what the stored cost
    holds beyond losses and the substation term; no new simulation and no new fit."""
    volt = d["j_eval"] - d["loss_kw"] / 1e3 - (0.0 if task == "loss" else mu * d["q_err2"])
    if volt.min() < -1e-9:
        raise SystemExit(f"{task}: negative voltage term {volt.min():.2e}; the cost is not composed as assumed")
    out = {}
    for f in (0.1, 1.0, 10.0):
        e = dict(d, j_eval=d["j_eval"] + (f - 1.0) * volt)
        mean = {n: float(e["j_eval"][i][mask].mean() * 1e3) for i, n in enumerate(d["names"])}
        out[f"{f:g}"] = {"mean_kw": mean, "proposed_minus": {n: analysis.compare(e, PROPOSED, n, "j_eval", mask) for n in names if n in d["names"]}}
    return out


def one_task(base: pathlib.Path, task: str, split: str, delta: dict) -> dict:
    out = {"methods": None, "delta": delta}
    for label in ("main", "stress", "common"):
        runs = [(pv, s, load(f)) for pv in (1.0, 1.5) for s in range(20)
                if (f := base / f"pv{pv:g}" / f"rollout_{label}_{split}{f'_s{s}' if s else ''}.npz").exists()]
        if not runs:
            continue
        seeds = {pv: {r[1] for r in runs if r[0] == pv} for pv in (1.0, 1.5)}
        if seeds[1.0] != seeds[1.5]:
            raise SystemExit(f"{task}/{label}: the two PV scales have different seeds {seeds}; the run is not complete")
        d = analysis.pool(runs)
        r = {"settings": d["settings"].tolist(), "weeks": sorted({int(w) for w in d["week"]}), "seeds": sorted(seeds[1.0]),
             "locks": sorted({str(z.get("lock")) for _, _, z in runs}), "dropped": d["dropped"],
             "by_setting": [means(d, d["group"] == g) for g in range(len(d["settings"]))],
             "by_setting_pv": {f"{pv:g}": [means(d, (d["group"] == g) & (d["pv"] == pv)) for g in range(len(d["settings"]))]
                               for pv in (1.0, 1.5)}}
        if label == "main":
            m = analysis.primary_mask(d)
            r["primary_mean"] = means(d, m)
            if PROPOSED in d["names"]:
                r["analysis"] = analysis.primary(d, PROPOSED, list(policies.ALL_BASELINES),
                                                 [n for n in policies.PROPOSED + policies.ABLATIONS if n != PROPOSED], task, delta)
                r["week_means"] = {n: {k: analysis.week_seed_matrix(d[k][i][m] * analysis.UNITS[k], d["week"][m], d["seed"][m],
                                                                    analysis.cells(d, m)[0]).mean(1).tolist()
                                       for k in METRICS if k in d} for i, n in enumerate(d["names"])}
                if task == "loss" or "q_err2" in d:
                    r["weight_sensitivity"] = weight_sensitivity(d, m, task, ("switch_setpoint", "hold"))
            ref = d.get("ref_j_eval")
            if ref is not None:
                r["central_optimum_by_setting"] = [float(ref[0][d["group"] == g].mean() * 1e3) for g in range(len(d["settings"]))]
        out[label] = r
        out["methods"] = d["names"]
    for pv in (1.0, 1.5):
        f = base / f"pv{pv:g}" / f"static_{split}.npz"
        if f.exists():
            z = load(f)
            out.setdefault("static", {})[f"{pv:g}"] = {
                "ages": [float(a) if np.isfinite(a) else None for a in z["ages"]],
                "j_eval_kw": {str(n): (1e3 * z["j_eval"][i].mean(-1)).tolist() for i, n in enumerate(z["names"])}}
        f = base / f"pv{pv:g}" / "train.json"
        if f.exists():
            t = json.loads(f.read_text())["methods"]
            out.setdefault("fitted", {})[f"{pv:g}"] = {n: {"n_params": v["n_params"], "val_cost_mw": min(v["val_costs"] or [0.0]),
                                                           "physical": v.get("physical")} for n, v in t.items()}
    return out


def plain(o):
    if isinstance(o, dict):
        return {str(k): plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, np.ndarray):
        return plain(o.tolist())
    if isinstance(o, np.generic):
        o = o.item()
    return float(f"{o:.7g}") if isinstance(o, float) and np.isfinite(o) else (None if isinstance(o, float) else o)


def main() -> None:
    tag = sys.argv[1] if len(sys.argv) > 1 else "full"
    split = sys.argv[2] if len(sys.argv) > 2 else "val"
    base = ROOT / "results" / "commloss" / tag
    f = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else base / f"paper_{split}.json"
    settings = analysis.load_settings(ROOT)
    out = {"tag": tag, "split": split, "proposed": PROPOSED, "tasks": {}}
    for task in ("loss", "pcc0", "pccreq"):
        p = base / ("" if task == "loss" else task)
        if any(p.glob(f"pv*/rollout_main_{split}*.npz")):
            out["tasks"][task] = one_task(p, task, split, analysis.delta_of(settings, task))
    if not out["tasks"]:
        raise SystemExit(f"no stored {split} results under {base}")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(plain(out)), encoding="utf-8")
    print(f"written: {f} ({f.stat().st_size / 1024:.0f} kB); tasks: {', '.join(out['tasks'])}")


if __name__ == "__main__":
    main()
