"""Generate tests/golden/timing_draw2000.json: strict trajectory hashes of 1-day timing-draw episodes (no outcome
values). Run only on the reference container under the pins of cvvbench._env; the orchestrator reviews any change."""
import json
import pathlib
import sys

import cvvbench  # noqa: F401
from cvvbench.runner.run_one import RunSpec, run

CASES = [("case33bw", "33-ii", "B0", {}), ("case33bw", "33-ii", "U2", {}), ("case33bw", "33-iii", "B0", {}),
         ("mvrural_x2", "MV-mix", "B0", {}), ("mvrural_x2", "MV-mix", "U2", {"refresh": 15})]


def compute():
    out = {}
    for f, c, a, hp in CASES:
        r = run(RunSpec(f, c, 2000, 0, a, days=1, hp=hp))
        out[f"{f}/{c}/{a}"] = dict(spec=r["spec"], traj_sha256=r["traj_sha256"], status=r["status"])
    return out


if __name__ == "__main__":
    g = compute()
    p = pathlib.Path(__file__).resolve().parents[1] / "tests" / "golden" / "timing_draw2000.json"
    if "--write" in sys.argv:
        p.write_text(json.dumps(g, indent=1, sort_keys=True))
    print(json.dumps({k: v["traj_sha256"][:16] for k, v in g.items()}, indent=1))
