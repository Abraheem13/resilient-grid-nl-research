"""Analyse gaps (prompt 2026-12-24_analyse_gaps, A8 items 1-5, 7): infeasible arms, no silent default hp, the MV-mix
escalation tuning record, 'triggered, not run', audit rows. Unit level; the dry runs are in test_analyse_dry_runs.py."""
import hashlib
import json

import pytest

from cvvbench.data import seeds
from cvvbench.runner import loader, matrix, tuning

RM = dict(projection="wolfe3", ladder=dict(seeds=5, mv_months=6, secondaries=[]), checkpoint=None,
          runs=matrix.core(5, matrix.MV_6M_DAYS))


def _arm(ok=True, hp=None):
    return dict(selection=dict(status="OK" if ok else "no_feasible_configuration", hp=(hp or {}) if ok else None))


def _recs(infeasible=(), feeders=("case33bw",)):
    out = {}
    for f in ("case33bw", "mvrural_x2"):
        arms = {a: _arm(a not in infeasible or f not in feeders) for a in matrix.TUNED[f] + ("B0",)}
        arms["B1"]["winner_inside_1547"] = True
        out[f] = dict(feeder=f, arms=arms)
    return out


def test_to_runspec_no_silent_default_and_infeasible():
    r = next(x for x in RM["runs"] if x["arm"] == "B9" and x["feeder"] == "mvrural_x2") if any(
        x["arm"] == "B9" and x["feeder"] == "mvrural_x2" for x in RM["runs"]) else None
    esc = next(x for x in matrix.escalation("MV-mix", dict(seeds=5, mv_months=6)) if x["arm"] == "B9" and x["cell_role"] == "escalation")
    with pytest.raises(matrix.MissingHyperparameters, match="mvrural_x2 B9"):
        matrix.to_runspec(esc, {"mvrural_x2": {"B2": {}}}, "/off")           # B9 before the escalation tuning
    for a in ("B_nc", "B0", "U1", "U2"):                                        # only these may be absent
        row = next(x for x in RM["runs"] if x["arm"] == a)
        assert matrix.to_runspec(row, {}, "/off").hp in ({}, {"refresh": 15})
    b5 = next(x for x in RM["runs"] if x["arm"] == "B5")
    with pytest.raises(matrix.NoFeasibleConfiguration):
        matrix.to_runspec(b5, {b5["feeder"]: tuning.frozen_hp(_recs(("B5",))[b5["feeder"]])}, "/off")
    assert r is None                                                            # B9 is not a core arm on MV-mix


def test_infeasible_arm_has_no_rows_b7_follows_b8():
    rows, info = matrix.core_rows(RM, _recs(("B5", "B8")))
    assert info["arm_status"]["case33bw"] == {"B5": matrix.NO_FEASIBLE, "B8": matrix.NO_FEASIBLE, "B7": matrix.NO_FEASIBLE}
    assert not any(r["arm"] in ("B5", "B7", "B8") and r["feeder"] == "case33bw" for r in rows)
    assert any(r["arm"] == "B5" and r["feeder"] == "mvrural_x2" for r in rows)
    full, _ = matrix.core_rows(RM, _recs())
    assert len(full) == len([r for r in RM["runs"]])                            # nothing dropped when all feasible
    hp = {f: tuning.frozen_hp(rec) for f, rec in _recs(("B5", "B8")).items()}
    assert all(matrix.to_runspec(r, hp, "/off") for r in rows)                  # every remaining row materialises


def test_checkpoint_decisions_and_triggered_not_run():
    with pytest.raises(ValueError):
        matrix.check_checkpoint(dict(escalation_not_run=["33-ii"]))
    with pytest.raises(ValueError):
        matrix.check_checkpoint(dict(b1_1547="dropped"))
    rm = dict(RM, checkpoint=dict(escalation_not_run=["33-iii"]))
    rows, st = matrix.escalation_rows(["33-iii", "33-i"], rm, _recs(("B10",)))
    assert st == {"33-iii": "triggered, not run", "33-i": "run"}
    assert {r["cell"] for r in rows} == {"33-i"} and {r["arm"] for r in rows} == {"B3", "B7", "B8", "B9", "N0", "N1", "N2"}
    assert all(r["cell_role"] == "escalation" and r["projection"] == "wolfe3" for r in rows)
    doc = matrix.generate(None, 5, 6, draft=True, escalation_not_run=("MV-mix",))
    assert doc["checkpoint"] == dict(escalation_not_run=["MV-mix"], b1_1547="in C")


def test_audit_rows_branch_and_episode():
    rows = matrix.audit_rows({"33-i": "B2", "MV-mix": "B9"}, RM)
    assert {r["seed"] for r in rows} == {seeds.AUDIT_BASE + i for i in range(5)}
    assert {(r["cell"], r["arm"]) for r in rows} == {(c, a) for c, comp in (("33-i", "B2"), ("MV-mix", "B9"))
                                                    for a in ("N3", comp, "U1", "B_nc")}
    assert {r["draw"] for r in rows} == {0, 1, 2} and all(r["cell_role"] == "audit" for r in rows)
    assert {(r.get("days"), r.get("episode_days")) for r in rows if r["cell"] == "MV-mix"} == {(183, 183)}
    assert len(rows) == 2 * 3 * 5 * 4
    with pytest.raises(ValueError):
        matrix.audit_rows({"33-i": "U1"}, RM)
    for r in rows:                                                              # the seed ids run after the freeze
        assert r["seed"] in {seeds.AUDIT_BASE + i for i in range(5)}


def test_escalation_record_second_file(tmp_path, monkeypatch):
    core = dict(version=tuning.RECORD_VERSION, feeder="mvrural_x2", arms={"B2": dict(selection=dict(status="OK", hp={"a": 1}))},
                scores={"B2": dict(status="OK")}, cpu_h={"B2": 1.0})
    cp = tmp_path / "mvrural_x2.json"; tuning.write_record(core, cp)
    sha = hashlib.sha256(cp.read_bytes()).hexdigest()
    extra = tuning.mv_escalation_arms()
    assert set(extra) == {"B3", "B8", "B9", "B10", "N0", "N1", "N2"}
    full = json.loads(json.dumps(core))
    for a in extra:
        full["arms"][a] = dict(selection=dict(status="OK", hp={"x": a})); full["scores"][a] = dict(status="OK")
    full["cpu_h"].update({a: 0.5 for a in extra})
    monkeypatch.setattr(tuning, "evaluate", lambda *a, **k: json.loads(json.dumps(full)))
    esc = tuning.escalation_record("mvrural_x2", tmp_path, tmp_path, cp)
    assert set(esc["arms"]) == set(extra) and esc["core_record_sha256"] == sha and esc["frozen_hp"]["B7"] == {"x": "B8"}
    m = tuning.merge_escalation_record(core, esc, sha)
    assert set(m["arms"]) == {"B2"} | set(extra) and tuning.frozen_hp(m)["B9"] == {"x": "B9"} and m["cpu_h"]["B9"] == 0.5
    with pytest.raises(ValueError, match="another core record"):
        tuning.merge_escalation_record(core, esc, "0" * 64)
    with pytest.raises(ValueError, match="redefines"):
        tuning.merge_escalation_record(core, dict(esc, arms=dict(esc["arms"], B2={})), sha)
    full["arms"]["B2"]["selection"]["hp"] = {"a": 2}                             # the core part must not change
    with pytest.raises(ValueError, match="core record's arms"):
        tuning.escalation_record("mvrural_x2", tmp_path, tmp_path, cp)


def test_arms_table_status_rows():
    T = dict(runs=[dict(feeder="case33bw", cell="33-i", arm="B0", variant="", label_latency=None)], d4={})
    st = {"case33bw": {"B5": matrix.NO_FEASIBLE}}
    dropped = [dict(feeder="case33bw", cell="33-i", arm="B5", variant=""), dict(feeder="case33bw", cell="33-i", arm="B5", variant="")]
    rows = loader.arms_table(T, m={"case33bw": 6}, frozen_hp={"case33bw": {}}, timing=None, tuning_h={"case33bw": {"B5": 0.3}},
                             offline_h={}, arm_status=st, dropped_rows=dropped)
    b5 = [r for r in rows if r["arm"] == "B5"]
    assert len(b5) == 1 and b5[0]["status"] == matrix.NO_FEASIBLE and b5[0]["tuning_cpu_h"] == 0.3 and b5[0]["mult_adds"] is None
    assert next(r for r in rows if r["arm"] == "B0")["status"] == "OK"
    assert "B5" not in loader.extras_from_arms(rows)["mult_adds"].get("33-i", {})


def test_safety_pair_finds_core_references():
    """Real matrix rows carry no a_d; a safety-pair row must find the core U1/B_nc of its draw and seed."""
    rows = [r for r in RM["runs"] if r["cell"] == "33-ii" and r["draw"] == 1 and r["seed"] == 2]
    sp = next(r for r in rows if r["cell_role"] == "safety_pair")
    core_ref = {loader._group(r) for r in rows if r["arm"] in ("U1", "B_nc") and r["cell_role"] == "core"}
    assert len(core_ref) == 1 and loader._core_group(sp) in core_ref
    assert loader._group(dict(sp, a_d=0.20)) != loader._group(sp)
