"""Offline phase of arms with O = N_b (A6 §3.5; interface request IR-2; D-020 items 7 and 11; I-055).

Three steps, each with a file and a SHA-256:

1. `record_nominal_day`: one B0 nominal-loop AC day (base topology, D-018 box, dither) on a tuning seed - after the
   freeze, step 0 of TP-1/TP-2 - or on the timing draw 2000 (timing only). Written as `<name>.npz` + `<name>.json`.
   It is shared by every offline arm of the feeder (D-020 item 7).
2. `make_offline_state`: `est.offline_init(rec, rng, E_off, N_pass)` with the arm's hyper-parameters, saved as
   `<name>.npz` (the arm's state_dict) + `<name>.json` (meta: arm, feeder, hp hash, recording hash, draw class).
   Re-run per tuning trial; once per (arm, feeder) for evaluation with the frozen hyper-parameters.
3. `load_offline_state`: the runner refuses an arm with an offline phase unless such a state is given, its hashes
   match the file, the recording and `spec.hp`, and its draw class fits the run (timing recording -> draw 2000 only).

PHASE4_BRIEF / wave-2 rule: before the freeze `make_offline_state` refuses feeder recordings unless the caller asks
for a timing-only state of a timing-draw recording (`timing_only=True`); nothing in the test suite does that for a
learning arm.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

import numpy as np

from ..data import seeds
from . import manifest

OFFLINE_ARMS = ("B4", "B9", "B10", "N0", "N1", "N2", "N3")      # A1 §A6.1 "Offline AC library: yes" with O = N_b offline phase
RECORDING_VERSION = "cvvbench-rec-v1"
STATE_VERSION = "cvvbench-offline-v1"
E_OFF, N_PASS = 200, 3                                         # A6 §3.5 (D-020 item 8 is applied inside A6's arms)


class OfflineStateError(RuntimeError):
    """An arm with an offline phase has no valid offline state (I-055, D-020 item 11)."""


def has_offline_phase(cls) -> bool:
    """True if the estimator class overrides A6Arm.offline_init (the declared offline arms)."""
    try:
        from ..estimators.arm import A6Arm
    except ModuleNotFoundError:
        return False
    return isinstance(cls, type) and issubclass(cls, A6Arm) and cls.offline_init is not A6Arm.offline_init


def hp_sha(hp: dict) -> str:
    return hashlib.sha256(json.dumps(hp, sort_keys=True, default=float).encode()).hexdigest()


def _sha_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _write(path: pathlib.Path, arrays: dict, meta: dict) -> dict:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    npz = path.with_suffix(".npz")
    tmp = npz.with_suffix(".tmp.npz")
    np.savez(tmp, **{k: np.asarray(v) for k, v in arrays.items()})
    tmp.replace(npz)
    meta = dict(meta, sha256=_sha_file(npz), file=npz.name)
    from .checkpoint import write_json_atomic
    write_json_atomic(path.with_suffix(".json"), meta)
    return meta


def _read(path) -> tuple[dict, dict]:
    path = pathlib.Path(path)
    js, npz = path.with_suffix(".json"), path.with_suffix(".npz")
    if not js.exists() or not npz.exists():
        raise OfflineStateError(f"{path}: .npz or .json missing")
    meta = json.loads(js.read_text())
    if _sha_file(npz) != meta.get("sha256"):
        raise OfflineStateError(f"{npz}: SHA-256 does not match its meta file")
    with np.load(npz, allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    return arrays, meta


# ------------------------------------------------------------------------------------------------ 1. recording


def recorded_from_trace(tr: dict, Theta0: np.ndarray):
    """common.Recorded from one recorded day (arrays q, d, v, p per tick): F_IV with Gamma_0 = I_n (A6 §3.1 default;
    the recording is shared, so it cannot depend on an arm's hp['gamma0']), residuals nu - Theta0 kappa."""
    from ..estimators.common import FIV, Recorded
    q, d, v, p = (np.asarray(tr[k], float) for k in ("q", "d", "v", "p"))
    m = q.shape[1]; n = 2 * m
    fiv = FIV(n)
    K, R = [], []
    for t in range(1, len(q)):
        y = v[t] - v[t - 1]
        phi = np.r_[q[t] - q[t - 1], p[t] - p[t - 1]]
        z = np.r_[d[t] - d[t - 1], p[t] - p[t - 1]]
        kap, nu = fiv.step(t, phi, z, y)
        K.append(kap); R.append(nu - Theta0 @ kap)
    minute = np.asarray(tr.get("minute", np.arange(len(q))), int)[1:]
    return Recorded(kappa=np.asarray(K), resid=np.asarray(R), p=p[1:], v=v[1:], minute=minute)


def record_nominal_day(feeder: str, cell: str, draw: int, seed: int, out: pathlib.Path, day: int = 0) -> dict:
    """Run B0 for one day on the base topology (`topology_override='base'`) and save the raw recording.
    `day` is the day of the 2016 profile year (not specified by A6 §3.5; issue RL-4, default 0)."""
    from .run_one import RunSpec, run
    cls = seeds.draw_class(draw)
    if cls == "evaluation":
        raise OfflineStateError("the offline recording uses a tuning seed (or the timing draw), never an evaluation draw")
    spec = RunSpec(feeder=feeder, cell=cell, draw=draw, seed=seed, arm="B0", days=day + 1, topology_override="base",
                   cell_role="offline_recording", analysis_family="offline")
    r = run(spec, return_trace=True, first_day=day)
    tr = {k: r["trace"][k] for k in ("q", "d", "v", "p")}
    tr["minute"] = np.arange(1440)
    meta = dict(version=RECORDING_VERSION, feeder=feeder, cell=cell, draw=draw, seed=seed, day=day, draw_class=cls,
                status=r["status"], code_tree_sha256=manifest.code_tree_sha())
    return _write(out, tr, meta)


def load_recording(path, Theta0: np.ndarray):
    arrays, meta = _read(path)
    if meta.get("version") != RECORDING_VERSION:
        raise OfflineStateError(f"{path}: not a recording ({meta.get('version')})")
    return recorded_from_trace(arrays, Theta0), meta


# ------------------------------------------------------------------------------------------------ 2. offline state


def make_offline_state(est, rec_path, out: pathlib.Path, *, feeder: str, arm: str, hp: dict, E_off: int = E_OFF,
                       N_pass: int = N_PASS, timing_only: bool = False) -> dict:
    """Run est.offline_init on a recording and save the resulting state. `est` is constructed by the caller with
    the run's Context (library in ctx.bank)."""
    rec, rmeta = load_recording(rec_path, np.hstack([est.ctx.X0, est.ctx.R0]))
    if rmeta["feeder"] != feeder:
        raise OfflineStateError("recording is for another feeder")
    if not manifest.frozen():
        if not (timing_only and rmeta["draw_class"] == "timing"):
            raise PermissionError("before the freeze an offline state may only be made from a timing-draw recording, "
                                  "for timing (PHASE4_BRIEF; D-020 item 7)")
    rng = seeds.offline_rng(feeder, rmeta["cell"], rmeta["draw"], rmeta["seed"], arm)
    est.offline_init(rec, rng, E_off=E_off, N_pass=N_pass)
    st = est.state_dict()
    meta = dict(version=STATE_VERSION, arm=arm, feeder=feeder, hp_sha256=hp_sha(hp), recording_sha256=rmeta["sha256"],
                recording_file=str(pathlib.Path(rec_path).with_suffix(".npz").resolve()), recording_draw=rmeta["draw"],
                recording_seed=rmeta["seed"], draw_class=rmeta["draw_class"], E_off=E_off, N_pass=N_pass,
                code_tree_sha256=manifest.code_tree_sha())
    return _write(out, st, meta)


def write_state(out, state: dict, meta: dict) -> dict:
    """Low-level writer (tests and tools): state arrays + meta (must hold the fields load_offline_state checks)."""
    return _write(out, state, dict(meta, version=STATE_VERSION))


# ------------------------------------------------------------------------------------------------ 3. runner check


def check_offline_state(spec) -> tuple[dict, dict]:
    """Validate spec.offline_state for spec (no estimator needed). Returns (state arrays, meta)."""
    if spec.offline_state is None:
        raise OfflineStateError(f"{spec.arm} has an offline phase and no offline state was given (I-055, D-020 item 11)")
    state, meta = _read(spec.offline_state)
    if meta.get("version") != STATE_VERSION:
        raise OfflineStateError("not an offline-state file")
    if meta.get("arm") != spec.arm or meta.get("feeder") != spec.feeder:
        raise OfflineStateError(f"offline state is for {meta.get('arm')}/{meta.get('feeder')}, run is {spec.arm}/{spec.feeder}")
    if meta.get("hp_sha256") != hp_sha(spec.hp):
        raise OfflineStateError("offline state was made with other hyper-parameters")
    rec = pathlib.Path(meta.get("recording_file", ""))
    if not rec.exists() or _sha_file(rec) != meta.get("recording_sha256"):
        raise OfflineStateError("offline state does not match its recording (missing or SHA-256 differs)")
    rcls, run_cls = meta.get("draw_class"), seeds.draw_class(spec.draw)
    if rcls == "timing" and run_cls != "timing":
        raise OfflineStateError("a timing-draw recording may be used only on the timing draw (D-020 item 7)")
    if rcls not in ("timing", "tuning"):
        raise OfflineStateError(f"recording draw class {rcls!r} is not allowed")
    return state, meta
