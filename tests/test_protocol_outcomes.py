"""protocol.outcomes: gate codes (A1 §A4.5) and contrast outcomes (§A10.2) on hand-built intervals, the D-018
15-cell table (A5 §14.12), and one no-learning contrast from A5's G2 pickle."""
import pathlib
import pickle

import numpy as np
import pytest
from scipy import stats as st

from cvvbench.protocol import outcomes as O
from cvvbench.protocol import stats as S

G2 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3")


def ce(mean, lo, hi, t_hi=None):
    return dict(mean=mean, lo=lo, hi=hi, t_hi=hi if t_hi is None else t_hi)


def test_null_reason_rules():
    assert O.null_reason(True, ce(0.187, 0.028, 0.473, 0.584)) == "N-V (marginal)"
    assert O.null_reason(True, ce(0.077, 0.038, 0.127, 0.125)) == "N-V"
    assert O.null_reason(False, None) == "N-I"
    assert O.null_reason(False, ce(0.025, -0.001, 0.058)) == "N-I + N-V"
    assert O.null_reason(False, ce(0.365, 0.228, 0.536)) == "N-I (value not excluded)"
    # O-5: "marginal" applies to every N-V cell, K0-active or not (comm-ii: bootstrap upper 0.465, t upper 0.542)
    assert O.null_reason(False, ce(0.117, -0.058, 0.465, 0.542)) == "N-I + N-V (marginal)"
    assert O.null_reason(True, ce(0.524, 0.373, 0.713)).startswith("none")
    assert O.null_reason(True, ce(0.30, 0.10, 0.60)).startswith("KR-2")
    with pytest.raises(ValueError):
        O.null_reason(True, None)


def test_fifteen_cell_table_d018_rerun():
    """A5 §14.12 values (D-018 box, frozen controller): 0 of 15 eligible, F1 empty, codes unchanged."""
    cells = [dict(cell="33-i", k0_active=False, ceiling=None),
             dict(cell="33-ii", k0_active=True, ceiling=ce(0.187, 0.028, 0.473, 0.584)),
             dict(cell="33-ii-T5", k0_active=True, ceiling=ce(0.524, 0.373, 0.713, 0.708), exploratory=True),
             dict(cell="33-iii", k0_active=True, ceiling=ce(0.077, 0.038, 0.127, 0.125)),
             dict(cell="MV-rural (i)", k0_active=False, ceiling=None),
             dict(cell="MV-rural (ii)", k0_active=False, ceiling=ce(0.025, -0.001, 0.058)),
             dict(cell="MV-rural (iii)", k0_active=False, ceiling=ce(0.365, 0.228, 0.536)),
             dict(cell="urban (ii)", k0_active=True, ceiling=ce(-0.002, -0.220, 0.166, 0.208)),
             dict(cell="comm (ii)", k0_active=False, ceiling=ce(0.117, -0.058, 0.465, 0.542))]
    cells += [dict(cell=c, k0_active=False, ceiling=None) for c in
              ("semiurb (i)", "semiurb (ii)", "semiurb (iii)", "urban (i)", "urban (iii)", "comm (i)", "comm (iii)")]
    rows = O.gate_table(cells)
    main = [r for r in rows if r["cell"] != "33-ii-T5"]
    assert len(main) == 15 and sum(r["eligible"] for r in main) == 0 and not any(r["in_F1"] for r in rows)
    code = {r["cell"]: r["code"] for r in rows}
    assert code["33-ii"] == "N-V (marginal)" and code["33-iii"] == "N-V" and code["urban (ii)"] == "N-V"
    assert code["MV-rural (iii)"] == "N-I (value not excluded)" and code["comm (ii)"] == "N-I + N-V (marginal)"
    assert code["MV-rural (ii)"] == "N-I + N-V"
    t5 = next(r for r in rows if r["cell"] == "33-ii-T5")
    assert t5["eligible"] and not t5["in_F1"]                       # Q-2: exploratory, outside F1 whatever its value


def iv(est, half95, half90=None, se=None, proc="hier_boot", df=None):
    h90 = half95 * 0.84 if half90 is None else half90
    se = half95 / 1.96 if se is None else se
    boot = None if df is not None else est + se * st.norm.ppf((np.arange(4000) + 0.5) / 4000)
    return S.Interval(proc, est, (est - half95, est + half95), (est - h90, est + h90), se, df, boot)


def shift(ivs, d):
    return [S.Interval(i.procedure, i.estimate + d, (i.ci95[0] + d, i.ci95[1] + d), (i.ci90[0] + d, i.ci90[1] + d),
                       i.se, i.df, None if i.boot is None else i.boot + d) for i in ivs]


NONLABEL = dict(mean=1.0, lo=0.6, hi=1.4)          # a ceiling well above the margin (not a label cell)


def fill(cost, kw):
    """Mandatory inputs (A10 F-1 to F-3) with neutral defaults: VM NI shown, (arm - U1) = Delta + tuning gap (the old
    fixed-gap reading), the reference set 1 % above the arm, and a non-label ceiling."""
    kw.setdefault("comparator_excess", 0.19)
    kw.setdefault("vm", [iv(0.0, 0.3, proc=i.procedure, df=i.df) for i in cost])
    kw.setdefault("vs_u1", shift(cost, abs(kw["comparator_excess"])))
    kw.setdefault("vs_R", {"B0": shift(cost, 1.0)})
    kw.setdefault("ceiling", NONLABEL)
    return kw


def K(cell, contrast, cost, gap=0.19, **kw):
    kw["comparator_excess"] = gap
    return O.Contrast(cell=cell, contrast=contrast, cost=cost, **fill(cost, kw))


def C(cost, contrast="N3-vs-B6", **kw):
    return O.decide(O.Contrast(cell="33-ii", contrast=contrast, cost=cost, **fill(cost, kw)))


def f2_roster(cs, ni=()):
    keys = [O.test_key(c) for c in cs] + [(c.cell, c.arm, "B0", "vm_ni") for c in cs]
    return keys + [O.test_key(t) for t in ni if O.test_key(t) not in keys]


def test_tie_lose_inconclusive():
    assert C([iv(0.01, 0.05), iv(0.01, 0.06, df=4, proc="draw_t")]).code == "T"
    assert C([iv(0.30, 0.10), iv(0.30, 0.12, df=4, proc="draw_t")]).code == "L"
    c = C([iv(0.01, 0.05), iv(0.01, 0.40, df=4, proc="draw_t")])          # t-interval too wide: procedures disagree
    assert c.code == "inconclusive" and c.per_procedure == ["T", "inconclusive"]


def test_power_rule_blocks_a_lucky_tie():
    """CI inside the margin but SE so large that the required margin exceeds 0.25 -> never 'tie' (§A10.4 rule)."""
    c = C([S.Interval("two_stage", 0.0, (-0.2, 0.2), (-0.2, 0.2), 0.1)])  # 2.93 * 0.1 = 0.29 > 0.25
    assert c.code == "inconclusive" and any("required margin" in f for f in c.flags)


def test_vm_noninferiority_not_shown_vs_harm():
    vm = [iv(0.5, 0.8), iv(0.5, 0.9, df=4, proc="draw_t")]            # upper 95 % limits 1.3 / 1.4 > +1 VM
    cost = [iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")]
    assert C(cost, vm=vm, rules=O.LITERAL).code == "L"                 # literal v2.5: NI not shown -> lose
    assert C(cost, vm=vm).code == "inconclusive"                       # D-023 O-3: harm not shown -> inconclusive
    harm = [iv(2.5, 0.8), iv(2.5, 0.9, df=4, proc="draw_t")]            # lower limits 1.7 / 1.6 > +1 VM
    assert C(cost, vm=harm).code == "L"
    r = O.vm_noninferiority("33-ii", [iv(0.0, 0.5), iv(0.0, 0.6, df=4, proc="draw_t")])
    assert r["holds"] and r["code"] == "NI"


def test_win_only_in_an_eligible_cell():
    cost = [iv(-1.0, 0.2), iv(-1.0, 0.3, df=4, proc="draw_t")]
    assert C(cost, comparator_excess=2.0, eligible=True).code == "W"
    c = C(cost, comparator_excess=2.0, eligible=False)
    assert c.code == "exceeds prediction" and any("item 9" in f for f in c.flags)
    # relative rule: a 1.0 % reduction of a 10 % comparator excess is < 15 % -> not a win, not a tie (outside margin)
    assert C(cost, comparator_excess=10.0, eligible=True).code == "inconclusive"
    # a VM reduction >= 1 is required where the cell's VM ceiling >= 1
    vm = [iv(-0.2, 0.3), iv(-0.2, 0.3, df=4, proc="draw_t")]
    assert C(cost, comparator_excess=2.0, eligible=True, vm=vm, vm_ceiling_ge1=True).code == "inconclusive"


def test_gain_beyond_oracle_gap_is_audited():
    c = C([iv(-0.3, 0.05), iv(-0.3, 0.06, df=4, proc="draw_t")], comparator_excess=0.19)
    assert c.code == "exceeds prediction" and "comparator-to-U1 gap" in c.flags[-1]


def bt(est, se, B=4000):
    """Bootstrap-type interval with a deterministic normal bootstrap distribution (so p-values are defined)."""
    boot = est + se * st.norm.ppf((np.arange(B) + 0.5) / B)
    return S.Interval("two_stage", est, S.percentile_ci(boot, .95), S.percentile_ci(boot, .90), se, None, boot)


def test_holm_f2_downgrades_borderline_ties():
    cs = [C([bt(0.0, 0.08)], f"N{i}-vs-B6", vm=[bt(0.0, 0.2)]) for i in range(6)]
    assert all(c.code == "T" for c in cs)                               # p ~ 0.0009 each
    out = O.apply_family(cs, "F2", f2_roster(cs))
    assert all(c.code == "T" for c in cs) and len(out) == 12               # 6 x 0.0009 < 0.05: Holm keeps them
    # six ties at est 0.1, SE 0.085: each passes alone (TOST p ~ 0.04 < 0.05), but not after Holm
    cs = [C([bt(0.1, 0.085)], f"N{i}-vs-B6", vm=[bt(0.0, 0.2)]) for i in range(6)]
    assert all(c.code == "T" for c in cs)
    out = O.apply_family(cs, "F2", f2_roster(cs))
    assert all(c.code == "inconclusive" and p > 0.05 for c, p in out if isinstance(c, O.Contrast))
    with pytest.raises(ValueError, match="roster"):
        O.apply_family(cs, "F2")                                        # D-027 §3: no roster, no Holm
    with pytest.raises(ValueError, match="roster mismatch"):
        O.apply_family(cs[:5], "F2", f2_roster(cs))


def test_holm_f2_includes_vm_noninferiority_tests():
    """O-4: the VM NI tests are in F2 and are adjusted together with the TOSTs."""
    cs = [C([bt(0.0, 0.08)], f"N{i}-vs-B6") for i in range(3)]
    ni = [O.vm_noninferiority("33-ii", [bt(0.0, 0.5)], f"N{i}-vs-B0") for i in range(3)]  # NI alone: p = 2 x 0.023 = 0.046
    assert all(t["code"] == "NI" for t in ni)
    out = O.apply_family(cs, "F2", f2_roster(cs), ni_tests=ni)
    assert len(out) == 6 and all(t["code"] == "not shown" for t in ni)
    assert all(c.code == "inconclusive" and O.FLAG_HOLM_VM in c.flags for c in cs)   # each T is linked to its own VM test


def test_bootstrap_p_value_has_no_normal_fallback():
    with pytest.raises(ValueError):
        S.p_tost(S.Interval("two_stage", 0.0, (-0.1, 0.1), (-0.08, 0.08), 0.05), 0.25)


def test_exploratory_contrast_not_adjusted():
    e = C([iv(0.01, 0.05)], exploratory=True)
    with pytest.raises(ValueError):
        O.apply_family([e], "F2", [O.test_key(e)])                      # E never enters F2
    out = O.apply_family([e], "E", [O.test_key(e)])
    assert e.code == "T" and out[0][1] == max(S.p_tost(i, 0.25) for i in e.cost)


def test_mechanism_audit_reproduces():
    neg, pos = [iv(-0.5, 0.2)], [iv(-0.1, 0.2)]
    assert O.mechanism_credit({"N1-N0": neg, "N3-N2": neg, "N2-N0": neg, "N3-N1": pos}) == dict(M1=True, M2=False)
    assert O.audit(True, True, True, True) == "exploratory"
    assert O.audit(True, True, False, True).startswith("defect: (c)")
    assert O.reproduces(-0.6, -0.31) and not O.reproduces(-0.6, -0.29) and not O.reproduces(-0.6, 0.4)


def test_pipeline_on_g2_pickle_b0_vs_imm():
    """No-learning contrast B0_X0 - IMM on the 33-iii G2 windows of the D-018 re-run (days as pseudo-draws, the
    two seeds as seeds): the pipeline gives a loss for B0, consistent with RERUN-16 (0.443 [0.277, 0.627])."""
    p = G2 / "resK2_ii_iii_rb0.25_ab0.15_box.pkl"
    if not p.exists():
        pytest.skip("A5 G2 pickle not available")
    d = pickle.load(open(p, "rb")); Mi = d["methods"]; a, b = Mi.index("B0_X0"), Mi.index("IMM")
    runs = {}
    for r in d["res"]:
        if r["fam"] != "iii":
            continue
        J = r["Jt"][60:180].sum(0); x = 100 * (J[a] - J[b]) / J[0]
        runs.setdefault((r["day"], r["seed"]), []).append((r["key"], r["m0"], x))
    runs = {k: [x for *_, x in sorted(v)] for k, v in runs.items()}
    pr = S.Paired.from_runs(runs)
    assert pr.n_draws == 6 and pr.estimate() == pytest.approx(0.443, abs=5e-4)
    c = O.decide(K("33-iii", "B0-vs-IMM", S.intervals(pr, S.analysis_rng("t"), B=1000, procs=("hier_boot", "draw_t"),
                                                  expected_draws=sorted(pr.draws)), 0.07))
    assert c.code == "L"


# ------------------------------------------- O-1..O-3: false-label rates on synthetic data, literal vs recommended
def _sim(rules, gap, true=0.0, vm_sd=None, R=300, seed=1):
    """Orchestrator's check (phase4/pilot_code/orch/outcome_rule_check.py): 5 draws x 10 seeds, SDs 0.01 % J_nc."""
    rng = np.random.default_rng(seed); n = {}
    for _ in range(R):
        p = S.Paired({d: true + rng.normal(0, .01) + rng.normal(0, .01, (1, 10)) for d in range(5)})
        P5 = dict(procs=("hier_boot", "draw_t"), expected_draws=range(5))
        cost = S.intervals(p, rng, B=300, **P5); kw = {}
        if vm_sd is not None:
            q = S.Paired({d: rng.normal(0, vm_sd) + rng.normal(0, vm_sd, (1, 10)) for d in range(5)})
            kw["vm"] = S.intervals(q, rng, B=300, **P5)
        code = O.decide(K("x", "y", cost, gap, rules=rules, **kw)).code
        n[code] = n.get(code, 0) + 1
    return {k: v / R for k, v in n.items()}


def test_o1_item9_point_trigger_false_alarms():
    lit = _sim(O.LITERAL, 0.0); rec = _sim(O.A5_PROPOSAL, 0.0)
    assert 0.40 <= lit.get("exceeds prediction", 0) <= 0.65          # literal: noise alone, about half
    assert rec.get("exceeds prediction", 0) <= 0.05                   # CI rule: at most the CI error rate
    assert rec.get("T", 0) >= 0.95


def test_o2_worse_but_inside_margin():
    lit = _sim(O.LITERAL, 0.19, true=0.03); rec = _sim(O.A5_PROPOSAL, 0.19, true=0.03)
    assert lit.get("L", 0) >= 0.95                                    # literal item 6: 'lose'
    assert rec.get("T", 0) >= 0.95                                    # recommended: T, flagged


def test_o3_noisy_vm_not_a_loss_under_harm_rule():
    lit = _sim(O.LITERAL, 0.19, vm_sd=1.5); rec = _sim(O.A5_PROPOSAL, 0.19, vm_sd=1.5)
    assert 0.40 <= lit.get("L", 0) <= 0.80                            # literal: NI not shown -> 'lose'
    assert rec.get("L", 0) <= 0.05 and rec.get("inconclusive", 0) >= 0.40


def test_o2_flag_text_and_rule_switch_validation():
    c = C([iv(0.05, 0.03), iv(0.05, 0.04, df=4, proc="draw_t")])
    assert c.code == "T" and c.worse and c.label.startswith("T: statistically worse, practically equivalent (Δ = +0.050")
    with pytest.raises(ValueError):
        C([iv(0.0, 0.05)], rules=dict(vm_fail="maybe"))


def test_ni_p_value_matches_two_sided_ci():
    """P-3 reading (a): p_ni <= 0.05 exactly when the two-sided 95 % upper limit is <= +1 VM."""
    for se in (0.45, 0.5, 0.52, 0.6):
        b = bt(0.0, se)
        assert (S.p_ni(b) <= 0.05) == S.vm_noninferior(b)


def test_ci_rule_no_not_significant_flag_on_a_significant_gain():
    """Wave-3 defect 1: under 'ci', a gain whose CI clears the gap gets the trigger, not the 'not significant' flag."""
    c = C([iv(-1.0, 0.1), iv(-1.0, 0.12, df=4, proc="draw_t")], comparator_excess=0.19, rules=O.A5_PROPOSAL)
    assert c.code == "exceeds prediction"
    assert any("gain exceeds the comparator-to-U1 gap (95 % CI)" in f for f in c.flags)
    assert not any("not significant" in f for f in c.flags)
    d = C([iv(-0.25, 0.2), iv(-0.25, 0.25, df=4, proc="draw_t")], comparator_excess=0.19, rules=O.A5_PROPOSAL)
    assert any("only, not significant" in f for f in d.flags)              # point beyond gap, CI not: flag only
    R = {"B5": [iv(-0.5, 0.1), iv(-0.5, 0.1, df=4, proc="draw_t")]}
    e = C([iv(-1.0, 0.1), iv(-1.0, 0.12, df=4, proc="draw_t")], rules=O.A5_PROPOSAL, vs_R=R)
    assert any("beats every arm of the reference set C- (95 % CI)" in f for f in e.flags)
    assert not any("below every arm of the reference set C- only" in f for f in e.flags)


def test_vm_holm_link_ruled():
    """FR wave-3 item 2: cost T, its VM NI passes alone (p 0.046) but fails after Holm F2."""
    def run(rule):
        cs = [O.decide(K("33-ii", f"N{i}-vs-B6", [bt(0.0, 0.08)], rules=None if rule is None else dict(vm_holm_link=rule)))
              for i in range(3)]
        ni = [O.vm_noninferiority("33-ii", [bt(0.0, 0.5)], f"N{i}-vs-B0") for i in range(3)]
        O.apply_family(cs, "F2", f2_roster(cs), ni_tests=ni)
        assert all(t["code"] == "not shown" for t in ni)
        return cs
    assert O.RULES["vm_holm_link"] == "inconclusive"                    # D-023 item 2
    assert all(c.code == "inconclusive" and O.FLAG_HOLM_VM in c.flags for c in run(None))
    assert all(c.code == "T" and not any("after Holm" in f for f in c.flags) for c in run("keep"))   # literal v2.5
    assert all(c.code == "T" and any("after Holm" in f for f in c.flags) for c in run("flag"))
    assert all(c.code == "inconclusive" for c in run("inconclusive"))


# ------------------------------------------------------------------------------------------ D-023 (ruled) rules
CE_33II = dict(mean=0.187, lo=0.028, hi=0.473)          # A5 §14.2, primary weighting, frozen controller
CE_33III = dict(mean=0.077, lo=0.050, hi=0.114)         # f31 c35, day clusters (O-6)
CE_33I = dict(mean=-0.006, lo=-0.011, hi=-0.001)        # 33-i proxy (A5 §14.6)
CE_MVII = dict(mean=0.025, lo=-0.001, hi=0.058)         # MV-mix (ii) (A5 §14.3)
CE_MVIII = dict(mean=0.365, lo=0.228, hi=0.536)         # MV-mix (iii)


def test_ruled_defaults():
    assert O.RULES == O.RULED == dict(item9_trigger="ci90", worse_inside_margin="T_flag", vm_fail="harm_shown",
                                      vm_holm_link="inconclusive")


def test_item9_at_90_percent_and_point_audit():
    # Delta -0.27 with gap 0.19: 90 % upper + gap = -0.01 < 0, 95 % upper + gap = +0.02 > 0
    cost = [iv(-0.27, 0.10, half90=0.07), iv(-0.27, 0.10, half90=0.07, df=4, proc="draw_t")]
    c = C(cost)
    assert c.code == "exceeds prediction" and any("(90 % CI)" in f for f in c.flags) and c.audit
    assert C(cost, rules=dict(item9_trigger="ci95")).code != "exceeds prediction"
    d = C([iv(-0.20, 0.05), iv(-0.20, 0.055, df=4, proc="draw_t")])      # point beyond the gap, CI not
    assert d.code == "T" and d.audit and not d.escalation and any("only, not significant" in f for f in d.flags)
    R = {"B5": [iv(-0.02, 0.05), iv(-0.02, 0.06, df=4, proc="draw_t")], "B6": [iv(-0.01, 0.05), iv(-0.01, 0.06, df=4, proc="draw_t")]}
    e = C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], vs_R=R)    # below every arm of R by point only
    assert e.code == "T" and e.escalation and e.audit and any("below every arm of the reference set C- only" in f for f in e.flags)
    R2 = {k: [iv(-0.2, 0.05), iv(-0.2, 0.06, df=4, proc="draw_t")] for k in ("B5", "B6")}
    f = C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], vs_R=R2)
    assert f.code == "exceeds prediction" and f.escalation and any("beats every arm of the reference set C- (90 % CI)" in x for x in f.flags)


def test_labels_d023():
    U = "% of the no-control cost"
    t = [iv(0.01, 0.05), iv(0.01, 0.06, df=4, proc="draw_t")]
    w = [iv(0.05, 0.03), iv(0.05, 0.04, df=4, proc="draw_t")]            # statistically worse, inside the margin
    a = C(t, ceiling=CE_33II)
    assert a.label_cell and a.label.startswith(f"T: within ±0.25 {U}, a margin larger than the entire value of perfect "
                                               "sensitivity knowledge in this cell (0.187 %)")
    assert "+5 % of the ceiling, [-21, +32] (hier_boot); [-27, +37] (draw_t)" in a.label      # every procedure's CI
    assert "[-0.040, +0.060] (hier_boot); [-0.050, +0.070] (draw_t)" in a.label
    assert "tie" not in a.label and O.claim_name(a) == f"non-inferiority at 0.25 {U}"
    b = C(w, ceiling=CE_33III)
    assert b.label.startswith(f"T: statistically worse, within ±0.25 {U}, a margin larger than the entire value of "
                              "perfect sensitivity knowledge in this cell (0.077 %)") and "of the ceiling" in b.label
    assert "equivalent" not in b.label
    for ce in (CE_33I, CE_MVII):                                            # G-2 cells
        g = C(w, ceiling=ce)
        assert g.label.startswith(f"T: statistically worse, within ±0.25 {U}, in a cell with no positive value demonstrated")
        assert "of the ceiling" not in g.label
        h = C(t, ceiling=ce)                                                # D-026 §3
        assert h.code == "T" and h.label.startswith(f"Non-inferiority at 0.25 {U}: Δ = +0.010 {U}, 95 % CI")
        assert h.label.endswith(f"no positive value demonstrated in this cell (G2 ceiling {ce['mean']:.3f} % "
                                f"[{ce['lo']:.3f}, {ce['hi']:.3f}])")
        assert not any(x in h.label for x in ("tie", "equivalent", "matched", "margin larger"))
    m = C(w, ceiling=CE_MVIII)                                              # margin below the ceiling
    assert not m.label_cell and m.label.startswith("T: statistically worse, practically equivalent") and O.claim_name(m) == "equivalence"
    n = C(w, ceiling=dict(mean=0.30, lo=0.10, hi=0.50), other_weightings=(0.20,))   # label cell under another weighting
    assert n.label_cell and "equivalent" not in n.label
    for x in (a, b, g, h, m, n, C([iv(0.3, 0.05)])):
        assert "J_nc" not in x.label                                        # D-026 §4
    s_ = O.summarise_ties([a, b, m, C([iv(0.3, 0.05)])])
    assert (s_["n_T"], s_["n_T_worse"], s_["n_T_label_cells"]) == (3, 2, 2) and s_["text"].startswith("2 of 3 T")
    with pytest.raises(ValueError):
        C(t, excess_from="evaluation")                                      # P-11


def test_e_half_ceiling_and_fr_power_figures():
    """D-023 §8 (3), with the A1 §A10.4 SEs (33-ii proxy 0.018; 33-iii 0.030). Both procedures must pass the power
    rule, so the binding required margin is the t one (3.67 SE): 33-ii 0.066 (FR quotes the normal 0.054), 33-iii
    0.110 (FR: 0.086)."""
    def cost(se):
        return [bt(0.0, se), S.Interval("draw_t", 0.0, (-2.776 * se, 2.776 * se), (-2.132 * se, 2.132 * se), se, 4)]
    r2 = O.e_half_ceiling("33-ii", cost(0.018), CE_33II)
    assert r2["code"] == "pass" and np.isclose(r2["margin"], 0.0935) and 0.064 < r2["required"] < 0.068
    assert np.isclose(S.required_margin(cost(0.018)[0]), 2.926 * 0.018, rtol=1e-3)            # 0.0527: FR's 0.054
    r3 = O.e_half_ceiling("33-iii", cost(0.030), CE_33III)
    assert r3["code"] == "not powered" and np.isclose(r3["margin"], 0.0385) and 0.108 < r3["required"] < 0.112
    assert O.e_half_ceiling("33-i", cost(0.01), CE_33I)["code"].startswith("not applicable")
    assert O.e_half_ceiling("33-ii", [bt(0.08, 0.018)] + cost(0.018)[1:], CE_33II)["code"] == "not shown"


def test_weakest_null():
    assert O.weakest_null(["N-V", "N-V (marginal)", "N-V"]) == "N-V (marginal)"
    assert O.weakest_null(["N-V", "KR-2 (mean below floor; value not excluded)"]).startswith("KR-2")
    assert O.weakest_null(["N-V", "N-V"]) == "N-V"
    assert O.null_reason(True, dict(mean=0.349, lo=0.057, hi=0.482, t_hi=0.480)) == "N-V"       # G-1 pooled
    assert O.null_reason(True, dict(mean=0.495, lo=0.042, hi=0.697, t_hi=0.9)).startswith("KR-2")


def test_ruled_rates_o1_detection_and_false_alarm():
    """D-023 rate pins (orchestrator design): noise alone with gap 0 rarely triggers item 9; a true gain of 0.05 %
    beyond a zero gap is detected."""
    assert _sim(O.RULED, 0.0).get("exceeds prediction", 0) <= 0.07
    assert _sim(O.RULED, 0.0, true=-0.05).get("exceeds prediction", 0) >= 0.95
    assert _sim(O.RULED, 0.19, true=0.03).get("T", 0) >= 0.95
    r = _sim(O.RULED, 0.19, vm_sd=1.5)
    assert r.get("L", 0) <= 0.05


def test_d024_d025_texts():
    assert "passes the test at ±0.25 % of the no-control cost" in O.MANDATORY_SENTENCE
    assert "pre-specified value gate (rule fixed before the values were computed)" in O.MANDATORY_SENTENCE
    assert "equivalence test" not in O.MANDATORY_SENTENCE and "J_nc" not in O.MANDATORY_SENTENCE
    R = {"B5": [iv(-0.02, 0.05), iv(-0.02, 0.06, df=4, proc="draw_t")]}
    e = C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], vs_R=R)
    assert e.escalation and not any("CPU-h" in f for f in e.flags) and any("KR-6" in f for f in e.flags)
    assert S.B_3DRAW == S.B_33I == S.B_MAIN == 10_000
    import inspect
    assert inspect.signature(S.block_intervals).parameters["B"].default == 10_000
    assert inspect.signature(S.intervals).parameters["B"].default == 10_000


def test_33i_needs_both_block_procedures():
    """D-026 §1: block7 and block28 are two procedures; each code needs both; Holm p = max over both."""
    b7 = bt(0.0, 0.05); b7.procedure = "block7"
    b28 = bt(0.0, 0.12); b28.procedure = "block28"                     # required margin 2.93 x 0.12 = 0.35 > 0.25
    c = O.decide(K("33-i", "N3-vs-B6", [b7, b28]))
    assert c.per_procedure == ["T", "inconclusive"] and c.code == "inconclusive"
    assert "(block7)" in c.label and "(block28)" in c.label
    b7b = bt(0.0, 0.05); b7b.procedure = "block28"
    assert O.decide(K("33-i", "N3-vs-B6", [b7, b7b])).code == "T"
    e = O.decide(K("33-i", "N3-vs-B6", [b7, b28]))
    p_both = O.apply_family([e], "F2", f2_roster([e]))[0][1]
    assert np.isclose(p_both, max(S.p_tost(b7, 0.25), S.p_tost(b28, 0.25)))


# ------------------------------------------------------------------- A10 F-1..F-4, D-027 §2-§4 (silent paths closed)
def test_mandatory_inputs_refused_when_missing():
    t = [iv(0.01, 0.05), iv(0.01, 0.06, df=4, proc="draw_t")]
    for k in ("vm", "vs_u1", "vs_R", "ceiling"):
        kw = fill(t, {}); kw[k] = None
        with pytest.raises(ValueError):
            O.decide(O.Contrast("33-ii", "N3-vs-B6", t, **kw))
    with pytest.raises(ValueError, match="boot_lo"):                     # F-1: the old keys are refused
        C(t, ceiling=dict(mean=0.1, boot_lo=0.0, boot_hi=0.2))
    with pytest.raises(ValueError):
        C(t, ceiling=dict(mean=0.1))                                     # no CI
    with pytest.raises(ValueError, match="procedures"):
        C(t, vm=[iv(0.0, 0.3)])                                          # VM under fewer procedures
    for bad in ("U1", "N2", "B8(30)", "B7"):
        with pytest.raises(ValueError, match="reference set"):
            C(t, vs_R={bad: shift(t, 1.0)})
    for bad in ("N3", "N1", "U1", "B_nc"):                                # B-3: never the comparator
        with pytest.raises(ValueError, match="comparator"):
            C(t, contrast=f"N3-vs-{bad}")


def test_g2_ceiling_output_feeds_e_and_labels_directly():
    """A10 F-1 (synth5): stats.g2_ceiling's dict goes straight in; the E test is no longer skipped."""
    rng = np.random.default_rng(3)
    vals = rng.normal(0.4, 0.05, 60); cl = np.repeat(np.arange(12), 5)
    g = S.g2_ceiling(vals, cl, rng, B=500)
    assert g["lo"] > 0
    e = O.e_half_ceiling("33-ii", [iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], g)
    assert e["code"] == "pass"
    c = C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], ceiling=g)
    assert c.code == "T" and not c.label_cell


def test_exceeds_prediction_uses_evaluation_gap_not_tuning_gap():
    """A10 F-3 (synth2): the same evaluation data give the same code whatever the tuning gap (which sets the margin)."""
    cost = [iv(-0.12, 0.05), iv(-0.12, 0.06, df=4, proc="draw_t")]
    u1 = shift(cost, 0.05)                                               # evaluation: N3 - U1 = -0.07, CI below 0
    a = C(cost, comparator_excess=0.01, vs_u1=u1); b = C(cost, comparator_excess=0.30, vs_u1=u1)
    assert a.code == b.code == "exceeds prediction"
    u1b = shift(cost, 0.40)                                              # evaluation gap large: no trigger
    assert C(cost, comparator_excess=0.01, vs_u1=u1b).code == C(cost, comparator_excess=0.30, vs_u1=u1b).code == "T"


def test_failed_run_rule():
    t = [iv(0.01, 0.05), iv(0.01, 0.06, df=4, proc="draw_t")]
    c = C(t, run_failures=7, failure_rule_hit=True)
    assert c.code == "inconclusive (run failures: 7)"
    d = C(t, run_failures=2)
    assert d.code == "T" and any("never imputed" in f for f in d.flags)
    ni = O.vm_noninferiority("33-ii", [iv(0.0, 0.3)], "N3-vs-B0", cert_breach=True)
    assert ni["code"] == "not shown (certificate breach)" and not ni["holds"]


def test_f3_f4_f5_holm_and_rosters():
    rng = np.random.default_rng(0)
    def d(est, metric="cost", arm="N1", vs="N0", cell="33-ii"):
        return O.difference_test(cell, arm, vs, metric, [bt(est, 0.1), iv(est, 0.25, df=4, proc="draw_t")])
    f3 = [d(-1.5, arm="N1", vs="N0"), d(-0.05, arm="N3", vs="N2"), d(-1.5, arm="N2", vs="N0"), d(1.5, arm="N3", vs="N1")]
    out = O.apply_family(f3, "F3", [O.test_key(t) for t in f3])
    assert [t["code"] for t in f3] == ["W", "no difference shown", "W", "L"] and len(out) == 4
    with pytest.raises(ValueError, match="roster mismatch"):
        O.apply_family(f3[:3], "F3", [O.test_key(t) for t in f3])
    # Holm: 20 borderline F4 tests, each p ~ 0.03 alone, none survives
    def d1(est, metric, arm, vs, cell="33-ii"):
        return O.difference_test(cell, arm, vs, metric, [bt(est, 0.1)])
    f4 = [d1(-0.22, m, "B0", "B1", c) for c in ("33-i", "33-ii", "33-iii", "MV-mix:background", "MV-mix:ii", "MV-mix:iii")
          for m in ("cost", "VM", "VI")] + [d1(-0.22, "cost", "B6", "B0"), d1(-0.22, "cost", "B7", "B0")]
    assert len(f4) == 20 and all(t["code"] == "W" for t in f4)
    O.apply_family(f4, "F4", [O.test_key(t) for t in f4])
    assert all(t["code"] == "no difference shown" for t in f4)
    f5 = [O.vm_noninferiority("33-iii", [bt(0.0, 0.3)], f"{a}-vs-B0") for a in ("B2", "B4")]
    with pytest.raises(ValueError, match="holds only"):
        O.apply_family(f5, "F4", [O.test_key(t) for t in f5])            # NI test in F4
    O.apply_family(f5, "F5", [O.test_key(t) for t in f5])
    assert all(t["code"] == "NI" and t["holm_pass"] for t in f5)


def test_ofo_droop_wording():
    def d(est, metric, cell, zero=False):
        ivs = [S.Interval("draw_t", 0.0, (0.0, 0.0), (0.0, 0.0), 1e-9, 4)] if zero else [iv(est, 0.1, df=4, proc="draw_t")]
        return O.difference_test(cell, "B0", "B1", metric, ivs)
    mv = ("MV-mix:background", "MV-mix:ii", "MV-mix:iii")
    good = [d(-1.0, "cost", c) for c in mv] + [d(0.0, m, c, zero=True) for c in mv for m in ("VM", "VI")]
    assert O.ofo_droop_wording(good, mv).startswith(O.OFO_DROOP) and "rests on cost alone" in O.ofo_droop_wording(good, mv)
    one_short = [d(-1.0, "cost", c) for c in mv[:2]] + [d(0.0, "cost", mv[2])] + good[3:]
    assert O.ofo_droop_wording(one_short, mv).startswith("trade-off")     # all three cost contrasts must be W
    vm_worse = good[:3] + [d(2.0, "VM", mv[0])] + good[4:]
    assert O.ofo_droop_wording(vm_worse, mv).startswith("trade-off")
    with pytest.raises(ValueError):
        O.ofo_droop_wording(good[:5], mv)


# ----------------------------------------------------------------------------- D-028 §5.1, §5.2: abstract counts
SLOTS = ("33-i", "33-ii", "33-iii", "MV-mix:background", "MV-mix:ii", "MV-mix:iii")


def _f2(costs, vms=None, u1=None):
    t2 = [bt(0.0, 0.05)]
    cs = [O.decide(K(s, "N3-vs-B6", c, vm=(vms or {}).get(s, [bt(0.0, 0.2)]), **({"vs_u1": u1[s]} if u1 and s in u1 else {})))
          for s, c in zip(SLOTS, costs)]
    return O.apply_family(cs, "F2", f2_roster(cs))


def test_abstract_partitions_sum_to_six_and_d_overlaps():
    ok, worse, loss, wide = [bt(0.0, 0.05)], [bt(0.12, 0.05)], [bt(1.0, 0.1)], [bt(0.0, 0.3)]
    u1 = {"33-ii": [bt(-0.10, 0.03)]}                       # N3 below U1 by 90 % CI: item 9 (ii), CI form
    out = _f2([ok, ok, worse, loss, wide, ok], vms={"MV-mix:iii": [bt(3.0, 0.2)], "MV-mix:ii": [bt(0.5, 0.5)]}, u1=u1)
    r = O.abstract_counts(out, audits={"33-ii": "passed"})
    assert r["a"] + r["b"] + r["c"] == 6 and r["m1"] + r["m2"] + r["m3"] == 6
    c2 = next(t for t, _ in out if isinstance(t, O.Contrast) and t.cell == "33-ii")
    assert c2.code == "exceeds prediction" and r["classes"]["33-ii"] == "a"        # [d] overlays its T class
    assert r["d"] == 1 and r["d_cells"] == ["33-ii"] and r["f"] == 0
    assert r["classes"]["MV-mix:background"] == "c"
    assert r["classes"]["MV-mix:iii"] == "c"                 # cost fine, VM harm: a loss under O-3 (x = its cost, 0.00)
    assert r["classes"]["MV-mix:ii"] == "b" and (r["a"], r["b"], r["c"]) == (3, 1, 2)
    assert (r["m1"], r["m2"], r["m3"]) == (4, 1, 1) and r["k"] == 1
    assert "1 was unexpectedly better (0.00 %; exploratory, audited)" in r["cost_clause"]
    assert "(1 statistically worse)" in r["cost_clause"]
    assert "worse in 2 (1.00 %; 1 via violation-minutes)" in r["cost_clause"]       # D-028 §6.2: VM-only out of [x]
    assert r["c_vm"] == 1 and r["x"] == [1.0]
    assert r["vm_clause"] == "Violation-minutes: non-inferior in 4 of 6, inconclusive in 1, higher in 1."
    assert "(0.00 %; exploratory; 1 audit-failed)" in O.abstract_counts(out, audits={"33-ii": "failed"})["cost_clause"]
    assert "(0.00 %; exploratory, not audited)" in O.abstract_counts(out)["cost_clause"]    # FR §9.6: comma
    for t, _ in out:
        if isinstance(t, O.Contrast) and t.cell == "33-ii":
            t.item9 = []
    assert O.abstract_counts(out)["d"] == 0                 # point form alone never counts in [d]


def test_abstract_all_non_inferior_and_slot_count_enforced():
    out = _f2([[bt(0.0, 0.05)]] * 6)
    r = O.abstract_counts(out)
    assert (r["a"], r["b"], r["c"], r["d"]) == (6, 0, 0, 0)
    assert r["cost_clause"] == "our nested-learning estimator was non-inferior at 0.25 % of the no-control cost in all 6 comparisons."
    assert r["vm_clause"] == "Violation-minutes: non-inferior in all 6."
    with pytest.raises(ValueError):
        O.abstract_counts(out[:-1])


def test_abstract_vm_only_losses_and_droop_clause():
    vmh = [bt(3.0, 0.2)]
    out = _f2([[bt(0.0, 0.05)]] * 6, vms={"33-i": vmh, "33-iii": vmh})
    r = O.abstract_counts(out)
    assert (r["c"], r["c_vm"], r["x"], r["m3"]) == (2, 2, [], 2)
    assert "worse in 2 (via violation-minutes)" in r["cost_clause"]
    def d(est, metric, cell, half=0.05):
        return O.difference_test(cell, "B0", "B1", metric, [bt(est, half)])
    f4 = ([d(e, "cost", c) for e, c in zip((-0.9, -0.3, -1.2, -0.5, -0.4, -0.6), SLOTS)]
          + [d(-2.0, "VM", c) for c in SLOTS[:2]] + [d(0.0, "VM", c) for c in SLOTS[2:5]] + [d(+2.0, "VM", SLOTS[5])]
          + [d(0.0, "VI", c) for c in SLOTS])
    O.apply_family(f4, "F4", [O.test_key(t) for t in f4])
    q = O.abstract_counts(out, f4=f4)
    assert (q["x1"], q["x2"], q["v"], q["r"]) == (-1.2, -0.3, 2, 1)
    assert q["droop_clause"] == "the nominal-model controller changed cost -1.20–-0.30 %; violation-minutes fell in 2 of 6, rose in 1."
    none = [t for t in f4 if t["metric"] != "VM"] + [d(0.0, "VM", c) for c in SLOTS]
    O.apply_family(none, "F4", [O.test_key(t) for t in none])
    assert O.droop_clause(none)["clause"].endswith("violation-minutes fell in none of 6.")
    with pytest.raises(ValueError):
        O.droop_clause(f4[:5])


# ------------------------------------------------------------------------------- FR B24/B25 §8.1-§8.6, §8.10
def test_worse_flag_needs_every_procedure_and_prints_j_of_J():
    one = C([iv(0.05, 0.03), iv(0.05, 0.06, df=4, proc="draw_t")])          # 95 % CI excludes 0 under 1 of 2
    assert one.code == "T" and not one.worse and one.worse_any and one.worse_j == 1
    assert "worse under 1 of 2 procedures" in one.flags and not one.label.startswith("T: statistically worse")
    both = C([iv(0.05, 0.03), iv(0.05, 0.04, df=4, proc="draw_t")])
    assert both.worse and both.worse_j == 2 and "worse under 2 of 2 procedures" in both.flags
    nil = C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")])
    assert "worse under 0 of 2 procedures" in nil.flags and not nil.worse_any
    w1 = [iv(0.05, 0.03, proc="two_stage"), iv(0.05, 0.06, df=4, proc="draw_t")]
    w2 = [iv(0.05, 0.03, proc="two_stage"), iv(0.05, 0.04, df=4, proc="draw_t")]
    ok = [iv(0.0, 0.05, proc="two_stage"), iv(0.0, 0.06, df=4, proc="draw_t")]
    cs = [O.decide(K(s, "N3-vs-B6", c, vm=[iv(0.0, 0.2, proc="two_stage"), iv(0.0, 0.2, df=4, proc="draw_t")]))
          for s, c in zip(SLOTS, [w1, w2, ok, ok, ok, ok])]
    r = O.abstract_counts(O.apply_family(cs, "F2", f2_roster(cs)))
    assert (r["k"], r["k_any"]) == (1, 2) and "(1 statistically worse)" in r["cost_clause"]


def test_zero_spread_flags():
    c5 = S.Interval("hier_boot", 0.5, (0.5, 0.5), (0.5, 0.5), 0.0, None, np.full(10, 0.5))
    c0 = S.Interval("hier_boot", 0.0, (0.0, 0.0), (0.0, 0.0), 0.0, None, np.zeros(10))
    assert O.difference_test("33-ii", "B0", "B1", "VM", [c5])["flags"] == [O.SAME_DIFF]
    assert O.difference_test("33-ii", "B0", "B1", "VM", [c0])["flags"] == [O.IDENTICAL]
    assert O.vm_noninferiority("33-ii", [c5], "N3-vs-B0")["flags"] == [O.SAME_DIFF]
    assert O.SAME_DIFF in O.difference_test("33-ii", "B0", "B1", "VM", [c5])["label"]
    assert not S.identical(c5) and S.same_difference(c5) and S.identical(c0) and not S.same_difference(c0)


def test_d_positive_never_writes_all_6_and_void_is_never_a_number():
    u1 = {"33-ii": [bt(-0.10, 0.03)]}
    out = _f2([[bt(0.0, 0.05)]] * 6, u1=u1)
    r = O.abstract_counts(out, audits={"33-ii": "passed"})
    assert r["d"] == 1 and "in 6 of 6 comparisons" in r["cost_clause"] and "all 6" not in r["cost_clause"]
    assert r["vm_clause"] == "Violation-minutes: non-inferior in 6 of 6."
    def d(ivs, metric, cell, **kw):
        return O.difference_test(cell, "B0", "B1", metric, ivs, **kw)
    void = [S.void_interval("hier_boot")]
    f4 = ([d([bt(-0.5, 0.05)], "cost", c) for c in SLOTS[:5]] + [d(void, "cost", SLOTS[5])]
          + [d([bt(0.0, 0.05)], m, c) for c in SLOTS for m in ("VM", "VI")])
    O.apply_family(f4, "F4", [O.test_key(t) for t in f4])
    with pytest.raises(ValueError, match="void interval"):
        O.droop_clause(f4)                                               # a void slot outside the failure rule
    f4b = ([d([bt(-0.5, 0.05)], "cost", c) for c in SLOTS[:5]] + [d(void, "cost", SLOTS[5], failure_rule_hit=True, run_failures=30)]
           + [d([bt(0.0, 0.05)], m, c) for c in SLOTS for m in ("VM", "VI")])
    O.apply_family(f4b, "F4", [O.test_key(t) for t in f4b])
    q = O.droop_clause(f4b)
    assert q["n_d"] == 5 and q["failed_slots"] == ["MV-mix:iii"] and q["clause"].endswith("fell in none of 5.")
    assert "no value (run failures)" in f4b[5]["label"]


def test_droop_clause_no_feasible_b1_and_abstract_word_count():
    nf = [O.no_feasible_test(c, "B0", "B1", O.METRIC_TESTS[m], m) for c in SLOTS for m in ("cost", "VM", "VI")]
    O.apply_family(nf, "F4", [O.test_key(t) for t in nf])
    q = O.droop_clause(nf)
    assert q["n_d"] == 0 and q["clause"] == "the droop comparison failed (no feasible droop configuration)."
    assert all(t["code"] == O.NO_FEASIBLE for t in nf)
    # the longest fill (every clause, failed audit) stays within 200 words (FR §9.4)
    ab = dict(cost_clause="our nested-learning estimator was non-inferior at 0.25 % of the no-control cost in 1 of 6 "
              "comparisons (1 statistically worse), inconclusive in 1 (1 with run failures), worse in 1 (0.40 %; 1 via "
              "violation-minutes), infeasible in 1; 2 were unexpectedly better (0.30–0.50 %; exploratory; 1 audit-failed).",
              vm_clause="Violation-minutes: non-inferior in 1 of 5, inconclusive in 2, higher in 2.",
              droop_clause="the nominal-model controller changed cost -1.20–-0.30 %; violation-minutes fell in 2 of 6, rose in 1.")
    assert len(O.abstract_text(ab).split()) == 200
    # FR §9.6 item 2: every audit form in the longest fill: all passed 199 words, the other three 200
    for aw, n in (("exploratory, audited", 199), ("exploratory, not audited", 200),
                  ("exploratory; 2 audit-failed", 200), ("exploratory; 1/2 audit-passed", 200)):
        ab2 = dict(ab, cost_clause=ab["cost_clause"].replace("exploratory; 1 audit-failed", aw))
        assert len(O.abstract_text(ab2).split()) == n, aw


D3 = ("33-i", "33-ii", "33-iii")


def _d3():
    """Three cells in [d] (N3 below U1 by its 90 % CI, cost T), so every audit mixture can be formed."""
    ok = [bt(0.0, 0.05)]
    return _f2([ok] * 6, u1={c: [bt(-0.10, 0.03)] for c in D3})


@pytest.mark.parametrize("sts, form", [
    (("passed",) * 3, "exploratory, audited"),                                   # FR §9.6 item 2: pure forms
    (("not run",) * 3, "exploratory, not audited"),
    (("failed",) * 3, "exploratory; 3 audit-failed"),
    (("passed", "failed", "failed"), "exploratory; 1/3 audit-passed"),           # every mixture
    (("passed", "passed", "not run"), "exploratory; 2/3 audit-passed"),
    (("failed", "not run", "not run"), "exploratory; 0/3 audit-passed"),
    (("passed", "failed", "not run"), "exploratory; 1/3 audit-passed"),
])
def test_audit_wording_one_form_per_mixture(sts, form):
    out = _d3()
    au = {c: s for c, s in zip(D3, sts) if s != "not run"}                     # 'not run' = absent from audits
    r = O.abstract_counts(out, audits=au)
    assert r["d"] == 3 and r["d_cells"] == list(D3)
    cc = r["cost_clause"]
    assert cc.endswith(f"; 3 were unexpectedly better (0.00 %; {form}).")   # range = cost estimates
    assert cc.count("audit") == 1                                             # exactly one form is printed
    assert r["f_audit"] == sts.count("failed") and r["p_audit"] == sts.count("passed")
    if "passed" in sts and len(set(sts)) > 1:
        assert "audit-passed" in cc                                           # a failed or missing audit always shows
    # the form's own words: 2 for 'audited', 3 for the others (FR §9.6 item 2: 199 vs 200 in the longest fill)
    assert len(form.split()) == (2 if form == "exploratory, audited" else 3)


def test_n3_infeasible_everywhere_reads_not_tested_and_all_6():
    """FR §9.6 item 3: e = 6, n_m = 0: 'infeasible in all 6' and 'Violation-minutes: not tested (...)'."""
    cs = [O.no_feasible_contrast(s, "N3", "B6", [("two_stage", None)]) for s in SLOTS]
    out = O.apply_family(cs, "F2", f2_roster(cs))
    r = O.abstract_counts(out)
    assert (r["e"], r["n_m"], r["d"]) == (6, 0, 0)
    assert r["cost_clause"] == "our nested-learning estimator was infeasible in all 6 comparisons."   # first clause carries the unit
    assert r["vm_clause"] == "Violation-minutes: not tested (no feasible configuration)."


def test_budget_flag_band_matches_a6_rule():
    """Item 9 (b): +-5 % of N3 is 'ok', below 'L', above 'H' (prereg §A6 items 7-8; protocol.budget.table)."""
    assert [O.budget_flag(v, 100.0) for v in (95.01, 104.99, 94.9, 105.1, 100.0)] == ["ok", "ok", "L", "H", "ok"]
    with pytest.raises(ValueError):
        O.budget_flag(1.0, 0.0)
    with pytest.raises(ValueError):
        O.budget_flag(float("nan"), 1.0)
