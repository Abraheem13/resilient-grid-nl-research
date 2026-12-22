"""Golden trajectory hashes (A8 §4): 1-day timing-draw episodes must reproduce bit for bit under the pins."""
import json
import pathlib

import pytest

from cvvbench.runner.run_one import RunSpec, run

G = json.loads((pathlib.Path(__file__).parent / "golden" / "timing_draw2000.json").read_text())


@pytest.mark.parametrize("key", sorted(G))
def test_golden(key):
    s = dict(G[key]["spec"])
    r = run(RunSpec(**s))
    assert r["status"] == "OK" and r["traj_sha256"] == G[key]["traj_sha256"]
