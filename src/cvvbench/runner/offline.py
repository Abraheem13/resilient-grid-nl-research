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
from . import checkpoint, manifest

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
    checkpoint.replace(tmp, npz)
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


def _pass1(arr: dict):
    """Pass 1 of the recording: each day's IV sums and the pooled Gamma_0 (B0 loop data; independent of Gamma)."""
    from ..estimators.common import Recorded, pooled_gamma0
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
    return raw, tmp, np.ascontiguousarray(pooled_gamma0(tmp), dtype=float)


def gamma0_sha(g0: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(g0, dtype=float).tobytes()).hexdigest()


def recorded_days(arr: dict, Theta0: np.ndarray):
    """(list of common.Recorded, pooled Gamma_0) from recorded arrays q, d, v, p of shape (R, 1440, m).
    Pass 1: each day's IV sums S_phiz = sum phi z^T, S_zz = sum z z^T (ticks 1..1439). Gamma_0 is pooled over the days
    (A6 common.pooled_gamma0). Pass 2: each day's kappa from a fresh F_IV started at the pooled Gamma_0 (reading RL-9),
    nu = y, residuals nu - Theta0 kappa."""
    from ..estimators.common import FIV, Recorded
    raw, tmp, g0 = _pass1(arr)
    T = tmp[0].p.shape[0] + 1; n = raw[0][1].shape[1]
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
    m = _write(out, arrays, meta)
    write_gamma0(out)
    return m


# --------------------------------------------------------------------------------- 1b. pooled Gamma_0 (I-070)
GAMMA0_VERSION = "cvvbench-gamma0-v1"


def gamma0_path(rec_path) -> pathlib.Path:
    rec_path = pathlib.Path(rec_path)
    return rec_path.with_name(rec_path.name + "_gamma0")


def write_gamma0(rec_path, out=None) -> dict:
    """The pooled Gamma_0 of a recording, written once and read by EVERY arm with an F_IV front-end (A6 spec §3.1
    line 146; RL-5 correction; I-070). Same recording, same bytes."""
    arrays, rmeta = _read(rec_path)
    if rmeta.get("version") != RECORDING_VERSION:
        raise OfflineStateError(f"{rec_path}: not a recording")
    _, _, g0 = _pass1(arrays)
    meta = dict(version=GAMMA0_VERSION, feeder=rmeta["feeder"], recording_sha256=rmeta["sha256"],
                recording_file=str(pathlib.Path(rec_path).with_suffix(".npz").resolve()), recording_draw=rmeta["draw"],
                recording_cell=rmeta.get("cell"), draw_class=rmeta["draw_class"], recording_days=len(rmeta.get("days", [])),
                gamma0_sha256=gamma0_sha(g0))
    return _write(gamma0_path(rec_path) if out is None else out, {"gamma0": g0}, meta)


def check_gamma0(spec, cls, off_meta=None):
    """Fail closed (I-070): an arm with `uses_fiv` runs only with a Gamma_0 file whose recording exists with the
    recorded SHA-256 and whose draw class matches the run (draw 2000 <-> timing recording; tuning and evaluation
    draws <-> the REC recording, draw 1000). Returns (Gamma_0, meta), or (None, None) for arms without F_IV."""
    if cls is None or not getattr(cls, "uses_fiv", False):
        if getattr(spec, "gamma0", None) is not None:
            raise OfflineStateError(f"{spec.arm} has no F_IV front-end; a Gamma_0 file was given")
        return None, None
    if "gamma0" in spec.hp:
        raise OfflineStateError("hp['gamma0'] is set by the runner from the REC recording only (I-070)")
    if getattr(spec, "gamma0", None) is None:
        raise OfflineStateError(f"{spec.arm} has an F_IV front-end and no pooled Gamma_0 was given (I-070)")
    arrays, meta = _read(spec.offline_path("gamma0"))
    if meta.get("version") != GAMMA0_VERSION or meta.get("feeder") != spec.feeder:
        raise OfflineStateError("not a Gamma_0 file of this feeder")
    g0 = np.ascontiguousarray(arrays["gamma0"], dtype=float)
    if gamma0_sha(g0) != meta.get("gamma0_sha256"):
        raise OfflineStateError("Gamma_0 bytes differ from the recorded hash")
    rec = recording_file(spec, meta)
    if not rec.exists() or _sha_file(rec) != meta.get("recording_sha256"):
        raise OfflineStateError("Gamma_0 does not match its recording (missing or SHA-256 differs)")
    run_cls = seeds.draw_class(spec.draw)
    if run_cls == "timing":
        if meta.get("draw_class") != "timing":
            raise OfflineStateError("the timing draw uses the timing recording's Gamma_0")
    elif not (meta.get("draw_class") == "tuning" and meta.get("recording_draw") == seeds.TUNING_DRAW_MIN
              and meta.get("recording_cell") == "REC"):
        raise OfflineStateError("tuning and evaluation runs use the Gamma_0 of the REC recording (draw 1000)")
    if off_meta is not None:
        if off_meta.get("gamma0_sha256") != meta["gamma0_sha256"] or off_meta.get("recording_sha256") != meta["recording_sha256"]:
            raise OfflineStateError("offline state and Gamma_0 come from different recordings")
    return g0, meta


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
    m = _write(out, tr, meta)
    write_gamma0(out)
    return m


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
    import time
    t0 = time.process_time()
    est = cls(hp_full, ctx, seeds.arm_rng(feeder, seeds.TP_CELL[feeder], rmeta["draw"], 0, arm))
    est.offline_init(days, seeds.oe_rng(feeder, arm, rmeta["draw"]), E_off=E_off, N_pass=N_pass)
    cpu_s = time.process_time() - t0                     # offline CPU-h column of Tab. S-ALL (prompt 2026-12-24 item 7)
    st = est.state_dict()
    meta = dict(version=STATE_VERSION, arm=arm, feeder=feeder, hp_sha256=hp_sha(hp), recording_sha256=rmeta["sha256"],
                recording_file=str(pathlib.Path(rec_path).with_suffix(".npz").resolve()), recording_draw=rmeta["draw"],
                recording_days=len(days), gamma0_sha256=gamma0_sha(g0),
                draw_class=rmeta["draw_class"], E_off=E_off, N_pass=N_pass,
                offline_sig=getattr(est, "offline_sig", None), code_tree_sha256=manifest.code_tree_sha(), cpu_s=cpu_s)
    return _write(out, st, meta)


def write_state(out, state: dict, meta: dict) -> dict:
    """Low-level writer (tests and tools): state arrays + meta (must hold the fields load_offline_state checks)."""
    return _write(out, state, dict(meta, version=STATE_VERSION))


# ------------------------------------------------------------------------------------------------ 3. runner check


def check_offline_state(spec) -> tuple[dict, dict]:
    """Validate spec.offline_state for spec (no estimator needed). Returns (state arrays, meta)."""
    if spec.offline_state is None:
        raise OfflineStateError(f"{spec.arm} has an offline phase and no offline state was given (I-055, D-020 item 11)")
    state, meta = _read(spec.offline_path("offline_state"))
    if meta.get("version") != STATE_VERSION:
        raise OfflineStateError("not an offline-state file")
    if meta.get("arm") != spec.arm or meta.get("feeder") != spec.feeder:
        raise OfflineStateError(f"offline state is for {meta.get('arm')}/{meta.get('feeder')}, run is {spec.arm}/{spec.feeder}")
    if meta.get("hp_sha256") != hp_sha(spec.hp):
        raise OfflineStateError("offline state was made with other hyper-parameters")
    rec = recording_file(spec, meta)
    if not rec.exists() or _sha_file(rec) != meta.get("recording_sha256"):
        raise OfflineStateError("offline state does not match its recording (missing or SHA-256 differs)")
    rcls, run_cls = meta.get("draw_class"), seeds.draw_class(spec.draw)
    if rcls == "timing" and run_cls != "timing":
        raise OfflineStateError("a timing-draw recording may be used only on the timing draw (D-020 item 7)")
    if rcls not in ("timing", "tuning"):
        raise OfflineStateError(f"recording draw class {rcls!r} is not allowed")
    return state, meta


# ------------------------------------------------------------------------------- 4. portable layout (O-18a)
REC_NAME = "rec"          # <offline root>/<feeder>/rec.npz: the REC recording (tuning.prepare_offline, matrix.to_runspec)


def recording_file(spec, meta) -> pathlib.Path:
    """The recording an offline state or Gamma_0 was made from. With spec.offline_root (production layout) it is
    <root>/<feeder>/rec.npz, wherever the folder now lies; the absolute `recording_file` in the meta is then only a
    note. Without a root (tests, timing): the recorded absolute path, as before."""
    if getattr(spec, "offline_root", None) is not None:
        return pathlib.Path(spec.offline_root) / spec.feeder / (REC_NAME + ".npz")
    return pathlib.Path(meta.get("recording_file", ""))


_HASH_CACHE: dict = {}


def _cached(p: pathlib.Path, fn):
    st = p.stat()
    k = (str(p.resolve()), st.st_size, st.st_mtime_ns, fn.__name__)
    if k not in _HASH_CACHE:
        _HASH_CACHE[k] = fn(p)
    return _HASH_CACHE[k]


def _g0_sha_of(npz: pathlib.Path) -> str:
    with np.load(npz, allow_pickle=False) as z:
        return gamma0_sha(np.ascontiguousarray(z["gamma0"], dtype=float))


def stale_reason(spec, man: dict) -> str | None:
    """O-18a: a finished run is bound to the offline files it used. None if the files beside the results hold the
    bytes the manifest recorded (offline_state_sha256 = SHA-256 of the state's .npz, gamma0_sha256 = hash of the
    Gamma_0 array); else the reason, and the run reads 'stale' (loader.read_run): a rebuilt offline state is never
    mixed with old runs."""
    for k, key, fn in (("offline_state", "offline_state_sha256", _sha_file), ("gamma0", "gamma0_sha256", _g0_sha_of)):
        p = spec.offline_path(k)
        if p is None:
            continue
        npz = p.with_suffix(".npz")
        if not npz.exists():
            return f"{k} file {npz.name} is missing"
        got = _cached(npz, fn)
        if (man or {}).get(key) != got:
            return f"{k} {npz.name}: the run used {str((man or {}).get(key))[:12]}, the file is {got[:12]}"
    return None
