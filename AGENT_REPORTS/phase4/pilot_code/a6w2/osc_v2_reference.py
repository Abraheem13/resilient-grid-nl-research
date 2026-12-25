"""Sustained-oscillation detector for plan §A9 P6 / H1(a) / KR-5 (A6, prompt 2026-12-25_oscillation; A5 §16.6, 16-a).

Definition (A6_tuning_schedules.md §10). Input per tick t: the dither-free set-point q_c,t = q_t - d_t (for B1 the droop
state q_c,t; for B_nc q = 0) and nothing else. Increments u_t = q_c,t - q_c,t-1 (m-vector); window: the last W = 30.

  E      = sum_k ||u_k||^2                                    (window increment energy)
  R2(w)  = share of E explained by the best fit u_k = a cos(w k) + b sin(w k), a, b in R^m (one common frequency)
  R2max  = max over w in OMEGA = 31 points evenly in [pi/3, pi]  (periods 2 to 6 ticks)
  r_hat  = largest root modulus of the pooled scalar AR(2) fit u_k+1 = c1 u_k + c2 u_k-1 over the window
           (least squares over all m DERs, minimum-norm; = the per-tick growth factor of the dominant mode)

  oscillation tick  <=>  R2max >= R2_MIN (0.7)  and  r_hat >= R_HAT_MIN (0.97)  and  E >= W m (EPS Qbar_t)^2,
                         EPS = 1e-4, Qbar_t = mean Q_max at tick t
  event (n_osc)     =   a maximal run of oscillation ticks; each covers >= 30 consecutive ticks of q_c.

Why it does not react to: the dither (q_c excludes d; the dither's effect through v is broadband over m DERs, R2 ~ 0.1);
the target moving with sun and load (periods of hours: below pi/3, outside OMEGA, and a drift is near-constant u);
a switch or reconnection (one step or a decaying transient: low R2, or r_hat < 1); the active box (q_c pinned: u ~ 0,
under the floor; a moving box limit follows Q_max, low frequency). It does react to a loop gain beyond the stability
limit: an eigenvalue of the increment map leaves the unit disc with angle in [pi/3, pi] (the gradient loop
q+ = q - alpha (X_c^T X + rho I) q crosses at -e^{2 i phi}, |phi| <= 60 deg; a droop with too much gain at -1), and the
oscillation is sustained (grows, or is held at +-b by the box: R2 ~ 1, r_hat ~ 1). A STABLE loop whose fast mode is
alternating (lambda in (-1, 0)) and is driven by the dither gives a coherent band too; r_hat separates it (v1 of this
rule, with an energy ratio in place of r_hat, flagged such loops down to lambda = -0.5 on the synthetic sweep, §10.2).

Thresholds W = 30 (plan), R2_MIN = 0.7, R_HAT_MIN = 0.97, EPS = 1e-4 were fixed on the SYNTHETIC loops only, BEFORE
any draw-2000 trace was looked at (§10.3). Read-only: it never feeds back, so trajectories are unchanged.
"""
from __future__ import annotations

import math

import numpy as np

W = 30
R2_MIN = 0.7
R_HAT_MIN = 0.97
EPS = 1e-4
OMEGA = np.linspace(np.pi / 3, np.pi, 31)


def _basis(Wn: int = W, omega: np.ndarray = OMEGA):
    k = np.arange(Wn, dtype=float)
    C = np.cos(np.outer(k, omega))                     # (W, n_w)
    S = np.sin(np.outer(k, omega))
    Ginv = []
    for j in range(len(omega)):
        G = np.array([[C[:, j] @ C[:, j], C[:, j] @ S[:, j]], [S[:, j] @ C[:, j], S[:, j] @ S[:, j]]])
        Ginv.append(np.linalg.pinv(G, rcond=1e-12))     # w = pi: sin = 0, rank 1
    return C, S, np.array(Ginv)


_C, _S, _GINV = _basis()


def ar2_radius(U: np.ndarray) -> float:
    """Largest root modulus of the pooled AR(2) fit u_k+1 = c1 u_k + c2 u_k-1 (U: (W, m), oldest first)."""
    y, x1, x2 = U[2:].ravel(), U[1:-1].ravel(), U[:-2].ravel()
    G = np.array([[x1 @ x1, x1 @ x2], [x1 @ x2, x2 @ x2]])
    if G[0, 0] + G[1, 1] <= 0.0:
        return 0.0
    c1, c2 = np.linalg.pinv(G, rcond=1e-10) @ np.array([x1 @ y, x2 @ y])
    disc = c1 * c1 + 4.0 * c2
    if disc >= 0.0:
        s = math.sqrt(disc)
        return float(max(abs(c1 + s), abs(c1 - s)) / 2.0)
    return float(math.sqrt(-c2))


def window_stats(U: np.ndarray, C=_C, S=_S, GINV=_GINV):
    """U: (W, m) increments, oldest first -> (E, R2max, r_hat)."""
    E = float(np.sum(U * U))
    if E <= 0.0:
        return 0.0, 0.0, 0.0
    P, Q = C.T @ U, S.T @ U                            # (n_w, m)
    expl = (GINV[:, 0, 0, None] * P * P + 2 * GINV[:, 0, 1, None] * P * Q + GINV[:, 1, 1, None] * Q * Q).sum(1)
    return E, float(expl.max() / E), ar2_radius(U)


class OscDetector:
    """Online detector. update(q_c, qmax) once per tick, after the tick's q_c,t is known (q_c,t = q_t - d_t)."""

    def __init__(self, m: int, r2_min: float = R2_MIN, r_hat_min: float = R_HAT_MIN, eps: float = EPS):
        self.m, self.r2_min, self.r_hat_min, self.eps = m, r2_min, r_hat_min, eps
        self.buf = np.zeros((W + 1, m))                # last W + 1 values of q_c, ring
        self.n = 0                                     # values seen (saturates at W + 1)
        self.ptr = 0
        self.in_event = False
        self.n_osc = 0                                 # events (maximal runs of oscillation ticks)
        self.n_osc_ticks = 0

    def update(self, q_c, qmax) -> bool:
        self.buf[self.ptr] = np.asarray(q_c, float)
        self.ptr = (self.ptr + 1) % (W + 1)
        self.n = min(self.n + 1, W + 1)
        osc = False
        if self.n == W + 1:
            Z = np.roll(self.buf, -self.ptr, axis=0)   # oldest first
            U = np.diff(Z, axis=0)
            E, r2, rh = window_stats(U)
            floor = U.size * (self.eps * float(np.mean(qmax))) ** 2
            osc = E >= floor and E > 0 and r2 >= self.r2_min and rh >= self.r_hat_min
        if osc:
            self.n_osc_ticks += 1
            if not self.in_event:
                self.n_osc += 1
        self.in_event = osc
        return osc

    def state_dict(self) -> dict:
        return {"buf": self.buf.copy(), "n": int(self.n), "ptr": int(self.ptr), "in_event": bool(self.in_event),
                "n_osc": int(self.n_osc), "n_osc_ticks": int(self.n_osc_ticks)}

    def load_state_dict(self, s) -> None:
        self.buf = np.array(s["buf"], float)
        self.n, self.ptr = int(s["n"]), int(s["ptr"])
        self.in_event = bool(s["in_event"])
        self.n_osc, self.n_osc_ticks = int(s["n_osc"]), int(s["n_osc_ticks"])


def trace_stats(qc: np.ndarray):
    """Offline helper for the evidence (same window as OscDetector): per-tick (E, R2max, r_hat), NaN before W + 1."""
    qc = np.asarray(qc, float)
    T = len(qc)
    out = np.full((T, 3), np.nan)
    U_all = np.diff(qc, axis=0)
    for t in range(W, T):
        out[t] = window_stats(U_all[t - W:t])
    return out


def count_events(stats: np.ndarray, qbar: np.ndarray, m: int, r2_min=R2_MIN, r_hat_min=R_HAT_MIN, eps=EPS):
    """(n_osc, n_osc_ticks) from trace_stats output; qbar: per-tick mean Q_max. Same rule as OscDetector."""
    E, r2, rh = stats[:, 0], stats[:, 1], stats[:, 2]
    with np.errstate(invalid="ignore"):
        osc = (E >= W * m * (eps * qbar) ** 2) & (E > 0) & (r2 >= r2_min) & (rh >= r_hat_min)
    osc = np.nan_to_num(osc.astype(float)).astype(bool)
    starts = int(np.sum(osc[1:] & ~osc[:-1]) + (osc[0] if len(osc) else 0))
    return starts, int(osc.sum())
