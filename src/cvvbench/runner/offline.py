"""Offline phase of arms with O = N_b (A6 §3.5; interface request IR-2; D-020 items 7 and 11; I-055).

Three steps, each with a file and a SHA-256:

1. `record`: the D-022 recording - B0 (dither on), base topology forced, seed 0, cell key "REC", draw 1000 (tuning
   class, refused before the freeze), 36 profile days r = 0..35 at day 10 r + U{0..9} from schedule_rng(feeder, "REC",
   1000). On the timing draw 2000 the same rule gives a timing-only recording. Written as `<name>.npz` + `.json`, shared
   by every offline arm of the feeder (D-020 item 7). `load_recording` returns the 36 `Recorded` days and the pooled
   Gamma_0 = (sum S_phiz)(sum S_zz)^+ (A6 `common.pooled_gamma0`), which make_offline_state passes as hp["gamma0"].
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


REC_DAYS = 36                                                  # D-022 item 3
try:                                                           # one exception type for the runner and A6's arms
    from ..estimators.arm import OfflineStateError
except ModuleNotFoundError:                                    # pragma: no cover
    class OfflineStateError(RuntimeError):
        """An arm with an offline phase has no valid offline state (I-055, D-020 item 11)."""


def has_offline_phase(cls) -> bool:
    """A6's `needs_offline` flag (B4, B9, B10, N0-N3); the override test is a cross-check in the tests."""
    return isinstance(cls, type) and bool(getattr(cls, "needs_offline", False))


def rec_days(feeder: str, draw: int) -> list:
    """The 36 recorded profile days: 10 r + rng.integers(0, 10), r = 0..35, from schedule_rng(feeder, 'REC', draw)."""
    rng = seeds.schedule_rng(feeder, "REC", draw)
    return [10 * r + int(rng.integers(0, 10)) for r in range(REC_DAYS)]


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


def _diffs(q, d, v, p):
    y = np.diff(v, axis=0)
    phi = np.concatenate([np.diff(q, axis=0), np.diff(p, axis=0)], 1)
    z = np.concatenate([np.diff(d, axis=0), np.diff(p, axis=0)], 1)
    return y, phi, z


def recorded_days(arr: dict, Theta0: np.ndarray):
    """(list of common.Recorded, pooled Gamma_0) from recorded arrays q, d, v, p of shape (R, 1440, m).
    Pass 1: each day's IV sums S_phiz = sum phi z^T, S_zz = sum z z^T (ticks 1..1439). Gamma_0 is pooled over the days
    (A6 common.pooled_gamma0). Pass 2: each day's kappa from a fresh F_IV started at the pooled Gamma_0 (reading RL-9),
    nu = y, residuals nu - Theta0 kappa."""
    from ..estimators.common import FIV, Recorded, pooled_gamma0
    q, d, v, p = (np.asarray(arr[k], float) for k in ("q", "d", "v", "p"))
    if q.ndim == 2:
        q, d, v, p = q[None], d[None], v[None], p[None]
    R, T, m = q.shape; n = 2 * m
    raw, tmp = [], []
    for r in range(R):
        y, phi, z = _diffs(q[r], d[r], v[r], p[r])
        raw.append((y, phi, z))
        tmp.append(Recorded(kappa=np.zeros((T - 1, n)), resid=np.zeros((T - 1, m)), p=p[r, 1:], v=v[r, 1:],
                            minute=np.arange(1, T), S_phiz=phi.T @ z, S_zz=z.T @ z))
    g0 = pooled_gamma0(tmp)
    days = []
    for r, (y, phi, z) in enumerate(raw):
        fiv = FIV(n, gamma0=g0)
        K = np.empty((T - 1, n))
        for t in range(T - 1):
            K[t], _ = fiv.step(t + 1, phi[t], z[t], y[t])
        days.append(Recorded(kappa=K, resid=y - K @ Theta0.T, p=tmp[r].p, v=tmp[r].v, minute=tmp[r].minute,
                             S_phiz=tmp[r].S_phiz, S_zz=tmp[r].S_zz))
    return days, g0


def recorded_from_trace(tr: dict, Theta0: np.ndarray):
    """One synthetic or recorded day (arrays (T, m)) -> one common.Recorded (kept for tests and tools)."""
    days, _ = recorded_days(tr, Theta0)
    return days[0]


def record(feeder: str, draw: int, out: pathlib.Path) -> dict:
    """D-022 recording: 36 base-topology B0 days on cell 'REC' (draw 1000 = production, tuning class, refused before
    the freeze; draw 2000 = timing only)."""
    from .run_one import RunSpec, run
    cls = seeds.draw_class(draw)
    if draw not in (seeds.TUNING_DRAW_MIN, seeds.TIMING_DRAW):
        raise OfflineStateError("the offline recording uses draw 1000 (REC) or the timing draw 2000 only")
    dl = rec_days(feeder, draw)
    arr = {k: [] for k in ("q", "d", "v", "p")}
    status = []
    for day in dl:
        spec = RunSpec(feeder=feeder, cell="REC", draw=draw, seed=0, arm="B0", days=day + 1, topology_override="base",
                       cell_role="offline_recording", analysis_family="offline")
        r = run(spec, return_trace=True, first_day=day)
        status.append(r["status"])
        for k in arr:
            arr[k].append(r["trace"][k])
    arrays = {k: np.stack(v) for k, v in arr.items()}
    arrays["days"] = np.asarray(dl)
    meta = dict(version=RECORDING_VERSION, feeder=feeder, cell="REC", draw=draw, seed=0, days=dl, draw_class=cls,
                status=sorted(set(status)), code_tree_sha256=manifest.code_tree_sha())
    return _write(out, arrays, meta)


def record_nominal_day(feeder: str, cell: str, draw: int, seed: int, out: pathlib.Path, day: int = 0) -> dict:
    """One-day recording (wave-2 interim; tests and quick timing only). Production uses `record` (D-022)."""
    from .run_one import RunSpec, run
    cls = seeds.draw_class(draw)
    if cls == "evaluation":
        raise OfflineStateError("the offline recording uses a tuning seed (or the timing draw), never an evaluation draw")
    spec = RunSpec(feeder=feeder, cell=cell, draw=draw, seed=seed, arm="B0", days=day + 1, topology_override="base",
                   cell_role="offline_recording", analysis_family="offline")
    r = run(spec, return_trace=True, first_day=day)
    tr = {k: r["trace"][k] for k in ("q", "d", "v", "p")}
    meta = dict(version=RECORDING_VERSION, feeder=feeder, cell=cell, draw=draw, seed=seed, days=[day], draw_class=cls,
                status=[r["status"]], code_tree_sha256=manifest.code_tree_sha())
    return _write(out, tr, meta)


def load_recording(path, Theta0: np.ndarray):
    """(list of Recorded, pooled Gamma_0, meta)."""
    arrays, meta = _read(path)
    if meta.get("version") != RECORDING_VERSION:
        raise OfflineStateError(f"{path}: not a recording ({meta.get('version')})")
    days, g0 = recorded_days(arrays, Theta0)
    return days, g0, meta


# ------------------------------------------------------------------------------------------------ 2. offline state


def make_offline_state(cls, ctx, hp: dict, rec_path, out: pathlib.Path, *, feeder: str, arm: str, E_off: int = E_OFF,
                       N_pass: int = N_PASS, timing_only: bool = False) -> dict:
    """Construct the arm with hp + the pooled Gamma_0 (hp["gamma0"], A6 §1.6), run offline_init over the recorded
    days with the arm's OE seed (seeds.oe_rng), save state + meta. Re-run per tuning trial; once per (arm, feeder)
    for evaluation."""
    if not manifest.frozen() and not timing_only:
        raise PermissionError("before the freeze an offline state may only be made for timing (PHASE4_BRIEF)")
    days, g0, rmeta = load_recording(rec_path, np.hstack([ctx.X0, ctx.R0]))
    if rmeta["feeder"] != feeder:
        raise OfflineStateError("recording is for another feeder")
    if not manifest.frozen() and rmeta["draw_class"] != "timing":
        raise PermissionError("before the freeze only a timing-draw recording may be used (D-020 item 7)")
    hp_full = dict(hp, gamma0=g0)
    est = cls(hp_full, ctx, seeds.arm_rng(feeder, seeds.TP_CELL[feeder], rmeta["draw"], 0, arm))
    est.offline_init(days, seeds.oe_rng(feeder, arm, rmeta["draw"]), E_off=E_off, N_pass=N_pass)
    st = est.state_dict()
    meta = dict(version=STATE_VERSION, arm=arm, feeder=feeder, hp_sha256=hp_sha(hp), recording_sha256=rmeta["sha256"],
                recording_file=str(pathlib.Path(rec_path).with_suffix(".npz").resolve()), recording_draw=rmeta["draw"],
                recording_days=len(days), gamma0_sha256=hashlib.sha256(np.ascontiguousarray(g0).tobytes()).hexdigest(),
                draw_class=rmeta["draw_class"], E_off=E_off, N_pass=N_pass,
                offline_sig=getattr(est, "offline_sig", None), code_tree_sha256=manifest.code_tree_sha())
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
