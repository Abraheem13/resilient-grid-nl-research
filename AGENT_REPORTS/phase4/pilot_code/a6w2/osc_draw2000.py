"""A6 §10 evidence (1): the oscillation detector (control/oscillation.py, rule frozen before this run) on the TIMING
draw 2000, non-learning arms only (B0, B1 at the runner's default droop, B5, B6, B8, U1, U2), both feeders, one seed,
the full schedule of the timing cells 33-ii and MV-mix. Only q_c = q - d and Q_max are read from the trace; no cost,
voltage or violation field is read, printed or written. Output: n_osc, oscillation ticks, R2max / r_hat percentiles
and the threshold sweep. Run: uv run python osc_draw2000.py <scratch_dir> <out.json>
"""
import cvvbench._env  # noqa: F401  (must come before numpy: pinned OpenBLAS settings)
import json
import pathlib
import sys
import time

import numpy as np

from cvvbench.control import oscillation as OS
from cvvbench.data import seeds
from cvvbench.runner import offline, run_one
from cvvbench.runner.run_one import RunSpec

ARMS = ("B0", "B1", "B5", "B6", "B8", "U1", "U2")
LABEL = {"B8": 30}


def main(scratch, out_json, days=None, arms=ARMS):
    scratch = pathlib.Path(scratch); scratch.mkdir(parents=True, exist_ok=True)
    rows = []
    for f, c in (("case33bw", "33-ii"), ("mvrural_x2", "MV-mix")):
        rec = scratch / f"rec_{f}"
        for arm in arms:
            hp = {"refresh": 15} if (arm == "U2" and c == "MV-mix") else {}
            kw = dict(label_latency=LABEL.get(arm))
            if getattr(run_one.estimator_class(arm), "uses_fiv", False):
                if not offline.gamma0_path(rec).exists():
                    offline.record(f, seeds.TIMING_DRAW, rec)
                kw["gamma0"] = str(offline.gamma0_path(rec))
            t0 = time.process_time()
            r = run_one.run(RunSpec(f, c, seeds.TIMING_DRAW, 0, arm, hp=hp, **kw, **({} if days is None else {'days': days})), return_trace=True)
            tr = r.pop("trace")
            qc = np.asarray(tr["q"], float) - np.asarray(tr["d"], float)          # q_c,t = q_t - d_t
            qmax = np.asarray(tr["qmax"], float)
            del tr
            m = qc.shape[1]
            det = OS.OscDetector(m)                                               # the online rule, tick by tick
            for k in range(len(qc)):
                det.update(qc[k], qmax[k])
            st = OS.trace_stats(qc, qmax)
            qbar = qmax.mean(1)
            sweep = {f"R2>={a},r>={b}": OS.count_events(st, r2_min=a, r_hat_min=b)
                     for a in (0.5, 0.6, 0.7, 0.8, 0.9) for b in (0.9, 0.95, 0.97, 0.99, 1.0)}
            assert (det.n_osc, det.n_osc_ticks) == OS.count_events(st)
            row = dict(feeder=f, cell=c, arm=arm, status=r["status"], days=r["days"], ticks=len(qc),
                       n_osc=det.n_osc, osc_ticks=det.n_osc_ticks,
                       r2_p50_p99_max=[float(x) for x in np.nanpercentile(st[:, 1], [50, 99, 100])],
                       rhat_p50_p99_max=[float(x) for x in np.nanpercentile(st[:, 2], [50, 99, 100])],
                       sweep=sweep, cpu_s=time.process_time() - t0)
            rows.append(row)
            print(f"{f:10s} {c:7s} {arm:4s} {r['status']:3s} days={r['days']} n_osc={det.n_osc} ticks={det.n_osc_ticks} "
                  f"R2 p99/max={row['r2_p50_p99_max'][1]:.3f}/{row['r2_p50_p99_max'][2]:.3f} "
                  f"r_hat p99/max={row['rhat_p50_p99_max'][1]:.3f}/{row['rhat_p50_p99_max'][2]:.3f} "
                  f"cpu={row['cpu_s']:.0f}s", flush=True)
            json.dump(rows, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None,
         tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 else ARMS)
