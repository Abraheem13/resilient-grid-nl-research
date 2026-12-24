# A7 — Recheck before the freeze (experiments and statistics), commit 769fa58, plan v2.10

| Field | Value |
|---|---|
| Date | 2026-12-24 (UTC) |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-24_recheck_A10_A7.md`, sections "Both" and "A7" |
| Subject | My frozen copy `/tmp/claude-0/s/127954732872/scratchpad/recheck/A7` (commit 769fa58), with `PYTHONPATH` set to its `src`. Plan v2.10 (`prereg/preregistration.md`, §A17 E), `prereg/thresholds.yaml`. |
| Independence | Written without reading A10's recheck or any prompt or tracker entry written after the commit. |
| Ran | The repository's e2e tests (`tests/test_e2e_tables.py`, 8/8 pass); my own known-truth runs; a coverage re-test; costing. All synthetic data or timing priors. **No run on a tuning or evaluation draw.** No git; no `SHA256SUMS`; no file edited except this report. |
| Scripts and logs | `/tmp/claude-0/s/127954732872/scratchpad/a7p4/recheck/`: `cov2.py`/`.log`, `truth.py`, `truth_BCD.log`, `rates.py`, `rates_null_dsd0.log`, `rates_null_dsd002.log`, `rates_harm.log`, `esc_rate.py`/`.log`, `cost.py`/`.log`, `cost2.py`/`.log` |

## Verdict: **freeze after the listed fixes**

- 3 findings must be fixed before the freeze; each is a few lines of code (§2: N-1, N-2, N-3).
- 1 more is a small fix that can instead be disclosed (N-4).
- Everything else can be frozen as is or disclosed.
- **Count:** BLOCKS FREEZE 0; FIX BEFORE FREEZE 3 (+1 fix-or-disclose); MANUSCRIPT 1; MINOR 3.

## 1. My earlier findings: status, checked in the code

| Finding | Status | Evidence (code, not the table) |
|---|---|---|
| **B-1** reference set held the oracles | **Closed** | `thresholds.yaml` `comparator_set` (C⁻) and `item9_reference_set: same_as_comparator_set`. `analysis.load_config` refuses N3, U1, U2, B7, B8 and B_nc in C⁻, and refuses any other reference set. `Analysis.contrast` builds `vs_R` from C⁻. **Behaviour (my case A):** N3 point-below every C⁻ arm but above U1 sets `escalation=True` and the audit flag, and keeps code T. |
| **B-2 (a)** seeds resampled per window | **Closed** | `stats.two_stage_bootstrap` draws one seed vector per draw (l. 130–139). My re-test (`cov2.log`, 400 repeats) gives 95 % coverage 0.938 / 0.938 / 0.900 where the old code gave 0.93 / 0.82 / 0.66. The last case is the 3-stratum small-sample limit, and draw-t df 2 is also required. |
| **B-2 (b)** MV-mix background had one unit per run | **Closed** | `statistics.procedures.MV-mix_background = [block7, block28, draw_t_df2]`, wired through `analysis.PROC_KEY`. The seeds-only path is removed. |
| **F-1** B1 had 32 trials | **Closed** | `matrix.n_trials` reads `arms.yaml`: B1 = 64, N3 = 64 (printed). A test is present. |
| **F-2** escalation ignored the ladder; comparator unstated | **Ladder part closed; comparator part closed on paper only** | Closed: `matrix.escalation(cell, ladder)` has no defaults, and `recorded_ladder()` reads `run_matrix.yaml`. Re-selection from F⁻ works (`Analysis.cset`). **Missing:** the R-comparator contrast, which `thresholds.yaml` says is "printed beside", is computed nowhere (N-3). |
| **F-3** which 6 months | **Closed (behaviour)** | 183 days from day 0 (`matrix.py` l. 194, l. 347). The key `ladder_mv_mix_6_months.profile_days` is not read by code (m-c). |
| M-1 to M-4 | **Closed (text)** | All four sentences are in §A13 item 9. |
| m-1, m-2 | **Closed** | `metrics.back_to_back_count` and `background_near_entry_share` are computed in `run_metrics` (l. 319–320). |
| m-3 | **Closed** | `run_one` calls `seeds.check_listed` (l. 182). |

## 2. New findings

### FIX BEFORE FREEZE

**N-1. "Statistically worse" needs only one procedure; every code needs all of them. It inflates the abstract count against N3.**
- **Where:** `protocol/outcomes.py` l. 319: `c.worse = code == "T" and "T*" in raw`. Here `raw` holds the per-procedure results, and `T*` means "95 % CI excludes 0 against the arm, inside the margin". The flag feeds the abstract's "(k statistically worse)" through `abstract_counts` (l. 556, l. 573).
- **Why it matters:** D-027 item 1 requires every procedure for every claim, and "unexpectedly better" does require every procedure. Here the 3-draw block and two-stage bootstraps are conditional on the drawn schedules, so they ignore an arm × draw effect.
- **Known-truth runs** (truth 0 everywhere, 30 studies, `synth_runs.make` defaults):

  | Setting | Flag rate per comparison | Studies with an abstract k ≥ 1 |
  |---|---|---|
  | Arm × draw SD 0.02, as the code is | 22/180 = 12 % (7/30 in 33-i and MV-mix (iii)) | 16/30 |
  | Arm × draw SD 0.02, if every procedure were required | 5/180 = 2.8 % | not computed |
  | Arm × draw SD 0 | ≤ 1/30 per cell | 3/30 |

- So the abstract would report a statistically shown deficit of N3 in most null worlds, against the rule used everywhere else.
- **Fix:** `c.worse = code == "T" and all(p == "T*" for p in raw)`. Re-run A5's rate table.

**N-2. B1-1547 has no evaluation rows, no cost and no analysis column.**
- **Where:**
  - `thresholds.yaml` `tuning.b1_1547.test_runs_only_if: b1_winner_outside_transcribed_ranges`, `budget.charged_to: C`;
  - `tuning.select_1547` (selection only).
- **Gap:** no `1547` appears in `runner/matrix.py`, `runner/costing.py` or `protocol/`. Selection exists, but:
  - the conditional evaluation rows cannot be generated;
  - they are not in C;
  - Tab. S-ALL and the droop paragraph have no B1-1547 column.
- **Size:** a B1 copy over every core cell costs 3.6 CPU-h (`cost2.log`).
- **Risk:** without a frozen generator, whether and where those rows run is decided after tuning.
- **Fix:**
  - `matrix.b1_1547_rows(record)`: the B1 rows of every core cell, `variant="1547"`, only when `winner_inside_1547` is False.
  - `costing.C` includes them (or the stated drop rule).
  - `analysis` adds a descriptive column.

**N-3. The escalated cell does not compute its R-comparator contrast.**
- **Where:** `thresholds.yaml` `comparator_set.escalated_cell` says "code from the F comparator, R-comparator printed beside it" (D-027 item 9). `Analysis` uses only `cset("escalated_cell")`, and no R-comparator contrast is built.
- **Fix:** in an escalated cell, also build `contrast(mc, "N3", <R⁻ comparator>)`, outside the families and labelled.

### FIX BEFORE FREEZE, or disclose

**N-4. The comparator's test-set rank is promised but not computed.** This matters because of a winner's curse in the ranking.
- §A10.2 item 5 says "the test-set rank is also reported". No code computes it: no rank on evaluation draws appears in `protocol/`.
- It is the counterweight to a ranking asymmetry:
  - a tuned arm's tuning-draw score is the minimum over 32–64 trials on the same 3 draws, so it is optimistic;
  - B0's score is a single untuned run;
  - the ranking therefore leans toward a tuned arm as comparator, possibly a weaker one on fresh draws, which slightly favours N3.
- **Fix:** add the evaluation-draw rank of every C⁻ arm, descriptive, beside each F2 row.
- Otherwise, disclose the asymmetry in §A13 item 9.

### MANUSCRIPT

**N-5. The point-form escalation will often fire by chance.**
- In a synthetic null with exchangeable non-N3 arms, at least one escalation-eligible cell was flagged in 10/25 studies (`esc_rate.log`); per cell the rate was ≈ 1/(|C⁻| + 1).
- Real arms are not exchangeable, so the true rate is lower, but not negligible.
- The worst case (all three, 83.8 / 90.5 CPU-h) is already in the KR-6 projection.
- Say in Methods that an escalation is a routine check and not evidence of a gain.

### MINOR

- **m-a.** Abstract grammar: "1 were unexpectedly better" (my case C). `abstract_counts` needs singular/plural.
- **m-b.** At truth 0 with a large run effect (seed SD 0.3), 33-i gave 1 false L in 25 studies. This is consistent with ≈ 2.5 % at this sample size; report the simulated false-L rate under a run effect beside A5's table (which has false_L = 0).
- **m-c.** `thresholds.yaml` `ladder_mv_mix_6_months.profile_days: [0, 182]` is not read by the code. Add an assertion that matrix and schedules give days 0–182, so the two cannot drift.

## 3. From run folders to the abstract

**Repository e2e tests:** `test_e2e_tables.py`, 8/8 pass. The path covers run folders → `loader` → tables on disk → read back → `Analysis` → F2–F5, E, abstract and Tab. S-ALL; the zero-VM variant passes too. These tests check structure: roster sizes, comparator membership, day sums against the run row. They do **not** check that a code is right.

**My known-truth tests** (`truth.py`, `rates.py`; `synth_runs` tables, B = 999):

| Truth | Result | Right? |
|---|---|---|
| N3 = every arm, 30 studies × 6 F2 contrasts | **T in 180/180**; mean estimates within ±0.004 | yes; but see N-1 for the "worse" flag |
| N3 +0.35 worse in MV-mix (ii), run SD 0.3, 25 studies | Never T: **15 L, 10 inconclusive**. The driver estimate equals the raw mean of the tables (+0.325 = +0.325) | yes |
| N3 −0.15 vs every C⁻ arm in 33-iii, above U1, noisy | T, escalation flag set, audit flag set, no "exceeds prediction" | yes (B-1 closed) |
| N3 below U1 in 33-ii (−0.3) | "exceeds prediction", item 9 (ii) and (iii) at 90 % CI, audit required; abstract d = 1 | yes |
| B1 best tuning score in 33-i and MV-mix | Comparator = B1 there, B0 elsewhere; never N3 | yes |
| Truth 0, arm × draw SD 0.02 | abstract "(k statistically worse)" with k ≥ 1 in 16/30 studies | **no → N-1** |

## 4. Tuning path (`runner/tuning.py`, `matrix.tuning`)

- **Screen (B1):**
  - Candidates are taken in Sobol order; rejected ones are skipped until T admissible trials, with at most 4T drawn.
  - The log and any shortfall are recorded, and `runnable_rows` drops trailing rows.
  - The screen uses stability only and is outcome-free. Cost is 1.2 CPU-h, inside C.
  - **OK.**
- **Replacement and failures:**
  - A failed trial is +∞, counted and **not replaced**.
  - A run failure counts only after its one retry; an unretried failure raises.
  - ≥ 10 % failures sets a flag.
  - A failed reference (B_nc or U1) stops the feeder's tuning (`TuningStopped`).
  - "All trials infeasible" leads to `no_feasible_configuration`, which is excluded from the comparator choice (`select_comparator`).
  - **OK.**
- **B0's score:**
  - `matrix.untuned_scored` adds B0 once per tuning draw (seed 0, 30 days), in the tuning rows and so in C.
  - `evaluate` scores it by the same `draw_terms`, and the record carries `terms`.
  - `test_tuning_record_scores_b0_and_winner_means` passes.
  - **OK**, apart from the winner's-curse asymmetry (N-4).
- **Comparator choice:**
  - The cell's own family mean on the tuning windows, at each arm's J_tune winner, with no VM penalty and ties to the C⁻ order.
  - N3 can never be chosen (assert plus test).
  - **OK.** The evaluation-draw rank is missing (N-4).
- **B1-1547:** selection is implemented as ruled (same admissible trials, inclusive bounds, "no compliant trial among 64" when there is none). Its evaluation rows, cost and column are missing (N-2).

## 5. Compute: C with every addition, against 250 CPU-h and 72 h (`cost.log`, `cost2.log`)

| | Central | Conservative |
|---|---|---|
| Evaluation runs | 152.9 | 158.9 |
| Safety pair | 2.7 | 3.2 |
| Tuning (incl. B0 untuned rows, B1 64 trials, N0–N3 64) | 24.8 | 27.0 |
| B1 screen | 1.2 | 1.2 |
| **C in code** | **181.5** | **190.2** |
| With A8's timing file (14 measured non-learning arm entries) | 180.8 | 189.6 |
| + timed learning arms (orchestrator's ≤ 19 CPU-h) | ≈ 200 | ≈ 209 |
| + B1-1547 copy if triggered (N-2) | ≈ 204 | ≈ 213 |
| Escalations, all three (outside C) | 83.8 | 90.5 |

**Wall time for C:**

| Workers | Central | Conservative |
|---|---|---|
| 4 | 45.5 h | 47.7 h |
| 6 | 30.4 h | 31.8 h |
| 8 | 22.8 h | 23.9 h |

All are below 72 h. With all three escalations the totals are 66.4 / 44.3 / 33.3 h (central) and up to 70.3 h (conservative, 4 workers). Escalations are bound by KR-6, not by the 72 h.

**What the ladder would drop:**
- **Nothing** at any of these figures (step 1, which is already applied).
- The untimed learning arms are the only real unknown; every learner cost is still a prior.
- **Learners at 2× their prior:** C = 228.5 / 245.0. Still step 1 at 4 and 6 workers.
- **Learners at about 2.1× the conservative prior:** the cap is reached. Step 2 (MV-mix to days 0–182) saves only about 15 CPU-h.
- **Learners at 4×** (4 workers):
  - central: step 3 still gives 258 CPU-h and 65 h, so **step 4 (5 seeds) applies**: C 181, 45 h;
  - conservative: step 4 gives C 200, 50 h.

## 6. Not checked

- A10's remit: hostile reading of the abstract fill rules, droop fairness at large, desk-reject risk.
- The estimators' and the simulator's internals.
- The known I-090 (mult-adds) and "identical in every run" items.
- Real timing of the learning arms, which does not exist yet.
