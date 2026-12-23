"""Outcome-code mapping (A1 §A4.5 null reasons, §A10.2 items 1-9, §A10.3 families, §A11 KR-2 overlay), owner A5.
Rules as RULED by FR D-023 (phase4/FR_ruling_outcome_rules.md §1-§3 and §8; PENDING HOD APPROVAL).

Two layers, both fixed before any learner runs:
  1. Gate codes from the G2 ceilings (no learner involved): eligibility and the null reason per cell.
       eligible       = K0-active and per-window mean ceiling >= 0.5 % J_nc on the pre-declared unit
       N-V            = upper 95 % cluster-bootstrap CI of the ceiling below the floor
       N-V (marginal) = N-V, but the t-interval upper limit is above the floor (every N-V cell, K0-active or not)
       KR-2 (mean below floor; value not excluded) = K0-active, mean < floor <= upper CI (D-023 P-6)
       N-I            = K0 inactive; "N-I + N-V" ["(marginal)"] when the upper CI is below the floor
       Several weightings (I-066, D-023 §8 G-1): every weighting is coded; `weakest_null` gives the headline code.
  2. Observed outcome of a K2 contrast (arm - comparator), every code needing every procedure (P-9):
       L  under every procedure the 95 % CI excludes 0 against the arm AND equivalence is not shown; or VM harm
          shown (95 % lower limit > +1 VM)                                                   (items 1, 6; O-2, O-3)
       T  TOST (90 % CI inside +-margin) with the §A10.4 power rule, VM non-inferiority shown, AND both tests pass
          Holm in F2 (D-023 item 2). A T whose 95 % CI excludes 0 against the arm is flagged "statistically worse".
       W  item 2 (F1 only; F1 is empty)
       inconclusive otherwise; VM non-inferiority not shown (incl. "passed unadjusted, not after Holm"); procedures
          disagree.
     Item 9: triggers (i) win pattern, (ii) 90 % CI of (arm - U1) below 0, (iii) 90 % CI of (arm - each arm of R)
     below 0 (D-023 O-1). Outside F1 a trigger gives "exceeds prediction". The audit and the reduced-arm escalation
     run on the POINT form of (ii)/(iii) (`Contrast.audit`, `Contrast.escalation`).
     Labels (§A10.2 item 3, D-023 §8): `outcome_label()`; a "label cell" is one where 0.25 % J_nc >= the G2 ceiling
     under any reported weighting; there "tie" is never printed and F2 is called "non-inferiority at 0.25 % J_nc".
     Family E: `e_half_ceiling()` (TOST at 1/2 ceiling, "not powered" when the §A10.4 rule fails).
`RULES` holds the ruled values; `LITERAL` (the v2.5 text) and `A5_PROPOSAL` exist only for the rate tables in tests.
Sign convention: Delta = arm - comparator, costs in % J_nc, negative = the arm is better.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import stats as S

CODES = ("W", "T", "L", "inconclusive", "exceeds prediction")
LITERAL = dict(item9_trigger="point", worse_inside_margin="L", vm_fail="not_shown", vm_holm_link="keep")
A5_PROPOSAL = dict(item9_trigger="ci95", worse_inside_margin="T_flag", vm_fail="harm_shown", vm_holm_link="inconclusive")
RULED = dict(item9_trigger="ci90", worse_inside_margin="T_flag", vm_fail="harm_shown", vm_holm_link="inconclusive")
ALLOWED = dict(item9_trigger=("point", "ci95", "ci90"), worse_inside_margin=("L", "T_flag"),
               vm_fail=("not_shown", "harm_shown"), vm_holm_link=("keep", "flag", "inconclusive"))
RULES = dict(RULED)            # D-023; the other values are kept only to reproduce the rate tables
NULL_ORDER = ("KR-2", "N-V (marginal)", "N-V")   # weakest first (D-023 §8 G-1)
FLAG_WORSE = "statistically worse"
FLAG_HOLM_VM = "VM non-inferiority passed unadjusted, not after Holm"
MANDATORY_SENTENCE = ("In cells where the entire value of perfect sensitivity knowledge is below the 0.25 % margin, "
                      "any estimator performing between the no-learning baseline and the oracle passes the test at "
                      "±0.25 % of the no-control cost; there the null rests on the pre-specified value gate (rule fixed "
                      "before the values were computed), and the test shows only that learning cost no more than 0.25 % "
                      "of the no-control cost.")   # D-023 §8 (2) as amended by D-024 item 1(a)


def _rule(rules, k):
    r = RULES if rules is None else {**RULES, **rules}
    v = r[k]
    if v not in ALLOWED[k]:
        raise ValueError(f"rule {k}={v!r}")
    return v


# ------------------------------------------------------------------------------------------------- 1. gate codes
def eligible(k0_active: bool, ceiling_mean: float | None) -> bool:
    return bool(k0_active) and ceiling_mean is not None and float(ceiling_mean) >= S.FLOOR


def _nv(ceiling: dict) -> str | None:
    if ceiling["boot_hi"] >= S.FLOOR:
        return None
    return "N-V (marginal)" if ceiling.get("t_hi", -np.inf) > S.FLOOR else "N-V"


def null_reason(k0_active: bool, ceiling: dict | None) -> str:
    """§A4.5 null reason from K0 and the unit's G2 ceiling dict (stats.g2_ceiling keys boot_hi, t_hi, mean)."""
    if not k0_active:
        if ceiling is None:
            return "N-I"
        nv = _nv(ceiling)
        return "N-I (value not excluded)" if nv is None else "N-I + " + nv
    if ceiling is None:
        raise ValueError("a K0-active cell needs its G2 ceiling")
    nv = _nv(ceiling)
    if nv is not None:
        return nv
    if ceiling["mean"] >= S.FLOOR:
        return "none (value exists and is identifiable)"
    # K0-active, mean below the floor, upper CI above it: no §A4.5 code; KR-2 makes the cell predicted-null (P-6).
    return "KR-2 (mean below floor; value not excluded)"


def kr2_predicted_null(ceiling_mean: float) -> bool:
    """KR-2 overlay: a cell whose re-run G2 ceiling is below the floor is predicted-null automatically."""
    return float(ceiling_mean) < S.FLOOR


def weakest_null(codes: list) -> str:
    """D-023 §8 G-1: where weightings disagree, the headline uses the weakest null claim (KR-2 < N-V (marginal) < N-V)."""
    def rank(c):
        for i, k in enumerate(NULL_ORDER):
            if c.startswith(k) or c.endswith(k):
                if k == "N-V" and "marginal" in c:
                    continue
                return i
        return len(NULL_ORDER)
    return min(codes, key=rank)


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
    comparator_excess: float         # comparator's per-window-mean excess over U1 (% J_nc) on the TUNING draws (P-11)
    vm: list | None = None           # stats.Interval per procedure for Delta VM (arm - B0), or None if NI not applicable
    vm_ceiling_ge1: bool = False     # cell's G2 VM ceiling >= 1 VM per event (then a win needs a VM reduction >= 1)
    eligible: bool = False
    exploratory: bool = False        # set E (OC-3): reported with unadjusted CIs, never confirmatory
    vs_u1: list | None = None        # Interval per procedure of (arm - U1); item-9 (ii) (default: cost + gap)
    vs_R: dict | None = None         # {arm of R: [Interval per procedure] of (this arm - that arm)}; item-9 (iii)
    beats_every_arm_of_R: bool = False   # point form of (iii) (when vs_R is not given)
    ceiling: dict | None = None      # G2 ceiling of the cell, primary weighting at the frozen controller: mean, lo, hi
    other_weightings: tuple = ()     # G2 ceiling means under the other reported weightings (I-066)
    excess_from: str = "tuning"      # P-11: the margin's comparator excess must come from the tuning draws
    rules: dict | None = None        # per-contrast override of RULES (rate tables only)
    per_procedure: list = field(default_factory=list)
    code: str = ""
    worse: bool = False              # T with the 95 % CI excluding 0 against the arm (O-2)
    audit: bool = False              # item 9 audit (a)-(d) to run (point form, D-023 O-1)
    escalation: bool = False         # reduced-arm escalation (§A6.3) triggered (point form of (iii))
    label: str = ""
    flags: list = field(default_factory=list)

    @property
    def label_cell(self) -> bool:
        """D-023 §2 item 3: 0.25 % J_nc >= the G2 ceiling under any reported weighting."""
        if self.ceiling is None:
            return False
        return min([self.ceiling["mean"], *self.other_weightings]) <= S.TIE_ABS


def _vm_state(c: Contrast, k: int) -> str:
    """'ok' (NI shown), 'harm' (lower 95 % limit > +1 VM), 'not_shown' (neither)."""
    if c.vm is None:
        return "ok"
    iv = c.vm[k]
    if S.vm_noninferior(iv):
        return "ok"
    return "harm" if iv.ci95[0] > S.VM_NI else "not_shown"


def _one(c: Contrast, k: int, margin: float) -> str:
    iv = c.cost[k]; vm = _vm_state(c, k); vm_rule = _rule(c.rules, "vm_fail")
    if vm == "harm" or (vm == "not_shown" and vm_rule == "not_shown"):
        return "L"
    tie = S.tost(iv, margin) and S.required_margin(iv) <= margin
    if iv.ci95[0] > 0:                                               # significantly worse
        if not (tie and _rule(c.rules, "worse_inside_margin") == "T_flag"):
            return "L"
        return "inconclusive" if vm == "not_shown" else "T*"
    if vm == "not_shown":                                            # 'harm_shown': no claim either way
        return "inconclusive"
    red = -iv.estimate
    win = (red >= S.FLOOR and red >= S.DELTA_K2 * abs(c.comparator_excess) and iv.ci95[1] < 0
           and (not c.vm_ceiling_ge1 or (c.vm is not None and c.vm[k].estimate <= -1.0)))
    if win:
        return "W"
    return "T" if tie else "inconclusive"


def _hi(iv, rule):
    return iv.ci90[1] if rule == "ci90" else iv.ci95[1]


def _item9(c: Contrast) -> list:
    """Item-9 triggers. 'ci90' (ruled): (ii), (iii) need every procedure's 90 % CI below 0. 'ci95' (A5 proposal),
    'point' (literal) only for the rate tables. The point form always sets the audit / escalation (D-023 O-1)."""
    trig = []
    if c.per_procedure and all(p == "W" for p in c.per_procedure):
        trig.append("win pattern")
    rule = _rule(c.rules, "item9_trigger")
    gap = abs(c.comparator_excess)
    point_ii = -c.cost[0].estimate > gap
    point_iii = (all(ivs[0].estimate < 0 for ivs in c.vs_R.values()) if c.vs_R else False) or c.beats_every_arm_of_R
    if rule == "point":
        if point_ii:
            trig.append("gain exceeds the comparator-to-U1 gap")
        if point_iii:
            trig.append("beats every arm of R")
    else:
        lev = "90 %" if rule == "ci90" else "95 %"
        if c.vs_u1 is not None:
            below = all(_hi(iv, rule) < 0 for iv in c.vs_u1)
        else:                                                        # gap held fixed: (arm - U1) = Delta + gap
            below = all(_hi(iv, rule) + gap < 0 for iv in c.cost)
        beats = bool(c.vs_R) and all(all(_hi(iv, rule) < 0 for iv in ivs) for ivs in c.vs_R.values())
        if below:
            trig.append(f"gain exceeds the comparator-to-U1 gap ({lev} CI)")
        if beats:
            trig.append(f"beats every arm of R ({lev} CI)")
        if point_ii and not below:                                    # flag only where the CI trigger is false
            c.flags.append("point estimate beyond the comparator-to-U1 gap only, not significant (code unchanged)")
        if point_iii and not beats:
            c.flags.append("point estimate below every arm of R only, not significant (code unchanged)")
    c.audit = bool(trig) or point_ii or point_iii
    c.escalation = point_iii and not c.eligible
    if c.escalation:
        c.flags.append("reduced-arm escalation triggered (point form, §A6.3; runs outside the cap with no CPU ceiling; "
                       "the RL-15 order 33-iii, 33-i, MV-mix applies only if the KR-6 projection fails, D-025)")
    return trig


def _f(x):
    return f"{x:+.3f}"


def outcome_label(c: Contrast) -> str:
    """The printed outcome (D-023 §2 item 3, item 6; §8 G-2, G-3). Never 'tie' in a label cell."""
    iv = c.cost[0]; d = f"Δ = {_f(iv.estimate)} % J_nc [{_f(iv.ci95[0])}, {_f(iv.ci95[1])}]"
    if c.code != "T":
        return f"{c.code} ({d})"
    if not c.label_cell:
        return f"T: statistically worse, practically equivalent ({d})" if c.worse else f"T ({d})"
    ce = c.ceiling; cs = f"{ce['mean']:.3f} %"
    if ce.get("lo", -np.inf) > 0:
        pct = (f"{100 * iv.estimate / ce['mean']:+.0f} % [{100 * iv.ci95[0] / ce['mean']:+.0f}, "
               f"{100 * iv.ci95[1] / ce['mean']:+.0f}] of the ceiling")
        head = ("T: statistically worse, within ±0.25 % J_nc, a margin larger than the entire value of perfect "
                f"sensitivity knowledge in this cell ({cs})" if c.worse else
                "T: within ±0.25 % J_nc, a margin larger than the entire value of perfect sensitivity knowledge "
                f"in this cell ({cs})")
        return f"{head}; {d} = {pct}"
    nov = f"no positive value demonstrated in this cell (G2 ceiling {cs} [{ce['lo']:.3f}, {ce['hi']:.3f}])"
    head = ("T: statistically worse, within ±0.25 % J_nc, in a cell with no positive value demonstrated" if c.worse
            else "T: within ±0.25 % J_nc, a margin larger than the entire value of perfect sensitivity knowledge "
                 "in this cell")
    return f"{head}; {d}; {nov}"


def claim_name(c: Contrast) -> str:
    """D-023 §8 (1): what Results and the abstract call a passed F2 cost test."""
    return "non-inferiority at 0.25 % J_nc" if c.label_cell else "equivalence"


def decide(c: Contrast) -> Contrast:
    """Fill c.per_procedure, c.code, c.flags, c.label (before Holm; `apply_family` updates code and label)."""
    if c.vm is not None and len(c.vm) != len(c.cost):
        raise ValueError("cost and VM need the same procedures")
    if c.excess_from != "tuning":
        raise ValueError("D-023 P-11: the TOST margin's comparator excess comes from the tuning draws")
    margin = S.tie_margin(c.comparator_excess)
    raw = [_one(c, k, margin) for k in range(len(c.cost))]
    c.per_procedure = ["T" if p == "T*" else p for p in raw]
    code = c.per_procedure[0] if len(set(c.per_procedure)) == 1 else "inconclusive"
    c.worse = code == "T" and "T*" in raw
    if c.worse:
        c.flags.append(FLAG_WORSE + " (95 % CI excludes 0 against the arm, inside the margin)")
    if len(set(c.per_procedure)) > 1:
        c.flags.append("procedures disagree (§A10.2 item 7)")
    if any(S.required_margin(iv) > margin for iv in c.cost):
        c.flags.append("required margin exceeds the tie margin (§A10.4 rule)")
    if any(_vm_state(c, k) == "not_shown" for k in range(len(c.cost))):
        c.flags.append("VM non-inferiority not shown")
    if c.vm is not None and any(iv.ci95[0] > 0 for iv in c.vm):
        c.flags.append("statistically more violation-minutes than B0 (95 % CI lower limit > 0)")
    trig = _item9(c)
    if trig and not c.eligible:
        c.flags.append("item 9 (unexpected finding, audit required): " + "; ".join(trig))
        if code != "L":
            code = "exceeds prediction"           # never 'W' outside F1; audited first (exploratory or defect)
    elif any(t.startswith("gain exceeds") for t in trig):
        c.flags.append("item 9 audit required: gain exceeds the comparator-to-U1 gap (defect until audited)")
    if c.audit and not trig:
        c.flags.append("item 9 audit (a)-(d) runs on the point-estimate trigger")
    c.code = code
    c.label = outcome_label(c)
    return c


def summarise_ties(contrasts: list) -> dict:
    """D-023 item 6: every summary of ties states how many T were 'statistically worse' (and how many in label cells)."""
    T = [c for c in contrasts if c.code == "T"]
    n_w = sum(c.worse for c in T); n_l = sum(c.label_cell for c in T)
    return dict(n_T=len(T), n_T_worse=n_w, n_T_label_cells=n_l,
                text=f"{n_w} of {len(T)} T were 'statistically worse' (inside the margin); "
                     f"{n_l} of {len(T)} are in cells where the margin exceeds the value at stake")


def vm_noninferiority(cell: str, vm: list, contrast: str = "") -> dict:
    """OC-9 per cell and arm (F2): NI holds only if every procedure shows it. p = max over procedures (for Holm)."""
    per = [S.vm_noninferior(iv) for iv in vm]
    harm = [iv.ci95[0] > S.VM_NI for iv in vm]
    code = "NI" if all(per) else ("harm" if all(harm) else "not shown")
    return dict(cell=cell, contrast=contrast, holds=all(per), per_procedure=per, code=code,
                p=max(S.p_ni(iv) for iv in vm), exploratory=False)


def apply_family(contrasts: list, family: str, alpha: float = S.ALPHA, ni_tests: list | None = None) -> list:
    """Holm across a family; p-value of a test = max over its procedures (P-12; no normal fallback).
    F1: win tests of eligible contrasts. F2: every TOST AND every VM non-inferiority test (§A10.3). The VM test of a
    contrast with `vm` is built here (key (cell, contrast)) unless one with that key is passed in `ni_tests`;
    further NI tests (OC-9 arms without a cost contrast) are passed in `ni_tests`.
    After Holm: a T needs BOTH its TOST and its VM test to pass (D-023 item 2); else 'inconclusive' with the flag.
    Exploratory contrasts (set E) are never adjusted. Returns (test, adjusted p) pairs in family order."""
    pool = [c for c in contrasts if not c.exploratory]
    if family == "F2":
        given = {(t["cell"], t["contrast"]): t for t in (ni_tests or []) if not t.get("exploratory")}
        own = {}
        for c in pool:
            k = (c.cell, c.contrast)
            if k in given:
                own[k] = given.pop(k)
            elif c.vm is not None:
                own[k] = vm_noninferiority(c.cell, c.vm, c.contrast)
        nis = list(own.values()) + list(given.values())
        items = [(c, max(S.p_tost(iv, S.tie_margin(c.comparator_excess)) for iv in c.cost)) for c in pool]
        items += [(t, t["p"]) for t in nis]
        rej, adj = S.holm([p for _, p in items], alpha)
        for (t, _), r in zip(items, rej):
            if isinstance(t, Contrast):
                if t.code == "T" and not r:
                    t.code = "inconclusive"; t.flags.append("Holm F2 not passed")
            else:
                t["holm_pass"] = bool(r)
                if t["code"] == "NI" and not r:
                    t["code"] = "not shown"; t["holds"] = False; t.setdefault("flags", []).append(FLAG_HOLM_VM)
        _link_vm(pool, own)
        for c in pool:
            c.label = outcome_label(c)
        return [(t, a) for (t, _), a in zip(items, adj)]
    if family == "F1":
        from scipy import stats as st
        ps = []
        for c in pool:
            pp = []
            for iv in c.cost:
                if iv.df is not None:
                    pp.append(st.t.cdf(iv.estimate / iv.se, iv.df))
                else:
                    if iv.boot is None:
                        raise ValueError("bootstrap p-value needs Interval.boot")
                    pp.append((1 + np.sum(iv.boot >= 0)) / (len(iv.boot) + 1))
            ps.append(max(pp))
        rej, adj = S.holm(ps, alpha)
        for c, r in zip(pool, rej):
            if c.code == "W" and not r:
                c.code = "inconclusive"; c.flags.append("Holm F1 not passed")
            c.label = outcome_label(c)
        return list(zip(pool, adj))
    raise ValueError(family)


def _link_vm(contrasts: list, own: dict) -> None:
    """D-023 item 2: a cost T whose own VM test passed unadjusted but not after Holm. Ruled: 'inconclusive' + flag."""
    for c in contrasts:
        t = own.get((c.cell, c.contrast))
        if t is None or c.code != "T" or t.get("holm_pass", True):
            continue
        rule = _rule(c.rules, "vm_holm_link")
        if rule == "flag":
            c.flags.append(FLAG_HOLM_VM)
        elif rule == "inconclusive":
            c.code = "inconclusive"; c.flags.append(FLAG_HOLM_VM)


def e_half_ceiling(cell: str, cost: list, ceiling: dict) -> dict:
    """D-023 §8 (3): family-E discriminating TOST (unadjusted, never confirmatory) at margin = 1/2 x the G2 ceiling
    (frozen controller, primary weighting), only where the ceiling's lower 95 % CI is > 0 and the §A10.4 power rule
    holds under every procedure; otherwise 'not powered' / 'not applicable'."""
    m = S.E_HALF_CEILING * float(ceiling["mean"])
    req = max(S.required_margin(iv) for iv in cost)
    if not ceiling.get("lo", -np.inf) > 0:
        code = "not applicable (no positive value demonstrated)"
    elif req > m:
        code = "not powered"
    else:
        code = "pass" if all(S.tost(iv, m) for iv in cost) else "not shown"
    return dict(cell=cell, family="E", margin=m, required=req, code=code,
                label=f"E: TOST at ½ × G2 ceiling (±{m:.3f} % J_nc; required {req:.3f}): {code}")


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
