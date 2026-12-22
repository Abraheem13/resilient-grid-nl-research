# A7 — Addendum to the Gate 3 review: year length in C1/C2 (I-053)

| Field | Value |
|---|---|
| Date | 2026-12-22 |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-22_phase4_wave1.md`, section A7 |
| Method | Read only. No simulation was run. |

**Finding: confirmed; my C1/C2 numbers were wrong.**

The profile files hold **35,136 quarter-hours = 366 × 96**:
- `a5p3/prof_a7.npz`, arrays `lm` and `pm`;
- `a5p3/prof.npz`, arrays `Ln` and `PVn`.

2016 is a leap year. My G1 code takes `T = len(profile)` (`a7p3/g1lib.py`, line 44), so it already used 366 days. A5's closed-loop year (527,040 min, A5 §7.8) is consistent with this.

The error is only in the review text. I wrote 525,600 (365 d) and 197 days (365 − 168). The correct values are 527,040 minutes and 366 − 168 = **198** non-switch days. No verdict or number in the review depends on the year length.

**Replacement wording** in `A7_review.md`:
- **C1:** replace "from the 525,600 minutes of the simulated year" with "**from the 527,040 minutes of the simulated year (366 days, 2016 profile year)**".
- **C2:** replace "(197 days)" with "**(198 days = 366 − 168)**".
- **For §A4.3 generally:** "the simulated year is the 366-day 2016 profile year; counts and onset ranges refer to 366 days".
