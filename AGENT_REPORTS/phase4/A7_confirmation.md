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

---

# Part 2 (2026-12-26): diff ddf6dd0..HEAD (e779ca0)

| Field | Value |
|---|---|
| Prompt | `_prompts/2026-12-26_confirmation_part2.md`, section "A7"; FR §9.10–§9.13; plan v2.16 |
| Read on | `/tmp/claude-0/s/127954732872/scratchpad/orch/snap/repo` and the repository (read-only `git diff`) |
| Ran | `tests/test_osc_runner.py` and `tests/test_probe.py`: 12 passed. My own loop check (`a7conf/radius.py`) and the m-b replicates (`a7conf/mb.py`, `mb.log`). Synthetic data only. |

## Closure of D-1 and K-1

| Item | Status | Evidence |
|---|---|---|
| **D-1** (D1–D3 inputs) | **Closed** | `runner/probe.py` stores X̂ᴸ (`X_raw`) and X̃ (`X_proj`) at the run start, every entry end, the tick before every entry, and the run end. For F_IV arms it also stores the hourly λ_min/λ_max of `fiv.Szz`. There is one F_IV implementation (`estimators/arm.py`, `common.FIV`), so no arm is missed. D2 uses the "tick before entry" estimate (plan l. 411). D3's IV error and dither signature are struck in the plan before the freeze (l. 412, FR §9.12), so they are not a silent drop. |
| **K-1** (n_osc in every run) | **Closed** | `run_one` feeds `OscRecorder` every tick, in every mode, and writes `n_osc`, `n_osc_ticks` and `osc{…}` into every manifest, aborted runs included (`finish()` after `RunAborted`). `loader.RUN_COLS` carries `n_br`, `n_osc` and `n_osc_ticks`, also on failed runs. A missing count stays blank, never 0. |

## Item 4: does the spectral radius belong to the loop that really runs?

**Yes.** `analysis.increment_radius` takes the spectral radius of I − α(X̃ᵀX + ρI). That is the exact linearisation of `ofo.step`, q⁺ = clip(q_c − α(X̃ᵀ(v − v_ref) + ρq_c)) with v ≈ V₀ + X(q_c + d), inside the box. Each ingredient matches the running loop:

- **Sign:** the negative-gradient step ✓.
- **Step and ridge:** α and ρ are the run's own `P.alpha` and `P.rho`, written into the excerpt metadata (`osc_step`) ✓.
- **Estimate:** X̃ is the estimate the step used at that tick. It is logged after `proj(Xh)`, so it is the projected one; for constant arms it is V[0]; for the unprojected safety pair it is X̂, but those arms are not KR-5 arms ✓.
- **True sensitivity:** X is `W.plants[ci].sens_q(Vn)` at the solved voltage of the same tick and configuration ✓.
- **Dither:** it enters only as an additive forcing X·d, which is correctly outside the map ✓.

**My check with the real `ofo.enter_tick` and `ofo.step`** (linear plant, wrong estimate, α chosen so the radius is 0.95 or 1.05):

| Radius from the audit | Measured growth per tick of the q_c increments | n_osc |
|---|---|---|
| 0.950 | 0.951 | — |
| 1.050 | 1.048 | 1 |

**Detector input in every mode:**
- OFO: q − d = the entered q_c ✓.
- B3 excitation: d = ξ and q = q_c + ξ ✓.
- B1: the clipped droop state, with d = 0 ✓.
- B_nc: 0 ✓.

**Notes (no fix needed before the freeze):**
- **n-1.** The map holds X̃ fixed, so it omits the estimator's own coupling to q. This is acceptable because the verdict is "unstable" if either the map radius or the data-based 120-tick r̂ is ≥ 1, and "ringing" needs both < 1 (`audit_osc_event`). Methods should say "radius of the frozen-estimate map".
- **n-2.** A disconnected DER feeds the detector q = 0, while its q_c keeps integrating. Its column is still in the map, although it has no feedback path while it is off. The effect is limited to outage periods, after which q_c is reset at the event; at most it makes the radius conservative.
- **n-3.** The box is not linearised. This is documented, and it is conservative for KR-5.

**Resume:** `test_resume_gives_same_counts_and_excerpts` and `test_probe_resume_identical_and_fiv_hourly` pass. The detector window, the excerpt tail, open excerpts and probe rows are all in the checkpoint. A checkpoint without the oscillation state refuses to resume ✓.

**Withheld before the freeze:**
- `timing_only = not is_frozen`. For `LEARNING_ARMS`, nothing is returned or written before the freeze: no count, no excerpt (`out_dir=None`) and no probe. `test_learning_arm_withheld_before_freeze` and `test_probe_withheld_for_learning_arm_before_freeze` pass ✓.
- **n-4.** The counts do sit in the checkpoint state. This is only reachable if a timing run passes day 30, while timing runs are 7 days, and the checkpoint is cleared at OK. It is acceptable.
- **n-5.** B3 and B4 are not in `LEARNING_ARMS`, so their draw-2000 counts are stored. This is consistent with the PHASE4_BRIEF list.

## m-b: false L at truth 0 with a run effect

- **Runs:** `a7conf/mb.py`, 40 null studies with every true difference 0 and a run-level seed SD of 0.3, giving 240 F2 contrasts.
- **Result:** **0 false L**. The recheck's harm runs had 1 false L in 125 null contrasts, so the pooled rate is **1/365 ≈ 0.3 %**.
- **Codes:** T 49, inconclusive 191. The abstract count k was ≥ 1 in 1/40 studies.
- **Closed.** Results can print "simulated false-L rate under a run effect ≈ 0.3 %" beside A5's table.

**n-6 (note).** `c.worse` is set in `decide` before Holm. When Holm turns T into "inconclusive" (`apply_family`, l. 515–516), the flag stays True. This was seen once in 33-ii. It has no effect on any output, because the abstract `k` and the T summaries filter on the final code or class. For hygiene, `apply_family` could clear `worse` and `worse_any` when it demotes a code.

## Part 2 findings

- **Must fix before the freeze:** none.
- **Notes:** n-1 to n-6 above. The one Methods sentence (n-1) is: "radius of the frozen-estimate map; the verdict also needs the data-based r̂ < 1".

**freeze**
