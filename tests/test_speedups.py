"""Step 7: the four adopted speed-ups (A8 §7.6 e5; D-019 C4, item 9) are exact (or within the stated tolerance)."""
import time

import numpy as np

from cvvbench.data import seeds
from cvvbench.estimators.reference_arms import B0
from cvvbench.runner import run_one, world
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW


def test_cut1_world_built_once_per_process():
    world.get("case33bw")
    t = time.process_time(); w2 = world.get("case33bw"); dt = time.process_time() - t
    assert w2 is world.get("case33bw") and dt < 0.01


class B0Projected(B0):
    constant_estimate = False         # forces the projection every tick


def test_cut2_b0_projection_skip_is_exact(monkeypatch):
    ref = run(RunSpec("case33bw", "33-ii", D, 0, "B0", days=1))
    reg = dict(run_one._registry(), B0=B0Projected)
    monkeypatch.setattr(run_one, "_registry", lambda: reg)
    forced = run(RunSpec("case33bw", "33-ii", D, 0, "B0", days=1))
    monkeypatch.undo()
    assert forced["projection"]["calls"] == 1440 and ref["projection"]["calls"] == 0
    assert forced["traj_sha256"] == ref["traj_sha256"]
    print(f"cut 2: B0 with projection {forced['cpu_parts_s']['proj']:.3f} s/day of projection CPU, skipped: 0 calls, same hash")


def test_cut3_wolfe3_closed_loop_agreement():
    a = run(RunSpec("case33bw", "33-ii", D, 0, "U2", days=1, projection="wolfe2"), return_trace=True)
    b = run(RunSpec("case33bw", "33-ii", D, 0, "U2", days=1, projection="wolfe3"), return_trace=True)   # ratified, D-021
    assert a["projection"]["method"] == "wolfe2" and b["projection"]["method"] == "wolfe3"
    dq = np.abs(a["trace"]["q_c"] - b["trace"]["q_c"]).max() / a["trace"]["qmax"].max()
    print(f"cut 3: U2 1 d wolfe3 vs wolfe2: max |dq_c|/Q_max {dq:.1e}; proj CPU {b['cpu_parts_s']['proj']:.3f} vs {a['cpu_parts_s']['proj']:.3f} s")
    assert dq <= 1e-9


def test_cut4_fast_sensitivity_is_default_and_exact():
    W = world.get("mvrural_x2"); P = W.plants[0]
    from cvvbench.grid import operating
    Lp, Lq, Gp = operating.injections(W.F, "mean")
    V = P.solve(P.S_from(Lp, Lq, Gp))
    n = 200
    t = time.process_time(); [P.sens_q(V) for _ in range(n)]; tf = (time.process_time() - t) / n
    t = time.process_time(); [P.sens_q_reference(V) for _ in range(n)]; tr = (time.process_time() - t) / n
    print(f"cut 4: MV sens {1e3*tf:.2f} ms (default) vs {1e3*tr:.2f} ms (A7 dense)")
    assert np.abs(P.sens_q(V) - P.sens_q_reference(V)).max() <= 1e-12 * np.abs(P.sens_q_reference(V)).max()
