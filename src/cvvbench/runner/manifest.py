"""Freeze status, code-tree hash and run identity (A8 §6 L0; FR Gate 3 §3 item 10)."""
from __future__ import annotations

import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
PREREG = ROOT / "prereg"
LEARNING_ARMS = frozenset({"N0", "N1", "N2", "N3", "B9", "B10"})       # PHASE4_BRIEF hard limits


CODE_TREE_KEY = "@code_tree"     # SHA256SUMS pseudo-entry: code_tree_sha() at the freeze (A10 F-6)


class CodeChangedError(PermissionError):
    """The code tree differs from the one frozen in prereg/SHA256SUMS (A10 F-6): non-timing runs are refused."""


def _sums() -> list[tuple[str, str]]:
    out = []
    for line in (PREREG / "SHA256SUMS").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            digest, name = line.split(maxsplit=1)
            out.append((digest, name.strip().lstrip("*")))
    return out


def _stat_sig(paths) -> tuple:
    out = []
    for p in paths:
        try:
            st = p.stat(); out.append((str(p), st.st_mtime_ns, st.st_size))
        except FileNotFoundError:
            out.append((str(p), None, None))
    return tuple(out)


_FROZEN_OK: set = set()          # stat signatures already verified (seeds.root is called ~1500 times per run)


def frozen() -> bool:
    """True only if prereg/SHA256SUMS exists and every listed FILE matches its hash (a mismatch raises). The code-tree
    entry is checked by check_code(), which every non-timing path calls (run_one, seeds.root, stats.frozen_entropy).
    A verified state is remembered by the files' (path, mtime, size): any change re-hashes."""
    sums = PREREG / "SHA256SUMS"
    if not sums.exists():
        return False
    listed = _sums()
    sig = _stat_sig([sums] + [ROOT / n for _, n in listed if not n.startswith("@")])
    if sig in _FROZEN_OK:
        return True
    for digest, name in listed:
        if name.startswith("@"):
            continue
        p = ROOT / name
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"freeze manifest mismatch: {name}")
    _FROZEN_OK.add(sig)
    return True


def frozen_code_sha() -> str:
    for digest, name in _sums():
        if name == CODE_TREE_KEY:
            return digest
    raise CodeChangedError(f"prereg/SHA256SUMS has no {CODE_TREE_KEY} entry (A10 F-6): non-timing runs refused")


def check_code() -> str:
    """Raise CodeChangedError unless the freeze is valid and the code tree equals the frozen one."""
    if not frozen():
        raise CodeChangedError("not frozen")
    want, have = frozen_code_sha(), code_tree_sha()
    if want != have:
        raise CodeChangedError(f"code tree {have[:12]}... differs from the frozen {want[:12]}... (A10 F-6); a fix after "
                               "the freeze is an amendment and needs a new freeze manifest")
    return have


def code_tree_sha() -> str:
    """SHA-256 over src/, configs/, scripts/, pyproject.toml and uv.lock (sorted paths), for manifest.json."""
    h = hashlib.sha256()
    files = sorted((p for d in ("src", "configs", "scripts") for p in (ROOT / d).rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"),
                   key=lambda p: p.relative_to(ROOT).parts)          # Windows paths would sort without case
    files += [ROOT / "pyproject.toml", ROOT / "uv.lock"]
    for p in files:
        h.update(p.relative_to(ROOT).as_posix().encode()); h.update(b"\0")      # "/" on every platform
        h.update(p.read_bytes()); h.update(b"\0")
    return h.hexdigest()


def run_id(spec: dict) -> str:
    return hashlib.sha256(json.dumps(spec, sort_keys=True, default=str).encode()).hexdigest()
