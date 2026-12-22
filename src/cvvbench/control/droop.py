"""B1: tuned IEEE-1547-type Volt/VAR droop, no OFO, no dither, full box (A6 §4.2; D-018 table).

    q_c,t+1 = q_c,t + gamma_r (f(V_t) - q_c,t),   q_t = clip(q_c,t, +-Q_max(t))
    f: piecewise linear through (V_ref - d_s, +Q_max), (V_ref - d_db, 0), (V_ref + d_db, 0), (V_ref + d_s, -Q_max)
Ranges are A6's (illustrative, not verified against IEEE 1547-2018, D-006). Untuned reference: 0.92/0.98/1.02/1.08,
gamma_r = 0.5 (A7), i.e. d_db = 0.02, d_s = 0.08 around V_ref = 1.0.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DroopParams:
    d_db: float
    d_s: float
    gamma_r: float
    v_ref: float

    def __post_init__(self):
        if not (0 <= self.d_db < self.d_s <= 0.10 and 0 < self.gamma_r <= 1):
            raise ValueError(f"droop parameters outside A6 §4.2 ranges: {self}")


def curve(v: np.ndarray, qmax: np.ndarray, P: DroopParams) -> np.ndarray:
    dv = np.asarray(v) - P.v_ref
    k = qmax / (P.d_s - P.d_db)
    q = np.where(dv < -P.d_db, k * (-P.d_db - dv), np.where(dv > P.d_db, -k * (dv - P.d_db), 0.0))
    return np.clip(q, -qmax, qmax)


def step(q_c: np.ndarray, v: np.ndarray, qmax_t: np.ndarray, P: DroopParams) -> np.ndarray:
    return q_c + P.gamma_r * (curve(v, qmax_t, P) - q_c)


def applied(q_c: np.ndarray, qmax_t: np.ndarray) -> np.ndarray:
    return np.clip(q_c, -qmax_t, qmax_t)


def admissible(vertices: np.ndarray, qmax: np.ndarray, P: DroopParams) -> bool:
    """A6 §4.2 screen, evaluated before a trial runs: max_v ||(1 - g) I - g K X_v||_2 < 1, K = diag(k_q)."""
    k = qmax / (P.d_s - P.d_db); m = len(k); g = P.gamma_r
    I = np.eye(m)
    return max(np.linalg.norm((1 - g) * I - g * (k[:, None] * Xv), 2) for Xv in vertices) < 1.0
