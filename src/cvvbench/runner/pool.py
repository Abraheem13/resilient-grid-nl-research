"""Spawn-safe, resumable matrix execution (FR R7; A8 §2.1). Same code path on Linux, WSL2 and Windows.

A worker receives only a RunSpec (plain data) and the results root; it rebuilds everything (the world cache makes that
once per worker process). A run whose manifest.json says status OK and whose run_id matches is skipped. Runs are
claimed by creating a lock file with O_EXCL; a lock older than `stale_s` is reclaimed.
"""
from __future__ import annotations

import json
import os
import pathlib
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

from . import manifest


def run_dir(root: pathlib.Path, spec) -> pathlib.Path:
    return pathlib.Path(root) / spec.cell / f"d{spec.draw}" / f"s{spec.seed}" / spec.arm


def _done(d: pathlib.Path, spec) -> bool:
    m = d / "manifest.json"
    if not m.exists():
        return False
    j = json.loads(m.read_text())
    return j.get("status") == "OK" and j.get("run_id") == manifest.run_id(spec.canonical())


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
    from .run_one import run
    d = run_dir(root, spec)
    if _done(d, spec):
        return dict(run_id=manifest.run_id(spec.canonical()), status="SKIPPED_DONE")
    if not _claim(d, stale_s):
        return dict(run_id=manifest.run_id(spec.canonical()), status="SKIPPED_LOCKED")
    try:
        r = run(spec, d)
        return {k: r[k] for k in ("run_id", "status", "cpu_loop_s_per_day", "traj_sha256")}
    finally:
        (d / "LOCK").unlink(missing_ok=True)


def run_matrix(specs, root, workers: int = 1, stale_s: float = 6 * 3600):
    ctx = get_context("spawn")
    with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
        return list(ex.map(_work, specs, [root] * len(specs), [stale_s] * len(specs)))
