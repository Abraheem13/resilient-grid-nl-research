"""B1: tuned IEEE-1547-type Volt/VAR droop, no OFO, no dither, full box (A6 §4.2; D-018 table; D-026).

    q_c,t+1 = q_c,t + gamma_r (f(V_t; V_c,t) - q_c,t),   q_t = clip(q_c,t, +-Q_max(t))
    f: piecewise linear through (V_c - d_s, +Q_max), (V_c - d_db, 0), (V_c + d_db, 0), (V_c + d_s, -Q_max)
    V_c,t = L_t + d_c                                  curve centre (D-026: d_c in RANGES)
    L_t+1 = clip(L_t + alpha (V_t - L_t), [V_C_ABS[0] - d_c, V_C_ABS[1] - d_c]),  alpha = 1 - exp(-dt / T_v),
            L_0 = v_ref; so V_c stays in V_C_ABS = 0.95..1.05 p.u. ABSOLUTE on every feeder (IEEE 1547 V_ref range,
            A3), whatever v_ref is (1.0 on case33bw, 1.025 on MV-rural)
            (autonomous V_ref adaptation: low-passed local voltage; T_v = inf -> alpha = 0 -> L = v_ref, off)

At d_c = 0 and T_v = inf the trajectory is bit-for-bit the pre-D-026 droop (test_droop_d026_reduces_bitwise).
Ranges: RANGES below is the ONE place they live (A3 may widen them, D-026); D_S_MAX and V_C_ABS are taken from it.
Ranges: A3_1547_ranges.md (secondary sources transcribing IEEE 1547-2018 Table 8; the standard itself not read):
d_s <= 0.18 widened by the D-026 rule; curve centre v_ref + d_c in 0.95..1.05 ABSOLUTE alone (D-028 §4.3: no
offset limit, so MV-rural with v_ref = 1.025 gets d_c in [-0.075, 0.025]); d_db, T_v, gamma_r unchanged.
Untuned reference: 0.92/0.98/1.02/1.08, gamma_r = 0.5 (A7), i.e. d_db = 0.02, d_s = 0.08, d_c = 0, T_v = inf.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# ------------------------------------------------------------------------------- tuning space (single source)
RANGES = {
    "d_db": (0.0, 0.03, "lin"),               # dead-band half-width (p.u.)
    "w_s": (0.01, 0.18, "lin"),               # d_s - d_db (p.u.); d_s <= D_S_MAX enforced by the conditional map (A3)
    "gamma_r": (0.05, 1.0, "log"),            # lag rate per minute
    "d_c": (0.95, 1.05, "lin_abs_centre"),    # curve centre v_ref + d_c uniform on [0.95, 1.05] p.u. ABSOLUTE (D-028)
    "T_v_s": ("inf_or_log", 300.0, 5000.0),   # V_ref adaptation time constant (s); u < 1/4 -> inf (R-25)
}
D_S_MAX = 0.18                                # IEEE 1547 sigma <= 0.18 (A3; replaces D-026's 0.10 by the widening rule)
V_C_ABS = tuple(RANGES["d_c"][:2])           # absolute curve-centre band (p.u.), both feeders
DT_S = 60.0                                   # one tick = 1 min
assert RANGES["w_s"][0] <= D_S_MAX - RANGES["d_db"][1], "ranges leave no admissible d_s"


def hyperparameter_space() -> dict:
    return dict(RANGES)


def d_c_interval(v_ref: float) -> tuple:
    """Admissible d_c for a feeder: the absolute band alone, V_C_ABS - v_ref (D-028 §4.3)."""
    return V_C_ABS[0] - v_ref, V_C_ABS[1] - v_ref


def hp_from_unit(u, *, v_ref: float) -> dict:
    """Map one Sobol point u in [0, 1)^5 (order of RANGES) to B1's hp on a feeder with reference v_ref (required:
    the curve-centre band is absolute). w_s is drawn on [w_lo, min(w_hi, D_S_MAX - d_db)] and d_c on d_c_interval(v_ref),
    so every point satisfies d_s <= D_S_MAX and 0.95 <= v_ref + d_c <= 1.05 (no trial is lost to a cap)."""
    u = np.asarray(u, float)
    if u.shape != (len(RANGES),):
        raise ValueError(f"B1 needs a {len(RANGES)}-dimensional point")
    lo, hi, _ = RANGES["d_db"]; d_db = lo + u[0] * (hi - lo)
    lo, hi, _ = RANGES["w_s"]; hi = min(hi, D_S_MAX - d_db); w = lo + u[1] * (hi - lo)
    lo, hi, _ = RANGES["gamma_r"]; g = math.exp(math.log(lo) + u[2] * (math.log(hi) - math.log(lo)))
    lo, hi = d_c_interval(float(v_ref)); d_c = lo + u[3] * (hi - lo)
    _, lo, hi = RANGES["T_v_s"]
    T_v = math.inf if u[4] < 0.25 else math.exp(math.log(lo) + (u[4] - 0.25) / 0.75 * (math.log(hi) - math.log(lo)))
    return {"d_db": d_db, "d_s": min(d_db + w, D_S_MAX), "gamma_r": g, "d_c": d_c, "T_v_s": T_v}


# ------------------------------------------------------------------------------- parameters
@dataclass(frozen=True)
class DroopParams:
    d_db: float
    d_s: float
    gamma_r: float
    v_ref: float
    d_c: float = 0.0
    T_v_s: float = math.inf

    def __post_init__(self):
        _, lo_t, hi_t = RANGES["T_v_s"]
        ok = (0 <= self.d_db < self.d_s <= D_S_MAX + 1e-15 and 0 < self.gamma_r <= 1
              and V_C_ABS[0] - 1e-12 <= self.v_ref + self.d_c <= V_C_ABS[1] + 1e-12
              and (math.isinf(self.T_v_s) or lo_t * (1 - 1e-12) <= self.T_v_s <= hi_t * (1 + 1e-12)))
        if not ok:
            raise ValueError(f"droop parameters outside A6 §4.2 / D-026 ranges: {self}")

    @property
    def alpha(self) -> float:
        return 0.0 if math.isinf(self.T_v_s) else 1.0 - math.exp(-DT_S / self.T_v_s)

    @property
    def stateless(self) -> bool:
        return self.d_c == 0.0 and math.isinf(self.T_v_s)


# ------------------------------------------------------------------------------- curve and steps
def curve(v: np.ndarray, qmax: np.ndarray, P: DroopParams, centre=None) -> np.ndarray:
    dv = np.asarray(v) - (P.v_ref if centre is None else centre)
    k = qmax / (P.d_s - P.d_db)
    q = np.where(dv < -P.d_db, k * (-P.d_db - dv), np.where(dv > P.d_db, -k * (dv - P.d_db), 0.0))
    return np.clip(q, -qmax, qmax)


class Droop:
    """Stateful B1 controller (D-026): holds the adapted reference L (m floats) for the checkpoint."""

    def __init__(self, P: DroopParams, m: int):
        self.P = P
        self.L = np.full(m, float(P.v_ref))

    def centre(self) -> np.ndarray:
        return self.L + self.P.d_c

    def step(self, q_c: np.ndarray, v: np.ndarray, qmax_t: np.ndarray) -> np.ndarray:
        P = self.P
        if P.stateless:                                     # pre-D-026 path, bit for bit
            return q_c + P.gamma_r * (curve(v, qmax_t, P) - q_c)
        out = q_c + P.gamma_r * (curve(v, qmax_t, P, self.centre()) - q_c)
        a = P.alpha
        if a > 0.0:
            self.L = np.clip(self.L + a * (np.asarray(v, float) - self.L), V_C_ABS[0] - P.d_c, V_C_ABS[1] - P.d_c)
        return out

    def state_dict(self) -> dict:
        return {"L": self.L.copy()}

    def load_state_dict(self, s) -> None:
        if s and "L" in s:
            self.L = np.asarray(s["L"], float).copy()


def step(q_c: np.ndarray, v: np.ndarray, qmax_t: np.ndarray, P) -> np.ndarray:
    """P: DroopParams (stateless only) or a Droop controller (updates its own reference state)."""
    if isinstance(P, Droop):
        return P.step(q_c, v, qmax_t)
    if not P.stateless:
        raise ValueError("a droop with d_c != 0 or finite T_v needs the stateful Droop controller")
    return q_c + P.gamma_r * (curve(v, qmax_t, P) - q_c)


def applied(q_c: np.ndarray, qmax_t: np.ndarray) -> np.ndarray:
    return np.clip(q_c, -qmax_t, qmax_t)


# ------------------------------------------------------------------------------- admissibility screens
def _slope_sets(k: np.ndarray, patterns: bool):
    m = len(k)
    if not patterns:
        return [k]
    return [k * np.array([(i >> j) & 1 for j in range(m)], float) for i in range(2 ** m)]   # all 2^m, incl. 0


def admissible(vertices: np.ndarray, qmax: np.ndarray, P: DroopParams, patterns: bool = True) -> bool:
    """A6 §4.2 screen (T_v = inf): max_v ||(1 - g) I - g K_S X_v||_2 < 1 over EVERY dead-band pattern
    K_S = diag(k_i s_i), s in {0, 1}^m (default, D-028 §4.2). patterns=False is the pre-D-028 full-slope check only."""
    k = qmax / (P.d_s - P.d_db); m = len(k); g = P.gamma_r
    I = np.eye(m)
    return max(np.linalg.norm((1 - g) * I - g * (ks[:, None] * Xv), 2)
               for ks in _slope_sets(k, patterns) for Xv in vertices) < 1.0


def augmented(Xv: np.ndarray, ks: np.ndarray, g: float, a: float) -> np.ndarray:
    """Incremental map of (q_c, L) in the linear region, V = X q_c + w:
       q_c+ = ((1-g) I - g K X) q_c + g K L,   L+ = a X q_c + (1 - a) L."""
    m = len(ks); I = np.eye(m); KX = ks[:, None] * Xv
    return np.block([[(1 - g) * I - g * KX, g * np.diag(ks)], [a * Xv, (1 - a) * I]])


C_GRID = np.geomspace(1e-3, 1e3, 61)


def admissible_adaptive(vertices: np.ndarray, qmax: np.ndarray, P: DroopParams, patterns: bool = True,
                        c_grid: np.ndarray = C_GRID, chunk: int = 2048):
    """D-026 screen for T_v < inf: there is ONE scale c > 0 (from a fixed grid) with
    max_v ||D_c A_v D_c^-1||_2 < 1, D_c = diag(I_m, c I_m). This is a contraction of (q_c, L) in a fixed weighted norm
    uniformly over the hull (time-varying X allowed); the curve saturation, the q clip and the L clip are
    non-expansive in that norm (component-wise / block-scaled). Returns (ok, c or None). At T_v = inf it is the
    original screen (L is then not a state)."""
    if math.isinf(P.T_v_s):
        return admissible(vertices, qmax, P, patterns), None
    k = qmax / (P.d_s - P.d_db); g = P.gamma_r; a = P.alpha; m = len(k)
    As = np.array([augmented(Xv, ks, g, a) for ks in _slope_sets(k, patterns) for Xv in vertices])
    for c in c_grid:
        d = np.r_[np.ones(m), np.full(m, c)]
        sc = d[:, None] / d[None, :]
        if all(np.linalg.norm(As[i:i + chunk] * sc[None], 2, axis=(1, 2)).max() < 1.0      # early exit per c
               for i in range(0, len(As), chunk)):
            return True, float(c)
    return False, None
