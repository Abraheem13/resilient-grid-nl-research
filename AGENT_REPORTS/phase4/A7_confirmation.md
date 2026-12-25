# A7 — Confirmation before the freeze, part 1 (commit ddf6dd0)

| Field | Value |
|---|---|
| Date | 2026-12-25 (UTC) |
| Prompt | `_prompts/2026-12-25_confirmation_A10_A7.md`, section "A7", items 1–3 (item 4, the oscillation audit, comes in part 2) |
| Subject | Copy without git history: `/tmp/claude-0/s/127954732872/scratchpad/recheck/conf_A7` |
| Independence | Written without reading A10's confirmation. |
| Ran | `launch.py --plan`; a row and key enumeration; a timing of the oscillation detector on synthetic traces. One process at a time, synthetic data only. No git; no `SHA256SUMS`. |
| Scripts | `/tmp/claude-0/s/127954732872/scratchpad/a7conf/`: `rows.py`, `rows2.py`, `keys.py`, `osct.py` |

## Verdict: **freeze after [D-1]**, with the part 2 condition K-1

## 1. Recheck findings, checked in the code

| Finding | Status | Evidence |
|---|---|---|
| N-1 "statistically worse" | **Closed** | `outcomes.py` l. 326–328: `worse = code == "T" and worse_j == len(raw)`. `worse_any` is kept separately and is only flagged ("worse under j of n procedures"). The abstract `k` uses `worse` (l. 643). |
| N-2 B1-1547 | **Closed** | `matrix.b1_1547_rows` generates the B1 rows of every core cell (variant `1547`, paired draws and seeds; 160 at most). `costing.C` includes `b1_1547`, with the drop-outside-cap rule in `ladder`. `RUN_ORDER` puts them after core, or last. `Analysis.b1_1547` gives the descriptive B0 − B1-1547 contrast and the abstract clause. |
| N-3 R-comparator in an escalated cell | **Closed** | `Analysis._f2_beside` (l. 740–743) builds `contrast(..., comparator_R[cell], exploratory=True)`, labelled `R_LABEL`, outside the families. |
| N-4 evaluation-draw rank | **Closed** | `Analysis.eval_rank`. The contrast against the evaluation-best arm is printed beside the row (`EVAL_BEST_LABEL`); the code stays with the frozen comparator. |
| N-5 escalation by chance | **Closed (text)** | Plan l. 622 |
| m-a "1 were" | **Closed** | `outcomes.py` l. 689 |
| m-b false L under a run effect | **Not checked** (time) | — |
| m-c the 6-month days | **Closed** | `matrix.check_mv_6_months` asserts `profile_days`, faults and days per configuration against thresholds. |

## 2. Rows that run, against plan §A6.2 and §A6.3

**Core:** `launch.py --plan` and a direct enumeration of `matrix.core` agree.

| Cell | Arms | Draws × seeds | Runs (366 d) | Plan |
|---|---|---|---|---|
| 33-ii | 18 (F) | 5 × 10 | 900 | 900 ✓ |
| 33-iii | 13 (R + B7 L0 + B8 L30 + B8 L∞) | 5 × 10 | 650 | 650 ✓ |
| 33-i | 10 (R) | 3 × 10 | 300 | 300 ✓ |
| MV-mix | 10 (R) | 3 × 10 | 300 | 300 ✓ |
| Safety pair (B2, N3; `projection="none"`) | 2 | draws 0–2 × 10 | 60 | 60 ✓ |

**Other stages:**
- **B1-1547:** 160 at most (50 + 50 + 30 + 30) ✓.
- **Tuning:**
  - case33bw: 1737 = 13 arms × (5 × 64 + 8 × 32 trials) × 3 draws + 3 B0 + 6 references ✓.
  - mvrural_x2: 777 = (2 × 64 + 4 × 32) × 3 + 3 + 6 ✓.
- **Escalation:**
  - 33-iii: 300 = 6 F-only arms × 50 ✓.
  - 33-i: 240 = 8 × 30 ✓.
  - MV-mix: 240 ✓, plus TP-2 tuning of 960 = 3 × (3 × 64 + 4 × 32) ✓.
- **Audit:** 320 = 4 arms × 5 audit seeds × (5, 5, 3, 3 draws); seed ids are 10000+ ✓.
- **Secondaries:**
  - S-T: 76 = 19 × 4, plus 4 references, on draw 1003, 90 days ✓.
  - S2: 300 (R, 33-iii, 3 draws, a_d 0.20) ✓.
  - S3: 150 (5 arms, 33-ii, 3 draws, a_d 0, full box) ✓.
- **Order:** `RUN_ORDER` and the launcher's stages 1–11 follow the binding order of §A6.3 ✓.
- **Duplicate keys:** over all 7,474 generated rows (every role, all escalations, the audit, the secondaries), **0 physical duplicates**, ignoring role and family (`keys.py`).

**Cost of the oscillation detector:**
- `OscDetector` is not yet called from `run_one` (it is part 2), so C has no line for it.
- Measured cost: 0.005–0.006 s per simulated day on benign traces and 0.018–0.020 s/day on a fully oscillating trace (m = 8 and 24).
- Over the ≈ 0.94 M run-days of C (core, B1-1547, tuning), that adds **+1.6 CPU-h, or +5.2 CPU-h in the worst case**. C stays at ≤ ≈ 218 CPU-h, so it is negligible.
- The checkpoint timing must run with the detector enabled. It will, if part 2 calls it in `run_one`.

## 3. Is every number of the plan's tables obtainable from what is stored?

- **Compact trace** (seeds 1–9, audit, tuning) = cost, vm_flag, v_int, box_change, config, d4.
  - That covers P1–P4 and S1–S4 (via the windows from the frozen schedule), VM/VI, J_tune and S-T, S2, S3, the safety pair, D4, D5 and D6 (D6 from the schedule) ✓.
  - S3 has no B_nc of its own; it falls back to the core B_nc, which is the same physical run ✓.
- **Run manifest:**
  - `box_change_minutes` and CPU time are stored ✓.
  - n_br is recorded as the status CERT_BREACH, because the run aborts at the first breach. So n_br is 0 or ≥ 1 per run, which is enough for H1(a) ✓.
- **P5 wall time per tick (median, p99):** not in the production runs. `analysis.NOT_IN_RUN_TABLES` takes it from the checkpoint timing (`_tick_wall`). This is acceptable; the caption should say so.
- **D-1 (FIX BEFORE FREEZE, or strike in the plan):**
  - D1 (estimator probe E_{e,j}: X̂ᴸ and X̃ at the end of each visit, with the compression ratio), D2 (BWT_X / FWT_X) and D3 (excitation λ_min/λ_max, IV error, per hour) are in the §A9 metric table.
  - Nothing computes them, and **nothing stores their inputs** (no X̂ in the full or the compact trace, nor in the manifest). After the runs they could be produced only by re-running.
  - Fix: store, per run, X̂ᴸ and X̃ at each visit end, plus the hourly excitation statistics (a few kB). Otherwise, mark D1–D3 "not produced" in §A9 before the freeze. Dropping them later would be an undisclosed deviation.
- **K-1 (part 2 condition):** n_osc cannot be computed for compact runs, because q_c is not stored. KR-5 and H1(a) therefore depend on part 2 writing `n_osc` and `n_osc_ticks` into every manifest (`analysis.KR5_RUN_COLS` already reads them).

## Not checked

- m-b, because of time.
- The analysis code for S-ALL beyond the column sources.
- Item 4, which comes in part 2.
