"""Central optimum q* = argmin J over the box |q_i| <= qmax_i, batched (docs/COMMLOSS_DESIGN.md section 5).

Method. A damped projected Gauss-Newton iteration with exact AC gradients; this replaces the plain projected gradient
named in the design file because the cost is badly conditioned when a voltage limit is active (the penalty curvature
is about a thousand times the loss curvature), where plain projected gradient needs thousands of steps.

Per iteration and per sample:
  1. gradient g of J: exact, by automatic differentiation through `PlantBatch.solve` (adjoint of the AC fixed point);
  2. curvature model H = 2 base Re(T^H herm(Y) T) + 2 lam Jm^T D Jm + mu I, with T = dV/dq the exact tangent
     (refreshed every `refresh` iterations), Jm = d|V|/dq and D the set of buses outside the tightened band;
     H is positive semi-definite by construction;
  3. step d = minimiser over the box of the model "g.d + loss curvature + exact penalty on the linearised voltages"
     (`_model_min`: active-set projected Newton on a 6-variable convex piecewise-quadratic programme);
  4. the step is taken only if the true cost J does not rise (steps with a predicted gain below 1e-10 MW, which a
     cost evaluation cannot resolve, are taken on the model's word); mu (Levenberg-Marquardt damping) grows after a
     rejected or poor step and shrinks after a good one.
It stops when every sample has a projected-gradient residual max_i |q_i - clip(q_i - g_i, -qmax_i, qmax_i)| (MVAr
after a unit step, g in MW per MVAr) below `tol`, or after `iters` iterations. No random numbers: the result is a
deterministic function of the inputs.

Starts. q = 0 and the corner of the box opposite to the first solution (sign(q*) flipped, full magnitude), plus any
`extra_starts`; the lowest cost per sample is kept (ties keep the earlier start).

Convergence, measured: see the docstring of `optimum` and tests/test_commloss_scenarios.py::test_optimum_converged.
"""
from __future__ import annotations

import torch

from . import LAM, MARGIN
from .plant import RDTYPE, V_CENTRE, V_HALF, PlantBatch, cost

ITERS = 40          # cap on Gauss-Newton iterations per start
TOL = 1e-7          # projected-gradient residual at which a sample counts as converged
REFRESH = 3         # the tangent (curvature model) is recomputed every REFRESH iterations
MU0, MU_MIN, MU_MAX = 1e-6, 1e-9, 1e9
EPS_F = 1e-12       # MW; noise of one cost evaluation (the AC solver stops at 1e-10 p.u. plus one polishing step)
PRED_SMALL = 1e-10  # MW; predicted gains below this are not checked against the true cost
MU_REJECT = 0.1      # after a rejected step the damping is at least this share of the mean loss curvature
QP_ITERS = 12
QP_REL = 1e-3       # the model is minimised until an iteration gains less than this share of the total gain
_ALPHAS = (1.0, 0.5, 0.25, 0.1, 0.03, 1e-3)


@torch.no_grad()
def _model_min(g, Hl, jm, vm, lo, hi, mu, lam: float, band: float, iters: int = QP_ITERS):
    """Minimise the local model over the box lo <= d <= hi (lo <= 0 <= hi), batched.

    m(d) = g.d + d.(Hl + mu I).d / 2 + lam * sum_e [phi(u_e + jm_e.d) - phi(u_e) - phi'(u_e) jm_e.d],
    u = vm - centre, phi(x) = max(|x| - band, 0)^2: the loss part is quadratic, the voltage penalty keeps its exact
    piecewise-quadratic shape on the linearised voltages, and the gradient at d = 0 is the exact gradient g whatever
    the age of jm. m is convex and once differentiable; its second derivative jumps where a bus crosses the band edge.

    Active-set projected Newton. For a guessed set D of buses outside the band the model is one quadratic (each bus
    of D contributes lam (|x_e| - band)^2 with its signed distance, also when it is still inside), minimised over
    the free variables (Bertsekas' rule for the box). Guesses per iteration: the buses outside now, the buses outside
    at the minimiser of that first guess, and all buses with the true gradient (an upper bound of the curvature).
    A projected gradient step of length 1 / L, L an upper bound of the curvature, is always among the candidates, so
    every iteration decreases m unless d is already optimal. The candidate with the lowest m is taken, over a fixed
    list of step lengths for the Newton directions; a row stops when an iteration gains less than QP_REL of the
    total gain so far (the outer iteration does not need the exact minimiser of an approximate model). Returns (d, m(d) without the mu term).
    """
    B, m = g.shape
    u_all = vm - V_CENTRE
    eye = torch.eye(m, dtype=g.dtype, device=g.device)
    Hmu_all = Hl + mu[:, None, None] * eye

    def phi(x):
        return torch.relu(x.abs() - band) ** 2

    def dphi(x):
        return 2.0 * torch.relu(x.abs() - band) * torch.sign(x)

    glin_all = g - lam * (jm.transpose(1, 2) @ dphi(u_all)[:, :, None]).squeeze(2)
    d_out = torch.zeros_like(g)
    f_out = torch.zeros(B, dtype=g.dtype, device=g.device)
    rows = torch.arange(B, device=g.device)
    alphas = torch.tensor(_ALPHAS, dtype=g.dtype, device=g.device)[None, :, None, None]      # (1, A, 1, 1)
    JJ_all = (jm[:, :, :, None] * jm[:, :, None, :]).reshape(B, -1, m * m)                   # (B, n_bus, 36)
    u, Hmu, glin, J, JJ, lo_, hi_ = u_all, Hmu_all, glin_all, jm, JJ_all, lo, hi
    d, f = d_out.clone(), f_out.clone()
    for _ in range(iters):
        n = rows.numel()
        Jt = J.transpose(1, 2)
        phi0 = phi(u).sum(-1)
        x = u + (J @ d[:, :, None]).squeeze(2)
        rho, sgn = x.abs() - band, torch.sign(x)
        base = glin + (Hmu @ d[:, :, None]).squeeze(2)
        r = base + 2.0 * lam * (Jt @ (torch.relu(rho) * sgn)[:, :, None]).squeeze(2)
        at_lo, at_hi = d <= lo_, d >= hi_
        free = (~((at_lo & (r > 0)) | (at_hi & (r < 0)))).to(g.dtype)

        def newton(D, grad, free):
            H = Hmu + 2.0 * lam * (D[:, :, None] * JJ).sum(dim=1).reshape(n, m, m)
            H = H * free[:, :, None] * free[:, None, :] + torch.diag_embed(1.0 - free)
            return -torch.linalg.solve(H, (grad * free)[:, :, None]).squeeze(2)

        def piece(D, free):                 # minimiser of the quadratic that holds if exactly the buses of D are outside
            return newton(D, base + 2.0 * lam * (Jt @ (D * rho * sgn)[:, :, None]).squeeze(2), free)

        D0 = (rho > 0).to(g.dtype)
        p0 = piece(D0, free)
        # a variable on a bound that this step would push outside is fixed as well (otherwise clipping it can turn
        # a good step into a bad one), and the step is recomputed
        free = free * (~((at_lo & (p0 < 0)) | (at_hi & (p0 > 0)))).to(g.dtype)
        p0 = piece(D0, free)
        p1 = piece((((x + (J @ p0[:, :, None]).squeeze(2)).abs() - band) > 0).to(g.dtype), free)
        p2 = newton(torch.ones_like(rho), r, free)
        ps = torch.stack([p0, p1, p2], dim=1)                                                 # (n, 3, 6)
        cand = (d[:, None, None] + alphas * ps[:, None]).reshape(n, -1, m)                    # (n, A * 3, 6)
        # projected gradient step of length 1 / L, L >= largest curvature of m: always decreases m unless d is optimal
        L = torch.diagonal(Hmu, dim1=1, dim2=2).sum(dim=1) + 2.0 * lam * (J * J).sum(dim=(1, 2))
        cand = torch.cat([cand, (d - r / L[:, None])[:, None, :]], dim=1)
        cand = torch.minimum(torch.maximum(cand, lo_[:, None]), hi_[:, None])
        xc = u[:, None] + cand @ Jt
        fc = (glin[:, None] * cand).sum(-1) + 0.5 * (cand * (cand @ Hmu)).sum(-1) \
            + lam * (phi(xc).sum(-1) - phi0[:, None])                                         # Hmu is symmetric
        fbest, ibest = fc.min(dim=1)
        better = fbest < f - 1e-15 * (1.0 + f.abs())
        more = better & (fbest < f - QP_REL * fbest.abs())     # worth another iteration: gained > QP_REL of the total
        best = torch.gather(cand, 1, ibest[:, None, None].expand(n, 1, m)).squeeze(1)
        d = torch.where(better[:, None], best, d)
        f = torch.where(better, fbest, f)
        d_out[rows], f_out[rows] = d, f
        n_more = int(more.sum())
        if n_more == 0:
            break
        if n_more < n:                                                    # the other rows are finished
            rows, d, f, u, Hmu, glin, J, JJ, lo_, hi_ = (
                t[more] for t in (rows, d, f, u, Hmu, glin, J, JJ, lo_, hi_))
    return d_out, f_out - 0.5 * mu * (d_out * d_out).sum(-1)


def _value_grad(pb: PlantBatch, q: torch.Tensor, lam: float, margin: float):
    """Cost, exact gradient and voltages at q."""
    with torch.enable_grad():
        qv = q.detach().clone().requires_grad_(True)
        vm, loss = pb.solve(qv)
        f = cost(vm, loss, margin=margin, lam=lam)
        g, = torch.autograd.grad(f.sum(), qv)
    return f.detach(), g, vm.detach(), loss.detach()


@torch.no_grad()
def _descend(pb: PlantBatch, qmax: torch.Tensor, q: torch.Tensor, iters: int, lam: float, margin: float, tol: float,
             refresh: int):
    """Damped projected Gauss-Newton from q. Rows that have converged are dropped from the working batch."""
    def residual(q, g, qmax):
        return (q - torch.minimum(torch.maximum(q - g, -qmax), qmax)).abs().amax(dim=1)

    B = q.shape[0]
    band = V_HALF - margin
    f, g, vm, _ = _value_grad(pb, q, lam, margin)
    kkt = residual(q, g, qmax)
    q_out, f_out, kkt_out = q.clone(), f.clone(), kkt.clone()
    rows = torch.arange(B, device=q.device)              # rows of the caller's batch still being worked on
    cur, qm = pb, qmax
    mu = torch.full((B,), MU0, dtype=RDTYPE, device=q.device)
    lin, age, n_it = None, 0, 0
    for it in range(iters):
        todo = kkt >= tol
        n_todo = int(todo.sum())
        if n_todo == 0:
            break
        if 2 * n_todo <= rows.numel():                   # at least half converged: shrink the working batch
            cur = cur.subset(todo)
            rows, qm, q, f, g, vm, mu, kkt = (x[todo] for x in (rows, qm, q, f, g, vm, mu, kkt))
            if lin is not None:
                lin = {k: v[todo] for k, v in lin.items()}
        n_it = it + 1
        if lin is None or age >= refresh:
            lin, age = cur.linearize(q), 0
        age += 1
        d, m_d = _model_min(g, lin["h_loss"], lin["jm"], vm, -qm - q, qm - q, mu, lam, band)
        q_try = torch.minimum(torch.maximum(q + d, -qm), qm)
        f_t, g_t, vm_t, _ = _value_grad(cur, q_try, lam, margin)
        act, pred = f - f_t, -m_d
        # A step whose predicted gain is below what a cost evaluation can resolve is taken on the model's word
        # (the model is convex and such a step is tiny); otherwise the true cost must not rise.
        small = pred < PRED_SMALL
        ok = small | (act > -EPS_F)
        rho = act / pred.clamp_min(1e-300)
        floor = MU_REJECT * torch.diagonal(lin["h_loss"], dim1=1, dim2=2).mean(dim=1)
        mu = torch.where(small | (ok & (rho > 0.75)), mu / 5.0,
                         torch.where(~ok, torch.maximum(10.0 * mu, floor), torch.where(rho < 0.25, 4.0 * mu, mu)))
        mu = mu.clamp(MU_MIN, MU_MAX)
        q = torch.where(ok[:, None], q_try, q); g = torch.where(ok[:, None], g_t, g)
        vm = torch.where(ok[:, None], vm_t, vm); f = torch.where(ok, f_t, f)
        kkt = residual(q, g, qm)
        q_out[rows], f_out[rows], kkt_out[rows] = q, f, kkt
    return q_out, f_out, kkt_out, n_it


@torch.no_grad()
def optimum(pb: PlantBatch, qmax: torch.Tensor, iters: int = ITERS, lam: float = LAM, margin: float = MARGIN,
            *, extra_starts: torch.Tensor | None = None, tol: float = TOL, refresh: int = REFRESH,
            return_info: bool = False):
    """Central optimum for every sample bound in `pb`.

    qmax (B, 6) MVAr. Returns (q_star (B, 6), vm_all (B, n_bus), loss_mw (B,)), all detached; with
    `return_info=True` a fourth item, a dict with `cost` (B,), `kkt` (B,) residual of the kept solution,
    `iters` (iterations used per start), `start` (B,) index of the start that was kept and `cost_by_start`.

    extra_starts: optional (R, B, 6) further starting points (clipped to the box).

    How converged it is (case33bw, 200 random training-week states per PV scale over all six configurations,
    defaults, measured on 2026-12-30; the same check is the test `test_optimum_converged`): five extra uniform random
    restarts with three times the iteration cap improved the cost by more than 1e-4 MW (or 1e-3 relative) on 0 of
    200 samples at PV scale 1.0 and 0 of 200 at PV scale 1.5. Largest improvement 3.7e-14 MW (1.0) and 3.8e-13 MW
    (1.5); largest spread of the final cost over the seven starts 7.2e-13 and 1.9e-12 MW; largest difference in q*
    3.3e-6 MVAr; 6 to 9 iterations per start, residual below 1e-7 for every sample. No second local minimum was seen.

    Task with a request at the substation: bind it with `pb.set_request(r, mu)` before the call. The plant then
    returns the effective loss `loss + mu (q_sub - r)^2` and its Gauss-Newton model, so J2 is minimised by the same
    code and the third item returned is that effective loss (`pb.parts(q)` gives the true losses and the exchange).
    Same check for r = 0, mu = 0.5 (test `test_optimum_with_request_converged`): 0 of 200 samples improved at both PV
    scales, largest improvement 2.5e-14 MW (1.0) and 4.2e-13 MW (1.5), spread over the seven starts 3.7e-13 and
    2.4e-12 MW, largest difference in q* 7.8e-7 and 3.1e-6 MVAr. Here a few samples use the whole iteration budget
    in one start and stop at a residual of 1e-7 to 3e-7: the model's remaining gain (below 1e-15 MW) is under what
    the inner solver accepts as an improvement, so the point no longer moves. The cost is converged all the same.
    """
    qmax = torch.as_tensor(qmax, dtype=RDTYPE, device=pb.grid.device)
    if qmax.shape != (pb.B, pb.grid.n_der):
        raise ValueError(f"qmax must have shape ({pb.B}, {pb.grid.n_der}), got {tuple(qmax.shape)}")
    runs, used = [], []

    def run(q_init):
        q, f, kkt, n_it = _descend(pb, qmax, torch.minimum(torch.maximum(q_init, -qmax), qmax), iters, lam, margin,
                                   tol, refresh)
        runs.append((q, f, kkt)); used.append(n_it)

    run(torch.zeros_like(qmax))
    q1 = runs[0][0]
    run(torch.where(q1 > 0, -qmax, qmax))
    if extra_starts is not None:
        for q_init in torch.as_tensor(extra_starts, dtype=RDTYPE, device=qmax.device):
            run(q_init)
    q, f, kkt = runs[0]
    start = torch.zeros(pb.B, dtype=torch.long, device=qmax.device)
    for i, (qi, fi, ki) in enumerate(runs[1:], start=1):
        better = fi < f
        q = torch.where(better[:, None], qi, q); kkt = torch.where(better, ki, kkt)
        start = torch.where(better, torch.full_like(start, i), start); f = torch.where(better, fi, f)
    vm, loss = pb.solve(q)
    if return_info:
        info = dict(cost=cost(vm, loss, margin=margin, lam=lam), kkt=kkt, iters=tuple(used), start=start,
                    cost_by_start=torch.stack([r[1] for r in runs]))
        return q, vm, loss, info
    return q, vm, loss
