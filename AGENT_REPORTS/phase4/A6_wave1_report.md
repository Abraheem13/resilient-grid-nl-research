# A6 — Phase 4 wave 1: estimators

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture Scientist |
| Date | 2026-12-22 |
| Task | `AGENT_REPORTS/_prompts/2026-12-22_phase4_wave1.md`, section "A6"; `docs/PHASE4_BRIEF.md` |
| Binding | D-019 (FR Gate 3), D-018 (clipping), A6_method_specification §2–§7, A1 v2.3 Gate 3 edits (C2 libraries, tuning parity) |
| Status | **COMPLETE for wave 1.** B2–B10, N0–N3 and U1 are implemented on A8's `estimators/base.py` (not edited), together with `protocol/budget.py` and `configs/methods/arms.yaml`. 78 A6 and contract tests pass. Three interface requests to A8 (IR-1…IR-3) and 25 readings (R-n) are listed below. |
| Hard limit (D-019 item 7) | Learning arms (N0–N3, B9, B10) were run **only inside unit tests, on synthetic linear data** built in the test file from `numpy.random` (no feeder, schedule draw or tuning draw). No closed-loop run, tuning, or cost/violation/comparison quantity was computed or printed. No such number appeared by accident. |

## 1. Files (all new, owned by A6)

| File | Content |
|---|---|
| `src/cvvbench/estimators/common.py` | F_IV front-end (§3.1); proximal step (§3.2); joint implicit update (§3.3); `Library` (declared bank: θ_j = [X_j, R_j], cfg ids, entry features, true multipliers, base cfg); key pipeline (§3.4); OE generator and `oe_passes` (§3.5); k-means; RNG state save/restore |
| `src/cvvbench/estimators/arm.py` | `A6Arm(Estimator)`: front-end, e_κ normaliser (§3.6), `learned_keys` (MB-1 writes), counted S, `offline_init` hook |
| `src/cvvbench/estimators/baselines.py` | B2 IV-RLS; B3 Amuda-style RLS with built-in excitation; B4 two-rate RLS; B5 Xu-style identifier; B6 IMM; B7/B8 labelled bank; U1 oracle-regime bank |
| `src/cvvbench/estimators/gp.py` | B9 sparse GP (SoR, shared precision, chunked, forgetting) |
| `src/cvvbench/estimators/meta.py` | B10 meta-features + RLS last layer + CUSUM reset; truncated-BPTT meta-training with a hand-derived adjoint |
| `src/cvvbench/estimators/nl.py` | N0–N3 (one class with M1/M2 switches; level 1 proximal, level-2 joint implicit fit/meta write, scheduled reset, level-3 offline) |
| `src/cvvbench/estimators/keyed.py` | OE chunk features and the standardiser for the keyed arms |
| `src/cvvbench/estimators/registry.py` | `ARMS` (16 IDs incl. A8's B0, U2) and `LEARNING_ARMS` |
| `src/cvvbench/protocol/budget.py` | analytic S/U/O per arm as implemented; frozen knobs per feeder; trial rule; ±5 % table vs N3 |
| `src/cvvbench/protocol/__init__.py` | one-line docstring (created because the package did not exist; A5 owns the rest of `protocol/`) |
| `configs/methods/arms.yaml`, `configs/methods/_generate.py` | ranges, trials, knobs, fixed values, Sobol mapping rules; generated from the code and checked equal by a test |
| `tests/test_estimators_a6.py` | 73 tests (below) |

## 2. Tests (actual output)

Environment: A8's venv (`/tmp/claude-0/s/127954732872/scratchpad/a8p4/venv`, Python 3.13, pins per `uv.lock`), 1 BLAS thread, `nice 10`.

`pytest tests/test_estimators_a6.py tests/test_estimator_contract.py -q` → **78 passed in 1.98 s**. The full fast suite, A8's tests included (`pytest tests -m "not slow"`), gave **132 passed, 1 deselected in 124 s** before the last OE-pass change; the re-run on the final code is in §7 (133 passed).

| Test | Independent reference | Result |
|---|---|---|
| `test_fiv_matches_batch_2sls` | batch weighted S_φz S_zz⁺; causal κ = Γ_{t−1} z | pass (rtol 1e-9) |
| `test_prox_step_is_argmin` | normal equations of the proximal problem | pass (1e-12) |
| `test_joint_implicit_vs_stacked_solve` | least squares over all stacked blocks | pass (1e-10) |
| `test_b2_equals_weighted_batch_iv[λ=1, 0.99]` | (λᵀΘ₀/p₀ + Σλ^{T−t} y zᵀ)(λᵀI/p₀ + Σλ^{T−t} φ zᵀ)⁻¹ | pass (rtol 1e-8) |
| `test_b3_rls_and_excitation_hand_case` | weighted batch LS on (y, φ); hand case Δq ∥ e₀ ⇒ ξ ⟂ e₀, ‖ξ‖ = a_x Q̄ | pass |
| `test_b4_filters_are_weighted_ls_and_mix_gradient` | weighted batch LS per filter; central FD of ½‖e_c‖² in a | pass |
| `test_b5_selects_true_entry_and_scale_and_scores_are_residual_energy` | ν = c θ_j κ exactly; direct windowed Σ‖ν − ĉθ_iκ‖² | pass |
| `test_b6_single_mode_kf_equals_batch_posterior` | batch Bayesian posterior of the scalar gain with the recorded R_t | pass (rtol 1e-10) |
| `test_b6_mode_probability_concentrates_on_generating_mode` | generating mode known | pass (μ > 0.9) |
| `test_b7_uses_delivered_label_and_u1_uses_true_regime` | hand case | pass |
| `test_b9_chunked_shared_precision_equals_dense_posterior` | dense covariance-form posterior per output row, prior K_uu ⊗ I | pass (rtol 1e-6) |
| `test_b10_window_gradient_matches_finite_differences` | central FD, 25 random coordinates of B | pass (rtol 1e-5) |
| `test_nl_level1_is_proximal_argmin` | normal equations | pass (1e-12) |
| `test_nl_fit_write_is_joint_argmin[N0, N1]` | brute-force least squares over the written slots | pass (1e-10) |
| `test_nl_meta_gradient_and_meta_write[N2, N3]` | (1) E vs central FD of L_meta, re-simulated in the test; (2) brute-force argmin of L_meta + proximal term; reset checked | pass |
| `test_checkpoint_round_trip_bit_identical[14 arms]` | `np.array_equal` after `state_dict` → fresh instance (other seed) → `load_state_dict` | pass |
| `test_label_free_arms_never_touch_privileged_fields[11 arms]` | every field `Hidden` (raises on any use); bit-identical to a run given labels/truth under `Access.NONE` | pass |
| `test_labelled_banks_see_only_the_label[B7, B8]` | access flags | pass |
| `test_declared_floats_equal_counted[14 arms]` and `…_at_frozen_case33bw_knobs` | counted = state_dict floats + library floats + runner buffers, at small and at frozen sizes (m = 6, N_b = 110, K = 90, k_w = 48, K_GP = 9, C_GP = 20, d_a = 11) | pass |
| `test_declared_writes_equal_counted[10 arms]` | number of learned-parameter elements that change over one simulated hour | pass |
| `test_trial_rule_and_tuned_dims`, `test_methods_config_equals_code`, `test_oe_passes_repeat_the_same_days…` | D-019 item 5; YAML vs code; OE construction | pass |

The write-count test does not cover B5 and B7/B8: their 2 writes per tick (index and scale) do not change on every tick. For B9 the test uses ℓ_h = 10 and σ_e² = 10⁻⁶. With the default values, a kernel weight of about 3·10⁻⁶ produced a precision increment that float64 absorbed, so the entry did not change although it was written.

## 3. Budget as implemented (`python -m cvvbench.protocol.budget`)

| Arm | `case33bw` S | S/S_N3 | U/h | MV-rural ×2 S | S/S_N3 | Trials |
|---|---|---|---|---|---|---|
| B2 | 242 | 0.028 | 12,960 | 242 | 0.030 | 32 |
| B3 (W_pe = 15) | 274 | 0.032 | 9,000 | 274 | 0.035 | 32 |
| B4 | 694 | 0.081 | 18,636 | 694 | 0.087 | 32 |
| B5 | 8,534 | 0.994 | 696 | 7,572 | 0.954 | 32 |
| B6 | 8,642 | 1.007 | 20,436 | 7,667 | 0.966 | 32 |
| B7 / B8 (L = 30) | 8,537 / 8,567 | 0.994 / 0.998 | 696 | 7,575 / 7,605 | 0.954 / 0.958 | 32 |
| B9 | 8,314 | 0.968 | 20,178 | 8,314 | 1.047 | 32 |
| B10 | 8,856 | 1.032 | 5,196 | 8,124 | 1.024 | 32 |
| N0 / N2 | 686 / 830 | 0.080 / 0.097 | 5,184 | 686 / 830 | 0.086 / 0.105 | 64 |
| N1 | 8,441 | 0.983 | 20,256 | 7,793 | 0.982 | 64 |
| **N3** | **8,585** | 1 | **20,256** | **7,937** | 1 | 64 |

**Differences from the Phase 3 table (A6 §6.2), each ≤ 1 % except B3:**
- +1 float in most arms for e_κ, and +1 to +3 for scalars the table did not list (B2 trace bound; B4 p̂ and start flag; B5 selected scale).
- **B3: 274 against 180 (R-9).** The exact W_pe-tick Gram window needs a W_pe·m ring buffer. The table had "excitation state 6".
- **N2/N3 U: −288 writes per hour.** The reset F ← 0 is not a separate write on a tick where F is also updated.
- B9 U is unchanged (Λ and μ written per chunk; η is the information accumulator).

**Every ±5 % flag of the frozen §6.2 and Gate 3 C2 tables is unchanged.** The knobs were therefore not re-derived. (MV-rural B4 is U:H, as before.)

## 4. Interface requests to A8 (owner of `base.py` and the runner; not edited)

- **IR-1, B3 excitation.** B3 adds ξ_t inside the OFO step, with no dither. `B3.excitation()` returns ξ_t and `B3.replaces_dither = True`. The runner must add ξ to the next OFO update and set d = 0 for B3.
- **IR-2, offline initialisation.** Arms with O = N_b (B4, B9, B10, N0–N3) need `est.offline_init(rec, rng, E_off=200, N_pass=3)` before tick 0. Here `rec` is a `common.Recorded` built from one nominal-loop (B0) AC day on a tuning seed: κ from F_IV, residuals ν − Θ₀κ, p, v, minute. `hp['gamma0']` is the initial Γ̂ from the same day; the default is I_n. This recording uses a tuning seed, so whether it may be produced before the freeze needs a ruling (Open question 1).
- **IR-3, library format.** `Context.bank` must be `common.Library`. Bank scoring uses θ_jκ with κ ∈ ℝ^{2m}, so it needs **R_j as well as X_j**: entries are m × 2m. The library also carries the cfg id per entry, the observable features (mean p/S, mean v − 1) per entry for B7/B8, the true (load, PV) multipliers for U1, and the base cfg id. B8's label queue (L ticks) and the differencing buffers (4m) are held by the runner and counted in S.

## 5. Readings where the specification was ambiguous (code follows the reading; FR/A1 may overrule)

| # | Item | Reading taken |
|---|---|---|
| R-1 | 24 "buffers" in F_IV state | Held by the runner, which delivers y, φ, z in `Obs`; still counted in S (4m) |
| R-3, R-4 | Generator state, output cache | Not counted in S |
| R-6 | "p̄ / rated" in the key | p/S_i. Immaterial, because the feature is standardised |
| R-7 | p₀ = p̃₀/ē_z (and /ē_κ) at time 0 | ‖z‖² (B2), ‖φ‖² (B3) or ē_κ (B4, B10) at the first data tick |
| R-8 | B2 trace guard "p_max" | tr(P) ≤ (p_max/p₀)·tr(P₀) |
| R-9 | B3 windowed Gram ("excitation state 6") | Exact window by ring buffer (S = 274) |
| R-10 | B3 a_x "calibrated on tuning draws" | hp `a_x`, default a_d. **Calibration is a tuning-draw run and must wait for the freeze** |
| R-11 | B4 p̂ time constant | 60 min |
| R-12, R-13 | IMM initial state; σ_e² definition | μ uniform, c = 1, P₀ = 10⁻²; σ_e² starts at 2σ_n² and is the 60-min EW of ‖r‖²/m of the mode with the largest mixed probability |
| R-14, R-15 | B7 operating-point features; scale RLS | 15-min EW means, standardised by library SD; h = θ_e κ, Pc₀ = 10⁻² |
| R-16 | B8 "+120 label queue" | Runner-held, counted as L ticks |
| R-17 | "N_pass = 3 passes" over OE | The **same** E_off days in every pass (`oe_passes`) |
| R-18 | B9 prior precision written as K_uu ⊗ I_n | **K_uu⁻¹ ⊗ I_n**: the regressor is ψ = K_uu⁻¹k_u, so the weights are inducing values with covariance K_uu. The dense-posterior test uses this prior |
| R-19, R-20 | B9 σ_f² scale; T_h | relative to ‖Θ₀‖₂²; T_h = 60 min (not tuned for B9) |
| R-21 | B9 pre-load "N_pass = 3" | Kept literal. **This triples the offline evidence of an exact posterior** (Open question 2) |
| R-22 | B10 "principal components" | Uncentred SVD of {θ_j − Θ₀}, as P_h |
| R-23, R-24 | B10 CUSUM during meta-training; key period | Off; key refreshed every 15 ticks. Online CUSUM: σ̂² is the 60-min EW of ‖r‖²/m (start 2σ_n²); a reset skips that tick's RLS update |
| R-25 | "{0} ∪ [a, b] log" (η_c), "{∞} ∪ [2, 50]" (h_cs) in one Sobol dimension | u < 1/4 → 0 or ∞, else log-uniform |
| — | NL level-3 ē_κ | The offline value is kept as the online initial value |
| — | NL "U_k ← β₂U_k" | Retention on written slots only (§5.6 pseudocode) |

## 6. Issues identified
- **A6-P4-1 (Major, planning):** B3's a_x calibration (R-10) and the OE recording (IR-2) both need a tuning seed. Under D-019 item 7 they can happen only after the freeze. They belong at the start of TP-1/TP-2, and A8's run plan must include them.
- **A6-P4-2 (Minor, spec):** the B9 prior-precision text is inconsistent with its regressor (R-18). Wording fix in A6 §4.9: "Λ₀ = K_uu⁻¹ ⊗ I_n".
- **A6-P4-3 (Minor, spec):** the B3 state count was wrong (180 → 274, R-9). Flags are unchanged.
- **A6-P4-4 (Minor):** N2/N3 U is 288 per hour lower than §6.2. Flags are unchanged.
- **A6-P4-5 (Interface):** IR-1…IR-3 to A8.

## Open questions
1. FR/A8: may the single B0 nominal-loop recording on a tuning seed (OE input, Γ̂₀) be made before the freeze? It is not a learning arm and outputs no metric.
2. FR/A6 spec: should B9's exact Bayesian pre-load use N_pass = 1 rather than the literal 3 (R-21)?
3. A8: a timing hook for `offline_init` (200 days × 3 passes × 1,440 ticks per arm per feeder) belongs in the 7-day checkpoint. I did not time it, because timing it would need OE input from a feeder.

## What I could not do
- No arm was run on feeder data or timed (hard limit). CPS and offline cost are unmeasured.
- B3 a_x was not calibrated (R-10).
- `ruff` / type checks were not run (not in the dev group).

## Sources consulted
- `docs/PHASE4_BRIEF.md`; prompt `2026-12-22_phase4_wave1.md`;
- `phase3/gate3/FR_gate3_decision.md`, `FR_ruling_clipping.md`;
- `A1_preregistration_v2.md` v2.3 header;
- `A6_method_specification.md` §2–§7;
- `src/cvvbench/estimators/base.py`, `reference_arms.py`, `tests/test_estimator_contract.py`, `AGENT_REPORTS/phase4/A8_wave1_report.md` §3–§4;
- my Phase 3 `budget.py`.

## 7. Full-suite re-run after the OE-pass change
`pytest tests -m "not slow"` (A6 + A8 tests, final code): **133 passed, 1 deselected in 132 s**.
