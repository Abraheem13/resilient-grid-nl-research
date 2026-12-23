"""protocol.outcomes: gate codes (A1 §A4.5) and contrast outcomes (§A10.2) on hand-built intervals, the D-018
15-cell table (A5 §14.12), and one no-learning contrast from A5's G2 pickle."""
import pathlib
import pickle

import numpy as np
import pytest

from cvvbench.protocol import outcomes as O
from cvvbench.protocol import stats as S

G2 = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3")


def ce(mean, lo, hi, t_hi=None):
    return dict(mean=mean, boot_lo=lo, boot_hi=hi, t_hi=hi if t_hi is None else t_hi)


def test_null_reason_rules():
    assert O.null_reason(True, ce(0.187, 0.028, 0.473, 0.584)) == "N-V (marginal)"
    assert O.null_reason(True, ce(0.077, 0.038, 0.127, 0.125)) == "N-V"
    assert O.null_reason(False, None) == "N-I"
    assert O.null_reason(False, ce(0.025, -0.001, 0.058)) == "N-I + N-V"
    assert O.null_reason(False, ce(0.365, 0.228, 0.536)) == "N-I (value not excluded)"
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
             dict(cell="comm (ii)", k0_active=False, ceiling=ce(0.117, -0.058, 0.465))]
    cells += [dict(cell=c, k0_active=False, ceiling=None) for c in
              ("semiurb (i)", "semiurb (ii)", "semiurb (iii)", "urban (i)", "urban (iii)", "comm (i)", "comm (iii)")]
    rows = O.gate_table(cells)
    main = [r for r in rows if r["cell"] != "33-ii-T5"]
    assert len(main) == 15 and sum(r["eligible"] for r in main) == 0 and not any(r["in_F1"] for r in rows)
    code = {r["cell"]: r["code"] for r in rows}
    assert code["33-ii"] == "N-V (marginal)" and code["33-iii"] == "N-V" and code["urban (ii)"] == "N-V"
    assert code["MV-rural (iii)"] == "N-I (value not excluded)" and code["comm (ii)"] == "N-I + N-V"
    t5 = next(r for r in rows if r["cell"] == "33-ii-T5")
    assert t5["eligible"] and not t5["in_F1"]                       # Q-2: exploratory, outside F1 whatever its value


def iv(est, half95, half90=None, se=None, proc="hier_boot", df=None):
    h90 = half95 * 0.84 if half90 is None else half90
    return S.Interval(proc, est, (est - half95, est + half95), (est - h90, est + h90), half95 / 1.96 if se is None else se, df)


def C(cost, **kw):
    kw.setdefault("comparator_excess", 0.19)
    return O.decide(O.Contrast(cell="33-ii", contrast="N3-vs-B6", cost=cost, **kw))


def test_tie_lose_inconclusive():
    assert C([iv(0.01, 0.05), iv(0.01, 0.06, df=4, proc="draw_t")]).code == "T"
    assert C([iv(0.30, 0.10), iv(0.30, 0.12, df=4, proc="draw_t")]).code == "L"
    c = C([iv(0.01, 0.05), iv(0.01, 0.40, df=4, proc="draw_t")])          # t-interval too wide: procedures disagree
    assert c.code == "inconclusive" and c.per_procedure == ["T", "inconclusive"]


def test_power_rule_blocks_a_lucky_tie():
    """CI inside the margin but SE so large that the required margin exceeds 0.25 -> never 'tie' (§A10.4 rule)."""
    c = C([S.Interval("two_stage", 0.0, (-0.2, 0.2), (-0.2, 0.2), 0.1)])  # 2.93 * 0.1 = 0.29 > 0.25
    assert c.code == "inconclusive" and any("required margin" in f for f in c.flags)


def test_vm_noninferiority_failure_is_a_loss():
    vm = [iv(0.5, 0.8), iv(0.5, 0.9, df=4, proc="draw_t")]            # upper 95 % limits 1.3 / 1.4 > +1 VM
    assert C([iv(0.0, 0.05), iv(0.0, 0.06, df=4, proc="draw_t")], vm=vm).code == "L"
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


def test_holm_f2_downgrades_borderline_ties():
    cs = [C([S.Interval("two_stage", 0.0, (-0.2, 0.2), (-0.16, 0.16), 0.085)]) for _ in range(6)]
    assert all(c.code == "T" for c in cs)                               # each passes alone (p ~ 0.0016)
    out = O.apply_family(cs, "F2")
    assert all(c.code == "T" for c, _ in out)                           # 6 x 0.0016 < 0.05: Holm keeps them
    # six ties at est 0.1, SE 0.085: each passes alone (TOST p = 0.039 < 0.05), but not after Holm (6 x 0.039)
    cs = [C([S.Interval("two_stage", 0.1, (-0.067, 0.267), (-0.04, 0.24), 0.085)]) for _ in range(6)]
    assert all(c.code == "T" for c in cs)
    out = O.apply_family(cs, "F2")
    assert all(c.code == "inconclusive" and p > 0.05 for c, p in out)


def test_exploratory_contrast_not_adjusted():
    e = C([iv(0.01, 0.05)], exploratory=True)
    assert O.apply_family([e], "F2") == [] and e.code == "T"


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
    c = O.decide(O.Contrast(cell="33-iii", contrast="B0-vs-IMM", cost=S.intervals(pr, S.analysis_rng("t"), B=1000),
                            comparator_excess=0.07))
    assert c.code == "L"
