# A7 — Pre-freeze review of the experimental design (plan v2.7), independent of A10

| Field | Value |
|---|---|
| Date | 2026-12-23 (UTC) |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-23_FR_B23_A10_review.md`, section A7 |
| Read | `prereg/preregistration.md` (§A4.3, §A6.2–A6.3, §A8, §A10.2–A10.4), `prereg/thresholds.yaml`, `AGENT_REPORTS/phase4/A6_tuning_schedules.md`, `DECISION_LOG.md` D-020…D-026; code `src/cvvbench/data/{seeds,schedules}.py`, `protocol/{metrics,stats,outcomes}.py`, `runner/matrix.py`, `configs/methods/arms.yaml`. I did **not** open `A10_prefreeze_review.md`. |
| Ran | Schedule property checks on the timing draw 2000 and on 200 synthetic roots (`seeds.root` monkeypatched in my script; the frozen root does not exist). A synthetic-data coverage test of `stats.two_stage_bootstrap`. No-control (B_nc) power flows on the 2016 profile, `case33bw`. **No arm of any kind was run on a tuning or evaluation draw.** `prereg/SHA256SUMS` was not created. No code or plan was edited. Scripts and logs: `/tmp/claude-0/s/127954732872/scratchpad/a7p4/` (`sched_check.py`, `twostage_cov.py` + `.log`, `jnc_onset.py` + `.log`). |

## Verdict: **not freeze-ready**

- **2 items block the freeze** and need an FR ruling: B-1 and B-2.
- **3 items must be fixed before the freeze**; each is mechanical.
- Everything else in my area checks out (§3).

## 1. Findings, ranked

### BLOCKS FREEZE

**B-1. The reference set "every arm of R" in the escalation and item 9(iii) includes the oracles. No code builds it.**
- **Where:**
  - `prereg/preregistration.md` l. 298 (§A6.3 reduced-arm rule) and l. 444 (§A10.2 item 9 (iii));
  - `src/cvvbench/protocol/outcomes.py` l. 133 and l. 196–218 (`vs_R`, `beats_every_arm_of_R`);
  - no caller in `src/`, `scripts/` or `tests/` builds `vs_R`.
- **Problem:** set R (§A6.2) contains B_nc, U1 and U2.
  - Read literally, N3 must beat the oracle U1 on the point estimate. Trigger (iii) then collapses into trigger (ii), and **the escalation can practically never fire**.
  - The realistic positive case is N3 ahead of every non-oracle arm of R but still above U1. That case would get neither the item-9 audit nor the full-F comparator check.
  - As written, the reading can be chosen after results.
- **Fix:**
  - Define **R⁻ = R \ {B_nc, U1, U2} = {B0, B1, B2, B4, B5, B6}**. In 33-iii, B7/B8 stay reference rows and are not in R⁻.
  - Use R⁻ in both places in the plan. Add `statistics.item9_reference_set` to `thresholds.yaml`.
  - Build `vs_R` from that key in the analysis driver, with a unit test.

**B-2. The MV-mix intervals are anti-conservative. That makes "tie", the predicted result, easier.**
- **Where:** `src/cvvbench/protocol/stats.py`, `two_stage_bootstrap` (l. 129–140) and `intervals` (l. 222–233); `protocol/metrics.py` `ENDPOINTS["MV-mix:background"]` and `run_metrics` (whole-run value, `x_window` of length 1).
- **(a) Seeds are resampled independently for each window.** `si = rng.integers(ns, size=(nw, ns))` breaks the run (draw, seed) apart. A learner's state carries over between windows of one run, so its paired differences share a run-level component. My synthetic test (`twostage_cov.log`; 3 draws × 12 windows × 10 seeds, 400 repeats) gives these 95 % coverages:

  | Between-window SD | Run-level SD | Coverage, code | Coverage, one seed resample per draw |
  |---|---|---|---|
  | 1.4 | 0 or 0.15 | 0.94 / 0.93 | 0.93 / 0.94 |
  | 0.3 | 0.3 | **0.82** | 0.91 |
  | 0.15 | 0.3 | **0.66** | 0.94 |

  - MV event windows (s_b ≈ 1.4) are barely affected.
  - **MV-mix switch windows (s_b 0.15 with IMM) are exposed** as soon as the unmeasured learner seed SD is ≥ s_b.
- **(b) The MV-mix background endpoint has one unit per run.** This is A5's P-8 problem, which D-023/D-026 fixed for 33-i only. The CI reduces to seeds within 3 draws and ignores day-to-day variation.
- **Fix (needs an FR ruling, because D-024 item 3 named the scheme):**
  - (a) Draw one seed index vector per draw and share it across windows: `si = rng.integers(ns, size=ns)`; `a[wi][:, si]`.
  - (b) Apply the 33-i block bootstraps (7- and 28-day, both required, D-026 §1) to `MV-mix:background`, with the background mask.

### FIX BEFORE FREEZE

**F-1. Droop B1 gets 32 tuning trials, not 64.**
- `runner/matrix.py` l. 92–93 `n_trials` returns 64 only for N0–N3. My check prints `matrix.n_trials(B1) = 32`.
- D-026 §6, `configs/methods/arms.yaml` (B1: `tuned_dims: 5`, `trials: 64`) and `estimators.baselines.trials(5) = 64` (tests `test_droop_d026.py` l. 128) all say 64.
- `thresholds.yaml` `tuning.tuned_dims` has no B1 entry, and `tuning.trials` lists only `N0_N3: 64`.
- **Fix:**
  - `n_trials(a)` returns `baselines.trials(TUNED_DIMS[a])`, or reads `arms.yaml`.
  - Add `B1: 5` to `tuned_dims`.
  - Write `trials: {d_le_4: 32, d_5_to_8: 64}`.
  - Add a test that the matrix trial count equals `arms.yaml` for every tuned arm.

**F-2. The escalation does not inherit the ladder, and its comparator is unspecified.**
- `runner/matrix.py` l. 133 `escalation(cell, n_seeds=10, mv_days=366)` uses defaults. Only `costing.py` passes values.
  - After ladder step 2, 3 or 4, an escalation would run seeds 8–9 or the 12-month MV year for F's arms only. It would be unpaired with the core runs.
  - **Fix:** read `ladder` from `prereg/run_matrix.yaml` inside `escalation()`, with no defaults.
- Plan §A6.3 says "rerun with F before any claim" but does not say which comparator the escalated cell reports.
  - **Fix (text):** "In an escalated cell the comparator is re-selected from F by the tuning-draw rule (§A10.2 item 5); the code is taken from the F comparator; the R-comparator contrast is reported beside it." Selection on tuning draws keeps this deterministic.

**F-3. Which 6 months of MV-mix is not stated.**
- Ladder step 2 ("MV-mix shortened to 6 months") is implemented as **days 0–182 (1 Jan–1 Jul 2016)** (`matrix.py` l. 242; placement 'year').
- Season matters for the PV-driven value. The choice is fixed and blind, but it is not in the plan.
- **Fix:** add "(days 0–182 of the profile year)" to §A6.3 step 2 and `thresholds.yaml` `schedules.ladder_mv_mix_6_months`.

### MANUSCRIPT

- **M-1. The escalation and the item-9 audit act only on apparent N3 gains.**
  - This is protective, but in a confirmatory-null study it is a null-favouring asymmetry: it can add comparators against N3, never remove them.
  - Methods should say so in one sentence.
- **M-2. Tuning episodes are event-dense; evaluation is not.**
  - Tuning has 28 events in 30 days (`case33bw`) and 32 (MV); evaluation has 12 per year.
  - Hyper-parameters are therefore selected for frequent regime changes. This affects every tuned arm, possibly more those with forgetting or memory terms.
  - It is disclosed through S-T (reported only, first secondary). Keep the sentence beside the profile-overlap text (D-022 5).
- **M-3. MV-mix event windows rest on few informative events.**
  - With 12 uniform events over 87 configurations, about 2 per draw (≈ 6 in total) fall in the 15 configurations ≥ 0.28‖X₀‖ from base, where the MV value sits (A5 §11.2).
  - State this count next to the MV-mix row. The null still rests on N-I.
- **M-4. The power variances come from G2's fixed daytime onsets.**
  - My B_nc power flows (`jnc_onset.log`) give J^nc_W at the G2 onsets (08/12/17/20 h) at 1.79× the median over all onsets. Night onsets are at 0.48–0.59×.
  - The minimum is 0.04× (base) and 0.08× (f31 c35); 1.1 % / 0.1 % of onsets are below 0.1× the median.
  - The ratio x_e does not explode under uniform onsets: the CV of 1/J^nc_W is 1.24 (uniform) vs 1.51 (G2 onsets) on base, and 0.92 vs 1.23 on f31 c35.
  - The window mix differs, however, so the §A10.4 s_b values are approximate. The realised-margin rule covers this; say so in the caveats.

### MINOR

- **m-1. Back-to-back events.**
  - Over 200 synthetic roots, the closest pair of event intervals was 23 min apart. A post-repair transient (τ 64–172 min) can therefore enter the next W window. The expected number of such pairs is ≈ 0.06 per draw-year.
  - **Fix:** report the count of windows starting < 3 h after a previous interval end. Optionally widen the redraw span to max(W, D_r) + 180 min.
- **m-2. Return-to-base transients count as background.**
  - `metrics.background_mask` excludes [t, max(end, t + W)). The transient after a switch day's 24:00 return, and after a repair, is therefore counted as MV-mix background.
  - Report the share of background ticks within 3 h of an entry end.
- **m-3. `seeds.draw_class` accepts any evaluation id 0–999.**
  - **Fix:** a guard that refuses ids not in `thresholds.yaml draws.evaluation[cell]`, plus an audit-branch whitelist. This leaves a hard trace against silently added draws.

## 2. Escalation and ladder: can they bias a result?

**Ladder:**
- It is decided once, from timing only, before the freeze, and every step applies to every arm at once.
- No outcome enters it.
- The power statements are insensitive to its seed steps, because s_b dominates. For example, the 33-iii SE goes from 0.0295 at 10 seeds to 0.0301 at 5; MV (iii) stays 0.233.
- Step 2's season is fixed (F-3).
- **No outcome bias.**

**Escalation:**
- It is deterministic and fires on the point form.
- Its added arms are tuned on tuning draws by the frozen rule. For `case33bw` they are already tuned; MV-mix tunes them on TP-2.
- It can only add stronger comparators, so it cannot help N3.
- Bias is possible only through B-1 (undefined set), F-2 (unpaired seeds, unstated comparator), and the RL-15 "triggered, not run" path. That path leaves "point estimate only", which is correct.

## 3. Checked and found consistent with the plan

**Seed tree (`seeds.py`):**
- Timing (2000, ROOT_TIMING), tuning (1000–1003, cells TP-1/TP-2), recording (REC, 21), evaluation (cells 1/2/3/5, draws 0–4/0–2) and audit (seeds 10,000+) streams are **disjoint by key**: different cell IDs, draw IDs, root or tuple length.
- The frozen root is refused if it equals ROOT_TIMING.
- The OE, Sobol (300 + arm) and arm-internal (100 + arm) offsets do not collide.
- The only shared inputs are the 2016 profile shapes, which are disclosed (D-022 5).

**Schedules (`schedules.py`, on draw 2000 and 200 synthetic roots):**
- 33-ii: 120 distinct switch days.
- 33-iii: exactly 12 events, no overlap, none past the year end, onset hours uniform (0.035–0.047 per hour vs 0.042).
- MV-mix: 168 switch days, 12 events, **no fault on a switch day**.
- MV-mix 6 months: 6 events, 84 switch days.
- 33-i: 52 mixture visits.
- TP placement s_k = 112k + U{0..111} keeps days ≤ 364.

**Windows and masks (`metrics.py`):**
- W = 120 from each entry.
- 33-i mask [t₀, t₀ + 360).
- J_ss over the last 50 %, masked ticks excluded.
- Days 364–365 join the last block.

**Power arithmetic (§A10.4):** reproduced to the quoted digits:
- T5 0.041;
- 33-ii family 0.018;
- 33-iii 0.030;
- MV (iii) 0.233.

**Intervals:** the 5-draw hierarchical bootstrap uses run means, so the run is the seed unit (correct). The 33-i block bootstrap shares block and seed indices across arms (correct).

## 4. Not checked

- A10's remit (plan–code fairness at large, outcome-printing paths beyond item 9).
- `runner/costing.py`, `run_timing.py` and the WSL2 guide (A8 editing).
- The estimators' internals, `runner/offline.py`, `run_one.py`, and the reconnect implementation.
- Whether the learner seed SD will in fact exceed the between-window SD on MV-mix switch windows. It is unmeasured by design; B-2 makes the CI valid either way.
