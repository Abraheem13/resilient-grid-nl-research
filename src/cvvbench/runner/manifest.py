"""Freeze status, code-tree hash and run identity (A8 §6 L0; FR Gate 3 §3 item 10)."""
from __future__ import annotations

import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
PREREG = ROOT / "prereg"
LEARNING_ARMS = frozenset({"N0", "N1", "N2", "N3", "B9", "B10"})       # PHASE4_BRIEF hard limits


def frozen() -> bool:
    """True only if prereg/SHA256SUMS exists and every listed file matches its hash."""
    sums = PREREG / "SHA256SUMS"
    if not sums.exists():
        return False
    for line in sums.read_text().splitlines():
        if not line.strip():
            continue
        digest, name = line.split(maxsplit=1)
        p = ROOT / name.strip().lstrip("*")
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"freeze manifest mismatch: {name}")
    return True


def code_tree_sha() -> str:
    """SHA-256 over src/, configs/, scripts/, pyproject.toml and uv.lock (sorted paths), for manifest.json."""
    h = hashlib.sha256()
    files = sorted(p for d in ("src", "configs", "scripts") for p in (ROOT / d).rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    files += [ROOT / "pyproject.toml", ROOT / "uv.lock"]
    for p in files:
        h.update(str(p.relative_to(ROOT)).encode()); h.update(b"\0"); h.update(p.read_bytes()); h.update(b"\0")
    return h.hexdigest()


def run_id(spec: dict) -> str:
    return hashlib.sha256(json.dumps(spec, sort_keys=True, default=str).encode()).hexdigest()
