"""SeedSequence tree (A1 §A8.2 = A8 §4, adopted verbatim; FR Gate 3 §3 item 6 'audit' branch).

    schedule stream      (ROOT; feeder, cell, draw, 0)                 shared by all seeds and arms of a draw
    exogenous load OU    (ROOT; feeder, cell, draw, seed, 1, day)      CRN: all arms
    exogenous PV OU      (ROOT; feeder, cell, draw, seed, 2, day)      CRN: all arms
    measurement noise    (ROOT; feeder, cell, draw, seed, 3, day)      CRN: all arms
    dither u ~ U(-1, 1)  (ROOT; feeder, cell, draw, seed, 4, day)      CRN: all OFO arms (B3 rescales the same stream)
    arm-internal         (ROOT; feeder, cell, draw, seed, 100 + arm)   that arm only

The trailing `day` index (one key per simulated day) is an A8 implementation extension of the frozen key prefix: it
lets a run regenerate any day without generating the year (memory, checkpoint resume) and does not change which
stream an arm sees. Evaluation seeds are 0-9; the audit branch (FR §3 item 6) uses seed ids AUDIT_BASE + 0..4.
ROOT comes from prereg/thresholds.yaml (generated at the freeze, A1). Before the freeze only the timing draw (2000)
may run, with the fixed pre-freeze entropy ROOT_TIMING (timing output only, PHASE4_BRIEF).
"""
from __future__ import annotations

import pathlib

import numpy as np
import yaml

FEEDER_ID = {"case33bw": 1, "mvrural_x2": 2}
CELL_ID = {"33-i": 1, "33-ii": 2, "33-iii": 3, "MV-mix": 5, "TP-1": 11, "TP-2": 12, "REC": 21}   # REC: D-022 item 3
ARMS = ("B_nc", "B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3", "U1", "U2")
ARM_ID = {a: i for i, a in enumerate(ARMS)}
STREAM = {"schedule": 0, "load": 1, "pv": 2, "noise": 3, "dither": 4}
TIMING_DRAW = 2000
TUNING_DRAW_MIN = 1000
AUDIT_BASE = 10_000
ROOT_TIMING = 20261222            # pre-freeze, timing draw only; never used for a tuning or evaluation draw
PREREG = pathlib.Path(__file__).resolve().parents[3] / "prereg"


class FreezeError(PermissionError):
    pass


_TH_CACHE: dict = {}


def _thresholds() -> dict:
    """thresholds.yaml, parsed once per (path, mtime, size): a YAML parse costs ~50 ms and root() runs per stream-day."""
    from ..runner import manifest
    p = manifest.PREREG / "thresholds.yaml"; st = p.stat(); key = (str(p), st.st_mtime_ns, st.st_size)
    if key not in _TH_CACHE:
        _TH_CACHE.clear(); _TH_CACHE[key] = yaml.safe_load(p.read_text())
    return _TH_CACHE[key]


def root(draw: int) -> int:
    """ROOT entropy for a draw. Timing draw: ROOT_TIMING. Any other draw: the frozen value, only after a VALID freeze
    with the frozen code tree (manifest.frozen() and manifest.check_code(); A10 F-6)."""
    if draw == TIMING_DRAW:
        return ROOT_TIMING
    from ..runner import manifest
    if not manifest.frozen():
        raise FreezeError(f"draw {draw} refused: prereg/SHA256SUMS absent (only the timing draw {TIMING_DRAW} may run before the freeze)")
    manifest.check_code()
    v = (_thresholds().get("seeds") or {}).get("root_entropy")      # I-075: the key is seeds.root_entropy
    if v is None:
        raise FreezeError("seeds.root_entropy is null in thresholds.yaml although prereg/SHA256SUMS exists")
    v = int(v)
    if v == ROOT_TIMING:
        raise FreezeError("seeds.root_entropy equals the pre-freeze timing entropy")
    return v


def listed(cell: str, draw: int, seed: int, th: dict | None = None) -> bool:
    """A7 m-3: is (cell, draw, seed) a run unit the frozen thresholds.yaml lists? Evaluation draws per cell with seeds
    0..seeds_per_cell_draw-1 or the audit branch; tuning draws (TP cells, seed 0) and the S-T draw; the REC recording."""
    th = th or _thresholds()
    dr, sd = th["draws"], th["seeds"]
    audit = {int(sd["audit_branch"]["seed_base"]) + int(i) for i in sd["audit_branch"]["ids"]}
    if draw == TIMING_DRAW:
        return True
    if cell == "REC":
        rec = (th.get("tuning") or {}).get("recording") or {"draw": TUNING_DRAW_MIN, "seed": 0}
        return draw == int(rec["draw"]) and seed == int(rec["seed"])
    if cell in ("TP-1", "TP-2"):
        t = dr["tuning"]
        ids = set(range(int(t["id_min"]), int(t["id_min"]) + int(t["count"])))
        st = ((th.get("tuning") or {}).get("sparse_density_check") or {}).get("draw")
        if st is not None:
            ids.add(int(st))
        return draw in ids and 0 <= seed < int(t["seeds"])
    ev = dr["evaluation"].get(cell)
    if ev is None:
        return False
    return draw in {int(x) for x in ev} and (0 <= seed < int(dr["seeds_per_cell_draw"]) or seed in audit)


def check_listed(cell: str, draw: int, seed: int) -> None:
    if not listed(cell, draw, seed):
        raise FreezeError(f"({cell}, draw {draw}, seed {seed}) is not listed in the frozen thresholds.yaml (A7 m-3)")


def _key(feeder, cell, draw, *rest):
    return (FEEDER_ID[feeder], CELL_ID[cell], int(draw)) + tuple(int(r) for r in rest)


def schedule_rng(feeder: str, cell: str, draw: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, STREAM["schedule"])))


def stream_rng(feeder: str, cell: str, draw: int, seed: int, stream: str, day: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, seed, STREAM[stream], day)))


def arm_rng(feeder: str, cell: str, draw: int, seed: int, arm: str) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, seed, 100 + ARM_ID[arm])))


TP_CELL = {"case33bw": "TP-1", "mvrural_x2": "TP-2"}


def oe_rng(feeder: str, arm: str, draw: int = TUNING_DRAW_MIN) -> np.random.Generator:
    """`rng` of offline_init (A6_tuning_schedules.md §1.1, D-022 item 9): spawn key (feeder, TP-n, 1000, 0, 200 + arm),
    the same in every tuning trial and every evaluation cell of the feeder. draw = 2000 gives the timing-only key."""
    if draw not in (TUNING_DRAW_MIN, TIMING_DRAW):
        raise ValueError("OE seed key: draw 1000 (production) or 2000 (timing only)")
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, TP_CELL[feeder], draw, 0, 200 + ARM_ID[arm])))


def sobol_seed(feeder: str, arm: str) -> np.random.SeedSequence:
    """Sobol scramble seed per arm and feeder (A6 §1.1): spawn key (feeder, TP-n, 0, 300 + arm), frozen ROOT."""
    return np.random.SeedSequence(root(TUNING_DRAW_MIN), spawn_key=(FEEDER_ID[feeder], CELL_ID[TP_CELL[feeder]], 0, 300 + ARM_ID[arm]))


def sobol_points(feeder: str, arm: str, d: int, T: int, extend: int = 1) -> np.ndarray:
    """Trial points in [0, 1)^d: point i of scipy.stats.qmc.Sobol(d, scramble=True, seed).random_base2(log2 T).
    Mapping to hyper-parameter values (ranges, log scale) is A6's (configs/methods/arms.yaml)."""
    from scipy.stats import qmc
    if T not in (32, 64):
        raise ValueError("T = 32 (d <= 4) or 64 (N0-N3), D-019 item 5")
    if extend not in (1, 2, 4):
        raise ValueError("extend in {1, 2, 4}: replacement points after screen rejections, at most 4 T (D-028 §4.3); "
                         "the first T points are unchanged")
    return qmc.Sobol(d, scramble=True, seed=np.random.default_rng(sobol_seed(feeder, arm))).random_base2(int(np.log2(T * extend)))


def draw_class(draw: int) -> str:
    """'timing' (2000), 'tuning' (1000-1999), 'evaluation' (0-999). A1 §A8.1-§A8.2."""
    if draw == TIMING_DRAW:
        return "timing"
    if TUNING_DRAW_MIN <= draw < TIMING_DRAW:
        return "tuning"
    if 0 <= draw < TUNING_DRAW_MIN:
        return "evaluation"
    raise ValueError(f"draw id {draw} is in no declared class")
