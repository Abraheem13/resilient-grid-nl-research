"""Common base of A6's arms on top of A8's `Estimator` interface (not a change of the interface).

Adds, for every A6 arm:
- the shared F_IV front-end (§3.1) unless the arm uses (y, phi, z) itself (B2, B3);
- the e_kappa normaliser (§3.6);
- `learned_keys`: the state_dict keys that are learned parameters (MB-1 writes are counted on these only);
- `static_floats()`: floats an arm keeps that live in ctx (the declared library), counted in S (MB-1);
- `offline_init(rec, rng)`: level-3 / offline initialisation over OE (§3.5). The runner must call it before tick 0
  for arms with O = N_b (interface request IR-2 to A8).
"""
from __future__ import annotations

import hashlib
import json
from typing import Mapping

import numpy as np

from .base import Estimator
from .common import FIV, rng_load, rng_state

class OfflineStateError(RuntimeError):
    """An arm with an offline phase was asked to run without a valid offline state (D-020 item 11, I-055)."""


RUNNER_BUFFERS_PER_M = 4      # v, q, d, p of tick t-1 for differencing: held by the runner, counted in S (R-1)


class A6Arm(Estimator):
    uses_fiv: bool = True
    uses_library: bool = False
    uses_rng: bool = False
    learned_keys: tuple = ()
    needs_offline: bool = False      # True for the arms with O = N_b (B4, B9, B10, N0-N3)

    def __init__(self, hp: Mapping[str, float], ctx, rng: np.random.Generator):
        super().__init__(hp, ctx, rng)
        self.m = ctx.m
        self.n = 2 * ctx.m
        self.Theta0 = np.hstack([np.asarray(ctx.X0, float), np.asarray(ctx.R0, float)])
        self.fiv = FIV(self.n, gamma0=self.hp.get("gamma0")) if self.uses_fiv else None
        self.ebar = 0.0                  # e_kappa (EW mean of ||kappa||^2, 60-min), initialised at first key
        self.out = np.asarray(ctx.X0, float).copy()
        self.offline_sig = None          # set by offline_init (or by the runner after loading a stored offline state)

    # ---- per tick
    def step(self, obs, priv):
        if obs.y is None:
            self._no_data(obs, priv)
            return self.out.copy()
        if self.fiv is not None:
            kappa, nu = self.fiv.step(obs.t, np.asarray(obs.phi, float), np.asarray(obs.z, float), obs.y)
            k2 = float(kappa @ kappa)
            self.ebar = k2 if self.ebar == 0.0 else self.ebar + (k2 - self.ebar) / 60.0
            self._core(obs, priv, kappa, nu)
        else:
            self._core(obs, priv, None, None)
        return self.out.copy()

    def _no_data(self, obs, priv):
        """First tick of a run (no differences yet): keep the current estimate."""

    def _core(self, obs, priv, kappa, nu):
        raise NotImplementedError

    def eta_scale(self) -> float:
        return 1.0 / max(self.ebar, 1e-300)

    # ---- state
    def _arm_state(self) -> dict:
        raise NotImplementedError

    def _arm_load(self, s: Mapping) -> None:
        raise NotImplementedError

    def state_dict(self) -> dict:
        s = {"out": self.out.copy(), "ebar": float(self.ebar)}
        if self.fiv is not None:
            s.update(self.fiv.state())
        if self.uses_rng:
            s.update(rng_state(self.rng))
        s.update(self._arm_state())
        return s

    def load_state_dict(self, s: Mapping) -> None:
        self.out = np.array(s["out"], float)
        self.ebar = float(s["ebar"])
        if self.fiv is not None:
            self.fiv.load(s)
        if self.uses_rng:
            rng_load(self.rng, s)
        self._arm_load(s)

    def n_state_floats(self) -> int:
        n = 0
        for k, v in self.state_dict().items():
            if k.startswith("_rng") or k.startswith("_log") or k == "out":
                continue                 # generator state, the output cache (R-3, R-4) and diagnostic log counters
                                         # (e.g. B3's scaling count, D-020 item 9) are not estimator memory
            n += int(np.size(v)) if isinstance(v, np.ndarray) else 1
        return n

    def static_floats(self) -> int:
        return self.ctx.bank.n_floats() if self.uses_library else 0

    def runner_buffers(self) -> int:
        return RUNNER_BUFFERS_PER_M * self.m

    def counted_floats(self) -> int:
        """Counted S (MB-1): state_dict floats + library floats + runner-held differencing buffers."""
        return self.n_state_floats() + self.static_floats() + self.runner_buffers()

    def all_learned_keys(self) -> tuple:
        return self.learned_keys + (self.fiv.learned_keys if self.fiv is not None else ())

    # ---- offline-state validity (D-020 item 11, I-055)
    def offline_signature(self, rec, **kw) -> str:
        """SHA-256 over EVERY recorded day (all 36 in production, D-022 item 3: kappa, resid, p, v, minute and the IV
        sums), the arm's hyper-parameters (arrays by their bytes) and the offline settings (E_off, N_pass, ...).
        The runner adds the draw class and records the value in the manifest."""
        from .common import as_days
        days = as_days(rec)
        h = hashlib.sha256(self.arm_id.encode())
        h.update(len(days).to_bytes(4, "little"))
        for d in days:
            for a in (d.kappa, d.resid, d.p, d.v, d.minute, d.S_phiz, d.S_zz):
                h.update(b"-" if a is None else np.ascontiguousarray(a, dtype=float).tobytes())
        for k in sorted(self.hp):
            v = self.hp[k]
            h.update(k.encode())
            h.update(np.ascontiguousarray(v, dtype=float).tobytes() if isinstance(v, np.ndarray)
                     else json.dumps(v, default=str).encode())
        h.update(json.dumps(kw, sort_keys=True, default=str).encode())
        return h.hexdigest()

    def _mark_offline(self, rec, **kw) -> None:
        self.offline_sig = self.offline_signature(rec, **kw)

    def require_offline(self, expected: str | None = None) -> None:
        """Raise unless an arm with an offline phase holds a valid offline state (hash match when given). The runner
        calls this before tick 0; it is not called inside step() so that pure online unit tests still run."""
        if not self.needs_offline:
            return
        if self.offline_sig is None:
            raise OfflineStateError(f"{self.arm_id}: no offline state (offline_init not run, none loaded)")
        if expected is not None and self.offline_sig != expected:
            raise OfflineStateError(f"{self.arm_id}: offline-state hash mismatch")

    def offline_init(self, rec=None, rng: np.random.Generator | None = None, **kw) -> None:
        """Arms with O <= 1 have nothing to do offline."""
