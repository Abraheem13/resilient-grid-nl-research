"""Batched torch AC plant of the communication-loss study against the validated NumPy plant (design sections 2, 4)."""
import copy
import subprocess
import sys

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from cvvbench.commloss import LAM, MARGIN, VTOL, plant  # noqa: E402

PV_SCALE = 1.5
N_PER_CFG = 50


@pytest.fixture(scope="module")
def grid():
    return plant.Grid.build("case33bw", PV_SCALE)


@pytest.fixture(scope="module")
def reference():
    """The NumPy plants the torch grid was built from, with a tighter solver tolerance for the comparison."""
    topo = plant._topology("case33bw")
    refs = []
    for P in topo["plants"]:
        Q = copy.copy(P)
        Q.tol = 1e-13
        refs.append(Q)
    return refs, topo["load_p"], topo["load_q"]


@pytest.fixture(scope="module")
def states(grid):
    """50 random states per configuration (300 samples, shuffled), q at +qmax, -qmax and inside the box."""
    rng = np.random.default_rng(20261230)
    B = N_PER_CFG * grid.n_cfg
    cfg = rng.permutation(np.repeat(np.arange(grid.n_cfg), N_PER_CFG))
    lm = rng.uniform(0.2, 1.1, (B, grid.n_load))
    p = rng.uniform(0.0, 1.0, (B, grid.n_der)) * grid.S.numpy()
    p[:40] = 0.0
    qmax = grid.qmax(torch.as_tensor(p)).numpy()
    q = rng.uniform(-1.0, 1.0, (B, grid.n_der)) * qmax
    q[0::3] = qmax[0::3]
    q[1::3] = -qmax[1::3]
    return dict(cfg=cfg, lm=lm, p=p, qmax=qmax, q=q)


def _bind(grid, st):
    cfg = torch.as_tensor(st["cfg"])
    return grid.bind(cfg, grid.s_base(cfg, torch.as_tensor(st["lm"]), torch.as_tensor(st["p"])))


def _ref_solve(P, Lp, Lq, lm, p, q):
    S = P.S_from(Lp * lm, Lq * lm, p, q_der=q)
    V = P.solve(S)
    i_slack = P.Y[P.ref, P.nr] @ V + P.Y[P.ref, P.ref] * P.Vs
    loss = (P.Vs * np.conj(i_slack)).real * P.base + S.real.sum() * P.base          # slack + net injections, MW
    return V, loss


def test_package_constants_do_not_import_torch():
    code = ("import sys, cvvbench.commloss as c; assert 'torch' not in sys.modules; "
            "assert (c.COMMLOSS_ROOT, c.T_C, c.GAMMA, c.LAM, c.MARGIN, c.VLO, c.VHI, c.VTOL) == "
            "(20261230, 15, 0.35, 1000.0, 0.005, 0.95, 1.05, 1e-4)")
    subprocess.run([sys.executable, "-c", code], check=True)


def test_grid_declaration(grid):
    assert (grid.n_cfg, grid.n_bus, grid.n_der, grid.n, grid.n_load) == (6, 33, 6, 32, 32)
    assert grid.labels == ("base", "T1", "T2", "T3", "T4", "T5")
    assert grid.k_s == 0.44 and grid.base_mva == 10.0
    np.testing.assert_allclose(grid.S.numpy(), 1.1 * 0.65 * PV_SCALE, rtol=1e-14)
    assert grid.pv_rating == pytest.approx(0.65 * PV_SCALE) and grid.pv_cap == 1.1
    assert grid.uniform_injection
    g1 = plant.Grid.build("case33bw", 1.0)
    np.testing.assert_allclose(g1.S.numpy(), 0.715, rtol=1e-14)
    assert torch.equal(g1.Z, grid.Z)


def test_qmax(grid):
    S = grid.S[0].item()
    p = torch.tensor([[0.0, 0.5 * S, 0.95 * S, S, 0.2, 0.3]], dtype=torch.float64)
    want = np.minimum(0.44 * S, np.sqrt(np.maximum(S**2 - p.numpy() ** 2, 0.0)))
    np.testing.assert_allclose(grid.qmax(p).numpy(), want, rtol=1e-14, atol=0)
    assert grid.qmax(p)[0, 3].item() == 0.0 and grid.qmax(p)[0, 0].item() == pytest.approx(0.44 * S)


def test_matches_numpy_plant(grid, reference, states):
    """All 6 configurations, 50 states each, q at +-qmax included: |V| within 1e-9 p.u., losses within 1e-9 MW."""
    refs, Lp, Lq = reference
    st = states
    pb = _bind(grid, st)
    vm, loss = pb.solve(torch.as_tensor(st["q"]))
    assert vm.shape == (len(st["cfg"]), grid.n_bus) and loss.shape == (len(st["cfg"]),)
    assert vm.dtype == torch.float64 and loss.dtype == torch.float64
    vd = pb.vm_der(vm)
    dv = dl = dd = 0.0
    for b, c in enumerate(st["cfg"]):
        P = refs[c]
        V, l = _ref_solve(P, Lp, Lq, st["lm"][b], st["p"][b], st["q"][b])
        dv = max(dv, np.abs(P.vm_energised(V) - vm[b].numpy()).max())
        dd = max(dd, np.abs(P.vm_der(V) - vd[b].numpy()).max())
        dl = max(dl, abs(l - loss[b].item()))
    assert dv < 1e-9 and dd < 1e-9, (dv, dd)
    assert dl < 1e-9, dl
    assert float(vm.min()) < 0.93 and float(vm.max()) > 1.07          # the states do reach beyond both limits


def test_sens_q_matches_numpy_plant(grid, reference, states):
    refs, Lp, Lq = reference
    st = states
    pb = _bind(grid, st)
    X = pb.sens_q(torch.as_tensor(st["q"]))
    assert X.shape == (len(st["cfg"]), 6, 6)
    worst = 0.0
    for b, c in enumerate(st["cfg"]):
        V, _ = _ref_solve(refs[c], Lp, Lq, st["lm"][b], st["p"][b], st["q"][b])
        worst = max(worst, np.abs(refs[c].sens_q(V) - X[b].numpy()).max())
    assert worst < 1e-7, worst


def test_sens_q_matches_autograd(grid, states):
    st = states
    pb = _bind(grid, st)
    q = torch.as_tensor(st["q"]).clone().requires_grad_(True)
    X = pb.sens_q(q.detach())
    for i in range(grid.n_der):
        vm, _ = pb.solve(q)
        g, = torch.autograd.grad(pb.vm_der(vm)[:, i].sum(), q)
        assert float((g - X[:, i, :]).abs().max()) < 1e-10


def test_gradients_against_finite_differences(grid, states):
    st = states
    pb = _bind(grid, st)
    q0 = torch.as_tensor(st["q"])
    q = q0.clone().requires_grad_(True)
    vm, loss = pb.solve(q)
    g_loss, = torch.autograd.grad(loss.sum(), q, retain_graph=True)
    g_cost, = torch.autograd.grad(plant.cost(vm, loss).sum(), q)
    fd_loss = torch.zeros_like(q0); fd_cost = torch.zeros_like(q0)
    with torch.no_grad():
        for k in range(grid.n_der):
            for h, fd in ((1e-4, fd_loss), (1e-5, fd_cost)):
                e = torch.zeros_like(q0); e[:, k] = h
                vp, lp = pb.solve(q0 + e); vn, ln = pb.solve(q0 - e)
                fd[:, k] = (lp - ln) / (2 * h) if fd is fd_loss else \
                    (plant.cost(vp, lp) - plant.cost(vn, ln)) / (2 * h)
    # losses are smooth; the step is large enough for the solver tolerance (1e-11 MW) not to matter
    assert float((fd_loss - g_loss).abs().max()) < 1e-7, float((fd_loss - g_loss).abs().max())
    # the second derivative of the penalty jumps at the band edge, which limits central differences: relative
    err = (fd_cost - g_cost).abs() / (1.0 + g_cost.abs())
    assert float(err.max()) < 2e-5, float(err.max())
    assert float(g_cost.abs().max()) > 1.0                               # the penalty is active in these states
    lin = pb.linearize(q0)
    assert float((lin["g_loss"] - g_loss).abs().max()) < 1e-9
    assert float(torch.linalg.eigvalsh(lin["h_loss"]).min()) > -1e-12


def test_second_derivative_matches_finite_differences(grid, states):
    """With create_graph=True the adjoint iteration is differentiated; without it nothing is recorded."""
    st = states
    pb = _bind(grid, st)
    q0 = torch.as_tensor(st["q"]) * 0.5                                   # inside the box

    def grad_cost(qq, create_graph=False):
        qq = qq.clone().requires_grad_(True)
        g, = torch.autograd.grad(plant.cost(*pb.solve(qq)).sum(), qq, create_graph=create_graph)
        return qq, g

    assert not grad_cost(q0)[1].requires_grad
    k, h = 2, 1e-5
    qq, g = grad_cost(q0, create_graph=True)
    hess_col, = torch.autograd.grad(g[:, k].sum(), qq)
    e = torch.zeros_like(q0); e[:, k] = h
    fd = (grad_cost(q0 + e)[1] - grad_cost(q0 - e)[1]) / (2 * h)
    err = (hess_col - fd).abs() / (1.0 + fd.abs())
    assert float(torch.quantile(err.amax(dim=1), 0.9)) < 1e-5              # a few rows sit on a band edge (kink)
    assert float(fd.abs().max()) > 1.0


def test_warm_start_set_injections_no_grad_and_subset(grid, states):
    st = states
    cfg = torch.as_tensor(st["cfg"])
    lm, p, q = torch.as_tensor(st["lm"]), torch.as_tensor(st["p"]), torch.as_tensor(st["q"])
    fresh = grid.bind(cfg, grid.s_base(cfg, 0.9 * lm, p))
    vm_ref, loss_ref = fresh.solve(q)
    pb = _bind(grid, st)
    with torch.no_grad():
        pb.solve(torch.zeros_like(q))                      # leaves a warm start far from the next solution
        pb.set_injections(grid.s_base(cfg, 0.9 * lm, p))
        vm, loss = pb.solve(q)
    assert not vm.requires_grad
    assert float((vm - vm_ref).abs().max()) < 1e-10 and float((loss - loss_ref).abs().max()) < 1e-9
    assert pb.last_iters < fresh.last_iters + 3
    rows = torch.arange(0, len(cfg), 7)
    vs, ls = pb.subset(rows).solve(q[rows])
    assert float((vs - vm_ref[rows]).abs().max()) < 1e-10 and float((ls - loss_ref[rows]).abs().max()) < 1e-9
    with pytest.raises(ValueError):
        pb.set_injections(grid.s_base(cfg[:5], lm[:5], p[:5]))
    one = grid.bind(3, grid.s_base(3, lm[:4], p[:4]))        # an int configuration is broadcast
    assert one.cfg.tolist() == [3, 3, 3, 3]


def test_cost_and_metrics():
    vm = torch.tensor([[1.0, 1.04, 1.047, 1.06, 0.93, 1.05005],
                       [1.0, 1.0, 1.0, 1.0, 0.951, 1.049]], dtype=torch.float64)
    loss = torch.tensor([0.1, 0.2], dtype=torch.float64)
    ex_m = np.maximum(np.abs(vm.numpy() - 1.0) - (0.05 - MARGIN), 0.0)
    np.testing.assert_allclose(plant.cost(vm, loss).numpy(), loss.numpy() + LAM * (ex_m**2).sum(1), rtol=1e-12)
    np.testing.assert_allclose(plant.cost(vm, loss, margin=0.0, lam=10.0).numpy(),
                               loss.numpy() + 10.0 * (np.maximum(np.abs(vm.numpy() - 1) - 0.05, 0) ** 2).sum(1),
                               rtol=1e-12)
    m = plant.metrics(vm, loss)
    assert set(m) == {"loss_kw", "bus_viol", "any_viol", "viol_int", "worst", "j_eval"}
    ex = np.maximum(vm.numpy() - 1.05, 0) + np.maximum(0.95 - vm.numpy(), 0)
    np.testing.assert_allclose(m["loss_kw"].numpy(), [100.0, 200.0], rtol=1e-14)
    np.testing.assert_allclose(m["bus_viol"].numpy(), (ex > VTOL).mean(1), rtol=1e-14)   # 1.05005 is below VTOL
    assert m["bus_viol"][0].item() == pytest.approx(2 / 6)
    np.testing.assert_allclose(m["any_viol"].numpy(), [1.0, 0.0])
    np.testing.assert_allclose(m["viol_int"].numpy(), ex.sum(1), atol=1e-15)
    np.testing.assert_allclose(m["worst"].numpy(), ex.max(1), atol=1e-15)
    np.testing.assert_allclose(m["j_eval"].numpy(), loss.numpy() + LAM * (ex**2).sum(1), rtol=1e-12)


# ------------------------------------------------------------------- request at the substation (tasks pcc0, pccreq)
MU = 0.5


def _request(states, seed=5):
    return torch.as_tensor(np.random.default_rng(seed).uniform(-0.5, 0.5, len(states["cfg"])))


def test_q_sub_matches_numpy_plant(grid, reference, states):
    """Reactive power imported at the slack bus against the NumPy plant, all six configurations; sign convention."""
    refs, Lp, Lq = reference
    q = torch.as_tensor(states["q"])
    pb = _bind(grid, states)
    q_sub = pb.q_sub(q).numpy()
    parts = pb.parts(q)
    lin = pb.linearize(q)
    want_q, want_loss = np.zeros(len(q_sub)), np.zeros(len(q_sub))
    for b in range(len(q_sub)):
        P = refs[states["cfg"][b]]
        V, want_loss[b] = _ref_solve(P, Lp, Lq, states["lm"][b], states["p"][b], states["q"][b])
        want_q[b] = (P.Vs * np.conj(P.Y[P.ref, P.nr] @ V + P.Y[P.ref, P.ref] * P.Vs)).imag * P.base
    assert set(states["cfg"]) == set(range(6))
    assert np.abs(q_sub - want_q).max() < 1e-9, np.abs(q_sub - want_q).max()
    assert np.abs(parts["q_sub"].numpy() - want_q).max() < 1e-9
    assert np.abs(lin["q_sub"].numpy() - want_q).max() < 1e-9
    assert np.abs(parts["loss_mw"].numpy() - want_loss).max() < 1e-9
    assert parts["r"] is None and parts["mu"] == 0.0 and bool(torch.isnan(parts["err"]).all())
    # positive = import: a feeder with loads only draws the reactive power of its loads plus that of its lines
    B = grid.n_cfg
    cfg = torch.arange(B)
    lm = torch.full((B, grid.n_load), 0.8, dtype=torch.float64)
    zero = torch.zeros(B, grid.n_der, dtype=torch.float64)
    pb0 = grid.bind(cfg, grid.s_base(cfg, lm, zero))
    q0 = pb0.q_sub(zero).numpy()
    load_q = 0.8 * float(np.sum(Lq))
    assert load_q > 1.0 and (q0 > load_q).all() and (q0 < load_q + 0.3).all(), (q0, load_q)
    # an inverter that injects reactive power lowers the import, nearly one for one
    g = pb0.linearize(zero)["g_qsub"]
    assert bool((g < -0.8).all()) and bool((g > -1.3).all())
    inj = zero.clone(); inj[:, 2] = 0.1
    assert bool((pb0.q_sub(inj) < pb0.q_sub(zero) - 0.08).all())


def test_request_effective_loss(grid, states):
    """solve returns loss + mu (q_sub - r)^2 while a request is bound; parts gives the terms; clearing restores."""
    q = torch.as_tensor(states["q"])
    r = _request(states)
    pb = _bind(grid, states)
    vm0, loss0 = pb.solve(q)
    qs = pb.q_sub(q)
    pb.set_request(r, MU)
    vm1, eff = pb.solve(q)
    assert torch.allclose(vm1, vm0, rtol=0, atol=1e-10)          # a second solve starts from the first one's voltages
    assert torch.allclose(eff, loss0 + MU * (qs - r) ** 2, rtol=0, atol=1e-10)
    parts = pb.parts(q)
    assert set(parts) == {"loss_mw", "q_sub", "r", "err", "mu"} and parts["mu"] == MU
    assert torch.equal(parts["r"], r) and torch.allclose(parts["err"], qs - r, rtol=0, atol=1e-10)
    assert torch.allclose(parts["loss_mw"], loss0, rtol=0, atol=1e-10)
    assert not any(v.requires_grad for v in parts.values() if isinstance(v, torch.Tensor))
    rr, mu = pb.request
    assert torch.equal(rr, r) and mu == MU
    # kept across set_injections, carried by subset (rows in the original order)
    S = grid.s_base(torch.as_tensor(states["cfg"]), torch.as_tensor(states["lm"]) * 0.9, torch.as_tensor(states["p"]))
    pb.set_injections(S)
    assert torch.equal(pb.request[0], r)
    rows = torch.tensor([7, 3, 250, 11])
    sub = pb.subset(rows)
    assert torch.equal(sub.request[0], r[rows]) and sub.request[1] == MU
    assert torch.allclose(sub.solve(q[rows])[1], pb.solve(q)[1][rows], rtol=0, atol=1e-10)
    mask = torch.zeros(len(r), dtype=torch.bool); mask[::7] = True
    assert torch.equal(pb.subset(mask).request[0], r[mask])
    # a scalar request, a zero weight, and clearing
    pb.set_request(0.25, MU)
    assert torch.equal(pb.request[0], torch.full_like(r, 0.25))
    with pytest.raises(ValueError):
        pb.set_request(r[:5], MU)
    with pytest.raises(ValueError):
        pb.set_request(r, -1.0)
    pb.set_request(None)
    assert pb.request == (None, 0.0) and pb.parts(q)["r"] is None


def test_loss_task_is_unchanged_by_the_request_code(grid, states):
    """With no request bound (never bound, or bound and cleared) every output is bit for bit what it is without."""
    q = torch.as_tensor(states["q"])
    a = _bind(grid, states)
    b = _bind(grid, states)
    b.set_request(_request(states), MU)
    b.set_request(None)
    va, la = a.solve(q)
    vb, lb = b.solve(q)
    assert torch.equal(va, vb) and torch.equal(la, lb)
    A, Bl = a.linearize(q), b.linearize(q)
    for k in ("vm_all", "loss_mw", "jm", "g_loss", "h_loss"):
        assert torch.equal(A[k], Bl[k]), k
    # the losses returned without a request are the true losses of `parts`
    assert torch.allclose(a.parts(q)["loss_mw"], la, rtol=0, atol=1e-10)
    # a bound request with weight zero changes nothing either (a fresh plant: same cold start as `a`)
    c = _bind(grid, states)
    c.set_request(_request(states), 0.0)
    vz, lz = c.solve(q)
    assert torch.equal(vz, va) and torch.equal(lz, la)
    m0, mz = plant.metrics(va, la), plant.metrics(vz, lz)
    assert all(torch.equal(m0[k], mz[k]) for k in m0)


def test_request_gradients_against_finite_differences(grid, states):
    """d loss_eff / dq from the implicit adjoint and from linearize against central differences (interior q)."""
    idx = np.arange(2, 300, 3)[:60]                                # rows with q inside the box
    st = {k: v[idx] for k, v in states.items()}
    q = torch.as_tensor(st["q"])
    r = _request(st, 9)
    pb = _bind(grid, st)
    pb.set_request(r, MU)
    qv = q.clone().requires_grad_(True)
    vm, eff = pb.solve(qv)
    g_auto, = torch.autograd.grad(eff.sum(), qv)
    lin = pb.linearize(q)
    assert torch.allclose(lin["loss_mw"], eff.detach(), rtol=0, atol=1e-10)
    assert float((lin["g_loss"] - g_auto).abs().max()) < 1e-9, float((lin["g_loss"] - g_auto).abs().max())
    h = 1e-4
    g_fd, gq_fd = torch.zeros_like(q), torch.zeros_like(q)
    for k in range(grid.n_der):
        e = torch.zeros_like(q); e[:, k] = h
        with torch.no_grad():
            g_fd[:, k] = (pb.solve(q + e)[1] - pb.solve(q - e)[1]) / (2 * h)
            gq_fd[:, k] = (pb.q_sub(q + e) - pb.q_sub(q - e)) / (2 * h)
    assert float((g_auto - g_fd).abs().max()) < 2e-7, float((g_auto - g_fd).abs().max())
    assert float((lin["g_loss"] - g_fd).abs().max()) < 2e-7
    assert float((lin["g_qsub"] - gq_fd).abs().max()) < 2e-7, float((lin["g_qsub"] - gq_fd).abs().max())
    # q_sub is differentiable on its own
    qv2 = q.clone().requires_grad_(True)
    gq_auto, = torch.autograd.grad(pb.q_sub(qv2).sum(), qv2)
    assert float((gq_auto - lin["g_qsub"]).abs().max()) < 1e-9
    # composition of the effective model: gradient and Gauss-Newton curvature of the tracking term
    pb.set_request(None)
    base = pb.linearize(q)
    err = (base["q_sub"] - r)[:, None]
    assert torch.allclose(lin["g_loss"], base["g_loss"] + 2 * MU * err * base["g_qsub"], rtol=0, atol=1e-9)
    gg = base["g_qsub"][:, :, None] * base["g_qsub"][:, None, :]
    assert torch.allclose(lin["h_loss"], base["h_loss"] + 2 * MU * gg, rtol=0, atol=1e-9)
    assert float(torch.linalg.eigvalsh(lin["h_loss"]).min()) > -1e-10


def test_metrics_with_parts():
    vm = torch.tensor([[1.0, 1.04, 1.047, 1.06, 0.93, 1.05005],
                       [1.0, 1.0, 1.0, 1.0, 0.951, 1.049]], dtype=torch.float64)
    true_loss = torch.tensor([0.1, 0.2], dtype=torch.float64)
    err = torch.tensor([0.3, -0.1], dtype=torch.float64)
    r = torch.tensor([0.2, 0.0], dtype=torch.float64)
    parts = dict(loss_mw=true_loss, q_sub=r + err, r=r, err=err, mu=MU)
    eff = true_loss + MU * err ** 2
    base = plant.metrics(vm, true_loss)
    m = plant.metrics(vm, eff, parts=parts)
    assert set(m) == set(base) | {"q_sub", "q_err", "q_abs_err"}
    for k in ("loss_kw", "bus_viol", "any_viol", "viol_int", "worst"):
        assert torch.equal(m[k], base[k]), k
    assert torch.equal(m["q_err"], err) and torch.equal(m["q_abs_err"], err.abs()) and torch.equal(m["q_sub"], r + err)
    np.testing.assert_allclose(m["j_eval"].numpy(), (base["j_eval"] + MU * err ** 2).numpy(), rtol=1e-14)
    # parts without a request: true losses, NaN errors, no tracking term
    nan = torch.full_like(err, float("nan"))
    m2 = plant.metrics(vm, true_loss, parts=dict(loss_mw=true_loss, q_sub=r, r=None, err=nan, mu=0.0))
    assert torch.equal(m2["j_eval"], base["j_eval"]) and bool(torch.isnan(m2["q_err"]).all())
