# Close A10's pre-freeze findings (phase4/A10_prefreeze_review.md), 2026-12-23
Orchestrator's checks (own code): B-2 confirmed (3 draws × 10 seeds, truth at the margin: seeds-only false tie 0.067 / 0.175 / 0.341 / 0.415 at draw SD 0 / 0.02 / 0.05 / 0.10; draw-level t with df 2: 0.050 / 0.044 / 0.053 / 0.061). B-3 confirmed in plan §A10.2 item 5. F-1, F-2, F-4 and the F3/F4 ValueError reproduced. `to_runspec` is already restored (5523cba).
Blinding: no learner on tuning or evaluation draws; no prereg/SHA256SUMS; no git. Test with synthetic runs only.

## FR (rule; phase4/FR_ruling_A10_findings.md)
1. B-2: which procedures every 3-draw cell needs. Orchestrator's proposal: add the draw-level t-interval (df 2) to every 3-draw cell, 33-i included, because its block bootstrap also treats draws as fixed; the whole-run MV-mix endpoint also gets the 7-day and 28-day blocks. Cost: half-width about 0.09 % at draw SD 0.05, so the 0.25 % margin stays reachable. Rule also for VM non-inferiority.
2. B-3: comparator set. A10: label-free arms without Nested Learning, B0 to B6, B9, B10 (say whether B0 counts). N0 to N3 never.
3. B-1/F-7: the exact roster of F2, F3, F4 and E (cell × contrast × endpoint) and their Holm sizes. A1 v2.7 §A10.2 and §A12 are the basis; choose the smallest roster that answers the stated questions.
4. F-3, F-4: evaluation data for the "exceeds prediction" gap; one fixed procedure per cell; an error if a draw is missing. What happens if a run fails twice?
5. F-6: a code change after the freeze must stop non-timing runs. How is a necessary bug fix handled (amendment)?
6. M-1, and droop as a leading result: VM and VI co-primary for that contrast; information asymmetry and own-objective caveat stated.
Reply <150 words.

## A8 (run side)
1. Tuning driver: Sobol point → hyper-parameters, runs on tuning draws, J_tune by the plan, winner, tie-break, record; resumable. B7 and B8(∞) reuse B8's configuration.
2. F-6: code_tree_sha in the freeze manifest; run_one refuses a mismatch on non-timing draws; seeds.root() and stats.frozen_entropy() go through manifest.frozen(). Provide the freeze script itself (dry-run by default; it must refuse to write unless given an explicit flag), tested on a temporary copy only.
3. A loader from run folders to per-window and per-run metrics (metrics.run_metrics), with a completeness check. The interface to A5: one table per run, documented first, so that A5 can start.
4. WSL2 guide: "well below 1 GB" contradicts the measured peak of 1.55 GB.
Reply <130 words.

## A5 (analysis side; after your D-026 task)
1. F-1, F-2, F-3, F-4: one ceiling format; VM, ceiling and vs_u1 mandatory; procedure fixed per cell; missing draw is an error. F3 and F4 Holm.
2. The analysis driver: metrics table → Paired/BlockRatio → contrasts → families → labels → tables, with the roster read from thresholds.yaml and any other roster refused. FR's roster and 3-draw rule follow; make both configuration, not code.
3. End-to-end test on synthetic runs with known truth: no gap, true gain, true harm, VM harm, one missing draw, N3 ranked first in tuning.
4. Constants in code and thresholds.yaml asserted equal.
Reply <130 words.

## A6 (with your D-026 task)
1. Widen by rule: δ_s up to 0.18 (code check too), δ_c ±0.05 (A3_1547_ranges.md). Recheck the stability screen on the wider box.
2. F-5: B1 ranges and scales in arms.yaml from the generator; tuned dimensions agree in arms.yaml, budget.py and thresholds.yaml (list the YAML change for A1).
Reply <100 words.
