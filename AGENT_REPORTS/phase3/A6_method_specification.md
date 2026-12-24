# A6 — Method specification (P3-T04; FR1-4, FR1-7)

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture Scientist |
| Date | 2026-12-18 |
| Task | Phase 3 wave 2, section "A6 — Method specification" (`AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md`) |
| Status | **COMPLETE, with marked placeholders.** Every Tier-1 estimator, the NL-derived design point and its 4 ablation arms are specified as pseudocode with equations, state, per-tick cost, data, hyper-parameters and tuning ranges. Matched-budget numbers are computed for `case33bw`. A5's G2/CERT report did not exist when I finished, so ρ̄, the OFO step size α, Δ_K2 and the absolute floor are **[PENDING-A5]**. No number from A5 is used. |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a6p3/` (scratchpad only; no repo code) |

**Tags.** [DERIVED]: derived here from a stated objective, with a numerical check in §8. [MEASURED]: produced by my scripts in this session. [DECLARED]: a design choice, to be frozen in the pre-registration. [PROPOSED]: needs ratification by A1/A5/A7/FR. [ANALYSIS]: my reasoning. [FACT]: from a named report or a verified source.

**Notation** follows A9 §7 (FR1-11): update period τ_ℓ, chunk length C_ℓ (ticks), step size η_ℓ, retention factor β_ℓ, "learning level ℓ", N_b (bank size), a_d (dither amplitude), k_q (droop slope), ρ̄ = ρ/‖X₀‖₂², OFO step size α (A1 §A5; written ε in A5 Phase 1). Every distance and error is ‖·‖₂/‖X₀‖₂ (spectral, AC nominal).

---

## 0. Bottom line

1. **One shared interface for every arm except the droop arm** (§2): measured data → a shared instrument-variable front-end F_IV → the estimator gives X̂ᴸ_t → an exact projection onto the certified hull 𝓗 (Wolfe's algorithm) → a projected OFO step. Every arm sees the same data stream under common random numbers.
2. **Front-end F_IV** [DERIVED, MEASURED]: key κ_t = Γ̂_t z_t, a two-stage-least-squares (2SLS) projection of the regressor onto the dither/PV instrument, with target ν_t = ΔV_t. This gives every LMS-, RLS-, bank- and memory-type learner a symmetric, closed-loop-consistent regression.
   - On the AC loop (`case33bw`, 5 seeds, 2-h windows) its error is within 3 % of A7's batch IV: 0.511 vs 0.497.
   - A simpler "current-dither key" is 16–19 % worse (0.577 vs 0.490), so it was rejected (§8, S8).
3. **14 Tier-1 arms are specified** (FR1-7; A1 IDs B0–B10, U1, U2) in §4. Four are explicitly *our* abstract-level reconstructions, labelled "-style", because their full texts were not read (D-006): Amuda-style, Xu-style, and the two meta/GP twins as instantiated here.
4. **NL design point (N3 = M0+M1+M2)**, derived from first principles (§5). No equation is taken from the reference paper (I-004). It has three learning levels:
   - **Level 1 (fast):** C₁ = 1 tick (τ₁ = 1 min); a proximal ("implicit") delta-rule step with retention.
   - **Level 2 (slow, keyed memory, M1):** C₂ ∈ {10, 15, 20} ticks; K slots, read through normalised RBF weights on an 8-dimensional label-free key.
   - **Level 3 (offline):** initialises slots and keys from simulated episodes over the declared AC bank.
   - **M2** changes level 2 in two ways. Its objective becomes the fast level's online loss *after a reset*, a quadratic in the initial state whose exact gradient is accumulated forward in O(n²) per tick. And the fast level is reset at every level-2 chunk boundary (a scheduled reset).
   - **Composition:** cascade (A5 Gate-1 §3.4 (ii)), which is provably ISS. The **joint implicit update** (I-021) is used wherever blocks share a residual: across the k_w memory slots written together (always), and across learning levels in the supplementary shared-residual variant (A5 (i)).
   - **Checks:** the closed forms match brute-force solutions to ≤ 3·10⁻¹⁴. The meta-gradient matches finite differences to 3·10⁻⁹. A5's I-021 counterexample is reproduced: spectral radius 1.92 explicit vs 0.90 joint implicit (§8).
5. **Ablation (FR X9):** 4 arms, N0 = M0, N1 = M0+M1, N2 = M0+M2, N3 = M0+M1+M2. Knobs, supplementary only: triggered reset, shared-residual composition, fixed keys.
6. **Matched budget, `case33bw`, N_b = 110 declared AC configurations** (families (i)–(iii); §6):
   - **NL-DP:** K = 90 slots, k_w = 48 slots written per 15-min chunk, giving **8,584 floats and 20,544 learned-parameter writes per hour**.
   - **Within ±5 % on state:** IMM, Xu-style, labelled banks, sparse GP (K = 9), meta twin (d_a = 11) and N1.
   - **Within ±5 % on writes:** IMM, GP and N1. The bank-family identifiers and the meta twin are structurally lighter on writes (flag L).
   - **Classical adaptive methods** (IV-RLS, Amuda-style, MFF-RLS) are 2–8 % of NL-DP's state (flag L). They are matched to their twin arms instead: MFF-RLS vs N0 is +1.0 % on state.
   - **Offline configurations:** an *identical* set for all memory-bearing arms.
   - **Tuning:** 32 scrambled-Sobol trials per arm, on tuning draws disjoint from the evaluation draws.
7. **New issues for other agents** (§9):
   - **(a) The AC-truth X(t) lies slightly *outside* 𝓗** [MEASURED]: max 0.57 %, median 0.11 % of ‖X₀‖₂, on 2 days of base-topology operation with only 3–11 operating-point vertices per topology. Prop. CERT must carry a robustness margin or a denser vertex set (A5).
   - **(b) The FR1-7 list plus 4 NL arms is 17 arms per cell, against X7's "≤ 12"** (A8/A1).
   - **(c) The X₀ ambiguity (A9 N-1):** I specify the AC nominal for B0 (FR to ratify).
   - **(d) A1's draft rule "exclude any arm outside ±5 % from the K2 comparator set"** would exclude the Xu-style library and the labelled bank, the realistic rivals. I propose flags instead (§6.3).

---

## 1. Inputs

**Documents read:**
- `docs/PHASE0_BRIEF.md`, `PHASE1_BRIEF.md`, `PHASE3_BRIEF.md`.
- FR Gate 1: §1.3, §2.3, §3.2 X1–X9, FR1-4…FR1-11, KR-1…KR-6, §6.
- FR Gate 2 conditions.
- A7 `A7_G1_regime_gate.md`, in full.
- A3 `A3_bibliography_and_protocol.md`, §3.3 and §3.5.
- A5 Phase 1, §1 and §4.3–4.5; A5 Gate-1 review, §3.4.
- A4 Gate-1 hypotheses, §1 and §4.
- My Gate-1 review, §2–§3 (E1–E4).
- ISSUE_TRACKER I-004, I-020, I-021, I-030–I-033.

**Read while finishing, not edited:**
- A1 `A1_preregistration_draft.md`: §A2–§A9.
- A9 `A9_figures_tables_plan.md`: §3.3 and §7 (notation).

**Pending:** `A5_G2_value_gate_and_CERT.md` did not exist when I finished, so its values are placeholders.

**Data and code reused:** A7's scratch library `a7p3/g1lib.py` (validated AC fixed-point solver; `case33bw` with the declared PV) and its pickles of AC sensitivities (`fam12_case33bw.pkl`, `fam3_case33bw.pkl`), read only.

**Software:** venv `a7/venv_grid`: Python 3.13, numpy 2.4.6, pandapower 3.5.6, cvxpy 1.9.4 (CLARABEL). One BLAS thread.

---

## 2. Shared interface (identical for every OFO arm)

### 2.1 Signals (per 1-min tick t; m = 6 DER buses on `case33bw`; n = 2m = 12)

| Symbol | Meaning | Source |
|---|---|---|
| V_t ∈ ℝ^m | measured voltage magnitudes at the DER buses (AC truth + noise σ_n) | local measurement |
| q_c,t | controller set-point (OFO output) | controller state |
| d_t | dither, i.i.d. U(−a_d Q_max, a_d Q_max) per inverter, from the CRN dither stream | declared (A1 §A4.3) |
| q_t = clip(q_c,t + d_t, ±Q_max); d̃_t = q_t − q_c,t | applied reactive power; applied dither after clipping | local |
| p_t ∈ ℝ^m | PV active injection at the DER buses | local measurement |
| y_t = V_t − V_{t−1}; φ_t = [q_t − q_{t−1}; p_t − p_{t−1}]; z_t = [d̃_t − d̃_{t−1}; p_t − p_{t−1}] | differenced regression (A7 §3.5) | derived |
| θ = [X, R] ∈ ℝ^{m×n} | the linear model y ≈ θφ, where X = ∂|V|/∂Q and R = ∂|V|/∂P at the DER buses | estimand |
| Θ₀ = [X₀, R₀] | AC nominal: base topology, annual-mean snapshot (polar Jacobian) | offline, O = 1 |

**Ruling on A9 N-1 [PROPOSED; FR to ratify]:**
- X₀ always means the **AC** nominal: the norm reference, the B0 model, and a vertex of 𝓗.
- LinDistFlow (X_LDF) is not used by any Tier-1 arm. If FR wants a LinDistFlow-nominal arm, it becomes a supplementary arm "B0-LDF".
- Reason: X_LDF is not a vertex of 𝓗. Using it would mix model error with projection effects, and the PHASE3_BRIEF line "LinDistFlow only as the nominal model X₀ source" then conflicts with FR X2.

### 2.2 Per-tick loop (pseudocode; the same for every arm except B1 droop)

```
for t = 1 … T:
    measure V_t, p_t                              # plant solved on AC truth with q_t applied
    (y_t, φ_t, z_t) ← differences                 # §2.1
    (κ_t, ν_t) ← FIV.step(φ_t, z_t, y_t)           # shared front-end, §3.1
    X̂ᴸ_t ← E.step(κ_t, ν_t, y_t, φ_t, z_t, features_t)   # the arm's estimator (§4, §5); m×m block of θ̂
    X̃_t ← Π_𝓗(X̂ᴸ_t)                               # §2.3; identity if X̂ᴸ_t ∈ 𝓗
    q_c,t+1 ← Π_Q[ q_c,t − α ( X̃_tᵀ (V_t − V_ref) + ρ q_c,t ) ]    # fixed, learner-independent OFO
    q_{t+1} ← clip(q_c,t+1 + d_{t+1}, ±Q_max)     # same dither realisation in every OFO arm (A1 §A8.3)
```

- **Timing:** one-tick delay, as in A7's loop.
- **Constants:** V_ref = 1 p.u.; Π_Q is the box |q_i| ≤ Q_max,i (Q_max = 0.44 S, A7 §3.1); ρ = ρ̄‖X₀‖₂² and α are **[PENDING-A5]**.
- **B3 (Amuda-style)** replaces the additive dither with its built-in excitation at matched RMS (§4.4).
- **B1 droop** has no OFO and no dither.
- **CRN:** one seed fixes the load/PV variability, σ_n noise, dither and event process for all arms (A1 §A8.2).

### 2.3 Projection onto the certified hull 𝓗 [DERIVED algorithm choice, MEASURED cost]

- **The set:** 𝓗 = conv{X_v : v ∈ 𝒱}, where 𝒱 is the declared vertex set. On `case33bw` that is 10 family-(i) snapshots, X₀, 5 × 3 family-(ii) vertices and 28 × 3 family-(iii) vertices, so **|𝒱| = 110**.
- **The map:** Π_𝓗(X̂) = argmin_{X∈𝓗} ‖X − X̂‖_F, a nearest-point problem in a polytope.
- **Algorithm: Wolfe's min-norm-point method** (Wolfe 1976). It is exact and finite. It is warm-started with the previous active set, which holds ≤ 37 vertices by Carathéodory.
- **Accuracy and cost** [MEASURED, `wolfe_check.log`]:
  - agrees with CLARABEL to 1.1·10⁻⁴ (relative spectral; limited by CLARABEL's tolerance);
  - **0.19 ms median** per call when warm-started (p95 0.64 ms), 1.0 ms cold, in pure numpy;
  - for comparison, FISTA on the simplex weights took 28–70 ms per call (`proj_check.log`), so it is rejected.
- **Why the Frobenius norm:** the certificate needs only X̃ ∈ 𝓗. The Frobenius projection is computable and non-expansive. Distances are still *reported* in the spectral norm (FR X2).
- **Where the hull is replaced:** where a single spectral ball applies (Chebyshev radius < r̄*; not on `case33bw` families (ii)/(iii), A7 §4.3), Π is the radial retraction X_c + (X̂ − X_c)·min(1, r/‖X̂ − X_c‖₂).
- **Budget accounting:** 𝓗 is architectural. It is identical for all arms and not counted as an arm's offline configurations (agreed with A1 §A7.3).

**Finding [MEASURED, `proj_check.log`].** The AC-truth sensitivity X(t) is outside 𝓗 at every sample:
- base topology, 2 days late May, q = 0, 192 samples;
- distance max **0.0057**, median **0.0011** of ‖X₀‖₂.

The vertices sample only 3 operating points per topology (11 on the base topology), and X depends nonlinearly on the operating point. Prop. CERT's premise "true X ∈ 𝓗" therefore holds only up to a margin δ_out. → Issue A6-1 for A5 (§9).

---

## 3. Shared building blocks

### 3.1 Front-end F_IV (2SLS key) [DERIVED; MEASURED in S8]

**Why it is needed.**
- Closed-loop regressors are correlated with noise (I-020; Forssell–Ljung). Plain LS on (y, φ) identifies the controller.
- IV fixes this but gives a non-symmetric update zφᵀ. That breaks the proximal (implicit) updates and the likelihoods used by banks.
- In the exactly identified case, 2SLS with the instrument z equals IV. So we use the projected regressor as the key.

**Equations.**
- Γ̂_t = S_φz,t S_zz,t^†
- S_zz,t = λ_Γ S_zz,t−1 + z_t z_tᵀ, and S_φz,t = λ_Γ S_φz,t−1 + φ_t z_tᵀ, with λ_Γ = 1 − 1/1440.
- κ_t = Γ̂_{t−1} z_t ∈ ℝ^n (causal); ν_t = y_t.
- Γ̂ is refreshed every 15 ticks. The pseudo-inverse uses relative tolerance 10⁻¹⁰, because Δp ≡ 0 at night.
- Γ̂ is initialised from the 36-day nominal-loop recording of `A6_tuning_schedules.md` §1.6, with Γ̂₀ = S_φz S_zz⁺ pooled over the 36 days (O = 1, base topology) [D-022 item 3].

**State and cost:** 390 floats (Γ̂ 144, S_zz 78, S_φz 144, buffers 24); ≈ 640 mult-adds per tick.

**Rationale [ANALYSIS]:**
- E[(φ − Γz) zᵀ] = 0 by construction, and z is independent of the measurement noise in y.
- So the residual ν − θ_j κ is minimised in expectation at the true θ. That is what bank likelihoods and memory writes need.
- Scoring banks with the raw regressor φ would bias mode selection toward the controller inverse (the −1/k effect, H7). It is **not allowed**.

**Exceptions:** B2 (IV-RLS) uses (y, φ, z) directly, as in A7's G1 estimator. B3 uses (y, φ) by design.

### 3.2 Proximal ("implicit") step for one block [DERIVED, S1]

Problem: θ⁺ = argmin_θ ½‖θκ − ν‖² + (1/2η)‖θ − θ̄‖_F², with θ̄ = βθ + (1 − β)π (retention β toward a prior π).

Solution:

  **θ⁺ = θ̄ − η′(θ̄κ − ν)κᵀ,  η′ = η/(1 + η‖κ‖²).**

- **Stability:** the homogeneous factor is β(I − η′κκᵀ), with eigenvalues in [β/(1 + η‖κ‖²), β]. It is a contraction for **every** η > 0, so no step-size guard is needed (A5 Phase 1 §4.5).
- **Cost:** 3mn + n ≈ 230 mult-adds.

### 3.3 Joint implicit update over blocks that share a residual (I-021) [DERIVED, S2/S2b]

**Setting:**
- Active blocks Ψ_ℓ, ℓ ∈ A_t, enter the prediction linearly: θ_sum = θ_fix + Σ_{ℓ∈A} ω_ℓ Ψ_ℓ. Here ω_ℓ = 1 for a plain learning level, and ω_k = w_k for memory slot k.
- Data statistics over the block's window: S = Σ_s κ_s κ_sᵀ, C = Σ_s ν_s κ_sᵀ.
- Problem: min Σ_s ½‖θ_sum κ_s − ν_s‖² + Σ_ℓ (1/2η_ℓ)‖Ψ_ℓ − Ψ̄_ℓ‖_F².

**Stationarity gives:**

  **Γ = (θ̄_sum S − C)(I_n + gS)⁻¹,  g = Σ_{ℓ∈A} η_ℓ ω_ℓ²,  Ψ_ℓ⁺ = Ψ̄_ℓ − η_ℓ ω_ℓ Γ.**

**Properties:**
- The sum mode maps as θ_sum⁺ = θ̄_sum(I + gS)⁻¹ in the homogeneous case, and ‖(I + gS)⁻¹‖₂ ≤ 1. The steps of co-firing blocks therefore *cannot* add up to instability.
- In contrast, separate explicit steps (one per block) give a spectral radius of 1.92 in A5's counterexample (3 blocks, β = 0.9, η‖κ‖² = 0.94 each). The joint update gives 0.90 (S2b).
- For a single tick (S = κκᵀ) the formula reduces to A5's r = (θ̄_sum κ − ν)/(1 + g‖κ‖²).
- **Cost:** n³ (one n × n inverse) + 2mn² + |A|·mn.

### 3.4 Key / feature pipeline (shared by N1–N3, B9, B10) [DECLARED]

The key h_c ∈ ℝ^{d_h}, d_h = 8, is computed causally at each chunk boundary from data of the previous chunks. It uses no labels.
1. p̄: chunk-mean PV injection / rated, averaged over the DERs.
2. V̄ − 1: chunk-mean measured DER voltage minus 1.
3–4. sin and cos of time of day.
5–8. **Sensitivity fingerprint** f = P_hᵀ vec(θ̂^fp − Θ₀), where:
   - θ̂^fp = C^fp(S^fp + λ_fp I)⁻¹ is an exponentially weighted LS on (κ, ν) with time constant T_h, and λ_fp = 10⁻⁶ tr(S^fp)/n;
   - P_h ∈ ℝ^{mn×4} holds the top-4 principal directions of {vec(θ_j − Θ₀)} over the offline bank (fixed offline).

All 8 features are standardised with offline mean and standard deviation.

**State and cost:** 466 floats; ≈ 300 mult-adds per tick.

### 3.5 Offline episode generator OE (shared by every arm with O = N_b) [DECLARED]

- **Episode:** E_off = 200 surrogate days. Each day is a sequence of segments with dwell U(2 h, 6 h). Each segment uses one configuration j drawn uniformly from the offline set (bank entries θ_j from the AC Jacobian).
- **Stream:** ν_t = θ_j κ_t + e_t.
  - κ_t is a recorded F_IV key sequence from the 36-day nominal-loop recording of `A6_tuning_schedules.md` §1.6 [D-022 item 3]. OE surrogate day e (0…E_off − 1) uses recorded day e mod 36: its κ, p, v, minute and its residuals for the bootstrap.
  - e_t is a 60-min block bootstrap of that recorded day's residuals ν − Θ₀κ on base-topology data.
  - Features come from the recorded days (day e mod 36). The fingerprint is computed from the surrogate stream.
- **No extra AC solves are used:** the offline-configuration count O is the same N_b.
- **Uses:** NL level-3 initialisation, the B10 meta-training, the B9 prior data and the B4/N0 initialisation.
- **Passes [D-020 item 8, replaces "N_pass = 3 for every learned arm"]:** exact accumulators (posterior precision, RLS or least-squares information, counts) are formed from **one** pass over the E_off recorded days; iterative updates (gradient, meta, BPTT steps, implicit or proximal fits) use **N_pass = 3** passes over the same days. Per-arm classification: `AGENT_REPORTS/phase4/A6_tuning_schedules.md` §4.
- **Recording and re-runs [D-020 item 7]:** one B0 nominal-loop recording per feeder (36 days on the dedicated `REC` stream, D-022 item 3), shared by every offline arm. Offline initialisation is re-run for every tuning trial and run once per (arm, feeder) for evaluation with the frozen hyper-parameters. A recording on the timing draw (2000) is for timing only.

### 3.6 Step-size normalisation [DECLARED]

- Learning-level steps are scale-free: η₁ = η̃₁/ē_κ and η₂ = η̃₂/(C₂ ē_κ).
- ē_κ is the exponentially weighted mean of ‖κ‖² (60-min time constant).
- RLS initial covariances are normalised the same way: p₀ = p̃₀/ē_z.

---

## 4. Tier-1 baselines (FR1-7)

Common to every row: output X̂ᴸ = θ̂[:, 1:m] → §2.3. "Data" lists what each arm may use beyond the shared stream (V, q, d̃, p).

### 4.1 B0 — Nominal X₀ OFO
- **Model:** X̂ᴸ_t ≡ X₀ (AC nominal, §2.1). X₀ ∈ 𝒱, so the projection is the identity.
- **State:** 36 floats. **Writes:** 0. **Cost:** 0 beyond the OFO step. **Data:** none. **O:** 1. **Tuned:** none.
- **Dither:** on, as in A1 §A8.3. A secondary no-dither run reports the probing cost.

### 4.2 B1 — Tuned IEEE-1547-type Volt/VAR droop (no OFO, no dither) [amended by D-026]

```
q_c,t+1 = q_c,t + γ_r ( f(V_t; V_c,t) − q_c,t );   q_t = clip(q_c,t, ±Q_max)
f(V; V_c) = piecewise-linear through (V_c−δ_s, +Q_max), (V_c−δ_db, 0), (V_c+δ_db, 0), (V_c+δ_s, −Q_max);  k_q = Q_max/(δ_s − δ_db)
V_c,t = L_t + δ_c                                   (curve centre)
L_t+1 = clip(L_t + α (V_t − L_t), [0.95 − δ_c, 1.05 − δ_c]),  α = 1 − exp(−60 s / T_v),  L_0 = V_ref
        (autonomous V_ref adaptation; V_c stays in 0.95–1.05 p.u. ABSOLUTE on both feeders, the 1547 V_ref range;
         V_ref = 1.0 on case33bw, 1.025 on MV-rural)
```

At δ_c = 0 and T_v = ∞, α = 0 and L ≡ V_ref, so the trajectory is bit-for-bit the pre-D-026 droop (test `test_droop_d026_reduces_bitwise`; the golden B1 hash is unchanged). The per-DER state L (m floats) is checkpointed.

**Tuned dimensions [D-026]:** "Tuned dimensions δ_db, δ_s − δ_db, γ_r, δ_c, T_v (ranges above), 64 trials; untuned reference A7's curve."
- δ_db ∈ [0, 0.03] (lin);
- δ_s − δ_db ∈ [0.01, 0.18 − δ_db] (lin), with **δ_s ≤ 0.18** (widened from 0.08 / 0.10 by the D-026 rule, A3). It is enforced by drawing the width on [0.01, 0.18 − δ_db], so no Sobol point is lost;
- γ_r ∈ [0.05, 1] per minute (log);
- δ_c ∈ [0.95 − V_ref, 1.05 − V_ref]: the curve centre V_ref + δ_c is uniform on **0.95–1.05 p.u. absolute** on both feeders, with no separate offset limit (D-028 §4.3). On case33bw this is δ_c ∈ [−0.05, 0.05]; on MV-rural (V_ref = 1.025) it is [−0.075, 0.025]. `hp_from_unit(u, v_ref=…)` draws on this interval, so no trial is lost, and `DroopParams` rejects a centre outside 0.95–1.05;
- T_v ∈ {∞} ∪ [300, 5000] s (`inf_or_log`, R-25).
- The ranges live in one place, `control/droop.py` `RANGES`, together with `D_S_MAX = 0.18` and the absolute V_c band `V_C_ABS = (0.95, 1.05)`, stored in the d_c entry. They are written to `configs/methods/arms.yaml` by the generator (A10 F-5). Methods text (A3): "ranges checked against secondary sources that transcribe IEEE 1547-2018 Table 8 (Gupta et al. 2024; SunSpec/Sandia SVP); the standard itself was not consulted." Two values lie outside the standard in the droop's favour and are kept and disclosed (A3 §3): δ_s − δ_db < 0.02 and γ_r < 0.785 per minute. At the 1-min tick every compliant response time maps to γ_r ∈ [0.785, 1].
- The untuned reference is A7's curve (0.92/0.98/1.02/1.08; γ_r = 0.5; δ_c = 0; T_v = ∞).

**What the adaptation does [ANALYSIS, tested]:**
- When V_c follows the low-passed local voltage, a persistent voltage deviation is washed out. At equilibrium L = V, so q_c* = f(V*; V* + δ_c): the steady-state support decays to the offset term −k_q·(|δ_c| − δ_db)₊·sign(δ_c), and to 0 inside the dead band.
- The droop then acts only on deviations faster than about T_v, a high-pass action.
- The exception is when the centre reaches the 0.95/1.05 clip, which leaves a residual support (`test_adaptation_washes_out_steady_state_support`).

**Admissibility screen:**
- *T_v = ∞ (unchanged):* max over v ∈ 𝒱 of ‖(1 − γ_r)I − γ_r k_q X_v‖₂ < 1.
- **The old screen does not cover T_v < ∞.**
  - With α > 0, the state is (q_c, L) and its linear-region map is A_v = [[(1−γ_r)I − γ_r K X_v, γ_r K], [α X_v, (1−α) I]].
  - Scalar Jury conditions, with a = k_q x: det = (1−γ_r)(1−α) − γ_r a and 1 − tr + det = γ_r α > 0. The remaining condition is 4 − 2γ_r(1 + a) − 2α + γ_r α > 0.
  - The old screen gives only γ_r(1 + a) < 2. **Counterexample** inside the ranges: γ_r = 0.99, a = 1, T_v = 300 s (α = 0.181). The old norm is 0.98, but an eigenvalue is < −1 (`test_existing_screen_does_not_cover_the_adaptive_state`).
- *T_v < ∞, D-026 screen (`droop.admissible_adaptive`):* accept if there is one c > 0, from a fixed grid of 61 values in [10⁻³, 10³], with max_v ‖D_c A_v D_c⁻¹‖₂ < 1 and D_c = diag(I, cI).
  - In the scalar case, with the full slope only, this is exactly the binding Jury condition. With all dead-band patterns (the D-028 default) it is sufficient and stricter.
  - **Proof sketch:** the norm is convex in X for fixed slopes and convex in the slopes for fixed X, so the maximum over conv(𝒱) × [0, K] sits at vertex pairs. Dead band and curve saturation give slopes s_i ∈ [0, k_i]. The L clip (its band shifted by −δ_c) is component-wise, so it is non-expansive in the D_c norm. δ_c is an additive offset and does not enter the incremental map, so the widened δ_c box changes no screen verdict. A wider δ_s only lowers k_q. The counterexample (δ_s − δ_db = 0.05) is still inside the box. Tests: `test_screen_on_wider_box_scalar_jury` (a scalar grid over the whole widened box; the screen is sufficient there and, in 1-D, not conservative) and `test_widened_box_and_curve_centre_band`.
  - The closed loop is therefore an incremental contraction in a fixed norm for any time-varying X in the hull, on ticks where q_c is inside the box (as for the OFO arms, moving-constraint ticks are outside the proof).
  - This needs the slope patterns {0, k_i}^m: `patterns=True`. A sufficiency test on synthetic data covers the nonlinear controller with a time-varying X.
- **Ruled (D-028 §4, FR_ruling_B24_B25.md):** `admissible_adaptive` replaces the old screen for every B1 candidate with finite T_v. **Both screens check every dead-band pattern** (now the code default, `patterns=True`). A rejected candidate is skipped and the next Sobol point is taken, until 64 admissible trials, with at most 256 drawn (A8, `runner/tuning.py`). The curve centre is 0.95–1.05 p.u. absolute.
- **Gap closed by D-028 (was A6-B1-2):** the T_v = ∞ screen as declared checks only the full slope K. Mixed dead-band patterns are covered by the same argument only if they are checked too (`admissible(..., patterns=True)`).
  - Cost on a synthetic 874-vertex, m = 6 set: 0.02 s → 1.5 s (old screen); 0.5 s → 33 s (adaptive screen, accepted case).
  - That is ≤ about 1 CPU-h per feeder over 64 trials at worst. FR to rule whether to use patterns.

**Budget:** state 19 (7 curve and adaptation parameters + 6 lag states + 6 adapted references L; it was 11 = 5 + 6); learned writes 0; ≈ 36 mult-adds per tick; O = 0.

### 4.3 B2 — IV-RLS with dither (A7's G1 regression, made recursive)

Recursive IV with exponential forgetting. P is shared by all m rows because φ and z are common to them.

```
g = P z_t ;  δ = λ + φ_tᵀ g ;  if |δ| < 1e-6·λ: skip
k = g/δ ;  θ ← θ + (y_t − θ φ_t) kᵀ ;  P ← (P − k (φ_tᵀ P))/λ
if tr(P) > p_max: P ← P · p_max/tr(P)          # anti-windup (Δp ≡ 0 at night)
init θ = Θ₀, P = p₀ I
```

- **Checked:** with λ = 1 the recursion reproduces batch IV to 2.7·10⁻⁹ (S4).
- **Budget:** state 240 (θ 72, non-symmetric P 144, buffers 24); writes 216 per tick, i.e. 12,960 per hour; ≈ 590 mult-adds per tick; O = 1.
- **Tuned:** 1 − λ ∈ [10⁻⁴, 2·10⁻²] (log; memory 50 min–7 d); p̃₀ ∈ [1, 10⁴] (log); p_max/p₀ ∈ [1, 100] (log).

### 4.4 B3 — Amuda-style RLS with excitation built into the regulator

**Basis:** abstract-level reconstruction [FACT, abstract read via OpenAlex this session]. Amuda and Domínguez-García (TPWRS 2026, 10.1109/tpwrs.2026.3708892) learn sensitivities by RLS, and "the sequence of incremental changes in IBR reactive power setpoints must remain persistently exciting … guaranteed by design through a mechanism that is built into the voltage regulator". Their exact mechanism was not read (paywalled). **This arm is ours, labelled "-style".**

**Estimator:** standard RLS with forgetting on (y_t, φ_t). There is **no instrument**; that is the method's defining choice.

**Excitation:** replaces the dither.
- Keep the windowed Gram G_t = Σ_{s=t−W_pe+1}^{t} Δq_s Δq_sᵀ.
- If λ_min(G_t) < γ_pe·W_pe·(a_d Q̄)², set ξ_t = s_t·a_x·Q̄·u_min, else ξ_t = 0. Here u_min is the eigenvector of λ_min, s_t = ±1 comes from the CRN stream, and Q̄ is the mean Q_max.
- **Position and box [D-020 item 9, replaces "inside the OFO update"]:** ξ_t enters at the **dither's position**, q_t = q_c,t + ξ_t, and is never fed back into the q_c recursion. The set-point box is the same as every dithered arm, |q_c| ≤ (1 − a_d)Q_max(t) (D-018). a_x ≤ a_d is a hard cap. If any |ξ_i| > a_d·Q_max,i(t), ξ is **scaled uniformly** to the box (direction kept, never clipped element-wise); the scaling count is logged. q then never clips, so D = I as for every other arm.
- **Calibration rule for a_x [D-020 item 7; run after the freeze as step 0 of TP-1/TP-2]:**
  - *Objective:* RMS over all ticks and DERs of the applied ξ equals the dither RMS a_d·Q̄/√3 (matched excitation energy; ticks with ξ = 0 count).
  - *Draws:* tuning draw 1000, seed 0, 30-day episode of that draw, separately for each B3 tuning trial (the RMS depends on γ_pe and W_pe).
  - *Iteration:* a_x⁽⁰⁾ = a_d/√3; a_x⁽ʲ⁺¹⁾ = min(a_d, a_x⁽ʲ⁾·(a_d Q̄/√3)/RMS⁽ʲ⁾(ξ)); if RMS⁽ʲ⁾ = 0, a_x⁽ʲ⁺¹⁾ = a_d.
  - *Tolerance and stop:* stop when |RMS/(a_d Q̄/√3) − 1| ≤ 0.05, or after 3 passes, or when a_x = a_d and RMS is still below target (cap binds: logged and disclosed with A6 C8). The trial then runs its 3 tuning draws with the last a_x. Only RMS(ξ) is read from the calibration runs.

**Expected weakness [ANALYSIS]:** without an instrument, the feedback correlation (I-020) biases the estimate unless the excitation dominates. This is reported, not fixed.

**Budget [corrected, R-9 ratified by D-020]:** state S = 274 at W_pe = 15 (θ 72, symmetric P 78, Δq ring buffer 90, excitation and bookkeeping 10, runner buffers 24); the scaling count is a log, not memory; writes 150 per tick (9,000 per hour); ≈ 540 mult-adds per tick; O = 1.

**Tuned:** 1 − λ (as B2); p̃₀; γ_pe ∈ [0.05, 1] (log); W_pe ∈ {15, 60} min.

### 4.5 B4 — MFF-RLS: two-rate RLS combination (M0 twin)

- Two RLS filters on the F_IV key (κ, ν), with forgetting λ_f (fast) and λ_s (slow), each with a symmetric P.
- They are mixed by a convex combination in the form of Arenas-García et al. 2006: θ̂ = σ(a)θ_f + (1 − σ(a))θ_s.

```
a ← clip( a − μ_a · e_cᵀ(θ_f − θ_s)κ · σ(a)(1−σ(a)) / p̂ , ±4 ),   e_c = θ̂κ − ν,   p̂ = EW power of (θ_f − θ_s)κ
```

- **Initialisation:** both filters start at the pooled offline LS over OE episodes (O = N_b), the same initial point as N0.
- **Naming note:** "MFF-RLS" in FR1-7 covers the multiple-forgetting-factor RLS family (Vahidi et al. 2005, per-parameter forgetting; Fraccaroli et al. 2015). The *two-time-scale* form used here is the closest classical twin of M0, which uses two learning levels on the same parameters. A1/FR may rename it "two-rate RLS (MFF family)".
- **Budget:** state 691 (2 × (72 + 78) + 1, plus front-end 390); writes 301 per tick plus front-end; ≈ 1,270 mult-adds per tick.
- **Tuned:** λ_f ∈ [0.9, 0.995]; λ_s ∈ [0.995, 0.99995]; μ_a ∈ [10⁻³, 1] (log); p̃₀.

### 4.6 B5 — Xu-2020-style known-library identifier

**Basis:** abstract-level [FACT, abstract read]. Xu et al. assume known feasible topologies, identify the true one from few measurements, and estimate line parameters. Ours scores precomputed AC Jacobian entries with a fitted scalar scale (standing in for "load / parameters unknown"). It is **not** a reproduction.

For bank entries θ_j, j = 1…N_b, keep exponentially weighted statistics (factor β_id = 1 − 1/T_id):

```
a_j ← β_id a_j + ν_tᵀ θ_j κ_t ;  b_j ← β_id b_j + ‖θ_j κ_t‖² ;  q ← β_id q + ‖ν_t‖²
ĉ_j = clip(a_j/b_j, 0.7, 1.5) ;  s_j = q − 2ĉ_j a_j + ĉ_j² b_j       # residual energy, closed form
j* ← argmin s_j, switching only if s_{j*} < (1 − h_sw) s_{j_prev}
X̂ᴸ = ĉ_{j*} X_{j*}
```

The clip range covers the scale range c* = 0.79–1.40 observed by A7 §4.3.

**Budget:** state 8,532; learned writes 2 per tick (+ front-end); ≈ 8,900 mult-adds per tick (dominated by θ_jκ for all j); O = N_b.

**Tuned:** T_id ∈ {15, 30, 60, 120} min; h_sw ∈ [0, 0.2]; scale fit ∈ {on, off}.

### 4.7 B6 — IMM over the precomputed AC physics bank

**Modes:** j = 1…N_b, each with a fixed θ_j and a scalar gain c_j (random walk, variance q_c). The output is c_jθ_jκ. Transition matrix: Π = (1 − p_s)I + p_s/(N_b − 1)(𝟙𝟙ᵀ − I), so every step is O(N_b).

```
mix:   μ̄_j = (1−p_s)μ_j + p_s(1−μ_j)/(N_b−1)
       c̄_j = [(1−p_s)μ_j c_j + p_s(Σ_i μ_i c_i − μ_j c_j)/(N_b−1)] / μ̄_j ;  P̄_j = mixed variance incl. spread + q_c
KF:    h_j = θ_j κ_t ;  r_j = ν_t − c̄_j h_j ;  S_j = P̄_j h_j h_jᵀ + σ_e² I     (Sherman–Morrison, no m×m solve)
       S_j⁻¹ = σ_e⁻²(I − P̄_j h_j h_jᵀ/(σ_e² + P̄_j‖h_j‖²)) ;  log det S_j = m log σ_e² + log(1 + P̄_j‖h_j‖²/σ_e²)
       c_j = c̄_j + P̄_j h_jᵀ S_j⁻¹ r_j ;  P_j = P̄_j − P̄_j² h_jᵀ S_j⁻¹ h_j
mode:  log μ_j ← log μ̄_j − ζ·½(r_jᵀS_j⁻¹r_j + log det S_j), then log-sum-exp normalise
out:   X̂ᴸ = Σ_j μ_j c_j X_j (mixture) or c_{j*}X_{j*} (MAP)
```

- σ_e² is an exponentially weighted (60-min) residual variance of the MAP mode.
- The tempering exponent ζ ≤ 1 is needed because differenced noise makes the residuals MA(1), not white [ANALYSIS].

**Budget:** state 8,641; writes 331 per tick (20,436 per hour with the front-end); ≈ 11,100 mult-adds per tick; O = N_b.

**Tuned:** p_s ∈ [10⁻⁶, 10⁻²] (log); ζ ∈ [0.05, 1]; q_c ∈ [10⁻⁸, 10⁻³] (log); output ∈ {mixture, MAP}.

### 4.8 B7 / B8 — Labelled bank with communications / with delayed labels

- **Label:** the configuration id ℓ_t of the plant is delivered at t + L. B7: L = 0. B8: L ∈ {30 min, 2 h, ∞}, **swept, not tuned** (X4; A1 §A4.3). Before a label arrives, the last delivered label is used. With L = ∞ the bank stays on the base topology.
- **Operating-point entry:** within the labelled configuration, o* = nearest entry in (p̄, V̄) feature space.
- **Scale:** ĉ_t by scalar RLS on (ν_t, X_{ℓ,o*}-block κ_t) with forgetting λ_c.
- **Output:** X̂ᴸ = ĉ_t X_{ℓ,o*}.
- **Budget:** state 8,532 (+120 for the B8 label queue); learned writes 2 per tick; ≈ 730 mult-adds per tick; O = N_b.
- **Tuned:** 1 − λ_c ∈ [10⁻⁴, 10⁻¹] (log); scale ∈ {on, off}.

### 4.9 B9 — Sparse GP keyed on the same features (M1 twin)

**Model** (subset-of-regressors form; Titsias 2009 and Csató & Opper 2002 for the sparse/online GP family):
- Every entry of Δθ(h) = θ(h) − Θ₀ is an independent GP with a shared kernel k(h,h′) = σ_f² exp(−‖h − h′‖²/2ℓ_h²).
- K_GP inducing inputs Z_u (k-means on OE features).
- Δθ(h) = Σ_k ψ_k(h) M_k, with ψ(h) = K_uu⁻¹ k_u(h).
- For output row i the regressor is ψ(h) ⊗ κ. All rows share the regressor and the noise level, so **the posterior precision Λ is shared** across rows. This was checked exactly against the full multi-output posterior (S5).

**Chunk update** (chunk C_GP; key frozen within the chunk; S, C are the chunk statistics):

```
Λ ← λ_GP Λ + (1−λ_GP) Λ₀ + (ψψᵀ ⊗ S)/σ_e² ,   Λ₀ = K_uu⁻¹ ⊗ I_n  (prior precision of the SoR weights; corrected, R-18 ratified by D-020)
η_i ← λ_GP η_i + ψ ⊗ (C_i − Θ₀,i S)ᵀ/σ_e²   (i = 1…m)
μ_i = Λ⁻¹ η_i (one Cholesky per chunk, shared) ;  readout Δθ(h) = Σ_k ψ_k(h) reshape(μ)_k
```

- **Offline:** Λ and η are pre-loaded with the OE chunk statistics (λ_GP = 1 during pre-load) from **one** pass over the E_off days: the posterior precision is an exact accumulator (D-020 item 8; R-21 overruled). The inducing inputs come from k-means on the one-pass OE chunk features.
- **Difference from N1 [ANALYSIS]:** a Bayesian posterior with fixed inducing inputs, versus N1's proximal writes with adaptive keys. Per my Gate-1 §2 analysis, this is the only structural difference.
- **Budget (K_GP = 9, C_GP = 20):** state 8,314; writes 20,178 per hour; ≈ 29,900 mult-adds per tick, dominated by the per-chunk Cholesky of a 108 × 108 matrix; O = N_b.
- **Tuned:** ℓ_h ∈ [0.1, 10] (log, standardised units); σ_f² ∈ [10⁻⁴, 10⁻¹]·‖Θ₀‖² (log); σ_e² ∈ [10⁻⁶, 10⁻²] (log); 1 − λ_GP ∈ [0, 10⁻²].

### 4.10 B10 — Meta-features + adaptive last layer (M2 twin)

**Model:** θ_t = Θ₀ + Σ_{j=1}^{d_a} a_{t,j} B_j(h_c), with meta-features affine in the key: B_j(h) = B_j⁰ + Σ_l h_l B_j^l. The setting follows the adaptive-control-oriented meta-learning setting of Richards et al. 2021 and O'Connell et al. 2022, **as instantiated by us**.

**Online** (vector-output RLS with forgetting; Φ_t = [B_1(h_c)κ_t, …, B_{d_a}(h_c)κ_t] ∈ ℝ^{m×d_a}):

```
K = PΦᵀ(λ_a I_m + ΦPΦᵀ)⁻¹ ;  a ← a + K(ν − Θ₀κ − Φa) ;  P ← (P − KΦP)/λ_a
triggered reset (classical, Zheng-2026-type): g_t = max(0, g_{t−1} + ‖r_t‖²/(m σ̂²) − 1 − κ_cs);
if g_t > h_cs: a ← 0, P ← P₀, g ← 0
```

**Offline meta-training:**
- B_j⁰ is initialised from the top-d_a principal components of {θ_j − Θ₀}, with B_j^l = 0.
- Then the episodic online loss Σ_t‖ν_t − θ_tκ_t‖² of the RLS inner loop over OE is minimised: truncated backpropagation over 60-tick windows, Adam, learning rate 10⁻³, N_pass = 3 (iterative, D-020 item 8; the key standardiser is one pass).

**Budget (d_a = 11):** state 8,855; writes 5,196 per hour (flag L); ≈ 4,240 mult-adds per tick; O = N_b.

**Tuned:** 1 − λ_a ∈ [10⁻⁴, 10⁻¹] (log); p̃₀; h_cs ∈ {∞} ∪ [2, 50] (log); κ_cs ∈ [0, 1].

**Small twin for N2 (supplementary):** d_a = 6 with no key dependence, giving 851 floats.

### 4.11 U1 — Oracle-regime bank; U2 — True X (upper bounds, exempt from matching)

- **U1:** X̂ᴸ_t = X_{r(t)}, the declared bank entry of the *true* current regime. That is the configuration plus the operating-point entry nearest in the true (load, PV) multipliers, with no scale learning. It defines J_exc, J_post and T_ε.
- **U2:** X̂ᴸ_t = the AC Jacobian at the true state of tick t, then **projected onto 𝓗**, which is the certified upper bound.
  - Because truth lies slightly outside 𝓗 (§2.3), an *unprojected* U2 is also reported, labelled "uncertified reference".
  - The G2 ceiling must state which U2 it uses (→ A5).

---

## 5. NL-derived design point (N3) and ablation arms (N0–N2)

**Provenance (I-004).** The reference paper motivates three ideas, credited as motivation only (FR X9):
- learning levels with different update periods and chunked writes;
- an associative memory written by a delta-type rule;
- a slower level that learns a faster level's initial state, with scheduled resets.

Every equation below is derived from an objective stated here and checked numerically (§8). None is transcribed. I-004's errata therefore do not propagate.

### 5.1 Structure

  θ_t = Θ₀ + M_c + F_t,  with M_c = Σ_{k∈𝒦_c} w_{c,k} U_k

| Learning level | Object | Chunk C_ℓ / period τ_ℓ | Write rule |
|---|---|---|---|
| ℓ = 1 (fast) | F ∈ ℝ^{m×n} | C₁ = 1, τ₁ = 1 min | §3.2 on the residual of the slower levels, retention β₁ toward 0 |
| ℓ = 2 (slow, M1 keyed memory) | slots U_k ∈ ℝ^{m×n}, keys c_k ∈ ℝ^{d_h}, k = 1…K | C₂ ∈ {10, 15, 20}, τ₂ = C₂ min | §3.3 jointly over the k_w written slots; fit objective (M2 off) or meta objective (M2 on) |
| ℓ = 3 (offline) | initial slots and keys | τ₃ = ∞ online (frozen) | the same online algorithm run over OE (§3.5), N_pass = 3 |

**Readout weights:**
- At chunk start, take the top-k_w keys nearest to h_c.
- w_{c,k} ∝ exp(−‖h_c − c_k‖²/2b_h²) over that set, renormalised to sum to 1.
- The set 𝒦_c and w_c are frozen for the chunk, so reads and writes in a chunk use the same weights. This makes the chunk a fixed linear structure, which §5.4 needs.

**Key adaptation:** for a written slot, c_k ← c_k + η_c w_{c,k}(h_c − c_k), with η_c = 0 allowed. This adapts the key map; it is the one feature that separates M1 from the GP twin B9.

### 5.2 Learning level 1 (every tick)

  e_t = (Θ₀ + M_c + F_t)κ_t − ν_t   (pre-update error = the online loss the controller actually used)
  F̄ = β₁F_t ;  F_{t+1} = F̄ − η′_t((Θ₀ + M_c + F̄)κ_t − ν_t)κ_tᵀ,  η′_t = η₁/(1 + η₁‖κ_t‖²)

### 5.3 Learning level 2, fit mode (M2 off: arms N0, N1)

**Objective** (cascade: the slow level predicts with its own state only, against measured targets; no self-generated values):

  L_fit(U) = Σ_{t∈chunk} ½‖(Θ₀ + Σ_k w_k U_k)κ_t − ν_t‖²

**Write** (§3.3 with ω_k = w_k):
- Ū_k = β₂U_k;
- Γ = (θ̄_c S − C)(I + gS)⁻¹, with θ̄_c = Θ₀ + Σ_k w_kŪ_k and g = η₂Σ_k w_k²;
- U_k ← Ū_k − η₂ w_k Γ for k ∈ 𝒦_c.

There is **no reset**: F carries over with retention β₁ < 1.

### 5.4 Learning level 2, meta mode (M2 on: arms N2, N3) [DERIVED]

**What M2 changes.** The slow state π_c := Θ₀ + M_c is the **initial state** of the fast learner. The fast level is reset (F ← 0) at every level-2 chunk boundary, on schedule (FR X9; my Gate-1 E2). π_c is trained to minimise the fast learner's online loss over the chunk *that follows a reset*:

  L_meta(π) = Σ_{t∈chunk} ½‖Z_t(π)κ_t − ν_t‖²,  Z_t = π + F_t

**The loss is exactly quadratic in π.** From §5.2 with F reset to 0, the fast recursion is affine:
- Z_{t+1} = ((1 − β₁)π + β₁Z_t)(I − η′_tκ_tκ_tᵀ) + η′_tν_tκ_tᵀ.
- By induction, Z_t = πA_t + B_t, where A_{t₀} = I and **A_{t+1} = ((1 − β₁)I + β₁A_t)(I − η′_tκ_tκ_tᵀ)**, and B_t does not depend on π.

**Exact meta-gradient and curvature, accumulated forward.** With a_t = A_tκ_t:
- ∇L_meta = E := Σ_t e_t a_tᵀ;
- the per-row Hessian is H := Σ_t a_t a_tᵀ;
- A is updated by a rank-1 step: Ā = (1 − β₁)I + β₁A, then A ← Ā − η′(Āκ)κᵀ. That costs 2n² per tick.
- **Checked:** E matches central finite differences to 2.7·10⁻⁹ relative (S3).

**Implicit meta-step on the slots:** minimise L_meta(Θ₀ + Σ_k w_kU_k) + Σ_k (1/2η₂)‖U_k − Ū_k‖². Because L_meta is quadratic, the joint solution is closed-form:

  **Γ = (E + (π̄ − π_c)H)(I + gH)⁻¹,  U_k ← Ū_k − η₂ w_k Γ,  g = η₂Σ_k w_k²,**

with π̄ − π_c = −(1 − β₂)M_c from the retention.
- **Checked:** matches the brute-force argmin to 2.7·10⁻¹⁵ (S3).
- The homogeneous factor (I + gH)⁻¹ has norm ≤ 1.

**What the meta objective does [ANALYSIS].**
- If η₁ → 0, then A_t ≡ I and L_meta = L_fit. M2 then reduces to M0's slow level plus a reset.
- With a strong fast level, a_t = A_tκ_t shrinks along excited directions within a few ticks. The meta-gradient is then dominated by **errors early in each chunk and in poorly excited directions**.
- In other words, M2 learns the state that minimises the *post-reset transient*. That is the quantity behind J_post and VM_W, the only NL-positive-possible cell (FR X3; A1 H5).

**Triggered-reset knob (supplementary N3-trig):** the reset and the slow write happen when the CUSUM of §4.10 fires, instead of at chunk boundaries. This is the classical variant (my Gate-1 E2), used to isolate "scheduled vs triggered".

### 5.5 Composition and stability (I-021, FR "A5 §3.4 (i) or (ii)")

**Default: cascade (A5 Gate-1 §3.4 (ii)).** Level 2 predicts with Θ₀ + M_c only, in both fit and meta mode. Its homogeneous write maps are (I + gS)⁻¹ and (I + gH)⁻¹, both non-expansive, times β₂, so level 2 is an autonomous contraction. Level 1 is a β₁-contraction driven by bounded input, or is reset every C₂ ticks, so the stack is ISS [DERIVED; the proof is A5's triangular argument]. Numerical check S6 (200 random homogeneous runs × 2 days, random keys and weights, η over two decades): peak ‖state‖/‖state₀‖ = 1.0015, bounded.

**Where the joint implicit update is used:**
- **(a) Always**, across the k_w slots written in the same chunk. They share one residual, so separate explicit slot steps would add up. This is exactly the I-021 failure mode.
- **(b) In the supplementary variant N3-SR (A5 (i)).** Level 1 and the slots descend a *shared* residual. A common per-tick retention β is applied to all blocks. When slots are active at a level-2 tick, §3.3 is applied over {F} ∪ 𝒦_c on that tick's data (A5's analysed setting).
  - A5 proved the bound ‖Θ_t‖ ≤ βᵗ(1 + Lt)‖Θ₀‖ for fixed readout weights.
  - With weights that change between chunks it is **not proven** (an extension of K3-L) and is not claimed.

**Closed-loop safety never depends on any of this.** It is carried by Π_𝓗 (FR §6.1 item 3).

### 5.6 Full per-tick pseudocode of N3 (M1 on, M2 on)

```
offline (level 3): keys c_k ← k-means_K(OE chunk features); run this algorithm over OE for N_pass passes → U_k, c_k
F ← 0; A ← I; H ← 0; E ← 0
every tick t:
    (κ, ν) ← FIV ; update fingerprint stats (§3.4)
    if t mod C₂ == 0:                                   # shared tick: slow write first, then reset (cascade order)
        if t > 0:                                       # write chunk c−1 (§5.4), jointly over 𝒦_{c−1}
            Γ ← (E − (1−β₂) M_c H)(I + η₂‖w_c‖² H)⁻¹
            for k in 𝒦_c: U_k ← β₂U_k − η₂ w_{c,k} Γ ;  c_k ← c_k + η_c w_{c,k}(h_c − c_k)
        h_c ← key(features, fingerprint) ; 𝒦_c, w_c ← top-k_w RBF weights ; M_c ← Σ_{k∈𝒦_c} w_{c,k} U_k
        F ← 0 ; A ← I ; H ← 0 ; E ← 0                   # scheduled reset (M2)
    π ← Θ₀ + M_c ;  e ← (π + F)κ − ν                     # online error under the estimate in use
    a ← Aκ ; H += a aᵀ ; E += e aᵀ                       # meta statistics
    η′ ← η₁/(1 + η₁‖κ‖²) ; F̄ ← β₁F ; F ← F̄ − η′((π + F̄)κ − ν)κᵀ
    Ā ← (1−β₁)I + β₁A ; A ← Ā − η′(Āκ)κᵀ
    X̂ᴸ_t ← (π + F)[:, 1:m]
```

**Variants of the same code:**
- N1 (M2 off): replace the meta statistics with S += κκᵀ and C += νκᵀ, use the §5.3 write, and drop the reset.
- N2 (M1 off): K = 1, w ≡ 1, no key pipeline.
- N0: K = 1 and M2 off.

### 5.7 Hyper-parameters

| Parameter | Arms | Range or value | Status |
|---|---|---|---|
| η̃₁ (normalised, §3.6) | all N | [0.01, 3], log | tuned |
| 1 − β₁ (per tick) | all N | [10⁻⁴, 10⁻¹], log | tuned |
| C₂ (level-2 chunk = M2 reset period) | all N | {10, 15, 20} ticks | tuned (N0–N3) |
| η̃₂ | all N | [0.01, 10], log | tuned |
| 1 − β₂ (per write) | all N | [10⁻⁵, 10⁻²], log | tuned |
| b_h (kernel bandwidth, standardised units) | N1, N3 | [0.1, 3], log | tuned |
| T_h (fingerprint time constant) | N1, N3 | {30, 60, 120} min | tuned |
| η_c (key adaptation) | N1, N3 | {0} ∪ [10⁻³, 10⁻¹], log | tuned |
| K, k_w(C₂) | N1, N3 | K = 90; k_w = 31 / 48 / 64 for C₂ = 10 / 15 / 20 (`case33bw`, N_b = 110) | **fixed by the budget rule (§6)** |
| d_h, r, λ_fp, N_pass, E_off | all | 8, 4, 10⁻⁶tr/n, 3, 200 | fixed |

Tuned dimensions: N0 5, N1 8, N2 5, N3 8. Equal trial counts (§7) give the higher-dimensional NL arms *less* search density per dimension. This is conservative for an NL win.

### 5.8 What is NL-derived and what is classical [ANALYSIS; for the claim text]

- **Classical:** each piece taken alone.
  - Level 1 is an NLMS-type proximal LMS.
  - The fit-mode slot write is kernel-weighted LMS.
  - The meta objective is an exact, first-order-free MAML-type objective. It is computable here because the inner learner is linear.
- **NL-derived:** only the *combination*. Chunk-scheduled multi-rate writes, plus a continuous keyed readout with adapted keys, plus a slow-to-fast initial-state transfer with a scheduled reset, in one object, each part ablatable (my Gate-1 §2).
- **No novelty is claimed for any equation** (FR §6.2).

### 5.9 Ablation arms (FR X9; A1 IDs)

| Arm | Keyed memory (M1) | Meta objective + scheduled reset (M2) | K | Twin (budget-matched, §6) |
|---|---|---|---|---|
| N0 = M0 | off (K = 1, w ≡ 1) | off (fit, no reset) | 1 | B4 MFF-RLS |
| N1 = M0+M1 | on | off | 90 | B9 sparse GP |
| N2 = M0+M2 | off | on | 1 | B10-small (supplementary) |
| N3 = M0+M1+M2 | on | on | 90 | B6 IMM, B9, B10, B5, B7 |

- All four arms use the same offline set and passes (O = N_b), so the M2 and M1 contrasts do not confound "offline data".
- **Mechanism credit (KR-3):** M1 = N1 − N0 and N3 − N2; M2 = N2 − N0 and N3 − N1. Credit requires the paired CI to exclude 0.
- **Supplementary knobs** (outside the core matrix): N3-trig, N3-SR, N3 with η_c = 0.

---

## 6. Matched-budget rule and `case33bw` numbers

### 6.1 Rule MB [PROPOSED for FR1-4]

- **MB-1. Budget vector** B = (S, U, O, T):
  - S = persistent floats, counting estimates, covariances or precisions, memories, keys, bank entries, accumulators and buffers, plus the front-end and feature pipeline when used;
  - U = writes per simulated hour to *learned* parameters, counting estimates, covariances or precisions, slots, keys and mode weights, but not data accumulators or features;
  - O = distinct AC configurations used offline for estimation (𝓗 not counted);
  - T = tuning trials.
  - Compute per tick (mult-adds, and measured wall time in Phase 4) is a **reported primary metric** (FR1-9, A1 P5), not a matched one.
- **MB-2. Reference:** B^NL is the budget of N3 at its frozen size.
- **MB-3. O:** every arm that uses offline configurations uses the **identical** declared set (0 % deviation, not just an equal count). Other arms use O ≤ 1 (Θ₀).
- **MB-4. T:** 32 trials for every arm with ≥ 1 tuned parameter, on tuning draws disjoint from the evaluation draws (§7).
- **MB-5. S and U:** every non-oracle arm with a size knob is set within ±5 % of B^NL. The knobs are K and k_w (NL), K_GP and C_GP (B9), and d_a (B10).
- **MB-6. No knob:** arms that cannot reach the band run at their natural size with a flag.
  - **L** (lighter): an NL *win* against it is reported with the budget ratio.
  - **H** (heavier): an NL *loss* is reported with the ratio; an NL win over an H arm is conservative.
  - No arm is silently rescaled. No arm is dropped from the comparator set for being lighter (§6.3).
- **MB-7. Anchoring:** K is chosen so that N3, IMM, Xu-style, labelled bank, B9 and B10 are all inside ±5 % on S at once, by a minimax search (`budget.py`). k_w is then chosen so that N3 matches IMM on U.
- **MB-8. Twins:** each ablation arm is matched to its classical twin on S (§6.2, last block).

### 6.2 Budget table, `case33bw`, N_b = 110 (families (i)+(ii)+(iii)) [MEASURED, `budget.py` → `budget.log`]

m = 6, n = 12. Front-end F_IV: S = 390. Feature pipeline: S = 466. Ratios are relative to N3 (S = 8,584, U = 20,544 writes per hour).

| Arm | S (floats) | S/S_NL | U (writes/h) | U/U_NL | O | T | Flags | ≈ mult-adds/tick |
|---|---|---|---|---|---|---|---|---|
| B0 nominal X₀ OFO | 36 | 0.004 | 0 | 0 | 1 | 0 | exempt (no learning) | 0 |
| B1 tuned droop | 11 | 0.001 | 0 | 0 | 0 | 32 | exempt (no learning) | 24 |
| B2 IV-RLS | 240 | 0.028 | 12,960 | 0.63 | 1 | 32 | S:L U:L | 590 |
| B3 Amuda-style RLS | 180 | 0.021 | 9,000 | 0.44 | 1 | 32 | S:L U:L | 540 |
| B4 MFF-RLS (M0 twin) | 691 | 0.080 | 18,636 | 0.91 | 110 | 32 | S:L U:L | 1,270 |
| B5 Xu-style library | 8,532 | 0.994 | 696 | 0.03 | 110 | 32 | S ok, U:L | 8,880 |
| **B6 IMM over AC bank** | **8,641** | **1.007** | **20,436** | **0.995** | 110 | 32 | **S ok, U ok** | 11,080 |
| B7 labelled bank, comms | 8,532 | 0.994 | 696 | 0.03 | 110 | 32 | S ok, U:L | 730 |
| B8 labelled bank, delay ≤ 2 h | 8,652 | 1.008 | 696 | 0.03 | 110 | 32 | S ok, U:L | 730 |
| **B9 sparse GP, K_GP = 9, C_GP = 20** | **8,314** | **0.969** | **20,178** | **0.982** | 110 | 32 | **S ok, U ok** | 29,860 |
| B10 meta + last layer, d_a = 11 | 8,855 | 1.032 | 5,196 | 0.25 | 110 | 32 | S ok, U:L | 4,240 |
| N0 (M0) | 684 | 0.080 | 5,184 | 0.25 | 110 | 32 | ablation | 1,250 |
| N2 (M0+M2) | 828 | 0.096 | 5,472 | 0.27 | 110 | 32 | ablation | ≈ 1,680 |
| N1 (M0+M1), K = 90 | 8,440 | 0.983 | 20,256 | 0.986 | 110 | 32 | S ok, U ok | ≈ 2,100 |
| **N3 (M0+M1+M2), K = 90, k_w = 48** | **8,584** | 1 | **20,544** | 1 | 110 | 32 | reference | 2,530 |
| U1 oracle-regime bank | 8,140 | — | 0 | — | 110 | 0 | exempt | ~0 |
| U2 true X | 0 | — | 0 | — | — | 0 | exempt | simulator Jacobian |

**Notes on the table:**
- **Shared costs:** every OFO arm also pays the OFO step (≈ 96 mult-adds) and Π_𝓗 (0.19 ms median, measured).
- **k_w across C₂:** with C₂ = 10 / 20 and k_w = 31 / 64, N3 stays at S = 8,584 and U = 20,208 / 20,472, inside the band.
- **Cost figures:** analytic estimates (`flops.py`). Phase 4 replaces them with measured timings (A8). **[Superseded by I-090, 2026-12-24]:** the declared counts of the code as implemented, with counting rules, are in `protocol/budget.py` `mult_adds` and in `phase4/A6_tuning_schedules.md` §9. They are checked by an instrumented count. They differ from this column, for example B3 2,260, B6 19,877, B9 19,382, N3 4,676 and B1 24/30.
- **Effective memory size [ANALYSIS]:** at the matched budget N3 has **90 slots for 110 declared configurations**, nearly one slot per bank entry. KR-4's predicted null (M1 ≈ library on modelled regimes) is therefore tested at full capacity, which is the fair setting.
- **"Counted writes":** with small b_h, most of the 48 written slots get near-zero weight. They are still counted. This is a declared convention.

**Twin pairs (MB-8):**

| Pair | S ratio | U ratio | Verdict |
|---|---|---|---|
| N0 ↔ B4 | 684 vs 691: +1.0 % | 3.6 × | S ok; U: twin heavier (H), conservative for NL |
| N1 ↔ B9 | −1.5 % | −0.4 % | ok |
| N2 ↔ B10-small (d_a = 6, no key) | 851: +2.8 % | 2,196: 0.40 | S ok, U:L |
| N3 ↔ B10 | +3.2 % | 0.25 | S ok, U:L |

**If KR-1 is triggered** (family (iii) dropped; N_b = 26 = 10 + X₀ + 15):
- N3 has K = 12, k_w = 1 (S = 2,266; U = 5,504).
- IMM is +3.3 % / −3.4 %.
- B9 needs K_GP = 3 and is −5.7 % on S (flag L; K_GP = 4 is +24 %).
- B10 has d_a = 2.
- N1 is −6.4 % on S, because of the 144 meta-accumulator floats. This difference is intrinsic to the mechanism and reported.
- Full rows are in `budget.log`.

### 6.3 Reconciliation with A1's draft §A7 [ANALYSIS]

1. **"Updates = FLOPs counted by A8".** Matching FLOPs would force GP and IMM to be throttled and would penalise physics banks, whose cost is a dense matrix-vector product, not learning. I propose matching learned-parameter *writes* (MB-1). FLOPs and wall time stay a reported primary metric (P5).
2. **"Arms outside ±5 % are excluded from the K2 comparator set".** This would exclude B5 Xu-style and B7/B8 labelled banks (U:L) and all classical RLS arms (S:L). B5 and B7/B8 are exactly the realistic rivals (FR1-7, KR-4, X4). I propose the L/H flags of MB-6 instead. The "best non-oracle baseline" is then chosen on tuning draws, per A9 §3.3, **among all non-oracle Tier-1 arms**.
3. **T = 30 random vs 32 Sobol.** A scrambled Sobol sequence with a power-of-2 count (32) gives balanced low-discrepancy coverage. The difference is otherwise immaterial.

---

## 7. Tuning protocol [PROPOSED]

- **Trials:** 32 per arm per feeder. One configuration per arm per feeder is used in every cell of that feeder, which avoids per-cell over-fitting.
- **Sampling:** scrambled Sobol (Sobol' 1967) over the declared ranges, mapped log-uniformly where marked. Categorical parameters are mapped by binning. The scramble seed is fixed per arm.
- **Data:** tuning schedule draws (≥ 3) and noise seeds are disjoint from the evaluation draws. Proposed size: 2 tuning draws × 2 seeds × 30-day episodes covering all active families of the feeder. Cost: ≈ 10.5 simulated years per arm per feeder → A8.
- **Objective:** J_tune = J_exc + w_v·VM per day, with w_v = 1 % per violation-minute [PROPOSED; A1/A5 to ratify]. Trials with a KR-5 event are infeasible.
- **Best-baseline rule:** A9 §3.3 is adopted. Per cell, the best non-oracle Tier-1 arm on tuning draws is frozen before evaluation.
- **Mixture-regime generator for J_mix** (A1 §A4.1 asked A6):
  - A mixture visit draws two distinct family-(i) regimes r₁, r₂ and u ~ U(0.25, 0.75).
  - The real profile segment is rescaled so that its visit-mean (load, PV) multipliers equal u·centroid(r₁) + (1 − u)·centroid(r₂).
  - Mixture points never enter OE, the bank or tuning draws.
  - Family (i) is scale-type, so J_mix is a predicted-null metric.
- **Held-out-library condition** [PROPOSED, optional, `case33bw` (iii) only, FR to rule]:
  - 7 of the 28 restoration configurations (stratified by directional residual) are withheld from **every** arm's offline set and from OE. They remain in 𝓗, which is architectural.
  - This is the only condition in which a learned memory could add value beyond a complete library (first-occurrence, FWT-type). The complete-library condition remains primary, because enumerating single-fault single-tie restorations is realistic (Xu's premise).

---

## 8. Numerical sanity checks (scratchpad; `math_checks.log`, `frontend_check*.log`, `wolfe_check.log`, `proj_check.log`)

| ID | Check | Result [MEASURED] |
|---|---|---|
| S1 | §3.2 closed form vs normal-equation argmin | max abs error 2.7·10⁻¹⁵ |
| S2 | §3.3 joint implicit update (2 learning levels + 5 keyed slots, chunk statistics) vs stacked solve | 2.2·10⁻¹⁴; ‖(I + gS)⁻¹‖₂ = 0.28 ≤ 1 |
| S2b | A5's I-021 counterexample: 3 blocks, β = 0.9, η‖κ‖² = 0.94 | explicit: spectral radius **1.92**; joint implicit: **0.90** |
| S3 | §5.4 meta-gradient vs central finite differences; implicit meta-step vs brute force | 2.7·10⁻⁹ relative; 2.7·10⁻¹⁵; ‖(I + ηH)⁻¹‖₂ = 0.886 |
| S4 | §4.3 recursive IV (λ = 1) vs batch IV | 2.7·10⁻⁹ |
| S5 | §4.9 shared GP posterior across output rows vs full multi-output posterior | 4·10⁻¹⁵ (off-diagonal blocks 4·10⁻¹⁵) |
| S6 | §5.5 cascade with keyed slots (homogeneous), 200 random runs × 2 days | peak growth 1.0015, bounded |
| S7 | Π_𝓗 by Wolfe vs CLARABEL; cost; truth inside 𝓗? | 1.1·10⁻⁴; 0.19 ms warm; **truth outside 𝓗 by ≤ 0.57 %** (§2.3) |
| S8 | Front-end on the AC loop (`case33bw`, a_d = 0.10, σ_n = 2·10⁻³, 2-h windows, day 2, 5 seeds) | A7 batch IV 0.497; **F_IV (2SLS key, causal Γ̂) 0.511**; current-dither key 0.577 (all-window IV 0.490), so rejected. At 24 h: IV 0.136 vs dither-key 0.150. |

**Incidental for A8:** A7's AC fixed-point loop alone ran 2,880 ticks in 0.2–0.4 s on `case33bw` (`frontend_check.log`).

S8 is a short-window sanity check (2 days, late May), not G1 evidence.

---

## 9. Hand-offs

| To | Item |
|---|---|
| **A5** | **A6-1:** truth X(t) ∉ 𝓗 by up to 0.57 % of ‖X₀‖₂ (2-day base-topology sample, q = 0). Either state Prop. CERT for 𝓗 ⊕ B(δ_out), with δ_out measured over the full year × all configurations × q range, or densify 𝒱. Also say which U2 (projected or not) the G2 ceiling uses. Values still needed: ρ̄, α, Δ_K2, absolute floor. |
| **A5 / FR** | K3-L extension: the shared-residual keyed stack (N3-SR) with chunk-varying readout weights has no proof; it stays supplementary. The default cascade is covered by A5 (ii). |
| **A1** | Adopt §2–§6 into §A5–§A7. Replace "exclude" with the L/H flags (§6.3). U = learned writes; FLOPs reported. T = 32 Sobol. Adopt the J_mix generator and the optional held-out-library condition (§7). |
| **A8** | 17 arms per active cell (+ B8 latency sweep), against X7's ≤ 12. The cheap arms (B0, B1, B7, U1, U2) are cheap, but B9 (~30k mult-adds per tick) and B6 (~11k) dominate. Tuning costs ≈ 10.5 sim-years per arm per feeder. Π_𝓗 costs ≈ 100 s per simulated year in numpy (0.19 ms × 525,600); use numba or a C implementation. |
| **A9** | Symbols added: κ_t, ν_t, Γ̂ (front-end); F, U_k, c_k, w_{c,k}, 𝒦_c, k_w, K, b_h, h_c, d_h (memory); A_t, H, E (meta statistics); B_j, d_a (B10). **Collision:** A1/A9 use κ for "compute per step" (P5), and here κ is the key. I propose renaming P5 to **CPS**. |
| **FR** | N-1 ruling as in §2.1. Rename "MFF-RLS" to "two-rate RLS (MFF family)", or keep it with the naming note (§4.5). Decide on the held-out-library condition. |

---

## Issues identified

- **A6-1 (Major, certificate premise).** The AC-truth sensitivity lies outside the declared hull 𝓗 by up to 0.57 % (median 0.11 %) of ‖X₀‖₂. The sample was base topology, 2 days, q = 0. Prop. CERT needs a margin or more vertices. Owner: A5.
- **A6-2 (Major, scope/compute).** FR1-7 has 13 non-NL arms; with 4 NL arms that is 17 per cell (plus the B8 latency sweep), against X7's ≤ 12. Owners: A8/A1/FR.
- **A6-3 (Major, fairness rule).** A1's exclusion rule would remove the realistic rivals (Xu-style, labelled banks) from the K2 comparator set. Proposed fix: MB-6 flags.
- **A6-4 (Minor, reproduction status).** Amuda-style (B3), Xu-style (B5) and both twins (B9, B10) are our abstract-level instantiations. The papers' full texts were not read (D-006 / paywall). The paper must say "-style" and must not claim a reproduction.
- **A6-5 (Minor, notation).** κ is used both for the key (here) and for compute per step (A1 P5). Proposed: CPS.
- **A6-6 (Minor).** Closed-loop bank scoring must use the F_IV key, not the raw regressor. Otherwise mode selection is biased toward the controller inverse (I-020). Phase 4 needs a unit test.

## Open questions

1. FR: is the AC nominal right for B0 (N-1)? Should a LinDistFlow-nominal arm exist at all?
2. FR / A7: run the held-out-library condition for `case33bw` (iii), or not? It only matters if the family (iii) cell survives KR-1.
3. A5: which margin δ_out, and is ρ̄ re-derived with it?
4. A1 / A5: what weight w_v for violation-minutes in the tuning objective?

## What I could not do

- Use A5's ρ̄, α, Δ_K2 or floor values: the A5 report did not exist when I finished.
- Read the full texts of Amuda 2026 and Xu 2020 (paywalled; D-006), or IEEE 1547-2018. The droop ranges are illustrative.
- Run end-to-end closed-loop smoke tests of every arm. That is Phase 4 code (Gate 3), and §8 tests the update equations only.
- Measure δ_out over a full year and all configurations. Only a 2-day base-topology sample was run.

## Sources consulted (verification status)

**Project files:** as listed in §1.

**References verified in this session** (Crossref `/works/DOI`, or arXiv / PMLR / OpenAlex as stated; UA `research-client/1.0`):
- Wolfe, "Finding the nearest point in a polytope", Math. Programming, 1976, 10.1007/BF01580381 — **VERIFIED** (Crossref).
- Arenas-García, Figueiras-Vidal, Sayed, "Mean-square performance of a convex combination of two adaptive filters", IEEE TSP, 2006, 10.1109/TSP.2005.863126 — **VERIFIED** (Crossref).
- Vahidi, Stefanopoulou, Peng, "Recursive least squares with forgetting for online estimation of vehicle mass and road grade", Vehicle System Dynamics, 2005, 10.1080/00423110412331290446 — **VERIFIED** (Crossref).
- Csató, Opper, "Sparse On-Line Gaussian Processes", Neural Computation, 2002, 10.1162/089976602317250933 — **VERIFIED** (Crossref).
- Titsias, "Variational Learning of Inducing Variables in Sparse Gaussian Processes", AISTATS 2009, PMLR v5:567–574 — **VERIFIED** (proceedings.mlr.press page metadata).
- Nichol, Achiam, Schulman, "On First-Order Meta-Learning Algorithms", arXiv:1803.02999 — **VERIFIED** (arXiv API). Background for §5.8; not used in an equation.
- Sobol', "On the distribution of points in a cube and the approximate evaluation of integrals", USSR Comput. Math. Math. Phys., 1967, 10.1016/0041-5553(67)90144-9 — **VERIFIED** (Crossref).
- Page, "Continuous Inspection Schemes", Biometrika, 1954, 10.1093/biomet/41.1-2.100 — **VERIFIED** (Crossref; the CUSUM in §4.10).
- Blom, Bar-Shalom, IEEE TAC, 1988, 10.1109/9.1299 — **VERIFIED** (Crossref).
- Amuda & Domínguez-García, TPWRS 2026, 10.1109/tpwrs.2026.3708892 — abstract read via OpenAlex this session (`lit/amuda_abs.txt`). Already VERIFIED in the A3 master bibliography.
- Xu, Domínguez-García, Veeravalli, Sauer, TPWRS 2020, 10.1109/tpwrs.2019.2948138 — abstract read via OpenAlex this session (`lit/xu_abs.txt`). VERIFIED in the A3 master bibliography.

**Already VERIFIED in the A3 master bibliography (not re-checked):**
- Fraccaroli et al. 2015 (10.1109/cdc.2015.7402726);
- Richards et al. 2021 (arXiv:2103.04490);
- O'Connell et al. 2022 (10.1126/scirobotics.abm6597);
- Zagorowska et al. 2023 (10.1016/j.jprocont.2022.12.001);
- Zheng et al. 2026 (10.1038/s41598-026-76477-x);
- Forssell & Ljung 1999 (10.1016/s0005-1098(99)00022-9);
- Finn et al. 2017 (arXiv:1703.03400).

**Not consulted:** IEEE 1547-2018 (D-006). The reference paper was not re-read for equations, by design (I-004).

**Evidence files** (all in `/tmp/claude-0/s/127954732872/scratchpad/a6p3/`):
- `math_checks.py` / `.log` (S1–S6);
- `frontend_check.py`, `frontend_check2.py` / `.log` (S8);
- `proj_check.py` / `.log` and `wolfe_check.py` / `.log` (S7);
- `budget.py` / `.log` (§6);
- `flops.py` / `.log` (cost column);
- `lit/` (abstracts).
