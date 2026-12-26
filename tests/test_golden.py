"""Golden trajectory hashes (A8 §4): 1-day timing-draw episodes must reproduce bit for bit under the pins.
Regenerated in wave 2 for the 366-day year (I-058) and the D-020 rules (reconnect, D4 cadence, PV clip).

Per platform (native Windows fallback): tests/golden/timing_draw2000.json is the Linux x86-64 reference; another
platform uses tests/golden/<platform>/timing_draw2000.json when present (made there by scripts/make_golden.py --write
after test_golden_tolerance.py passed there). Without its own file, a platform must match the Linux bits, or the key
is skipped with the reason and test_golden_tolerance.py is the gate (cvvbench.runner.golden)."""
import pytest

from cvvbench.runner import golden
from cvvbench.runner.run_one import RunSpec, run

TAG = golden.platform_tag()
OWN = golden.has_own_hashes(TAG)
G = golden.load(golden.golden_path(TAG))


@pytest.mark.parametrize("key", sorted(G))
def test_golden(key):
    s = dict(G[key]["spec"])
    r = run(RunSpec(**s), first_day=int(G[key].get("first_day", 0)))
    assert r["status"] == "OK"
    if r["traj_sha256"] != G[key]["traj_sha256"] and not OWN:
        pytest.skip(f"{TAG}: bits differ from the Linux reference and there is no tests/golden/{TAG}/ file; "
                    f"the tolerance test (test_golden_tolerance.py) is the check on this platform")
    assert r["traj_sha256"] == G[key]["traj_sha256"]
