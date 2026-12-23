"""I-075: the whole post-freeze path, on a TEMPORARY copy of the repository's code and prereg/ with a dummy
SHA256SUMS and dummy entropies. The repository's own prereg/ is never written (asserted).

The copy is imported in a subprocess (PYTHONPATH = the copy's src), so every `__file__`-relative prereg path
(seeds.PREREG, manifest.PREREG, protocol.metrics.v_ref_for, protocol.stats.frozen_entropy) resolves to the copy.
Checked: seeds.root (seeds.root_entropy), manifest.frozen (hash check, and a tampered file), v_ref per feeder,
analysis entropy, and a zero-day B0 run on an evaluation draw (no tick, no outcome; no learning arm)."""
import json
import os
import pathlib
import shutil
import subprocess
import sys

import pytest
import yaml

REPO = pathlib.Path(__file__).resolve().parents[1]
DUMMY_ROOT, DUMMY_STATS = 123456789012345, 987654321098765

CHILD = r'''
import json, hashlib, pathlib, sys
import cvvbench
from cvvbench.data import seeds, schedules, frozen as fz
from cvvbench.runner import manifest
from cvvbench.protocol import metrics, stats
out = dict(pkg=cvvbench.__file__, prereg=str(seeds.PREREG), manifest_prereg=str(manifest.PREREG))
out["frozen"] = manifest.frozen()
out["root_eval"] = seeds.root(0); out["root_tuning"] = seeds.root(1000); out["root_timing"] = seeds.root(2000)
out["v_ref"] = {f: metrics.v_ref_for(f) for f in ("case33bw", "mvrural_x2")}
out["analysis_entropy"] = stats.frozen_entropy()
out["sched_events"] = sum(e["kind"] == "event" for e in schedules.generate("33-iii", 0).entries)
out["oe"] = float(seeds.oe_rng("case33bw", "N3").random()); out["sobol_shape"] = list(seeds.sobol_points("case33bw", "B2", 3, 32).shape)
try:
    from cvvbench.runner.run_one import RunSpec, run
    r = run(RunSpec("case33bw", "33-ii", 0, 0, "B0", days=0))
    out["run"] = dict(status=r["status"], frozen=r["frozen"], timing_only=r["timing_only"])
except fz.FrozenInputError as e:
    out["run"] = dict(skipped=str(e))
th = pathlib.Path(seeds.PREREG) / "thresholds.yaml"
th.write_text(th.read_text() + "\n# tampered\n")
try:
    manifest.frozen(); out["tamper"] = "not detected"
except RuntimeError as e:
    out["tamper"] = "detected"
print("RESULT " + json.dumps(out))
'''


def _copy(tmp):
    for d in ("src", "configs", "scripts", "prereg"):
        shutil.copytree(REPO / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "SHA256SUMS"))
    for f in ("pyproject.toml", "uv.lock"):
        shutil.copy2(REPO / f, tmp / f)
    th = tmp / "prereg" / "thresholds.yaml"
    doc = yaml.safe_load(th.read_text())
    assert doc["seeds"]["root_entropy"] is None and doc["statistics"]["analysis_entropy"] is None   # repo: placeholders
    txt = th.read_text()
    txt = txt.replace("  root_entropy: null", f"  root_entropy: {DUMMY_ROOT}", 1)
    txt = txt.replace("  analysis_entropy: null", f"  analysis_entropy: {DUMMY_STATS}", 1)
    th.write_text(txt)
    import hashlib
    lines = [f"{hashlib.sha256((tmp / n).read_bytes()).hexdigest()}  {n}" for n in ("prereg/thresholds.yaml", "prereg/preregistration.md")]
    from cvvbench.runner import manifest                 # A10 F-6: the copy's code tree is part of the freeze
    real = manifest.ROOT
    try:
        manifest.ROOT = tmp; lines.append(f"{manifest.code_tree_sha()}  {manifest.CODE_TREE_KEY}")
    finally:
        manifest.ROOT = real
    (tmp / "prereg" / "SHA256SUMS").write_text("\n".join(lines) + "\n")


def test_post_freeze_path_on_temporary_prereg(tmp_path):
    assert not (REPO / "prereg" / "SHA256SUMS").exists()
    _copy(tmp_path)
    env = dict(os.environ, PYTHONPATH=str(tmp_path / "src"))
    p = subprocess.run([sys.executable, "-c", CHILD], env=env, capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr[-3000:]
    out = json.loads(next(l for l in p.stdout.splitlines() if l.startswith("RESULT "))[7:])
    assert pathlib.Path(out["pkg"]).is_relative_to(tmp_path) and pathlib.Path(out["prereg"]) == tmp_path / "prereg"
    assert pathlib.Path(out["manifest_prereg"]) == tmp_path / "prereg"
    assert out["frozen"] is True
    assert out["root_eval"] == out["root_tuning"] == DUMMY_ROOT and out["root_timing"] == 20261222
    feeders = {f: yaml.safe_load((REPO / "configs" / "feeders" / f"{f}.yaml").read_text())["v_ref"] for f in out["v_ref"]}
    assert out["v_ref"] == feeders == {"case33bw": 1.0, "mvrural_x2": 1.025}       # thresholds agree with the feeders
    assert out["analysis_entropy"] == DUMMY_STATS
    assert out["sched_events"] > 0 and out["sobol_shape"] == [32, 3] and 0 <= out["oe"] < 1
    if "skipped" in out["run"]:
        if not os.environ.get("CVVBENCH_ALLOW_MISSING_FROZEN"):
            pytest.fail(out["run"]["skipped"])
    else:
        assert out["run"] == dict(status="OK", frozen=True, timing_only=False)
    print("post-freeze run:", out["run"])
    assert out["tamper"] == "detected"
    assert not (REPO / "prereg" / "SHA256SUMS").exists()                              # repository untouched


def test_root_refuses_null_entropy_after_freeze(tmp_path, monkeypatch):
    from cvvbench.data import seeds
    from cvvbench.runner import manifest
    (tmp_path / "SHA256SUMS").write_text(f"{manifest.code_tree_sha()}  {manifest.CODE_TREE_KEY}\n")
    (tmp_path / "thresholds.yaml").write_text("seeds:\n  root_entropy: null\n")
    monkeypatch.setattr(manifest, "PREREG", tmp_path)                          # seeds.root reads via manifest (F-6)
    with pytest.raises(seeds.FreezeError):
        seeds.root(0)
    (tmp_path / "thresholds.yaml").write_text("seeds:\n  root_entropy: 20261222\n")
    with pytest.raises(seeds.FreezeError):                                           # timing entropy refused
        seeds.root(0)
    (tmp_path / "thresholds.yaml").write_text("seeds:\n  root_entropy: 42\n")
    assert seeds.root(0) == 42 and seeds.root(2000) == seeds.ROOT_TIMING
