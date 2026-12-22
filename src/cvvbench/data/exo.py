"""Exogenous streams per run, generated one simulated day at a time from the seed tree (A1 §A4.3; A8 §4).

- Profiles: SimBench 2016 15-min values, linearly interpolated to 1-min ticks (minute k of 15-min step i:
  (1 - f) x_i + f x_{i+1}, f = (k mod 15)/15; the last step wraps to the first).
- Load: every load element multiplied by (1 + e_L), e_L an OU process, SD 3 %, time constant 15 min (stationary start).
- PV: every PV unit multiplied by (1 + e_P), OU SD 10 %, time constant 5 min; result clipped to [0, 1.1 x rating] and
  to the inverter rating S (A5's G2 rule; A1 does not state a clip -> issue OI-3). Non-PV sgens (MV wind etc.) follow
  their profile without OU.
- Noise: N(0, sigma_n^2) per DER voltage measurement. Dither: u ~ U(-1, 1) per inverter; the OFO scales it by
  a_d Q_max(t) (D-018).
Every arm of a (feeder, cell, draw, seed) gets byte-identical arrays (CRN), whatever its consumption.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import lfilter

from . import seeds

DAY = 1440
OU_LOAD = (0.03, 15.0)
OU_PV = (0.10, 5.0)


def interp15(A: np.ndarray, t0: int, n: int) -> np.ndarray:
    """1-min linear interpolation of a 15-min array A (steps x cols), minutes t0 .. t0+n-1 (wraps at the year end)."""
    k = np.arange(t0, t0 + n); i = k // 15; f = ((k % 15) / 15.0)[:, None]; N = len(A)
    return A[i % N] * (1 - f) + A[(i + 1) % N] * f


def _ou_block(rng, n, m, sd, tau, x_prev):
    """n steps of x_t = a x_{t-1} + sd sqrt(1 - a^2) e_t; x_prev = None starts from the stationary law."""
    a = np.exp(-1.0 / tau)
    e = rng.standard_normal((n, m)) * (sd * np.sqrt(1 - a * a))
    if x_prev is None:
        x_prev = rng.standard_normal(m) * sd             # stationary start: x_{-1} ~ N(0, sd^2), so every x_t has SD sd
    zi = (a * x_prev)[None, :]
    y, _ = lfilter([1.0], [1.0, -a], e, axis=0, zi=zi)
    return y


@dataclass
class ExoState:
    day: int
    load_ou: np.ndarray | None
    pv_ou: np.ndarray | None


class ExoStreams:
    """Daily blocks of (load multiplier, PV multiplier, noise, dither u) for one (feeder, cell, draw, seed)."""

    def __init__(self, feeder: str, cell: str, draw: int, seed: int, n_load: int, n_pv: int, m: int, sigma_n: float):
        self.key = (feeder, cell, draw, seed)
        self.n_load, self.n_pv, self.m, self.sigma_n = n_load, n_pv, m, sigma_n
        self.state = ExoState(0, None, None)

    def _rng(self, stream, day):
        f, c, d, s = self.key
        return seeds.stream_rng(f, c, d, s, stream, day)

    def day_block(self, day: int) -> dict:
        """Blocks for `day`; must be called for consecutive days (use seek() to jump)."""
        if day != self.state.day:
            self.seek(day)
        rl = self._rng("load", day); rp = self._rng("pv", day)
        L = _ou_block(rl, DAY, self.n_load, *OU_LOAD, self.state.load_ou)
        P = _ou_block(rp, DAY, self.n_pv, *OU_PV, self.state.pv_ou)
        noise = self._rng("noise", day).standard_normal((DAY, self.m)) * self.sigma_n
        u = self._rng("dither", day).uniform(-1.0, 1.0, (DAY, self.m))
        self.state = ExoState(day + 1, L[-1].copy(), P[-1].copy())
        return dict(load_mult=1.0 + L, pv_mult=1.0 + P, noise=noise, dither_u=u)

    def seek(self, day: int) -> None:
        """Recompute the OU states at the start of `day` by replaying the earlier days' innovations (no stored RNG)."""
        self.state = ExoState(0, None, None)
        for d in range(day):
            self.day_block(d)
