"""Fixed-point solver of the local loop and the training loop (docs/COMMLOSS_DESIGN.md section 8).

Every method with parameters is trained by the same function with the same settings: the policy is evaluated at the
fixed point of the damped local loop (unrolled and differentiated), the loss is the mean cost ``J``, the optimiser is
Adam, and the restart with the lowest validation cost is kept.

Interfaces used (provided by ``cvvbench.commloss.plant`` / ``scenarios``; anything with the same attributes works):

* ``pb.solve(q) -> (vm_all, loss_mw)`` with q (B, 6) MVAr, differentiable in q; ``pb.vm_der(vm_all) -> (B, 6)``.
* ``batch.S`` (6,), ``batch.p1``, ``batch.qmax1``, ``batch.q0``, ``batch.v0``, ``batch.p0``, ``batch.age`` (B, 6).
"""
from __future__ import annotations

import copy
import time
from dataclasses import dataclass, field
from typing import Callable, NamedTuple, Sequence

import numpy as np
import torch
from torch import Tensor

import cvvbench.commloss as _pkg  # constants are owned by cvvbench.commloss.__init__ (written in parallel)

# Each constant comes from the package when it defines it; the literal is the fall-back of the design file.
COMMLOSS_ROOT = getattr(_pkg, "COMMLOSS_ROOT", 20261230)
GAMMA = getattr(_pkg, "GAMMA", 0.35)
LAM = getattr(_pkg, "LAM", 1000.0)
MARGIN = getattr(_pkg, "MARGIN", 0.005)
VLO = getattr(_pkg, "VLO", 0.95)
VHI = getattr(_pkg, "VHI", 1.05)
VTOL = getattr(_pkg, "VTOL", 1e-4)
CONSTANTS_FROM_PACKAGE = all(hasattr(_pkg, k) for k in ("COMMLOSS_ROOT", "GAMMA", "LAM", "MARGIN", "VLO", "VHI", "VTOL"))
V_CENTRE, V_HALF = 0.5 * (VHI + VLO), 0.5 * (VHI - VLO)
FIT_SPAWN_KEY = 7001          # first element of every spawn key used here (kept apart from the scenario streams)


# ----------------------------------------------------------------------------------------------- cost / metrics
def _excess(vm_all: Tensor, margin: float) -> Tensor:
    return torch.relu((vm_all - V_CENTRE).abs() - (V_HALF - margin))


def fallback_cost(vm_all: Tensor, loss_mw: Tensor) -> Tensor:
    """J = loss_MW + LAM * sum_i max(|V_i - 1| - (0.05 - MARGIN), 0)^2 over all columns of ``vm_all``; (B,).

    Same formula as ``cvvbench.commloss.plant.cost``; used when that module cannot be imported, and by the tests."""
    return loss_mw + LAM * (_excess(vm_all, MARGIN) ** 2).sum(dim=1)


def fallback_metrics(vm_all: Tensor, loss_mw: Tensor) -> dict:
    """Per-sample metrics of design section 4 with the keys of ``cvvbench.commloss.plant.metrics``."""
    ex = _excess(vm_all, 0.0)
    viol = ex > VTOL
    return {"loss_kw": 1e3 * loss_mw,
            "bus_viol": viol.to(vm_all.dtype).mean(dim=1),
            "any_viol": viol.any(dim=1).to(vm_all.dtype),
            "viol_int": ex.sum(dim=1),
            "worst": ex.amax(dim=1),
            "j_eval": loss_mw + LAM * (ex ** 2).sum(dim=1)}


def _plant_fn(name: str, fallback: Callable) -> Callable:
    try:
        from cvvbench.commloss import plant
        return getattr(plant, name)
    except (ImportError, AttributeError):
        return fallback


def default_cost_fn() -> Callable:
    """``cvvbench.commloss.plant.cost`` if importable, else :func:`fallback_cost`."""
    return _plant_fn("cost", fallback_cost)


def default_metrics_fn() -> Callable:
    """``cvvbench.commloss.plant.metrics`` if importable, else :func:`fallback_metrics`."""
    return _plant_fn("metrics", fallback_metrics)


# ----------------------------------------------------------------------------------------------- fixed point
class Equilibrium(NamedTuple):
    q: Tensor          # (B, 6) MVAr after ``iters`` damped steps
    vm_all: Tensor     # (B, n_bus) voltages at q
    loss_mw: Tensor    # (B,) losses at q
    residual: Tensor   # (B,) max_i |clip(target_i(q)) - q_i| in MVAr at the returned q (detached)


def _clip(x: Tensor, lim: Tensor) -> Tensor:
    return torch.maximum(torch.minimum(x, lim), -lim)


def _target(policy, batch, v: Tensor) -> Tensor:
    return policy.target(batch.q0, batch.v0, batch.p0, batch.age, v, batch.p1, batch.qmax1, batch.S)


def local_equilibrium(policy, pb, batch, iters: int = 60, relax: float = GAMMA, q_init: Tensor | None = None
                      ) -> Equilibrium:
    """Damped local loop  q <- q + relax * (clip(target(v(q)), +-qmax1) - q), ``iters`` steps, unrolled.

    Starts from ``clip(q0, +-qmax1)`` (non-finite q0 counts as 0) unless ``q_init`` is given.  The voltage fed to the
    policy is ``pb.vm_der(pb.solve(q)[0])`` and the active power is ``batch.p1``.  Gradients flow to the policy
    parameters through every step.  Uses ``iters + 1`` plant solves (the last one evaluates the returned q).
    The fourth field, ``residual``, is the distance of the returned q from a fixed point of the loop; a value that
    is not small (say above 1e-6 MVAr) means the loop has not converged in ``iters`` steps.
    """
    lim = batch.qmax1
    if q_init is None:
        q = _clip(torch.nan_to_num(batch.q0, nan=0.0, posinf=0.0, neginf=0.0), lim)
    else:
        q = _clip(q_init, lim)
    for _ in range(int(iters)):
        vm_all, _ = pb.solve(q)
        q = q + relax * (_clip(_target(policy, batch, pb.vm_der(vm_all)), lim) - q)
    vm_all, loss_mw = pb.solve(q)
    with torch.no_grad():
        residual = (_clip(_target(policy, batch, pb.vm_der(vm_all)), lim) - q).abs().amax(dim=1)
    return Equilibrium(q, vm_all, loss_mw, residual)


def implicit_equilibrium(policy, pb, batch, max_iters: int = 400, tol: float = 1e-9, relax: float = GAMMA,
                         q_init: Tensor | None = None, check_every: int = 5) -> Equilibrium:
    """The fixed point of the local loop, with its gradient from the implicit function theorem.

    Forward: the same damped loop as :func:`local_equilibrium`, run without a graph until the step is below ``tol``
    MVAr (checked every ``check_every`` steps) or ``max_iters`` is reached; ``q_init`` is an optional warm start.
    Backward: at the fixed point q = clip(t(v(q); theta)), so

        dq/dtheta = (I - diag(d) X)^-1  d clip(t)/dtheta,     d_i = dt_i/dv_i where the clip is inactive, else 0,

    with X = d v_der / dq the exact AC sensitivity at q (``pb.sens_q``).  The returned q has the value of the fixed
    point and exactly this Jacobian, so any loss of ``pb.solve(q)`` back-propagates to the policy parameters without
    unrolling.  Cost: the forward solves, one sensitivity and one 6 x 6 solve per sample.  Needs every target to
    depend on the voltages only through the inverter's own voltage (true for every policy of the package).
    """
    lim = batch.qmax1
    with torch.no_grad():
        if q_init is None:
            q = _clip(torch.nan_to_num(batch.q0, nan=0.0, posinf=0.0, neginf=0.0), lim)
        else:
            q = _clip(q_init, lim)
        for it in range(int(max_iters)):
            vm_all, _ = pb.solve(q)
            step = _clip(_target(policy, batch, pb.vm_der(vm_all)), lim) - q
            q = q + relax * step
            if (it + 1) % check_every == 0 and float(step.abs().max()) < tol:
                break
        vm_all, _ = pb.solve(q)
        v = pb.vm_der(vm_all)
    needs_grad = torch.is_grad_enabled() and any(p.requires_grad for p in policy.parameters())
    if not needs_grad:
        with torch.no_grad():
            vm_all, loss_mw = pb.solve(q)
            residual = (_clip(_target(policy, batch, v), lim) - q).abs().amax(dim=1)
        return Equilibrium(q, vm_all, loss_mw, residual)
    X = pb.sens_q(q)                                                   # (B, 6, 6), detached
    v_in = v.clone().requires_grad_(True)
    t = _target(policy, batch, v_in)
    dtdv = torch.autograd.grad(t.sum(), v_in, retain_graph=True, allow_unused=True)[0]
    dtdv = torch.zeros_like(v) if dtdv is None else dtdv.detach()
    inside = (t.detach().abs() < lim).to(t.dtype)
    Fq = _clip(t, lim)
    eye = torch.eye(q.shape[1], dtype=q.dtype, device=q.device)
    A = torch.linalg.inv(eye - (dtdv * inside)[:, :, None] * X)        # (B, 6, 6)
    q_out = q + (A * (Fq - Fq.detach())[:, None, :]).sum(dim=2)
    vm_all, loss_mw = pb.solve(q_out)
    residual = (Fq.detach() - q).abs().amax(dim=1)
    return Equilibrium(q_out, vm_all, loss_mw, residual)


# ----------------------------------------------------------------------------------------------- evaluation
def _mean_cost(policy, batch, pb, cost_fn, iters, relax, implicit: bool = False, warm: dict | None = None):
    if not implicit:
        eq = local_equilibrium(policy, pb, batch, iters=iters, relax=relax)
        return cost_fn(eq.vm_all, eq.loss_mw), eq
    key = id(batch)
    eq = implicit_equilibrium(policy, pb, batch, relax=relax, q_init=None if warm is None else warm.get(key))
    if warm is not None:
        warm[key] = eq.q.detach()
    return cost_fn(eq.vm_all, eq.loss_mw), eq


@torch.no_grad()
def evaluate(policy, batch, pb, *, iters: int = 60, relax: float = GAMMA, cost_fn: Callable | None = None,
             metrics_fn: Callable | None = None) -> dict:
    """Mean metrics of ``policy`` at the local equilibrium, in eval mode (hard switches).

    Returns floats: every entry of ``metrics_fn(vm_all, loss_mw)`` averaged over the batch (entries whose name starts
    with ``worst`` or ``max`` are maximised instead), plus ``J`` (training cost, with margin), ``q_abs_mvar`` (mean
    |q|), ``q_use`` (mean |q| / qmax over inverters with qmax > 0), ``residual_max`` and ``n``.
    """
    cost_fn = cost_fn or default_cost_fn()
    metrics_fn = metrics_fn or default_metrics_fn()
    was_training = policy.training
    policy.eval()
    try:
        J, eq = _mean_cost(policy, batch, pb, cost_fn, iters, relax)
        out = {}
        for key, val in dict(metrics_fn(eq.vm_all, eq.loss_mw)).items():
            val = torch.as_tensor(val).to(torch.float64)
            reduce_max = key.startswith("worst") or key.startswith("max")
            out[key] = float(val.max() if reduce_max else val.mean())
        qmax = batch.qmax1
        use = torch.where(qmax > 0, eq.q.abs() / qmax.clamp_min(1e-12), torch.zeros_like(qmax))
        out.update(J=float(J.mean()), q_abs_mvar=float(eq.q.abs().mean()), q_use=float(use.mean()),
                   residual_max=float(eq.residual.max()), n=int(J.numel()))
        return out
    finally:
        policy.train(was_training)


@torch.no_grad()
def validation_cost(policy, val_set: Sequence, *, iters: int = 60, relax: float = GAMMA,
                    cost_fn: Callable | None = None, implicit: bool = False) -> tuple[float, float]:
    """(sample-weighted mean J, largest residual) over ``val_set`` = [(Batch, PlantBatch), ...], in eval mode."""
    cost_fn = cost_fn or default_cost_fn()
    was_training = policy.training
    policy.eval()
    try:
        total, count, res = 0.0, 0, 0.0
        for batch, pb in val_set:
            J, eq = _mean_cost(policy, batch, pb, cost_fn, iters, relax, implicit=implicit)
            total += float(J.sum())
            count += int(J.numel())
            res = max(res, float(eq.residual.max()))
        mean = total / max(count, 1)
        return (mean if np.isfinite(mean) else float("inf")), res
    finally:
        policy.train(was_training)


# ----------------------------------------------------------------------------------------------- training
@dataclass
class FitResult:
    policy: object                      # the trained policy (best restart loaded, eval mode)
    curve: list                         # per restart: np.ndarray (steps,) of training cost per step (train mode)
    val_costs: list                     # per restart: validation cost of the kept state (eval mode)
    best_restart: int
    wall_time: float                    # seconds
    n_params: int
    val_residual: list = field(default_factory=list)    # per restart: largest fixed-point residual on validation
    val_curve: list = field(default_factory=list)       # per restart: [(step, validation cost), ...]
    states: list = field(default_factory=list)          # per restart: kept state_dict (CPU copies)
    nonfinite_steps: list = field(default_factory=list)  # per restart: number of skipped steps (non-finite loss)
    settings: dict = field(default_factory=dict)

    @property
    def val_cost(self) -> float:
        return self.val_costs[self.best_restart]


def _rng(seed: int, *key: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(COMMLOSS_ROOT, spawn_key=(FIT_SPAWN_KEY, int(seed), *key)))


def _pair(item, pb_factory):
    """(Batch, PlantBatch) from what ``make_batch`` returned: a pair, or a Batch plus ``pb_factory(batch)``."""
    if isinstance(item, (tuple, list)) and len(item) == 2:
        return item[0], item[1]
    if pb_factory is None:
        raise TypeError("make_batch must return (Batch, PlantBatch), or pass pb_factory(batch) -> PlantBatch")
    return item, pb_factory(item)


def _stream(make_batch, pb_factory, gen):
    """Endless iterator of (Batch, PlantBatch): ``make_batch(gen)`` if callable, else a fixed sequence, cycled."""
    if callable(make_batch):
        while True:
            yield _pair(make_batch(gen), pb_factory)
    else:
        items = list(make_batch)
        if not items:
            raise ValueError("empty training set")
        while True:
            for item in items:
                yield _pair(item, pb_factory)


def _cpu_state(policy) -> dict:
    return {k: v.detach().cpu().clone() for k, v in policy.state_dict().items()}


def fit(policy, make_batch, pb_factory=None, steps: int = 300, lr: float = 0.03, restarts: int = 4,
        val_batches=8, seed: int = 0, *, iters: int = 60, relax: float = GAMMA, cost_fn: Callable | None = None,
        grad_clip: float | None = None, val_every: int = 0, log: Callable | None = None,
        implicit: bool = False) -> FitResult:
    """Train ``policy`` in place and return the best restart.

    policy       a ``cvvbench.commloss.policies.Policy`` (modified in place and returned in ``FitResult.policy``).
    make_batch   ``make_batch(gen) -> (Batch, PlantBatch)`` with ``gen`` a ``numpy.random.Generator``; or
                 ``make_batch(gen) -> Batch`` together with ``pb_factory(batch) -> PlantBatch``; or a fixed sequence
                 of such items (cycled in order).
    steps, lr    Adam steps per restart and learning rate (default betas, no weight decay, no schedule).
    restarts     number of initialisations: restart 0 is the default initialisation (``policy.reset()``), the others
                 are ``policy.random_init`` draws.
    val_batches  a sequence of (Batch, PlantBatch) from the validation split, or an int: that many batches drawn from
                 ``make_batch`` with a separate random stream.
    seed         everything random here derives from ``SeedSequence(COMMLOSS_ROOT, (FIT_SPAWN_KEY, seed, stream))``:
                 stream 0 = training batches (re-created for every restart, so every restart and every method that
                 is given the same seed sees the same batches), stream 1 = validation batches, stream 2 + r = the
                 initialisation of restart r.
    val_every    0: validate once at the end of each restart and keep the final state.  k > 0: also validate every
                 k steps and keep the best state seen in the restart (same rule for every method).
    grad_clip    optional global gradient-norm clip (None = off).
    implicit     False: unroll ``iters`` steps of the local loop and differentiate through them.  True: iterate the
                 loop to convergence without a graph and use the implicit gradient (:func:`implicit_equilibrium`);
                 when ``make_batch`` is a fixed sequence, the fixed point of the previous visit of a batch is the
                 starting point of the next (warm start, per restart).  Same fixed point, same gradient up to the
                 convergence tolerance, far fewer operations.

    Training runs in ``train()`` mode (differentiable surrogates), validation in ``eval()`` mode (hard switches).
    A step whose loss or gradient is not finite is skipped and counted.  Methods without parameters skip training:
    one validation pass, ``curve = [empty]``.
    """
    cost_fn = cost_fn or default_cost_fn()
    t0 = time.perf_counter()
    kw = dict(iters=iters, relax=relax, cost_fn=cost_fn, implicit=implicit)
    if isinstance(val_batches, (int, np.integer)):
        vgen = _rng(seed, 1)
        vstream = _stream(make_batch, pb_factory, vgen)
        val_set = [next(vstream) for _ in range(int(val_batches))]
    else:
        val_set = [_pair(item, pb_factory) for item in val_batches]
    if not val_set:
        raise ValueError("no validation batches")
    settings = dict(steps=int(steps), lr=float(lr), restarts=int(restarts), seed=int(seed), iters=int(iters),
                    relax=float(relax), grad_clip=grad_clip, val_every=int(val_every), n_val_batches=len(val_set),
                    implicit=bool(implicit))
    n_params = policy.n_params()
    res = FitResult(policy=policy, curve=[], val_costs=[], best_restart=0, wall_time=0.0, n_params=n_params,
                    settings=settings)

    if n_params == 0:
        policy.eval()
        cost, resid = validation_cost(policy, val_set, **kw)
        res.curve.append(np.zeros(0))
        res.val_costs.append(cost)
        res.val_residual.append(resid)
        res.val_curve.append([(0, cost)])
        res.states.append(_cpu_state(policy))
        res.nonfinite_steps.append(0)
        res.wall_time = time.perf_counter() - t0
        return res

    params = [p for p in policy.parameters() if p.requires_grad]
    for r in range(max(int(restarts), 1)):
        if r == 0:
            policy.reset()
        else:
            policy.random_init(_rng(seed, 2 + r))
        opt = torch.optim.Adam(params, lr=lr)
        warm = {} if (implicit and not callable(make_batch)) else None
        stream = _stream(make_batch, pb_factory, _rng(seed, 0))
        curve = np.full(int(steps), np.nan)
        vcurve, skipped = [], 0
        best_cost, best_resid, best_state = float("inf"), float("nan"), None
        for step in range(int(steps)):
            batch, pb = next(stream)
            policy.train()
            opt.zero_grad(set_to_none=True)
            J, _ = _mean_cost(policy, batch, pb, cost_fn, iters, relax, implicit=implicit, warm=warm)
            loss = J.mean()
            curve[step] = loss.item()
            ok = bool(torch.isfinite(loss))
            if ok:
                loss.backward()
                ok = all(p.grad is None or bool(torch.isfinite(p.grad).all()) for p in params)
            if ok:
                if grad_clip is not None:
                    torch.nn.utils.clip_grad_norm_(params, grad_clip)
                opt.step()
            else:
                skipped += 1
            last = step == int(steps) - 1
            if (val_every and (step + 1) % val_every == 0) or last:
                cost, resid = validation_cost(policy, val_set, **kw)
                vcurve.append((step + 1, cost))
                if log is not None:
                    log(dict(policy=getattr(policy, "name", "?"), restart=r, step=step + 1, train=curve[step],
                             val=cost))
                # without val_every the final state is kept; with it, the best state seen
                if best_state is None or cost < best_cost or not val_every:
                    best_cost, best_resid, best_state = cost, resid, _cpu_state(policy)
        if best_state is None:                                           # steps == 0
            best_cost, best_resid = validation_cost(policy, val_set, **kw)
            vcurve.append((0, best_cost))
            best_state = _cpu_state(policy)
        res.curve.append(curve)
        res.val_costs.append(best_cost)
        res.val_residual.append(best_resid)
        res.val_curve.append(vcurve)
        res.states.append(best_state)
        res.nonfinite_steps.append(skipped)

    res.best_restart = int(np.argmin(np.asarray(res.val_costs)))         # first minimum on ties
    policy.load_state_dict(copy.deepcopy(res.states[res.best_restart]))
    policy.eval()
    res.wall_time = time.perf_counter() - t0
    return res
