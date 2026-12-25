# Sustained oscillation: definition and detector (2026-12-25; A5 §16.6, issue 16-a)
Plan §A9 P6 counts "q-trajectory non-contraction for >= 30 consecutive ticks" and H1(a) and KR-5 rest on it, but no code measures it and the words are not a computable rule. Limits: synthetic data, draw 2000 with non-learning arms; no learner run; no prereg/SHA256SUMS; no git.

## A6 (first)
A computable definition in A6_tuning_schedules.md (new section), with formula, threshold and window. Requirements: computed online in run_one from q_c, q and the known dither, without changing any trajectory; not triggered by the dither, by movement of the target (sun, load), by a switch or by the active box limit; triggered by a loop with a gain that is too high. Keep the 30 ticks of the plan. Evidence: (1) no event for B0, B1, B5, B6, B8, U1 and U2 on draw 2000, both feeders; (2) events in synthetic loops with gain above the stability limit, and in the unprojected loop on a wrong sensitivity; (3) how the count changes with the threshold. State if the threshold was set after looking at (1).
## A8 (after A6)
Column n_osc per run (and n_br), state kept in the checkpoint, one test each for: no change of golden hashes; resume gives the same count; the synthetic unstable loop. n_osc > 0 does not abort the run.
## FR: adopts or changes the definition before the freeze (D-028 §9.9). Also 16-b: S3 reports the total probe cost; the split into headroom and excitation cannot be identified from the runs [proposal: drop the split, no new run].
## A1 afterwards: P6, KR-5, H1(a) and S3 text.
