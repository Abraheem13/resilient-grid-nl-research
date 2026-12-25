"""End to end on SYNTHETIC run folders (orchestrator item 4, 2026-12-24): run folders -> runner.loader -> tables on
disk (runs, windows, days) -> read back -> protocol.analysis driver -> F2 to F5, E, abstract. No simulator and no
learner run: every trace is synthetic (arm names are labels only); no outcome is printed; prereg/ is untouched.
Also: B0 has a tuning-draw run, every arm of every comparator set gets a score, the tuning record carries the
agreed ranking keys (m_i, m_ii, m_iii, VM)."""
import math
import pathlib

import numpy as np
import pytest
import yaml

from cvvbench.data import schedules, seeds
from cvvbench.protocol import analysis as A
from cvvbench.protocol import metrics as M
from cvvbench.protocol import stats as S
from cvvbench.runner import loader, manifest, matrix, pool, tuning
from cvvbench.runner.run_one import RunSpec

import synth_runs as SR

REPO = pathlib.Path(__file__).resolve().parents[1]
TH = yaml.safe_load((REPO / "prereg" / "thresholds.yaml").read_text())
FEEDER = {"33-i": "case33bw", "33-ii": "case33bw", "33-iii": "case33bw", "MV-mix": "mvrural_x2"}
DAYS = {"33-ii": 29, "33-iii": 22, "33-i": 28, "MV-mix": 28}     # >= 1 window of every family in every draw (T5 too);
#                                                                 whole-run cells >= 28 days (A5's 28-day blocks)
LONG = {("33-iii", 2): 99, ("MV-mix", 1): 121}   # one draw long enough for a repeat window (first at day 97.5 / 119.5):
#                                              S1 J_rev and S2 T_eps need one, else Tab. S-ALL has no data for them


def n_days(cell, d):
    return LONG.get((cell, d), DAYS[cell])


AMP = {"U1": 0.5, "B_nc": 1.5, "N3": 0.8}                        # synthetic deviation scale per arm (CRN noise shared)
RHO = 0.37


@pytest.fixture
def fake_root(monkeypatch):
    real = seeds.root
    monkeypatch.setattr(seeds, "root", lambda d: real(d) if d == seeds.TIMING_DRAW else 987654321)


def _arm_spec(name):
    if name.endswith("_30min"):
        return name[:-6], "L30", 30
    if name.endswith("_inf"):
        return name[:-4], "Linf", None
    return name, "", (0 if name == "B7" else 30 if name == "B8" else None)


UNCERTIFIED = ("B1", "B_nc")      # droop and no control: not projected onto H, violations allowed


def fake_offline(spec) -> dict:
    """Synthetic offline state / Gamma_0 files for a spec that names them (created once) and the hashes a real run
    records (O-18a: loader.read_run reads an OK run whose hashes differ from the files as 'stale')."""
    from cvvbench.runner import offline
    out = {}
    p = spec.offline_path("offline_state")
    if p is not None:
        if not p.with_suffix(".npz").exists():
            offline._write(p, {"w": np.zeros(1)}, dict(version=offline.STATE_VERSION, arm=spec.arm, feeder=spec.feeder,
                                                       cpu_s=36.0))
        out["offline_state_sha256"] = offline._sha_file(p.with_suffix(".npz"))
    p = spec.offline_path("gamma0")
    if p is not None:
        g0 = np.zeros((2, 2))
        if not p.with_suffix(".npz").exists():
            offline._write(p, {"gamma0": g0}, dict(version=offline.GAMMA0_VERSION, feeder=spec.feeder,
                                                   gamma0_sha256=offline.gamma0_sha(g0)))
        out["gamma0_sha256"] = offline._g0_sha_of(p.with_suffix(".npz"))
    return out


def _write(root, spec, base, amp, m=3, own=0.0, zero_vm=False, code="c" * 64, fmt="old"):
    """fmt: 'old' (TRACE_KEYS subset without 'cost', the format before O-19d), 'full' or 'compact'
    (run_one.day_arrays: the stored per-tick cost; compact without v_true and q)."""
    d = pool.run_dir(root, spec); d.mkdir(parents=True, exist_ok=True)
    man = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status="OK", ofo=dict(rho=RHO, v_ref=1.0),
               code_tree_sha256=code, traj_sha256="t" * 64, energised_buses=dict(min=1, max=1), **fake_offline(spec))
    import json
    (d / "manifest.json").write_text(json.dumps(man))
    v_ref = M.v_ref_for(spec.feeder)
    dv, q, vi = base
    v = v_ref + amp * dv; qq = amp * q; vint = np.maximum(amp * vi - 0.004, 0.0)   # VM differs by arm (see note)
    if own:                                                    # arm-specific noise: contrasts are not deterministic
        r = np.random.default_rng([spec.draw, spec.seed, sum(map(ord, spec.arm + str(spec.label_latency)))])
        v = v + own * r.standard_normal(v.shape)
        vint = np.maximum(amp * vi * (0.5 + r.random(len(vi))) - 0.004, 0.0)
    if zero_vm and spec.arm not in UNCERTIFIED:
        vint = np.zeros_like(vint)                             # the expected real result for certified arms
    for k in range(spec.days):
        sl = slice(k * 1440, (k + 1) * 1440)
        tt = np.arange(k * 1440, (k + 1) * 1440, 60, dtype=float)
        d4 = np.c_[tt, 0.004 * amp * np.ones_like(tt), 0.01 * amp * np.ones_like(tt), (tt // 60) % 2]
        day = dict(v_true=v[sl], q=qq[sl], vm_flag=vint[sl] > 0, v_int=vint[sl], box_change=np.zeros(1440, bool), d4=d4)
        if fmt != "old":
            from cvvbench.runner import run_one
            day = run_one.day_arrays(spec, dict(day, config=np.zeros(1440, int)), RHO, full=fmt == "full")
        np.savez(d / f"trace_day_{k:03d}.npz", **day)


ALL = ("B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8_30min", "B8_inf", "B9", "B10", "N0", "N1", "N2")


def _amp(arm):
    """Distinct per arm (the zero-VM test covers identical arms)."""
    if arm in AMP:
        return AMP[arm]
    return 1.0 + 0.013 * ALL.index(arm)


def test_end_to_end_folders_loader_disk_driver(tmp_path, fake_root):
    _e2e(tmp_path, zero_vm=False)


def test_end_to_end_zero_vm_certified_arms(tmp_path, fake_root):
    """The realistic case (prompt 2026-12-24_zero_variance, A8): B0 and every certified arm at 0 violation-minutes,
    through F2 to F5, E, abstract and the complete Tab. S-ALL (A5's se = 0 limits)."""
    from cvvbench.protocol import outcomes as O
    out, full = _e2e(tmp_path, zero_vm=True)
    assert O.IDENTICAL in repr(out) + repr(full)


def _e2e(tmp_path, zero_vm):
    th = dict(TH, draws=dict(TH["draws"], evaluation_seed_ids=[0, 1]))        # 2 seeds keep the test small
    cfg = A.load_config(th)
    arms = {}
    for mc, a in SR.arms_of(cfg).items():
        arms.setdefault(A.MATRIX_CELL[mc], set()).update(a)
    rows, specs = [], []
    for cell, aset in arms.items():
        f = FEEDER[cell]
        for d in cfg["draws"][cell]:
            n = n_days(cell, d) * 1440
            for s in cfg["seeds"]:
                rng = np.random.default_rng([d, s, len(cell)])
                base = (0.03 * rng.standard_normal((n, 3)), 0.1 * rng.standard_normal((n, 3)),
                        np.where(rng.random(n) < 0.3, rng.random(n) * 0.01 + 1e-4, 0.0))   # VM > 0 in every window
                for name in sorted(aset):
                    arm, var, lat = _arm_spec(name)
                    sp = RunSpec(f, cell, d, s, arm, days=n_days(cell, d), label_latency=lat, cell_role="core",
                                 analysis_family=cell)
                    rows.append(dict(feeder=f, cell=cell, draw=d, seed=s, arm=arm, variant=var, days=n_days(cell, d),
                                     cell_role="core", analysis_family=cell))
                    specs.append(sp); _write(tmp_path / "res", sp, base, _amp(name), own=0.01 if name != "U1" else 0.0, zero_vm=zero_vm)
    T = loader.load_tables(tmp_path / "res", rows, specs)
    assert T["completeness"]["by_status"] == {"OK": len(rows)}
    loader.write_tables(T, tmp_path / "tables")
    back = loader.read_tables(tmp_path / "tables")
    assert len(back["runs"]) == len(T["runs"]) and len(back["days"]) == len(T["days"]) > 0
    # day table against the run row (independent sum)
    r = next(x for x in back["runs"] if x["metric_cell"] == "33-i" and x["arm"] == "B2")
    dd = [x for x in back["days"] if x["run_id"] == r["run_id"] and x["metric_cell"] == "33-i"]
    assert len(dd) == DAYS["33-i"] and 100 * sum(x["num"] for x in dd) / sum(x["den"] for x in dd) == pytest.approx(r["primary"], rel=1e-9)
    data = A.Data(back["runs"], back["windows"], back["days"])
    tun = A.tuning_from_record(_synthetic_records())                   # A5's builder on records in A8's layout
    an = A.Analysis(data, cfg, tun, SR.CEILINGS, entropy=S.STATS_ENTROPY, B=199)
    out = an.run()
    for f in ("F2", "F3", "F4", "F5", "E"):
        assert len(out[f]) == len(cfg["rosters"][f]), f
    assert "abstract" in out and set(out["comparator"]) == {"33-i", "33-ii", "33-iii", "MV-mix"}
    for c, a in out["comparator"].items():
        assert a in cfg["comparator_set"][c] and a not in ("N3", "U1", "B7", "B8")
    # item 8: the complete Tab. S-ALL from the tables on disk, with arms.csv for the arm-level columns
    arms_ = sorted({loader.arm_id(r) for r in T["runs"]})
    base_arms = sorted({r["arm"] for r in T["runs"]})
    timing = dict(results={f"{f}/x/{a}": dict(wall_tick_median_s=1e-3 * (1 + i % 3), wall_tick_p99_s=3e-3)
                           for f in FEEDER.values() for i, a in enumerate(base_arms)})          # synthetic timing
    tun_h = {f: {a: 0.1 for a in base_arms if a not in ("B_nc", "U1", "U2", "B7")} for f in FEEDER.values()}
    off_h = {f: {a: 0.01 for a in base_arms} for f in FEEDER.values()}
    rows_a = loader.arms_table(T, m={f: 6 for f in FEEDER.values()}, frozen_hp={}, timing=timing, tuning_h=tun_h,
                               offline_h=off_h)
    loader.write_arms(rows_a, tmp_path / "tables")
    ra = loader.read_arms(tmp_path / "tables")
    assert len(ra) == len(rows_a) and {r["arm"] for r in ra} == set(arms_)
    d4r = next(r for r in ra if r["arm"] == "N3" and r["cell"] == "33-ii")
    assert d4r["D4_projection_active"] == pytest.approx(0.5) and d4r["D4_delta_out"] == pytest.approx(0.004 * 0.8)
    assert all(np.isfinite(r[k]) for r in ra for k in ("mult_adds", "memory_S", "writes_U"))   # I-090: declared for
    #                                                                   every arm (A6), so no synthetic fill any more
    full = an.s_all_full(loader.extras_from_arms(ra))
    assert set(full) == set(A.MATRIX_CELL) and all(set(v) == set(A.SALL_METRICS) for v in full.values())
    return out, full


def _synthetic_records():
    """Tuning records in A8's layout (tuning.evaluate): arms[a].selection.{status, terms}; B0 also arms[a].terms."""
    rng = np.random.default_rng(3); recs = {}
    for f in ("case33bw", "mvrural_x2"):
        arms = {}
        for a in sorted(set(matrix.comparator_arms(f)) | {"N3"}):
            t = dict(m_i=float(rng.random()), m_ii=float(rng.random()), m_iii=float(rng.random()), VM=0.0)
            arms[a] = dict(selection=dict(status="OK", J_tune=1.0, terms=t, **t), tuned=a != "B0")
            if a == "B0":
                arms[a]["terms"] = t
        recs[f] = dict(arms=arms, scores={a: dict(status="OK", J_tune=1.0, **v["selection"]["terms"]) for a, v in arms.items()})
    return recs


def test_every_comparator_arm_has_a_tuning_score():
    """B0 is in every C- but untuned: it gets one tuning-draw run per draw. Every arm of every C- is tuned on its
    feeder's TP draws (MV escalated cell: by the escalation tuning) or is untuned-scored."""
    for f in ("case33bw", "mvrural_x2"):
        rows = matrix.tuning(f)
        have = {r["arm"] for r in rows if r["cell_role"] in ("tuning", "tuning_untuned")}
        if f == "mvrural_x2":
            have |= {r["arm"] for r in matrix.escalation("MV-mix", dict(seeds=10, mv_months=12))
                     if r["cell_role"] == "escalation_tuning"}
        for cell in matrix.FEEDER_CELLS[f]:
            miss = set(TH["statistics"]["comparator_set"][cell]) - have
            assert not miss, (f, cell, miss)
        b0 = [r for r in rows if r["arm"] == "B0"]
        assert [r["draw"] for r in b0] == list(schedules.TP_DRAWS) and {r["seed"] for r in b0} == {0}
        assert {r["days"] for r in b0} == {30} and {r["hp_key"] for r in b0} == {""}


def test_tuning_record_scores_b0_and_winner_means(tmp_path, fake_root, monkeypatch):
    monkeypatch.setattr(matrix, "TUNED", {"case33bw": ("B2",)})
    monkeypatch.setattr(matrix, "n_trials", lambda a: 2)
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T, extend=1: np.array([[0.1] * d, [0.6] * d]))
    tab = tuning.hp_table_tuning("case33bw"); off = str(tmp_path / "off")
    rng = np.random.default_rng(4)
    for r in tuning._rows("case33bw"):
        s = matrix.to_runspec(r, tab, off); n = s.days * 1440
        amp = 0.5 if r["arm"] == "U1" else 1.5 if r["arm"] == "B_nc" else 1.0 if r["arm"] == "B0" else (0.9 if r["hp_key"] == "trial1" else 1.2)
        _write(tmp_path / "res", s, (0.03 * rng.standard_normal((n, 3)), 0.1 * rng.standard_normal((n, 3)), np.zeros(n)), amp)
    rec = tuning.evaluate("case33bw", tmp_path / "res", off)
    assert set(rec["scores"]) == {"B2", "B0"} and rec["arms"]["B0"]["tuned"] is False
    for a, v in rec["scores"].items():
        assert v["status"] == "OK" and set(v) == {"status", "J_tune", "m_i", "m_ii", "m_iii", "VM"}
    w = rec["arms"]["B2"]["selection"]["winner"]
    dr = rec["arms"]["B2"]["trials"][w]["draws"]
    for k in ("m_i", "m_ii", "m_iii", "VM"):
        assert rec["scores"]["B2"][k] == pytest.approx(np.mean([t[k] for t in dr]))
    assert rec["frozen_hp"]["B0"] == {}
    assert rec["arms"]["B2"]["selection"]["terms"] == {k: rec["scores"]["B2"][k] for k in ("m_i", "m_ii", "m_iii", "VM")}
    assert rec["arms"]["B0"]["terms"] == rec["arms"]["B0"]["selection"]["terms"]
    tun = A.tuning_from_record({"case33bw": rec})                      # A5's reader accepts the record
    assert tun["33-ii"]["B0"]["J"] == pytest.approx(rec["scores"]["B0"]["m_ii"])


def test_offline_and_tuning_cpu_from_folders(tmp_path, fake_root, monkeypatch):
    import json
    for i, (arm, cpu) in enumerate((("N3", 30.0), ("N3", 6.0), ("B4", 0.36))):
        d = tmp_path / "off" / "case33bw" / arm; d.mkdir(parents=True, exist_ok=True)
        (d / f"trial{i}.json").write_text(json.dumps(dict(arm=arm, cpu_s=cpu)))
    assert loader.offline_cpu_h("case33bw", tmp_path / "off") == pytest.approx({"N3": 0.01, "B4": 0.0001})
    monkeypatch.setattr(matrix, "TUNED", {"case33bw": ("B2",)})
    monkeypatch.setattr(matrix, "n_trials", lambda a: 2)
    monkeypatch.setattr(seeds, "sobol_points", lambda f, a, d, T, extend=1: np.array([[0.1] * d, [0.6] * d]))
    plan = tuning.tuning_plan("case33bw", cache_dir=tmp_path / "res"); off = str(tmp_path / "off")
    for r in tuning.runnable_rows("case33bw", plan):
        sp = matrix.to_runspec(r, plan["hp_table"], off); dd = pool.run_dir(tmp_path / "res", sp); dd.mkdir(parents=True)
        (dd / "manifest.json").write_text(json.dumps(dict(run_id=manifest.run_id(sp.canonical()), status="OK",
                                                          cpu_setup_s=60.0, cpu_loop_s=300.0)))
    h = loader.tuning_cpu_h("case33bw", tmp_path / "res", off)
    assert h == pytest.approx({"B2": 6 * 360 / 3600, "B0": 3 * 360 / 3600})


def test_budget_of_matches_estimator_budget():
    """S and U from loader.budget_of equal protocol.budget.formula / the reference arms' own budget(); mult-adds are
    A6's declared counts (protocol.budget.mult_adds, I-090), est + common."""
    from cvvbench.protocol import budget as BU
    k = BU.KNOBS["case33bw"]
    b = loader.budget_of("case33bw", "N3", {"C2": 15}, 6)
    S_, U_, _ = BU.formula("N3", m=6, N_b=k["N_b"], K=k["K"], k_w=k["k_w"][15], C2=15, K_GP=k["K_GP"], C_GP=k["C_GP"], d_a=k["d_a"])
    assert (b["memory_S"], b["writes_U"]) == (S_, U_)
    ma = BU.mult_adds("N3", m=6, N_b=k["N_b"], K=k["K"], k_w=k["k_w"][15], C2=15, n_e=BU.LIB_ENTRIES_MAX["case33bw"])
    assert b["mult_adds"] == round(ma["est"]) + round(ma["common"]) and b["mult_adds_est"] == round(ma["est"])
    assert loader.budget_of("case33bw", "B0", {}, 6) == dict(memory_S=36, writes_U=0.0, mult_adds=72, mult_adds_est=0,
                                                             mult_adds_common=72, proj_mult_adds_per_iter=0)
    assert loader.budget_of("mvrural_x2", "U2", {"refresh": 15}, 6)["writes_U"] == pytest.approx(60 * 36 / 15)
    assert loader.budget_of("case33bw", "B8", {"scale": True}, 6, None)["memory_S"] == \
        BU.formula("B8", m=6, N_b=k["N_b"], L=0, scale=True)[0]
    assert loader.budget_of("case33bw", "B1", {}, 6) == dict(memory_S=19, writes_U=0.0, mult_adds=24, mult_adds_est=0,
                                                             mult_adds_common=24, proj_mult_adds_per_iter=0)
    assert loader.budget_of("case33bw", "B1", {"T_v_s": 600.0}, 6)["mult_adds"] == 30
    assert loader.budget_of("case33bw", "B_nc", {}, 6) == dict(memory_S=0, writes_U=0.0, mult_adds=0, mult_adds_est=0,
                                                               mult_adds_common=0, proj_mult_adds_per_iter=0)


def test_tick_wall_timer_refused_outside_timing_draw(fake_root):
    from cvvbench.runner import run_one
    run_one._tick_wall = []
    try:
        with pytest.raises((PermissionError, seeds.FreezeError)):
            run_one.run(RunSpec("case33bw", "33-ii", 0, 0, "B0", days=0))
        r = run_one.run(RunSpec("case33bw", "33-ii", seeds.TIMING_DRAW, 0, "B0", days=1))
        assert r["status"] == "OK" and len(run_one._tick_wall) == 1440 and min(run_one._tick_wall) > 0
    finally:
        run_one._tick_wall = None
    import importlib.util
    spec = importlib.util.spec_from_file_location("rt", REPO / "scripts" / "run_timing.py")
    rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)
    st = rt.tick_wall_stats(list(np.arange(1, 101) * 1e-3))
    assert st["wall_tick_median_s"] == pytest.approx(0.0505) and st["wall_tick_p99_s"] == pytest.approx(np.percentile(np.arange(1, 101) * 1e-3, 99))


def test_hp_from_unit_reads_arms_yaml_once(monkeypatch):
    matrix.arms_decl.cache_clear()
    calls = []
    real = yaml.safe_load
    monkeypatch.setattr(yaml, "safe_load", lambda *a, **k: calls.append(1) or real(*a, **k))
    for _ in range(50):
        tuning.hp_from_unit("B2", np.array([0.1, 0.2, 0.3]))
    assert len(calls) == 1
