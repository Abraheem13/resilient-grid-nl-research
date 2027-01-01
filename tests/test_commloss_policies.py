"""Local policies of docs/COMMLOSS_DESIGN.md section 7: interface, slope bounds, reductions, age handling."""
import math

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from cvvbench.commloss import policies as P  # noqa: E402

F64 = torch.float64
T_C = P.T_C
S_REF = torch.tensor([0.70, 0.55, 0.90, 0.70, 0.62, 0.80], dtype=F64)       # MVA
CAP = torch.tensor([6.0, 5.0, 7.0, 6.0, 4.0, 6.5], dtype=F64)               # MVAr per p.u.
AGES = [0.0, 5.0, T_C - 1e-9, float(T_C), T_C + 1.0, 60.0, 1e3, 1e7, math.inf]
EXPECTED_PARAMS = {"unity": 0, "hold": 0, "hold_timeout": 1, "default1547": 0, "droop_shared": 3, "droop_local": 18,
                   "affine_local": 18, "affdz_local": 30, "switch_local": 36, "switch_setpoint": 48,
                   "setpoint_droop": 12, "aware": 54, "aware_sharp": 60, "aware_sharp_nodrift": 54, "aware_sharp_noanchor": 48, "aware_noage": 48, "aware_nodrift": 48,
                   "aware_nocommand": 30, "aware_noanchor": 42}
CAPPED = [n for n in P.ALL_METHODS if n != "default1547"]


def inputs(seed, B=64, S=S_REF, ages=None, wide_v=False):
    """Random local data (q0, v0, p0, age, v, p, qmax, S); rows with age = inf follow the caller's convention."""
    g = np.random.default_rng(seed)
    t = lambda a: torch.as_tensor(a, dtype=F64)  # noqa: E731
    p = S * t(g.uniform(0, 1, (B, 6)))
    p0 = S * t(g.uniform(0, 1, (B, 6)))
    qmax = torch.minimum(P.Q_RATED * S, torch.sqrt(torch.clamp(S ** 2 - p ** 2, min=0)))
    q0 = S * t(g.uniform(-P.Q_RATED, P.Q_RATED, (B, 6)))
    span = 0.25 if wide_v else 0.08
    v = 1 + t(g.uniform(-span, span, (B, 6)))
    v0 = 1 + t(g.uniform(-0.06, 0.06, (B, 6)))
    age = t(g.choice(AGES if ages is None else ages, size=(B, 6)))
    never = torch.isinf(age)
    q0 = torch.where(never, torch.zeros_like(q0), q0)
    v0 = torch.where(never, torch.ones_like(v0), v0)
    p0 = torch.where(never, torch.zeros_like(p0), p0)
    return q0, v0, p0, age, v, p, qmax, S


def randomise(pol, seed, scale=1.0):
    """Random parameters; ``scale`` > 1 pushes the raw values into the saturated range of every map."""
    pol.random_init(np.random.default_rng(seed))
    if scale != 1.0:
        with torch.no_grad():
            for prm in pol.parameters():
                prm.mul_(scale)
    return pol


def dtarget_dv(pol, args):
    q0, v0, p0, age, v, p, qmax, S = args
    v = v.clone().requires_grad_(True)
    out = pol.target(q0, v0, p0, age, v, p, qmax, S)
    if not out.requires_grad:                    # the method does not use the voltage (and has no parameters)
        return torch.zeros_like(v).detach()
    (g,) = torch.autograd.grad(out.sum(), v, allow_unused=True)
    return torch.zeros_like(v).detach() if g is None else g


# ----------------------------------------------------------------------------------------------- interface
def test_registry_lists():
    assert P.ALL_BASELINES == ["unity", "hold", "hold_timeout", "default1547", "droop_shared", "droop_local",
                               "affine_local", "affdz_local", "switch_local", "switch_setpoint", "setpoint_droop"]
    assert P.PROPOSED == ["aware", "aware_sharp"]
    assert len(P.ABLATIONS) == 6 and all(n.startswith("aware_") for n in P.ABLATIONS)
    assert P.ALL_METHODS == P.ALL_BASELINES + P.PROPOSED + P.ABLATIONS
    assert set(EXPECTED_PARAMS) == set(P.ALL_METHODS)
    with pytest.raises(KeyError):
        P.make("nope", S_REF, CAP)


@pytest.mark.parametrize("name", P.ALL_METHODS)
def test_shapes_dtypes_and_counts(name):
    pol = P.make(name, S_REF, CAP)
    assert isinstance(pol, P.Policy) and isinstance(pol, torch.nn.Module)
    assert pol.name == name
    assert pol.n_params() == EXPECTED_PARAMS[name]
    assert all(prm.dtype == F64 for prm in pol.parameters())
    args = inputs(1, B=17)
    for mode in (True, False):
        pol.train(mode)
        out = pol.target(*args)
        assert out.shape == (17, 6) and out.dtype == F64 and torch.isfinite(out).all()
        assert torch.equal(out, pol(*args))
    sb = pol.slope_bound(S_REF)
    assert sb.shape == (6,) and sb.dtype == F64 and (sb >= 0).all() and not sb.requires_grad
    assert set(pol.physical()) or pol.n_params() == 0


def test_scalar_cap_and_bad_arguments():
    pol = P.make("affine_local", S_REF, 5.0)
    assert torch.equal(pol.slope_cap, torch.full((6,), 5.0, dtype=F64))
    with pytest.raises(ValueError):
        P.make("aware", S_REF, -CAP)
    with pytest.raises(ValueError):
        P.make("aware", S_REF, CAP[:3])


@pytest.mark.parametrize("name", P.ALL_METHODS)
def test_local_only(name):
    """target_i uses the data of inverter i only: changing every input of inverter 2 leaves the others unchanged."""
    pol = randomise(P.make(name, S_REF, CAP), 3)
    a = list(inputs(4, B=32, ages=[0.0, 20.0, 300.0]))
    b = [x.clone() for x in a]
    for k, x in enumerate(b[:7]):
        x[:, 2] = x[:, 2] * 0.9 + (0.01 if k != 3 else 0.0)
    out_a, out_b = pol.target(*a), pol.target(*b)
    keep = [0, 1, 3, 4, 5]
    assert torch.equal(out_a[:, keep], out_b[:, keep])


# ----------------------------------------------------------------------------------------------- slope bound
@pytest.mark.parametrize("name", P.ALL_METHODS)
def test_slope_bound_is_a_true_bound(name):
    pol = P.make(name, S_REF, CAP)
    worst = torch.zeros(6, dtype=F64)
    for seed, scale in [(None, 1.0), (10, 1.0), (12, 4.0), (13, 25.0), (14, 300.0)]:
        if seed is None:
            pol.reset()
        else:
            randomise(pol, seed, scale)
        for s_mult in (1.0, 0.5, 1.5, 3.0):
            S = S_REF * s_mult
            bound = pol.slope_bound(S)
            assert torch.isfinite(bound).all()
            if name in CAPPED:
                assert (bound <= CAP * (1 + 1e-12)).all(), "the cap must hold by construction for every S"
            for mode in (True, False):
                pol.train(mode)
                for k, wide in enumerate((False, True)):
                    g = dtarget_dv(pol, inputs(100 + k, B=150, S=S, wide_v=wide))
                    assert torch.isfinite(g).all()
                    assert (g.abs() <= bound * (1 + 1e-9) + 1e-12).all(), (name, seed, scale, s_mult, mode)
                    if s_mult == 1.0 and scale == 1.0:
                        worst = torch.maximum(worst, (g.abs() / bound.clamp_min(1e-300)).amax(dim=0))
    if name in ("default1547", "droop_local", "affine_local", "affdz_local", "switch_local", "switch_setpoint",
                "setpoint_droop", "aware", "aware_nocommand"):
        assert (worst > 0.999).all(), "the reported bound should be attained somewhere (it is the true supremum)"


@pytest.mark.parametrize("name", [n for n in CAPPED if EXPECTED_PARAMS[n] and n != "hold_timeout"])
def test_gain_scales_with_rating_up_to_reference(name):
    pol = randomise(P.make(name, S_REF, CAP), 5)
    b1, b_half, b_big = pol.slope_bound(S_REF), pol.slope_bound(0.5 * S_REF), pol.slope_bound(2.0 * S_REF)
    assert torch.allclose(b_half, 0.5 * b1, rtol=1e-12)          # pure per-unit gain below the reference rating
    assert torch.allclose(b_big, b1, rtol=1e-12)                 # the MVAr slope stops growing above it
    assert (b1 > 0).all() and (b1 <= CAP).all()


def test_default_curve_values_and_true_slope():
    pol = P.make("default1547", S_REF, CAP)
    v = torch.tensor([0.80, 0.92, 0.95, 0.98, 1.0, 1.02, 1.05, 1.08, 1.20], dtype=F64)[:, None].expand(-1, 6)
    z, big = torch.zeros_like(v), torch.full_like(v, 99.0)
    out = pol.target(z + 0.1, z + 1, z, big, v, z, z + 1, S_REF)
    frac = torch.tensor([1, 1, 0.5, 0, 0, 0, -0.5, -1, -1], dtype=F64)[:, None]
    assert torch.allclose(out, frac * P.Q_RATED * S_REF, atol=1e-12)
    assert torch.allclose(pol.slope_bound(S_REF), P.Q_RATED * S_REF / 0.06, rtol=1e-12)
    low_cap = P.make("default1547", S_REF, 0.5 * pol.slope_bound(S_REF))
    assert torch.allclose(low_cap.slope_bound(S_REF), pol.slope_bound(S_REF)), "true slope, even above the cap"
    assert low_cap.exceeds_cap(S_REF).all() and not P.make("default1547", S_REF, 1e3).exceeds_cap(S_REF).any()


@pytest.mark.parametrize("name", ["droop_shared", "droop_local"])
def test_droop_curve_shape(name):
    pol = randomise(P.make(name, S_REF, CAP), 21)
    ph = pol.physical()
    c, d, k = ph["centre"], ph["dead_band"], ph["slope_pu"]
    assert torch.allclose(ph["width_pu"] * k, torch.full_like(k, P.Q_RATED))        # width = Q_RATED / slope
    z = torch.zeros(1, 6, dtype=F64)
    call = lambda v: pol.target(z, z + 1, z, z + 99.0, v, z, z + 1, S_REF)          # noqa: E731
    assert torch.equal(call(c + 0.999 * d + z), z) and torch.equal(call(c - 0.999 * d + z), z)   # exact dead band
    assert torch.allclose(call(c + d + 0.5 * P.Q_RATED / k + z), -0.5 * P.Q_RATED * S_REF + z, rtol=1e-9)
    assert torch.allclose(call(z + 3.0), -P.Q_RATED * S_REF + z) and torch.allclose(call(z - 1.0), P.Q_RATED * S_REF + z)
    assert torch.allclose(pol.slope_bound(S_REF), S_REF * k)
    if name == "droop_shared":
        k_pu = pol.slope_bound(S_REF) / S_REF
        assert pol.n_params() == 3 and torch.allclose(k_pu, k_pu[0].expand(6), rtol=1e-13)    # one curve for all
        assert (pol.slope_bound(S_REF) <= CAP).all()


def test_dead_band_function():
    x = torch.tensor([-0.3, -0.1, -0.05, 0.0, 0.05, 0.1, 0.3], dtype=F64)
    assert torch.allclose(P.dz(x, 0.1), torch.tensor([-0.2, 0, 0, 0, 0, 0, 0.2], dtype=F64), atol=1e-15)
    assert torch.equal(P.dz(x, 0.0), x)
    d = torch.tensor(0.1, dtype=F64, requires_grad=True)
    (g,) = torch.autograd.grad(P.dz(x, d).sum(), d)
    assert g.item() == 0.0                       # -1 from the right branch, +1 from the left, zero inside
    (g,) = torch.autograd.grad(P.dz(x[4:], d).sum(), d)
    assert g.item() == -1.0


@pytest.mark.parametrize("name", ["droop_shared", "droop_local", "aware", "aware_nocommand"])
def test_default_initialisation_is_not_stuck_in_the_dead_band(name):
    """With the default initialisation every parameter of the voltage rule gets a non-zero gradient on ordinary
    data (voltages spread over +-0.08 p.u.), so the zero-gradient region of the dead band does not trap training."""
    pol = P.make(name, S_REF, CAP)
    out = pol.target(*inputs(7, B=256, ages=[30.0, 600.0, math.inf]))
    out.pow(2).sum().backward()
    for key, prm in pol.named_parameters():
        assert prm.grad is not None and torch.isfinite(prm.grad).all(), key
        assert (prm.grad != 0).all(), key
    dead = pol.physical()["dead_band"]
    assert (dead > 0).all() and (dead <= 0.005 + 1e-15).all()


# ----------------------------------------------------------------------------------------------- reductions
def test_aware_reduces_exactly_to_hold():
    pol = P.make("aware", S_REF, CAP, no_age=True, no_drift=True, no_anchor=True)
    args = inputs(30, B=200)
    assert pol.n_params() == 0
    assert torch.equal(pol.target(*args), P.make("hold", S_REF, CAP).target(*args))
    assert torch.equal(pol.target(*args), args[0])
    assert torch.equal(pol.slope_bound(S_REF), torch.zeros(6, dtype=F64))


def test_aware_reduces_exactly_to_setpoint_droop():
    aw = randomise(P.make("aware", S_REF, CAP, no_age=True, no_drift=True), 31)
    sp = P.make("setpoint_droop", S_REF, CAP)
    assert aw.n_params() == sp.n_params() == 12
    sp.load_state_dict(aw.state_dict())
    args = inputs(32, B=200)
    q0, v0, p0, age, v, p, qmax, S = args
    ph = sp.physical()
    direct = q0 + S * (ph["c1"] * (p - p0) / S - ph["k1"] * (v - v0))
    assert torch.equal(aw.target(*args), sp.target(*args))
    assert torch.allclose(sp.target(*args), direct, rtol=1e-13, atol=1e-15)
    assert torch.equal(sp.slope_bound(S_REF), S_REF * ph["k1"])
    # the full rule tends to the same limit when both trust scales grow without bound
    full = P.make("aware", S_REF, CAP)
    with torch.no_grad():
        full.raw_c1.copy_(aw.raw_c1), full.raw_k1.copy_(aw.raw_k1)
        full.log_T.fill_(1e15), full.raw_P.fill_(1e15)
    finite = [x[torch.isfinite(age).all(dim=1)] for x in args[:7]] + [S]
    assert torch.allclose(full.target(*finite), sp.target(*finite), rtol=1e-8, atol=1e-8)


def test_aware_without_command_is_the_affine_rule():
    aw = randomise(P.make("aware_nocommand", S_REF, CAP), 33)
    af = P.make("affine_local", S_REF, CAP)
    with torch.no_grad():
        aw.raw_d.zero_(), aw.raw_vc.zero_()                     # no dead band, centre 1
        af.raw_a.copy_(aw.raw_a), af.raw_c.copy_(aw.raw_c2), af.raw_k.copy_(aw.raw_k2)
    args = inputs(34, B=300, ages=[float(T_C), 16.0, 500.0, 1e7, math.inf])
    assert torch.allclose(aw.target(*args), af.target(*args), rtol=1e-13, atol=1e-15)
    assert torch.equal(aw.slope_bound(S_REF), af.slope_bound(S_REF))
    # the full rule equals the same thing when the command was never received (w = 0 exactly)
    full = randomise(P.make("aware", S_REF, CAP), 35)
    with torch.no_grad():
        for key in ("raw_a", "raw_c2", "raw_k2", "raw_vc", "raw_d"):
            getattr(full, key).copy_(getattr(aw, key))
    never = inputs(36, B=50, ages=[math.inf])
    assert torch.equal(full.target(*never), aw.target(*never))


def test_aware_blend_formula_and_ablation_flags():
    aw = randomise(P.make("aware", S_REF, CAP), 40)
    args = inputs(41, B=300)
    q0, v0, p0, age, v, p, qmax, S = args
    ph = aw.physical()
    anchor = q0 + S * (ph["c1"] * (p - p0) / S - ph["k1"] * (v - v0))
    rule = S * (ph["a"] + ph["c2"] * p / S - ph["k2"] * P.dz(v - ph["vc"], ph["dead_band"]))
    w = torch.exp(-age / ph["T_min"] - (p - p0).abs() / S / ph["P_pu"])
    assert torch.allclose(aw.target(*args), w * anchor + (1 - w) * rule, rtol=1e-12, atol=1e-14)
    assert (w[torch.isinf(age)] == 0).all() and (ph["T_min"] > 0).all() and (ph["P_pu"] > 0).all()
    assert torch.equal(aw.slope_bound(S_REF), S_REF * torch.maximum(ph["k1"], ph["k2"]))

    def variant(name):
        pol = P.make(name, S_REF, CAP)
        with torch.no_grad():
            for key, prm in pol.named_parameters():
                prm.copy_(getattr(aw, key))
        return pol.target(*args)

    w_age, w_drift = torch.exp(-age / ph["T_min"]), torch.exp(-(p - p0).abs() / S / ph["P_pu"])
    assert torch.allclose(variant("aware_noage"), w_drift * anchor + (1 - w_drift) * rule, rtol=1e-12, atol=1e-14)
    assert torch.allclose(variant("aware_nodrift"), w_age * anchor + (1 - w_age) * rule, rtol=1e-12, atol=1e-14)
    assert torch.allclose(variant("aware_nocommand"), rule, rtol=1e-12, atol=1e-14)
    assert torch.allclose(variant("aware_noanchor"), w * q0 + (1 - w) * rule, rtol=1e-12, atol=1e-14)


# ----------------------------------------------------------------------------------------------- age handling
@pytest.mark.parametrize("name", P.ALL_METHODS)
@pytest.mark.parametrize("mode", [True, False])
def test_infinite_and_extreme_ages_give_finite_values_and_gradients(name, mode):
    pol = randomise(P.make(name, S_REF, CAP), 50).train(mode)
    args = inputs(51, B=120, ages=[0.0, 1e-12, 1e7, 1e300, math.inf])
    out = pol.target(*args)
    assert torch.isfinite(out).all()
    if out.requires_grad:                             # hold_timeout in eval mode is a hard switch: no gradient
        out.pow(2).sum().backward()
        for key, prm in pol.named_parameters():
            if name in ("switch_local", "switch_setpoint") and not mode and key == "log_tau":
                assert prm.grad is None               # hard switch in eval mode: the timeout has no gradient
                continue
            assert prm.grad is not None and torch.isfinite(prm.grad).all(), key
    else:
        assert pol.n_params() == 0 or (name == "hold_timeout" and not mode)
    assert torch.isfinite(dtarget_dv(pol, args)).all()


def test_hold_and_unity_with_no_command_ever():
    args = inputs(52, B=40, ages=[math.inf])
    assert (args[0] == 0).all()
    for name in ("hold", "unity", "hold_timeout"):
        assert torch.equal(P.make(name, S_REF, CAP).eval().target(*args), torch.zeros(40, 6, dtype=F64))


@pytest.mark.parametrize("name", ["unity", "default1547", "droop_shared", "droop_local", "affine_local"])
@pytest.mark.parametrize("mode", [True, False])
def test_hard_switch_at_the_command_period(name, mode):
    pol = randomise(P.make(name, S_REF, CAP), 60).train(mode)
    q0, v0, p0, _, v, p, qmax, S = inputs(61, B=80, wide_v=True)
    q0 = q0 + 0.123                                   # make q0 differ from any rule output
    at = lambda a: pol.target(q0, v0, p0, torch.full_like(v, a), v, p, qmax, S)   # noqa: E731
    for a in (0.0, 7.0, T_C - 1e-9):
        assert torch.equal(at(a), q0)
    after = at(float(T_C))
    assert not torch.isclose(after, q0).any()
    for a in (T_C + 1e-9, 1e4, math.inf):
        assert torch.equal(at(a), after)              # the rule does not depend on the age once it is stale
    if name == "unity":
        assert torch.equal(after, torch.zeros_like(q0))


def test_hold_timeout_hard_in_eval_soft_in_train():
    pol = P.make("hold_timeout", S_REF, CAP)
    tau = pol.timeout().item()
    assert tau == pytest.approx(60.0, rel=1e-12)
    q0, v0, p0, _, v, p, qmax, S = inputs(70, B=30)
    at = lambda a: pol.target(q0, v0, p0, torch.full_like(v, a), v, p, qmax, S)   # noqa: E731
    pol.eval()
    assert torch.equal(at(0.0), q0) and torch.equal(at(tau - 1e-6), q0)
    assert torch.equal(at(tau), torch.zeros_like(q0)) and torch.equal(at(math.inf), torch.zeros_like(q0))
    assert not at(tau - 1.0).requires_grad                                      # the hard switch has no gradient
    pol.train()
    assert torch.allclose(at(tau), 0.5 * q0)                                    # surrogate is centred on the timeout
    assert torch.allclose(at(0.0), q0) and torch.equal(at(math.inf), torch.zeros_like(q0))
    assert torch.allclose(at(tau / 3), q0, rtol=2e-3) and torch.allclose(at(tau * 3), 0 * q0, atol=2e-3)
    (g,) = torch.autograd.grad(at(0.8 * tau).pow(2).sum(), pol.log_tau)
    assert torch.isfinite(g).all() and g.abs().sum() > 0
    # train(mode) switches back and forth
    assert torch.equal(pol.train(False).target(q0, v0, p0, torch.full_like(v, tau + 1), v, p, qmax, S), 0 * q0)
    # positive for any raw value; per-inverter variant
    with torch.no_grad():
        pol.log_tau.fill_(-1e6)
    assert pol.timeout().item() > 0
    assert P.make("hold_timeout", S_REF, CAP, per_inverter=True).n_params() == 6


def test_switch_setpoint_is_its_two_parts_around_the_timeout():
    pol = randomise(P.make("switch_setpoint", S_REF, CAP), 75).eval()
    q0, v0, p0, _, v, p, qmax, S = inputs(76, B=50)
    with torch.no_grad():
        pol.log_tau.fill_(np.log(90.0 / P.T_SCALE))
    young = P.make("setpoint_droop", S_REF, CAP)
    young.load_state_dict(pol.young.state_dict())
    old = P.make("affdz_local", S_REF, CAP)
    old.load_state_dict(pol.old.state_dict())
    at = lambda f, a: f.target(q0, v0, p0, torch.full_like(v, a), v, p, qmax, S)   # noqa: E731
    for a in (0.0, 14.0, 89.0):
        assert torch.equal(at(pol, a), at(young, a))
    for a in (91.0, 1e4, math.inf):
        assert torch.equal(at(pol, a), at(old, a))
    # no correction of the held command: switch_local with the same rule and timeout
    sw = P.make("switch_local", S_REF, CAP)
    sw.load_state_dict({**pol.old.state_dict(), "log_tau": pol.log_tau.detach()})
    with torch.no_grad():
        pol.young.raw_c1.fill_(0.0), pol.young.raw_k1.fill_(-1e4)
    for mode in (True, False):
        pol.train(mode), sw.train(mode)
        for a in (5.0, 60.0, 90.0, 200.0, math.inf):
            assert torch.allclose(at(pol, a), at(sw, a), atol=1e-14)


def test_time_constants_positive_for_extreme_raw_values():
    aw = P.make("aware", S_REF, CAP)
    for val in (-1e9, -50.0, 0.0, 50.0, 1e9):
        with torch.no_grad():
            aw.log_T.fill_(val), aw.raw_P.fill_(val)
        assert (aw.trust_time() > 0).all() and (aw.drift_scale() > 0).all()
        out = aw.target(*inputs(80, B=40))
        assert torch.isfinite(out).all()


# ----------------------------------------------------------------------------------------------- initialisation
@pytest.mark.parametrize("name", [n for n in P.ALL_METHODS if EXPECTED_PARAMS[n]])
def test_initialisation_is_deterministic(name):
    a, b = P.make(name, S_REF, CAP), P.make(name, S_REF, CAP)
    default = {k: v.clone() for k, v in a.state_dict().items()}
    assert all(torch.equal(v, b.state_dict()[k]) for k, v in default.items())
    a.random_init(np.random.default_rng(5)), b.random_init(np.random.default_rng(5))
    assert all(torch.equal(v, b.state_dict()[k]) for k, v in a.state_dict().items())
    assert any(not torch.equal(v, default[k]) for k, v in a.state_dict().items())
    b.random_init(np.random.default_rng(6))
    assert any(not torch.equal(v, b.state_dict()[k]) for k, v in a.state_dict().items())
    assert all(torch.isfinite(prm).all() for prm in a.parameters())
    a.reset()
    assert all(torch.equal(v, default[k]) for k, v in a.state_dict().items())


def test_default_gain_is_k_init_or_half_the_cap():
    pol = P.make("affine_local", S_REF, CAP)
    k = pol.physical()["k"]
    assert torch.allclose(k, torch.minimum(torch.full_like(k, P.K_INIT), 0.5 * CAP / S_REF))
    zero = P.make("aware", S_REF, torch.zeros(6, dtype=F64))             # a zero cap is legal and gives zero gain
    assert torch.equal(zero.slope_bound(S_REF), torch.zeros(6, dtype=F64))
    assert torch.isfinite(zero.target(*inputs(90))).all()


def test_a_timeout_can_be_fitted_from_one_hour_to_never():
    """A linear time scale moved a time-out by about 18 h in 600 Adam steps: `hold_timeout` ended worse than `hold`."""
    pol = P.make("hold_timeout", S_REF, CAP).train()
    opt = torch.optim.Adam(pol.parameters(), lr=0.03)
    q0, one = torch.ones(1, 6, dtype=torch.float64), torch.ones(1, 6, dtype=torch.float64)
    age = 9000.0 * one                                                             # the oldest finite age of a week
    for _ in range(600):
        opt.zero_grad()
        # the best answer is to hold for ever
        young = pol.target(q0, one, one, age * 10 ** (-3 * torch.rand(1, 6, dtype=torch.float64)), one, one, one, S_REF)
        (1.0 - young).square().mean().backward()
        opt.step()
    assert pol.timeout().item() > 9000.0


def test_old_parameter_files_are_not_read_as_logarithms():
    pol = P.make("switch_local", S_REF, CAP)
    old = {("raw_tau" if k == "log_tau" else k): v for k, v in pol.state_dict().items()}
    with pytest.raises(RuntimeError, match="log_tau"):
        pol.load_state_dict(old)


def test_sharp_trust_contains_the_exponential_rule_and_the_switch():
    sharp, aw, sw = (randomise(P.make(n, S_REF, CAP), 77).eval() for n in ("aware_sharp", "aware", "switch_setpoint"))
    args = inputs(78, ages=[0.0, 5.0, 20.0, 80.0, 100.0, 600.0, 9000.0, math.inf])
    with torch.no_grad():
        for k, v in aw.state_dict().items():
            sharp.state_dict()[k].copy_(v)
        sharp.log_n.fill_(0.0)
        assert torch.allclose(sharp.target(*args), aw.target(*args), rtol=1e-12, atol=1e-14)        # n = 1
        for part in (sw.young, sw.old):
            for k, v in part.state_dict().items():
                sharp.state_dict()[k].copy_(v)
        sharp.raw_P.fill_(1e15), sharp.log_n.fill_(4.0), sharp.log_T.fill_(np.log(90.0 / P.T_SCALE))
        sw.log_tau.fill_(np.log(90.0 / P.T_SCALE))
        d = (sharp.target(*args) - sw.target(*args)).abs()
    assert d.max() < 0.01 * S_REF.max()                                                              # large n: a switch
    assert d[(args[3] <= 20.0) | (args[3] >= 600.0)].max() < 1e-9


def test_sharp_trust_has_finite_gradients_at_every_age():
    pol = randomise(P.make("aware_sharp", S_REF, CAP), 79, scale=3.0).train()
    pol.target(*inputs(80)).square().sum().backward()
    assert all(torch.isfinite(p.grad).all() for p in pol.parameters())
