"""Offline set-up shared by the keyed arms (N1, N3, B9, B10): key statics from the library and OE (§3.4-§3.5)."""
from __future__ import annotations

import numpy as np

from .common import KeyPipeline, KeyStatic, key_static_from_library, oe_days


def oe_chunk_features(arm, rec, seed, E_off, C, T_h):
    """Raw (unstandardised) chunk features over one OE pass, plus the standardiser (mu, sd). Returns
    (raw (Nc, 8), mu, sd, Ph). OE days are generated from `seed`, the same days as every later pass (R-17)."""
    Ph = key_static_from_library(arm.ctx.bank, arm.Theta0)
    kp = KeyPipeline(arm.m, arm.Theta0, arm.ctx.S, KeyStatic(Ph, np.zeros(8), np.ones(8)), T_h)
    raw = []
    for kap, nu, p, v, minute, _ in oe_days(arm.ctx.bank, rec, E_off, np.random.default_rng(seed)):
        for t in range(len(kap)):
            kp.tick(kap[t], nu[t], p[t], v[t])
            if (t + 1) % C == 0:
                raw.append(kp.raw(int(minute[t])))
                kp.acc[:] = 0.0
    raw = np.array(raw)
    sd = raw.std(0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    return raw, raw.mean(0), sd, Ph
