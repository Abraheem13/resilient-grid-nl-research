"""Fixed, learner-independent projected OFO step with the D-018 set-point box (A1 §A5 item 3; FR_ruling_clipping).

    q_c,t+1 = Pi_B(t)[ q_c,t - alpha (X~_t^T (V_t - V_ref) + rho q_c,t) ],   B(t) = { |q_i| <= (1 - a_d) Q_max,i(t) }
    rho = rho_bar ||X0||_2^2,  alpha = alpha_bar / ||X0||_2^2  (D-017: (0.25, 0.15) on every feeder)

D-018: every dithered OFO arm uses the shrunken box (1 - a_d) Q_max(t). Before the dither is added at tick t, q_c,t is
re-projected onto B(t) (Q_max(t) is recomputed every tick from the measured p). A tick where that re-projection moves
q_c is a "box-change minute" (outside the fixed-set contraction statement), returned as a flag and logged per tick.
Then q_t = q_c,t + d_t with |d_t,i| <= a_d Q_max,i(t), so q_t never clips.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class OFOParams:
    rho: float
    alpha: float
    v_ref: float
    a_d: float

    @classmethod
    def frozen(cls, X0: np.ndarray, rho_bar: float, alpha_bar: float, v_ref: float, a_d: float) -> "OFOParams":
        n2 = float(np.linalg.norm(X0, 2)) ** 2
        return cls(rho=rho_bar * n2, alpha=alpha_bar / n2, v_ref=v_ref, a_d=a_d)


def box(qmax: np.ndarray, a_d: float) -> np.ndarray:
    return (1.0 - a_d) * qmax


def enter_tick(q_c: np.ndarray, qmax_t: np.ndarray, a_d: float, u_dither: np.ndarray):
    """Start of tick t: re-project q_c onto B(t), add the dither. u_dither ~ U(-1, 1) from the CRN dither stream.
    Returns (q_c_t, q_applied_t, d_t, box_change)."""
    b = box(qmax_t, a_d)
    qc = np.clip(q_c, -b, b)
    box_change = bool(np.any(qc != q_c))
    d = a_d * qmax_t * u_dither
    return qc, qc + d, d, box_change


def step(q_c: np.ndarray, Xc: np.ndarray, v: np.ndarray, qmax_t: np.ndarray, P: OFOParams) -> np.ndarray:
    """q_c,t+1 from tick-t data (projected onto B(t); the next tick's enter_tick applies B(t+1))."""
    b = box(qmax_t, P.a_d)
    return np.clip(q_c - P.alpha * (Xc.T @ (v - P.v_ref) + P.rho * q_c), -b, b)
