"""Per-run checkpoints (A8 §2.1): atomic write (temp name + rename) with a SHA-256 sidecar; the newest valid one is
loaded on restart. Contents are plain numpy arrays / JSON-able scalars (pickle is not used)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib

import numpy as np


def _flatten(prefix, obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            _flatten(f"{prefix}{k}/", v, out)
    elif obj is None:
        out[prefix.rstrip("/") + "#none"] = np.zeros(0)
    else:
        out[prefix.rstrip("/")] = np.asarray(obj)


def _unflatten(z):
    out = {}
    for k in z.files:
        none = k.endswith("#none"); key = k[:-5] if none else k
        parts = key.split("/"); d = out
        for p in parts[:-1]:
            d = d.setdefault(p, {})
        v = None if none else z[k]
        if v is not None and v.shape == ():
            v = v.item()
        d[parts[-1]] = v
    return out


def save(run_dir: pathlib.Path, tick: int, state: dict) -> pathlib.Path:
    run_dir.mkdir(parents=True, exist_ok=True)
    flat = {}; _flatten("", state, flat)
    final = run_dir / f"ckpt_{tick:08d}.npz"; tmp = run_dir / f".ckpt_{tick:08d}.tmp.npz"
    np.savez(tmp, **flat)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
    (run_dir / f".ckpt_{tick:08d}.sha256.tmp").write_text(digest, encoding="utf-8", newline="\n")
    os.replace(tmp, final)
    os.replace(run_dir / f".ckpt_{tick:08d}.sha256.tmp", run_dir / f"ckpt_{tick:08d}.sha256")
    return final


def latest(run_dir: pathlib.Path):
    """(tick, state) of the newest checkpoint whose sidecar hash matches, or None."""
    if not run_dir.exists():
        return None
    for p in sorted(run_dir.glob("ckpt_*.npz"), reverse=True):
        side = p.with_suffix(".sha256")
        if side.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == side.read_text().strip():
            with np.load(p, allow_pickle=False) as z:
                return int(p.stem.split("_")[1]), _unflatten(z)
    return None


def clear(run_dir: pathlib.Path) -> None:
    for p in list(run_dir.glob("ckpt_*")) + list(run_dir.glob(".ckpt_*")):
        p.unlink()


def write_json_atomic(path: pathlib.Path, obj) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True, default=str), encoding="utf-8", newline="\n")
    os.replace(tmp, path)
