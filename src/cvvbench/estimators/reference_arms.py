"""B0 and U2 (A6 §4.1, §4.11), written by A8 so that the runner can run end to end in wave 1. A6 owns this
directory and may replace these; the behaviour here follows A6's specification exactly and nothing else."""
from __future__ import annotations

import numpy as np

from .base import Access, Budget, Estimator


class B0(Estimator):
    """Nominal X0 OFO: X^L_t = X0 (AC annual mean). X0 is vertex 0, so the projection is the identity."""
    arm_id = "B0"
    constant_estimate = True

    def step(self, obs, priv):
        return self.ctx.X0.copy()

    def state_dict(self):
        return {}

    def load_state_dict(self, state):
        pass

    def budget(self):
        m = self.ctx.m
        return Budget(persistent_floats=m * m, writes_per_hour=0, offline_configs=1, tuned_dims=0)

    def n_state_floats(self):
        return self.ctx.m ** 2        # A6 §4.1: 36 floats (X0), held in ctx, constant


class U2(Estimator):
    """True X: the AC Jacobian at the true state of tick t; the runner projects it (certified upper bound, R3).
    hp['refresh'] = ticks between Jacobian evaluations (1 in every cell, 15 in MV-mix, R-A8-7)."""
    arm_id = "U2"
    access = Access.TRUTH

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        self.refresh = int(self.hp.get("refresh", 1))
        self.X = ctx.X0.copy()

    def wants_truth(self, t):
        return t % self.refresh == 0

    def step(self, obs, priv):
        if obs.t % self.refresh == 0:
            self.X = np.array(priv.X_true, dtype=float)
        return self.X.copy()

    def state_dict(self):
        return {"X": self.X.copy()}

    def load_state_dict(self, state):
        self.X = np.array(state["X"], dtype=float)

    def budget(self):
        m = self.ctx.m
        return Budget(persistent_floats=m * m, writes_per_hour=60.0 * m * m / self.refresh, offline_configs=0, tuned_dims=0)
