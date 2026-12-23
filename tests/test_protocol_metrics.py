"""protocol.metrics (A1 v2.3 §A9) against hand-computed cases and against A5's no-learning G2 pickles (D-018 re-run)."""
import pathlib
import pickle

import numpy as np
import pytest

from cvvbench.protocol import metrics as M
from cvvbench.protocol import stats as S

G2 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3")


def test_tick_cost_hand():
    v = np.array([[1.02, 0.97], [1.0, 1.0]]); q = np.array([[0.1, -0.2], [0.0, 0.0]])
    # tick 0: 0.5*(0.02^2 + 0.03^2) + 0.5*0.3*(0.01 + 0.04) = 0.5*0.0013 + 0.0075 = 0.00815
    assert np.allclose(M.tick_cost(v, q, rho=0.3, v_ref=1.0), [0.00815, 0.0], atol=1e-15)
    with pytest.raises(TypeError):
        M.tick_cost(v, q, rho=0.3)                                    # D-023 P-2: no silent default
    assert M.v_ref_for("case33bw") == 1.0 and M.v_ref_for("mvrural_x2") == 1.025
    with pytest.raises(M.SpecGapError):
        M.v_ref_for("nofeeder")
    assert M.tick_cost(v, q, rho=0.0, v_ref=1.02)[0] == pytest.approx(0.5 * (0.0 + 0.05 ** 2))


def test_tick_violation_hand_all_buses():
    vb = np.array([[0.94, 1.0, 1.06], [0.951, 1.049, 1.0], [1.0, 1.0, 1.0]])   # (exact 0.95 is a float tie)
    flag, vint = M.tick_violation(vb)
    assert flag.tolist() == [True, False, False]
    assert np.allclose(vint, [0.02, 0.0, 0.0], atol=1e-12)


def test_violation_needs_all_bus_voltages():
    with pytest.raises(M.SpecGapError):
        M.violation_from_trace({"v_true": np.ones((3, 6))})


def _entries():
    return [dict(t=2, end=8, cfg=3, label="T1 c34", family="ii", kind="switch", first=True),
            dict(t=10, end=13, cfg=3, label="T1 c34", family="ii", kind="switch", first=False),
            dict(t=14, end=20, cfg=7, label="R f31", family="iii", kind="event", first=True)]


def test_windows_filters_and_clipping():
    w = M.windows_from_entries(_entries(), n_ticks=16, W=3)
    assert [(x.t, x.stop, x.visit_end) for x in w] == [(2, 5, 8), (10, 13, 13), (14, 16, 16)]
    assert [x.t for x in M.windows_from_entries(_entries(), 16, 3, kind="switch", first=False)] == [10]
    assert [x.t for x in M.windows_from_entries(_entries(), 16, 3, label_prefix="R")] == [14]


def test_window_excess_mean_vs_ratio_of_sums_hand():
    n = 16
    c_nc = np.ones(n); c_orc = np.zeros(n); c = np.zeros(n)
    c[2:5] = [0.3, 0.3, 0.3]           # window 1: sum 0.9 over J^nc_W = 3 -> 30 %
    c_nc[10:13] = 10.0; c[10:13] = 1.0  # window 2: sum 3 over 30 -> 10 %
    w = M.windows_from_entries(_entries(), n, W=3, kind="switch")
    assert np.allclose(M.window_excess(c, c_orc, c_nc, w), [30.0, 10.0])
    assert M.per_window_mean(c, c_orc, c_nc, w) == pytest.approx(20.0)          # primary (aggregation rule)
    assert M.ratio_of_sums(c, c_orc, c_nc, w) == pytest.approx(100 * 3.9 / 33)  # secondary: 11.82 %
    with pytest.raises(ValueError):
        M.window_excess(c, c_orc, np.zeros(n), w)


def test_j_exc_and_background_hand():
    c = np.array([2.0, 2.0, 1.0, 1.0]); co = np.array([1.0, 1.0, 1.0, 1.0]); cn = np.array([4.0, 4.0, 4.0, 4.0])
    assert M.j_exc_run(c, co, cn) == pytest.approx(100 * 2 / 16)
    m = M.background_mask([dict(t=0, end=1, kind="event")], 4, W=2)
    assert m.tolist() == [False, False, True, True]
    assert M.j_exc_run(c, co, cn, m) == pytest.approx(0.0)


def test_revisit_latency_and_censoring_hand():
    n = 30; c_nc = np.full(n, 10.0); c_orc = np.full(n, 1.0); c = np.full(n, 1.0)
    c[5:9] = 3.0                         # recovers at tick 9
    w = [M.Window(t=5, stop=25, visit_end=30, kind="switch", family="ii", first=False, cfg=1)]
    # L = 1: cbar = c; condition c <= 1.1 * 1 + 0.001 * 10 = 1.11 first holds at tick 9 -> tau = 4
    tau, cens = M.revisit_latency(c, c_orc, c_nc, w, L=1)
    assert tau.tolist() == [4.0] and cens.tolist() == [False]
    c[5:] = 3.0
    tau, cens = M.revisit_latency(c, c_orc, c_nc, w, L=1)
    assert tau.tolist() == [20.0] and cens.tolist() == [True]           # censored at min(W, visit end) = 20 min


def test_steady_state_hand():
    c = np.arange(10, dtype=float)
    w = [M.Window(t=2, stop=4, visit_end=8, kind="switch", family="ii", first=True, cfg=1)]
    assert M.steady_state_cost(c, w).tolist() == [np.mean([5.0, 6.0, 7.0])]  # last 50 % of [2, 8)


def test_run_metrics_cell_endpoints():
    n = 16; c_nc = np.ones(n); c_orc = np.zeros(n); c = np.full(n, 0.01)
    r = M.run_metrics("33-ii", _entries(), c, c_orc, c_nc, vm_flag=np.zeros(n, bool), v_int=np.zeros(n),
                      box_change=np.r_[np.ones(3, bool), np.zeros(n - 3, bool)], W=3)
    assert r["endpoint"] == "J_exc_W" and r["n_windows"] == 2 and r["primary"] == pytest.approx(1.0)
    assert r["n_box"] == 3 and r["VM_W"] == 0.0
    r = M.run_metrics("33-iii", _entries(), c, c_orc, c_nc, W=3)
    assert r["endpoint"] == "J_post" and r["n_windows"] == 1
    r = M.run_metrics("33-i", [], c, c_orc, c_nc)
    assert r["endpoint"] == "J_exc" and r["primary"] == pytest.approx(1.0)


# -------------------------------------------------------------- A5's no-learning G2 pickles (D-018 box re-run)
def _load(name):
    p = G2 / name
    if not p.exists():
        pytest.skip(f"A5 G2 pickle not available: {p}")
    return pickle.load(open(p, "rb"))


def _ceiling_rows(d, sel, arm, ref="oracle_bank"):
    M_ = d["methods"]; i, j, z = M_.index(arm), M_.index(ref), M_.index("nocontrol")
    rows = [r for r in d["res"] if sel(r)]
    vals = []
    for r in rows:
        w = [M.Window(t=r["ev"], stop=r["ev"] + 120, visit_end=r["ev"] + 120, kind="event", family="", first=True, cfg=0)]
        vals.append(M.window_excess(r["Jt"][:, i], r["Jt"][:, j], r["Jt"][:, z], w)[0])
    return rows, np.array(vals)


@pytest.mark.parametrize("sel,arm,ck,mean,lo,hi", [
    (lambda r: r["fam"] == "ii" and r["seed"] == 100, "lib_ML", "key", 0.187, 0.028, 0.473),   # RERUN-1
    (lambda r: r["fam"] == "ii" and r["key"].startswith("T5"), "IMM", "day", 0.524, 0.373, 0.713),   # RERUN-3
    (lambda r: r["fam"] == "iii", "lib_ML", "key", 0.064, 0.044, 0.086),                       # RERUN-6
    (lambda r: r["fam"] == "iii", "lib_ML_HO", "key", 0.087, 0.050, 0.132),                    # RERUN-8
])
def test_g2_ceilings_reproduce_d018_rerun(sel, arm, ck, mean, lo, hi):
    """metrics.window_excess + stats.g2_ceiling reproduce A5 §14.11 to the printed digits (rng 0, B = 2,000)."""
    d = _load("resK2_ii_iii_rb0.25_ab0.15_box.pkl")
    rows, v = _ceiling_rows(d, sel, arm)
    g = S.g2_ceiling(v, [r[ck] for r in rows], np.random.default_rng(0))
    assert (round(g["mean"], 3), round(g["lo"], 3), round(g["hi"], 3)) == (mean, lo, hi)


def test_g2_family_t_interval_and_ratio_of_sums():
    d = _load("resK2_ii_iii_rb0.25_ab0.15_box.pkl")
    rows, v = _ceiling_rows(d, lambda r: r["fam"] == "ii" and r["seed"] == 100, "lib_ML")
    g = S.g2_ceiling(v, [r["key"] for r in rows], np.random.default_rng(0))
    assert round(g["t_hi"], 3) == 0.584 and g["n_clusters"] == 5                                  # RERUN-2
    Mi = d["methods"]; J = np.array([r["Jt"][60:180].sum(0) for r in rows])
    ros = 100 * (J[:, Mi.index("lib_ML")].sum() - J[:, Mi.index("oracle_bank")].sum()) / J[:, 0].sum()
    assert round(ros, 3) == 0.076                                                                  # RERUN-14


def test_violation_from_runner_vm_keys():
    v_bus = np.array([[1.0, 1.06, 0.93], [1.0, 1.0, 1.0], [0.951, 1.049, 1.051]])
    vm, vi = M.tick_violation(v_bus)
    vm2, vi2 = M.violation_from_trace({"vm_flag": vm, "v_int": vi})
    assert np.array_equal(vm, vm2) and np.allclose(vi, vi2) and np.allclose(vi, [0.03, 0.0, 0.001])
    with pytest.raises(M.SpecGapError):
        M.violation_from_trace({"vm_flag": np.array([True, False, False]), "v_int": vi})   # tick 2 inconsistent


def test_violation_from_runner_shaped_npz(tmp_path):
    """A trace written the way run_one writes trace_day_XXX.npz (np.array of the per-tick lists, TRACE_KEYS names)."""
    from cvvbench.runner.run_one import TRACE_KEYS
    assert "vm_flag" in TRACE_KEYS and "v_int" in TRACE_KEYS and M.TRACE_VINT_KEY == "v_int"
    v_bus = np.array([[1.0, 1.06, 0.93], [1.0, 1.0, 1.0], [0.951, 1.049, 1.051], [0.94, 1.0, 1.0]])
    buf = {k: [] for k in TRACE_KEYS}
    for vb in v_bus:                                      # the runner's per-tick lines (run_one.py, all-bus block)
        dev = np.maximum(0.0, np.abs(vb - 1.0) - M.BAND)
        buf["vm_flag"].append(bool(dev.max() > 0)); buf["v_int"].append(float(dev.sum()))
        buf["v_true"].append(vb[:2]); buf["q"].append(np.zeros(2))
    np.savez_compressed(tmp_path / "trace_day_000.npz", **{k: np.array(v) for k, v in buf.items() if v})
    tr = dict(np.load(tmp_path / "trace_day_000.npz"))
    vm, vi = M.violation_from_trace(tr)
    assert vm.tolist() == [True, False, True, True] and np.allclose(vi, [0.03, 0.0, 0.001, 0.01])
    r = M.run_metrics("33-ii", [dict(t=0, end=4, cfg=1, kind="switch", family="ii", first=True)],
                      np.ones(4) * 2, np.ones(4), np.ones(4) * 4, vm_flag=vm, v_int=vi, W=4)
    assert r["VM_W"] == 3 and np.isclose(r["VI_W"], 0.041)


def _mix_run():
    """Hand case: 1000 ticks, c = 2, c_orc = 1, c_nc = 4 outside the masks; visit 1 at t = 100 (c = 10 on its mask
    [100, 460)), visit 2 at t = 600 (c = 6 on [600, 960))."""
    n = 1000; c = np.full(n, 2.0); c[100:460] = 10.0; c[600:960] = 6.0
    ent = [dict(t=100, end=340, cfg=0, kind="mix_visit", family="i", first=True, mask_end=460, label="mix01"),
           dict(t=600, end=840, cfg=0, kind="mix_visit", family="i", first=True, mask_end=960, label="mix23")]
    return n, c, np.ones(n), np.full(n, 4.0), ent


def test_33i_masks_and_j_mix_hand_computed():
    n, c, co, cn, ent = _mix_run()
    m = M.mix_mask(ent, n)
    assert (~m).sum() == 720 and m[99] and not m[100] and not m[459] and m[460] and not m[959] and m[960]
    vm = np.zeros(n, bool); vm[[50, 150, 700]] = True; vi = vm * 0.01
    r = M.run_metrics("33-i", ent, c, co, cn, vm_flag=vm, v_int=vi)
    assert np.isclose(r["primary"], 25.0)                 # 100 (2 - 1) / 4 on the 280 kept ticks
    assert np.isclose(M.j_exc_run(c, co, cn), 100 * (c.sum() - n) / (4 * n))   # unmasked value differs
    assert not np.isclose(M.j_exc_run(c, co, cn), 25.0)
    # J_mix: windows [100, 220) and [600, 720): x = 100 * 9 / 4 = 225 and 100 * 5 / 4 = 125
    assert r["n_mix_visits"] == 2 and np.allclose(r["x_mix"], [225.0, 125.0]) and np.isclose(r["J_mix"], 175.0)
    assert np.isclose(r["J_mix_ratio_of_sums"], 100 * (9 * 120 + 5 * 120) / (4 * 240))
    # J_ss: last 500 ticks [500, 1000), masked [600, 960) removed -> ticks with c = 2 only
    assert np.isclose(r["J_ss"], 2.0) and r["n_masked"] == 720
    assert r["VM_run"] == 1 and r["VM_mix_window"].tolist() == [1.0, 1.0]   # ticks 150, 700 masked; each in a J_mix window
    assert np.isclose(r["VI_run"], 0.01)


def test_33i_no_visit_block_masks_nothing():
    n, c, co, cn, _ = _mix_run()
    r = M.run_metrics("33-i", [], np.full(n, 2.0), co, cn)
    assert r["n_mix_visits"] == 0 and np.isnan(r["J_mix"]) and r["n_masked"] == 0 and np.isclose(r["primary"], 25.0)


def test_33i_masks_from_a8_schedule():
    """On A8's real 33-i schedule (timing draw): masks follow Schedule.visits / mask_end exactly."""
    from cvvbench.data import schedules as SC
    from cvvbench.data import seeds
    sch = SC.generate("33-i", seeds.TIMING_DRAW)          # the only draw allowed before the freeze
    n = sch.spec.days * 1440; m = M.mix_mask(sch.entries, n)
    mixe = [e for e in sch.entries if e["kind"] == "mix_visit"]
    assert len(mixe) == len(sch.visits) and len(mixe) + len(sch.log) <= 52
    assert (~m).sum() == sum(min(e["mask_end"], n) - e["t"] for e in mixe)     # visits never overlap (one per block)
    assert all(e["mask_end"] - e["t"] == 360 and e["end"] - e["t"] == 240 for e in mixe)


def test_day_level_sums_and_a7_descriptives():
    """D-027 §1 day-level sums for whole-run endpoints; A7 m-1, m-2 descriptive counts."""
    n = 3 * 1440
    c = np.full(n, 2.0); co = np.full(n, 1.0); cn = np.full(n, 4.0); vm = np.zeros(n, bool); vm[1440 + 5] = True
    entries = [dict(t=100, end=200, kind="switch", family="ii"), dict(t=300, end=400, kind="event", family="iii"),
               dict(t=2000, end=2100, kind="event", family="iii")]
    r = M.run_metrics("MV-mix:background", entries, c, co, cn, vm_flag=vm, v_int=vm * 0.01)
    bg = M.background_mask(entries, n)
    assert r["day_kept"].sum() == bg.sum() and np.isclose(r["day_num"].sum(), bg.sum() * 1.0)
    assert np.isclose(100 * r["day_num"].sum() / r["day_den"].sum(), r["primary"]) and r["day_VM"].tolist() == [0, 1, 0]
    assert r["n_back_to_back"] == 1                                   # 300 starts 100 min after 200
    near = r["background_share_near_entry_end"]
    assert 0 < near < 1
    assert M.back_to_back_count([dict(t=0, end=10), dict(t=500, end=600)]) == 0
