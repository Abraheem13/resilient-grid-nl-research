# Fixes after A10's recheck (phase4/A10_recheck.md §2), 2026-12-24. No git; no prereg/SHA256SUMS; synthetic data only.
A7's recheck is still running on its own copy; do not discuss A10's findings with A7.

## FR: rules that are missing (§8 of FR_ruling_B24_B25.md). Orchestrator's recommendations in brackets.
1. N-2: a droop slot under the failure rule [never enters x1, x2, v or r; the sentence names the number of slots that failed; no slot left: "the droop comparison failed (run failures)"]. The same for [x] and [y] of the learner clause.
2. N-3: a slot under the failure rule and "unexpectedly better" [never in d; the point estimate still triggers audit and escalation].
3. N-4: "measured draw SD" [SD of the per-draw paired estimates of the row's own contrast; nearest simulated SD, ties upwards; above 0.10 print "outside the simulated range"].
4. N-5b: singular for d = 1 ["1 was unexpectedly better"]; N-5a: the code follows fill rule 5.
5. N-6: a significant gain is counted in b, so the abstract can read "inconclusive in all 6" beside "1 was unexpectedly better" [a W is an own outcome: decide between a separate count and "in all 6" not used when d > 0].
6. N-7: run failures inside the inconclusive count [name them: "inconclusive in b (f through run failures)", if the word limit allows; otherwise Results].
7. N-12: the confirmatory and the droop sentence of the long-form template: rule on the text.
8. N-11: without a public deposit the paper says "pre-specified (hash-recorded)" instead of "pre-registered" [prepare both wordings; the deposit needs the user's go-ahead].
9. C > 250: the B1-1547 row is dropped first. A10 asks to protect it. Confirm or change the order of the ladder.

## A5 and A8: N-1, the freeze binds the analysis
A5:
- One file with every G2 number that the analysis uses (ceilings with CI per metric cell, other weightings), generated from the G2 re-run result files with their SHA-256, inside the hashed tree (configs/analysis/). A test regenerates or compares it with the values in the plan.
- After the freeze Analysis refuses: an entropy other than the frozen one, a B other than thresholds.yaml, ceilings or weightings not read from that file.
- Escalated cells follow from the rule (point-estimate form), not from an argument set by hand; audits are read from the audit's result file.
- N-2 to N-6 after FR's ruling; N-9 (budget.TUNED_DIMS lists B7), N-10 (BCa: compute it or remove the promise), and "same difference in every run" for a constant non-zero difference.
A8:
- scripts/analyse.py: the only entry point after the freeze. Input: results folder. Steps: check the lock and the code tree; loader; tables; tuning record (hash logged); analysis; Tab. S-ALL; abstract; everything written to one folder with a manifest (input hashes, versions). No option that changes a number. A dry run on synthetic folders is a test.
- Check that a post-freeze run of the whole chain needs no file outside the hashed tree except results.

## A1 (afterwards): N-8 (stale text on the curve centre, screen counts), FR's §8.
