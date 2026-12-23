# Droop: stability screen and curve centre (2026-12-23). No learner, no tuned-B1 outcome, no git.
Orchestrator's checks of A6 §8 (A6_tuning_schedules.md), stability only, 64 Sobol candidates (own seed), real vertex sets, Q = 0.44 S:
| Feeder | old screen passes | new screen passes | stable at every vertex | old passes but unstable | new passes but unstable |
|---|---|---|---|---|---|
| case33bw | 61 | 56 | 60 | 1 | 0 |
| MV-rural ×2 | 64 | 64 | 64 | 0 | 0 |
A6's counterexample reproduced (eigenvalue −1.075).

Defect found by the orchestrator: V_c is limited to v_ref ± 0.05. On MV-rural v_ref = 1.025, so V_c may reach 1.075, outside the standard's 0.95 to 1.05 p.u., while 0.95 to 0.975 cannot be reached.

## FR (add to FR_ruling_B24_B25.md)
3. Accept `admissible_adaptive` in place of the old screen for finite T_v? (Orchestrator: yes.)
4. Check every dead-band pattern in both screens (33 s per trial, about 1.2 CPU-h in all)? (Orchestrator: yes; it closes a gap in the proof at small cost.)
5. V_c in 0.95 to 1.05 p.u. absolute on both feeders? (Orchestrator: yes.) How is a rejected candidate treated: replaced by the next Sobol point, or lost? The same rule must hold for every arm that has a screen.

## A6
Curve centre: absolute 0.95 to 1.05 on both feeders, in RANGES, the map, the clip of L, arms.yaml and the text. Tests for v_ref = 1.025. Remove the stale line "D_S_MAX = 0.10" in the droop.py docstring.

## A8
The tuning driver must call the screen before a B1 trial runs (no caller exists yet) and record rejections; review A6's two checkpoint lines in run_one.py; test_d022 must expect 64 trials for B1.
