"""D-023 (FR_ruling_outcome_rules.md), A8 items: P-14 energised buses, RL-6 applied-q observation, RL-11 centroid hash,
escalation outside the cap. Timing draw only; B0 is the only arm closed in a loop (no learning arm)."""
import numpy as np
import pytest

from cvvbench.data import schedules, seeds
from cvvbench.estimators import base
from cvvbench.estimators.reference_arms import B0
from cvvbench.grid import configs, regimes
from cvvbench.runner import matrix, run_one, world
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW


# ---------------------------------------------------------------------------------------------- P-14
@pytest.mark.parametrize("feeder,n", [("case33bw", 33), ("mvrural_x2", 97)])
def test_energised_buses_every_config(feeder, n):
    W = world.get(feeder)
    assert configs.de_energising(feeder) == []                        # no declared configuration de-energises a bus
    assert {P.n_energised for P in W.plants} == {n} and {P.n_bus_declared for P in W.plants} == {n}
    if feeder == "mvrural_x2":                                         # internal ppc holds auxiliary buses: excluded
        assert {P.n for P in W.plants} - {n}
    P = W.plants[0]
    assert len(P.ebus) == n and P.ref in set(P.ebus.tolist())
    if feeder == "mvrural_x2":                                         # 2 pairs fused by closed bus-bus switches
        assert len(set(P.ebus.tolist())) == 95


@pytest.mark.parametrize("feeder,ci", [("case33bw", 0), ("case33bw", 20), ("mvrural_x2", 0), ("mvrural_x2", 7),
                                       ("mvrural_x2", 40)])
def test_energised_voltages_vs_pandapower(feeder, ci):
    """Independent reference: pandapower's res_bus |V| (Newton-Raphson) at the plant's operating point."""
    import copy
    import pandapower as pp
    W = world.get(feeder); P = W.plants[ci]
    net = copy.deepcopy(P.net)
    pp.runpp(net, tolerance_mva=1e-11, max_iteration=50)
    S = P.S_from(net.load.p_mw.values, net.load.q_mvar.values, net.sgen.p_mw.values)
    Vn = P.solve(S)
    ref = net.res_bus.vm_pu.loc[P.bus_ids].values
    assert np.max(np.abs(P.vm_energised(Vn) - ref)) < 1e-8


def test_de_energising_detects_an_island(monkeypatch):
    from cvvbench.grid import feeders
    F = feeders.build("case33bw")
    cfg = configs.Config(99, "iii", "probe", {"open_lines": [5], "close": []})   # radial: opening a line islands
    monkeypatch.setattr(configs, "load", lambda f: [cfg])
    out = configs.de_energising("case33bw")
    assert len(out) == 1 and out[0][0] == 99 and len(out[0][2]) > 0


def test_energised_count_in_manifest():
    r = run(RunSpec("case33bw", "33-iii", D, 0, "B0", days=1))
    assert r["energised_buses"] == dict(min=33, max=33, declared=33, de_energising_configs=[])


# ---------------------------------------------------------------------------------------------- RL-6
def test_estimators_observe_applied_q_never_qc(monkeypatch):
    W = world.get("case33bw")
    s = schedules.generate("33-iii", D)
    e = next(x for x in s.entries if x["kind"] == "event" and configs.restored_ders(W.F, W.cfgs[x["cfg"]]))
    day, k0 = e["t"] // 1440, e["t"] % 1440
    ix = list(configs.restored_ders(W.F, W.cfgs[e["cfg"]]))
    seen = []

    class Spy(B0):
        def step(self, obs, priv):
            with pytest.raises(base.HiddenFieldError):
                obs.q_c + 0.0
            seen.append((obs.t, np.array(obs.q), None if obs.phi is None else np.array(obs.phi[:6])))
            return super().step(obs, priv)
    reg = dict(run_one._registry(), B0=Spy)
    monkeypatch.setattr(run_one, "_registry", lambda: reg)
    T = run(RunSpec("case33bw", "33-iii", D, 0, "B0", days=day + 1), return_trace=True, first_day=day)["trace"]
    Q = np.array([q for _, q, _ in seen])
    assert np.array_equal(Q, T["q"])                                   # obs.q is the applied q, tick by tick
    win = slice(k0, k0 + 5)
    assert np.all(Q[win][:, ix] == 0.0)                                # 0 while disconnected
    assert np.any(T["q_c"][k0 + 1:k0 + 5][:, ix] != 0.0)               # q_c keeps evolving (RL-6 text)
    ph = np.array([p for _, _, p in seen[1:]])
    assert np.array_equal(ph, np.diff(T["q"], axis=0))                 # regression uses the applied q


# ---------------------------------------------------------------------------------------------- RL-11
def test_centroid_hash_frozen_and_checked(tmp_path):
    h = regimes.centroid_sha()
    assert h == regimes.centroid_sha() and len(h) == 64
    regimes.check_frozen(regimes.FROZEN_CENTROID_SHA256)               # the declared hash matches the rebuild
    with pytest.raises(regimes.CentroidHashError):
        regimes.check_frozen("0" * 64)


# ---------------------------------------------------------------------------------------------- escalation
def test_escalation_plan_kr6_bound_and_rl15():
    assert not hasattr(matrix, "ESCALATION_CEILING_CPU_H")              # D-025: no cost ceiling
    assert matrix.CAP_CPU_H == 250.0 and matrix.WALL_CAP_H == 72.0
    est = {"33-iii": 30.0, "33-i": 25.0, "MV-mix": 40.0}
    p = matrix.escalation_plan(["MV-mix", "33-i", "33-iii"], est, wall_available_h=20.0, workers=6)
    assert [c for c, _ in p["run"]] == ["33-iii", "33-i", "MV-mix"] and p["not_run"] == [] and not p["rl15_applied"]
    assert p["cpu_h"] == 95.0 and abs(p["wall_h"] - 95.0 / 6) < 1e-12        # all run: 95 CPU-h > old ceilings
    # does not fit: RL-15 order on the part that does not fit; a misfit does not stop the list
    p3 = matrix.escalation_plan(["33-iii", "33-i", "MV-mix"], {"33-iii": 50.0, "33-i": 40.0, "MV-mix": 25.0},
                                wall_available_h=75.0, workers=1)
    assert p3["rl15_applied"] and [c for c, _ in p3["run"]] == ["33-iii", "MV-mix"] and p3["not_run"] == ["33-i"]
    p4 = matrix.escalation_plan(["33-iii", "33-i"], {"33-iii": 90.0, "33-i": 20.0, "MV-mix": 0.0}, 30.0, 1)
    assert [c for c, _ in p4["run"]] == ["33-i"] and p4["not_run"] == ["33-iii"]
    with pytest.raises(ValueError):
        matrix.escalation_plan(["33-ii"], est, 10.0, 1)


def test_mv_escalation_first_tunes_untuned_arms():
    rows = matrix.escalation("MV-mix", dict(seeds=10, mv_months=12))
    tun = [r for r in rows if r["cell_role"] == "escalation_tuning"]
    ev = [r for r in rows if r["cell_role"] == "escalation"]
    assert {r["arm"] for r in tun} == set(matrix.MV_UNTUNED) - {"B7"} and {r["cell"] for r in tun} == {"TP-2"}
    assert {r["draw"] for r in tun} == set(schedules.TP_DRAWS)
    assert rows.index(tun[-1]) < rows.index(ev[0])                     # tuning rows come first
    assert set(matrix.MV_UNTUNED) == {"B3", "B7", "B8", "B9", "B10", "N0", "N1", "N2"}
    assert all(r["cell_role"] == "escalation" for r in matrix.escalation("33-iii", dict(seeds=10, mv_months=12)))
