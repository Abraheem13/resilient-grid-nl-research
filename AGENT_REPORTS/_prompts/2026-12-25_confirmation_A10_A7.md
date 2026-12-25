# Short confirmation before the freeze (A10 and A7, independent of each other)
Prepared 2026-12-25; to be sent when the code of FR §9.10 is committed and the full test suite has passed. The orchestrator fills in the commit.

Both rechecks (commit 769fa58) said "freeze after the listed fixes". Confirm the fixes; do not reopen settled rulings. New findings are welcome where they are errors, not preferences.
Limits: a copy of the repository; synthetic data or draw 2000; no learner outcome; no prereg/SHA256SUMS; no git; at most 60 minutes.

**A10**
1. Your findings N-1 to N-12 and B-1, F-6 (A10_recheck.md): closed or not, checked in the code and the plan, one line each.
2. The analysis lock and the launcher (scripts/launch.py, analyse.py): any way to analyse, select or escalate on something else than the frozen rule.
3. FR §9.1 to §9.10: is anything that favours our method not disclosed.
4. Old tracker items I-078 to I-083 and I-093: may each be closed.

**A7**
1. Your findings N-1 to N-3 and the notes (A7_recheck.md): closed or not, in the code.
2. The rows that run (matrix.py, launch.py --plan) against the plan §A6.2, §A6.3: counts, seeds, draws, order; the cost estimate with the oscillation detector.
3. Compact traces, duplicate keys, safety pair, S2, S3, S-T: is every number of the plan's tables obtainable from what is stored.
4. The oscillation audit: is the spectral radius computed for the loop that really runs (projection, box, dither).

**Result, both:** at most one page in phase4/A10_confirmation.md or A7_confirmation.md. Verdict: freeze, or freeze after [list], with evidence for every item of the list.
