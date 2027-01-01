"""Second feeder (69 buses): network data against values in the literature, AC plant against pandapower, configurations, lock files."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")
pp = pytest.importorskip("pandapower")

from cvvbench.commloss import certificate, plant, scenarios  # noqa: E402
from cvvbench.commloss import lock as L  # noqa: E402
from cvvbench.grid import configs, feeders  # noqa: E402


@pytest.fixture(scope="module")
def F():
    return feeders.build("case69")


@pytest.mark.parametrize("label, loss_kw, v_min", [("base", 224.99, 0.9092), ("T5", 99.62, 0.9428)])
def test_losses_and_lowest_voltage_at_nominal_load(F, label, loss_kw, v_min):
    """No PV. Base: 225.07 kW, 0.9092 p.u. in Energies 2026, 19, 4681. T5: 99.59 kW is the best-known value quoted there; the
    versions of the data in the literature differ slightly, so both cases pin our own values."""
    cfg = {c.label: c for c in configs.load("case69")}[label]
    net = F.apply_config(cfg.spec)
    net.sgen["in_service"] = False
    pp.runpp(net, tolerance_mva=1e-10)
    assert net.load.p_mw.sum() == pytest.approx(3.8021, abs=1e-3)
    assert 1e3 * net.res_line.pl_mw.sum() == pytest.approx(loss_kw, abs=0.05)
    assert net.res_bus.vm_pu.min() == pytest.approx(v_min, abs=1e-4)


def test_configurations_are_radial_and_keep_every_bus(F):
    assert [c.label for c in configs.load("case69")] == ["base", "T1", "T2", "T3", "T4", "T5"]
    assert configs.de_energising("case69") == []
    for c in configs.load("case69"):
        assert int(F.apply_config(c.spec).line.in_service.sum()) == 68


def test_torch_plant_equals_pandapower_in_every_configuration(F):
    g = plant.Grid.build("case69", 1.5)
    assert (g.n_cfg, g.n_der, g.n_bus) == (6, 6, 69)
    rng = np.random.default_rng(0)
    for c in configs.load("case69"):
        lm, p, q = rng.uniform(0.2, 1.1, g.n_load), rng.uniform(0, 0.97, 6), rng.uniform(-0.4, 0.4, 6)
        pb = g.bind(c.index, g.s_base(c.index, torch.as_tensor(lm)[None], torch.as_tensor(p)[None]))
        vm, loss = pb.solve(torch.as_tensor(q)[None])
        net = F.apply_config(c.spec)
        net.load["p_mw"] *= lm; net.load["q_mvar"] *= lm
        net.sgen["p_mw"], net.sgen["q_mvar"] = p, q
        pp.runpp(net, tolerance_mva=1e-10)
        assert np.abs(vm[0].numpy() - net.res_bus.vm_pu.values).max() < 1e-8
        assert float(loss[0]) == pytest.approx(net.res_line.pl_mw.sum(), abs=1e-7)


def test_scenarios_and_sensitivities_run_on_the_second_feeder():
    g = plant.Grid.build("case69", 1.0)
    day = int(scenarios.days_of("train")[0])
    st = scenarios.stream(g, days=[day])
    assert st["S"].shape[-1] == g.n and torch.isfinite(st["p"]).all()
    X = certificate.sample_sensitivities("case69", 1.0, 2, n_random_q=1, extremes=False)
    assert X.shape == (6 * 2 * 4, 6, 6) and (np.einsum("nii->ni", X) > 0).all()
    with pytest.raises(NotImplementedError):
        certificate.sample_sensitivities("mvrural_x2", 1.0, 1)


def test_each_feeder_has_its_own_plan_certificate_lock_and_log():
    first = (L.PLAN, L.SETTINGS, L.LOCK_FILE, L.LOG_FILE, L.CERT_FILE, L.FILES)
    try:
        L.use("case69")
        second = (L.PLAN, L.SETTINGS, L.LOCK_FILE, L.LOG_FILE, L.CERT_FILE)
        assert not set(first[:5]) & set(second) and all("case69" in x for x in second)
        assert L.PLAN in L.FILES and "prereg/commloss_plan.md" in L.FILES
    finally:
        L.use("case33bw")
    assert (L.PLAN, L.SETTINGS, L.LOCK_FILE, L.LOG_FILE, L.CERT_FILE, L.FILES) == first
