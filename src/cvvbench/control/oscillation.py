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
oscillation is sustained (grows, or is held at +-b by the box: R2 ~ 1, r_hat ~ 1).

Ringing is COUNTED (decision, §10.1): a stable loop whose alternating mode has |lambda| >= ~0.8, driven by the dither, swings
q_c coherently by a large part of Q_max for 30 ticks or more; from 30 ticks this cannot be told apart from |lambda| = 1
(synthetic: 0 events at |lambda| <= 0.6, rare at 0.8, frequent at 0.95, near-continuous above 1). n_osc > 0 therefore
reads "sustained coherent q oscillation observed (unstable, or ringing within ~20 % of the gain limit)", not "the
contraction certificate is broken"; for H1(a)/KR-5 this errs on the conservative side.

r_hat is part of the rule and is guarded: it is computed only on windows above the energy floor, without warnings, and
a non-finite or degenerate fit gives r_hat = 0 (no event).

Cost (§10.4): ticks are evaluated in blocks (BLOCK = 1440, and at flush()/state_dict()), vectorised; the 30-tick window
carries over block, day and checkpoint boundaries, so a resumed run gives the same flags. The 31-frequency fit runs
only on windows that pass the floor and r_hat.

Thresholds W = 30 (plan), R2_MIN = 0.7, R_HAT_MIN = 0.97, EPS = 1e-4 were fixed on the SYNTHETIC loops only, BEFORE
any draw-2000 trace was looked at (§10.3). Read-only: it never feeds back, so trajectories are unchanged.
"""
from __future__ import annotations

import math

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as _swv

W = 30
R2_MIN = 0.7
R_HAT_MIN = 0.97
EPS = 1e-4
OMEGA = np.linspace(np.pi / 3, np.pi, 31)
BLOCK = 1440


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
_G00, _G01x2, _G11 = _GINV[:, 0, 0], 2 * _GINV[:, 0, 1], _GINV[:, 1, 1]


def _radius(c1, c2):
    """Largest root modulus of z^2 - c1 z - c2 (arrays); non-finite -> 0."""
    with np.errstate(all="ignore"):
        disc = c1 * c1 + 4.0 * c2
        sq = np.sqrt(np.abs(disc))
        real = np.maximum(np.abs(c1 + sq), np.abs(c1 - sq)) / 2.0
        r = np.where(disc >= 0.0, real, np.sqrt(np.abs(c2)))
    return np.where(np.isfinite(r), r, 0.0)


def _r2(Uw: np.ndarray, E: np.ndarray) -> np.ndarray:
    """Uw: (n, W, m) windows -> R2max (n,)."""
    Ut = np.swapaxes(Uw, 1, 2)                          # (n, m, W)
    P = Ut @ _C                                         # (n, m, n_w)
    Q = Ut @ _S
    expl = (_G00 * (P * P).sum(1) + _G01x2 * (P * Q).sum(1) + _G11 * (Q * Q).sum(1))
    return expl.max(1) / E


def block_stats(V: np.ndarray, qbar: np.ndarray, m: int, eps: float = EPS, r_gate: float = R_HAT_MIN):
    """Vectorised window statistics. V: (L, m) q_c values (L >= W + 1); qbar: (L,) mean Q_max per value.
    Returns (E, r_hat, R2max) for the windows ending at V[W:], each of length L - W. r_hat is 0 below the floor;
    R2max is NaN where not computed (below the floor or r_hat < r_gate)."""
    U = np.diff(V, axis=0)                              # (L - 1, m)
    n = len(U) - W + 1                                  # windows of W increments
    s0 = np.einsum("jm,jm->j", U, U)
    s1 = np.zeros_like(s0); s1[1:] = np.einsum("jm,jm->j", U[1:], U[:-1])
    s2 = np.zeros_like(s0); s2[2:] = np.einsum("jm,jm->j", U[2:], U[:-2])
    E = _swv(s0, W).sum(1)
    x11 = _swv(s0[1:], W - 2)[:n].sum(1)
    x22 = _swv(s0, W - 2)[:n].sum(1)
    x12 = _swv(s1[1:], W - 2)[:n].sum(1)
    x1y = _swv(s1[2:], W - 2)[:n].sum(1)
    x2y = _swv(s2[2:], W - 2)[:n].sum(1)
    floor = W * m * (eps * qbar[W:]) ** 2
    live = (E >= floor) & (E > 0)
    rh = np.zeros(n)
    R2 = np.full(n, np.nan)
    if live.any():
        i = np.flatnonzero(live)
        G = np.stack([np.stack([x11[i], x12[i]], -1), np.stack([x12[i], x22[i]], -1)], -2)
        b = np.stack([x1y[i], x2y[i]], -1)
        with np.errstate(all="ignore"):
            c = np.einsum("nij,nj->ni", np.linalg.pinv(G, rcond=1e-10), b)
        rh[i] = _radius(c[:, 0], c[:, 1])
        j = i[rh[i] >= r_gate]
        if len(j):
            Uw = _swv(U, (W, m))[:, 0][j]              # (n_sel, W, m)
            R2[j] = _r2(Uw, E[j])
    return E, rh, R2


def block_flags(V, qbar, m, r2_min=R2_MIN, r_hat_min=R_HAT_MIN, eps=EPS):
    E, rh, R2 = block_stats(V, qbar, m, eps, r_gate=r_hat_min)
    with np.errstate(invalid="ignore"):
        return (rh >= r_hat_min) & (np.nan_to_num(R2, nan=-1.0) >= r2_min)


class OscDetector:
    """Online detector. update(q_c, qmax) once per tick (q_c,t = q_t - d_t). Ticks are evaluated in blocks; n_osc and
    n_osc_ticks evaluate what is pending before they are read; state_dict() carries the pending ticks."""

    def __init__(self, m: int, r2_min: float = R2_MIN, r_hat_min: float = R_HAT_MIN, eps: float = EPS):
        self.m, self.r2_min, self.r_hat_min, self.eps = m, r2_min, r_hat_min, eps
        self._V = np.zeros((BLOCK + W + 1, m))          # carry (last W values) + pending ticks
        self._Q = np.zeros((BLOCK + W + 1, m))          # Q_max rows (mean taken per block)
        self._len = 0                                  # values held (carry + pending)
        self._carry = 0                                # of which already evaluated (<= W)
        self._seen = 0                                 # values seen in total
        self.in_event = False
        self._n_osc = 0
        self._n_ticks = 0

    def update(self, q_c, qmax) -> None:
        self._V[self._len] = q_c
        self._Q[self._len] = qmax
        self._len += 1
        self._seen += 1
        if self._len == len(self._V):
            self.flush()

    def flush(self) -> None:
        if self._len <= self._carry:
            return
        L = self._len
        if L >= W + 1:
            f = block_flags(self._V[:L], self._Q[:L].mean(1), self.m, self.r2_min, self.r_hat_min, self.eps)
            new = L - max(self._carry, W)              # windows not evaluated before (ending at values >= W)
            f = f[len(f) - new:] if new > 0 else f[:0]
            if len(f):
                starts = int(np.sum(f[1:] & ~f[:-1])) + int(f[0] and not self.in_event)
                self._n_osc += starts
                self._n_ticks += int(f.sum())
                self.in_event = bool(f[-1])
        keep = min(L, W)
        self._V[:keep] = self._V[L - keep:L].copy()
        self._Q[:keep] = self._Q[L - keep:L].copy()
        self._len = self._carry = keep

    @property
    def n_osc(self) -> int:
        self.flush()
        return self._n_osc

    @property
    def n_osc_ticks(self) -> int:
        self.flush()
        return self._n_ticks

    def state_dict(self) -> dict:
        self.flush()
        return {"V": self._V[:self._len].copy(), "Q": self._Q[:self._len].copy(), "seen": int(self._seen),
                "in_event": bool(self.in_event), "n_osc": int(self._n_osc), "n_osc_ticks": int(self._n_ticks)}

    def load_state_dict(self, s) -> None:
        V = np.array(s["V"], float).reshape(-1, self.m)
        self._len = self._carry = len(V)
        self._V[:self._len] = V
        self._Q[:self._len] = np.array(s["Q"], float).reshape(-1, self.m)
        self._seen = int(s["seen"])
        self.in_event = bool(s["in_event"])
        self._n_osc, self._n_ticks = int(s["n_osc"]), int(s["n_osc_ticks"])


# ------------------------------------------------------------------ reference (per window, slow) and offline helpers
def ar2_radius(U: np.ndarray) -> float:
    """Largest root modulus of the pooled AR(2) fit u_k+1 = c1 u_k + c2 u_k-1 (U: (W, m), oldest first)."""
    y, x1, x2 = U[2:].ravel(), U[1:-1].ravel(), U[:-2].ravel()
    G = np.array([[x1 @ x1, x1 @ x2], [x1 @ x2, x2 @ x2]])
    if G[0, 0] + G[1, 1] <= 0.0:
        return 0.0
    with np.errstate(all="ignore"):
        c = np.linalg.pinv(G, rcond=1e-10) @ np.array([x1 @ y, x2 @ y])
    return float(_radius(np.array(c[0]), np.array(c[1])))


def window_stats(U: np.ndarray, C=_C, S=_S, GINV=_GINV):
    """Reference for one window. U: (W, m) increments, oldest first -> (E, R2max, r_hat)."""
    E = float(np.sum(U * U))
    if E <= 0.0:
        return 0.0, 0.0, 0.0
    P, Q = C.T @ U, S.T @ U
    expl = (GINV[:, 0, 0, None] * P * P + 2 * GINV[:, 0, 1, None] * P * Q + GINV[:, 1, 1, None] * Q * Q).sum(1)
    return E, float(expl.max() / E), ar2_radius(U)


def reference_flags(qc, qmax, m, r2_min=R2_MIN, r_hat_min=R_HAT_MIN, eps=EPS):
    """Per-tick flags by the reference window_stats (slow; tests and the speed check only)."""
    qc = np.asarray(qc, float); qbar = np.asarray(qmax, float).reshape(len(qc), -1).mean(1)
    U = np.diff(qc, axis=0); f = np.zeros(len(qc), bool)
    for t in range(W, len(qc)):
        E, r2, rh = window_stats(U[t - W:t])
        f[t] = E >= W * m * (eps * qbar[t]) ** 2 and E > 0 and rh >= r_hat_min and r2 >= r2_min
    return f


def trace_stats(qc: np.ndarray, qmax: np.ndarray, r_gate: float = 0.9):
    """Offline (E, r_hat, R2max) per tick (NaN before W + 1), R2 computed where r_hat >= r_gate (for sweeps)."""
    qc = np.asarray(qc, float); m = qc.shape[1]
    qbar = np.asarray(qmax, float).reshape(len(qc), -1).mean(1)
    out = np.full((len(qc), 3), np.nan)
    E, rh, R2 = block_stats(qc, qbar, m, r_gate=r_gate)
    out[W:, 0], out[W:, 1], out[W:, 2] = E, rh, R2
    return out


def count_events(stats: np.ndarray, m: int = 0, r2_min=R2_MIN, r_hat_min=R_HAT_MIN):
    """(n_osc, n_osc_ticks) from trace_stats output (the floor is already applied: r_hat = 0 below it)."""
    rh, R2 = stats[:, 1], stats[:, 2]
    with np.errstate(invalid="ignore"):
        osc = (np.nan_to_num(rh) >= r_hat_min) & (np.nan_to_num(R2, nan=-1.0) >= r2_min)
    starts = int(np.sum(osc[1:] & ~osc[:-1]) + (osc[0] if len(osc) else 0))
    return starts, int(osc.sum())
