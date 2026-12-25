"""Wave 2 (A8): 366-day year (I-053/I-058), day-buffer release (I-056), declared library (IR-3), B3 excitation hook
(IR-1, D-020 item 9), offline-state refusal (IR-2, I-055, D-020 items 7, 11), D-020 items 1-5.

No learning arm is constructed on feeder data, and no arm other than B_nc, B0, B1, U2 or a stub runs a closed loop.
Box-change counts are asserted on the flag path, never printed (D-020 item 5)."""
import dataclasses
import json
import pathlib
import pickle
import sys
import tracemalloc

import numpy as np
import pytest

from cvvbench.data import exo, schedules, seeds
from cvvbench.estimators import base
from cvvbench.grid import configs, library
from cvvbench.runner import offline, run_one, world
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW
A5 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3/code")
A7 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a7p3")


# ------------------------------------------------------------------------------------- 366-day year (I-053, I-058)

def test_year_is_366_days():
    assert schedules.MIN_YEAR == 527_040 and RunSpec("case33bw", "33-i", D, 0, "B0").days == 366
    for cell in ("33-i", "33-ii", "33-iii", "MV-mix"):
        s = schedules.generate(cell, D)
        assert len(s.config) == 527_040
    mix = schedules.generate("MV-mix", D)
    sw_days = {e["t"] // 1440 for e in mix.entries if e["kind"] == "switch"}
    ev_days = {e["t"] // 1440 for e in mix.entries if e["kind"] == "event"}
    assert len(sw_days) == 168 and 366 - len(sw_days) == 198 and not (sw_days & ev_days)
    assert sum(e["kind"] == "event" for e in schedules.generate("33-iii", D).entries) == 12
    half = dataclasses.replace(schedules.CELLS["MV-mix"], days=183)             # ladder step (iii): counts scale
    h = schedules.generate("MV-mix", D, half)
    assert sum(e["kind"] == "event" for e in h.entries) == 6
    assert sum(e["kind"] == "switch" for e in h.entries) == 12 * 7


def test_event_end_rule_switch():
    sp = dataclasses.replace(schedules.CELLS["33-iii"], days=2, lambda_ev=8)
    s = schedules.generate("33-iii", D, sp)
    span = max(sp.W, sp.D_r)
    assert all(e["t"] + span <= 2 * 1440 for e in s.entries)                    # D-020 item 3: redrawn
    with pytest.raises(ValueError):
        schedules.generate("33-iii", D, dataclasses.replace(sp, event_end_rule="wrap"))


# ------------------------------------------------------------------------------------- reconnect (D-020 item 2)

@pytest.mark.skipif(not (A5 / "f33.py").exists(), reason="A5's G2 code (independent reference) not on this host")
def test_restored_ders_match_a5_g2_island_rule():
    sys.path.insert(0, str(A5))
    try:
        import f33
    finally:
        sys.path.remove(str(A5))
    W = world.get("case33bw"); Pm = f33.tree(f33.BASE_LINES)
    iii = [c for c in W.cfgs if c.family == "iii"]
    for c in iii:
        l = c.spec["open_lines"][0]
        assert configs.restored_ders(W.F, c) == tuple(i for i, j in enumerate(f33.II) if Pm[j, l] == 1)
    assert all(configs.restored_ders(W.F, c) == () for c in W.cfgs if c.family != "iii")


@pytest.mark.parametrize("arm", ["B0", "B1"])
def test_reconnect_rule_every_arm(arm):
    W = world.get("case33bw")
    s = schedules.generate("33-iii", D)
    e = next(x for x in s.entries if x["kind"] == "event" and configs.restored_ders(W.F, W.cfgs[x["cfg"]]))
    day, k0 = e["t"] // 1440, e["t"] % 1440
    ix = list(configs.restored_ders(W.F, W.cfgs[e["cfg"]]))
    sp = RunSpec("case33bw", "33-iii", D, 0, arm, days=day + 1)
    T = run(sp, return_trace=True, first_day=day)["trace"]
    sl = slice(k0, k0 + 5)
    assert np.all(T["q"][sl][:, ix] == 0) and np.all(T["p"][sl][:, ix] == 0) and np.all(T["d"][sl][:, ix] == 0)
    assert np.all(T["q_c"][k0, ix] == 0)                                       # set-point / droop state reset
    assert np.any(T["p"][k0 + 5:k0 + 60, ix] > 0) or np.all(T["qmax"][k0:k0 + 60] > 0)
    U = run(dataclasses.replace(sp, reconnect_rule="none"), return_trace=True, first_day=day)["trace"]
    assert np.all(U["q_c"][:k0] == T["q_c"][:k0]) and not np.array_equal(U["q"][sl], T["q"][sl])


def test_reconnect_not_modelled_on_mv():
    W = world.get("mvrural_x2")
    assert run_one.reconnect_events(W, schedules.generate("MV-mix", D), RunSpec("mvrural_x2", "MV-mix", D, 0, "B0")) == {}


# ------------------------------------------------------------------------------------- D4 cadence (D-020 item 1)

def test_d4_hourly_plus_window_cadence():
    s = schedules.generate("33-ii", D)
    e = s.entries[0]; day = e["t"] // 1440
    T = run(RunSpec("case33bw", "33-ii", D, 0, "B0", days=day + 1), return_trace=True, first_day=day)["trace"]
    ticks = set(T["d4"][:, 0].astype(int).tolist())
    exp = {day * 1440 + h * 60 for h in range(24)} | set(range(e["t"], e["t"] + 120, 15))
    assert ticks == exp


# ------------------------------------------------------------------------------------- PV clip (D-020 item 4)

@pytest.mark.parametrize("feeder,cell", [("case33bw", "33-i"), ("mvrural_x2", "MV-mix")])
def test_pv_clip_switch(feeder, cell):
    W = world.get(feeder); m = len(W.F.der_buses)
    ex = exo.ExoStreams(feeder, cell, D, 0, n_load=W.n_load, n_pv=int(W.pv_mask.sum()), m=m, sigma_n=2e-3)
    sp = RunSpec(feeder, cell, D, 0, "B0")
    day = 170                                                                  # June: PV near rating
    Gp = run_one._day_exo(W, sp, ex, day)[2][:, W.pv_mask]
    ex.seek(day)
    Gn = run_one._day_exo(W, dataclasses.replace(sp, pv_clip_upper=None), ex, day)[2][:, W.pv_mask]
    r = W.pv_rating[W.pv_mask][None]
    assert np.all(Gp >= 0) and np.all(Gp <= 1.1 * r + 1e-12) and np.all(Gn >= Gp - 1e-15)


# ------------------------------------------------------------------------------------- library (IR-3)

def test_library_case33bw():
    lib, ops, ref = world.library("case33bw")
    W = world.get("case33bw")
    assert len(lib) == 110 and lib.thetas.shape == (110, 6, 12) and lib.base_cfg == 0
    assert lib.cfg.shape == (110,) and lib.feat.shape == (110, 2) and lib.mult.shape == (110, 2)
    assert np.bincount(lib.cfg).tolist() == [11] + [3] * 33
    i0 = list(zip(lib.cfg.tolist(), ops)).index((0, "mean"))
    assert np.array_equal(lib.X[i0], W.X0) and np.array_equal(lib.thetas[i0][:, 6:], W.R0)
    from cvvbench.data import simbench_io
    lm, pm = simbench_io.aggregate_shapes()
    assert np.allclose(lib.mult[i0], [lm.mean(), pm.mean()], rtol=1e-12)
    assert not lib.thetas.flags.writeable


@pytest.mark.skipif(not (A7 / "fam12_case33bw.pkl").exists(), reason="A7's G1 pickles (independent reference) absent")
def test_library_matches_a7_g1_sensitivities():
    lib, ops, _ = world.library("case33bw")
    W = world.get("case33bw")
    a = pickle.load(open(A7 / "fam12_case33bw.pkl", "rb")); b = pickle.load(open(A7 / "fam3_case33bw.pkl", "rb"))
    snaps = library.decl("case33bw")["family_i_snapshots"]
    ref = {(0, str(t)): a["X1"][("base", f"R{i}")] for i, t in enumerate(snaps)}
    ref[(0, "peak_nopv")] = a["X1"][("base", "peak_nopv")]; ref[(0, "14063")] = a["X1"][("base", "14063")]
    ref[(0, "mean")] = a["X0"]
    lab = {c.label: c.index for c in W.cfgs}
    for (k, op), X in a["X2"].items():
        ref[(lab[k], op)] = X
    key3 = {c.key: c.index for c in W.cfgs if c.family == "iii"}
    for (k, op), X in b["X"].items():
        if k != "base":
            kk = (tuple(sorted(int(x) for x in k[0])), tuple(sorted((s, int(i)) for s, i in k[1])))
            ref[(key3[kk], op)] = X
    err = [np.linalg.norm(X - ref[(int(c), o)], 2) / np.linalg.norm(ref[(int(c), o)], 2)
           for c, o, X in zip(lib.cfg, ops, lib.X)]
    assert len(err) == 110 and max(err) < 1e-9
    print(f"library vs A7 G1: 110 entries, max rel err {max(err):.2e}")


def test_library_mv_size():
    lib, ops, _ = world.library("mvrural_x2")
    assert len(lib) == 97 and lib.thetas.shape == (97, 6, 12) and np.array_equal(lib.cfg, np.arange(97))
    assert np.array_equal(lib.X[0], world.get("mvrural_x2").X0)


def test_library_given_only_to_declared_arms():
    reg = run_one._registry()
    with_lib = {a for a, c in reg.items() if run_one.needs_library(c)}
    assert with_lib == {"B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3", "U1"}


# ------------------------------------------------------------------------------------- I-056 memory

def test_day_buffers_cleared_after_each_day(tmp_path, monkeypatch):
    monkeypatch.setattr(run_one.manifest, "frozen", lambda: True)           # post-freeze path, timing draw
    seen = []
    monkeypatch.setattr(run_one, "_debug_day_end", seen.append)
    sp = RunSpec("case33bw", "33-i", D, 0, "B_nc", days=3)
    tracemalloc.start()
    run(dataclasses.replace(sp, days=1), tmp_path / "d1"); p1 = tracemalloc.get_traced_memory()[1]
    tracemalloc.reset_peak()
    r = run(sp, tmp_path / "d3"); p3 = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert all(all(v == 0 for v in d.values()) for d in seen) and len(seen) == 4
    files = sorted((tmp_path / "d3").glob("trace_day_*.npz"))
    assert len(files) == 3 and all(np.load(f)["cost"].shape == (1440,) for f in files)     # O-19d: compact trace
    assert all(set(np.load(f).files) <= set(run_one.COMPACT_KEYS) for f in files)
    assert isinstance(r["box_change_minutes"], int)                         # post-freeze field present (not printed)
    assert p3 < p1 + 2_000_000, (p1, p3)                                     # peak does not grow with run length
    print(f"I-056: peak traced memory 1 d {p1/1e6:.1f} MB, 3 d {p3/1e6:.1f} MB")


def test_box_change_not_counted_before_freeze(tmp_path):
    d = tmp_path / "r"
    run(RunSpec("case33bw", "33-ii", D, 0, "U2", days=2, ckpt_days=1), d, stop_after_day=1)
    ck = sorted(d.glob("ckpt_*.npz"))[-1]
    from cvvbench.runner import checkpoint
    _, s = checkpoint.latest(d)
    assert int(s["box_change"]) == 0 and ck.exists()


# ------------------------------------------------------------------------------------- B3 hook (IR-1, D-020 item 9)

class _StubExciter(base.Estimator):
    """Synthetic stand-in for B3's runner interface only: constant X0, oversized excitation."""
    arm_id = "B3"; access = base.Access.NONE; constant_estimate = False; replaces_dither = True

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng); self.k = 0

    def step(self, obs, priv):
        self.k += 1; return np.array(self.ctx.X0, float)

    def excitation(self):
        return np.full(self.ctx.m, 1.0) * (1 if self.k % 2 else -1)          # 1 MVAr: far above a_d Q_max

    def state_dict(self):
        return {"k": self.k}

    def load_state_dict(self, s):
        self.k = int(s["k"])

    def budget(self):
        return base.Budget(0, 0, 1, 0)

    @classmethod
    def hyperparameter_space(cls):
        return {}


def test_excitation_at_dither_position(monkeypatch):
    reg = run_one._registry(); reg["B3"] = _StubExciter
    monkeypatch.setattr(run_one, "_registry", lambda: reg)
    r = run(RunSpec("case33bw", "33-i", D, 0, "B3", days=1), return_trace=True)
    T = r["trace"]
    lim = 0.1 * T["qmax"]
    assert np.allclose(T["q"] - T["q_c"], T["d"], atol=1e-15)                # q = q_c + xi
    assert np.all(np.abs(T["d"]) <= lim * (1 + 1e-12))                       # uniform scaling to a_d Q_max
    assert np.all(np.abs(T["q"]) <= T["qmax"] + 1e-15) and np.all(np.abs(T["q_c"]) <= 0.9 * T["qmax"] + 1e-15)
    r_ = (np.abs(T["d"][1:]) / lim[1:]).max(1)
    assert np.allclose(r_, 1.0)                                              # the binding element sits at the cap
    assert np.allclose(T["d"][1:], T["d"][1:, :1])                           # scaled, not clipped: direction (1,..,1) kept
    with pytest.raises(ValueError):
        run(RunSpec("case33bw", "33-i", D, 0, "B3", days=1, hp={"a_x": 0.2}))


# ------------------------------------------------------------------------------------- offline phase (I-055, IR-2)

def test_offline_arm_list_matches_registry():
    reg = run_one._registry()
    assert {a for a, c in reg.items() if offline.has_offline_phase(c)} == set(offline.OFFLINE_ARMS)


@pytest.mark.parametrize("arm", offline.OFFLINE_ARMS)
def test_offline_arm_refused_without_state(arm):
    with pytest.raises(offline.OfflineStateError):
        run(RunSpec("case33bw", "33-ii", D, 0, arm, days=1))


def _fake_recording(tmp_path, draw_class="timing", draw=D):
    T = 50; m = 6
    rng = np.random.default_rng(0)
    tr = dict(q=rng.normal(size=(T, m)), d=rng.normal(size=(T, m)), v=1 + 0.01 * rng.normal(size=(T, m)),
              p=rng.random((T, m)), minute=np.arange(T))
    meta = dict(version=offline.RECORDING_VERSION, feeder="case33bw", cell="33-i", draw=draw, seed=0, day=0,
                draw_class=draw_class)
    return offline._write(tmp_path / "rec", tr, meta), tmp_path / "rec"


def _fake_state(tmp_path, arm, hp, rec_meta, rec_path, **over):
    meta = dict(arm=arm, feeder="case33bw", hp_sha256=offline.hp_sha(hp), recording_sha256=rec_meta["sha256"],
                recording_file=str(rec_path.with_suffix(".npz")), draw_class=rec_meta["draw_class"])
    meta.update(over)
    return offline.write_state(tmp_path / f"st_{arm}", {"dummy": np.zeros(3)}, meta)


@pytest.mark.parametrize("arm", offline.OFFLINE_ARMS)
def test_offline_state_mismatches_refused(tmp_path, arm):
    rm, rp = _fake_recording(tmp_path)
    _fake_state(tmp_path, arm, {"x": 1.0}, rm, rp)
    st = str(tmp_path / f"st_{arm}")
    ok = RunSpec("case33bw", "33-ii", D, 0, arm, hp={"x": 1.0}, offline_state=st)
    offline.check_offline_state(ok)                                          # valid (no estimator is built)
    bad = [dataclasses.replace(ok, hp={"x": 2.0}),                           # other hyper-parameters
           dataclasses.replace(ok, arm="B4" if arm != "B4" else "B9"),       # other arm
           dataclasses.replace(ok, feeder="mvrural_x2"),                     # other feeder
           dataclasses.replace(ok, draw=1001)]                               # timing recording on a tuning draw
    for b in bad:
        with pytest.raises(offline.OfflineStateError):
            offline.check_offline_state(b)
    (tmp_path / "rec.npz").write_bytes((tmp_path / "rec.npz").read_bytes() + b"x")   # recording changed
    with pytest.raises(offline.OfflineStateError):
        offline.check_offline_state(ok)


def test_offline_state_accepted_and_recorded_in_manifest(tmp_path):
    """B4 (not a PHASE4_BRIEF learning arm): its fresh state, saved with valid meta, is loaded; days = 0 so no tick
    runs. The manifest carries the offline-state and recording hashes."""
    rm, rp = _fake_recording(tmp_path)
    W = world.get("case33bw"); lib, _, _ = world.library("case33bw")
    ctx = base.Context(feeder="case33bw", m=6, X0=W.X0, R0=W.R0, vertices=W.V, bank=lib, S=W.F.S, v_ref=1.0, a_d=0.1,
                       sigma_n=2e-3)
    cls = run_one._registry()["B4"]
    st = cls({}, ctx, np.random.default_rng(0)).state_dict()
    meta = dict(arm="B4", feeder="case33bw", hp_sha256=offline.hp_sha({}), recording_sha256=rm["sha256"],
                recording_file=str(rp.with_suffix(".npz")), draw_class="timing")
    offline.write_state(tmp_path / "b4_nosig", st, meta)                    # no offline_sig: A6's guard refuses
    with pytest.raises(offline.OfflineStateError):
        run(RunSpec("case33bw", "33-ii", D, 0, "B4", days=0, offline_state=str(tmp_path / "b4_nosig")))
    gm = offline.write_gamma0(rp)                                           # I-070: B4 has F_IV
    sm = offline.write_state(tmp_path / "b4", st, dict(meta, offline_sig="sig-from-offline_init",
                                                       gamma0_sha256=gm["gamma0_sha256"]))
    r = run(RunSpec("case33bw", "33-ii", D, 0, "B4", days=0, offline_state=str(tmp_path / "b4"),
                    gamma0=str(offline.gamma0_path(rp))))
    assert r["offline_state_sha256"] == sm["sha256"] and r["offline_recording_sha256"] == rm["sha256"]
    assert r["gamma0_sha256"] == gm["gamma0_sha256"]


def test_make_offline_state_refused_before_freeze(tmp_path):
    cls = run_one._registry()["N3"]                       # never constructed: both refusals come first
    ctx = type("C", (), {"X0": np.eye(6), "R0": np.eye(6)})()
    _fake_recording(tmp_path, draw_class="tuning", draw=1000)
    with pytest.raises(PermissionError):                  # no timing_only
        offline.make_offline_state(cls, ctx, {}, tmp_path / "rec", tmp_path / "s", feeder="case33bw", arm="N3")
    with pytest.raises(PermissionError):                  # timing_only, but a tuning-class recording
        offline.make_offline_state(cls, ctx, {}, tmp_path / "rec", tmp_path / "s", feeder="case33bw", arm="N3",
                                   timing_only=True)


def test_recorded_from_synthetic_trace(tmp_path):
    rm, rp = _fake_recording(tmp_path)
    days, g0, meta = offline.load_recording(rp, np.zeros((6, 12)))
    assert len(days) == 1 and days[0].kappa.shape == (49, 12) and days[0].resid.shape == (49, 6) and g0.shape == (12, 12)
    assert meta["draw_class"] == "timing"


def test_pooled_gamma0_and_days_synthetic():
    rng = np.random.default_rng(1)
    arr = {k: rng.normal(size=(3, 40, 6)) for k in ("q", "d", "v", "p")}
    days, g0 = offline.recorded_days(arr, np.zeros((6, 12)))
    from cvvbench.estimators.common import pooled_gamma0
    Sp = sum(d.S_phiz for d in days); Sz = sum(d.S_zz for d in days)
    assert len(days) == 3 and np.allclose(g0, Sp @ np.linalg.pinv(Sz, rcond=1e-10, hermitian=True))
    assert np.allclose(g0, pooled_gamma0(days))
    _, phi, z = offline._diffs(arr["q"][1], arr["d"][1], arr["v"][1], arr["p"][1])
    assert np.allclose(days[1].S_phiz, phi.T @ z) and np.allclose(days[1].kappa[0], g0 @ z[0])


def test_record_nominal_day_b0_timing_draw(tmp_path):
    meta = offline.record_nominal_day("case33bw", "33-i", D, 0, tmp_path / "rec")
    assert meta["draw_class"] == "timing" and meta["status"] == ["OK"]
    W = world.get("case33bw")
    days, _, _ = offline.load_recording(tmp_path / "rec", np.hstack([W.X0, W.R0]))
    assert days[0].kappa.shape == (1439, 12) and np.all(np.isfinite(days[0].resid))
    with pytest.raises(offline.OfflineStateError):
        offline.record_nominal_day("case33bw", "33-i", 0, 0, tmp_path / "rec_eval")


# ------------------------------------------------------------------------------------- vertex-set scale (W2-1), I-054

def test_vc612_scale_is_x0_norm():
    """Independent check of the stored units: A5's vertex (base, load x 1.0, PV 0, q 0) is file row 13 (certC2.verts
    loop order), i.e. run-time vertex 14 after X0 is prepended; it must equal the exact AC X at that point."""
    W = world.get("case33bw"); F = W.F; P = W.plants[0]
    V = P.solve(P.S_from(F.net.load.p_mw.values, F.net.load.q_mvar.values, np.zeros(len(F.net.sgen))))
    X = P.sens(V, "q")
    assert np.linalg.norm(W.V[14] - X, 2) / np.linalg.norm(X, 2) < 1e-8
    assert W.V.shape == (613, 6, 6) and np.array_equal(W.V[0], W.X0)


def test_rebuild_matches_frozen_case33bw():
    from cvvbench.data import frozen, rebuild
    W = world.get("case33bw")
    try:
        Fz = np.load(frozen.locate(W.F.decl["vertex_set"]["file"], W.F.decl["vertex_set"]["sha256"]))
    except frozen.FrozenInputError:
        pytest.skip("frozen vertex set not on this host")
    c = rebuild.compare(Fz, rebuild.rebuild(W))
    assert c["shape_ok"] and c["within_tol"]
    print(f"I-054 rebuild case33bw: Hausdorff {c['hausdorff']:.2e} x ||X0|| (tol {c['rel_tol']:.0e})")


# ------------------------------------------------------------------------------------- matrix, timing revert (D-021)

def test_run_matrix_counts():
    from cvvbench.runner import matrix
    doc = matrix.generate(None, draft=True)
    s = doc["summary"]
    assert doc["n_runs"] == 2210
    assert s["core/33-ii"]["runs"] == 18 * 50 and s["core/33-iii"]["runs"] == 13 * 50
    assert s["core/33-i"]["runs"] == 10 * 30 and s["core/MV-mix"]["runs"] == 10 * 30
    assert s["safety_pair/safety_pair"]["runs"] == 60 and s["safety_pair/safety_pair"]["arms"] == ["B2", "N3"]
    assert {"B8/L30", "B8/Linf", "B7/L0"} <= set(s["core/33-iii"]["arms"])
    half = matrix.generate(None, n_seeds=8, mv_months=6, secondaries=(2, 3), draft=True)
    mv = [r for r in half["runs"] if r["cell"] == "MV-mix"]
    assert all(r["days"] == 183 and r["episode_days"] == 183 for r in mv) and len(mv) == 10 * 24
    assert half["summary"]["secondary_2/33-iii_ad020"]["runs"] == 10 * 24
    with pytest.raises(FileNotFoundError):
        matrix.generate(None)
    with pytest.raises(ValueError):
        matrix.generate(None, n_seeds=7, draft=True)
    rs = matrix.to_runspec(next(r for r in doc["runs"] if r["arm"] == "U2" and r["cell"] == "MV-mix"), {})
    assert rs.hp == {"refresh": 15}
    with pytest.raises(offline.OfflineStateError):
        matrix.to_runspec(next(r for r in doc["runs"] if r["arm"] == "N3"), {"case33bw": {"N3": {}}})


def test_matrix_needs_full_checkpoint_decision(tmp_path):
    from cvvbench.runner import matrix
    p = tmp_path / "d.json"
    p.write_text(json.dumps({"method": "wolfe2", "arms": ["B0", "U2"]}))
    with pytest.raises(ValueError):
        matrix.generate(str(p))
    p.write_text(json.dumps({"method": "wolfe2", "arms": list(matrix.SET_F)}))
    doc = matrix.generate(str(p))
    assert doc["projection"] == "wolfe2" and all(r["projection"] in ("wolfe2", "none") for r in doc["runs"])


def test_timing_revert_rule_is_automatic():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_timing", pathlib.Path(__file__).parents[1] / "scripts" / "run_timing.py")
    rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)
    assert rt.decide({"a": {"cap_hits": 0, "nonconverged": 0}}) == ("wolfe3", [])
    assert rt.decide({"a": {"cap_hits": 0, "nonconverged": 0}, "b": {"cap_hits": 1, "nonconverged": 0}}) == ("wolfe2", ["b"])
    assert rt.decide({"a": {"cap_hits": 0, "nonconverged": 2}})[0] == "wolfe2"


def test_default_projection_is_wolfe3_on_frozen_sets():
    r = run(RunSpec("case33bw", "33-ii", D, 0, "U2", days=1))
    assert r["projection"]["method"] == "wolfe3" and r["projection"]["cap_hits"] == 0


def test_unprojected_mode_only_for_safety_pair():
    with pytest.raises(ValueError):
        run(RunSpec("case33bw", "33-ii", D, 0, "U2", days=1, projection="none"))


# ------------------------------------------------------------------------------------- I-064 all-bus violation

def test_all_bus_violation_scalars_after_freeze_only(monkeypatch):
    from cvvbench.protocol import metrics
    pre = run(RunSpec("case33bw", "33-i", D, 0, "B_nc", days=1), return_trace=True)["trace"]
    assert pre["vm_flag"].size == 0 and pre["v_int"].size == 0               # withheld before the freeze
    monkeypatch.setattr(run_one.manifest, "frozen", lambda: True)
    monkeypatch.setattr(run_one, "_debug_vbus", True)
    T = run(RunSpec("case33bw", "33-i", D, 0, "B_nc", days=1), return_trace=True)["trace"]
    vm, vi = metrics.tick_violation(T["_v_bus"])
    assert T["vm_flag"].shape == (1440,) and T["vm_flag"].dtype == bool and T["_v_bus"].shape == (1440, 33)
    assert run_one.world.get("case33bw").plants[0].n_energised == 33
    assert np.array_equal(T["vm_flag"], vm) and np.allclose(T["v_int"], vi, rtol=0, atol=1e-15)   # asserted, not printed
