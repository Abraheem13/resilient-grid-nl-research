"""Tab. S-ALL best / joint-best rule (FR D-026, FR_ruling_B23.md §6.1)."""
import itertools

import numpy as np
import pytest

from cvvbench.protocol import stats as S
from cvvbench.protocol import tables as T


def iv(est, half, proc="hier_boot", df=None):
    return S.Interval(proc, est, (est - half, est + half), (est - 0.84 * half, est + 0.84 * half), half / 1.96, df)


def paired_from(point, half, arms, procs=("hier_boot", "draw_t")):
    return {(a, b): [iv(point[a] - point[b], half, p, None if p == "hier_boot" else 4) for p in procs]
            for a, b in itertools.combinations(arms, 2)}


ARMS17 = ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B9", "B10", "N0", "N1", "N2", "N3", "X1", "X2", "X3", "X4"]


def test_17_identical_arms_give_no_best_mark():
    pt = {a: 1.0 for a in ARMS17}
    m = T.best_marks(pt, kind="ci", paired=paired_from(pt, 0.1, ARMS17))
    assert "best" not in m.values() and all(v == "joint best (17 of 17)" for v in m.values())
    for kind in ("exact", "cpu"):
        m = T.best_marks(pt, kind=kind)
        assert "best" not in m.values() and set(m.values()) == {"joint best (17 of 17)"}


def test_17_noisy_identical_arms_rarely_marked():
    """Same truth, independent noise: the point-best arm must beat EVERY rival by CI, so marks are rare."""
    rng = np.random.default_rng(0); n_best = 0
    for _ in range(200):
        pt = {a: float(rng.normal(0, 0.05)) for a in ARMS17}
        n_best += "best" in T.best_marks(pt, kind="ci", paired=paired_from(pt, 0.098, ARMS17)).values()
    assert n_best / 200 <= 0.05


def test_unique_best_and_joint_best_and_references():
    pt = {"B0": 1.0, "N3": 0.5, "B6": 0.55, "B5": 2.0, "U1": 0.0, "B_nc": 5.0, "B7": 0.1}
    arms = ["B0", "N3", "B6", "B5"]
    m = T.best_marks(pt, kind="ci", paired=paired_from(pt, 0.1, arms))
    assert m["N3"] == m["B6"] == "joint best (2 of 4)" and m["B0"] == m["B5"] == ""
    assert m["U1"] == m["B_nc"] == m["B7"] == "reference"                 # never marked, even U1 at 0.0
    pt["B6"] = 0.9
    m = T.best_marks(pt, kind="ci", paired=paired_from(pt, 0.1, arms))
    assert m["N3"] == "best" and m["B6"] == ""
    # 'best' needs EVERY procedure: one wide procedure turns it into joint best
    p2 = paired_from(pt, 0.1, arms); p2[("N3", "B6")] = [iv(-0.4, 0.1), iv(-0.4, 0.5, "draw_t", 4)]
    m = T.best_marks(pt, kind="ci", paired=p2)
    assert m["N3"] == m["B6"] == "joint best (2 of 4)"


def test_direction_exact_and_cpu():
    pt = {"B0": 3.0, "N3": 5.0, "B6": 5.0}
    assert T.best_marks(pt, "higher", "exact")["N3"] == "joint best (2 of 3)"
    assert T.best_marks({"B0": 10, "N3": 12, "B6": 20}, "lower", "exact")["B0"] == "best"
    cpu = T.best_marks({"B0": 1.00, "N3": 1.09, "B6": 1.20}, "lower", "cpu")       # 10 % host spread
    assert cpu["B0"] == cpu["N3"] == "joint best (2 of 3)" and cpu["B6"] == ""
    assert T.best_marks({"B0": 1.00, "N3": 1.11}, "lower", "cpu")["B0"] == "best"
    with pytest.raises(ValueError):
        T.best_marks(pt, "sideways")
    with pytest.raises(ValueError):
        T.best_marks(pt, kind="ci")


def test_higher_is_better_with_reverse_pairs():
    pt = {"A": 2.0, "B": 1.0}
    m = T.best_marks(pt, "higher", "ci", {("B", "A"): [iv(-1.0, 0.1)]})          # only the reverse pair given
    assert m["A"] == "best"
