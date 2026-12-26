"""D1-D3 estimator probe (prompt 2026-12-25_estimator_probe, A8; format A8_wave2_report.md §22.1). Timing draw 2000,
non-learning arms only (B0 constant, U2 truth-based; the F_IV path with a stand-in arm). Independent reference: the
probe ticks from the schedule by hand, the estimates from return_trace-free re-runs at the same ticks."""
import json

import numpy as np
import pytest

from cvvbench.data import schedules, seeds
from cvvbench.runner import loader, manifest, pool, probe
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW


def sp(arm="U2", days=3, cell="33-ii", **kw):
    return RunSpec("case33bw", cell, D, 0, arm, days=days, ckpt_days=1, **kw)


def test_probe_points_by_hand():
    ent = [dict(t=100, end=130), dict(t=500, end=530), dict(t=2000, end=2100)]
    p = probe.probe_points(ent, 0, 1439)
    assert p == {0: [(0, -1)], 99: [(2, -1)], 129: [(1, 0)], 499: [(2, 0)], 529: [(1, 1)], 1439: [(3, -1)]}
    assert probe.probe_points([dict(t=1, end=1440)], 0, 1439)[1439] == [(1, 0), (3, -1)]


def test_probe_file_content_and_not_written_without_estimate(tmp_path):
    s = sp("U2"); d = tmp_path / "u2"
    r = run(s, d)
    pr = probe.read_probe(d)
    sched = schedules.generate(s.cell, s.draw, schedules.cell_spec(s.cell, s.feeder, s.draw))
    want = probe.probe_points(sched.entries, 0, s.days * 1440 - 1)
    rows = [(t, ro, j) for t in sorted(want) for ro, j in want[t]]
    assert list(zip(pr["t"].tolist(), pr["role"].tolist(), pr["entry"].tolist())) == rows
    assert pr["X_raw"].shape == pr["X_proj"].shape == (len(rows), 6, 6) and pr["meta"]["complete"]
    assert pr["meta"]["instrument"] is None and "lam_min" not in pr                 # U2 has no F_IV
    for i, (t, ro, j) in enumerate(rows):
        if j >= 0:
            assert pr["entry_cfg"][i] == sched.entries[j]["cfg"] and pr["entry_kind"][i] == sched.entries[j]["kind"]
    assert np.array_equal(pr["proj_active"], [not np.array_equal(a, b) for a, b in zip(pr["X_raw"], pr["X_proj"])])
    assert r["probe"] == dict(stored=True, rows=len(rows), hours=0)
    r = run(sp("B1"), tmp_path / "b1")
    assert r["probe"] is None and probe.read_probe(tmp_path / "b1") is None             # no estimate: "not stored"
    run(sp("B0", days=1), tmp_path / "b0")
    b0 = probe.read_probe(tmp_path / "b0")
    from cvvbench.runner import world
    assert np.array_equal(b0["X_proj"], np.broadcast_to(world.get("case33bw").V[0], b0["X_proj"].shape))


def test_probe_resume_identical_and_fiv_hourly(tmp_path, monkeypatch):
    """Resume gives the same file; the hourly eigenvalues follow a stand-in F_IV (U2 with an attached FIV)."""
    from cvvbench.estimators.common import FIV
    from cvvbench.estimators import reference_arms as RA
    real_init = RA.U2.__init__

    def init(self, hp, ctx, rng):
        real_init(self, hp, ctx, rng); self.fiv = FIV(2 * ctx.m)
    real_step = RA.U2.step

    def step(self, obs, priv):
        if obs.phi is not None:
            self.fiv.step(obs.t, np.asarray(obs.phi, float), np.asarray(obs.z, float), obs.y)
        return real_step(self, obs, priv)
    monkeypatch.setattr(RA.U2, "__init__", init); monkeypatch.setattr(RA.U2, "step", step)
    sd, ld = RA.U2.state_dict, RA.U2.load_state_dict
    monkeypatch.setattr(RA.U2, "state_dict", lambda self: dict(sd(self), **self.fiv.state()))
    monkeypatch.setattr(RA.U2, "load_state_dict", lambda self, s: (ld(self, s), self.fiv.load(s)) and None)
    a = run(sp("U2"), tmp_path / "a")
    assert run(sp("U2"), tmp_path / "b", stop_after_day=1)["status"] == "INTERRUPTED"
    b = run(sp("U2"), tmp_path / "b")
    assert a["traj_sha256"] == b["traj_sha256"]
    pa, pb = probe.read_probe(tmp_path / "a"), probe.read_probe(tmp_path / "b")
    assert sorted(pa) == sorted(pb) and pa["meta"] == pb["meta"]
    for k in pa:
        if k != "meta":
            assert np.array_equal(pa[k], pb[k]), k
    assert np.array_equal(pa["h_t"], np.arange(0, 3 * 1440, 60)) and pa["meta"]["instrument"] == "S_zz"
    assert np.all(pa["lam_min"] <= pa["lam_max"]) and pa["lam_max"][-1] > 0


def test_probe_withheld_for_learning_arm_before_freeze(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "LEARNING_ARMS", frozenset({"U2"}))
    r = run(sp("U2", days=1), tmp_path / "w")
    m = json.loads((tmp_path / "w" / "manifest.json").read_text())
    assert "probe" not in r and "probe" not in m and probe.read_probe(tmp_path / "w") is None
