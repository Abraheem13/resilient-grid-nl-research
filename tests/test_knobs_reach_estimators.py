"""I-103: the per-feeder sizes of protocol.budget.KNOBS (K, k_w by C2, K_GP, C_GP, d_a) reach the estimators.

The hp of a run is materialised here the way the runner does it (tuning trial: Sobol point -> tuning.screened_trials
-> tuning.prepare_offline and matrix.to_runspec; evaluation, escalation and audit rows: tuning.frozen_hp ->
matrix.to_runspec; timing: scripts/run_timing._hp), the estimator is built from that hp on a SYNTHETIC context
(D-019 item 7: no feeder data, no schedule, no cost), and its sizes are compared with KNOBS and with the budget the
arms table reports (loader.budget_of). No frozen data file is read; prereg/thresholds.yaml is read, never written.
"""
import importlib.util
import pathlib
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from cvvbench.data import seeds
from cvvbench.estimators.registry import ARMS
from cvvbench.protocol import budget as B
from cvvbench.runner import loader, matrix, offline, tuning, world as world_mod

from test_estimators_a6 import world

ROOT = pathlib.Path(__file__).resolve().parents[1]
FEEDERS = ("case33bw", "mvrural_x2")
SIZED = ("N1", "N3", "B9", "B10")
KEY_FREE = ("N0", "N2")
EVAL_CELL = {"case33bw": "33-ii", "mvrural_x2": "MV-mix"}
LADDER = dict(seeds=10, mv_months=12)
C2_U = {10: 0.1, 15: 0.5, 20: 0.9}                   # unit-interval value of the C2 dimension ('choice' of 10, 15, 20)


@pytest.fixture
def fake_root(monkeypatch):
    """The Sobol points need the frozen ROOT; the study is not frozen, so the tuning draws get a stand-in root."""
    real = seeds.root
    monkeypatch.setattr(seeds, "root", lambda d: real(d) if d == seeds.TIMING_DRAW else 987654321)


@pytest.fixture(scope="module")
def ctx():
    return world(m=6, ncfg=10, nop=11)[0]            # 110 synthetic library entries, as in test_estimators_a6


def want(arm, feeder, C2=15):
    """The declared sizes, written out from KNOBS independently of budget.size_knobs."""
    k = B.KNOBS[feeder]
    return {"N1": dict(K=k["K"], k_w=k["k_w"][C2]), "N3": dict(K=k["K"], k_w=k["k_w"][C2]),
            "B9": dict(K_GP=k["K_GP"], C_GP=k["C_GP"]), "B10": dict(d_a=k["d_a"])}.get(arm, {})


def built(est):
    """The sizes an instance was built with, under their hp names."""
    return {"N1": lambda: dict(K=est.K, k_w=est.kw), "N3": lambda: dict(K=est.K, k_w=est.kw),
            "B9": lambda: dict(K_GP=est.K, C_GP=est.C), "B10": lambda: dict(d_a=est.d)}[est.arm_id]()


def build(arm, hp, ctx):
    return ARMS[arm](hp, ctx, np.random.default_rng(0))


def tuned_hp(arm, C2=15):
    """A tuned point of the arm (arms.yaml ranges), with the C2 dimension chosen."""
    rng = list(matrix.arms_decl()[arm]["ranges"])
    u = np.full(len(rng), 0.5)
    if "C2" in rng:
        u[rng.index("C2")] = C2_U[C2]
    hp = tuning.hp_from_unit(arm, u)
    assert hp.get("C2", C2) == C2
    return hp


def tuning_rows(feeder, arm):
    extra = tuning.mv_escalation_arms() if feeder == "mvrural_x2" else ()
    return [r for r in tuning._rows(feeder, extra) if r["arm"] == arm]


def eval_rows(feeder, arm):
    """Core, escalation and audit rows of the arm on the feeder's evaluation cell (one per role)."""
    cell = EVAL_CELL[feeder]
    rows = [r for r in matrix.core() if r["cell"] == cell and r["arm"] == arm and r["cell_role"] == "core"][:1]
    rows += [r for r in matrix.escalation("MV-mix", LADDER) if r["arm"] == arm and r["cell_role"] == "escalation"][:1] \
        if feeder == "mvrural_x2" else []
    if arm != "N3":
        rows += [r for r in matrix.audit_rows({cell: arm}, dict(ladder=LADDER)) if r["arm"] == arm][:1]
    else:
        rows += [r for r in matrix.audit_rows({cell: "B2"}, dict(ladder=LADDER)) if r["arm"] == "N3"][:1]
    assert rows, (feeder, arm)
    return rows


# ------------------------------------------------------------------------------------------- (a) tuning trials

@pytest.mark.parametrize("feeder", FEEDERS)
@pytest.mark.parametrize("arm", SIZED)
def test_tuning_trial_sizes_reach_the_estimator(feeder, arm, ctx, fake_root):
    trials = tuning.screened_trials(feeder, arm)["trials"]            # what tuning_plan puts into the hp table
    tab = {feeder: {arm: trials}}
    rows = {r["hp_key"]: r for r in tuning_rows(feeder, arm) if r["draw"] == 1000}
    assert set(rows) == set(trials) and len(trials) == matrix.n_trials(arm)
    seen = set()
    for key, hp in trials.items():
        spec = matrix.to_runspec(rows[key], tab, "/off")
        C2 = int(hp.get("C2", 15))
        assert built(build(arm, spec.hp, ctx)) == want(arm, feeder, C2), (feeder, arm, key)
        assert {k: v for k, v in spec.hp.items() if k not in B.SIZE_KEYS[arm]} == hp      # tuned values untouched
        seen.add(C2)
    assert seen == ({10, 15, 20} if arm in ("N1", "N3") else {15})    # every k_w entry is exercised by the trials


@pytest.mark.parametrize("feeder", FEEDERS)
@pytest.mark.parametrize("arm", SIZED)
def test_trial_offline_state_has_the_run_hp(feeder, arm, ctx, tmp_path, monkeypatch):
    """tuning.prepare_offline builds the trial's offline state from the same hp (sizes included) as the trial's run:
    same estimator sizes, same hp hash (offline.check_offline_state compares it), and a kept state on a second call."""
    got = {}

    def fake_make(cls, ctx_, hp, rec, out, *, feeder, arm, **kw):
        got[pathlib.Path(out).name] = (cls, dict(hp))
        return offline.write_state(out, {"w": np.zeros(1)}, dict(arm=arm, feeder=feeder, hp_sha256=offline.hp_sha(hp)))

    monkeypatch.setattr(offline, "make_offline_state", fake_make)
    monkeypatch.setattr(world_mod, "get", lambda f: SimpleNamespace(
        F=SimpleNamespace(der_buses=range(ctx.m), S=ctx.S, v_ref=1.0), X0=ctx.X0, R0=ctx.R0, V=ctx.vertices))
    monkeypatch.setattr(world_mod, "library", lambda f: (ctx.bank, None, None))
    tab = {feeder: {arm: {f"trial{i}": tuned_hp(arm, C2) for i, C2 in enumerate((10, 15, 20))}}}
    assert len(tuning.prepare_offline(feeder, tmp_path, tab, arms=[arm])) == 3
    for i, C2 in enumerate((10, 15, 20)):
        key = f"trial{i}"
        spec = matrix.to_runspec(matrix._tp_row(feeder, 1000, arm, 30, key, "tuning"), tab, str(tmp_path))
        cls, hp_off = got[key]
        assert hp_off == spec.hp and offline.hp_sha(hp_off) == offline.hp_sha(spec.hp)
        assert built(cls(hp_off, ctx, np.random.default_rng(0))) == want(arm, feeder, C2 if arm in ("N1", "N3") else 15)
    assert tuning.prepare_offline(feeder, tmp_path, tab, arms=[arm]) == []        # resumable: same hash, state kept
    bad = dict(tab[feeder][arm]["trial1"], **{B.SIZE_KEYS[arm][0]: 7})
    with pytest.raises(ValueError, match=B.SIZE_KEYS[arm][0]):                    # never built with an undeclared size
        tuning.prepare_offline(feeder, tmp_path, {feeder: {arm: {"trial9": bad}}}, arms=[arm])
    assert "trial9" not in got


# ------------------------------------------------------------- (a) evaluation, escalation and audit rows; arms table

@pytest.mark.parametrize("feeder", FEEDERS)
@pytest.mark.parametrize("arm,C2", [(a, c) for a in ("N1", "N3") for c in (10, 15, 20)] + [("B9", 15), ("B10", 15)])
def test_evaluation_row_sizes_reach_the_estimator_and_the_arms_table(feeder, arm, C2, ctx):
    hp = tuned_hp(arm, C2)
    record = dict(arms={arm: dict(selection=dict(status="OK", hp=hp))})          # the winner as tuning.evaluate writes it
    tab = {feeder: tuning.frozen_hp(record)}
    for row in eval_rows(feeder, arm):
        spec = matrix.to_runspec(row, tab, "/off")
        est = build(arm, spec.hp, ctx)
        assert built(est) == want(arm, feeder, C2), (feeder, arm, row["cell_role"])
        # reporting path = running path: the arms table's budget (from the frozen hp) is the built estimator's own
        rep, own = loader.budget_of(feeder, arm, tab[feeder][arm], ctx.m), est.budget()
        assert rep["memory_S"] == own.persistent_floats == est.counted_floats()
        assert rep["writes_U"] == own.writes_per_hour and rep["mult_adds_est"] == own.flops_per_tick
    if C2 == 15:
        rows = {r[0]: r for r in B.table(feeder, m=ctx.m)}                      # the declared budget table (A6)
        assert rows[arm][1] == est.budget().persistent_floats and rows[arm][3] == est.budget().writes_per_hour


def test_timing_hp_has_the_feeder_sizes(ctx):
    """scripts/run_timing._hp: the timing checkpoint times each arm at the sizes of the feeder it is timed on."""
    spec = importlib.util.spec_from_file_location("run_timing", ROOT / "scripts" / "run_timing.py")
    rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)
    import json
    hps = json.loads((ROOT / "configs" / "timing_hp.json").read_text(encoding="utf-8"))
    for feeder in FEEDERS:
        for arm in SIZED:
            hp = rt._hp(arm, EVAL_CELL[feeder], hps, feeder)
            assert built(build(arm, hp, ctx)) == want(arm, feeder), (feeder, arm)
            assert {k: v for k, v in hp.items() if k not in B.SIZE_KEYS[arm]} == hps.get(arm, {})
        for arm in KEY_FREE + ("B2", "B_nc", "U1"):
            assert rt._hp(arm, EVAL_CELL[feeder], hps, feeder) == hps.get(arm, {})
        assert rt._hp("U2", "MV-mix", hps, feeder) == {"refresh": 15}


def test_declarations_agree():
    """The three written copies of the sizes say the same: KNOBS, arms.yaml `feeders`, thresholds mvrural_x2_knobs."""
    assert yaml.safe_load((ROOT / "configs" / "methods" / "arms.yaml").read_text())["feeders"] == B.KNOBS
    th = yaml.safe_load((ROOT / "prereg" / "thresholds.yaml").read_text(encoding="utf-8"))["matched_budget"]
    got = {f"{a}_{k}": v for a in ("N3", "B9", "B10") for k, v in B.size_knobs(a, "mvrural_x2", {}).items()}
    assert got == th["mvrural_x2_knobs"] and th["library_n_b"] == {f: B.KNOBS[f]["N_b"] for f in FEEDERS}
    assert set(B.SIZE_KEYS) == set(SIZED)
    for f in FEEDERS:
        for a in SIZED:
            for C2 in (10, 15, 20):
                assert B.size_knobs(a, f, {"C2": C2}) == want(a, f, C2)


# ------------------------------------------------------------------------------- (c) a disagreeing explicit size

@pytest.mark.parametrize("arm,key", [("N1", "K"), ("N3", "k_w"), ("B9", "C_GP"), ("B9", "K_GP"), ("B10", "d_a")])
def test_disagreeing_explicit_size_raises(arm, key):
    feeder = "mvrural_x2"
    row = eval_rows(feeder, arm)[0]
    ok = dict(tuned_hp(arm), **want(arm, feeder))                              # explicit and equal: accepted as it is
    assert matrix.to_runspec(row, {feeder: {arm: ok}}, "/off").hp == ok
    bad = dict(ok, **{key: ok[key] + 1})
    with pytest.raises(ValueError, match=key):
        matrix.to_runspec(row, {feeder: {arm: bad}}, "/off")
    with pytest.raises(ValueError, match=key):
        B.with_sizes(arm, feeder, bad)
    with pytest.raises(ValueError, match=key):
        loader.budget_of(feeder, arm, bad, 6)                                   # the arms table refuses it too


def test_undeclared_c2_or_feeder_raises():
    with pytest.raises(ValueError, match="C2"):
        B.size_knobs("N3", "case33bw", {"C2": 12})
    with pytest.raises(KeyError):
        B.size_knobs("N3", "no_such_feeder", {})
    assert B.size_knobs("B2", "no_such_feeder", {}) == {}                      # arms without sizes never look


# ------------------------------------------------------------------------------- (d) arms without sizes

@pytest.mark.parametrize("feeder", FEEDERS)
def test_key_free_and_other_arms_unchanged(feeder, ctx):
    for arm in KEY_FREE:
        for C2 in (10, 15, 20):
            hp = tuned_hp(arm, C2)
            assert B.size_knobs(arm, feeder, hp) == {} and B.with_sizes(arm, feeder, hp) == hp
            for row in ([r for r in tuning_rows(feeder, arm) if r["draw"] == 1000][:1]
                        + ([r for r in matrix.core() if r["feeder"] == feeder and r["arm"] == arm][:1])):
                tab = {feeder: {arm: {row["hp_key"]: hp} if row.get("hp_key") else hp}}
                assert matrix.to_runspec(row, tab, "/off").hp == hp
            est = build(arm, hp, ctx)
            assert (est.K, est.kw) == (1, 1)
            assert loader.budget_of(feeder, arm, hp, ctx.m)["memory_S"] == est.budget().persistent_floats
    for arm in ("B2", "B4", "B5", "B6"):                                       # tuned arms of both feeders, no sizes
        row = next(r for r in matrix.core() if r["feeder"] == feeder and r["arm"] == arm)
        assert matrix.to_runspec(row, {feeder: {arm: {"a": 1.0}}}, "/off").hp == {"a": 1.0}
    u2 = next(r for r in matrix.core() if r["feeder"] == feeder and r["arm"] == "U2")
    assert matrix.to_runspec(u2, {}, "/off").hp == ({"refresh": 15} if feeder == "mvrural_x2" else {})


# ------------------------------------------------------------------------------- (e) the offline-state hash

def test_offline_state_hash_follows_the_sizes(tmp_path, monkeypatch):
    arm, hp = "N3", tuned_hp("N3", 15)
    specs = {f: matrix.to_runspec(matrix._tp_row(f, 1000, arm, 30, "trial0", "tuning"), {f: {arm: {"trial0": hp}}},
                                  str(tmp_path)) for f in FEEDERS}
    sha = {f: offline.hp_sha(s.hp) for f, s in specs.items()}
    assert len({sha["case33bw"], sha["mvrural_x2"], offline.hp_sha(hp)}) == 3   # sizes are part of what is hashed
    # a state made without the sizes (the hash of the tuned values only) is refused; one made with the run's hp is read
    s = specs["mvrural_x2"]
    rec = offline._write(tmp_path / "mvrural_x2" / offline.REC_NAME, {"q": np.zeros(1)},
                         dict(version=offline.RECORDING_VERSION, feeder="mvrural_x2", draw_class="tuning"))
    meta = dict(arm=arm, feeder="mvrural_x2", recording_sha256=rec["sha256"], draw_class="tuning")
    offline.write_state(s.offline_path("offline_state"), {"w": np.zeros(1)}, dict(meta, hp_sha256=offline.hp_sha(hp)))
    with pytest.raises(offline.OfflineStateError, match="other hyper-parameters"):
        offline.check_offline_state(s)
    offline.write_state(s.offline_path("offline_state"), {"w": np.zeros(1)}, dict(meta, hp_sha256=sha["mvrural_x2"]))
    offline.check_offline_state(s)
    # a changed declaration changes the hash (and the run id), so no old state or run is reused
    monkeypatch.setitem(B.KNOBS, "mvrural_x2", dict(B.KNOBS["mvrural_x2"], K=80))
    s2 = matrix.to_runspec(matrix._tp_row("mvrural_x2", 1000, arm, 30, "trial0", "tuning"),
                           {"mvrural_x2": {arm: {"trial0": hp}}}, str(tmp_path))
    assert s2.hp["K"] == 80 and offline.hp_sha(s2.hp) != sha["mvrural_x2"]
    with pytest.raises(offline.OfflineStateError, match="other hyper-parameters"):
        offline.check_offline_state(s2)
