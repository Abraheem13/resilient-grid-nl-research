# A6 — Tuning episodes, J_mix visits and offline classification (I-057 item 6; D-020 items 6–10)

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture Scientist |
| Date | 2026-12-22 |
| Deliverable | Codeable definition of the TP-1/TP-2 tuning episodes, J_tune, the exclusions and the J_mix visits; exact-accumulator classification (D-020 item 8); measured CPU time of `offline_init` (I-059) |
| Binding inputs | A1 v2.3 §A4.1, §A4.3, §A7 items 4–6, §A8.2; D-018; D-019 items 1, 5, 7; D-020; `src/cvvbench/data/seeds.py`, `schedules.py`; 366-day year (I-053) |
| Status | **APPROVED WITH CHANGES by FR (D-022, `FR_ruling_tuning_schedules.md`, pending HOD); all D-022 text changes applied (items 2–8, marked [D-022 n]).** For the freeze manifest. No tuning or evaluation draw was used. The only run was the `offline_init` timing on synthetic data (§3.1), which printed CPU seconds only. |

Notation: a tick is 1 min, a day is 1,440 ticks. `seeds.*` are functions of `src/cvvbench/data/seeds.py`; `_switching` and `_events` are functions of `schedules.py`. "s/init" is CPU seconds per `offline_init` call.

## 1. Tuning episodes (TP-1 `case33bw`, TP-2 MV-rural ×2)

### 1.1 Draws, seeds, streams
- **Draws:** `draw = 1000 + k`, k = 0, 1, 2, per feeder. They are disjoint by id from evaluation (0–4), timing (2000) and audit (≥ 10,000) draws [D-020 6(a)].
- **Seed:** one replicate seed, `seed = 0`, per draw.
- **Cell keys:** `"TP-1"` (`case33bw`) and `"TP-2"` (`mvrural_x2`), as in `seeds.CELL_ID` (11, 12).
- **Episode:** 30 days = 43,200 ticks.
- **Streams:**
  - schedule: `seeds.schedule_rng(feeder, TP-n, draw)`;
  - load OU, PV OU, noise, dither: `seeds.stream_rng(feeder, TP-n, draw, 0, s, d)` with d = episode day 0…29;
  - arm-internal: `seeds.arm_rng(feeder, TP-n, draw, 0, arm)`.
- **Common random numbers [D-020 6(b)]:** every trial of every arm in a draw sees byte-identical exogenous, noise and dither arrays. An arm's internal stream is the same for all of its trials, so the trials of one arm differ only in their hyper-parameters.
- **New seed-tree keys** (to be added to `seeds.py` and frozen with it; A8):
  - *Sobol scramble, per arm:* `SeedSequence(ROOT, spawn_key=(FEEDER_ID, CELL_ID[TP-n], 0, 300 + ARM_ID[arm]))`. Trial i is point i of `scipy.stats.qmc.Sobol(d, scramble=True, seed=…).random_base2(log2 T)`, with T = 32 (d ≤ 4) or 64 (N0–N3). The point is mapped to values by the ranges in `configs/methods/arms.yaml`.
  - *OE seed, per arm (the `rng` of `offline_init`):* `SeedSequence(ROOT, spawn_key=(FEEDER_ID, CELL_ID[TP-n], 1000, 0, 200 + ARM_ID[arm]))`. The same OE seed is used in every tuning trial and in every evaluation cell of the feeder.

### 1.2 Placement in the profile year (366 days)
- The **first** integer drawn from the schedule stream gives the start day, **s_k = 112·k + rng.integers(0, 112)**.
- So s ∈ [0, 335] and the profile days s…s + 29 ≤ 364. The three draws fall in the first, second and last third of the year, so each sees a different season.
- Episode tick τ uses profile minute s·1,440 + τ, with `day_of_year = s + ⌊τ/1440⌋`.
- OU variability, the PV clip [0, 1.1 × rating] (D-020 item 4), noise and dither apply as in every cell. The Q limits, the D-018 box, V_ref and the frozen (ρ̄, ᾱ) are the feeder's.

### 1.3 Switch and event content (fixed counts, nothing adaptive [D-020 6(c)])
The schedule stream is used in this order:
1. s;
2. switching, by `_switching` with `n_days = 30`;
3. events, by `_events` with `allowed_days` = the non-switch days: onsets first; then one permutation draw, assigned in time order (§7 RL-14).

D-020 item 3 applies: an onset whose interval [t, t + max(W, D_r)) passes the episode end is redrawn.

| Feeder | (ii) switching | (iii) events | (i) background |
|---|---|---|---|
| `case33bw` | T1–T5 × 3 days = **15 switch days**. Base → T_k at 06:00, back at 24:00. W = 2 h from 06:00. | **28 events**: every admissible restoration configuration exactly once, in the order of a uniform random permutation assigned to the onsets in time order. Onsets are uniform over the minutes of the 15 non-switch days, drawn without replacement and redrawn on overlap. D_r = 2 h, then base. D-020 item 2 reconnect rule. | All ticks outside switch and event intervals |
| MV-rural ×2 | 7 configurations × 2 days = **14 switch days** | **32 events**: the first 32 entries of a uniform random permutation of the 87 admissible configurations, on the 16 non-switch days. The 2 out-of-hull configurations never occur (R5). No reconnect rule on MV (§A3.1). | As above |

- Every entry is tagged first-occurrence or repeat.
- The arm is re-initialised at the start of each draw's episode, from its offline state or its initial state.
- **Rationale [ANALYSIS]:**
  - Evaluation has 12 events per year. Here every (iii) configuration of `case33bw` gets one tuning window per draw.
  - The (ii) share of days, 50 % / 47 %, is close to evaluation (33 % in 33-ii, 46 % in MV-mix).
  - Each (ii) configuration has a first entry and at least one repeat per draw, so memory arms are tuned with revisits.
- **Sparse-density check (reported, never used for selection or comparators) [D-022 4]:** after tuning, the top 4 trials of every arm by J_tune are re-run on one 90-day episode per feeder (draw 1003, events at 12 per year, which gives 3; switching scaled), with the same J_tune formula. Reported: the rank correlation, and whether the selected trial stays first. It runs as secondary S-T (about 3 CPU-h), placed before S2 under the first-misfit rule.

### 1.4 J_tune (one number per trial; weights fixed before any run [D-020 6(e)])
- **Per-window endpoint (D-019 item 1):** w = Σ_{t∈W}(c_t − c_t^orc) / J^nc_W, in %, with c^orc from U1 and J^nc_W from B_nc on the same draw and seed.
- **Window types:**
  - (ii): the 2-h post-switch windows;
  - (iii): the 2-h post-event windows (J_post);
  - (i): each day's minutes outside switch and event intervals, one window per day.
- **Combination:**

  **J_tune = (1/3)·Σ_{k=0}^{2} [ (1/3)·(m̄_ii,k + m̄_iii,k + m̄_i,k) + w_v·VM_k/30 ]**

  - m̄_f,k is the mean over the windows of family f in draw k.
  - VM_k is the violation-minutes over all minutes of draw k.
  - w_v = 1 (% J_nc per violation-minute), ratified for tuning only.
  - **The families get equal weight, not window-count weight.** One configuration serves every cell of the feeder, and window-count weighting would let the 15–16 background days dominate.
- **Infeasible trial:** a KR-5 event or ESTIMATOR_FAIL in any draw sets J_tune = +∞.
- **Selection:** the trial with the lowest J_tune; ties go to the lowest trial index.
  - If every trial is infeasible, the arm's rows read 'no feasible configuration' in every cell. It is excluded from the comparator choice and counted as not beating its comparator. No ruling, and no added trials [D-022 8].
  - The arm is flagged "not converged" if the best index is ≥ 3T/4 (A6 C4).
- **Comparator per cell (§A10.2 item 5):** the best non-oracle arm of the cell's arm set, ranked by that cell's own family mean on the tuning windows, averaged over the 3 draws. That is m̄_ii for 33-ii, m̄_iii for 33-iii, m̄_i for 33-i, and the equal-weight MV mean for MV-mix.
- **Labels:** B8 is tuned at L = 30 min. B7 (L = 0) and B8 (L = ∞) reuse that configuration, because L is swept, not tuned.

### 1.5 Exclusions [D-020 6(d)]
- **Mixture visits (§2) never occur** in tuning episodes, in OE or in the library.
- **Hold-out configurations never occur.** G2-HO is reported only (D-019); the library and tuning set are complete [D-022 7].
- **Profile overlap (Limitations text) [D-022 5]:** "Tuning, offline recording and evaluation share the single 2016 profile year. Their streams are disjoint, but the load and PV shapes are not. The optimism this creates applies to every tuned arm, and is possibly larger for arms with more hyper-parameters." 

### 1.6 Step 0 of TP-1/TP-2 (after the freeze; D-020 item 7)
- **Recording [D-022 3]:** B0 (dither on, no learning), base topology forced, seed 0, on the dedicated recording key `cell = "REC"` (new `CELL_ID`, draw 1000; tuning draw class, so it is refused before the freeze). It covers 36 profile days, r = 0…35, at day 10r + rng.integers(0, 10) from `schedule_rng(feeder, "REC", 1000)`. Its load, PV, noise and dither streams are keyed by `REC` and are disjoint from every TP, evaluation, timing and audit stream. The result is `Recorded` per day plus Γ̂₀ = S_φz S_zz⁺ pooled over the 36 days. OE surrogate day e (0…E_off − 1) uses recorded day e mod 36.
  - *Code (A6):* `common.oe_days` takes a list of `Recorded`; day e uses `days[e % R]` (κ, p, v, minute and that day's residuals for the bootstrap). `Recorded` carries the day's IV sums `S_phiz`, `S_zz`; `common.pooled_gamma0(days)` returns (Σ S_φz)(Σ S_zz)⁺ (sums pooled, not an average of per-day estimates), which the runner passes as `hp["gamma0"]`. B10's e_κ normaliser is pooled over all days.
  - *Recorded κ of day r (§7 RL-9):* a fresh F_IV started at the pooled Γ̂₀, run over day r.
  - *Owner of the REC key, its streams and the recording run:* A8 (`seeds.py`, runner).
  - *Cost:* about 20 CPU-s per feeder for the recording; E_off and N_pass are unchanged, so §3.1 is unchanged.
- **B3 a_x calibration:** the rule is in A6 §4.4, as amended by D-020 (FR's "§4.3" refers to B3's section, which is §4.4 in the spec). It runs per B3 trial on draw 1000 and reads only RMS(ξ).
- **Offline initialisation:** re-run for every tuning trial with that trial's hyper-parameters and the arm's OE seed. For evaluation it runs once per (arm, feeder) with the frozen hyper-parameters and is stored as checkpointed state.
- **Validity check (D-020 item 11):** the runner calls `est.require_offline(expected)` before tick 0. `offline_sig` is a SHA-256 over **every** recorded day (all 36: κ, residuals, p, v, minute, S_φz, S_zz, and the day count), the hyper-parameters (arrays by their bytes, so Γ̂₀ is covered) and (E_off, N_pass, …). The runner adds the draw class and writes the hash to the manifest.

## 2. Mixture visits and J_mix (33-i only; A6 §7, A1 §A4.1)
- **Regimes:** the 8 family-(i) k-means centroids (A7 §3.3). Each is a (load, PV) multiplier pair under the multiplier function of §7 RL-3: Σ load / annual peak of aggregate profile load, and Σ PV / annual peak of aggregate PV. (This corrects "PV / rated". The rescaling ratios P*/mean(PV multiplier) only need one consistent function.)
- **Count and timing:** **52 visits per 33-i draw-year**, one per 7-day block b = 0…51 (days 7b…7b + 6; days 364–365 have none).
- **Draws per block**, all from the 33-i schedule stream `seeds.schedule_rng("case33bw", "33-i", draw)`, which `schedules.py` does not otherwise use, in this order:
  1. day d = 7b + rng.integers(0, 7);
  2. start minute t₀ = rng.integers(540, 781), i.e. 09:00–13:00;
  3. (r₁, r₂) = rng.choice(8, 2, replace=False);
  4. u = rng.uniform(0.25, 0.75).
- **Length and redraw:** each visit lasts 4 h (240 ticks). Steps 1–4 are redrawn if the segment's mean PV multiplier is < 0.05, or if any rescaled tick has a PV multiplier > 1. After 100 redraws a block has no visit; this is logged. The 33-i masks follow the visits actually drawn [D-022 2].
- **Rescaling:**
  - The target is (L*, P*) = u·centroid(r₁) + (1 − u)·centroid(r₂).
  - Over the visit, every bus load (P and Q, constant power factor) is multiplied by L*/mean(load multiplier), and the PV shape by P*/mean(PV multiplier), both over the segment.
  - Rescaling is applied to the real profile before OU variability and the PV clip.
  - The topology is base.
- **Same for every arm [D-020 6(f)]:** the visits depend only on (feeder, cell, draw), never on seed or arm.
- **Metric:** J_mix = mean over visits of Σ_{t∈[t₀, t₀+W)}(c − c^orc)/J^nc_W, with W = 2 h. This is J_rev on the mixture visits, A1 S3.
- **Masking:** the 33-i primary J_exc and J_ss exclude [t₀, t₀ + 360) of every visit (the visit plus a 2-h tail).
- **Arms reporting it:** every 33-i arm (set R: B_nc, B0, B1, B2, B4, B5, B6, N3, U1, U2).
  - The visits sit inside the existing 33-i runs, so they add no runs.
  - U1 is not an upper bound at a mixture point, so U2 is reported beside it.
  - The prediction is null.

## 3. CPU time

### 3.1 `offline_init`, measured (I-059) [MEASURED on synthetic data]
- **Script and logs:** `AGENT_REPORTS/phase4/pilot_code/a6w2/time_offline_init.py`; logs `timing_case33bw.log` and `timing_mv_and_C2_10.log`.
- **Data:** a random linear library and a random 1,440-tick recorded day. Nothing comes from any feeder or draw.
- **Settings:** m = 6, n = 12, N_b and knobs from `protocol/budget.KNOBS`, E_off = 200, N_pass = 3 where iterative and 1 for exact accumulators (D-020 item 8).
- **Method:** `time.process_time`, 1 BLAS thread, `nice`, on a shared host (load average about 6). Median of 3 calls.

| Arm | Feeder knobs | C2 = 15: three calls (s) | median s/init | C2 = 10: median s/init |
|---|---|---|---|---|
| B4 | `case33bw` | 0.1, 0.1, 0.0 | **0.1** | — |
| B9 | `case33bw` | 18.8, 17.5, 17.0 | **17.5** | — |
| B10 | `case33bw` | 197.0, 179.6, 231.9 | **197.0** | — |
| N0 | `case33bw` | 25.8, 22.9, 21.4 | **22.9** | 16.3 |
| N1 | `case33bw` | 100.5, 75.3, 98.5 | **98.5** | 110.1 |
| N2 | `case33bw` | 29.5, 26.6, 31.5 | **29.5** | 36.8 |
| N3 | `case33bw` | 141.6, 108.1, 88.2 | **108.1** | 130.4 |
| B4 | MV-rural | 0.0, 0.1, 0.0 | **0.0** | — |
| N3 | MV-rural | 73.1, 83.5, 98.4 | **83.5** | not timed (scaled ×1.21 from `case33bw`) |

- **Reading:**
  - The total is dominated by B10 (BPTT) and the keyed arms N1/N3 (k-means plus Python-level per-tick slot reads).
  - C2 is a tuned choice in {10, 15, 20}, so the central figure uses C2 = 15 and the conservative figure uses max(C2 = 10, C2 = 15).
  - The spread between calls (up to ±25 %) is load noise on a shared host.
- **Unit cost:** about 0.11–0.23 ms per estimator tick for the NL and B10 arms. FR's assumption was 0.1 ms.

### 3.2 Tuning CPU-h per arm

- **Assumptions:**
  - 3 draws × 30 days × 1 seed per trial.
  - A8's median per-day costs (`budget_v4.txt`, no reductions).
  - Setup of 8.6 s / 20 s per run.
  - Learning arms cost B2 + 0.30 s/day (central) or max(B2, B6) + 0.30 s/day (conservative).
  - Offline initialisation is once per trial, from §3.1.

| TP-1 `case33bw` | Trials | Closed-loop CPU-h, central / conservative | `offline_init` CPU-h, central / conservative |
|---|---|---|---|
| B1 | 32 | 0.34 | 0 |
| B2, B3, B4 | 32 each | 0.74 each | 0 (B4 < 0.01) |
| B5, B8 | 32 each | 0.42 each | 0 |
| B6 | 32 | 1.12 | 0 |
| B9 | 32 | 0.98 / 1.36 | 0.16 |
| B10 | 32 | 0.98 / 1.36 | **1.75** |
| N0 | 64 | 1.96 / 2.72 | 0.41 |
| N1 | 64 | 1.96 / 2.72 | **1.75 / 1.96** |
| N2 | 64 | 1.96 / 2.72 | 0.52 / 0.65 |
| N3 | 64 | 1.96 / 2.72 | **1.92 / 2.32** |
| B_nc and U1 references | — | 0.02 | — |
| **TP-1 total** | | **14.4 / 18.1** | **6.5 / 7.2** |

| TP-2 MV-rural | Trials | Closed-loop CPU-h | `offline_init` CPU-h, central / conservative |
|---|---|---|---|
| B1 | 32 | 0.80 | 0 |
| B2, B4, B6 | 32 each | 1.17 each | 0 |
| B5 | 32 | 0.92 | 0 |
| N3 | 64 | 2.83 | **1.48 / 1.79** |
| References | — | 0.05 | — |
| **TP-2 total** | | **8.1** | **1.5 / 1.8** |

- **Step 0:**
  - B3 calibration (at most 32 trials × 3 passes × 30 days): ≤ 0.74 CPU-h.
  - The recording takes 1 day, which is negligible.
- **Evaluation:** offline initialisation once per (arm, feeder) costs 0.14 + 0.03 CPU-h.

**Budget effect [ANALYSIS]:**
- Measured offline initialisation adds **+8.0 CPU-h (central) / +9.0 (conservative)**, plus ≤ 0.9 for Step 0 and evaluation initialisation.
- On FR's post-D-020 figure (about 131 / 139 median), that gives about **140 / 149**. This is below 150, with almost no margin on the conservative branch.
- **Resolved by FR [D-022 6]:** the 64-trial parity is already in D-019's 124 / 132 ("+3 / +3.5"), so the core is **about 140 / 149 CPU-h**. The D-019 ladder stands; on a small overrun, step (iii) (MV-mix to 6 months, about −9 CPU-h) acts first.
- A1 §A6.3 step 1 (text by FR): "C includes the measured `offline_init`, Step 0 and D4 costs, all timed by the median of 3 runs on the production host; container figures are priors only." The §3.1 figures are therefore priors and are re-timed on the production host at the checkpoint.

## 4. Exact accumulators versus iterative components (D-020 item 8)

| Arm | Component | Class | Passes |
|---|---|---|---|
| B4 | Pooled LS information Σκκᵀ and Σνκᵀ (initial θ_f = θ_s) | Exact accumulator | 1 |
| B9 | Key standardiser (μ, sd) of OE chunk features | Exact (moments) | 1 |
| B9 | Inducing inputs Z_u: k-means on the one-pass features | Iterative, on fixed data (50 Lloyd iterations) | 1 (features) |
| B9 | Posterior precision Λ and η, pre-load at λ_GP = 1 | Exact accumulator (conjugate posterior) | **1** (was 3; R-21 overruled) |
| B10 | B⁰ initialisation: SVD of the library {θ_j − Θ₀} | Closed form, no OE pass | 0 |
| B10 | Key standardiser | Exact (moments) | 1 |
| B10 | Meta-features B (truncated BPTT, Adam) | Iterative | 3 |
| N0, N2 | Slots U by level-2 writes (fit or meta), F by level-1 proximal steps, e_κ | Iterative (proximal or implicit) | 3 |
| N1, N3 | Key standardiser | Exact (moments) | 1 |
| N1, N3 | Keys: k-means on the one-pass features | Iterative, on fixed data | 1 (features) |
| N1, N3 | Slots U and keys (η_c drift) by level-2 writes; F; e_κ | Iterative | 3 |

- The chunk statistics (S, C or H, E) of N0–N3 are reset at every chunk boundary. They are inputs to an iterative write, not exact accumulators of the offline state.
- No arm keeps a count across OE days.
- **Code:** B4 and B9 now use one pass whatever `N_pass` says. The tests `test_exact_accumulators_use_one_pass` (N_pass = 1 and 3 give identical states) and `test_iterative_arm_uses_n_pass` check this.

## 5. Readings R-2 and R-5 (D-020 item 10)
The numbers R-2 and R-5 were never assigned in the wave-1 report: the list skips them, and no code comment uses them. **They are unused.** There is nothing to ratify.

## 6. Code changes in this wave (A6 files only)
- `estimators/baselines.py`:
  - B4 pre-load uses one pass.
  - B3: ξ is applied at the dither's position. The cap a_x ≤ a_d is enforced, `scale_to_box` does uniform scaling, and the scaling count is kept as `_log_n_scaled`.
- `estimators/gp.py`: B9 pre-load uses one pass.
- `estimators/arm.py`:
  - `needs_offline`, `offline_signature`, `require_offline` and `OfflineStateError` are added.
  - `_log*` state keys are not counted as memory (S unchanged: B3 S = 274).
- `estimators/meta.py` and `estimators/nl.py`: `offline_init` records `offline_sig`.
- **D-022 item 3 (A6 code):** `estimators/common.py` gains `as_days`, `pooled_gamma0` and the `S_phiz`/`S_zz` fields of `Recorded`, and `oe_days`/`oe_passes` take a list of days (day e uses e mod R). A single `Recorded` still works as a one-day list, with identical output. `meta.py` pools e_κ over the days. `arm.offline_signature` hashes every day.
- `tests/test_estimators_a6.py` has 15 tests for D-020 items 8, 9 and 11, plus the D-022 tests:
  - `test_oe_day_e_uses_recorded_day_e_mod_R` (R = 36, E = 80; κ, p, v, minute and the residual rows come from day e mod 36 only);
  - `test_single_recorded_equals_one_day_list`;
  - `test_pooled_gamma0_pools_sums`;
  - `test_offline_signature_covers_every_recorded_day` (for each of the 7 offline arms, a change in day 36 alone, or a missing day, changes the hash);
  - `test_rec_streams_differ_from_tuning_day0` (REC versus TP-n draws 1000–1002 day 0, 33-i and the timing draw; it skips until A8 adds the key).
- **Test results (2026-12-23):** the full fast suite gives **257 passed, 1 skipped** (the REC test). The earlier U2 golden failures came from a concurrent rewrite of the golden file and do not recur.
- **Runner side (A8):**
  - Call `require_offline` before tick 0.
  - Apply ξ from `B3.excitation()` as q = q_c + ξ, in place of the dither, and re-apply `B3.scale_to_box(ξ, a_d·Q_max(t))` at the application tick.
  - Use the (1 − a_d) box for B3.

## 7. Answers to A8's readings (wave 3; `A8_wave2_report.md` §6, §9)

| ID | Verdict | Settled text (clause) |
|---|---|---|
| **RL-1** | **Accepted** | MV-rural library = A7's 97-entry q = 0 bank, **one entry per configuration at the annual-mean snapshot**: base + 7 (ii) + 89 (iii) = 97. This is A1 v2.3 §A7, "Library and budget knobs" (A6 Gate 3 C2, D-019). The `case33bw` rule (10 + 1 + 3 per configuration) is **not** carried over; it would give 299 and change every MV knob. The 89 (iii) entries include the 2 out-of-hull configurations (lines 77, 78). They are library entries only and never occur as events (R5). This was frozen as given, and I do not propose removing them (that would make 95, a re-ruling). |
| **RL-3** | **Accepted; my §2 corrected** | The multiplier of a tick is m(t) = (Σ_bus P_load(t) / max over the profile year of the aggregate profile load, Σ_DER P_PV(t) / max over the profile year of aggregate profile PV). It is taken at the tick, after OU variability, the PV clip and the reconnect rule. A library entry uses the same function at its snapshot. U1 picks, within the true configuration, the entry nearest in m (Euclidean, unweighted; `U1` code unchanged). The J_mix centroids and rescaling (§2) use the same function. |
| **RL-5** | **Superseded by D-022 item 3, with a correction** | IR-2's "from the same day" is replaced by: **Γ̂₀ = pooled_gamma0 over the 36 REC days**, and A6 does not derive it inside `offline_init`. **Correction:** spec §3.1 (line 146, "Γ̂ is initialised from the 36-day recording", O = 1) applies to **every arm with an F_IV front-end**, not only the offline arms. A8's `make_offline_state` passes it to B4, B9, B10 and N0–N3. The runner must also pass `hp["gamma0"]` = the same pooled Γ̂₀ to **B5, B6, B7, B8 and U1** in tuning and evaluation. Otherwise they start at Γ = I, which is an unequal start. B2 and B3 have no F_IV. |
| **RL-9** | **Accepted as the definition** | Recording pass 1 forms each day's S_φz, S_zz. These come from the B0 loop, so they do not depend on Γ. Pass 2 forms each recorded day's κ with a **fresh F_IV per day, started at the pooled Γ̂₀** and run with its normal forgetting and 15-tick refresh. This is the same start every run's F_IV gets at t = 0. Using all 36 days in Γ̂₀ before day r's κ is allowed, because the recording is offline. Text for §1.6: "Recorded κ of day r: a fresh F_IV started at the pooled Γ̂₀, run over day r." |
| **RL-12** | **Accepted** | An offline state's `_rng*` keys are never loaded into a run. Online arm-internal randomness always comes from `arm_rng(feeder, cell, draw, seed, arm)` of that run (CRN, A1 §A8.2). OE randomness, including the k-means seeding, comes only from the OE seed (§1.1). Today no offline arm keeps an arm-internal generator; only B3 has `uses_rng`. The rule therefore matters only if one is added. |
| **RL-14** | **Accepted, exact position** | In a TP episode, after the n_ev-th accepted onset, the schedule stream makes **one** call, `rng.permutation(len(admissible))`. The event that is i-th in time order gets configuration `perm[i]`. That is all 28 on `case33bw`, and the first 32 of 87 on MV. The onset loop draws no per-event configuration. This matches `schedules._events(event_cfg_rule="permutation")`. Text for §1.3: "(3) events: onsets first; then one permutation draw, assigned in time order." |

**Library size behind every budget table (RL-1):**

| Table | `case33bw` | MV-rural |
|---|---|---|
| A6 spec §6.2 budget table | 110 | — |
| `phase3/pilot_code/a6g3/budget_mv.log` | — | **97** (primary rows); 95 rows are an alternative only |
| `protocol/budget.py` `KNOBS`, `configs/methods/arms.yaml`, A1 v2.3 §A7 knobs | 110 | 97 |
| §3.1 `offline_init` timing (synthetic library of that size) | 110 | 97 |
| A8 `budget_v4` CPU-h (B5–B8 bank scoring scales with N_b) | not recorded in the log | not recorded in the log; A8 builds and asserts 97, so A8 should confirm 97 was timed |

No table assumes 299. The budget therefore stands as long as A8 confirms that the MV timings used the 97-entry bank.

- **Code:** no change. No reading showed an error in A6 code.
- **Runner (A8):** the RL-5 correction is a runner change.

## 8. D-026: stronger B1 droop, with A3's widening and A10 F-5

**Code (A6):**
- `control/droop.py`:
  - `RANGES` is the single source of the space (5 dimensions).
  - `D_S_MAX = 0.18` and the curve-centre band sit next to it. The band is 0.95–1.05 p.u. absolute on both feeders (`V_C_ABS`; fix after the coordinator's check, since MV-rural V_ref = 1.025 had allowed 1.075).
  - `hp_from_unit` maps a Sobol point and enforces δ_s ≤ 0.18 by a conditional width, so no trial is lost.
  - `DroopParams` gains `d_c` and `T_v_s` and validates against `RANGES`.
  - The stateful controller `Droop` holds L, which is checkpointed.
  - The screens are `admissible` (unchanged, plus an optional `patterns`) and `admissible_adaptive`.
- `runner/run_one.py`: the DroopParams build line builds `Droop`. **I also made two small edits to A8's lines:** the checkpoint save adds `droop=…` and the resume adds `dP.load_state_dict(…)`. This was needed for "T_v state in the checkpoint". A8, please review.
- `protocol/budget.py`: TUNED_DIMS B1 3 → 5 (64 trials).
- `configs/methods/_generate.py` and `arms.yaml`:
  - the B1 entry is generated from `droop.RANGES`, with scales, the map, `d_s_max` and `v_c_abs`;
  - B7 has `own_trials: 0, config_from: B8 (L30)` and B8 has `reused_by` (A10 F-5);
  - A8's `no_fiv_arms` entry is kept.
- **Tests:** `tests/test_droop_d026.py`, 10 tests on synthetic plants only. The pre-D-026 droop is reproduced bit for bit, and the golden B1 hash is unchanged (`test_golden[case33bw/33-iii/B1]` passes).

**Ranges (A3, widened by the D-026 rule):**

| Dimension | Range | Scale |
|---|---|---|
| δ_db | [0, 0.03] | lin |
| δ_s − δ_db | [0.01, 0.18 − δ_db], δ_s ≤ 0.18 | lin |
| γ_r | [0.05, 1] per minute | log |
| δ_c | V_ref + δ_c ∈ [0.95, 1.05] p.u. absolute | lin_abs_centre |
| T_v | {∞} ∪ [300, 5000] s | inf_or_log |

- The centre is kept in 0.95–1.05 p.u. absolute: δ_c is drawn on [0.95 − V_ref, 1.05 − V_ref] (the absolute band alone, D-028 §4.3), which on MV-rural is [−0.075, 0.025], and L is clipped to [0.95 − δ_c, 1.05 − δ_c]. `droop.hp_from_unit` now **requires** `v_ref=`. **A8:** `runner/tuning.py` line 68 must pass the feeder's v_ref. Until it does, `tests/test_a10_fix.py::test_hp_from_unit_against_independent_reference` fails. That failure is deliberate: a silent default would bring the defect back on MV.

**Stability [ANALYSIS + tests]:**
- **Washout:** with V_c following V, the steady-state support decays to the δ_c offset term, and to 0 inside the dead band.
- **The existing screen does NOT cover the slow state.** Scalar counterexample inside the box: γ_r = 0.99, a = 1, T_v = 300 s. The old norm is 0.98, but an eigenvalue is < −1.
- **New screen:** a contraction of (q_c, L) in one weighted norm diag(I, cI), max over the vertices < 1. It is exact in 1-D over the whole widened box (test).
  - δ_c does not enter the screen. A wider δ_s only lowers the gain.
  - It is a proof for a time-varying X in the hull, with dead band and clips, if every dead-band slope pattern is checked (`patterns=True`).
  - The old T_v = ∞ screen has the same pre-existing pattern gap (A6-B1-2).
- **Screen cost**, on a synthetic set with 874 vertices and m = 6:
  - with patterns: 1.5 s (old) and 33 s (adaptive) per trial;
  - without patterns: 0.02 s and 0.5 s.

**YAML change for A1 (`prereg/thresholds.yaml`), so that tuned dimensions agree with `arms.yaml` and `budget.py`:**
```yaml
  trials: {d_le_4: 32, d_5_to_8: 64}          # B1 (d = 5) and N0-N3 get 64
  tuned_dims: {B1: 5, B2: 3, B3: 4, B4: 4, B5: 3, B6: 4, B8: 2, B9: 4, B10: 4, N0: 5, N1: 8, N2: 5, N3: 8}
  reuse: {B7: B8_L30, B8_Linf: B8_L30}         # L swept, not tuned (A6 §1.4); no own trials
  b1_ranges: {d_db: [0.0, 0.03, lin], w_s: [0.01, 0.18, lin], gamma_r: [0.05, 1.0, log], d_c: [0.95, 1.05, lin_abs_centre],
              T_v_s: [inf_or_log, 300.0, 5000.0], d_s_max: 0.18, v_c_abs: [0.95, 1.05]}   # centre absolute, both feeders
```
- **For A8 (matrix):**
  - B1 now has 64 trials.
  - B7 needs no TP runs; its frozen hp = B8 L30's.
  - B1's hp comes from `droop.hp_from_unit(sobol point, v_ref=feeder v_ref)`.
- **Screen counts after the absolute-band fix** (`pilot_code/a6w2/screen_counts.py`, logs `screen_counts_<feeder>.log`):
  - The counts use the frozen vertex sets.
  - The candidates come from a **stand-in** scrambled Sobol sequence (seed 0), because the frozen Sobol seeds need the frozen ROOT.
  - No plant was simulated, and only counts were printed.

| Feeder (v_ref) | First 64: old screen passes | First 64: D-028 screen passes / rejected | First 64: stable at every vertex | Points drawn to 64 admissible |
|---|---|---|---|---|
| case33bw (1.0) | 61 | **58 / 6** | 61 | 70 |
| MV-rural (1.025) | 64 | **64 / 0** | 64 | 64 |

  - These differ from the coordinator's 56 / 60 because the candidate points differ.
  - `admissible_adaptive` now exits early for each c, chunk by chunk. The verdict is unchanged; only the speed is.
- **Ruled by FR (D-028 §4):** (a) the adaptive screen is accepted; (b) dead-band patterns are used in both screens, and `patterns=True` is now the default in `droop.py`; rejected candidates are replaced (A8). Question (c) is open for B-25.
- **For FR (as asked before D-028):**
  - (a) Is the adaptive screen (`admissible_adaptive`) accepted in place of "the same screen", given the counterexample?
  - (b) Should slope patterns be used in both screens (A6-B1-2)?
  - (c) Should the two values outside the standard (A3 §3) be kept?
- No tuned-B1 run or outcome was produced. The only runs were unit tests on synthetic plants and a CPU-only timing of the screen.

## 9. I-090: mult-adds per tick for every arm (prompt `_prompts/2026-12-24_A6_mult_adds.md`)

**Code:** `protocol/budget.py` (`mult_adds`, `mult_adds_of`, `mult_adds_table`; `declared()` now fills `Budget.flops_per_tick` with the estimator part); `runner/loader.py` (`budget_of`, three new `ARM_COLS`). No arm's `step`, the runner or the controller was changed, so trajectories do not change (golden tests pass). Logs: `pilot_code/a6w2/mult_adds_table.log`, `mult_adds_instrumented.log`.

### 9.1 Counting rules [DECLARED]
- **R1:** a multiply or divide, with its addition, counts 1. Additions, subtractions, comparisons, clip, max/min, argmin/argsort, indexing and copies count 0.
- **R2:** (i×k)(k×j) counts ikj; a dot of length k counts k; an outer product counts ij; an element-wise product, a quotient, scalar×array and x² count the size of the result; einsum and tensordot count the product of the index lengths; kron counts its size.
- **R3:** exp, log, log1p, sqrt, sin and cos count 1 per element. **R4:** sum, mean and trace count 0.
- **R5:**
  - Cholesky n³/6; Cholesky solve kn²;
  - LU solve n³/3 + kn²; inverse n³;
  - symmetric eigendecomposition with vectors 4.5n³ (about 9n³ flops, Golub and Van Loan);
  - hermitian pinv: eigh + n³ + 2n² + n (numpy's own steps).
- **Per-chunk work** is averaged over its chunk. Data-dependent branches are **not** counted per tick:
  - the B2 trace guard (≤ n²);
  - B3's excitation draw (≤ 4m + 2);
  - B10's CUSUM reset;
  - D4 diagnostics.
- **Parts:** **est** is the arm's own work, including F_IV and the key pipeline. **common** is the controller work outside the estimator: box and dither (3m), plus the OFO step (m² + 3m). B3's excitation path adds 2m. For B1 the common part is the droop law: 4m, or 5m with a finite T_v.
- **Π_𝓗 is iterative:** it is declared per Wolfe major iteration as |V|m², with |V| = 613 (case33bw) or 874 (MV). It is **not** in `mult_adds`; its cost appears only in measured wall time.

### 9.2 Declared values (both feeders have m = 6; m = 12 is the same formula evaluated, not a feeder)

| Arm | est case33bw | est MV | est m = 12 (case33bw knobs) | common m = 6 | spec §6.2 (Phase 3) |
|---|---|---|---|---|---|
| B_nc | 0 | 0 | 0 | 0 | — |
| B0 | 0 | 0 | 0 | 72 | 0 |
| B1 (S = 19, U = 0) | 0 | 0 | 0 | 24 / 30 | 24 (§4.2 text: ≈ 36) |
| B2 | 744 | 744 | 2,928 | 72 | 590 |
| B3 | 2,260 | 2,260 | 12,868 | 84 | 540 |
| B4 | 3,443 | 3,443 | 16,591 | 72 | 1,270 |
| B5 | 11,556 | 10,373 | 44,222 | 72 | 8,880 |
| B6 (mixture) | 19,877 | 17,706 | 65,629 | 72 | 11,080 |
| B7 / B8 | 1,686 | 1,646 | 9,506 | 72 | 730 |
| B9 | 19,382 | 17,220 | 136,887 | 72 | 29,860 |
| B10 | 7,078 | 6,513 | 28,590 | 72 | 4,240 |
| N0 | 2,271 | 2,271 | 12,630 | 72 | 1,250 |
| N1 | 3,812 | 3,685 | 18,881 | 72 | ≈ 2,100 |
| N2 | 3,135 | 3,135 | 16,086 | 72 | ≈ 1,680 |
| N3 | 4,676 | 4,549 | 22,337 | 72 | 2,530 |
| U1 | 22 | 2 | 22 | 72 | ~0 |
| U2 | 0 (Jacobian is plant work, not counted) | 0 | 0 | 72 | — |

`mult_adds` in arms.csv is est + common. The other columns are `mult_adds_est`, `mult_adds_common` and `proj_mult_adds_per_iter`.

**Why the values differ from the Phase 3 table [ANALYSIS]:** that table predates the code. It assumed packed symmetric updates and a cheaper F_IV. The code is more expensive in four places:
- F_IV costs 1,502 per tick, mainly the pinv refresh;
- B3 does a full W·m² Gram and eigh every tick;
- B6 has 35 per-mode element-wise operations;
- the NL chunk writes cost more.

B9 is lower than Phase 3 because that table used n³/3 for Cholesky. B1 is 24 (T_v = ∞) or 30, not the "≈ 36" in §4.2.

### 9.3 Independent check [MEASURED, synthetic data, unit test]
- **Test:** `tests/test_mult_adds_a6.py` gives every array of the arm, its context and its inputs an ndarray subclass. The subclass counts each ufunc and numpy-function call by the shapes seen at run time.
- **Scope:** 26 cases, all 15 learner arms plus U1:
  - frozen case33bw and MV knobs at m = 6;
  - six arms at m = 12;
  - hp variants (B5 scale_fit off, B6 map output, B7 no scale).
- **Common part:** the OFO step, enter_tick and the droop (both T_v cases) are checked as well.
- **Result: all agree exactly with the array part of the declaration.**
  - The only first-run mismatches were harness errors: inputs were built inside the counted window, and offline_init ran under the patch.
  - The formulas were written from the code before the instrument was run.
- **Limits:**
  - The linear-algebra costs use the same R5 rule in both counts. Only the call shapes and frequencies are checked independently.
  - Scalar-only Python arithmetic (≤ 16 per tick) is hand counted.
  - The synthetic library has 11 entries per configuration. The real MV library has 1 (n_e only affects B7, B8 and U1).

### 9.4 Ranking against measured wall time (A8 timing draw, `a8w2/timing.json`, estimator part, s/day, case33bw)
- **Mult-adds order:** B0 (0) < U1 (22) < B2 (744) < B7/B8 (1,686) < B5 (11,556) < B6 (19,877).
- **Measured estimator time:** B0 0.034 < U1 0.073 < B2 0.077 < B5 0.143 ≈ B7 0.144 < B8 0.152 < B6 0.242. MV gives the same order.
- **Deviation:** B5 has 7× B7's mult-adds but the same time, and B2's 744 is barely slower than U1's 22. At these sizes the per-tick time is dominated by Python and numpy call overhead (tens of calls of a few µs each), not by arithmetic.
- **Projection dominates:** Π_𝓗 takes 0.26–0.88 s/day against 0.07–0.24 s/day for the estimators. So mult-adds understate the real cost of every projected arm, and the order of total wall time is not the order of mult-adds.
- **Recommendation:** report mult-adds and wall time side by side, as P5 already says, and do not read one as a proxy for the other.
- **Not measured:** B3, B4, B9, B10 and N0–N3 have no timing-draw time, because learner runs are not allowed under the hard limit.

## 10. Sustained oscillation: definition and detector (P6, H1(a), KR-5; prompt `_prompts/2026-12-25_oscillation.md`, A5 16-a)

**Code:**
- `src/cvvbench/control/oscillation.py` (new, A6): `OscDetector` (online), `block_flags` and the reference `reference_flags`.
- `tests/test_oscillation_a6.py`: 21 tests.
- Pilot: `pilot_code/a6w2/osc_synthetic.py`, `osc_draw2000.py`, `osc_speed_equiv.py`, plus their `.log` and `.json`. `osc_v2_reference.py` is the per-window version that was reviewed.
- `run_one.py` was not edited. Integration is A8's (n_osc column, checkpoint, tests).

### 10.1 Definition [DECLARED]
**Input:** one value per tick, the dither-free set-point q_c,t = q_t − d_t (for B1, the droop state; for B_nc, 0), plus Q_max,t for the floor. Increments are u_t = q_c,t − q_c,t−1. The window is the last W = 30 increments (the plan's 30 ticks).

**Statistics:**
- E = Σ‖u_k‖².
- R²max is the largest share of E explained by one common sinusoid u_k ≈ a cos ωk + b sin ωk (a, b ∈ ℝᵐ), over 31 frequencies ω evenly spaced in [π/3, π] (periods of 2 to 6 ticks).
- r̂ is the largest root modulus of the pooled AR(2) least-squares fit u_k+1 = c₁u_k + c₂u_k−1 over all DERs. It is the per-tick growth factor of the dominant mode.

**Oscillation tick:** E ≥ W·m·(10⁻⁴ Q̄_t)² **and** r̂ ≥ 0.97 **and** R²max ≥ 0.7.

**Event:** a maximal run of oscillation ticks. Each event covers at least 30 consecutive ticks of q_c.

**Reported values:** n_osc (events) and n_osc_ticks.

**What it does not react to, and why [ANALYSIS]:**
- **Dither:** q_c excludes d, and the dither's effect through v is broadband over the m DERs.
- **Sun and load:** they move with periods of hours, below π/3, and a drift gives a near-constant u.
- **Switch, disconnection or reconnection:** these give a step or a decaying transient, so R² is low or r̂ < 1.
- **Active box:** a pinned q_c gives u ≈ 0, which is under the floor. A moving limit follows Q_max at low frequency.

**What it catches:** a loop gain beyond the limit. An eigenvalue of the increment map leaves the unit disc at an angle in [π/3, π]. The gradient loop crosses at −e^{2iφ}, so |φ| ≤ 60° is covered; a droop with too much gain crosses at −1. The growth is then held at ±b by the box, which gives R² ≈ 1 and r̂ ≈ 1.
- **Not covered:** an instability that crosses at an angle below π/3 (|φ| > 60°, a strongly non-normal X_cᵀX). It is a slow divergence to the box, not an oscillation.

**Decision on point (1), ringing: it is COUNTED.**
- A stable loop with an alternating mode |λ| ≳ 0.8, driven by the dither, swings q_c coherently by a large share of Q_max. Examples from the logs: a = 1.4 (|λ| 0.82), a = 1.5 (0.95), X_c = 12X (0.93).
- From 30 ticks this cannot be told apart from |λ| = 1. No threshold pair separated |λ| = 0.95 from 1.01 (sweep in §10.2).
- So n_osc > 0 means "sustained coherent q oscillation observed: unstable, or ringing within about 20 % of the gain limit". It does **not** mean "the contraction certificate is broken".
- For H1(a) and KR-5 this errs on the conservative side. A1 and FR should word KR-5 that way, or rule otherwise.

**Decision on point (2), guarding r̂:** r̂ is part of the rule and is guarded.
- It is computed only above the energy floor, with numpy warnings off.
- A non-finite or degenerate fit gives r̂ = 0, i.e. no event. The values of 10⁸² and NaN in the v2 logs came from windows under the floor; those windows were never flagged.

**When the thresholds were set:**
- W = 30, R²_MIN = 0.7, R̂_MIN = 0.97 and EPS = 10⁻⁴ were set on the synthetic loops **only**, before any draw-2000 trace was looked at.
- r̂ replaced an energy ratio (v1) after the first synthetic run. v1 flagged stable loops down to |λ| = 0.56 (54 events at a = 1.2).
- A 2-day smoke run on draw 2000 came after the rule was fixed. Nothing was changed after (1).

### 10.2 Evidence (2): synthetic loops (`osc_synthetic.log`)
**Set-up:** linear plant with m = 6 and ‖X‖ = 0.3. It includes:
- sun and load drift;
- 12 switches and 6 disconnections in 7 days;
- moving Q_max;
- the D-018 box and the uniform dither, a_d = 0.1;
- the frozen OFO step (ρ̄ = 0.25), with X_c given and unprojected;
- the B1 droop.

Counts are events / oscillation ticks out of 10,080.

| Case | ρ(M) | \|λ_alt\| | n_osc / ticks |
|---|---|---|---|
| frozen gain ᾱ = 0.15; box active; X_c = 3X; X_c = 5X | ≤ 0.96 | 0 | **0 / 0** |
| ᾱ = 1.2 / 1.4 / 1.5 (stable) | 0.69 / 0.82 / 0.95 | 0.56 / 0.82 / 0.95 | 1/2 · 16/43 · 128/713 |
| ᾱ = 1.55 / 1.6 / 1.8 / 2.5 / 4.0 (unstable; limit between 1.50 and 1.55 with the switched X) | 1.01 – 4.2 | 1.01 – 4.2 | 205/3,767 … 32/8,718 (37 – 86 % of ticks) |
| unprojected X_c = 9X / 10X / 11X / 12X (stable) | 0.95 | 0.45 / 0.61 / 0.77 / 0.93 | 0/0 · 1/2 · 7/22 · 77/398 |
| unprojected X_c = 20X (unstable) | 2.19 | 2.19 | 36 / 8,115 |
| unprojected, non-symmetric 12(X + 0.5‖X‖K) | 0.91 | 0.90 | 57 / 216 |
| droop γ_r = 0.5, d_s = 0.08 | — | — | 0 / 0 |
| droop γ_r = 1 (d_s = 0.08 or 0.01, plant ×1–6) | — | — | 1 – 33 events, 7,107 – 10,050 ticks |

**Threshold sweep:**
- The sweep covers R²_MIN 0.5–0.9 and R̂_MIN 0.9–1.0 (`osc_synthetic.json`, key `sweep`).
- At R̂_MIN = 1.0, unstable loops keep 1,300 – 3,500 ticks, but stable ringing at |λ| = 0.95 still gives 72 events. **No setting removes ringing without also losing much of the unstable signal.**
- At R²_MIN = 0.9 and R̂_MIN = 1.0, ringing at |λ| ≤ 0.82 disappears and |λ| = 0.95 keeps 45 events.

### 10.3 Evidence (1): draw 2000, non-learning arms (`osc_draw2000.log`)
**Runs:**
- Arms: B0, B1 (runner default droop, not tuned), B5, B6, B8 (L = 30), U1 and U2 (MV refresh 15).
- Cells: 33-ii and MV-mix, one seed, 366 days (527,040 ticks each).
- Only q, d and Q_max were read from the trace. No cost, voltage or violation field was read, printed or written.

**Result:**
- **n_osc = 0 and 0 ticks in all 14 runs.**
- The highest R²max of the year was 0.677 (B5, case33bw), so no window reached 0.7 whatever r̂ was.
- **Sensitivity:**
  - at R²_MIN 0.6 and R̂_MIN 0.9: 1 event (B1, MV);
  - at R²_MIN 0.5 and R̂_MIN 0.9: 8 events, 14 ticks in total (B1 ×2 feeders, U1, B5, B8).
- **Code version:** these runs used the per-window v2 code before the r̂ guard. The guard can only remove events, and the block version gives identical flags (§10.4), so I did not re-run them.

### 10.4 Cost and equivalence (`osc_speed_equiv.log`)
**Change:** ticks are buffered and evaluated in blocks of 1,440 (or at `flush()` / `state_dict()`), vectorised.
- E and the five AR(2) sums are sliding-window sums.
- The 2×2 pinv runs batched, only above the floor.
- The 31-frequency fit runs only where the floor and r̂ pass.
- The 30-value window carries over blocks, days and checkpoints.

**Equivalence:** the per-tick flags are **identical** to the reviewed v2 on all 12 synthetic loops checked (all 10,080 ticks each). The tests also check:
- block flags against the reference, on 7 loops;
- checkpoint resume at ticks 5, 31, 1000, 1440, 1471 and 2000, which gives the same count;
- a silent degenerate window.

**Measured, one thread, m = 6, shared host:**

| Input | v2 (µs/tick) | Block version (µs/tick) |
|---|---|---|
| random input | 81 | **2.2** |
| stable loop | 79 | **2.4** |
| unstable loop (fit on most windows) | 79 | **4.2** |

At 2.4 µs per tick, the largest matrix (808,860 days) costs about **0.8 CPU-h** instead of about 26.

## Issues identified
- **A6-T1 (Major, budget, I-059):** offline initialisation in tuning was unbudgeted. Measured (container prior), it adds +8.0 / +9.0 CPU-h; FR confirms the core at about 140 / 149 (D-022 item 6). Conservative margin to 150 is about 1 CPU-h; it must be re-timed on the production host.
- **A6-T2 (Minor):** J_mix needs changes to the 33-i exogenous generation and to the 33-i J_exc/J_ss masks (A8 `schedules.py`/`exo.py`; A5 metrics).
- **A6-T3 (Minor):** new seed-tree keys (Sobol 300 + arm, OE 200 + arm) must be added to `seeds.py` and frozen with it (A8).
- **A6-T4 (Minor, item 11; accepted by D-022 9):** `require_offline` is called by the runner, not inside `step()`. A **runner** test must show that a missing initialisation raises (A8).
- **A6-T6 (Minor, D-022 3):** the REC cell key, its streams and the 36-day recording run are A8's. The test `test_rec_streams_differ_from_tuning_day0` is in place and **skips** until `"REC"` is in `seeds.CELL_ID`.
- **A6-T7 (Minor, I-090, A8 test):** three assertions in A8's `tests/test_e2e_tables.py` encode "mult-adds undeclared; B1/B_nc budget None" (line 156 `pytest.raises(ValueError, match="mult_adds")`, and `test_budget_of_matches_estimator_budget`). They fail now **by design**. The proposed replacement is in `pilot_code/a6w2/I090_proposed_test_e2e_tables.diff`. With that change, the file passed 8/8 on a temporary copy, which was then deleted. A8 or the orchestrator should apply it. I did not edit A8's file.
- **A6-T8 (Note, I-090):** `docs/RUN_TABLES.md` Table 4 (A8) should list the three new arms.csv columns.
- **A6-T9 (Major for the wording, §10.1):** n_osc counts lightly damped ringing (|λ| ≳ 0.8) as well as instability. From 30 ticks the two cannot be separated. KR-5 and H1(a) should read n_osc > 0 as "oscillation observed", not "certificate broken". This needs a decision by A1 and FR.
- **A6-T10 (Note, A8):** to integrate, call `OscDetector.update(q_c, qmax)` once per tick with q_c = q − d, save `state_dict()` in the checkpoint, and read `n_osc` and `n_osc_ticks` at the end of the run. It never feeds back.
- **A6-T5 (Note):** FR's "A6 §4.3" for B3 is §4.4 in the specification. The rule was written there.

## Open questions
- A8: confirm that the MV timings in `budget_v4` used the 97-entry bank (§7, RL-1).
- A8: pass the pooled Γ̂₀ to B5–B8 and U1 (§7, RL-5).
Otherwise none. The two earlier questions were settled by D-022 items 1 and 2.

## What I could not do
- No tuning, recording or calibration was run (hard limit). B3 calibration and Step 0 costs are estimates from A8's per-day costs.
- The offline-initialisation timing used synthetic data at m = 6 for both knob sets. MV-rural's real m was not used.
- The timing was taken on a shared host, so the medians include load noise (the spread is in the logs).
- The family-(i) centroids were not re-read; they are A7's frozen values.

## Sources consulted
D-022 (`phase4/FR_ruling_tuning_schedules.md`); D-020 (`phase4/FR_spec_rulings_D020.md`); `_prompts/2026-12-22_phase4_wave2.md`; A1 v2.3 §A4, §A6.2, §A7, §A8; `src/cvvbench/data/seeds.py`, `schedules.py`; A8 `pilot_code/a8p3_v2/budget_v4.txt`; A6 specification and wave-1 report. No external references were used.
