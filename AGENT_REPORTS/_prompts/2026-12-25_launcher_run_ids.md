# Last code before the freeze: launcher, portable run ids, computed audit parts (2026-12-25)
Limits as before (D-019 item 7): synthetic data or draw 2000 with non-learning arms only; no learner run, no tuning run, no prereg/SHA256SUMS, no git. Slow tests split into independent parts that run in parallel.

## A8
1. **Portable run ids** (O-18a; orchestrator's decision). The id must not depend on where the results folder lies: use paths relative to the offline root in RunSpec.canonical(). The content must be bound as well: a run whose manifest holds another offline_state_sha256 or gamma0_sha256 than the file in the results folder is refused (status "stale"), so that a rebuilt offline state cannot be mixed with old runs. Test: copy a results folder to another path, the analysis gives the same codes; change one offline file, it refuses. Golden trajectories must not change; if stored ids change, regenerate only the ids and say so.
2. **Launcher** scripts/launch.py (O-18c), in the frozen tree, the only way to start production runs. Stages in this order: offline states; tuning per feeder; tuning record; core, B1-1547 and safety pair; escalation decision by the frozen rule; escalation tuning and its record; escalation; audit; secondaries if the checkpoint allows. Requirements:
   - it refuses without a valid freeze (same lock as analyse.py), and rows come only from matrix.core_rows, escalation_rows and audit_rows, in run_order;
   - after a reboot or a stop it continues where it was; finished runs are not repeated; one retry for a failed run, then final;
   - workers as an argument, one BLAS thread per worker, a check of free disk space and memory before the start;
   - a status command: runs done, failed and left, and the estimated time; it prints no costs and no outcomes of any arm;
   - the escalation and audit decisions come from the same function that analyse.py uses, and the launcher prints only the decision;
   - a --plan option that lists stages and run counts without running anything; allowed before the freeze.
3. A test of the whole chain on a temporary frozen copy with synthetic or very short runs: launch, interrupt, continue, analyse. Status "complete" at the end.
4. docs/WSL2_SETUP.md: the exact commands for the production run (start, status, continue after a reboot, copy the results back).

## A5
- Audit parts (b) and (d) are still read from the file. Compute both in Analysis: (b) from the budget columns of arms.csv, (d) from the evaluation data (N3 against U1, as in plan §A10.2 item 9). The file keeps part (a) only, format cvvbench.audits/2 (A8 §18.1). Until (a) is there, the audit reads "not run".

## After that
Orchestrator: full test suite. A10 and A7: a short confirmation of the fixes since 769fa58, no new review of settled points.
