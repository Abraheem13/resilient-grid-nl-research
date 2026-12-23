"""Estimator interface shared by every OFO arm (A6 §2; A8 §2). Written by A8 for A6, who builds the methods on it.

One loop runs every arm; only the estimator changes (A6 §2.2):

    obs  = Obs(...)                       # label-free measurements of tick t (same CRN streams for every arm)
    Xhat = est.step(obs, priv)            # m x m estimate of X = d|V|/dQ at the DER buses (p.u./MVAr)
    Xc   = Pi_H(Xhat)                     # done by the runner, never by the estimator (A1 §A5)
    q_c  = OFO(Xc, ...)                   # done by the runner

Contract (enforced by the runner and by tests/test_estimator_contract.py):
1. `step` sees tick t's measurements and never anything later. The runner keeps a one-tick delay (A6 §2.2).
2. Label and truth fields reach an estimator ONLY if its class declares the matching `Access` flag. Every other
   privileged field is a `Hidden` sentinel that raises on any use. `test_no_label_leak` replaces them for label-free
   arms and asserts a bit-identical trajectory (A1 §A7 item 10; FR Gate 3 audit (a)).
3. All persistent learned state is returned by `state_dict()` (numpy arrays or Python scalars). The checkpoint stores
   exactly that, and resuming must be bit-identical (A8 §2.1). Nothing persistent may live elsewhere.
4. Randomness only from the `rng` passed at construction (SeedSequence stream (feeder, cell, draw, seed, 100 + arm)).
5. `budget()` declares analytic counts (A6 MB-1..MB-8, FR R4.1): persistent floats S, learned-parameter writes per
   simulated hour U, offline configurations O, tuned dimensions d. The runner counts `step` calls; `protocol/budget.py`
   (A6) multiplies and checks.
6. `step` returns a fresh array (the runner may keep it); shape (m, m), float64, finite. Non-finite output stops the
   run with status ESTIMATOR_FAIL (never silently replaced).
7. An estimator whose output is the same constant matrix on every tick sets `constant_estimate = True`. The runner
   checks once that it equals vertex 0 (= X0) and then skips the projection, which is exact (A8 cut 2, D-019 item 9).
"""
from __future__ import annotations

import abc
import enum
from dataclasses import dataclass, field
from typing import Any, Mapping

import numpy as np


class Access(enum.Flag):
    """Privileged information an arm may receive (A1 §A6.1 'Label access' column)."""
    NONE = 0
    LABEL_DELAYED = enum.auto()   # B7 (L = 0) / B8 (L > 0): regime label of tick t - L, with its timestamp
    ORACLE_REGIME = enum.auto()   # U1: true current regime and its true (load, PV) multipliers
    TRUTH = enum.auto()           # U2: AC Jacobian at the true state of tick t


class HiddenFieldError(RuntimeError):
    pass


class Hidden:
    """Sentinel for a privileged field the arm may not see. Any use raises (attribute, arithmetic, bool, array)."""
    __slots__ = ("_name",)

    def __init__(self, name: str):
        object.__setattr__(self, "_name", name)

    def _deny(self, *a, **k):
        raise HiddenFieldError(f"privileged field '{object.__getattribute__(self, '_name')}' is not available to this arm")

    __getattr__ = __bool__ = __array__ = __float__ = __int__ = __len__ = __iter__ = __getitem__ = _deny
    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __matmul__ = __rmatmul__ = __truediv__ = _deny
    __eq__ = __lt__ = __le__ = __gt__ = __ge__ = _deny
    __hash__ = None

    def __repr__(self):
        return f"Hidden({object.__getattribute__(self, '_name')!r})"


@dataclass(frozen=True)
class Obs:
    """Label-free measurements of one 1-min tick (A6 §2.1). Arrays are length m (DER inverters), read-only.

    v      measured |V| at the DER buses (AC truth + noise sigma_n), p.u.
    q      applied reactive power q_t = q_c,t + d_t (D-018: never clipped), MVAr
    q_c    controller set-point q_c,t: kept for the contract, but the runner passes Hidden("q_c") (D-023, RL-6:
           estimators observe the applied q, 0 for a disconnected DER, never q_c); any use raises HiddenFieldError
    d      applied dither d_t, MVAr (0 for undithered arms)
    p      PV active injection at the DER inverters, MW (local measurement)
    qmax   Q_max,i(t) = min(0.44 S_i, sqrt(S_i^2 - p_i^2)), MVAr
    y, phi, z   differenced regression (A6 §2.1): y = v_t - v_{t-1}; phi = [q_t - q_{t-1}; p_t - p_{t-1}];
           z = [d_t - d_{t-1}; p_t - p_{t-1}]; None on the first tick of a run (no previous tick)
    minute_of_day, day_of_year   clock (local features may use them; A6 §3.4)
    """
    t: int
    v: np.ndarray
    q: np.ndarray
    q_c: np.ndarray
    d: np.ndarray
    p: np.ndarray
    qmax: np.ndarray
    y: np.ndarray | None
    phi: np.ndarray | None
    z: np.ndarray | None
    minute_of_day: int
    day_of_year: int


@dataclass(frozen=True)
class Privileged:
    """Fields the runner fills only for arms whose `access` allows them; otherwise each is a `Hidden` sentinel.

    label, label_tick        regime label (configuration index) of tick label_tick = t - L (LABEL_DELAYED)
    regime, multipliers      true configuration index of tick t and its true (load, PV) multipliers (ORACLE_REGIME)
    X_true                   exact AC d|V|/dQ at the true state of tick t, unprojected (TRUTH)
    """
    label: Any = field(default_factory=lambda: Hidden("label"))
    label_tick: Any = field(default_factory=lambda: Hidden("label_tick"))
    regime: Any = field(default_factory=lambda: Hidden("regime"))
    multipliers: Any = field(default_factory=lambda: Hidden("multipliers"))
    X_true: Any = field(default_factory=lambda: Hidden("X_true"))


@dataclass(frozen=True)
class Context:
    """Offline information fixed for a run (read-only). Every arm gets the same Context (O is counted per arm in
    `budget()`, not by restricting this object, except `bank`, which is the declared library of that arm).

    feeder       'case33bw' | 'mvrural_x2'
    m            number of DER inverters (6)
    X0           AC annual-mean nominal (p.u./MVAr), vertex 0 of the hull
    R0           AC nominal d|V|/dP (p.u./MW) at the same point (Theta0 = [X0, R0], A6 §2.1)
    vertices     frozen hull vertex set, shape (|V|, m, m) (D-017); the runner projects, estimators may read it
    bank         declared offline library for arms with O > 1: mapping key -> m x m matrix (A6 §3.5); None otherwise
    S            inverter ratings (MVA), length m
    v_ref        controller reference (p.u.)
    a_d          dither amplitude as a fraction of Q_max (0 for undithered arms)
    sigma_n      measurement-noise SD (p.u.)
    dt_min       tick length in minutes (1)
    """
    feeder: str
    m: int
    X0: np.ndarray
    R0: np.ndarray
    vertices: np.ndarray
    bank: Mapping | None
    S: np.ndarray
    v_ref: float
    a_d: float
    sigma_n: float
    dt_min: int = 1


@dataclass(frozen=True)
class Budget:
    """Declared analytic counts (A6 §6.1 MB rule; FR R4.1). All per arm, per run."""
    persistent_floats: int        # S: floats kept between ticks (must equal the size of state_dict())
    writes_per_hour: float        # U: learned-parameter writes per simulated hour (MB-1; not data accumulators)
    offline_configs: int          # O: offline configurations used (identical declared set, A6 MB)
    tuned_dims: int               # d: tuned hyper-parameter dimensions (Sobol trials = max(32, 2^ceil(log2(8 d))), D-019 item 5)
    flops_per_tick: int = 0       # reported, not matched (FR1-9)


class Estimator(abc.ABC):
    """Base class for every OFO arm's estimator (B0, B2-B10, N0-N3, U1, U2). B1 droop and B_nc have none."""

    arm_id: str = "?"
    access: Access = Access.NONE
    constant_estimate: bool = False

    def __init__(self, hp: Mapping[str, float], ctx: Context, rng: np.random.Generator):
        self.hp = dict(hp)
        self.ctx = ctx
        self.rng = rng

    @abc.abstractmethod
    def step(self, obs: Obs, priv: Privileged) -> np.ndarray:
        """Return the m x m estimate X^L_t after seeing tick t (fresh array)."""

    @abc.abstractmethod
    def state_dict(self) -> dict[str, Any]:
        """All persistent learned state (checkpointed; counted as S)."""

    @abc.abstractmethod
    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        """Restore exactly what state_dict() returned."""

    @abc.abstractmethod
    def budget(self) -> Budget:
        """Declared analytic counts."""

    def wants_truth(self, t: int) -> bool:
        """TRUTH arms only: whether the runner must compute X_true at tick t (it is expensive; U2 every 15 ticks in
        MV-mix). Ignored for arms without Access.TRUTH."""
        return True

    @classmethod
    def hyperparameter_space(cls) -> dict[str, tuple]:
        """{name: (low, high, 'log'|'lin')} tuned ranges (A6 §4-§5); empty if untuned."""
        return {}

    # helpers available to subclasses
    def n_state_floats(self) -> int:
        n = 0
        for v in self.state_dict().values():
            n += int(np.size(v)) if isinstance(v, np.ndarray) else 1
        return n


def privileged_view(access: Access, *, label=None, label_tick=None, regime=None, multipliers=None,
                    X_true=None) -> Privileged:
    """Build the Privileged object an arm with `access` may see (used by the runner and the leak test)."""
    kw = {}
    if Access.LABEL_DELAYED in access:
        kw.update(label=label, label_tick=label_tick)
    if Access.ORACLE_REGIME in access:
        kw.update(regime=regime, multipliers=multipliers)
    if Access.TRUTH in access:
        kw.update(X_true=X_true)
    return Privileged(**kw)


def check_output(X: np.ndarray, m: int) -> None:
    if not isinstance(X, np.ndarray) or X.shape != (m, m) or X.dtype != np.float64:
        raise TypeError(f"estimator must return a float64 ({m}, {m}) array, got {type(X)} {getattr(X, 'shape', None)}")
    if not np.all(np.isfinite(X)):
        raise FloatingPointError("estimator returned a non-finite estimate (status ESTIMATOR_FAIL)")
