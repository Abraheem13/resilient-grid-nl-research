"""Step 6: runner. Pre-freeze refusal, timing-only output, determinism, kill-and-resume bit identity, label-leak guard,
D-018 box invariants and box_change flags, spawn pool with run-level resume. Short runs (A5 shares the CPUs)."""
import json

import numpy as np
import pytest

from cvvbench.data import seeds
from cvvbench.runner import pool
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW


def spec(arm="B0", days=1, **kw):
    base = dict(feeder="case33bw", cell="33-ii", draw=D, seed=0, arm=arm, days=days)
    base.update(kw)
    return RunSpec(**base)


def test_prefreeze_refusal():
    with pytest.raises(seeds.FreezeError):
        run(spec(draw=0))
    with pytest.raises(seeds.FreezeError):
        run(spec(draw=1001))


def test_timing_only_manifest_has_no_outcome_fields(tmp_path):
    r = run(spec(), tmp_path / "b0")
    m = json.loads((tmp_path / "b0" / "manifest.json").read_text())
    assert m["status"] == "OK" and m["timing_only"] and not m["frozen"]
    banned = ("J", "cost", "vm", "violation", "box_change_minutes", "v_true", "trace")
    assert not any(b in k.lower() for k in m for b in banned if b != "J") and "J" not in m
    assert not list((tmp_path / "b0").glob("trace_day_*"))
    print(f"B0 case33bw 1 d: {r['cpu_loop_s_per_day']:.3f} CPU-s/day, setup {r['cpu_setup_s']:.1f} s, hash {r['traj_sha256'][:16]}")


def test_learning_arm_trace_refused_prefreeze():
    with pytest.raises(PermissionError):
        run(spec(arm="N3"), return_trace=True)


def test_deterministic_and_seed_sensitive():
    a = run(spec("U2"))["traj_sha256"]; b = run(spec("U2"))["traj_sha256"]; c = run(spec("U2", seed=1))["traj_sha256"]
    assert a == b and a != c


@pytest.mark.parametrize("arm", ["B0", "U2"])
def test_kill_and_resume_is_bit_identical(tmp_path, arm):
    full = run(spec(arm, days=3, ckpt_days=1))["traj_sha256"]
    d = tmp_path / arm
    r1 = run(spec(arm, days=3, ckpt_days=1), d, stop_after_day=2)
    assert r1["status"] == "INTERRUPTED" and list(d.glob("ckpt_*.npz"))
    r2 = run(spec(arm, days=3, ckpt_days=1), d)                 # restart: resumes from the day-2 checkpoint
    assert r2["status"] == "OK" and r2["traj_sha256"] == full and not list(d.glob("ckpt_*"))


def test_label_leak_guard():
    """Label-free B0: poisoned privileged values change nothing. Control: U2 (TRUTH) does change."""
    assert run(spec("B0"))["traj_sha256"] == run(spec("B0"), leak_probe=True)["traj_sha256"]
    assert run(spec("U2"))["traj_sha256"] != run(spec("U2"), leak_probe=True)["traj_sha256"]


def test_d018_box_invariants_and_box_change_flag():
    r = run(spec("U2", days=1, cell="33-ii"), return_trace=True)   # no-learning arm; in-memory only, nothing written
    T = r["trace"]
    assert np.all(np.abs(T["q"]) <= T["qmax"] + 1e-15)                          # never clips
    assert np.all(np.abs(T["q_c"]) <= 0.9 * T["qmax"] + 1e-15)                  # set-point box (1 - a_d) Q_max
    assert np.allclose(T["q"] - T["q_c"], T["d"], atol=1e-15) and np.all(np.abs(T["d"]) <= 0.1 * T["qmax"] + 1e-15)
    bc = T["box_change"]                                   # D-020 item 5: assert on the flag path, never print counts
    assert bc.dtype == bool and bc.shape == (1440,)


def test_mvrural_smoke():
    b0 = run(RunSpec("mvrural_x2", "MV-mix", D, 0, "B0", days=1))
    u2 = run(RunSpec("mvrural_x2", "MV-mix", D, 0, "U2", days=1, hp={"refresh": 15}))
    assert b0["status"] == u2["status"] == "OK" and u2["projection"]["nonconverged"] == 0
    print(f"MV-mix 1 d: B0 {b0['cpu_loop_s_per_day']:.3f}, U2/15 {u2['cpu_loop_s_per_day']:.3f} CPU-s/day; |V| {u2['n_vertices']}")


def test_spawn_pool_resumes_at_run_level(tmp_path):
    specs = [spec("B0"), spec("U2")]
    r1 = pool.run_matrix(specs, tmp_path, workers=1)
    r2 = pool.run_matrix(specs, tmp_path, workers=1)
    assert [x["status"] for x in r1] == ["OK", "OK"] and [x["status"] for x in r2] == ["SKIPPED_DONE"] * 2
    assert r1[0]["traj_sha256"] == run(spec("B0"))["traj_sha256"]       # spawn worker == in-process
