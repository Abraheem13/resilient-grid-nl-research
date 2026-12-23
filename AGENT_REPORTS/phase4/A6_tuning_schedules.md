# A6 — Tuning episodes, J_mix visits and offline classification (I-057 item 6; D-020 items 6–10)

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture Scientist |
| Date | 2026-12-22 |
| Deliverable | Codeable definition of the TP-1/TP-2 tuning episodes, J_tune, the exclusions and the J_mix visits; exact-accumulator classification (D-020 item 8); measured CPU time of `offline_init` (I-059) |
| Binding inputs | A1 v2.3 §A4.1, §A4.3, §A7 items 4–6, §A8.2; D-018; D-019 items 1, 5, 7; D-020; `src/cvvbench/data/seeds.py`, `schedules.py`; 366-day year (I-053) |
| Status | **PROPOSED for FR ruling (D-020 item 6).** No tuning or evaluation draw was used. The only run was the `offline_init` timing on synthetic data (§3.1), which printed CPU seconds only. |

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
3. events, by `_events` with `allowed_days` = the non-switch days, with the configuration rule replaced as below.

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
  - If every trial is infeasible, the arm is reported as "no feasible configuration" and FR rules. No trials are added.
  - The arm is flagged "not converged" if the best index is ≥ 3T/4 (A6 C4).
- **Comparator per cell (§A10.2 item 5):** the best non-oracle arm of the cell's arm set, ranked by that cell's own family mean on the tuning windows, averaged over the 3 draws. That is m̄_ii for 33-ii, m̄_iii for 33-iii, m̄_i for 33-i, and the equal-weight MV mean for MV-mix.
- **Labels:** B8 is tuned at L = 30 min. B7 (L = 0) and B8 (L = ∞) reuse that configuration, because L is swept, not tuned.

### 1.5 Exclusions [D-020 6(d)]
- **Mixture visits (§2) never occur** in tuning episodes, in OE or in the library.
- **Hold-out configurations never occur.** G2-HO is not a cell, so the complete library is primary.
  - If the frozen-seed G2-HO re-run (§A17) admits it before tuning, its 7 held-out configurations are removed from the `case33bw` tuning event set (21 events per draw, each once) and from that cell's library and OE.
  - The matched-budget knobs then change (N_b 110 → 89), and that needs an FR ruling before tuning.
- **Profile overlap (disclosure):** tuning and evaluation share the single real 2016 profile year. They are disjoint in schedule, OU, noise and dither streams, but not in the underlying load and PV shapes.

### 1.6 Step 0 of TP-1/TP-2 (after the freeze; D-020 item 7)
- **Recording:** one B0 run (dither on, no learning) on draw 1000, seed 0, base topology forced, profile day s₁₀₀₀, 1 day. It yields `Recorded` (κ from F_IV, residuals ν − Θ₀κ, p, v, minute) and Γ̂₀ = S_φz S_zz⁺ at the day's end. One recording per feeder is shared by every offline arm and trial.
- **B3 a_x calibration:** the rule is in A6 §4.4, as amended by D-020 (FR's "§4.3" refers to B3's section, which is §4.4 in the spec). It runs per B3 trial on draw 1000 and reads only RMS(ξ).
- **Offline initialisation:** re-run for every tuning trial with that trial's hyper-parameters and the arm's OE seed. For evaluation it runs once per (arm, feeder) with the frozen hyper-parameters and is stored as checkpointed state.
- **Validity check (D-020 item 11):** the runner calls `est.require_offline(expected)` before tick 0. `offline_sig` is a SHA-256 of the recording, the hyper-parameters and (E_off, N_pass). The runner adds the draw class and writes the hash to the manifest.

## 2. Mixture visits and J_mix (33-i only; A6 §7, A1 §A4.1)
- **Regimes:** the 8 family-(i) k-means centroids (A7 §3.3). Each is a (load, PV) multiplier pair: total load / peak load, and PV / rated.
- **Count and timing:** **52 visits per 33-i draw-year**, one per 7-day block b = 0…51 (days 7b…7b + 6; days 364–365 have none).
- **Draws per block**, all from the 33-i schedule stream `seeds.schedule_rng("case33bw", "33-i", draw)`, which `schedules.py` does not otherwise use, in this order:
  1. day d = 7b + rng.integers(0, 7);
  2. start minute t₀ = rng.integers(540, 781), i.e. 09:00–13:00;
  3. (r₁, r₂) = rng.choice(8, 2, replace=False);
  4. u = rng.uniform(0.25, 0.75).
- **Length and redraw:** each visit lasts 4 h (240 ticks). Steps 1–4 are redrawn if the segment's mean PV multiplier is < 0.05, or if any rescaled tick has a PV multiplier > 1.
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
- **Possible double count or gap, which FR or A8 should check:**
  - My closed-loop TP-1 total at 32 trials for every arm is 10.5. That matches A1 §A6.2's 10.4 "(32 trials)".
  - The 64-trial parity for N0–N3 (D-019 item 5) adds **+3.9 CPU-h**.
  - If FR's 124 / 132 baseline was built on the 32-trial row, the totals are about **144 / 153**, and the conservative branch exceeds 150. D-019's ladder then applies, with no trial cut allowed.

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
- `tests/test_estimators_a6.py`: 15 new tests (D-020 items 8, 9, 11). - **Test results:**
  - The A6, metamorphic and contract test files: **103 passed**.
  - The full fast suite: **199 passed and 2 failed**. The failures were `test_golden[…/U2]`, while `tests/golden/timing_draw2000.json` was being rewritten during the run (another agent, apparently I-058).
  - Re-run alone, `tests/test_golden.py` gives 10 passed. U2 does not use any file I changed.
- **Runner side (A8):**
  - Call `require_offline` before tick 0.
  - Apply ξ from `B3.excitation()` as q = q_c + ξ, in place of the dither, and re-apply `B3.scale_to_box(ξ, a_d·Q_max(t))` at the application tick.
  - Use the (1 − a_d) box for B3.

## Issues identified
- **A6-T1 (Major, budget, I-059):** offline initialisation in tuning was unbudgeted. Measured, it adds +8.0 / +9.0 CPU-h. Depending on whether the 64-trial parity is already in FR's baseline, the core lands at about 140 / 149 or 144 / 153 (§3.2).
- **A6-T2 (Minor):** J_mix needs changes to the 33-i exogenous generation and to the 33-i J_exc/J_ss masks (A8 `schedules.py`/`exo.py`; A5 metrics).
- **A6-T3 (Minor):** new seed-tree keys (Sobol 300 + arm, OE 200 + arm) must be added to `seeds.py` and frozen with it (A8).
- **A6-T4 (Minor, item 11):** `require_offline` is **not** called inside `step()`, because the orchestrator's `tests/test_metamorphic_nl.py` steps offline arms without `offline_init`. The arm-level guard is the runner's call. If FR wants `step()` itself to raise, that test needs an `offline_init` call (orchestrator's file).
- **A6-T5 (Note):** FR's "A6 §4.3" for B3 is §4.4 in the specification. The rule was written there.

## Open questions
1. FR: should J_tune use equal-family weighting (§1.4), or window-count weighting?
2. FR: is the mixture design (52 visits, 4 h, 09:00–13:00) and the J_exc mask (§2) acceptable?

## What I could not do
- No tuning, recording or calibration was run (hard limit). B3 calibration and Step 0 costs are estimates from A8's per-day costs.
- The offline-initialisation timing used synthetic data at m = 6 for both knob sets. MV-rural's real m was not used.
- The timing was taken on a shared host, so the medians include load noise (the spread is in the logs).
- The family-(i) centroids were not re-read; they are A7's frozen values.

## Sources consulted
D-020 (`phase4/FR_spec_rulings_D020.md`); `_prompts/2026-12-22_phase4_wave2.md`; A1 v2.3 §A4, §A6.2, §A7, §A8; `src/cvvbench/data/seeds.py`, `schedules.py`; A8 `pilot_code/a8p3_v2/budget_v4.txt`; A6 specification and wave-1 report. No external references were used.
