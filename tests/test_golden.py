"""Golden trajectory hashes (A8 §4): 1-day timing-draw episodes must reproduce bit for bit under the pins.
Regenerated in wave 2 for the 366-day year (I-058) and the D-020 rules (reconnect, D4 cadence, PV clip)."""
import json
import pathlib

import pytest

from cvvbench.runner.run_one import RunSpec, run

G = json.loads((pathlib.Path(__file__).parent / "golden" / "timing_draw2000.json").read_text())


@pytest.mark.parametrize("key", sorted(G))
def test_golden(key):
    s = dict(G[key]["spec"])
    r = run(RunSpec(**s), first_day=int(G[key].get("first_day", 0)))
    assert r["status"] == "OK" and r["traj_sha256"] == G[key]["traj_sha256"]
