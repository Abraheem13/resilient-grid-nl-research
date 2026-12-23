"""Per-run metrics of the pre-registration (A1 v2.3 §A9, aggregation rule; §A10.2 item 1; D-020), owner A5.

Inputs are per-tick arrays of ONE closed-loop run and of the two reference runs on the SAME CRN triple
(feeder, cell, draw, seed): the arm, U1 (superscript "orc") and B_nc (superscript "nc"). Nothing here reads a file
or an arm: the caller passes arrays (from the runner's per-day traces after the freeze, or from A5's G2 pickles).

Definitions (A1 §A9, verbatim where possible)
  c(t)   = 1/2 sum_{i in DER} (V_i(t) - v_ref)^2 + 1/2 rho ||q(t)||^2, v_ref per feeder (D-023 P-2)  per-tick cost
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
  33-i masks  J_exc and J_ss exclude [t0, t0 + 360) of every mixture visit (A6_tuning_schedules.md §2, D-022);
              J_mix (S3) = per-window mean of x_e over the visits' [t0, t0 + W) windows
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
def v_ref_for(feeder: str) -> float:
    """D-023 P-2: v_ref per feeder from prereg/thresholds.yaml (controller.v_ref); no silent default."""
    import pathlib
    import yaml
    th = yaml.safe_load((pathlib.Path(__file__).resolve().parents[3] / "prereg" / "thresholds.yaml").read_text())
    vr = th["controller"]["v_ref"]
    if feeder not in vr:
        raise SpecGapError(f"no v_ref for feeder {feeder!r} in thresholds.yaml")
    return float(vr[feeder])


def tick_cost(v_der: np.ndarray, q: np.ndarray, rho: float, v_ref: float) -> np.ndarray:
    """c(t) = 1/2 sum_DER (V_i - v_ref)^2 + 1/2 rho ||q||^2 (D-023 P-2: v_ref per feeder, `v_ref_for`; REQUIRED, no
    default). Arrays (n, m): DER voltage magnitudes on AC truth (p.u.) and applied q (the controller's units)."""
    if v_ref is None:
        raise SpecGapError("v_ref is required (D-023 P-2): use v_ref_for(feeder)")
    v_der = np.asarray(v_der, float); q = np.asarray(q, float)
    if v_der.shape != q.shape or v_der.ndim != 2:
        raise ValueError("v_der and q must both be (n_ticks, m)")
    return 0.5 * ((v_der - v_ref) ** 2).sum(1) + 0.5 * float(rho) * (q ** 2).sum(1)


def tick_violation(v_bus: np.ndarray, band: float = BAND) -> tuple[np.ndarray, np.ndarray]:
    """(VM flag, v(t)) from ALL bus voltage magnitudes (n, n_bus). The definition is over all buses, not DER buses."""
    dev = np.maximum(0.0, np.abs(np.asarray(v_bus, float) - 1.0) - band)
    return dev.max(1) > 0, dev.sum(1)


def cost_from_trace(trace: dict, rho: float, v_ref: float) -> np.ndarray:
    """c(t) from a runner trace (keys 'v_true' = DER voltages on AC truth, 'q' = applied q)."""
    for k in ("v_true", "q"):
        if k not in trace:
            raise SpecGapError(f"trace has no {k!r}")
    return tick_cost(trace["v_true"], trace["q"], rho, v_ref)


TRACE_VM_KEY, TRACE_VINT_KEY = "vm_flag", "v_int"    # the runner's per-tick keys (run_one.TRACE_KEYS; wave 3)


def violation_from_trace(trace: dict, band: float = BAND):
    """(VM, v) from a runner trace. Preferred: the runner's per-tick 'vm_flag' (bool) and 'v_int' (p.u., the A1 §A9
    sum over ALL energised buses, computed on AC truth after the applied q, the same tick as c(t)). Fallback:
    all-bus |V| in 'v_bus'. The DER-only 'v_true' is NOT a substitute."""
    if TRACE_VM_KEY in trace and TRACE_VINT_KEY in trace:
        vm = np.asarray(trace[TRACE_VM_KEY], bool); vi = np.asarray(trace[TRACE_VINT_KEY], float)
        if vm.shape != vi.shape or np.any(vi < 0) or np.any(vm != (vi > 0)):
            raise SpecGapError("vm_flag must equal (v_int > 0) tick by tick, v_int >= 0, same length")
        return vm, vi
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
    kind: str               # 'switch' | 'event' | 'mix_visit'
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


NEAR_END_MIN = 180          # A7 m-1, m-2: 3 h after an interval end (descriptive only)


def _ends(entries):
    return sorted((int(e["t"]), int(e.get("end", e["t"]))) for e in entries)


def back_to_back_count(entries, gap: int = NEAR_END_MIN) -> int:
    """A7 m-1: number of entries starting < `gap` min after the previous entry's interval end (descriptive)."""
    iv = _ends(entries); n = 0
    for (t0, e0), (t1, _) in zip(iv, iv[1:]):
        n += 0 <= t1 - e0 < gap
    return int(n)


def background_near_entry_share(entries, n_ticks: int, W: int = W_MIN, h: int = NEAR_END_MIN) -> float:
    """A7 m-2: share of MV-mix background ticks lying within `h` min after an entry end (return-to-base or repair
    transients counted as background; descriptive)."""
    bg = background_mask(entries, n_ticks, W)
    near = np.zeros(n_ticks, bool)
    for t, e in _ends(entries):
        end = max(e, t + W); near[min(end, n_ticks):min(end + h, n_ticks)] = True
    return float((bg & near).sum() / bg.sum()) if bg.any() else float("nan")


MIX_MASK = 360              # 33-i: [t0, t0 + 360) of every mixture visit is masked (A6_tuning_schedules.md §2, D-022)


def mix_mask(entries, n_ticks: int) -> np.ndarray:
    """33-i tick mask: True = kept. Every 'mix_visit' entry removes [t, mask_end) (the schedule's own mask_end, which
    is t0 + 360: the 4-h visit plus a 2-h tail; falls back to t + MIX_MASK). Only visits actually drawn exist as
    entries, so blocks without a visit (100 redraws) mask nothing (D-022 item 2)."""
    m = np.ones(n_ticks, bool)
    for e in entries:
        if e.get("kind") != "mix_visit":
            continue
        t = int(e["t"]); m[t:min(int(e.get("mask_end", t + MIX_MASK)), n_ticks)] = False
    return m


def steady_state_run(c, mask: np.ndarray | None = None, frac: float = SS_FRAC) -> float:
    """33-i J_ss (A5 issue P-15 reading (a)): the run is one visit of the base configuration, so J_ss is the mean c over
    the last 50 % of the run, masked ticks excluded."""
    c = np.asarray(c, float); n = len(c); keep = np.zeros(n, bool); keep[n - int(np.ceil(frac * n)):] = True
    if mask is not None:
        keep &= mask
    return float(c[keep].mean()) if keep.any() else float("nan")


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
    "33-i": ("J_exc", "mix_mask"),          # whole run minus the 33-i masks; J_mix / J_ss from the mixture visits
    "33-ii": ("J_exc_W", dict(kind="switch")),
    "33-ii-T5": ("J_exc_W", dict(kind="switch", label_prefix="T5")),
    "33-iii": ("J_post", dict(kind="event")),
    "MV-mix:iii": ("J_post", dict(kind="event", family="iii")),
    "MV-mix:ii": ("J_exc_W", dict(kind="switch", family="ii")),
    "MV-mix:background": ("J_exc", "background"),
}


def cell_windows(cell: str, entries, n_ticks: int, W: int = W_MIN):
    name, sel = ENDPOINTS[cell]
    if sel is None or sel in ("background", "mix_mask"):
        return name, None
    return name, windows_from_entries(entries, n_ticks, W, **sel)


def run_metrics(cell: str, entries, c, c_orc, c_nc, vm_flag=None, v_int=None, box_change=None, W: int = W_MIN) -> dict:
    """Every §A9 metric of one run for its cell. Per-window arrays are kept for the statistics (stats.py)."""
    n = len(c)
    name, wins = cell_windows(cell, entries, n, W)
    out = dict(cell=cell, endpoint=name, n_ticks=n)
    if wins is None:
        sel = ENDPOINTS[cell][1]
        mask = background_mask(entries, n, W) if sel == "background" else mix_mask(entries, n) if sel == "mix_mask" else None
        out["primary"] = j_exc_run(c, c_orc, c_nc, mask)
        out["x_window"] = np.array([out["primary"]])
        out["ratio_of_sums"] = out["primary"]
        out["n_windows"] = 0
        out["n_masked"] = 0 if mask is None else int((~mask).sum())
        if vm_flag is not None:
            out["VM_run"] = int(np.asarray(vm_flag, bool)[mask if mask is not None else slice(None)].sum())
        if v_int is not None:
            out["VI_run"] = float(np.asarray(v_int, float)[mask if mask is not None else slice(None)].sum())
        # D-027 §1: day-level sums for the block bootstraps and the per-day VM unit (A8 table `days.csv`, proposed)
        keep = np.ones(n, bool) if mask is None else mask
        nd = n // 1440
        def per_day(x):
            x = np.where(keep, np.asarray(x, float), 0.0)[: nd * 1440]
            return x.reshape(nd, 1440).sum(1)
        out["day_num"] = per_day(np.asarray(c, float) - np.asarray(c_orc, float))   # sum (c - c^orc) over kept ticks
        out["day_den"] = per_day(c_nc)                                               # sum c^nc over kept ticks
        out["day_kept"] = per_day(np.ones(n))
        if vm_flag is not None:
            out["day_VM"] = per_day(np.asarray(vm_flag, bool))
        if v_int is not None:
            out["day_VI"] = per_day(v_int)
        if sel == "background":                                  # A7 m-1, m-2: descriptive counts only
            out["n_back_to_back"] = back_to_back_count(entries)
            out["background_share_near_entry_end"] = background_near_entry_share(entries, n, W)
        if sel == "mix_mask":                                    # 33-i secondaries S3 (J_mix) and S4 (J_ss)
            out["J_ss"] = steady_state_run(c, mask)
            mw = windows_from_entries(entries, n, W, kind="mix_visit")
            out["n_mix_visits"] = len(mw)
            out["x_mix"] = window_excess(c, c_orc, c_nc, mw) if mw else np.zeros(0)
            out["J_mix"] = float(out["x_mix"].mean()) if mw else float("nan")
            out["J_mix_ratio_of_sums"] = ratio_of_sums(c, c_orc, c_nc, mw)
            if vm_flag is not None and mw:
                out["VM_mix_window"] = vm_per_window(vm_flag, mw)
            if v_int is not None and mw:
                out["VI_mix_window"] = vi_per_window(v_int, mw)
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
