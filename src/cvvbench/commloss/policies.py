"""Local fallback policies of docs/COMMLOSS_DESIGN.md section 7.

Every method (ours and every baseline) is one function per inverter, evaluated every minute from local data only:

    target_i = f_i(q0_i, v0_i, p0_i, age_i, v_i, p_i, qmax_i)        [MVAr, before clipping to +-qmax_i]

Conventions
-----------
* All inputs are (B, 6) float64 tensors except the ratings ``S`` (6,).  Inside, ``q`` and ``p`` are divided by the
  rating ``S``; the returned target is in MVAr.
* ``age`` is in minutes and may be ``inf`` ("never received a command"; the caller then passes q0 = 0, v0 = 1,
  p0 = 0).  Every method returns finite values and finite gradients for ``age = inf``.
* "Hold inside the period; after a missed command ..." switches at ``age >= T_C`` with a hard switch, in training and
  in evaluation.

Slope bound (the contract with the certificate, design section 9)
----------------------------------------------------------------
A policy is built with a reference rating ``S_ref`` (6,) and a cap ``slope_cap`` (6,) in MVAr per p.u. voltage.
Every voltage gain is parametrised as

    k_i(S) = slope_cap_i / max(S_i, S_ref_i) * sigmoid(raw_i)          [p.u. of rating per p.u. voltage]

so the slope of the returned MVAr target with respect to the local voltage is

    S_i * k_i(S) = slope_cap_i * sigmoid(raw_i) * min(S_i / S_ref_i, 1)  <=  slope_cap_i

for every parameter value, every input, every age and every rating ``S``.  For ``S <= S_ref`` the gain is a pure
per-unit gain (the MVAr slope scales with the rating); above ``S_ref`` the MVAr slope stops growing, so the cap
cannot be broken by a larger PV scale.  ``slope_bound(S)`` returns the exact supremum of |d target_i / d v_i|.
The only method that ignores the cap is the fixed ``default1547`` curve; it reports its true slope.

Dead bands use the exact piecewise-linear function ``dz(x; d) = sign(x) * max(|x| - d, 0)`` in training and in
evaluation.  The gradient inside a dead band is zero; to avoid a stuck start the dead band is initialised narrow
(0.005 p.u. for the droop curves, 0.002 p.u. for ``aware``) and the half-width is ``D_SCALE * |raw|`` so that an exact
zero is reachable and the parameter is never trapped behind a saturating map.

Only ``hold_timeout`` behaves differently in training: its hard timeout has no gradient, so ``train()`` mode uses a
steep sigmoid in log-age and ``eval()`` mode uses the hard switch.
"""
from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn.functional as F
from torch import Tensor, nn

import cvvbench.commloss as _pkg  # constants are owned by cvvbench.commloss.__init__ (written in parallel)

T_C = getattr(_pkg, "T_C", 15)          # minutes; the literal is the fall-back of the design file
CONSTANTS_FROM_PACKAGE = hasattr(_pkg, "T_C")

DTYPE = torch.float64
N_DER = 6

Q_RATED = 0.44        # reactive capability in p.u. of the rating (design section 2; IEEE 1547-2018 category B)
A_SCALE = 0.2         # offset: a = A_SCALE * raw            [p.u. of rating]
C_SCALE = 1.0         # active-power gain: c = C_SCALE * raw [p.u. q per p.u. p]
VC_SCALE = 0.02       # curve centre: vc = 1 + VC_SCALE * raw [p.u. voltage]
D_SCALE = 0.01        # dead-band half-width: d = D_SCALE * |raw| [p.u. voltage]
T_SCALE = 60.0        # time constants and timeouts: T = T_SCALE * exp(log) [min]; the logarithm lets a fit reach any
                      # time from minutes to 'never' (a linear scale could move it by about 18 h in 600 steps only)
P_SCALE = 0.25        # drift scale: P = P_MIN + P_SCALE * softplus(raw) [p.u. of rating]
P_MIN = 1e-4
K_INIT = 3.0          # initial voltage gain [p.u. of rating per p.u. voltage], limited to half the cap
SOFTPLUS_ONE = math.log(math.e - 1.0)   # softplus(SOFTPLUS_ONE) = 1


# ----------------------------------------------------------------------------------------------- helpers
def dz(x: Tensor, d) -> Tensor:
    """Exact dead band: 0 for |x| <= d, slope 1 outside (d >= 0)."""
    return F.relu(x - d) - F.relu(-x - d)


def _softplus_inv(y: float) -> float:
    return math.log(math.expm1(y))


def _time(log_t: Tensor) -> Tensor:
    """Minutes from the fitted logarithm; the clamp (far outside any age that occurs) keeps the value finite and > 0."""
    return T_SCALE * torch.exp(torch.clamp(log_t, -10.0, 40.0))


def _logit(x: Tensor) -> Tensor:
    return torch.log(x) - torch.log1p(-x)


class Policy(nn.Module):
    """Base class.  Sub-classes implement ``target`` and ``slope_bound`` and may own parameters."""

    name: str = "policy"

    def __init__(self, S: Tensor, slope_cap: Tensor):
        super().__init__()
        S = torch.as_tensor(S, dtype=DTYPE).reshape(-1)
        cap = torch.as_tensor(slope_cap, dtype=DTYPE).reshape(-1)
        if cap.numel() == 1:
            cap = cap.expand_as(S)
        if S.shape != cap.shape:
            raise ValueError(f"S {tuple(S.shape)} and slope_cap {tuple(cap.shape)} must match")
        if not (torch.isfinite(S).all() and (S > 0).all()):
            raise ValueError("ratings S must be finite and positive")
        if not (torch.isfinite(cap).all() and (cap >= 0).all()):
            raise ValueError("slope_cap must be finite and non-negative")
        self.register_buffer("S_ref", S.clone())
        self.register_buffer("slope_cap", cap.clone())
        self.n = S.numel()

    # -- contract ---------------------------------------------------------------------------------
    def target(self, q0, v0, p0, age, v, p, qmax, S) -> Tensor:  # pragma: no cover - abstract
        raise NotImplementedError

    def slope_bound(self, S: Tensor) -> Tensor:  # pragma: no cover - abstract
        raise NotImplementedError

    def n_params(self) -> int:
        return sum(int(p.numel()) for p in self.parameters() if p.requires_grad)

    def forward(self, q0, v0, p0, age, v, p, qmax, S) -> Tensor:
        return self.target(q0, v0, p0, age, v, p, qmax, S)

    # -- initialisation ---------------------------------------------------------------------------
    def reset(self) -> "Policy":
        """Default (deterministic) initialisation."""
        self._init(None)
        return self

    def random_init(self, gen: np.random.Generator) -> "Policy":
        """Random initialisation for restarts; fully determined by ``gen`` (a ``numpy.random.Generator``)."""
        self._init(gen)
        return self

    def _init(self, gen) -> None:  # parameter-free methods: nothing to do
        return None

    def physical(self) -> dict:
        """Physical parameter values (detached), for reports."""
        return {}

    # -- helpers ----------------------------------------------------------------------------------
    def _gain(self, raw: Tensor, S: Tensor) -> Tensor:
        """Per-inverter voltage gain in p.u. of rating per p.u. voltage; S * gain <= slope_cap by construction."""
        return self.slope_cap / torch.maximum(S, self.S_ref) * torch.sigmoid(raw)

    def _gain_shared(self, raw: Tensor, S: Tensor) -> Tensor:
        """One gain for all inverters: the tightest per-unit cap times a sigmoid."""
        return (self.slope_cap / torch.maximum(S, self.S_ref)).min() * torch.sigmoid(raw)

    def _raw_gain_init(self, gen, shared: bool = False) -> Tensor:
        """raw such that the gain is min(K_INIT, half the cap) (default) or log-normally scattered around it."""
        kcap = self.slope_cap / self.S_ref
        if shared:
            kcap = kcap.min().reshape(1)
        frac = torch.clamp(K_INIT / kcap.clamp_min(1e-12), max=0.5)
        raw = _logit(frac)
        if gen is not None:
            raw = raw + torch.as_tensor(gen.normal(0.0, 1.0, size=tuple(raw.shape)), dtype=DTYPE).to(raw.device)
        return raw

    def _set(self, param: nn.Parameter, value) -> None:
        with torch.no_grad():
            param.copy_(torch.as_tensor(value, dtype=param.dtype).to(param.device).expand_as(param))

    def _new(self, m: int) -> nn.Parameter:
        return nn.Parameter(torch.zeros(m, dtype=DTYPE))


def _fresh(age: Tensor) -> Tensor:
    """True while the last command is still inside its period (hard switch at age >= T_C; inf is not fresh)."""
    return age < T_C


# ----------------------------------------------------------------------------------------------- parameter-free
class Unity(Policy):
    """Hold inside the period; 0 once a command is missed (fallback of the field deployment in arXiv 2305.06702)."""
    name = "unity"

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        return torch.where(_fresh(age), q0, torch.zeros_like(q0))

    def slope_bound(self, S):
        return torch.zeros_like(torch.as_tensor(S, dtype=DTYPE))


class Hold(Policy):
    """q0 for any age (q0 = 0 when no command was ever received)."""
    name = "hold"

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        return q0 + torch.zeros_like(v)

    def slope_bound(self, S):
        return torch.zeros_like(torch.as_tensor(S, dtype=DTYPE))


class Default1547(Policy):
    """Hold inside the period; then the fixed default Volt/VAR curve with corners 0.92 / 0.98 / 1.02 / 1.08 p.u.

    Curve: q = -Q_RATED * S * clamp(dz(v - 1; 0.02) / 0.06, -1, 1), i.e. saturation at 44 % of the rating as in the
    standard (the loop then clips to the present qmax).  Slope = Q_RATED * S / 0.06 MVAr per p.u.; it is fixed and
    does not use ``slope_cap``.
    """
    name = "default1547"
    V1, V2, V3, V4 = 0.92, 0.98, 1.02, 1.08

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        d = 0.5 * (self.V3 - self.V2)
        width = self.V4 - self.V3
        centre = 0.5 * (self.V2 + self.V3)
        curve = -Q_RATED * torch.clamp(dz(v - centre, d) / width, -1.0, 1.0)
        return torch.where(_fresh(age), q0, S * curve)

    def slope_bound(self, S):
        return Q_RATED / (self.V4 - self.V3) * torch.as_tensor(S, dtype=DTYPE)

    def exceeds_cap(self, S) -> Tensor:
        """(6,) bool: where the fixed slope is above the certificate cap (reported, not enforced)."""
        return self.slope_bound(S) > self.slope_cap


# ----------------------------------------------------------------------------------------------- tuned baselines
class HoldTimeout(Policy):
    """q0 until a tuned timeout tau, then 0.  tau = T_SCALE * exp(log_tau) > 0 (minutes).

    eval(): hard switch, q0 * [age < tau].
    train(): differentiable surrogate, q0 * sigmoid(sharpness * (log tau - log age)), i.e. a steep sigmoid in
    log-age so that the transition width is proportional to the timeout (ages span minutes to days).
    """
    name = "hold_timeout"

    def __init__(self, S, slope_cap, per_inverter: bool = False, sharpness: float = 6.0):
        super().__init__(S, slope_cap)
        self.per_inverter = bool(per_inverter)
        self.sharpness = float(sharpness)
        self.log_tau = self._new(self.n if per_inverter else 1)
        self.reset()

    def timeout(self) -> Tensor:
        return _time(self.log_tau)

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        tau = self.timeout()
        if self.training:
            a = torch.clamp(age, min=1e-6, max=1e12)
            w = torch.sigmoid(self.sharpness * (torch.log(tau) - torch.log(a)))
            w = torch.where(torch.isfinite(age), w, torch.zeros_like(w))          # never received: exactly 0
        else:
            w = (age < tau).to(q0.dtype)
        return w * q0

    def slope_bound(self, S):
        return torch.zeros_like(torch.as_tensor(S, dtype=DTYPE))

    def _init(self, gen):
        if gen is None:
            tau = np.full(self.log_tau.numel(), 60.0)                         # one hour
        else:
            tau = np.exp(gen.uniform(math.log(T_C), math.log(1440.0), size=self.log_tau.numel()))
        self._set(self.log_tau, [math.log(t / T_SCALE) for t in tau])

    def physical(self):
        return {"timeout_min": self.timeout().detach().clone()}


class Droop(Policy):
    """Hold inside the period; then a tuned Volt/VAR curve (dead band d, slope width, centre c).

        q_i = -S_i * clamp(k * dz(v_i - c; d), -Q_RATED, Q_RATED)

    The curve is parametrised by its slope ``k`` (p.u. of rating per p.u. voltage), not by its width, so that the cap
    holds by construction:  k = slope_cap / max(S, S_ref) * sigmoid(raw_k)  (for the shared curve the smallest such
    ratio over the inverters).  The slope width of the curve is ``Q_RATED / k``; slope bound = S * k MVAr per p.u.
    """

    def __init__(self, S, slope_cap, shared: bool):
        super().__init__(S, slope_cap)
        self.shared = bool(shared)
        m = 1 if shared else self.n
        self.raw_k = self._new(m)
        self.raw_c = self._new(m)
        self.raw_d = self._new(m)
        self.reset()

    def _k(self, S):
        return self._gain_shared(self.raw_k, S) if self.shared else self._gain(self.raw_k, S)

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        k = self._k(S)
        c = 1.0 + VC_SCALE * self.raw_c
        d = D_SCALE * self.raw_d.abs()
        curve = -torch.clamp(k * dz(v - c, d), -Q_RATED, Q_RATED)
        return torch.where(_fresh(age), q0, S * curve)

    def slope_bound(self, S):
        S = torch.as_tensor(S, dtype=DTYPE)
        return (S * self._k(S)).detach() + torch.zeros_like(S)

    def _init(self, gen):
        m = self.raw_k.numel()
        self._set(self.raw_k, self._raw_gain_init(gen, shared=self.shared))
        if gen is None:
            self._set(self.raw_c, 0.0)
            self._set(self.raw_d, 0.5)                                        # d = 0.005 p.u.
        else:
            self._set(self.raw_c, gen.normal(0.0, 0.5, size=m))              # centre 1 +- 0.01
            self._set(self.raw_d, gen.uniform(0.05, 2.0, size=m))            # d in (0, 0.02]

    def physical(self):
        k = self._k(self.S_ref).detach()
        return {"slope_pu": k + torch.zeros_like(self.raw_k), "width_pu": Q_RATED / k.clamp_min(1e-300)
                + torch.zeros_like(self.raw_k), "centre": (1.0 + VC_SCALE * self.raw_c).detach().clone(),
                "dead_band": (D_SCALE * self.raw_d.abs()).detach().clone()}


class DroopShared(Droop):
    name = "droop_shared"

    def __init__(self, S, slope_cap):
        super().__init__(S, slope_cap, shared=True)


class DroopLocal(Droop):
    name = "droop_local"

    def __init__(self, S, slope_cap):
        super().__init__(S, slope_cap, shared=False)


class AffineLocal(Policy):
    """Hold inside the period; then  S_i * (a_i + c_i p_i/S_i - k_i (v_i - 1))  per inverter.

    k_i = slope_cap_i / max(S_i, S_ref_i) * sigmoid(raw_k_i); slope bound = S_i * k_i.
    """
    name = "affine_local"

    def __init__(self, S, slope_cap):
        super().__init__(S, slope_cap)
        self.raw_a = self._new(self.n)
        self.raw_c = self._new(self.n)
        self.raw_k = self._new(self.n)
        self.reset()

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        rule = A_SCALE * self.raw_a + C_SCALE * self.raw_c * (p / S) - self._gain(self.raw_k, S) * (v - 1.0)
        return torch.where(_fresh(age), q0, S * rule)

    def slope_bound(self, S):
        S = torch.as_tensor(S, dtype=DTYPE)
        return (S * self._gain(self.raw_k, S)).detach()

    def _init(self, gen):
        self._set(self.raw_k, self._raw_gain_init(gen))
        if gen is None:
            self._set(self.raw_a, 0.0)
            self._set(self.raw_c, 0.0)
        else:
            self._set(self.raw_a, gen.normal(0.0, 0.5, size=self.n))
            self._set(self.raw_c, gen.normal(0.0, 0.5, size=self.n))

    def physical(self):
        return {"a": (A_SCALE * self.raw_a).detach().clone(), "c": (C_SCALE * self.raw_c).detach().clone(),
                "k": self._gain(self.raw_k, self.S_ref).detach()}


# ----------------------------------------------------------------------------------------------- proposed family
class Aware(Policy):
    """Age-aware blend (proposed), with its ablations as constructor flags.

        anchor_i = q0_i + S_i * (c1_i (p_i - p0_i)/S_i - k1_i (v_i - v0_i))
        rule_i   = S_i * (a_i + c2_i p_i/S_i - k2_i * dz(v_i - vc_i; d_i))
        w_i      = exp(-age_i / T_i - |p_i - p0_i| / (S_i P_i))          (w_i = 0 exactly when age_i = inf)
        target_i = w_i * anchor_i + (1 - w_i) * rule_i

    Flags
    -----
    no_age      T = inf: the age is not used at all (also not ``age = inf``), w = exp(-|dp| / P).
    no_drift    P = inf: w = exp(-age / T).
    no_command  w = 0: the rule alone, for every age (c1, k1, T, P do not exist).
    no_anchor   c1 = k1 = 0: anchor = q0.
    sharp       w = exp(-(age / T)^n - |dp| / P) with one fitted exponent n_i per inverter (60 parameters; the survival
                function of a Weibull law). n = 1 is the rule above; a large n is a switch at age T, so with P = inf the
                rule contains ``switch_setpoint`` as a limit. Policy ``aware_sharp``, added 2027-01-01.

    Exact reductions: ``no_age + no_drift`` is ``setpoint_droop`` (12 parameters); ``no_age + no_drift + no_anchor``
    is ``hold`` (no parameters); ``no_command`` with d = 0 and vc = 1 is the rule of ``affine_local`` (which, unlike
    this ablation, holds q0 while age < T_C).

    Slope bound: w does not depend on v and lies in [0, 1], so |d target_i / d v_i| = w k1 + (1 - w) k2 [outside the
    dead band] <= S_i * max(k1_i, k2_i), attained at w = 1 (fresh, no drift) or w = 0 (age = inf).  Terms that a flag
    removes are dropped from the maximum.  Both gains use the capped sigmoid parametrisation.
    """
    name = "aware"

    def __init__(self, S, slope_cap, no_age: bool = False, no_drift: bool = False, no_command: bool = False,
                 no_anchor: bool = False, sharp: bool = False, name: str | None = None):
        super().__init__(S, slope_cap)
        if sharp and (no_age or no_command):
            raise ValueError("sharp needs the age term")
        self.sharp = bool(sharp)
        self.no_age, self.no_drift = bool(no_age), bool(no_drift)
        self.no_command, self.no_anchor = bool(no_command), bool(no_anchor)
        if name is not None:
            self.name = name
        self.w_one = self.no_age and self.no_drift and not self.no_command        # trust is identically 1
        self.has_anchor = not self.no_command and not self.no_anchor
        self.has_rule = not self.w_one
        self.has_T = not self.no_command and not self.no_age
        self.has_P = not self.no_command and not self.no_drift
        n = self.n
        if self.has_anchor:
            self.raw_c1, self.raw_k1 = self._new(n), self._new(n)
        if self.has_rule:
            self.raw_a, self.raw_c2, self.raw_k2 = self._new(n), self._new(n), self._new(n)
            self.raw_vc, self.raw_d = self._new(n), self._new(n)
        if self.has_T:
            self.log_T = self._new(n)
        if self.sharp:
            self.log_n = self._new(n)
        if self.has_P:
            self.raw_P = self._new(n)
        self.reset()

    # physical parameters
    def trust_time(self) -> Tensor:
        return _time(self.log_T)

    def sharpness(self) -> Tensor:
        return torch.exp(torch.clamp(self.log_n, -2.0, 4.0))                      # 0.14 to 55

    def drift_scale(self) -> Tensor:
        return P_MIN + P_SCALE * F.softplus(self.raw_P)

    def trust(self, age: Tensor, dp_pu: Tensor) -> Tensor:
        """w in [0, 1]; (B, 6).  ``dp_pu`` = (p - p0) / S."""
        if self.no_command:
            return torch.zeros_like(dp_pu)
        expo = torch.zeros_like(dp_pu)
        if self.has_T:
            finite = torch.isfinite(age)
            x = torch.where(finite, age, torch.zeros_like(age))
            if self.sharp:                                                        # (age / T)^n through logarithms
                y = self.sharpness() * (torch.log(torch.clamp(x, min=1e-6)) - torch.log(self.trust_time()))
                expo = expo + torch.where(x > 0, torch.exp(torch.clamp(y, max=6.5)), torch.zeros_like(x))
            else:
                expo = expo + x / self.trust_time()
        if self.has_P:
            expo = expo + dp_pu.abs() / self.drift_scale()
        w = torch.exp(-expo)
        if self.has_T:
            w = torch.where(finite, w, torch.zeros_like(w))                       # exactly 0, finite gradients
        return w

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        dp = (p - p0) / S
        anchor = q0                                                               # MVAr, so that hold is exact
        if self.has_anchor:
            anchor = anchor + S * (C_SCALE * self.raw_c1 * dp - self._gain(self.raw_k1, S) * (v - v0))
        if self.w_one:
            return anchor + torch.zeros_like(v)
        rule = S * (A_SCALE * self.raw_a + C_SCALE * self.raw_c2 * (p / S)
                    - self._gain(self.raw_k2, S) * dz(v - (1.0 + VC_SCALE * self.raw_vc),
                                                      D_SCALE * self.raw_d.abs()))
        if self.no_command:
            return rule
        w = self.trust(age, dp)
        return w * anchor + (1.0 - w) * rule

    def slope_bound(self, S):
        S = torch.as_tensor(S, dtype=DTYPE)
        bound = torch.zeros_like(S)
        if self.has_anchor:
            bound = torch.maximum(bound, S * self._gain(self.raw_k1, S))
        if self.has_rule:
            bound = torch.maximum(bound, S * self._gain(self.raw_k2, S))
        return bound.detach()

    def _init(self, gen):
        n = self.n
        rnd = (lambda sd: 0.0) if gen is None else (lambda sd: gen.normal(0.0, sd, size=n))
        if self.has_anchor:
            self._set(self.raw_c1, rnd(0.5))
            self._set(self.raw_k1, self._raw_gain_init(gen))
        if self.has_rule:
            self._set(self.raw_a, rnd(0.5))
            self._set(self.raw_c2, rnd(0.5))
            self._set(self.raw_k2, self._raw_gain_init(gen))
            self._set(self.raw_vc, rnd(0.5))
            self._set(self.raw_d, 0.2 if gen is None else gen.uniform(0.05, 1.0, size=n))   # d = 0.002 p.u.
        if self.has_T:
            T = np.full(n, 60.0) if gen is None else np.exp(gen.uniform(math.log(T_C), math.log(1440.0), size=n))
            self._set(self.log_T, [math.log(t / T_SCALE) for t in T])
        if self.sharp:
            self._set(self.log_n, 0.0 if gen is None else gen.uniform(0.0, math.log(8.0), size=n))
        if self.has_P:
            P = np.full(n, P_SCALE) if gen is None else np.exp(gen.uniform(math.log(0.05), math.log(1.0), size=n))
            self._set(self.raw_P, [_softplus_inv(x / P_SCALE) for x in P])

    def physical(self):
        out = {}
        if self.has_anchor:
            out["c1"] = (C_SCALE * self.raw_c1).detach().clone()
            out["k1"] = self._gain(self.raw_k1, self.S_ref).detach()
        if self.has_rule:
            out["a"] = (A_SCALE * self.raw_a).detach().clone()
            out["c2"] = (C_SCALE * self.raw_c2).detach().clone()
            out["k2"] = self._gain(self.raw_k2, self.S_ref).detach()
            out["vc"] = (1.0 + VC_SCALE * self.raw_vc).detach().clone()
            out["dead_band"] = (D_SCALE * self.raw_d.abs()).detach().clone()
        if self.has_T:
            out["T_min"] = self.trust_time().detach().clone()
        if self.sharp:
            out["sharpness"] = self.sharpness().detach().clone()
        if self.has_P:
            out["P_pu"] = self.drift_scale().detach().clone()
        return out


class SetpointDroop(Aware):
    """q0 + c_i (p_i - p0_i) - k_i (v_i - v0_i) for any age (no age term, no drift term, no absolute rule).

    Implemented as ``Aware(no_age=True, no_drift=True)``; slope bound = S_i * k_i, capped as above.
    """
    name = "setpoint_droop"

    def __init__(self, S, slope_cap):
        super().__init__(S, slope_cap, no_age=True, no_drift=True)


class AffineDzLocal(Aware):
    """Strongest command-free local rule: hold inside the period; after a missed command the per-inverter rule
    ``a_i + c_i p_i - k_i dz(v_i - vc_i; d_i)`` (affine in the PV power, dead band and own centre in the voltage).

    It is the absolute rule of ``aware`` trained on its own (30 parameters), so the comparison ``aware`` against
    this baseline isolates what the stored command adds.  Slope bound = S_i * k_i, capped as above.
    """
    name = "affdz_local"

    def __init__(self, S, slope_cap):
        super().__init__(S, slope_cap, no_command=True)

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        return torch.where(_fresh(age), q0 + torch.zeros_like(v), super().target(q0, v0, p0, age, v, p, qmax, S))


class SwitchLocal(Aware):
    """Hold the last command until a tuned timeout, then the per-inverter local rule of ``affdz_local``.

    A "switch" baseline: it uses the command while it is young and a fitted local rule afterwards, with
    one timeout per inverter (36 parameters), but never blends the two and never corrects the held command.
    eval(): hard switch at age >= tau_i.  train(): sigmoid in log-age, as in ``hold_timeout``.
    Slope bound = S_i * k_i (the rule's gain; the held command has no voltage term), capped as above.
    """
    name = "switch_local"

    def __init__(self, S, slope_cap, sharpness: float = 6.0):
        super().__init__(S, slope_cap, no_command=True)   # its reset() runs before log_tau exists: see _init
        self.sharpness = float(sharpness)
        self.log_tau = self._new(self.n)
        self.reset()

    def timeout(self) -> Tensor:
        return _time(self.log_tau)

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        rule = super().target(q0, v0, p0, age, v, p, qmax, S)
        tau = self.timeout()
        if self.training:
            a = torch.clamp(age, min=1e-6, max=1e12)
            w = torch.sigmoid(self.sharpness * (torch.log(tau) - torch.log(a)))
            w = torch.where(torch.isfinite(age), w, torch.zeros_like(w))
        else:
            w = (age < tau).to(rule.dtype)
        return w * q0 + (1.0 - w) * rule

    def _init(self, gen):
        super()._init(gen)
        if not hasattr(self, "log_tau"):
            return
        tau = np.full(self.n, 60.0) if gen is None else np.exp(gen.uniform(math.log(T_C), math.log(1440.0), size=self.n))
        self._set(self.log_tau, [math.log(t / T_SCALE) for t in tau])

    def physical(self):
        out = super().physical()
        out["timeout_min"] = self.timeout().detach().clone()
        return out


class SwitchSetpoint(Policy):
    """The corrected command until a tuned timeout, then the per-inverter local rule of ``affdz_local``.

        target_i = q0_i + c1_i (p_i - p0_i) - k1_i (v_i - v0_i)     while age_i < tau_i   (rule of ``setpoint_droop``)
                 = the rule of ``affdz_local``                      afterwards, and when no command was ever received

    The strongest switch baseline: both of its parts are the parts of ``aware``, so ``aware`` against this rule isolates
    what a gradual trust weight adds to a plain time-out. 48 parameters (12 + 30 + one timeout per inverter).
    ``switch_local`` is the case c1 = k1 = 0. eval(): hard switch. train(): sigmoid in log-age, as in ``hold_timeout``.
    Slope bound: the weight does not depend on v and lies in [0, 1], so the bound is max(k1_i, k2_i), both capped.
    """
    name = "switch_setpoint"

    def __init__(self, S, slope_cap, sharpness: float = 6.0):
        super().__init__(S, slope_cap)
        self.sharpness = float(sharpness)
        self.young = SetpointDroop(S, slope_cap)
        self.old = Aware(S, slope_cap, no_command=True)
        self.log_tau = self._new(self.n)
        self.reset()

    def timeout(self) -> Tensor:
        return _time(self.log_tau)

    def target(self, q0, v0, p0, age, v, p, qmax, S):
        a = self.young.target(q0, v0, p0, age, v, p, qmax, S)
        b = self.old.target(q0, v0, p0, age, v, p, qmax, S)
        tau = self.timeout()
        if self.training:
            x = torch.clamp(age, min=1e-6, max=1e12)
            w = torch.sigmoid(self.sharpness * (torch.log(tau) - torch.log(x)))
            w = torch.where(torch.isfinite(age), w, torch.zeros_like(w))
        else:
            w = (age < tau).to(b.dtype)
        return w * a + (1.0 - w) * b

    def slope_bound(self, S):
        return torch.maximum(self.young.slope_bound(S), self.old.slope_bound(S))

    def _init(self, gen):
        self.young._init(gen)
        self.old._init(gen)
        tau = np.full(self.n, 60.0) if gen is None else np.exp(gen.uniform(math.log(T_C), math.log(1440.0), size=self.n))
        self._set(self.log_tau, [math.log(t / T_SCALE) for t in tau])

    def physical(self):
        return {**self.young.physical(), **self.old.physical(), "timeout_min": self.timeout().detach().clone()}


# ----------------------------------------------------------------------------------------------- registry
ALL_BASELINES = ["unity", "hold", "hold_timeout", "default1547", "droop_shared", "droop_local", "affine_local",
                 "affdz_local", "switch_local", "switch_setpoint", "setpoint_droop"]
PROPOSED = ["aware", "aware_sharp"]          # candidates; prereg/commloss_analysis.json names the one that is proposed
ABLATIONS = ["aware_noage", "aware_nodrift", "aware_nocommand", "aware_noanchor", "aware_sharp_nodrift", "aware_sharp_noanchor"]
ALL_METHODS = ALL_BASELINES + PROPOSED + ABLATIONS

_ABLATION_FLAGS = {"aware_sharp": dict(sharp=True), "aware_sharp_nodrift": dict(sharp=True, no_drift=True),
                   "aware_sharp_noanchor": dict(sharp=True, no_anchor=True),
                   "aware_noage": dict(no_age=True), "aware_nodrift": dict(no_drift=True),
                   "aware_nocommand": dict(no_command=True), "aware_noanchor": dict(no_anchor=True)}
_CLASSES = {"unity": Unity, "hold": Hold, "hold_timeout": HoldTimeout, "default1547": Default1547,
            "droop_shared": DroopShared, "droop_local": DroopLocal, "affine_local": AffineLocal,
            "affdz_local": AffineDzLocal, "switch_local": SwitchLocal, "switch_setpoint": SwitchSetpoint,
            "setpoint_droop": SetpointDroop, "aware": Aware}


def make(name: str, S, slope_cap, **kw) -> Policy:
    """Build a policy by name.  ``S`` (6,) reference ratings in MVA (pass the largest ratings the policy will see,
    see the module docstring); ``slope_cap`` (6,) or scalar, MVAr per p.u., from the certificate."""
    if name in _ABLATION_FLAGS:
        return Aware(S, slope_cap, name=name, **{**_ABLATION_FLAGS[name], **kw})
    if name not in _CLASSES:
        raise KeyError(f"unknown policy {name!r}; known: {ALL_METHODS}")
    return _CLASSES[name](S, slope_cap, **kw)
