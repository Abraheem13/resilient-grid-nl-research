"""Outcome-code mapping (A1 v2.3 §A4.5 null reasons, §A10.2 items 1-9, §A10.3 families, §A11 KR-2 overlay), owner A5.

Two layers, both fixed before any learner runs:
  1. Gate codes from the G2 ceilings (no learner involved): eligibility and the null reason per cell.
       eligible       = K0-active and per-window mean ceiling >= 0.5 % J_nc on the pre-declared unit
       N-V            = upper 95 % cluster-bootstrap CI of the ceiling below the floor
       N-V (marginal) = N-V, but the t-interval upper limit over the unit's configuration means is above the floor
       N-I            = K0 inactive (value not computed, or not shown to be below the floor);
                        "N-I + N-V" when K0 is inactive and the upper CI is below the floor
  2. Observed outcome of a K2 contrast (arm - comparator) from the pre-registered intervals (stats.intervals):
       L  lose:   95 % CI excludes 0 against the arm, or VM non-inferiority fails
       W  win:    per-window mean reduction >= 0.5 % J_nc AND >= 15 % of the comparator's excess over U1,
                  95 % CI excluding 0 in favour, VM non-inferior (and a VM reduction >= 1 where the VM ceiling >= 1)
       T  tie:    TOST, 90 % CI inside +-margin, AND the realised required margin <= margin (§A10.4 rule)
       inconclusive otherwise, or when the procedures of a 5-draw cell disagree (§A10.2 item 7)
     In a NON-eligible cell a W is never reported as a win: it becomes "exceeds prediction" (item 9), which must
     be audited (audit()) and is then reported as exploratory or as a defect.
Holm (§A10.3) is applied per family by `apply_family()`; a T or W whose Holm-adjusted p exceeds alpha becomes
"inconclusive". Sign convention: Delta = arm - comparator, costs in % J_nc, negative = the arm is better.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import stats as S

CODES = ("W", "T", "L", "inconclusive", "exceeds prediction")


# ------------------------------------------------------------------------------------------------- 1. gate codes
def eligible(k0_active: bool, ceiling_mean: float | None) -> bool:
    return bool(k0_active) and ceiling_mean is not None and float(ceiling_mean) >= S.FLOOR


def null_reason(k0_active: bool, ceiling: dict | None) -> str:
    """§A4.5 null reason from K0 and the unit's G2 ceiling dict (stats.g2_ceiling keys boot_hi, t_hi, mean)."""
    if not k0_active:
        if ceiling is None:
            return "N-I"
        return "N-I + N-V" if ceiling["boot_hi"] < S.FLOOR else "N-I (value not excluded)"
    if ceiling is None:
        raise ValueError("a K0-active cell needs its G2 ceiling")
    if ceiling["boot_hi"] < S.FLOOR:
        return "N-V (marginal)" if ceiling.get("t_hi", -np.inf) > S.FLOOR else "N-V"
    if ceiling["mean"] >= S.FLOOR:
        return "none (value exists and is identifiable)"
    # K0-active, mean below the floor, upper CI above it: no §A4.5 code; KR-2 makes the cell predicted-null.
    return "KR-2 (mean below floor; value not excluded)"


def kr2_predicted_null(ceiling_mean: float) -> bool:
    """KR-2 overlay: a cell whose re-run G2 ceiling is below the floor is predicted-null automatically."""
    return float(ceiling_mean) < S.FLOOR


def gate_table(cells: list) -> list:
    """cells: dicts with keys cell, k0_active, ceiling (dict or None), exploratory (bool, optional).
    Returns the rows with 'code', 'eligible' and 'in_F1' (exploratory sub-cells never enter F1, ruling Q-2)."""
    out = []
    for c in cells:
        ce = c.get("ceiling")
        el = eligible(c["k0_active"], None if ce is None else ce["mean"])
        out.append(dict(c, code=null_reason(c["k0_active"], ce), eligible=el, in_F1=el and not c.get("exploratory", False)))
    return out


# -------------------------------------------------------------------------------------------- 2. contrast outcomes
@dataclass
class Contrast:
    """One K2 contrast in one cell (arm vs comparator)."""
    cell: str
    contrast: str
    cost: list                       # stats.Interval per pre-registered procedure (Delta cost, % J_nc)
    comparator_excess: float         # comparator's per-window mean excess over U1 (% J_nc), evaluation runs
    vm: list | None = None           # stats.Interval per procedure for Delta VM (arm - B0), or None if NI not applicable
    vm_ceiling_ge1: bool = False     # cell's G2 VM ceiling >= 1 VM per event (then a win needs a VM reduction >= 1)
    eligible: bool = False
    exploratory: bool = False        # set E (OC-3): reported with unadjusted CIs, never confirmatory
    beats_every_arm_of_R: bool = False
    per_procedure: list = field(default_factory=list)
    code: str = ""
    flags: list = field(default_factory=list)


def _vm_ok(c: Contrast, k: int) -> bool:
    return True if c.vm is None else S.vm_noninferior(c.vm[k])


def _one(c: Contrast, k: int, margin: float) -> str:
    iv = c.cost[k]
    if iv.ci95[0] > 0 or not _vm_ok(c, k):
        return "L"
    red = -iv.estimate
    win = (red >= S.FLOOR and red >= S.DELTA_K2 * abs(c.comparator_excess) and iv.ci95[1] < 0 and _vm_ok(c, k)
           and (not c.vm_ceiling_ge1 or (c.vm is not None and c.vm[k].estimate <= -1.0)))
    if win:
        return "W"
    if S.tost(iv, margin) and S.required_margin(iv) <= margin:
        return "T"
    return "inconclusive"


def decide(c: Contrast) -> Contrast:
    """Fill c.per_procedure, c.code and c.flags (before Holm)."""
    if c.vm is not None and len(c.vm) != len(c.cost):
        raise ValueError("cost and VM need the same procedures")
    margin = S.tie_margin(c.comparator_excess)
    c.per_procedure = [_one(c, k, margin) for k in range(len(c.cost))]
    code = c.per_procedure[0] if len(set(c.per_procedure)) == 1 else "inconclusive"
    if len(set(c.per_procedure)) > 1:
        c.flags.append("procedures disagree (§A10.2 item 7)")
    if any(S.required_margin(iv) > margin for iv in c.cost):
        c.flags.append("required margin exceeds the tie margin (§A10.4 rule)")
    # §A10.2 item 9 triggers (point estimate of the first procedure for the gap; every procedure for the pattern)
    trig = []
    if all(p == "W" for p in c.per_procedure):
        trig.append("win pattern")
    if -c.cost[0].estimate > abs(c.comparator_excess):
        trig.append("gain exceeds the comparator-to-U1 gap")
    if c.beats_every_arm_of_R:
        trig.append("beats every arm of R")
    if trig and not c.eligible:
        c.flags.append("item 9 audit required: " + "; ".join(trig))
        if code != "L":
            code = "exceeds prediction"           # never 'W' outside F1; never a tie either: it is audited first
    elif "gain exceeds the comparator-to-U1 gap" in trig:
        c.flags.append("item 9 audit required: gain exceeds the comparator-to-U1 gap (defect until audited)")
    c.code = code
    return c


def apply_family(contrasts: list, family: str, alpha: float = S.ALPHA, boots: dict | None = None) -> list:
    """Holm across a family. F1: win tests (eligible cells); F2: TOST and VM NI. A T (F2) or W (F1) whose
    Holm-adjusted p-value exceeds alpha becomes 'inconclusive'. p-value of a contrast = max over its procedures
    (both must pass). Exploratory contrasts (set E) are never adjusted. Returns (contrast, adjusted p) pairs."""
    pool = [c for c in contrasts if not c.exploratory]
    if family == "F2":
        ps = [max(S.p_tost(iv, S.tie_margin(c.comparator_excess), None if boots is None else boots.get((c.cell, c.contrast, iv.procedure)))
                  for iv in c.cost) for c in pool]
        rej, adj = S.holm(ps, alpha)
        for c, r in zip(pool, rej):
            if c.code == "T" and not r:
                c.code = "inconclusive"; c.flags.append("Holm F2 not passed")
    elif family == "F1":
        from scipy import stats as st
        ps = []
        for c in pool:
            pp = []
            for iv in c.cost:
                z = iv.estimate / iv.se if iv.se > 0 else -np.inf
                pp.append(st.t.cdf(z, iv.df) if iv.df is not None else st.norm.cdf(z))
            ps.append(max(pp))
        rej, adj = S.holm(ps, alpha)
        for c, r in zip(pool, rej):
            if c.code == "W" and not r:
                c.code = "inconclusive"; c.flags.append("Holm F1 not passed")
    else:
        raise ValueError(family)
    return list(zip(pool, adj))


def vm_noninferiority(cell: str, vm: list) -> dict:
    """OC-9 per cell (F2): VM non-inferior only if every procedure says so."""
    per = [S.vm_noninferior(iv) for iv in vm]
    return dict(cell=cell, holds=all(per), per_procedure=per, code="NI" if all(per) else ("L" if not any(per) else "inconclusive"))


def mechanism_credit(ci_pairs: dict) -> dict:
    """KR-3 (33-ii): M1 credited only if the CIs of (N1 - N0) and (N3 - N2) both exclude 0 in favour; M2 likewise
    with (N2 - N0) and (N3 - N1). ci_pairs['N1-N0'] = list of Interval (every procedure must exclude 0)."""
    ok = {k: all(iv.ci95[1] < 0 for iv in v) for k, v in ci_pairs.items()}
    return dict(M1=ok.get("N1-N0", False) and ok.get("N3-N2", False), M2=ok.get("N2-N0", False) and ok.get("N3-N1", False))


def audit(no_label_leak: bool, budget_flags_reported: bool, reproduces_on_audit_seeds: bool,
          not_below_u1_beyond_ci: bool) -> str:
    """§A10.2 item 9 (a)-(d). All pass -> 'exploratory'; otherwise 'defect: <failing criteria>'."""
    crit = {"(a) test_no_label_leak": no_label_leak, "(b) budget flags reported": budget_flags_reported,
            "(c) reproduces on audit seeds 0-4 (same sign, >= half size)": reproduces_on_audit_seeds,
            "(d) not below U1 by more than U1's CI half-width": not_below_u1_beyond_ci}
    bad = [k for k, v in crit.items() if not v]
    return "exploratory" if not bad else "defect: " + "; ".join(bad)


def reproduces(original: float, audit_estimate: float) -> bool:
    """Item 9 (c): same sign and at least half the size."""
    return np.sign(original) == np.sign(audit_estimate) and abs(audit_estimate) >= 0.5 * abs(original)
