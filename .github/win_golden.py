"""Golden episodes on this platform against the Linux reference: hash equality and the largest relative difference of the
per-tick cost, voltage-violation integral and set-point trace sums. Non-learning arms of draw 2000 only."""
import json
import pathlib
import sys

import cvvbench  # noqa: F401
import numpy as np
from cvvbench.runner.run_one import RunSpec, run

if __name__ == "__main__":
    here = pathlib.Path(__file__).resolve().parent
    G = json.loads((here.parent / "tests" / "golden" / "timing_draw2000.json").read_text(encoding="utf-8"))
    ref_p = here / "win_golden_ref.json"
    out = {}
    for k in sorted(G):
        r = run(RunSpec(**dict(G[k]["spec"])), first_day=int(G[k].get("first_day", 0)), return_trace=True)
        rec = dict(status=r["status"], same_hash=r["traj_sha256"] == G[k]["traj_sha256"])
        for n, z in (r.get("trace") or {}).items():
            z = np.asarray(z)
            if z.dtype.kind in "fiub" and z.size:
                rec[n] = [float(np.nansum(np.abs(z.astype(float)))), int(z.size)]
        out[k] = rec
    if "--write" in sys.argv:
        ref_p.write_text(json.dumps(out, indent=0, sort_keys=True), encoding="utf-8", newline="\n"); print(len(out)); sys.exit()
    ref = json.loads(ref_p.read_text(encoding="utf-8")); worst = {}
    for k, v in ref.items():
        for n, x in v.items():
            if isinstance(x, list):
                y = out[k].get(n, [float("nan"), -1])
                rel = abs(y[0] - x[0]) / max(abs(x[0]), 1e-12) if y[1] == x[1] else float("inf")
                q = n
                worst[q] = max(worst.get(q, 0.0), rel)
    print("::notice::golden hash equal", sum(v["same_hash"] for v in out.values()), "of", len(out),
          "; status", sorted({v["status"] for v in out.values()}))
    print("::notice::largest relative difference of the daily sums:", "; ".join(f"{k} {v:.1e}" for k, v in sorted(worst.items())))
