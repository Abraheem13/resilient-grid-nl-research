"""Fixed-point solver and training loop (docs/COMMLOSS_DESIGN.md section 8) on a small linear stub plant.

The stub is NOT the feeder: voltages are linear in q (``vm = v_base + q X^T``), losses are quadratic in q.  It has the
interface of ``cvvbench.commloss.plant.PlantBatch`` and realistic sizes (X diagonal 0.03-0.13 p.u./MVAr, ratings
0.7 MVA, qmax about 0.31 MVAr), so the solver, the gradients and the training loop can be tested in seconds.
"""
import math
from dataclasses import dataclass, replace

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from cvvbench.commloss import policies as P  # noqa: E402
from cvvbench.commloss import train as T  # noqa: E402

F64 = torch.float64
N = 6
S = torch.full((N,), 0.7, dtype=F64)
_i = torch.arange(1, N + 1, dtype=F64)
X = 0.02 * torch.minimum(_i[:, None], _i[None, :]) + 0.01            # p.u. per MVAr, symmetric positive definite
RM = 0.3 * X                                                          # p.u. per MW
RL = 0.5 * X + 0.05 * torch.eye(N, dtype=F64)                         # MW per MVAr^2
E = torch.tensor([[.5, .5, 0, 0, 0, 0], [0, .5, .5, 0, 0, 0], [0, 0, 0, .5, .5, 0], [0, 0, 0, 0, .6, .6]], dtype=F64)
A_ALL = torch.cat([X, E @ X])                                         # d vm_all / d q, (10, 6)
CAP = torch.full((N,), 6.0, dtype=F64)                                # MVAr per p.u.: 0.65 I - 0.35 K X stays < 1
COST = T.fallback_cost                                                # explicit: independent of plant.py


@pytest.fixture(scope="module", autouse=True)
def _single_thread():
    """Tiny tensors: one thread is fastest and immune to other jobs on the machine.  Restored afterwards."""
    n = torch.get_num_threads()
    torch.set_num_threads(1)
    yield
    torch.set_num_threads(n)


@dataclass
class StubBatch:
    S: torch.Tensor
    p1: torch.Tensor
    qmax1: torch.Tensor
    q0: torch.Tensor
    v0: torch.Tensor
    p0: torch.Tensor
    age: torch.Tensor


class StubPlant:
    """vm_der = v_base + q X^T; four more buses are linear combinations; loss = l0 + (q - ql) RL (q - ql)."""

    def __init__(self, p, pl):
        self.ql = 0.3 * pl
        self.v_base = 1.0 + (p - pl) @ RM.T - self.ql @ X.T
        self.n_solves = 0

    def solve(self, q):
        self.n_solves += 1
        vd = self.v_base + q @ X.T
        vm_all = torch.cat([vd, 1.0 + (vd - 1.0) @ E.T], dim=1)
        dq = q - self.ql
        return vm_all, 0.05 + ((dq @ RL) * dq).sum(dim=1)

    def vm_der(self, vm_all):
        return vm_all[:, :N]


def qmax_of(p):
    return torch.minimum(P.Q_RATED * S, torch.sqrt(torch.clamp(S ** 2 - p ** 2, min=0.0)))


def stub_optimum(pb, qmax, iters=600):
    """Central command of the stub: argmin of the cost over the box, accelerated projected gradient."""
    L = 2 * torch.linalg.eigvalsh(RL)[-1] + 2 * T.LAM * torch.linalg.eigvalsh(A_ALL.T @ A_ALL)[-1]
    q = torch.zeros_like(qmax)
    y, t = q.clone(), 1.0
    for _ in range(iters):
        vm_all, _ = pb.solve(y)
        dev = vm_all - 1.0
        exc = torch.clamp(dev.abs() - (0.05 - T.MARGIN), min=0.0) * torch.sign(dev)
        grad = 2 * (y - pb.ql) @ RL + 2 * T.LAM * exc @ A_ALL
        q_new = torch.maximum(torch.minimum(y - grad / L, qmax), -qmax)
        t_new = 0.5 * (1 + math.sqrt(1 + 4 * t * t))
        y = q_new + (t - 1) / t_new * (q_new - q)
        q, t = q_new, t_new
    return q


def make_stub_batch(gen, B=128, opt_iters=600):
    """Commands that go stale: the PV level and the loads drift as a random walk in the age of the command.

    Two command instants per sample (a recent one, 0-15 min old, and an old one, 15 min - 24 h old); each inverter
    holds the recent command (40 %), the old one (45 %) or never received one (15 %: q0 = 0, v0 = 1, p0 = 0,
    age = inf).  Commands are the stub optimum for the state at their instant, assuming every inverter follows.
    """
    t = lambda a: torch.as_tensor(a, dtype=F64)  # noqa: E731
    age_r = gen.uniform(0.0, 15.0, B)
    age_o = np.exp(gen.uniform(math.log(15.0), math.log(1440.0), B))

    def drift(level, pl, minutes):
        sd = np.sqrt(np.minimum(minutes, 1440.0) / 60.0)[:, None]
        level = np.clip(level + 0.25 * sd * gen.standard_normal((B, 1)), 0.0, 1.0)
        pl = np.clip(pl + 0.05 * sd * gen.standard_normal((B, N)), 0.05, 0.30)
        return level, pl

    def state(level, pl):
        p = S * t(np.clip(level + 0.1 * gen.standard_normal((B, N)), 0.0, 1.0))
        pb = StubPlant(p, t(pl))
        return p, pb

    lvl_o, pl_o = gen.uniform(0.0, 1.0, (B, 1)), gen.uniform(0.05, 0.30, (B, N))
    lvl_r, pl_r = drift(lvl_o, pl_o, age_o - age_r)
    lvl_1, pl_1 = drift(lvl_r, pl_r, age_r)
    (p_o, pb_o), (p_r, pb_r), (p_1, pb_1) = state(lvl_o, pl_o), state(lvl_r, pl_r), state(lvl_1, pl_1)
    q_o, q_r = stub_optimum(pb_o, qmax_of(p_o), opt_iters), stub_optimum(pb_r, qmax_of(p_r), opt_iters)
    v_o, v_r = pb_o.vm_der(pb_o.solve(q_o)[0]), pb_r.vm_der(pb_r.solve(q_r)[0])

    u = t(gen.uniform(0.0, 1.0, (B, N)))
    recent, never = u < 0.40, u >= 0.85
    pick = lambda a, b, c: torch.where(recent, a, torch.where(never, c, b))  # noqa: E731
    zero, one = torch.zeros(B, N, dtype=F64), torch.ones(B, N, dtype=F64)
    batch = StubBatch(S=S, p1=p_1, qmax1=qmax_of(p_1), q0=pick(q_r, q_o, zero), v0=pick(v_r, v_o, one),
                      p0=pick(p_r, p_o, zero),
                      age=pick(t(age_r)[:, None] * one, t(age_o)[:, None] * one, math.inf * one))
    pb_1.n_solves = 0
    return batch, pb_1


@pytest.fixture(scope="module")
def pool():
    gen = np.random.default_rng(20261230)
    return {"train": [make_stub_batch(gen, 128) for _ in range(4)], "val": [make_stub_batch(gen, 256) for _ in range(2)]}


def trained_copy(name, seed=3):
    pol = P.make(name, S, CAP)
    pol.random_init(np.random.default_rng(seed))
    return pol


# ----------------------------------------------------------------------------------------------- stub sanity
def test_stub_is_realistic(pool):
    batch, pb = pool["val"][0]
    assert torch.linalg.eigvalsh(X)[0] > 0 and 0.03 <= X.diagonal().min() and X.diagonal().max() <= 0.13
    assert batch.qmax1.max().item() == pytest.approx(0.308)
    assert torch.isinf(batch.age).any() and (batch.age < P.T_C).any() and (batch.age[torch.isfinite(batch.age)] > 60).any()
    never = torch.isinf(batch.age)
    assert (batch.q0[never] == 0).all() and (batch.v0[never] == 1).all() and (batch.p0[never] == 0).all()
    # the stub command is a KKT point of the box problem (projected-gradient residual), for a fresh state
    gen = np.random.default_rng(1)
    p = S * torch.as_tensor(gen.uniform(0, 1, (64, N)))
    spb = StubPlant(p, torch.as_tensor(gen.uniform(0.05, 0.3, (64, N))))
    q = stub_optimum(spb, qmax_of(p), 1500).requires_grad_(True)
    (g,) = torch.autograd.grad(COST(*spb.solve(q)).sum(), q)
    lim = qmax_of(p)
    step = torch.maximum(torch.minimum(q - 1e-3 * g, lim), -lim) - q
    assert step.abs().max().item() < 1e-6
    rough = stub_optimum(spb, qmax_of(p))                                   # the 600 iterations used for the pool
    assert COST(*spb.solve(rough)).mean().item() <= COST(*spb.solve(q.detach())).mean().item() * (1 + 1e-4)
    # on the scenario distribution doing nothing costs clearly more than the optimum: there is something to control
    best = COST(*pb.solve(stub_optimum(pb, batch.qmax1))).mean().item()
    nothing = COST(*pb.solve(torch.zeros_like(batch.q0))).mean().item()
    print(f"\nstub validation batch: J optimum {best:.5f}, J with q = 0 {nothing:.5f}")
    assert best < 0.8 * nothing


# ----------------------------------------------------------------------------------------------- equilibrium
@pytest.mark.parametrize("name", P.ALL_METHODS)
def test_equilibrium_converges_for_every_method(name, pool):
    batch, pb = pool["val"][0]
    pol = trained_copy(name).eval()
    eq = T.local_equilibrium(pol, pb, batch)
    assert len(eq) == 4
    q, vm_all, loss_mw, residual = eq
    assert q.shape == (256, N) and vm_all.shape == (256, 10) and loss_mw.shape == (256,) and residual.shape == (256,)
    assert all(x.dtype == F64 for x in eq) and all(torch.isfinite(x).all() for x in eq)
    assert (q.abs() <= batch.qmax1 + 1e-15).all()
    assert residual.max().item() < 1e-8 and not residual.requires_grad
    vm2, loss2 = pb.solve(q)
    assert torch.equal(vm2, vm_all) and torch.equal(loss2, loss_mw)
    # a fixed point: one more step of the loop does not move q
    tgt = pol.target(batch.q0, batch.v0, batch.p0, batch.age, pb.vm_der(vm_all), batch.p1, batch.qmax1, batch.S)
    clipped = torch.maximum(torch.minimum(tgt, batch.qmax1), -batch.qmax1)
    assert torch.allclose(clipped, q, atol=1e-8)
    assert torch.allclose(residual, (clipped - q).abs().amax(dim=1), atol=1e-15)


def test_equilibrium_matches_direct_linear_solve_when_nothing_clips(pool):
    batch, pb = pool["val"][0]
    batch = replace(batch, qmax1=torch.full_like(batch.qmax1, 10.0))
    pol = trained_copy("setpoint_droop", seed=8).eval()
    ph = pol.physical()
    km = S * ph["k1"]                                                  # MVAr per p.u.
    rhs = batch.q0 + ph["c1"] * (batch.p1 - batch.p0) - km * (pb.v_base - batch.v0)
    direct = torch.linalg.solve(torch.eye(N, dtype=F64) + km[:, None] * X, rhs.T).T      # (I + K X) q = rhs
    eq = T.local_equilibrium(pol, pb, batch, iters=60)
    assert (eq.q.abs() < 10.0).all()
    assert torch.allclose(eq.q, direct, atol=1e-9, rtol=0)
    assert eq.residual.max().item() < 1e-9


def test_equilibrium_start_iterations_and_residual(pool):
    batch, pb = pool["val"][1]
    pol = trained_copy("aware").eval()
    hold = P.make("hold", S, CAP)
    pb.n_solves = 0
    eq0 = T.local_equilibrium(hold, pb, batch, iters=0)
    assert pb.n_solves == 1
    assert torch.equal(eq0.q, torch.maximum(torch.minimum(batch.q0, batch.qmax1), -batch.qmax1))   # start = clip(q0)
    pb.n_solves = 0
    T.local_equilibrium(pol, pb, batch, iters=7)
    assert pb.n_solves == 8
    # one step of the damped loop, by hand
    q_start = eq0.q
    v = pb.vm_der(pb.solve(q_start)[0])
    tgt = pol.target(batch.q0, batch.v0, batch.p0, batch.age, v, batch.p1, batch.qmax1, batch.S)
    by_hand = q_start + T.GAMMA * (torch.maximum(torch.minimum(tgt, batch.qmax1), -batch.qmax1) - q_start)
    assert torch.allclose(T.local_equilibrium(pol, pb, batch, iters=1).q, by_hand, atol=1e-15)
    # too few iterations are visible in the residual; a custom start converges to the same point
    short, full = T.local_equilibrium(pol, pb, batch, iters=2), T.local_equilibrium(pol, pb, batch, iters=60)
    assert short.residual.max().item() > 1e-3 > 1e-8 > full.residual.max().item()
    other = T.local_equilibrium(pol, pb, batch, iters=80, q_init=torch.full_like(batch.q0, 5.0))
    assert torch.allclose(other.q, full.q, atol=1e-8)
    relaxed = T.local_equilibrium(pol, pb, batch, iters=200, relax=0.1)
    assert torch.allclose(relaxed.q, full.q, atol=1e-7)


@pytest.mark.parametrize("name", [n for n in P.ALL_METHODS if P.make(n, S, CAP).n_params()])
def test_equilibrium_gradients_match_finite_differences(name, pool):
    batch, pb = pool["train"][0]
    pol = trained_copy(name, seed=12).train()

    def cost():
        eq = T.local_equilibrium(pol, pb, batch, iters=30)
        return COST(eq.vm_all, eq.loss_mw).mean()

    cost().backward()
    params = list(pol.parameters())
    assert all(prm.grad is not None and torch.isfinite(prm.grad).all() for prm in params)
    grad = torch.cat([prm.grad.reshape(-1) for prm in params])
    base = torch.cat([prm.detach().reshape(-1) for prm in params]).clone()
    n = grad.numel()

    def at(vec):
        with torch.no_grad():
            torch.nn.utils.vector_to_parameters(vec, params)
            return cost().item()

    if n <= 18:                                   # every parameter on its own
        dirs = torch.eye(n, dtype=F64)
    else:                                         # 12 random directions through all parameters
        g = np.random.default_rng(99)
        dirs = torch.as_tensor(g.standard_normal((12, n)))
        dirs = dirs / dirs.norm(dim=1, keepdim=True)
    h, worst, total = 1e-6, 0.0, 0.0
    for d in dirs:
        fd = (at(base + h * d) - at(base - h * d)) / (2 * h)
        worst = max(worst, abs(fd - float(grad @ d)))
        total = max(total, abs(fd))
    at(base)
    assert total > 1e-6, "the test must exercise non-zero gradients"
    assert worst <= 1e-5 * total + 1e-9, (name, worst, total)


# ----------------------------------------------------------------------------------------------- fit / evaluate
FIT = dict(steps=30, lr=0.03, restarts=2, seed=5, iters=25, cost_fn=COST)
VAL = dict(iters=25, cost_fn=COST)


def test_fit_lowers_the_cost_and_is_deterministic(pool):
    start = P.make("affine_local", S, CAP)
    before, _ = T.validation_cost(start, pool["val"], **VAL)
    res = T.fit(P.make("affine_local", S, CAP), pool["train"], None, val_batches=pool["val"], **FIT)
    assert res.n_params == 18 and len(res.curve) == len(res.val_costs) == len(res.states) == 2
    assert all(c.shape == (30,) and np.isfinite(c).all() for c in res.curve)
    assert res.val_cost == min(res.val_costs) and res.val_costs[res.best_restart] == res.val_cost
    assert res.val_cost < before and res.val_costs[0] < before          # restart 0 starts from the same point
    assert np.mean(res.curve[0][-8:]) < np.mean(res.curve[0][:8])       # each of the 4 training batches twice
    assert res.wall_time > 0 and res.nonfinite_steps == [0, 0] and max(res.val_residual) < 1e-4
    assert not res.policy.training
    # the returned policy carries the best restart and reproduces its validation cost
    again, _ = T.validation_cost(res.policy, pool["val"], **VAL)
    assert again == res.val_cost
    assert all(torch.equal(v, res.states[res.best_restart][k]) for k, v in res.policy.state_dict().items())
    # same seed: identical; restarts differ from each other
    res2 = T.fit(P.make("affine_local", S, CAP), pool["train"], None, val_batches=pool["val"], **FIT)
    assert all(np.array_equal(a, b) for a, b in zip(res.curve, res2.curve))
    assert res.val_costs == res2.val_costs and res.best_restart == res2.best_restart
    assert all(torch.equal(v, res2.policy.state_dict()[k]) for k, v in res.policy.state_dict().items())
    assert not np.array_equal(res.curve[0], res.curve[1])
    # another seed changes the random restart, not the default one (fixed training pool)
    res3 = T.fit(P.make("affine_local", S, CAP), pool["train"], None, val_batches=pool["val"],
                 **{**FIT, "seed": 6, "steps": 3})
    assert np.array_equal(res.curve[0][:3], res3.curve[0]) and not np.array_equal(res.curve[1][:3], res3.curve[1])


def test_fit_with_a_batch_generator_is_deterministic_and_seeded():
    calls = []

    def make_batch(gen):
        calls.append(1)
        return make_stub_batch(gen, 24, opt_iters=40)

    kw = dict(steps=4, lr=0.03, restarts=2, val_batches=1, iters=20, cost_fn=COST)
    a = T.fit(P.make("setpoint_droop", S, CAP), make_batch, None, seed=1, **kw)
    assert len(calls) == 1 + 2 * 4                         # one validation batch, 4 training batches per restart
    b = T.fit(P.make("setpoint_droop", S, CAP), make_batch, None, seed=1, **kw)
    c = T.fit(P.make("setpoint_droop", S, CAP), make_batch, None, seed=2, **kw)
    assert np.array_equal(a.curve[0], b.curve[0]) and a.val_costs == b.val_costs
    assert not np.array_equal(a.curve[0], c.curve[0])
    # the Batch-only form with a plant factory gives the same numbers
    plants = {}

    def batch_only(gen):
        batch, pb = make_stub_batch(gen, 24, opt_iters=40)
        plants[id(batch)] = pb
        return batch

    d = T.fit(P.make("setpoint_droop", S, CAP), batch_only, lambda batch: plants[id(batch)], seed=1, **kw)
    assert np.array_equal(a.curve[0], d.curve[0]) and a.val_costs == d.val_costs
    with pytest.raises(TypeError):
        T.fit(P.make("setpoint_droop", S, CAP), batch_only, None, seed=1, **kw)


def test_fit_skips_training_for_parameter_free_methods(pool):
    for name in ("hold", "unity", "default1547"):
        res = T.fit(P.make(name, S, CAP), pool["train"], None, val_batches=pool["val"], **FIT)
        assert res.n_params == 0 and len(res.curve) == 1 and res.curve[0].size == 0 and len(res.val_costs) == 1
        direct, _ = T.validation_cost(P.make(name, S, CAP), pool["val"], **VAL)
        assert res.val_cost == direct


def test_fit_trains_hold_timeout_soft_and_validates_hard(pool):
    pol = P.make("hold_timeout", S, CAP)
    res = T.fit(pol, pool["train"], None, val_batches=pool["val"], **{**FIT, "val_every": 10})
    assert res.policy is pol and not pol.training
    assert [s for s, _ in res.val_curve[0]] == [10, 20, 30]
    assert res.val_costs[0] == min(c for _, c in res.val_curve[0])              # best state of the restart is kept
    assert np.ptp(res.curve[0]) > 0                                             # the timeout moved (soft surrogate)
    hard, _ = T.validation_cost(pol, pool["val"], **VAL)
    assert hard == res.val_cost
    soft = np.mean([COST(*T.local_equilibrium(pol.train(), pb, b, iters=25)[1:3]).mean().item() for b, pb in pool["val"]])
    pol.eval()
    assert soft != hard                                                         # validation used the hard switch


def test_evaluate_returns_mean_metrics(pool):
    batch, pb = pool["val"][0]
    pol = trained_copy("aware").train()
    out = T.evaluate(pol, batch, pb, cost_fn=COST, metrics_fn=T.fallback_metrics)
    assert pol.training                                                         # mode restored
    for key in ("loss_kw", "bus_viol", "any_viol", "viol_int", "worst", "j_eval", "J", "q_abs_mvar", "q_use",
                "residual_max", "n"):
        assert key in out and isinstance(out[key], (float, int)) and math.isfinite(out[key]), key
    eq = T.local_equilibrium(pol.eval(), pb, batch)
    assert out["J"] == pytest.approx(COST(eq.vm_all, eq.loss_mw).mean().item(), rel=1e-12)
    assert out["loss_kw"] == pytest.approx(1e3 * eq.loss_mw.mean().item(), rel=1e-12)
    viol = torch.clamp((eq.vm_all - 1).abs() - 0.05, min=0)
    assert out["worst"] == pytest.approx(viol.max().item(), abs=1e-12)          # maximum, not mean
    assert out["j_eval"] <= out["J"] + 1e-12 and 0 <= out["q_use"] <= 1 and out["n"] == 256


def test_fallback_cost_and_metrics_agree_with_the_plant_module():
    plant = pytest.importorskip("cvvbench.commloss.plant")
    g = torch.Generator().manual_seed(0)
    vm = 1 + 0.08 * (2 * torch.rand(50, 33, generator=g, dtype=F64) - 1)
    loss = torch.rand(50, generator=g, dtype=F64)
    assert torch.allclose(T.fallback_cost(vm, loss), plant.cost(vm, loss), rtol=1e-13)
    ours, theirs = T.fallback_metrics(vm, loss), plant.metrics(vm, loss)
    assert set(ours) == set(theirs)
    assert all(torch.allclose(ours[k], theirs[k].to(F64), rtol=1e-13) for k in ours)
    assert T.default_cost_fn() is plant.cost and T.default_metrics_fn() is plant.metrics


def test_trained_aware_is_at_least_as_good_as_the_baselines_on_stale_commands(pool):
    """Equal budget for every method; validation cost in eval mode.  Not tuned to pass: see the module docstring."""
    budget = dict(steps=60, lr=0.03, restarts=1, seed=11, iters=25, cost_fn=COST)
    val = {}
    for name in ("hold", "droop_local", "affine_local", "aware"):
        res = T.fit(P.make(name, S, CAP), pool["train"], None, val_batches=pool["val"], **budget)
        assert max(res.val_residual) < 1e-4, name
        val[name] = res.val_cost
    print("\nvalidation J on the stub:", {k: round(v, 5) for k, v in val.items()})
    for name in ("hold", "droop_local", "affine_local"):
        assert val["aware"] <= val[name], val
