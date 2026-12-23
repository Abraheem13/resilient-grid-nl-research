"""I-073: rebuild C (central / conservative) with every known part. CPU-h only; no outcome.

Inputs (same folder): priors_cuts14.json = budget_v4 per-arm CPU-s/day, median, cuts 1-4 (FR's 116.8 / 123.6 basis);
timing.json = scripts/run_timing.py on draw 2000 (7 d x 3 repeats, wolfe3) for B0, B2, B5-B8, U1 (this wave).
Run counts come from cvvbench.runner.matrix (core incl. safety pair, TP-1/TP-2 tuning with 64-trial parity).
"""
import json, pathlib, sys
from cvvbench.runner import matrix
from cvvbench.data import schedules

H = pathlib.Path(__file__).parent
PR = json.loads((H / "priors_cuts14.json").read_text())
TM = json.loads((H / "timing.json").read_text())["results"]
CELL = {"case33bw": "33-ii", "mvrural_x2": "MV-mix"}
LIB = ("B5", "B6", "B7", "B8", "U1")
OFF = {"central": {"case33bw": {"B4": 0.1, "B9": 17.5, "B10": 197.0, "N0": 22.9, "N1": 98.5, "N2": 29.5, "N3": 108.1},
                   "mvrural_x2": {"B4": 0.0, "B9": 21.2, "B10": 238.4, "N0": 27.7, "N1": 119.2, "N2": 35.7, "N3": 83.5}},
       "conservative": {"case33bw": {"B4": 0.1, "B9": 17.5, "B10": 197.0, "N0": 22.9, "N1": 110.1, "N2": 36.8, "N3": 130.4},
                        "mvrural_x2": {"B4": 0.0, "B9": 21.2, "B10": 238.4, "N0": 27.7, "N1": 133.2, "N2": 44.5, "N3": 100.7}}}


def meas(f, a, part=None):
    r = TM[f"{f}/{CELL[f]}/{a}"]
    return r["parts_median_s_per_day"][part] if part else r["median"]


def tables(model, use_measured=True):
    day = {f: dict(PR[model][f]) for f in CELL}
    lib = {f: {} for f in CELL}
    if use_measured:
        for f in CELL:
            for a in LIB:
                new = meas(f, a) - meas(f, a, "d4")              # D4 is costed separately (line D4)
                lib[f][a] = new - day[f][a]; day[f][a] = new
    d4 = {f: meas(f, "B0", "d4") for f in CELL}
    proj = {f: meas(f, "B2", "proj") for f in CELL}             # safety pair runs unprojected
    return day, lib, d4, proj


def cost(rows, model, use_measured=True):
    day, lib, d4, proj = tables(model, use_measured)
    out = dict(loop=0.0, setup=0.0, d4=0.0, lib=0.0, offline=0.0)
    states = set()
    for r in rows:
        f, a = r["feeder"], r["arm"]; n = int(r.get("days") or schedules.YEAR_DAYS)
        c = day[f][a] - (proj[f] if r.get("projection") == "none" else 0.0)
        out["loop"] += (c - lib[f].get(a, 0.0)) * n; out["lib"] += lib[f].get(a, 0.0) * n
        out["setup"] += PR["setup"][f]; out["d4"] += d4[f] * n
        if a in OFF[model][f]:
            k = (f, a, r.get("hp_key") or "frozen")
            if k not in states:
                out["offline"] += OFF[model][f][a]; states.add(k)
    return {k: v / 3600 for k, v in out.items()}


def C(model, n_seeds=10, mv_months=12, use_measured=True):
    core = matrix.core(n_seeds, schedules.YEAR_DAYS if mv_months == 12 else 183)
    ev = [r for r in core if r["cell_role"] == "core"]; sp = [r for r in core if r["cell_role"] == "safety_pair"]
    tun = [r for f in matrix.TUNED for r in matrix.tuning(f)]
    t32 = [r for r in tun if not (r["arm"] in ("N0", "N1", "N2", "N3") and int(r.get("hp_key", "trial0")[5:] or 0) >= 32)]
    rec = [dict(feeder=f, arm="B0", days=36, cell_role="rec") for f in CELL]
    parts = {"evaluation": cost(ev, model, use_measured), "safety pair": cost(sp, model, use_measured),
             "tuning (32 trials)": cost(t32, model, use_measured),
             "64-trial parity (N0-N3)": None, "Step 0 recording (36 d B0 per feeder)": cost(rec, model, use_measured)}
    full = cost(tun, model, use_measured)
    parts["64-trial parity (N0-N3)"] = {k: full[k] - parts["tuning (32 trials)"][k] for k in full}
    return parts


if __name__ == "__main__":
    for model in ("central", "conservative"):
        for lab, kw in (("budget_v4 basis (library arms as costed in v4)", dict(use_measured=False)),
                        ("with measured library arms", {}), ("ladder (iii): MV-mix 6 months", dict(mv_months=6)),
                        ("ladder (iv): + seeds 8", dict(mv_months=6, n_seeds=8))):
            p = C(model, **kw)
            tot = {k: sum(v[k] for v in p.values()) for k in ("loop", "lib", "d4", "setup", "offline")}
            print(f"[{model}] {lab}: C = {sum(tot.values()):.1f} CPU-h  (" + ", ".join(f"{k} {v:.1f}" for k, v in tot.items()) + ")")
            if lab == "with measured library arms":
                for name, v in p.items():
                    print(f"    {name:40s} " + "  ".join(f"{k} {x:6.2f}" for k, x in v.items()) + f"   = {sum(v.values()):6.2f}")
