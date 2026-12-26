"""Step 1: environment pins and lock file."""
import pathlib
import subprocess
import sys

import cvvbench._env as env

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_pins_effective():
    rec = env.check(strict=True)          # raises if any BLAS pool has >1 thread or OpenBLAS is not Haswell
    assert rec["pins"]["OPENBLAS_CORETYPE"] == "Haswell"


def test_pins_hold_in_spawned_worker():
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(1) as pool:
        rec = pool.apply(_worker_check)
    assert rec == []


def _worker_check():
    import cvvbench._env as e
    return e.check(strict=False)["problems"]


def test_import_numpy_first_is_detected():
    code = "import numpy, cvvbench._env as e; print(e.check(strict=False)['numpy_loaded_first'])"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
    assert out == "True"


def test_lock_matches_pyproject():
    """Every exact pin in pyproject.toml appears with that version in uv.lock."""
    import re
    import tomllib
    pj = tomllib.loads((ROOT / "pyproject.toml").read_text())
    lock = (ROOT / "uv.lock").read_text()
    for dep in pj["project"]["dependencies"]:
        name, ver = dep.split("==")
        pat = rf'name = "{re.escape(name.lower())}"\nversion = "{re.escape(ver)}"'
        assert re.search(pat, lock, flags=re.I), f"{name}=={ver} not in uv.lock"


def test_code_tree_sha_covers_names_and_contents(tmp_path, monkeypatch):
    """The freeze guard: a changed byte or a renamed file changes the hash; the order and "/" are the same on Windows."""
    import hashlib
    from cvvbench.runner import manifest
    for d in ("src", "configs", "scripts"):
        (tmp_path / d).mkdir()
    F = {"src/B.py": b"1", "src/a.py": b"2", "src/a/z.py": b"3", "configs/c.yaml": b"4", "scripts/s.py": b"5"}
    (tmp_path / "src" / "a").mkdir()
    for n, b in F.items():
        (tmp_path / n).write_bytes(b)
    (tmp_path / "pyproject.toml").write_bytes(b"6"); (tmp_path / "uv.lock").write_bytes(b"7")
    monkeypatch.setattr(manifest, "ROOT", tmp_path)
    order = ["configs/c.yaml", "scripts/s.py", "src/B.py", "src/a/z.py", "src/a.py", "pyproject.toml", "uv.lock"]
    h = hashlib.sha256()
    for n in order:
        h.update(n.encode() + b"\0" + (tmp_path / n).read_bytes() + b"\0")
    first = manifest.code_tree_sha()
    assert first == h.hexdigest()
    (tmp_path / "src" / "a.py").write_bytes(b"x"); second = manifest.code_tree_sha()
    (tmp_path / "src" / "a.py").rename(tmp_path / "src" / "b.py")
    assert len({first, second, manifest.code_tree_sha()}) == 3
