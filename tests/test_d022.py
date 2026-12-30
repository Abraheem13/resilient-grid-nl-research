"""D-022 (A6_tuning_schedules.md, FR_ruling_tuning_schedules.md): REC recording key, TP-1/TP-2 episodes, S-T episode,
33-i mixture visits, Sobol and OE seed keys, matrix rows. Timing draw / schedules only; no arm runs on a tuning draw
(those draws are refused before the freeze, which is itself tested)."""
import dataclasses
import pathlib
import pickle

import numpy as np
import pytest

from cvvbench.data import schedules, seeds
from cvvbench.grid import configs, regimes
from cvvbench.runner import matrix, offline, run_one
from cvvbench.runner.run_one import RunSpec, run

A7 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a7p3")


def test_rec_cell_refused_before_freeze_and_disjoint_streams(tmp_path):
    assert seeds.CELL_ID["REC"] not in {v for k, v in seeds.CELL_ID.items() if k != "REC"}
    with pytest.raises(seeds.FreezeError):
        offline.record("case33bw", 1000, tmp_path / "rec")
    with pytest.raises(seeds.FreezeError):
        run(RunSpec("case33bw", "REC", 1000, 0, "B0", days=1, topology_override="base"))
    with pytest.raises(ValueError):                                         # REC is base-topology only
        run(RunSpec("case33bw", "REC", seeds.TIMING_DRAW, 0, "B0", days=1))
    # stream keys of REC differ from TP-1 day 0 (same draw id and seed): compare the spawn keys, not values
    k_rec = seeds._key("case33bw", "REC", 1000, 0, seeds.STREAM["load"], 0)
    k_tp = seeds._key("case33bw", "TP-1", 1000, 0, seeds.STREAM["load"], 0)
    assert k_rec != k_tp


def test_rec_days_rule_on_timing_draw():
    d = offline.rec_days("case33bw", seeds.TIMING_DRAW)
    assert len(d) == 36 and all(10 * r <= x < 10 * r + 10 for r, x in enumerate(d))


def test_rec_timing_recording_shapes(tmp_path, monkeypatch):
    monkeypatch.setattr(offline, "REC_DAYS", 2)                            # 2 of 36 days: shapes only, short
    meta = offline.record("case33bw", seeds.TIMING_DRAW, tmp_path / "rec")
    assert meta["draw_class"] == "timing" and meta["status"] == ["OK"] and len(meta["days"]) == 2
    from cvvbench.runner import world
    W = world.get("case33bw")
    days, g0, _ = offline.load_recording(tmp_path / "rec", np.hstack([W.X0, W.R0]))
    assert len(days) == 2 and g0.shape == (12, 12) and days[0].S_phiz.shape == (12, 12)


def _tp_spec(cell, draw):
    return schedules.cell_spec(cell, draw=draw)


@pytest.mark.parametrize("cell,feeder,n_sw,n_ev", [("TP-1", "case33bw", 15, 28), ("TP-2", "mvrural_x2", 14, 32)])
def test_tp_episode_schedules(cell, feeder, n_sw, n_ev, monkeypatch):
    monkeypatch.setattr(seeds, "root", lambda draw: 12345)                  # schedule shape only; no arm, no outcome
    for k, draw in enumerate(schedules.TP_DRAWS):
        s = schedules.generate(cell, draw, _tp_spec(cell, draw))
        assert len(s.config) == 30 * 1440 and 112 * k <= s.profile_start < 112 * (k + 1) and s.profile_start + 29 <= 364
        sw = [e for e in s.entries if e["kind"] == "switch"]; ev = [e for e in s.entries if e["kind"] == "event"]
        sw_days = {e["t"] // 1440 for e in sw}
        assert len(sw) == n_sw and len(sw_days) == n_sw and len(ev) == n_ev
        assert not ({e["t"] // 1440 for e in ev} & sw_days)
        adm = [c.index for c in configs.event_admissible(feeder)]
        cf = [e["cfg"] for e in ev]
        assert len(set(cf)) == n_ev and set(cf) <= set(adm)                  # each configuration at most once
        if feeder == "case33bw":
            assert sorted(cf) == sorted(adm)                                 # every (iii) configuration exactly once
        span = 120
        on = sorted(e["t"] for e in ev)
        assert all(b - a >= span for a, b in zip(on, on[1:])) and on[-1] + span <= 30 * 1440
        assert all(sum(e["cfg"] == c.index for e in sw) == (3 if feeder == "case33bw" else 2)
                   for c in configs.load(feeder) if c.family == "ii")


def test_st_episode(monkeypatch):
    monkeypatch.setattr(seeds, "root", lambda draw: 12345)
    for cell in ("TP-1", "TP-2"):
        s = schedules.generate(cell, schedules.ST_DRAW, _tp_spec(cell, schedules.ST_DRAW))
        assert len(s.config) == 90 * 1440 and sum(e["kind"] == "event" for e in s.entries) == 3
        assert 0 <= s.profile_start <= 366 - 90


def test_tp_runs_refused_before_freeze():
    with pytest.raises(seeds.FreezeError):
        run(RunSpec("case33bw", "TP-1", 1000, 0, "B0", days=1))


def test_mixture_visits_33i():
    s = schedules.generate("33-i", seeds.TIMING_DRAW)
    v = s.visits
    assert len(v) + len(s.log) == 52 and len(v) >= 40
    for x in v:
        b = x["day"] // 7
        assert 7 * b <= x["day"] <= 7 * b + 6 and 540 <= x["t0"] <= 780 and x["r1"] != x["r2"] and 0.25 <= x["u"] <= 0.75
    assert all(e["mask_end"] - e["t"] == 360 for e in s.entries if e["kind"] == "mix_visit")
    assert np.all(s.config == 0)                                            # base topology
    s2 = schedules.generate("33-i", seeds.TIMING_DRAW)
    assert s2.visits == v                                                   # same for every seed and arm


def test_mixture_rescaling_in_exogenous_day():
    from cvvbench.data import exo
    from cvvbench.data import simbench_io
    from cvvbench.runner import world
    W = world.get("case33bw")
    s = schedules.generate("33-i", seeds.TIMING_DRAW); x = s.visits[0]
    sp = RunSpec("case33bw", "33-i", seeds.TIMING_DRAW, 0, "B0", sigma_n=0.0)
    ex = exo.ExoStreams("case33bw", "33-i", seeds.TIMING_DRAW, 0, n_load=W.n_load, n_pv=6, m=6, sigma_n=0.0)
    Lp = run_one._day_exo(W, sp, ex, x["day"], s)[0]
    ex.seek(x["day"])
    Lp0 = run_one._day_exo(W, sp, ex, x["day"], None)[0]
    sl = slice(x["t0"], x["t0"] + 240)
    assert np.allclose(Lp[sl], Lp0[sl] * x["L_fac"]) and np.array_equal(Lp[:x["t0"]], Lp0[:x["t0"]])
    lm, _ = simbench_io.aggregate_shapes()
    seg = exo.interp15(lm[:, None], x["t"], 240)[:, 0]
    cen, _ = regimes.centroids()
    assert np.isclose((seg * x["L_fac"]).mean(), (x["u"] * cen[x["r1"]] + (1 - x["u"]) * cen[x["r2"]])[0])


@pytest.mark.skipif(not (A7 / "fam12_case33bw.pkl").exists(), reason="A7's G1 pickle (reference) absent")
def test_regime_centroids_vs_a7():
    cen, lab = regimes.centroids()
    a = np.asarray(pickle.load(open(A7 / "fam12_case33bw.pkl", "rb"))["labels"])
    H = regimes.hourly_features()
    ca = np.array([H[a == k].mean(0) for k in range(8)])
    agree = float(np.mean(lab == a)); dc = float(np.abs(cen - ca).max())
    assert agree > 0.99 and dc < 5e-3
    print(f"regime centroids: label agreement with A7 {agree:.4f}, max centroid diff {dc:.2e} (multiplier units)")


def test_sobol_and_oe_keys(monkeypatch):
    monkeypatch.setattr(seeds, "root", lambda draw: 777)
    a = seeds.sobol_points("case33bw", "N3", 8, 64); b = seeds.sobol_points("case33bw", "N3", 8, 64)
    c = seeds.sobol_points("case33bw", "B9", 4, 32)
    assert a.shape == (64, 8) and np.array_equal(a, b) and c.shape == (32, 4) and np.all((a >= 0) & (a < 1))
    assert not np.array_equal(seeds.sobol_points("mvrural_x2", "N3", 8, 64), a)
    r1 = seeds.oe_rng("case33bw", "N3").random(3); r2 = seeds.oe_rng("case33bw", "N3").random(3)
    assert np.array_equal(r1, r2) and not np.array_equal(r1, seeds.oe_rng("case33bw", "N1").random(3))
    with pytest.raises(ValueError):
        seeds.oe_rng("case33bw", "N3", 1001)


def test_matrix_tuning_and_st_rows():
    doc = matrix.generate(None, secondaries=("T",), draft=True)
    ts = doc["tuning_summary"]
    # A7 F-1: B1 has 5 dims and 64 trials (arms.yaml); TP-1 = 8 x 32 + 5 x 64, TP-2 = 4 x 32 + 2 x 64
    assert ts["tuning/TP-1"]["runs"] == 3 * (8 * 32 + 5 * 64) and ts["tuning/TP-2"]["runs"] == 3 * (4 * 32 + 2 * 64)
    assert ts["tuning_ref/TP-1"]["runs"] == 6 and ts["tuning_untuned/TP-1"]["runs"] == 3   # B0: one run per draw
    assert doc["n_tuning_runs"] == 1728 + 768 + 12 + 6
    st = doc["summary"]
    assert st["secondary_T/TP-1"]["runs"] == 13 * 4 and st["secondary_T/TP-2"]["runs"] == 6 * 4
    r = next(x for x in doc["runs"] if x["cell_role"] == "secondary_T" and x["arm"] == "N3")
    rs = matrix.to_runspec(r, {"case33bw": {"N3": {"top1": {"a": 1.0}}}}, "/x")
    assert rs.hp == {"a": 1.0, "K": 90, "k_w": 48}         # I-103: N3 gets the feeder's declared sizes (C2 = 15)
    assert rs.offline_state.endswith("case33bw/N3/top1") and rs.draw == 1003 and rs.days == 90
