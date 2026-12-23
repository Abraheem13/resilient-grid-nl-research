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
CELL_ID = {"33-i": 1, "33-ii": 2, "33-iii": 3, "MV-mix": 5, "TP-1": 11, "TP-2": 12}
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


def root(draw: int) -> int:
    """ROOT entropy for a draw. Timing draw: ROOT_TIMING. Any other draw: the frozen value, only after the freeze."""
    if draw == TIMING_DRAW:
        return ROOT_TIMING
    if not (PREREG / "SHA256SUMS").exists():
        raise FreezeError(f"draw {draw} refused: prereg/SHA256SUMS absent (only the timing draw {TIMING_DRAW} may run before the freeze)")
    th = yaml.safe_load((PREREG / "thresholds.yaml").read_text())
    return int(th["root_entropy"])


def _key(feeder, cell, draw, *rest):
    return (FEEDER_ID[feeder], CELL_ID[cell], int(draw)) + tuple(int(r) for r in rest)


def schedule_rng(feeder: str, cell: str, draw: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, STREAM["schedule"])))


def stream_rng(feeder: str, cell: str, draw: int, seed: int, stream: str, day: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, seed, STREAM[stream], day)))


def arm_rng(feeder: str, cell: str, draw: int, seed: int, arm: str) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, seed, 100 + ARM_ID[arm])))


def offline_rng(feeder: str, cell: str, draw: int, seed: int, arm: str) -> np.random.Generator:
    """Offline-initialisation randomness of an arm (OE surrogate days, k-means seeding): spawn key
    (feeder, cell, draw, seed, 200 + arm) of the RECORDING's draw and seed, so every trial and evaluation run that
    shares a recording and hyper-parameters gets the same offline state (D-020 item 7). A8 extension of A1 §A8.2."""
    return np.random.default_rng(np.random.SeedSequence(root(draw), spawn_key=_key(feeder, cell, draw, seed, 200 + ARM_ID[arm])))


def draw_class(draw: int) -> str:
    """'timing' (2000), 'tuning' (1000-1999), 'evaluation' (0-999). A1 §A8.1-§A8.2."""
    if draw == TIMING_DRAW:
        return "timing"
    if TUNING_DRAW_MIN <= draw < TIMING_DRAW:
        return "tuning"
    if 0 <= draw < TUNING_DRAW_MIN:
        return "evaluation"
    raise ValueError(f"draw id {draw} is in no declared class")
