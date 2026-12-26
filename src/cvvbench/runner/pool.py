"""Spawn-safe, resumable matrix execution (FR R7; A8 §2.1). Same code path on Linux, WSL2 and Windows.

A worker receives only a RunSpec (plain data) and the results root; it rebuilds everything (the world cache makes that
once per worker process). A run whose manifest.json says status OK and whose run_id matches is skipped. Runs are
claimed by creating a lock file with O_EXCL; a lock older than `stale_s` is reclaimed.

Folder: <root>/<feeder>/<cell>/d<draw>/s<seed>/<arm>/<run_id[:16]> (unique per spec: B8 variants, tuning trials,
safety-pair a_d and roles no longer share a folder).
Failures (FR D-027 §4): a run that fails (RunAborted code, or a crash) is retried ONCE from scratch; the first
attempt's manifest is kept as attempt1.json. If it fails again, manifest.json records status, attempts = 2 and
final = true: it is never imputed and never retried again; the run table (loader.py) counts it.
"""
from __future__ import annotations

import json
import os
import pathlib
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

from . import manifest


MAX_ATTEMPTS = 2              # D-027 §4: a run that fails twice is recorded, never imputed
NOT_FAILURES = ("OK", "INTERRUPTED")


def run_dir(root: pathlib.Path, spec) -> pathlib.Path:
    rid = manifest.run_id(spec.canonical())
    return pathlib.Path(root) / spec.feeder / spec.cell / f"d{spec.draw}" / f"s{spec.seed}" / spec.arm / rid[:16]


def _done(d: pathlib.Path, spec) -> bool:
    """OK, or a final (twice-failed) record of this very spec."""
    m = d / "manifest.json"
    if not m.exists():
        return False
    j = json.loads(m.read_text())
    if j.get("run_id") != manifest.run_id(spec.canonical()):
        return False
    return j.get("status") == "OK" or bool(j.get("final"))


def _wipe(d: pathlib.Path) -> None:
    from . import checkpoint
    checkpoint.clear(d)
    for p in d.glob("trace_day_*.npz"):
        p.unlink()


def _attempt(spec, d):
    from . import checkpoint
    from .run_one import run
    try:
        return run(spec, d)
    except Exception as e:                                  # a crash is a failure too (D-027 §4); not RunAborted only
        from ..data.seeds import FreezeError
        from .offline import OfflineStateError
        if isinstance(e, (PermissionError, FreezeError, OfflineStateError, ValueError)):
            raise                                           # a refusal or a bad spec is not a run failure: not recorded
        d.mkdir(parents=True, exist_ok=True)
        out = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status=f"CRASH:{type(e).__name__}",
                   error=str(e)[:500], code_tree_sha256=manifest.code_tree_sha())
        checkpoint.write_json_atomic(d / "manifest.json", out)
        return out


def run_with_retry(spec, d: pathlib.Path) -> dict:
    """One attempt; on failure, wipe and retry once; a second failure is final."""
    from . import checkpoint
    r = _attempt(spec, d)
    if r["status"] in NOT_FAILURES:
        return r
    checkpoint.replace(d / "manifest.json", d / "attempt1.json")
    _wipe(d)
    r = _attempt(spec, d)
    if r["status"] not in NOT_FAILURES:
        j = json.loads((d / "manifest.json").read_text())
        j.update(attempts=MAX_ATTEMPTS, final=True,
                 first_attempt_status=json.loads((d / "attempt1.json").read_text()).get("status"))
        checkpoint.write_json_atomic(d / "manifest.json", j); r = j
    else:
        j = json.loads((d / "manifest.json").read_text()); j.update(attempts=2)
        checkpoint.write_json_atomic(d / "manifest.json", j); r = dict(r, attempts=2)
    return r


def _claim(d: pathlib.Path, stale_s: float) -> bool:
    d.mkdir(parents=True, exist_ok=True); lock = d / "LOCK"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd)
        return True
    except FileExistsError:
        if time.time() - lock.stat().st_mtime > stale_s:
            lock.unlink(missing_ok=True)
            return _claim(d, stale_s)
        return False


def _work(spec, root, stale_s):
    import cvvbench  # noqa: F401  -- pins before numpy in the spawned worker
    d = run_dir(root, spec)
    if _done(d, spec):
        return dict(run_id=manifest.run_id(spec.canonical()), status="SKIPPED_DONE")
    if not _claim(d, stale_s):
        return dict(run_id=manifest.run_id(spec.canonical()), status="SKIPPED_LOCKED")
    try:
        r = run_with_retry(spec, d)
        return {k: r.get(k) for k in ("run_id", "status", "cpu_loop_s_per_day", "traj_sha256", "attempts", "final")}
    finally:
        (d / "LOCK").unlink(missing_ok=True)


def run_matrix(specs, root, workers: int = 1, stale_s: float = 6 * 3600):
    ctx = get_context("spawn")
    with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
        return list(ex.map(_work, specs, [root] * len(specs), [stale_s] * len(specs)))
