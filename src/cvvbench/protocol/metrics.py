"""Per-run metrics of the pre-registration (A1 v2.3 §A9, aggregation rule; §A10.2 item 1; D-020), owner A5.

Inputs are per-tick arrays of ONE closed-loop run and of the two reference runs on the SAME CRN triple
(feeder, cell, draw, seed): the arm, U1 (superscript "orc") and B_nc (superscript "nc"). Nothing here reads a file
or an arm: the caller passes arrays (from the runner's per-day traces after the freeze, or from A5's G2 pickles).

Definitions (A1 §A9, verbatim where possible)
  c(t)   = 1/2 sum_{i in DER} (V_i(t) - v_ref)^2 + 1/2 rho ||q(t)||^2                       per-tick cost on AC truth
  v(t)   = sum_{i in all buses} max(0, |V_i(t) - 1| - 0.05)                                 per-tick violation (p.u.)
  VM(t)  = [max_i dev_i(t) > 0]                                                             violation-minute flag
  W-window e = [t_e, t_e + W), W = 120 min, clipped to the run
  window excess   x_e = 100 * sum_{t in W_e} (c - c^orc) / J^nc_W,  J^nc_W = sum_{t in W_e} c^nc          (% J_nc)
  J_exc in W / J_post / J_rev = per-window MEAN of x_e over the cell's windows (aggregation rule, FR Gate 3 item 1);
                                the ratio of sums 100 * sum_e sum_W (c - c^orc) / sum_e J^nc_W is the secondary
  J_exc (whole run) = 100 * (sum c - sum c^orc) / sum c^nc                                (33-i, MV-mix background)
  VM_W, VI_W  per window: #{t in W_e : VM(t)} and sum_{t in W_e} v(t) (dt = 1 min)
  T_eps (S2)  min tau >= 0 with 15-min trailing mean cbar(t_e + tau) <= (1 + eps) cbar^orc(t_e + tau) + eps_abs,
              eps = 0.10, eps_abs = 0.1 % of the mean per-tick c^nc; censored at min(W, visit end)
  J_ss (S4)   mean c over the last 50 % of each visit
  n_box (D5)  number of ticks with the box_change flag (D-018; reported, outside the certificate)

Every value is a plain float/ndarray in % J_nc where it is a cost ratio; VM and VI are counts / p.u.·min.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

BAND = 0.05                 # violation band 0.95-1.05 p.u. (A1 §A9, declared)
W_MIN = 120                 # W = 2 h
EPS_LAT = 0.10              # S2 epsilon
EPS_ABS_FRAC = 1e-3         # S2 epsilon_abs = 0.1 % of the mean per-tick c^nc
LAT_TRAIL = 15              # S2 trailing-mean length (min)
SS_FRAC = 0.5               # S4: last 50 % of each visit


class SpecGapError(ValueError):
    """An input the pre-registered definition needs is not in the trace; raised instead of a silent substitute."""


# ----------------------------------------------------------------------------------------------- per-tick quantities
def tick_cost(v_der: np.ndarray, q: np.ndarray, rho: float, v_ref: float = 1.0) -> np.ndarray:
    """c(t) for arrays (n, m): DER voltage magnitudes on AC truth (p.u.) and applied q (the controller's units)."""
    v_der = np.asarray(v_der, float); q = np.asarray(q, float)
    if v_der.shape != q.shape or v_der.ndim != 2:
        raise ValueError("v_der and q must both be (n_ticks, m)")
    return 0.5 * ((v_der - v_ref) ** 2).sum(1) + 0.5 * float(rho) * (q ** 2).sum(1)


def tick_violation(v_bus: np.ndarray, band: float = BAND) -> tuple[np.ndarray, np.ndarray]:
    """(VM flag, v(t)) from ALL bus voltage magnitudes (n, n_bus). The definition is over all buses, not DER buses."""
    dev = np.maximum(0.0, np.abs(np.asarray(v_bus, float) - 1.0) - band)
    return dev.max(1) > 0, dev.sum(1)


def cost_from_trace(trace: dict, rho: float, v_ref: float = 1.0) -> np.ndarray:
    """c(t) from a runner trace (keys 'v_true' = DER voltages on AC truth, 'q' = applied q)."""
    for k in ("v_true", "q"):
        if k not in trace:
            raise SpecGapError(f"trace has no {k!r}")
    return tick_cost(trace["v_true"], trace["q"], rho, v_ref)


def violation_from_trace(trace: dict, band: float = BAND):
    """(VM, v) from a runner trace. Needs every bus voltage ('v_bus'); the DER-only 'v_true' is NOT a substitute."""
    if "v_bus" not in trace:
        raise SpecGapError("A1 §A9 defines v(t) over all buses; the trace carries DER voltages only ('v_true'). "
                           "The runner must store all-bus |V| (or v(t) and the VM flag) per tick (A5 issue P-1).")
    return tick_violation(trace["v_bus"], band)


# --------------------------------------------------------------------------------------------------------- windows
@dataclass(frozen=True)
class Window:
    t: int                  # onset tick
    stop: int               # t + W, clipped to the run (exclusive)
    visit_end: int          # end of the visit (schedule entry 'end'), clipped to the run
    kind: str               # 'switch' | 'event'
    family: str             # 'ii' | 'iii'
    first: bool             # first occurrence of the configuration in the draw
    cfg: int
    label: str = ""


def windows_from_entries(entries, n_ticks: int, W: int = W_MIN, *, kind: str | None = None, family: str | None = None,
                         first: bool | None = None, label_prefix: str | None = None) -> list[Window]:
    """W-windows of a schedule's entries (data.schedules.Schedule.entries), optionally filtered."""
    out = []
    for e in entries:
        if kind is not None and e["kind"] != kind:
            continue
        if family is not None and e.get("family") != family:
            continue
        if first is not None and bool(e.get("first")) != first:
            continue
        if label_prefix is not None and not str(e.get("label", "")).startswith(label_prefix):
            continue
        t = int(e["t"])
        if t >= n_ticks:
            continue
        out.append(Window(t=t, stop=min(t + W, n_ticks), visit_end=min(int(e.get("end", t + W)), n_ticks),
                          kind=str(e["kind"]), family=str(e.get("family", "")), first=bool(e.get("first", False)),
                          cfg=int(e.get("cfg", -1)), label=str(e.get("label", ""))))
    return out


def window_sum(x: np.ndarray, windows) -> np.ndarray:
    cs = np.concatenate([[0.0], np.cumsum(np.asarray(x, float))])
    return np.array([cs[w.stop] - cs[w.t] for w in windows], float)


def window_excess(c, c_orc, c_nc, windows) -> np.ndarray:
    """x_e = 100 * sum_W (c - c^orc) / sum_W c^nc, one value per window (% J_nc)."""
    jnc = window_sum(c_nc, windows)
    if np.any(jnc <= 0):
        raise ValueError("J^nc_W must be positive in every window")
    return 100.0 * (window_sum(c, windows) - window_sum(c_orc, windows)) / jnc


def per_window_mean(c, c_orc, c_nc, windows) -> float:
    """Primary W-window endpoint (aggregation rule): mean over windows of x_e."""
    if not windows:
        return float("nan")
    return float(window_excess(c, c_orc, c_nc, windows).mean())


def ratio_of_sums(c, c_orc, c_nc, windows) -> float:
    """Secondary: 100 * sum_e sum_W (c - c^orc) / sum_e J^nc_W."""
    if not windows:
        return float("nan")
    return float(100.0 * (window_sum(c, windows).sum() - window_sum(c_orc, windows).sum()) / window_sum(c_nc, windows).sum())


def j_exc_run(c, c_orc, c_nc, mask: np.ndarray | None = None) -> float:
    """P4 whole run (or over a tick mask, e.g. MV-mix background): 100 (sum c - sum c^orc) / sum c^nc."""
    c, c_orc, c_nc = (np.asarray(a, float) for a in (c, c_orc, c_nc))
    if mask is not None:
        c, c_orc, c_nc = c[mask], c_orc[mask], c_nc[mask]
    return float(100.0 * (c.sum() - c_orc.sum()) / c_nc.sum())


def background_mask(entries, n_ticks: int, W: int = W_MIN) -> np.ndarray:
    """Ticks outside every entry's [t, max(end, t + W)) (MV-mix background; A5 issue P-4 asks A1 to confirm)."""
    m = np.ones(n_ticks, bool)
    for e in entries:
        t = int(e["t"]); m[t:min(max(int(e.get("end", t)), t + W), n_ticks)] = False
    return m


def vm_per_window(vm_flag, windows) -> np.ndarray:
    return window_sum(np.asarray(vm_flag, float), windows)


def vi_per_window(v_int, windows) -> np.ndarray:
    return window_sum(v_int, windows)


def trailing_mean(x: np.ndarray, L: int = LAT_TRAIL) -> np.ndarray:
    """Mean of x[t-L+1 .. t] (shorter at the start of the run)."""
    cs = np.concatenate([[0.0], np.cumsum(np.asarray(x, float))])
    t = np.arange(1, len(x) + 1); lo = np.maximum(0, t - L)
    return (cs[t] - cs[lo]) / (t - lo)


def revisit_latency(c, c_orc, c_nc, windows, eps: float = EPS_LAT, eps_abs_frac: float = EPS_ABS_FRAC,
                    L: int = LAT_TRAIL) -> tuple[np.ndarray, np.ndarray]:
    """S2 T_eps per window: (tau in minutes, censored flag). Censored windows return the censoring time."""
    cb, cbo = trailing_mean(c, L), trailing_mean(c_orc, L)
    eps_abs = eps_abs_frac * float(np.mean(c_nc))
    tau = np.zeros(len(windows)); cens = np.zeros(len(windows), bool)
    for j, w in enumerate(windows):
        end = min(w.stop, w.visit_end)
        ok = np.flatnonzero(cb[w.t:end] <= (1 + eps) * cbo[w.t:end] + eps_abs)
        if ok.size:
            tau[j] = float(ok[0])
        else:
            tau[j] = float(end - w.t); cens[j] = True
    return tau, cens


def steady_state_cost(c, windows, frac: float = SS_FRAC) -> np.ndarray:
    """S4 J_ss per visit: mean c over the last 50 % of [t, visit_end)."""
    c = np.asarray(c, float); out = []
    for w in windows:
        n = w.visit_end - w.t
        if n <= 0:
            out.append(np.nan); continue
        out.append(float(c[w.visit_end - max(1, int(np.ceil(frac * n))):w.visit_end].mean()))
    return np.array(out)


# --------------------------------------------------------------------------------------- cell endpoints (§A10.2 1)
ENDPOINTS = {
    # cell: (name, window selector or None for the whole run)
    "33-i": ("J_exc", None),
    "33-ii": ("J_exc_W", dict(kind="switch")),
    "33-ii-T5": ("J_exc_W", dict(kind="switch", label_prefix="T5")),
    "33-iii": ("J_post", dict(kind="event")),
    "MV-mix:iii": ("J_post", dict(kind="event", family="iii")),
    "MV-mix:ii": ("J_exc_W", dict(kind="switch", family="ii")),
    "MV-mix:background": ("J_exc", "background"),
}


def cell_windows(cell: str, entries, n_ticks: int, W: int = W_MIN):
    name, sel = ENDPOINTS[cell]
    if sel is None or sel == "background":
        return name, None
    return name, windows_from_entries(entries, n_ticks, W, **sel)


def run_metrics(cell: str, entries, c, c_orc, c_nc, vm_flag=None, v_int=None, box_change=None, W: int = W_MIN) -> dict:
    """Every §A9 metric of one run for its cell. Per-window arrays are kept for the statistics (stats.py)."""
    n = len(c)
    name, wins = cell_windows(cell, entries, n, W)
    out = dict(cell=cell, endpoint=name, n_ticks=n)
    if wins is None:
        mask = background_mask(entries, n, W) if ENDPOINTS[cell][1] == "background" else None
        out["primary"] = j_exc_run(c, c_orc, c_nc, mask)
        out["x_window"] = np.array([out["primary"]])
        out["ratio_of_sums"] = out["primary"]
        out["n_windows"] = 0
    else:
        out["x_window"] = window_excess(c, c_orc, c_nc, wins) if wins else np.zeros(0)
        out["primary"] = float(out["x_window"].mean()) if wins else float("nan")
        out["ratio_of_sums"] = ratio_of_sums(c, c_orc, c_nc, wins)
        out["n_windows"] = len(wins)
        rep = [w for w in wins if not w.first]
        out["J_rev"] = per_window_mean(c, c_orc, c_nc, rep) if rep else float("nan")
        tau, cens = revisit_latency(c, c_orc, c_nc, rep) if rep else (np.zeros(0), np.zeros(0, bool))
        out["T_eps"] = tau; out["T_eps_censored_fraction"] = float(cens.mean()) if rep else float("nan")
        out["J_ss"] = steady_state_cost(c, wins)
        if vm_flag is not None:
            out["VM_window"] = vm_per_window(vm_flag, wins); out["VM_W"] = float(out["VM_window"].mean())
        if v_int is not None:
            out["VI_window"] = vi_per_window(v_int, wins); out["VI_W"] = float(out["VI_window"].mean())
    if box_change is not None:
        out["n_box"] = int(np.asarray(box_change, bool).sum())
    return out
