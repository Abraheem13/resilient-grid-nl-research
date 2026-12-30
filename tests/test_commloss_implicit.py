"""The implicit gradient of the local fixed point equals the gradient through the unrolled loop (real AC plant)."""
import numpy as np
import pytest
import torch

from cvvbench.commloss import plant, policies, scenarios, train


@pytest.fixture(scope="module")
def setting():
    grid = plant.Grid.build("case33bw", 1.5)
    gen = np.random.default_rng(5)
    B = 48
    cfg = torch.as_tensor(gen.integers(0, grid.n_cfg, B))
    lm = torch.as_tensor(gen.uniform(0.3, 1.0, (B, grid.n_load)))
    p1 = torch.as_tensor(gen.uniform(0.0, 1.0, (B, 6))) * grid.pv_rating
    p0 = torch.as_tensor(gen.uniform(0.0, 1.0, (B, 6))) * grid.pv_rating
    qmax1 = grid.qmax(p1)
    age = torch.as_tensor(gen.choice([0.0, 7.0, 30.0, 240.0, np.inf], (B, 6)))
    q0 = torch.as_tensor(gen.uniform(-0.3, 0.3, (B, 6)))
    q0 = torch.where(torch.isfinite(age), q0, torch.zeros_like(q0))
    v0 = torch.as_tensor(gen.uniform(0.97, 1.04, (B, 6)))
    S1 = grid.s_base(cfg, lm, p1)
    batch = scenarios.Batch(cfg=cfg, t=torch.zeros(B, dtype=torch.long), S1=S1, p1=p1, qmax1=qmax1, q0=q0, v0=v0, p0=p0,
                            age=age, S=grid.S)
    return grid, batch


@pytest.mark.parametrize("name", ["droop_local", "affine_local", "setpoint_droop", "aware", "hold_timeout"])
def test_implicit_gradient_matches_unrolled(setting, name):
    grid, batch = setting
    pol = policies.make(name, grid.S, 19.0)
    pol.random_init(np.random.default_rng(3))
    pol.train()
    grads = []
    for implicit in (False, True):
        pb = grid.bind(batch.cfg, batch.S1)
        pol.zero_grad(set_to_none=True)
        if implicit:
            eq = train.implicit_equilibrium(pol, pb, batch, tol=1e-12)
        else:
            eq = train.local_equilibrium(pol, pb, batch, iters=250)
        assert float(eq.residual.max()) < 1e-8
        plant.cost(eq.vm_all, eq.loss_mw).mean().backward()
        grads.append(torch.cat([(p.grad if p.grad is not None else torch.zeros_like(p)).reshape(-1)
                                for p in pol.parameters()]))
    a, b = grads
    assert torch.isfinite(a).all() and torch.isfinite(b).all()
    assert float((a - b).abs().max()) <= 1e-6 * max(1.0, float(a.abs().max()))


def test_implicit_value_equals_unrolled(setting):
    grid, batch = setting
    pol = policies.make("aware", grid.S, 19.0).eval()
    with torch.no_grad():
        a = train.local_equilibrium(pol, grid.bind(batch.cfg, batch.S1), batch, iters=250)
        b = train.implicit_equilibrium(pol, grid.bind(batch.cfg, batch.S1), batch, tol=1e-12)
    assert float((a.q - b.q).abs().max()) < 1e-8
