"""Tab. S-ALL (FR D-026, FR_ruling_B23.md §6.1): one complete descriptive table of every arm on every metric, with
the pre-specified "best / joint best" rule, owner A5.

The table is DESCRIPTIVE: no Holm adjustment, no claim, and no "best" mark may be quoted in the abstract or the
conclusions (only the pre-specified slots F2, F4, E may). References (B_nc, U1, U2) and labelled banks (B7, B8)
sit in a separate block marked "reference" and are never marked.

Rule, per cell and metric, among the non-reference arms:
  kind 'ci'    (statistical metrics, paired CIs per pre-registered procedure):
               p = the point-best arm. p is "best" only if its paired 95 % CI against EACH other non-reference arm
               excludes 0 in its favour under EVERY procedure. Otherwise every arm whose paired CI against p includes
               0 (under at least one procedure) is "joint best", together with p, and the count is printed.
  kind 'exact' (budget metrics S, U, mult-adds): ranked exactly; a unique optimum is "best", ties are "joint best".
  kind 'cpu'   (CPU time, production median): arms within 10 % of the best median are joint best (the measured host
               spread); a single arm within that band is "best".
"""
from __future__ import annotations

import numpy as np

REFERENCE_ARMS = ("B_nc", "U1", "U2", "B7", "B8")
CPU_TOL = 0.10


def _better(x: float, y: float, direction: str) -> bool:
    return x < y if direction == "lower" else x > y


def _excludes_in_favour(ivs: list, direction: str) -> bool:
    """ivs: Interval per procedure of (a - b). True if every procedure's 95 % CI excludes 0 in favour of a."""
    if direction == "lower":
        return all(iv.ci95[1] < 0 for iv in ivs)
    return all(iv.ci95[0] > 0 for iv in ivs)


def best_marks(point: dict, direction: str = "lower", kind: str = "ci", paired=None,
               reference=REFERENCE_ARMS) -> dict:
    """Marks for one (cell, metric) column.
    point:  {arm: point value} for every arm of the cell (references included; they are only placed in the reference
            block).
    paired: kind 'ci' only: {(a, b): [Interval per procedure] of (a - b)} for pairs of non-reference arms; the reverse
            pair is not needed (its CI is the negated one).
    Returns {arm: 'best' | 'joint best (k of n)' | '' | 'reference'}."""
    if direction not in ("lower", "higher"):
        raise ValueError(direction)
    arms = [a for a in point if a not in reference]
    out = {a: "reference" for a in point if a in reference}
    if not arms:
        return out
    sign = 1.0 if direction == "lower" else -1.0
    p = min(arms, key=lambda a: sign * point[a])
    if kind == "exact":
        best = [a for a in arms if point[a] == point[p]]
    elif kind == "cpu":
        ref = point[p]
        best = [a for a in arms if (point[a] <= ref * (1 + CPU_TOL) if direction == "lower" else point[a] >= ref * (1 - CPU_TOL))]
    elif kind == "ci":
        if paired is None:
            raise ValueError("kind 'ci' needs the paired intervals")

        def pair(a, b):
            """Intervals of (a - b) per procedure, from either orientation."""
            if (a, b) in paired:
                return paired[(a, b)], False
            if (b, a) in paired:
                return paired[(b, a)], True
            raise KeyError(f"no paired CI for ({a}, {b})")

        def a_beats_b(a, b):
            ivs, flip = pair(a, b)
            if not flip:
                return _excludes_in_favour(ivs, direction)
            return all(iv.ci95[0] > 0 for iv in ivs) if direction == "lower" else all(iv.ci95[1] < 0 for iv in ivs)

        others = [a for a in arms if a != p]
        if all(a_beats_b(p, b) for b in others):
            best = [p]
        else:
            best = [p] + [a for a in others if not a_beats_b(p, a)]
    else:
        raise ValueError(kind)
    n = len(arms)
    for a in arms:
        if a in best:
            out[a] = "best" if len(best) == 1 else f"joint best ({len(best)} of {n})"
        else:
            out[a] = ""
    return out


def s_all_table(columns: dict) -> dict:
    """columns: {(cell, metric): dict(point=..., direction=..., kind=..., paired=...)} -> {(cell, metric): marks}."""
    return {k: best_marks(**v) for k, v in columns.items()}
