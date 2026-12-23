# Close A7's pre-freeze findings (phase4/A7_prefreeze_review.md), 2026-12-23. Adds to 2026-12-23_A10_findings_fix.md
Orchestrator's own simulation of B-2 (3 draws × 12 windows × 10 seeds, 600 repeats, 95 % CI coverage):
| seed SD / draw SD | seeds per window (current code) | one seed resample per draw | draw-level t (df 2) | both required |
|---|---|---|---|---|
| 0 / 0 | 0.93 | 0.94 | 0.94 | 0.98 |
| 0.1 / 0 | 0.82 | 0.93 | 0.95 | 0.98 |
| 0.1 / 0.05 | 0.60 | 0.77 | 0.96 | 0.97 |
A7's fix alone is not enough when draws differ; A10's fix alone leaves the bootstrap wrong. Proposal: both.

## FR (add to FR_ruling_A10_findings.md)
7. B-1: reference set of item 9(iii) and of the escalation = {B0, B1, B2, B4, B5, B6}. Confirm, and make it agree with your comparator set.
8. B-2: one seed resample per draw, shared by all windows, and the draw-level t; 7-day and 28-day blocks for the MV-mix background.
9. F-2: in an escalated cell, which comparator gives the code? A7 proposes re-selection from F by the tuning-draw rule, with the R contrast beside it.
10. M-1: one Methods sentence that the audit and escalation act only on apparent N3 gains.

## A5
B-2 (a) and (b) as above; reference set read from thresholds.yaml; m-1 and m-2 as descriptive counts.

## A8
F-1 (64 trials for B1; a test that matrix trials equal arms.yaml for every tuned arm); F-2 (escalation takes seeds and months from the ladder record, no defaults); m-3 (only draw ids listed in thresholds.yaml, plus the audit branch, can run after the freeze).

## A1 (next revision, with FR's ruling)
F-3: "days 0–182 of the profile year"; M-1 to M-4; tuned dimensions and trials of B1.
