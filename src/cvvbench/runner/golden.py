"""Golden episodes per platform and the cross-platform tolerance check (native Windows fallback, plan Compute:
"Native Windows CPython 3.13 is the fallback, with per-platform golden hashes and A8's tolerance test").

* Strict hashes: tests/golden/timing_draw2000.json is the Linux x86-64 reference. Another platform reads
  tests/golden/<platform>/timing_draw2000.json if present; that file is made only on that platform
  (scripts/make_golden.py --write), and only after the tolerance check below has passed there.
* Tolerance: tests/golden/tolerance_draw2000.json holds small Linux reference values of the same episodes: per-day
  aggregates of the per-minute cost c(t), of v_int and of the applied/commanded set points, the exact per-day vm_flag,
  config and box_change counts, and every pre-specified metric (metrics.run_metrics) of the day-0 episodes against
  their own U1 / B_nc references. No per-minute array and nothing else SimBench-derived is stored.
  Floats: relative difference <= REL_TOL (scale: max(|reference|, mean |x| of that day)); ints, bools, strings: exact.
Non-learning arms on the timing draw 2000 only (no learner outcome before the freeze).
"""
from __future__ import annotations

import json
import math
import pathlib
import platform
import sys

import numpy as np

REL_TOL = 1e-9
REFERENCE_PLATFORM = "linux-x86_64"
GOLDEN_NAME = "timing_draw2000.json"
TOLERANCE_NAME = "tolerance_draw2000.json"
TOLERANCE_VERSION = "cvvbench-golden-tolerance-v1"
TESTS = pathlib.Path(__file__).resolve().parents[3] / "tests"
GOLDEN_DIR = TESTS / "golden"

# (feeder, cell, arm, hp, first_day): day 0 of each cell, plus the first day with a switch (33-ii day 3; MV-mix day 1
# carries a switch) and B1/B_nc on the 33-iii day-0 events (reconnect rule, D-020 item 2). 366-day year (I-058).
CASES = [("case33bw", "33-ii", "B0", {}, 0), ("case33bw", "33-ii", "U2", {}, 0), ("case33bw", "33-iii", "B0", {}, 0),
         ("mvrural_x2", "MV-mix", "B0", {}, 0), ("mvrural_x2", "MV-mix", "U2", {"refresh": 15}, 0),
         ("case33bw", "33-ii", "B0", {}, 3), ("case33bw", "33-iii", "B1", {}, 0), ("case33bw", "33-iii", "B_nc", {}, 0),
         ("case33bw", "33-i", "U2", {}, 0), ("mvrural_x2", "MV-mix", "B0", {}, 1),
         ("case33bw", "33-i", "B0", {}, 6)]                       # first 33-i mixture-visit day of draw 2000 (D-022)
SUM_KEYS = ("q", "q_c", "d", "p", "v_true", "v")                  # per-day sums of |x| (trace fields, set points)
COUNT_KEYS = ("vm_flag", "box_change", "config")                  # exact per day
VIOLATION_KEYS = ("vm_flag", "v_int")                             # after the freeze only (I-064)


def platform_tag() -> str:
    osn = {"linux": "linux", "win32": "windows", "darwin": "macos"}.get(sys.platform, sys.platform)
    m = platform.machine().lower()
    return f"{osn}-{ {'amd64': 'x86_64', 'x64': 'x86_64', 'aarch64': 'arm64'}.get(m, m) }"


def key(f, c, a, d) -> str:
    return f"{f}/{c}/{a}" + (f"/day{d}" if d else "")


def golden_path(tag: str | None = None) -> pathlib.Path:
    """The strict-hash file for this platform: its own if present, else the Linux reference."""
    tag = tag or platform_tag()
    own = GOLDEN_DIR / tag / GOLDEN_NAME
    return own if own.exists() else GOLDEN_DIR / GOLDEN_NAME


def has_own_hashes(tag: str | None = None) -> bool:
    tag = tag or platform_tag()
    return tag == REFERENCE_PLATFORM or (GOLDEN_DIR / tag / GOLDEN_NAME).exists()


def load(path) -> dict:
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def _run(f, c, a, hp, d):
    from .run_one import RunSpec, run
    from . import manifest
    if a in manifest.LEARNING_ARMS:
        raise PermissionError(f"{a}: no learner outcome before the freeze")
    return run(RunSpec(f, c, 2000, 0, a, days=d + 1, hp=hp), first_day=d, return_trace=True)


def _cost(r, feeder):
    from ..protocol import metrics as M
    return M.cost_from_trace(r["trace"], float(r["ofo"]["rho"]), M.v_ref_for(feeder))


def _agg(x: np.ndarray) -> dict:
    """Per-day aggregates of a per-minute series (n,) or (n, m): sum, sum |x|, sum x^2, t-weighted sum, min, max."""
    x = np.asarray(x, float)
    x2 = x.reshape(len(x), -1)
    t = np.arange(len(x), dtype=float)[:, None]
    return dict(n=int(len(x)), sum=float(x2.sum()), abs=float(np.abs(x2).sum()), sq=float((x2 ** 2).sum()),
                tw=float((t * x2).sum()), min=float(x2.min()), max=float(x2.max()))


def _per_day(x, n_day=1440):
    x = np.asarray(x)
    return [x[i:i + n_day] for i in range(0, len(x), n_day)]


def _metric_value(v):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return float(v)
    if isinstance(v, str) or v is None:
        return v
    a = np.asarray(v)
    if a.dtype.kind in "biuf":
        a = a.astype(float) if a.dtype.kind == "f" else a
        return {"array": [_metric_value(z) for z in a.ravel().tolist()]} if a.size <= 64 else \
            {"agg": _agg(a.ravel().astype(float))}
    if isinstance(v, dict):
        return {str(k): _metric_value(z) for k, z in v.items()}
    if isinstance(v, (list, tuple)):
        return [_metric_value(z) for z in v]
    return str(v)


def _has(tr, k) -> bool:
    """Is k recorded in this trace? vm_flag / v_int are outcome fields computed after the freeze only (run_one I-064),
    so a run before the freeze has them empty: they are then listed as withheld, not compared."""
    return k in tr and np.asarray(tr[k]).size > 0


def episode_summary(r, feeder) -> dict:
    tr = r["trace"]
    c = _cost(r, feeder)
    out = dict(status=r["status"], n_ticks=int(len(c)), cost=[_agg(z) for z in _per_day(c)],
               withheld=sorted(k for k in VIOLATION_KEYS if not _has(tr, k)))
    if _has(tr, "v_int"):
        out["v_int"] = [_agg(z) for z in _per_day(tr["v_int"])]
    for k in COUNT_KEYS:
        if _has(tr, k):
            z = np.asarray(tr[k])
            out[k] = [int(np.count_nonzero(w)) if z.dtype.kind == "b" or k != "config" else int(w.sum())
                      for w in _per_day(z)]
    out["sums"] = {k: [float(np.abs(np.asarray(w, float)).sum()) for w in _per_day(tr[k])] for k in SUM_KEYS if k in tr}
    return out


def compute(progress=None) -> dict:
    """Run the golden episodes (+ U1 / B_nc references of each day-0 cell) and return the tolerance record."""
    from ..protocol import metrics as M
    from .loader import METRIC_CELLS, schedule_of
    from .run_one import RunSpec
    eps, costs = {}, {}
    for f, c, a, hp, d in CASES:
        r = _run(f, c, a, hp, d)
        eps[key(f, c, a, d)] = episode_summary(r, f)
        costs[(f, c, a, d)] = (_cost(r, f), r["trace"])
        if progress:
            progress(key(f, c, a, d))
    metrics = {}
    for (f, c) in sorted({(f, c) for f, c, a, hp, d in CASES if d == 0}):
        refs = {}
        for a in ("U1", "B_nc"):
            if (f, c, a, 0) not in costs:
                r = _run(f, c, a, {}, 0)
                costs[(f, c, a, 0)] = (_cost(r, f), r["trace"])
                eps[key(f, c, a, 0) + "#ref"] = episode_summary(r, f)
                if progress:
                    progress(key(f, c, a, 0) + " (reference)")
            refs[a] = costs[(f, c, a, 0)][0]
        sched = schedule_of(RunSpec(f, c, 2000, 0, "B0", days=1))
        for (f2, c2, a, d), (cc, tr) in costs.items():
            if (f2, c2, d) != (f, c, 0):
                continue
            for mc in METRIC_CELLS[c]:
                m = M.run_metrics(mc, sched.entries, cc, refs["U1"], refs["B_nc"],
                                  tr["vm_flag"] if _has(tr, "vm_flag") else None,
                                  tr["v_int"] if _has(tr, "v_int") else None,
                                  tr["box_change"] if _has(tr, "box_change") else None)
                metrics[f"{key(f, c, a, 0)}|{mc}"] = _metric_value(m)
    return dict(version=TOLERANCE_VERSION, platform=platform_tag(), rel_tol=REL_TOL, episodes=eps, metrics=metrics)


def _cmp(path, ref, got, scale, out):
    if isinstance(ref, dict):
        if not isinstance(got, dict) or set(ref) != set(got):
            out.append(f"{path}: keys {sorted(ref) if isinstance(ref, dict) else ref} != "
                       f"{sorted(got) if isinstance(got, dict) else got}")
            return
        sc = scale
        if "n" in ref and "abs" in ref and ref["n"]:                       # an _agg block: scale = mean |x| of the day
            sc = max(abs(ref["abs"]) / ref["n"], 1e-300)
        for k in ref:
            _cmp(f"{path}.{k}", ref[k], got[k], sc, out)
    elif isinstance(ref, list):
        if not isinstance(got, list) or len(ref) != len(got):
            out.append(f"{path}: length {len(ref)} != {len(got) if isinstance(got, list) else got}")
            return
        for i, (x, y) in enumerate(zip(ref, got)):
            _cmp(f"{path}[{i}]", x, y, scale, out)
    elif isinstance(ref, bool) or isinstance(ref, int) or isinstance(ref, str) or ref is None:
        if type(ref) is not type(got) or ref != got:
            out.append(f"{path}: {ref!r} != {got!r} (exact)")
    elif isinstance(ref, float):
        if not isinstance(got, float):
            out.append(f"{path}: {ref!r} != {got!r}")
        elif math.isnan(ref) or math.isnan(got):
            if not (math.isnan(ref) and math.isnan(got)):
                out.append(f"{path}: {ref!r} != {got!r} (nan)")
        elif math.isinf(ref) or math.isinf(got):
            if ref != got:
                out.append(f"{path}: {ref!r} != {got!r} (inf)")
        else:
            den = max(abs(ref), scale or 0.0, 1e-300)
            rel = abs(got - ref) / den
            if rel > REL_TOL:
                out.append(f"{path}: {got!r} vs {ref!r}, relative {rel:.2e} > {REL_TOL:g}")
    else:
        out.append(f"{path}: unexpected type {type(ref).__name__}")


def _common(ref: dict, got: dict) -> dict:
    """got restricted to the reference's fields where the reference withheld violation fields (made before the freeze)
    and this platform computed them (after the freeze): those are not compared; everything else must match exactly."""
    import copy
    g = copy.deepcopy(got)
    for k, e in (ref.get("episodes") or {}).items():
        ge = g.get("episodes", {}).get(k)
        if isinstance(ge, dict) and e.get("withheld"):
            for f in e["withheld"]:
                ge.pop(f, None)
            ge["withheld"] = e["withheld"]
    for k, m in (ref.get("metrics") or {}).items():
        gm = g.get("metrics", {}).get(k)
        if isinstance(gm, dict) and isinstance(m, dict):
            for f in [f for f in gm if f not in m and f.startswith(("VM", "VI", "day_VM", "day_VI"))]:
                gm.pop(f)
    return g


def compare(ref: dict, got: dict) -> list:
    """Differences beyond the tolerance (an empty list = pass). Ints, bools and strings exact; floats <= REL_TOL."""
    out = []
    if ref.get("version") != TOLERANCE_VERSION:
        out.append(f"reference version {ref.get('version')!r}, expected {TOLERANCE_VERSION}")
    got = _common(ref, got)
    for part in ("episodes", "metrics"):
        _cmp(part, ref.get(part), got.get(part), 0.0, out)
    return out


def max_rel(ref: dict, got: dict) -> float:
    """Largest relative float difference (for the log), with the same scales as compare."""
    worst = [0.0]

    def walk(r, g, scale):
        if isinstance(r, dict) and isinstance(g, dict):
            sc = max(abs(r["abs"]) / r["n"], 1e-300) if ("n" in r and "abs" in r and r["n"]) else scale
            for k in r:
                if k in g:
                    walk(r[k], g[k], sc)
        elif isinstance(r, list) and isinstance(g, list):
            for x, y in zip(r, g):
                walk(x, y, scale)
        elif isinstance(r, float) and isinstance(g, float) and math.isfinite(r) and math.isfinite(g):
            worst[0] = max(worst[0], abs(g - r) / max(abs(r), scale or 0.0, 1e-300))
    for part in ("episodes", "metrics"):
        walk(ref.get(part), got.get(part), 0.0)
    return worst[0]


# ------------------------------------------------------------------ violation and cost functions at their limits
# Ruling 2026-12-26 (orchestrator): the I-064 guard stays, so the golden episodes carry no vm_flag / v_int before the
# freeze. v_true is compared above (vm_flag and v_int are functions of it only); this block checks the functions
# themselves on a synthetic voltage array at, just below and just above every limit, against stored Linux values.
LIMITS_NAME = "violation_limits.json"
LIMITS_VERSION = "cvvbench-violation-limits-v1"
LIMIT_OFFSETS = (0.0, 1e-12, -1e-12, 1e-9, -1e-9, 1e-6, -1e-6)


def limit_array() -> np.ndarray:
    """Synthetic all-bus voltages (n, 3): one row per (limit, offset) with the other buses at 1.0, plus rows with two
    and three buses at limits at once. Values only, no network."""
    from ..protocol import metrics as M
    lims = (1.0 - M.BAND, 1.0 + M.BAND)
    rows = [[L + o, 1.0, 1.0] for L in lims for o in LIMIT_OFFSETS]
    rows += [[lims[0] + o, lims[1] - o, 1.0] for o in LIMIT_OFFSETS]
    rows += [[lims[1] + o, lims[1] + 2 * o, lims[0] - o] for o in LIMIT_OFFSETS]
    rows += [[1.0, 1.0, 1.0]]
    return np.array(rows, float)


def _runner_violation_row(vb: np.ndarray):
    """The runner's per-tick formula (run_one, I-064 block), row by row: test_golden_tolerance checks that run_one
    still has exactly this expression."""
    from ..protocol.metrics import BAND
    dev = np.maximum(0.0, np.abs(vb - 1.0) - BAND)
    return bool(dev.max() > 0), float(dev.sum())


RUNNER_VIOLATION_EXPR = "dev = np.maximum(0.0, np.abs(vb - 1.0) - BAND)"


def limit_values() -> dict:
    from ..protocol import metrics as M
    V = limit_array()
    flag, vint = M.tick_violation(V)
    rows = [_runner_violation_row(v) for v in V]
    q = np.tile(np.array([0.1, -0.2, 0.3]), (len(V), 1)) * np.linspace(0.5, 1.5, len(V))[:, None]
    cost = {f: [float(x) for x in M.tick_cost(V, q, 0.5, M.v_ref_for(f))] for f in ("case33bw", "mvrural_x2")}
    return dict(version=LIMITS_VERSION, platform=platform_tag(), band=float(M.BAND), offsets=list(LIMIT_OFFSETS),
                vm_flag=[bool(x) for x in flag], v_int=[float(x) for x in vint],
                runner_vm_flag=[r[0] for r in rows], runner_v_int=[r[1] for r in rows], cost=cost)


def compare_limits(ref: dict, got: dict) -> list:
    out = []
    if ref.get("version") != LIMITS_VERSION:
        out.append(f"reference version {ref.get('version')!r}, expected {LIMITS_VERSION}")
    for k in ("band", "offsets", "vm_flag", "runner_vm_flag", "v_int", "runner_v_int", "cost"):
        _cmp(k, ref.get(k), got.get(k), 0.0, out)
    return out


# ------------------------------------------------------------------ after the freeze, on the production PC
# Ruling 2026-12-26 (c): after the freeze the same golden comparison WITH vm_flag and v_int is made on the PC before
# the first production run (scripts/make_golden.py --post-freeze-check; workstation.ps1 run calls it). Its Linux
# reference is made after the freeze too (make_golden.py --tolerance --write then writes POSTFREEZE_NAME).
POSTFREEZE_NAME = "tolerance_postfreeze_draw2000.json"


def check_complete_after_freeze(rec: dict) -> list:
    """After the freeze every episode must carry vm_flag and v_int (nothing withheld)."""
    return [f"{k}: {e.get('withheld')} withheld after the freeze" for k, e in rec.get("episodes", {}).items()
            if e.get("withheld")]
