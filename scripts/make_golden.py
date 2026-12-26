"""Generate tests/golden/timing_draw2000.json: strict trajectory hashes of 1-day timing-draw episodes (no outcome
values). Run only on the reference container under the pins of cvvbench._env; the orchestrator reviews any change."""
import json
import pathlib
import sys

import cvvbench  # noqa: F401
from cvvbench.runner.run_one import RunSpec, run

# (feeder, cell, arm, hp, first_day): day 0 of each cell, plus the first day with a switch (33-ii day 3; MV-mix day 1
# carries a switch) and B1/B_nc on the 33-iii day-0 events (reconnect rule, D-020 item 2). 366-day year (I-058).
CASES = [("case33bw", "33-ii", "B0", {}, 0), ("case33bw", "33-ii", "U2", {}, 0), ("case33bw", "33-iii", "B0", {}, 0),
         ("mvrural_x2", "MV-mix", "B0", {}, 0), ("mvrural_x2", "MV-mix", "U2", {"refresh": 15}, 0),
         ("case33bw", "33-ii", "B0", {}, 3), ("case33bw", "33-iii", "B1", {}, 0), ("case33bw", "33-iii", "B_nc", {}, 0),
         ("case33bw", "33-i", "U2", {}, 0), ("mvrural_x2", "MV-mix", "B0", {}, 1),
         ("case33bw", "33-i", "B0", {}, 6)]                       # first 33-i mixture-visit day of draw 2000 (D-022)


def key(f, c, a, d):
    return f"{f}/{c}/{a}" + (f"/day{d}" if d else "")


def compute():
    out = {}
    for f, c, a, hp, d in CASES:
        r = run(RunSpec(f, c, 2000, 0, a, days=d + 1, hp=hp), first_day=d)
        out[key(f, c, a, d)] = dict(spec=r["spec"], first_day=d, traj_sha256=r["traj_sha256"], status=r["status"])
    return out


if __name__ == "__main__":
    g = compute()
    p = pathlib.Path(__file__).resolve().parents[1] / "tests" / "golden" / "timing_draw2000.json"
    if "--write" in sys.argv:
        p.write_text(json.dumps(g, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(json.dumps({k: v["traj_sha256"][:16] for k, v in g.items()}, indent=1))
