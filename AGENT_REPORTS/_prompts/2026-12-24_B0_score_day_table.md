# Closing the analysis interfaces, 2026-12-24. No git; no prereg/SHA256SUMS; synthetic or timing-draw data only.

Finding (orchestrator): B0 is in every comparator set, but matrix.TUNED and matrix.REFS do not contain it, so it has no run on the tuning draws. analysis.select_comparator then raises "no tuning score for ['B0']", after all tuning and evaluation runs are paid for.

## A8
1. B0 on the tuning draws: one run per draw and feeder (seed 0, 30 days, no hyper-parameters, no trials), in matrix.tuning, tuning.evaluate, costing. Check any other untuned arm of a comparator set the same way, with a test: every arm of every C- (thresholds.yaml) has a score.
2. Tuning record: per arm the winner's m_i, m_ii, m_iii and VM (means over the 3 draws), so that the comparator can be ranked. An arm without a feasible configuration is excluded from the choice (A6_tuning_schedules.md §1.4).
3. Day table: days.csv, columns as analysis.DAY_COLS (run_id, metric_cell, day, num, den, kept, VM, VI) for 33-i and MV-mix:background, from metrics.run_metrics; RUN_TABLES.md; completeness check.
4. End-to-end test: synthetic run folders -> loader -> tables on disk -> analysis driver -> F2 to F5, E, abstract. A5's synthetic tables skip the loader, so this path has never run.
5. tuning.hp_from_unit reads arms.yaml again on every call (about 20 ms); cache it.

## A5
1. Ranking is already fixed (A6_tuning_schedules.md §1.4): the cell's own family mean on the tuning windows: m_ii for 33-ii, m_iii for 33-iii, m_i for 33-i, the equal-weight mean of the three for MV-mix; no VM penalty in the ranking. Build `tuning` from A8's record. The excess for the TOST margin: each endpoint's own family mean. Object if you read the plan differently. Infeasible arms: excluded, not an error.
2. Tab. S-ALL: `s_all` covers cost, VM and VI. FR_ruling_B23.md §6.1 lists every declared metric (P1 to P5, VM, VI, S1 to S4, memory, writes, tuning and offline CPU-h, box-change minutes, D4). Write the function that builds the complete table for every cell and arm, with reference block, marks and direction; a metric without data raises. List any metric that A8's tables do not carry.
3. The droop sentence of the abstract: four cells, one number. Do not fill it; FR rules.

## A6
On MV-rural droop.d_c_interval intersects the offset +-0.05 with 0.95 to 1.05, so the centre covers 0.975 to 1.05. D-028 §4.3 rules 0.95 to 1.05 absolute on both feeders. The narrower range handicaps droop, the rival. The absolute band is the rule: d_c in [0.95 - v_ref, 1.05 - v_ref], no offset limit. Code, arms.yaml, text, tests, screen counts.

## FR
1. Abstract, last sentence: [±x] and [±v] for four cells. Fix the rule now (recommendation: the range over the cells, nothing chosen after the results).
2. A slot that is a loss through VM only: its cost value would enter the range [x]. Recommendation: [x] uses cost losses only; say how such a slot reads in [c].
3. The false-T rate is 0.060 (Monte-Carlo SE 0.011) for 3-draw windows at draw SD 0.10. Recommendation: accept and disclose the simulated rates.
4. A1 §A17 F item 4: does the new gate sentence (§5.3) also apply to the principal-finding sentence of D-019 and the long-form template?

## A1 (after the others)
B0's tuning-draw runs and the ranking rule in §A10.2 item 5, B1-1547 bounds as a key in thresholds.yaml, simulated rates from A5_protocol_report.md §10, FR's answers, §A17 F items 5 and 6 stated in the plan.

## Addendum after FR's §6 (2026-12-24)
- A5: `abstract_counts` with [c'], [x] over cost losses only, and the droop clause ([x1], [x2], [v], [r]) from the six B0 − B1 slots of F4 (§6.1, §6.2). This replaces A5 item 3.
- A1: v2.10 = the A1 items above plus §6; the full rate table of A5_protocol_report.md §10 goes into the plan's supplement list.

## Second addendum (after A5's §11, 2026-12-24)
Finding (orchestrator): Tab. S-ALL and P5 promise the wall time per tick (median and p99). run_one stores only totals per run part, so the p99 could not be recovered afterwards.
### A8
6. Wall time per tick, median and p99, per arm and feeder: measured in the timing checkpoint on the production host (draw 2000, single thread, no other load), written to its result file. No per-tick timer in the production runs.
7. Arm-level table arms.csv for A5's `extras`: mult-adds per tick, memory S and writes U (from Estimator.budget(); say if mult-adds are not declared there and who must supply them), wall median and p99 (item 6), tuning and offline CPU-h (from the manifests), D4 projection-active share and delta_out (from the traces). State for each column where it is measured. D4 before the freeze: synthetic data only.
8. The end-to-end test also builds the complete Tab. S-ALL from the tables on disk.
### FR (descriptive table only; no code depends on it)
Confirm or change A5_protocol_report.md §11, "Readings to confirm": CI procedures for secondary metrics; draws without data dropped per column (recommendation: print the number of draws used); columns without a direction are reported, never marked (recommendation: the p99 wall time has an obvious direction, but is one measurement per arm, so leave it unmarked).

## Third addendum (after FR's §7)
A5: s_all_column prints n of N draws per arm; a column of kind "ci" is marked only if every non-reference arm has the same draw set and n >= 3, otherwise no marks and the note "unmarked: unequal or < 3 draws"; paired intervals use the common draws only. Tests for: an arm without one draw, and only 2 draws. Failed runs (D-027 §4) follow the same path.
