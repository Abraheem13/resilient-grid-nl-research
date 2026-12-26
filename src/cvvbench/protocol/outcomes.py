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
     under any reported weighting; there "tie" is never printed and F2 is called "non-inferiority at 0.25 % of the
     no-control cost" (D-026 §3, §4: that unit wording in every printed sentence; "% J_nc" only in comments).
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
    S.check_ceiling(ceiling)
    if ceiling["hi"] >= S.FLOOR:
        return None
    return "N-V (marginal)" if ceiling.get("t_hi", -np.inf) > S.FLOOR else "N-V"


def null_reason(k0_active: bool, ceiling: dict | None) -> str:
    """§A4.5 null reason from K0 and the unit's G2 ceiling dict (stats.g2_ceiling format: mean, lo, hi, t_hi)."""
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
    vm: list | None = None           # stats.Interval per procedure for Delta VM (arm - B0); MANDATORY (A10 F-2)
    vm_ceiling_ge1: bool = False     # cell's G2 VM ceiling >= 1 VM per event (then a win needs a VM reduction >= 1)
    eligible: bool = False
    exploratory: bool = False        # set E (OC-3): reported with unadjusted CIs, never confirmatory
    vs_u1: list | None = None        # Interval per procedure of (arm - U1) on EVALUATION data; MANDATORY (A10 F-3)
    vs_R: dict | None = None         # {arm of C-: [Interval per procedure] of (this arm - that arm)}; item-9 (iii) and
                                     # the escalation; C- = statistics.item9_reference_set (D-027 §2, §7); MANDATORY
    ceiling: dict | None = None      # G2 ceiling, primary weighting, frozen controller: stats.g2_ceiling format; MANDATORY
    other_weightings: tuple = ()     # G2 ceiling means under the other reported weightings (I-066)
    excess_from: str = "tuning"      # P-11: the margin's comparator excess must come from the tuning draws
    rules: dict | None = None        # per-contrast override of RULES (rate tables only)
    arm: str = ""                    # roster key (D-027 §3): (cell, arm, vs, test); empty -> parsed from `contrast`
    vs: str = ""
    run_failures: int = 0            # D-027 §4: failed runs (after one re-run) of this arm or the comparator here
    failure_who: str = ""            # A10 R-1: whose runs failed and how many, e.g. "comparator B2, 10"
    failure_rule_hit: bool = False   # >= 10 % of an arm's runs failed, a whole draw lost, or the comparator failed
    draws_used: int = 0              # draws with evaluable pairs (printed for a failure-rule slot, FR §8.2)
    draws_total: int = 0
    per_procedure: list = field(default_factory=list)
    code: str = ""
    worse: bool = False              # T with the 95 % CI excluding 0 against the arm under EVERY procedure (FR §8.10)
    worse_j: int = 0                 # procedures showing the O-2 flag ("worse under j of J procedures", FR §8.10)
    worse_any: bool = False          # T flagged under at least one procedure (the long form's [k'])
    audit: bool = False              # item 9 audit (a)-(d) to run (point form, D-023 O-1)
    escalation: bool = False         # reduced-arm escalation (§A6.3) triggered (point form of (iii))
    label: str = ""
    flags: list = field(default_factory=list)
    item9: list = field(default_factory=list)   # CI-form item-9 triggers (D-028 §5.1: the [d] overlay)
    base_code: str = ""              # code before the item-9 relabel (D-028 §5.2 classes); Holm applied in F2
    holm_pass: bool | None = None    # this contrast's TOST passed Holm F2
    no_feasible: bool = False        # an arm of the contrast has no feasible configuration: p = 1 in Holm (proposal)

    def __post_init__(self):
        if "-vs-" in self.contrast:
            a, v = self.contrast.split("-vs-", 1)
            self.arm = self.arm or a; self.vs = self.vs or v

    @property
    def label_cell(self) -> bool:
        """D-023 §2 item 3: 0.25 % J_nc >= the G2 ceiling under any reported weighting."""
        return min([self.ceiling["mean"], *self.other_weightings]) <= S.TIE_ABS


def _vm_state(c: Contrast, k: int) -> str:
    """'ok' (NI shown), 'harm' (lower 95 % limit > +1 VM), 'not_shown' (neither)."""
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
    gap_eval = c.vs_u1[k].estimate - iv.estimate            # comparator - U1 on evaluation data (A10 F-3)
    win = (red >= S.FLOOR and red >= S.DELTA_K2 * abs(gap_eval) and iv.ci95[1] < 0
           and (not c.vm_ceiling_ge1 or c.vm[k].estimate <= -1.0))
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
    point_ii = c.vs_u1[0].estimate < 0                       # arm below U1 on evaluation data (A10 F-3)
    point_iii = all(ivs[0].estimate < 0 for ivs in c.vs_R.values())
    if rule == "point":
        if point_ii:
            trig.append("gain exceeds the comparator-to-U1 gap")
        if point_iii:
            trig.append("beats every arm of the reference set C-")
    else:
        lev = "90 %" if rule == "ci90" else "95 %"
        below = all(_hi(iv, rule) < 0 for iv in c.vs_u1)
        beats = all(all(_hi(iv, rule) < 0 for iv in ivs) for ivs in c.vs_R.values())
        if below:
            trig.append(f"gain exceeds the comparator-to-U1 gap ({lev} CI)")
        if beats:
            trig.append(f"beats every arm of the reference set C- ({lev} CI)")
        if point_ii and not below:                                    # flag only where the CI trigger is false
            c.flags.append("point estimate beyond the comparator-to-U1 gap only, not significant (code unchanged)")
        if point_iii and not beats:
            c.flags.append("point estimate below every arm of the reference set C- only, not significant (code unchanged)")
    c.audit = bool(trig) or point_ii or point_iii
    c.escalation = point_iii and not c.eligible
    if c.escalation:
        c.flags.append("reduced-arm escalation triggered (point form, §A6.3; runs outside the cap with no CPU ceiling; "
                       "the RL-15 order 33-iii, 33-i, MV-mix applies only if the KR-6 projection fails, D-025)")
    return trig


def _f(x):
    return f"{x:+.3f}"


UNIT = "% of the no-control cost"      # D-026 §4: the only unit wording in printed sentences


def _delta(c: Contrast) -> str:
    """Δ with the 95 % CI of EVERY procedure (D-026 §1: both 33-i block CIs printed)."""
    cis = "; ".join(f"[{_f(iv.ci95[0])}, {_f(iv.ci95[1])}] ({iv.procedure})" for iv in c.cost)
    return f"Δ = {_f(c.cost[0].estimate)} {UNIT}, 95 % CI {cis}"


def _pct(c: Contrast, m: float) -> str:
    cis = "; ".join(f"[{100 * iv.ci95[0] / m:+.0f}, {100 * iv.ci95[1] / m:+.0f}] ({iv.procedure})" for iv in c.cost)
    return f"{100 * c.cost[0].estimate / m:+.0f} % of the ceiling, {cis}"


def outcome_label(c: Contrast) -> str:
    """The printed outcome (D-023 §2 item 3, item 6; §8 G-2, G-3; D-026 §3, §4). The code letter stays T in tables;
    in a label cell the words 'tie', 'equivalent' and 'matched' are never printed."""
    if c.no_feasible:
        return NO_FEASIBLE
    d = _delta(c)
    if c.code != "T":
        return f"{c.code} ({d})"
    if not c.label_cell:
        return f"T: statistically worse, practically equivalent ({d})" if c.worse else f"T ({d})"
    ce = c.ceiling; cs = f"{ce['mean']:.3f} %"
    if ce.get("lo", -np.inf) > 0:
        head = (f"T: statistically worse, within ±0.25 {UNIT}, a margin larger than the entire value of perfect "
                f"sensitivity knowledge in this cell ({cs})" if c.worse else
                f"T: within ±0.25 {UNIT}, a margin larger than the entire value of perfect sensitivity knowledge "
                f"in this cell ({cs})")
        return f"{head}; {d} = {_pct(c, ce['mean'])}"
    nov = f"no positive value demonstrated in this cell (G2 ceiling {cs} [{ce['lo']:.3f}, {ce['hi']:.3f}])"
    if c.worse:
        return f"T: statistically worse, within ±0.25 {UNIT}, in a cell with no positive value demonstrated; {d}; {nov}"
    return f"Non-inferiority at 0.25 {UNIT}: {d}; {nov}"          # D-026 §3


def claim_name(c: Contrast) -> str:
    """D-023 §8 (1), D-026 §4: what Results and the abstract call a passed F2 cost test."""
    return f"non-inferiority at 0.25 {UNIT}" if c.label_cell else "equivalence"


NEVER_REFERENCE = ("N0", "N1", "N2", "N3", "B7", "B8", "U1", "U2", "B_nc")   # D-027 §2: never in C-


def _procs(ivs):
    return [iv.procedure for iv in ivs]


def validate(c: Contrast) -> None:
    """A10 F-1 to F-3, D-027 §2: every input a code depends on is present, in the one format, under the same
    procedure list; nothing defaults silently."""
    if not c.cost:
        raise ValueError(f"{c.cell} {c.contrast}: no cost intervals")
    pr = _procs(c.cost)
    if len(set(pr)) != len(pr):
        raise ValueError(f"duplicate procedures {pr}")
    for name in ("vm", "vs_u1"):
        v = getattr(c, name)
        if v is None:
            raise ValueError(f"{c.cell} {c.contrast}: `{name}` is mandatory (A10 F-2/F-3)")
        if _procs(v) != pr:
            raise ValueError(f"{c.cell} {c.contrast}: `{name}` procedures {_procs(v)} != cost procedures {pr}")
    if not c.vs_R:
        raise ValueError(f"{c.cell} {c.contrast}: `vs_R` over the reference set C- is mandatory (D-027 §7)")
    bad = [a for a in c.vs_R if a.split("(")[0] in NEVER_REFERENCE]
    if bad:
        raise ValueError(f"{c.cell}: {bad} can never be in the reference set C- (D-027 §2)")
    for a, v in c.vs_R.items():
        if _procs(v) != pr:
            raise ValueError(f"{c.cell} vs_R[{a}] procedures {_procs(v)} != {pr}")
    S.check_ceiling(c.ceiling)
    if c.vs.split("(")[0] in NEVER_REFERENCE:
        raise ValueError(f"{c.cell}: comparator {c.vs} is not in C- (D-027 §2)")


def decide(c: Contrast) -> Contrast:
    """Fill c.per_procedure, c.code, c.flags, c.label (before Holm; `apply_family` updates code and label)."""
    validate(c)
    if c.excess_from != "tuning":
        raise ValueError("D-023 P-11: the TOST margin's comparator excess comes from the tuning draws")
    margin = S.tie_margin(c.comparator_excess)
    raw = [_one(c, k, margin) for k in range(len(c.cost))]
    c.per_procedure = ["T" if p == "T*" else p for p in raw]
    code = c.per_procedure[0] if len(set(c.per_procedure)) == 1 else "inconclusive"
    c.worse_j = sum(p == "T*" for p in raw)
    c.worse = code == "T" and c.worse_j == len(raw)              # FR §8.10 (A7 N-1): every procedure
    c.worse_any = code == "T" and c.worse_j > 0
    if code == "T":                                              # every T row prints the count (FR §8.10 item 1)
        c.flags.append(f"worse under {c.worse_j} of {len(raw)} procedures")
    if c.worse:
        c.flags.append(FLAG_WORSE + " (95 % CI excludes 0 against the arm under every procedure, inside the margin)")
    if len(set(c.per_procedure)) > 1:
        c.flags.append("procedures disagree (§A10.2 item 7)")
    if any(S.required_margin(iv) > margin for iv in c.cost):
        c.flags.append("required margin exceeds the tie margin (§A10.4 rule)")
    if any(_vm_state(c, k) == "not_shown" for k in range(len(c.cost))):
        c.flags.append("VM non-inferiority not shown")
    for name, ivs in (("cost", c.cost), ("VM", c.vm)):
        f = _zero_flag(ivs)
        if f:
            c.flags.append(f"{f} ({name})")
    if any(iv.ci95[0] > 0 for iv in c.vm):
        c.flags.append("statistically more violation-minutes than B0 (95 % CI lower limit > 0)")
    trig = _item9(c); c.item9 = list(trig)
    if c.failure_rule_hit and trig:                # FR §8.2: never in [d]; audit and escalation still run (point form)
        c.flags.append(f"item 9 on {c.draws_used} of {c.draws_total} draws; slot under the failure rule; not counted")
    c.base_code = (failure_code(c.failure_who, c.run_failures) if c.failure_rule_hit else code)
    if trig and not c.eligible:
        c.flags.append("item 9 (unexpected finding, audit required): " + "; ".join(trig))
        if code != "L":
            code = "exceeds prediction"           # never 'W' outside F1; audited first (exploratory or defect)
    elif any(t.startswith("gain exceeds") for t in trig):
        c.flags.append("item 9 audit required: gain exceeds the comparator-to-U1 gap (defect until audited)")
    if c.audit and not trig:
        c.flags.append("item 9 audit (a)-(d) runs on the point-estimate trigger")
    if c.failure_rule_hit:                         # D-027 §4: a failing learner (or comparator) cannot become T
        code = failure_code(c.failure_who, c.run_failures)
    elif c.run_failures:
        c.flags.append(f"run failures dropped pairwise: {c.run_failures} (draw, seed) pairs, never imputed (D-027 §4)")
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


def failure_code(who: str, n: int) -> str:
    """D-027 §4 voided code, naming whose runs failed and how many (A10 R-1, FR §8.6): "inconclusive (run failures:
    comparator B2, 10)". A void that names no failed run is refused, never printed as "run failures: 0"."""
    if who:
        return f"inconclusive (run failures: {who})"
    if int(n) > 0:
        return f"inconclusive (run failures: {int(n)})"
    raise ValueError("failure rule hit but no failed run named (would print 'run failures: 0')")


def vm_noninferiority(cell: str, vm: list, contrast: str = "", arm: str = "", vs: str = "B0",
                      cert_breach: bool = False, failure_rule_hit: bool = False, run_failures: int = 0,
                      failure_who: str = "") -> dict:
    """OC-9 per cell and arm (F2, F5): NI holds only if every procedure shows it; harm only if every procedure shows
    it. p = max over procedures (for Holm). D-027 §4: a CERT_BREACH reads 'not shown (certificate breach)'; the
    failed-run rule reads 'inconclusive (run failures: k)'."""
    if not arm and "-vs-" in contrast:
        arm = contrast.split("-vs-")[0]
    per = [S.vm_noninferior(iv) for iv in vm]
    harm = [iv.ci95[0] > S.VM_NI for iv in vm]
    code = "NI" if all(per) else ("harm" if all(harm) else "not shown")
    if cert_breach:
        code = "not shown (certificate breach)"
    if failure_rule_hit:
        code = failure_code(failure_who, run_failures)
    flags = [_zero_flag(vm)] if _zero_flag(vm) else []
    return dict(cell=cell, contrast=contrast, arm=arm, vs=vs, test="vm_ni", holds=code == "NI", per_procedure=per,
                code=code, p=max(S.p_ni(iv) for iv in vm), exploratory=False, flags=flags)


METRIC_TESTS = {"cost": "diff_cost", "VM": "diff_VM", "VI": "diff_VI"}
NO_FEASIBLE = "no feasible configuration"   # thresholds tuning.all_trials_infeasible (D-022 item 8)


def no_feasible_test(cell: str, arm: str, vs: str, test: str, metric: str | None = None, why: str = "") -> dict:
    """A roster test whose arm (or comparator) has no feasible configuration: it keeps its place in the family with
    p = 1 (orchestrator proposal; FR D-028 §9 pending), code 'no feasible configuration', no number printed."""
    return dict(cell=cell, arm=arm, vs=vs, test=test, metric=metric, ivs=[], code=NO_FEASIBLE, p=1.0, holds=False,
                per_procedure=[], all_zero=False, exploratory=False, failure_rule_hit=False, run_failures=0,
                no_feasible=True, flags=[f"{NO_FEASIBLE}: {why or arm}"], label=f"{arm} − {vs}: {NO_FEASIBLE} ({why or arm})")


def no_feasible_contrast(cell: str, arm: str, vs: str, procs: list, exploratory: bool = False, why: str = "") -> "Contrast":
    """F2 / E placeholder Contrast (void intervals, never formatted), code and label 'no feasible configuration'."""
    v = [S.void_interval(n, df) for n, df in procs]
    c = Contrast(cell=cell, contrast=f"{arm}-vs-{vs}", cost=v, comparator_excess=0.0, vm=list(v), vs_u1=list(v),
                 vs_R={}, ceiling=None, exploratory=exploratory, no_feasible=True)
    c.code = c.base_code = NO_FEASIBLE; c.label = NO_FEASIBLE
    c.flags.append(f"{NO_FEASIBLE}: {why or arm}"); c.draw_sd = float("nan"); c.sim_rate = dict(text=NO_FEASIBLE); c.bca = {}
    return c
IDENTICAL = "identical in every run"
SAME_DIFF = "same difference in every run"          # constant non-zero difference (A10 recheck, A5 item)


def _zero_flag(ivs) -> str:
    """IDENTICAL if every procedure has zero spread at 0; SAME_DIFF if zero spread at a constant non-zero value."""
    if ivs and all(S.identical(iv) for iv in ivs):
        return IDENTICAL
    if ivs and all(S.same_difference(iv) for iv in ivs):
        return SAME_DIFF
    return ""


def difference_test(cell: str, arm: str, vs: str, metric: str, ivs: list, failure_rule_hit: bool = False,
                    run_failures: int = 0, failure_who: str = "") -> dict:
    """F3 / F4 / E (KR-4) two-sided difference test of (arm - vs); lower is better for cost, VM and VI.
    'W' (arm lower) or 'L' (arm higher) needs every procedure's 95 % CI to exclude 0 on that side AND Holm; else
    'no difference shown'. p = max over procedures of the two-sided p (P-12)."""
    if metric not in METRIC_TESTS:
        raise ValueError(metric)
    lower = all(iv.ci95[1] < 0 for iv in ivs); higher = all(iv.ci95[0] > 0 for iv in ivs)
    code = "W" if lower else "L" if higher else "no difference shown"
    if failure_rule_hit:
        code = failure_code(failure_who, run_failures)
    zero = all(iv.estimate == 0 and iv.ci95[0] == 0 and iv.ci95[1] == 0 for iv in ivs)
    zf = _zero_flag(ivs)
    void = failure_rule_hit and any(S.is_void(iv) for iv in ivs)
    body = ("no value (run failures)" if void else "; ".join(
        f"{iv.estimate:+.3f} [{iv.ci95[0]:+.3f}, {iv.ci95[1]:+.3f}] ({iv.procedure})" for iv in ivs))
    return dict(cell=cell, arm=arm, vs=vs, test=METRIC_TESTS[metric], metric=metric, ivs=ivs, code=code,
                p=max(S.p_diff(iv) for iv in ivs), all_zero=zero, exploratory=False, flags=[zf] if zf else [],
                failure_rule_hit=bool(failure_rule_hit), run_failures=int(run_failures),
                label=f"{arm} − {vs}, {metric}: " + body + (f" ({zf})" if zf else ""))


def test_key(t) -> tuple:
    """Roster key (metric cell, arm, vs, test), D-027 §3."""
    if isinstance(t, Contrast):
        return (t.cell, t.arm, t.vs, "tost")
    return (t["cell"], t["arm"], t["vs"], t["test"])


def _check_roster(items: list, roster, family: str) -> None:
    if roster is None:
        raise ValueError(f"{family}: the roster from thresholds.yaml is required; no other roster is accepted (D-027 §3)")
    have = [test_key(t) for t in items]; want = [tuple(r) for r in roster]
    if len(set(have)) != len(have):
        raise ValueError(f"{family}: duplicate tests {sorted({k for k in have if have.count(k) > 1})}")
    if set(have) != set(want) or len(set(want)) != len(want):
        raise ValueError(f"{family}: roster mismatch; missing {sorted(set(want) - set(have))}, "
                         f"not in the roster {sorted(set(have) - set(want))}")


FAMILIES = ("F1", "F2", "F3", "F4", "F5", "E")


def apply_family(tests: list, family: str, roster=None, alpha: float = S.ALPHA, ni_tests: list | None = None) -> list:
    """Holm across a family; p of a test = max over its procedures (P-12; no normal fallback). The tests must be
    EXACTLY the family's roster (D-027 §3: keys (metric cell, arm, vs, test) from thresholds.yaml), else ValueError.
    F1: win tests. F2: every TOST of `tests` (Contrasts) AND every VM NI test (each Contrast's own, key (cell, arm,
    'B0', 'vm_ni'), unless one with that key is passed in `ni_tests`). After Holm a T needs BOTH its TOST and its VM
    test (D-023 item 2). F3, F4: `difference_test` dicts. F5: `vm_noninferiority` dicts. E: exploratory, unadjusted
    (adjusted p = raw p). Returns (test, adjusted p) pairs in family order."""
    if family not in FAMILIES:
        raise ValueError(family)
    if family == "F2":
        pool = [c for c in tests if isinstance(c, Contrast)]
        if len(pool) != len(tests) or any(c.exploratory for c in pool):
            raise ValueError("F2 takes the confirmatory Contrasts only (VM tests are built or passed in ni_tests)")
        given = {test_key(t): t for t in (ni_tests or [])}
        own = {}
        for c in pool:
            k = (c.cell, c.arm, "B0", "vm_ni")
            if c.no_feasible:
                own[k] = given.pop(k, None) or no_feasible_test(c.cell, c.arm, "B0", "vm_ni", "VM")
                continue
            own[k] = given.pop(k) if k in given else vm_noninferiority(c.cell, c.vm, c.contrast, c.arm, "B0",
                                                                        failure_rule_hit=c.failure_rule_hit,
                                                                        run_failures=c.run_failures,
                                                                        failure_who=c.failure_who)
        nis = list(own.values()) + list(given.values())
        _check_roster(pool + nis, roster, family)
        items = [(c, 1.0 if c.no_feasible else max(S.p_tost(iv, S.tie_margin(c.comparator_excess)) for iv in c.cost))
                 for c in pool]
        items += [(t, t["p"]) for t in nis]
        rej, adj = S.holm([p for _, p in items], alpha)
        for (t, _), r in zip(items, rej):
            if isinstance(t, Contrast):
                t.holm_pass = bool(r)
                if t.code == "T" and not r:
                    t.code = "inconclusive"; t.flags.append("Holm F2 not passed")
            else:
                t["holm_pass"] = bool(r)
                if t["code"] == "NI" and not r:
                    t["code"] = "not shown"; t["holds"] = False; t.setdefault("flags", []).append(FLAG_HOLM_VM)
        _link_vm(pool, {(c.cell, c.contrast): own[(c.cell, c.arm, "B0", "vm_ni")] for c in pool})
        for c in pool:
            c.vm_test = own[(c.cell, c.arm, "B0", "vm_ni")]
        for c in pool:
            c.label = outcome_label(c)
        return [(t, a) for (t, _), a in zip(items, adj)]
    if family == "E":
        _check_roster(tests, roster, family)
        out = []
        for t in tests:
            if isinstance(t, Contrast):
                t.exploratory = True
                out.append((t, 1.0 if t.no_feasible else max(S.p_tost(iv, S.tie_margin(t.comparator_excess)) for iv in t.cost)))
            else:
                t["exploratory"] = True; out.append((t, t.get("p", float("nan"))))
        return out
    _check_roster(tests, roster, family)
    if family == "F1":
        ps = [max(S.p_one_sided_lower(iv) for iv in c.cost) for c in tests]
        rej, adj = S.holm(ps, alpha)
        for c, r in zip(tests, rej):
            if c.code == "W" and not r:
                c.code = "inconclusive"; c.flags.append("Holm F1 not passed")
            c.label = outcome_label(c)
        return list(zip(tests, adj))
    want = {"F3": ("diff_cost",), "F4": tuple(METRIC_TESTS.values()), "F5": ("vm_ni",)}[family]
    if any(t["test"] not in want for t in tests):
        raise ValueError(f"{family} holds only {want} tests")
    rej, adj = S.holm([t["p"] for t in tests], alpha)
    for t, r in zip(tests, rej):
        t["holm_pass"] = bool(r)
        if family == "F5":
            if t["code"] == "NI" and not r:
                t["code"] = "not shown"; t["holds"] = False; t.setdefault("flags", []).append("NI not passed after Holm F5")
        elif t["code"] in ("W", "L") and not r:
            t["code"] = "no difference shown"; t.setdefault("flags", []).append(f"Holm {family} not passed")
    return list(zip(tests, adj))


# ------------------------------------------------------------------------- D-028 §5.1, §5.2: abstract counts
N_SLOTS = 6     # F2 cost slots: 33-i, 33-ii, 33-iii, MV-mix background, (ii), (iii); 6 VM tests on the same slots


def cost_class(c: Contrast) -> str:
    """D-028 §5.2 partition of one F2 cost comparison: 'a' = T (TOST AND the slot's VM NI pass after Holm),
    'c' = L (D-023 O-3 harm criterion), 'b' = everything else (incl. VM NI passed only unadjusted, run failures).
    Taken from the code BEFORE the item-9 relabel, so that [d] can overlap a T (§5.2: overlay, not a class)."""
    if c.holm_pass is None:
        raise ValueError(f"{c.cell}: apply Holm F2 first")
    if c.no_feasible:
        return "e"                                   # FR §9.1: NF, a class of its own
    if c.base_code == "L":
        return "c"
    vm = getattr(c, "vm_test", None)
    if c.base_code == "T" and c.holm_pass and vm is not None and vm["code"] == "NI":
        return "a"
    return "b"


def vm_class(t: dict) -> str:
    """D-028 §5.2: 'm1' NI (every procedure, after Holm F2), 'm3' harm (every procedure), 'm2' everything else."""
    return "m1" if t["code"] == "NI" and t.get("holm_pass") else "m3" if t["code"] == "harm" else "m2"


def _rng(v):
    v = sorted(round(float(x), 2) + 0.0 for x in v)          # no "-0.00"
    return f"{v[0]:.2f}" if len(v) == 1 or round(v[0], 2) == round(v[-1], 2) else f"{v[0]:.2f}–{v[-1]:.2f}"


def _fail_slot(t) -> bool:
    """FR §8.1: a slot coded 'inconclusive (run failures)' under D-027 §4."""
    if isinstance(t, Contrast):
        return bool(t.failure_rule_hit)
    return bool(t.get("failure_rule_hit")) or str(t.get("code", "")).startswith("inconclusive (run failures")


def _nf_slot(t) -> bool:
    return bool(t.no_feasible if isinstance(t, Contrast) else t.get("no_feasible"))


def _number(ivs, what):
    """FR §8.1: a void interval is never formatted as a number."""
    if any(S.is_void(iv) for iv in ivs):
        raise ValueError(f"{what}: void interval (no evaluable runs) cannot be printed as a number (FR §8.1)")
    return float(ivs[0].estimate)


def droop_clause(f4: list) -> dict:
    """D-028 §6.1 with FR §8.1: the six F4 B0 - B1 slots. A slot under the failure rule never enters [x1], [x2], [v]
    or [r]; [n_d] = the slots left. [x1]-[x2] = min and max of their signed cost point estimates (% of the no-control
    cost, each on its slot's endpoint); [v] / [r] = slots with a significant VM fall / rise after Holm F4 (W / L).
    n_d = 0: 'the droop comparison failed (run failures).' Requires apply_family(..., 'F4') first."""
    ts = [t for t in f4 if isinstance(t, dict) and t.get("arm") == "B0" and t.get("vs") == "B1"]
    cost = [t for t in ts if t["metric"] == "cost"]; vm = [t for t in ts if t["metric"] == "VM"]
    if len(cost) != N_SLOTS or len(vm) != N_SLOTS:
        raise ValueError(f"F4 needs {N_SLOTS} B0 - B1 cost and VM slots, got {len(cost)} and {len(vm)}")
    if any("holm_pass" not in t for t in cost + vm):
        raise ValueError("apply Holm F4 first")
    vm_of = {t["cell"]: t for t in vm}
    failed = sorted({t["cell"] for t in cost + vm if _fail_slot(t)})
    nf = sorted({t["cell"] for t in cost + vm if _nf_slot(t)})          # B1 without a feasible configuration
    keep = [t for t in cost if t["cell"] not in failed and t["cell"] not in nf]
    n_d = len(keep)
    if n_d == 0:
        txt = ("the droop comparison failed (no feasible droop configuration)." if nf and not failed else
               "the droop comparison failed (run failures)." if failed and not nf else
               "the droop comparison failed (run failures; no feasible droop configuration).")   # FR §9.2; mixed: FR §9.6 item 1
        return dict(x1=None, x2=None, v=0, r=0, n_d=0, failed_slots=failed, no_feasible_slots=nf, clause=txt)
    est = sorted(round(_number(t["ivs"], f"droop {t['cell']}"), 2) + 0.0 for t in keep)
    x1, x2 = est[0], est[-1]
    v = sum(vm_of[t["cell"]]["code"] == "W" for t in keep); r = sum(vm_of[t["cell"]]["code"] == "L" for t in keep)
    rng = f"{x1:+.2f}" if x1 == x2 else f"{x1:+.2f}–{x2:+.2f}"          # one token, en dash, no spaces (FR §8)
    txt = (f"the nominal-model controller changed cost {rng} %; violation-minutes fell in "
           f"{v if v else 'none'} of {n_d}" + (f", rose in {r}" if r else "") + ".")
    return dict(x1=x1, x2=x2, v=v, r=r, n_d=n_d, failed_slots=failed, no_feasible_slots=nf, clause=txt)


def _count(n: int, d: int, unit: str = "") -> str:
    """'all 6 <unit>' or '<n> of 6 <unit>'; never 'all 6' when [d] > 0 (FR §8.5)."""
    u = f" {unit}" if unit else ""
    return f"all {N_SLOTS}{u}" if n == N_SLOTS and d == 0 else f"{n} of {N_SLOTS}{u}"


def abstract_counts(f2: list, audits: dict | None = None, f4: list | None = None) -> dict:
    """Counts [a] [b] [c] [c'] [k] [k'] [d] [f] [m1] [m2] [m3] (+ [x], [y]) from Holm-F2 output, and the filled
    abstract clauses (FR_ruling_B24_B25 §1 as amended by §5, §6, §8). audits: {metric cell: 'passed' | 'failed' |
    'not run'} for the [d] comparisons (D-019 audit (a)-(d)); a missing entry reads 'not run'.
    FR §8: a failure-rule slot stays in [b] and is counted in [f] ([f] subset of [b]); it never enters [x], [y] or [d];
    [k] needs every procedure (§8.10), [k'] = at least one (long form and Results only)."""
    cs = [t for t, _ in f2 if isinstance(t, Contrast) and not t.exploratory]
    vms = [t for t, _ in f2 if not isinstance(t, Contrast)]
    if len(cs) != N_SLOTS or len(vms) != N_SLOTS:
        raise ValueError(f"F2 must hold {N_SLOTS} cost and {N_SLOTS} VM tests, got {len(cs)} and {len(vms)}")
    cls = {c.cell: cost_class(c) for c in cs}
    n = {k: sum(v == k for v in cls.values()) for k in "abce"}
    k = sum(c.worse for c in cs if cls[c.cell] == "a")
    k_any = sum(c.worse_any for c in cs if cls[c.cell] == "a")
    fails = [c.cell for c in cs if c.failure_rule_hit]
    nfs = [c.cell for c in cs if c.no_feasible]
    f = len(fails)
    assert all(cls[x] == "b" for x in fails)
    D = [c for c in cs if c.item9 and cls[c.cell] not in ("c", "e") and not c.failure_rule_hit]   # CI form; §8.2, §9.1
    audits = audits or {}
    au = {c.cell: audits.get(c.cell, "not run") for c in D}
    f_audit = sum(v == "failed" for v in au.values())
    vm_nf = {t["cell"] for t in vms if t.get("no_feasible")}
    n_m = N_SLOTS - len(vm_nf)                                                # FR §9.1: [n_m] = 6 - e
    m = {x: sum(vm_class(t) == x for t in vms if t["cell"] not in vm_nf) for x in ("m1", "m2", "m3")}
    L = [c for c in cs if cls[c.cell] == "c"]
    vm_only = [c for c in L if not all(iv.ci95[0] > 0 for iv in c.cost)]   # D-028 §6.2: cost harm not shown
    cp = len(vm_only)
    x = [_number(c.cost, c.cell) for c in L if c not in vm_only]          # [x]: cost-harm losses only
    y = [-_number(c.cost, c.cell) for c in D]
    assert n["a"] + n["b"] + n["c"] + n["e"] == N_SLOTS and sum(m.values()) == n_m
    d = len(D)
    U = "0.25 % of the no-control cost"
    parts = []

    def cnt(v):                                       # the first clause carries "of 6 comparisons" (or "all 6 ...")
        return _count(v, d, "comparisons") if not parts or v == N_SLOTS else str(v)
    if n["a"]:
        parts.append(f"non-inferior at {U} in {cnt(n['a'])}" + (f" ({k} statistically worse)" if k else ""))
    if n["b"]:
        parts.append(f"inconclusive in {cnt(n['b'])}" + (f" ({f} with run failures)" if f else ""))      # FR §9.3 (2)
    if n["c"]:
        paren = ("(via violation-minutes)" if cp == n["c"] else
                 f"({_rng(x)} %" + (f"; {cp} via violation-minutes)" if cp else ")"))
        parts.append(f"worse in {cnt(n['c'])} {paren}")
    if n["e"]:
        parts.append(f"infeasible in {cnt(n['e'])}")                                               # FR §9.1
    cost_txt = ", ".join(parts)
    if D:
        vals = list(au.values()); p_a = sum(v == "passed" for v in vals)          # FR §9.6 item 2: one form only
        if p_a == d:
            aw = "exploratory, audited"
        elif f_audit == d:
            aw = f"exploratory; {f_audit} audit-failed"
        elif all(v != "passed" and v != "failed" for v in vals):
            aw = "exploratory, not audited"
        else:                                         # any mixture of passed, failed and not run
            aw = f"exploratory; {p_a}/{d} audit-passed"
        cost_txt += f"; {d} {'was' if d == 1 else 'were'} unexpectedly better ({_rng(y)} %; {aw})"   # FR §8.4 (b)
    if n_m == 0:
        vm_txt = "Violation-minutes: not tested (no feasible configuration)."                   # FR §9.6 item 3
    else:
        def vc(v, first):
            return (f"all {n_m}" if v == n_m and d == 0 else f"{v} of {n_m}") if first or v == n_m else str(v)
        vp = []
        for key, word in (("m1", "non-inferior"), ("m2", "inconclusive"), ("m3", "higher")):
            if m[key]:
                vp.append(f"{word} in {vc(m[key], not vp)}")
        vm_txt = "Violation-minutes: " + ", ".join(vp) + "."
    out = dict(n=N_SLOTS, a=n["a"], b=n["b"], c=n["c"], e=n["e"], n_m=n_m, c_vm=cp, k=k, k_any=k_any, d=d, f=f, failed_slots=fails, no_feasible_slots=nfs,
               f_audit=f_audit, p_audit=sum(v == "passed" for v in au.values()), m1=m["m1"], m2=m["m2"], m3=m["m3"], x=x, y=y, classes=cls,
               d_cells=[c.cell for c in D], audits=au,
               cost_clause=f"our nested-learning estimator was {cost_txt}.", vm_clause=vm_txt)
    if f4 is not None:
        dc = droop_clause(f4)
        out.update(x1=dc["x1"], x2=dc["x2"], v=dc["v"], r=dc["r"], n_d=dc["n_d"], droop_failed_slots=dc["failed_slots"],
                   droop_no_feasible_slots=dc["no_feasible_slots"], droop_clause=dc["clause"])
        out["text"] = abstract_text(out)
    return out


# FR_ruling_B24_B25 §1 (final, §9.4): the fixed sentences of the abstract, verbatim; the three filled clauses go in.
ABSTRACT_FIXED = (
    "We benchmark adaptive sensitivity estimators feeding one fixed online-feedback-optimisation Volt/VAR controller, "
    "stability-certified on a sampled operating envelope, in PV-rich feeders. None of 15 feeder–regime cells passed "
    "both gates for adaptive estimation: identifiability and pre-specified value. Where topology changes were "
    "identifiable (33-bus), perfect sensitivity knowledge is worth on average 0.18–0.35 % of the no-control cost by "
    "weighting (95 % CIs within 0.03–0.48; t-interval 0.58, marginal; controller-dependent), mostly in one post-hoc "
    "configuration (0.52 %, exploratory); where value is larger (post-fault MV feeder, 0.37 %), changes are "
    "unidentifiable.")
ABSTRACT_VS_C = "Versus the best tuned non-oracle alternative (adaptive, droop included), "
ABSTRACT_NULL = ("Where perfect knowledge is worth under 0.25 %, any estimator between baseline and oracle passes; "
                 "the null rests on the value gate.")
ABSTRACT_VS_DROOP = "Versus tuned local-voltage droop (not designed for this cost), "


def abstract_text(ab: dict) -> str:
    """The whole abstract (FR §1): fixed sentences + cost clause + VM clause + mandatory sentence + droop clause."""
    return " ".join([ABSTRACT_FIXED, ABSTRACT_VS_C + ab["cost_clause"], ab["vm_clause"], ABSTRACT_NULL,
                     ABSTRACT_VS_DROOP + ab["droop_clause"]])


OFO_DROOP = "certified OFO outperformed tuned droop"


def ofo_droop_wording(f4: list, cells: tuple) -> str:
    """D-027 §6 and §3 addendum: the 'outperformed' wording for B0 - B1 over `cells` (one cell, or MV-mix's three
    metric cells) only if EVERY cost contrast there is W and no VM or VI contrast is L, all after Holm F4.
    Otherwise the trade-off is named. Zero VM and VI is stated."""
    ts = [t for t in f4 if t["cell"] in cells and t["arm"] == "B0" and t["vs"] == "B1"]
    if len(ts) != 3 * len(cells):
        raise ValueError(f"B0 - B1 needs cost, VM and VI in each of {cells}")
    cost = [t for t in ts if t["metric"] == "cost"]; viol = [t for t in ts if t["metric"] != "cost"]
    zero = all(t["all_zero"] for t in viol)
    if all(t["code"] == "W" for t in cost) and not any(t["code"] == "L" for t in viol):
        txt = OFO_DROOP + (" (violation-minutes and the violation integral are 0 for both; the claim rests on cost "
                           "alone)" if zero else "")
        return txt
    parts = [f"{t['metric']} {t['cell']}: {t['code']}" for t in ts]
    return "trade-off, no 'outperformed' wording: " + "; ".join(parts)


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
    S.check_ceiling(ceiling)
    m = S.E_HALF_CEILING * float(ceiling["mean"])
    req = max(S.required_margin(iv) for iv in cost)
    if not ceiling["lo"] > 0:
        code = "not applicable (no positive value demonstrated)"
    elif req > m:
        code = "not powered"
    else:
        code = "pass" if all(S.tost(iv, m) for iv in cost) else "not shown"
    return dict(cell=cell, family="E", margin=m, required=req, code=code,
                label=f"E: TOST at ½ × G2 ceiling (±{m:.3f} {UNIT}; required {req:.3f} {UNIT}): {code}")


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


BUDGET_BAND = 0.05        # +-5 % of N3 (prereg §A6 items 7-8; the rule of protocol.budget.table, A6)


def budget_flag(value: float, n3: float, band: float = BUDGET_BAND) -> str:
    """Item 9 (b): an arm's budget flag against N3 on one count (S or U): 'ok' within +-band, else 'L' (lighter) or
    'H' (heavier). Same rule as protocol.budget.table (A6). Flags never exclude an arm (prereg §A6 item 8)."""
    if not (np.isfinite(value) and np.isfinite(n3)) or n3 <= 0:
        raise ValueError(f"budget flag: N3 {n3}, arm {value}")
    return "ok" if abs(value / n3 - 1) <= band else ("L" if value < n3 else "H")


def reproduces(original: float, audit_estimate: float) -> bool:
    """Item 9 (c): same sign and at least half the size."""
    return np.sign(original) == np.sign(audit_estimate) and abs(audit_estimate) >= 0.5 * abs(original)
