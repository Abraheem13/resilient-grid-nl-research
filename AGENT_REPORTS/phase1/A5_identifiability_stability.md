# A5 — Identifiability (K0) and Stability Certificates (K3) for Gate 1 Candidates C-A, C-B, C-C

| Field | Value |
|---|---|
| Agent | A5, Mathematical and Theoretical Researcher |
| Phase | 1 (Research Discovery and Novelty Investigation) |
| Date | 2026-12-18 |
| Deliverable | Phase 1 math input to the Gate 1 packet: formulation sketches, K0 identifiability with a numerical pilot, K3 certificates, FR-E1 applied to the memory update, comparative risk table |
| Status | **COMPLETE**, with the limits listed in "What I could not do". The pilot uses a linear (LinDistFlow) plant and synthetic profiles. |

**Evidence tags (A9 §5.3):**
- [FACT] has a source.
- [DERIVED] is my derivation; where marked "num." it was checked numerically.
- [MEASURED] is pilot output.
- [ANALYSIS] is reasoned but not proved.
- [CONJECTURE] / [HYPOTHESIS] is unproved.

**Code:** throwaway code is in `/tmp/claude-0/s/127954732872/scratchpad/a5p1/` (`feeder.py`, `pilot.py`, `run.py`, `diag.py`, `k3.py`, `acvar.py`, `ml.py`, `ml2.py`, `extra.py`; raw results in `results.json`).

**Novelty caveat (D-006):** nothing here is a novelty claim. Literature pointers rest on Crossref only (no IEEE Xplore, abstract level at most).

---

## 0. Key findings

1. **[DERIVED + MEASURED] K0 fails structurally for exploration-free Volt/VAR in the settled regime.**
   - Setting: autonomous local Volt/VAR settles within the sampling interval (q = φ(V) at each sample), and only voltages, inverter Q and PV P are measured.
   - In that case the sensitivity X is **not identifiable**. Any X′ reproduces the data once the unmeasured disturbance is redefined.
   - Least squares converges to the **negative inverse droop slope** (the controller), not to the plant. Single-inverter check: x̂ = −2.273 = −1/k, against the true x = 0.570.
   - More data does not fix this, and more natural load/PV variation does not fix it either. Larger natural variation actually *increases* the bias of direct RLS when a fixed dither is present.
2. **[MEASURED] A small independent dither plus an instrumental-variable (IV) estimator restores identifiability.**
   - Dither of ±5–10 % of the inverter Q rating causes about 0.035–0.07 % RMS voltage perturbation.
   - Error on the excited 5×5 block after 3 days at 1-min sampling: **3–10 %**, compared with **430–550 %** without dither.
   - The IV error scales roughly as 1/(a√N), where a is the dither amplitude and N the number of samples. At ±5 % dither a 6-h window gives about 31 % error. That is too coarse to track the roughly 9 % loading-dependent variation of the true AC sensitivity.
   - **"Exploration-free" must be replaced by "probing-light" for C-A and C-C.** This is A4's K0 redirect.
3. **[DERIVED, num.] Each candidate has a weight-independent K3 certificate that can be proved in Phase 3. All three rely on an *architectural projection* that makes closed-loop stability independent of the learner's weights.**
   - **C-A:** a Lipschitz-bounded policy class with L̄‖X‖₂ < 1 gives contraction plus ISS.
   - **C-C:** online feedback optimisation with an estimated sensitivity projected onto a prior ball B(X₀, r). I give an **exact** robustness radius, δ*(ρ) = min_{s∈[σ_min, σ_max]} (s + ρ/s). For `case33bw` this tolerates a sensitivity error of 4.6 % (ρ = 0), 20 % (ρ = 0.01) or 44 % (ρ = 0.05) of ‖X‖₂.
   - **C-B:** the energy function holds under time-varying inertia only if Ṁ ≺ 2(D − εI). It covers only the reduced swing model.
4. **[DERIVED, num.] The per-level FR-E1 guard is insufficient for a multi-level learner on a shared residual.**
   - When levels fire on the same tick their step sizes add. Three levels each satisfying η‖κ‖² ≤ (1+β)/2 − ε give spectral radius 1.92.
   - A **joint implicit update over the active levels** removes the step-size condition.
   - Whether the *stacked* learner is exponentially stable (it is not Euclidean-non-expansive: transient growth up to ×1.7) remains a **[CONJECTURE]**.
5. **Cleanest provable story: C-C.** It has a weight-independent certificate with explicit margins, ground truth for K0, and probing that is natural for an estimator. The price is that the certificate does not need learning at all: learning improves performance only, so the NL contribution lives entirely in K2.
   - C-A has an equally clean K3 but the worst K0.
   - C-B has the weakest K3 (model-reduction gap, GFM case not validated) and event-driven K0.

---

## 1. Common notation (A9 glossary)

**Feeder model** [FACT: LinDistFlow, Baran & Wu 1989]:
- Non-slack buses 1…N; inverter set 𝒥 with |𝒥| = m.
- Linearised magnitudes: V ≈ V₀𝟙 + R p + X q, with net injections p, q (pu). R and X are symmetric positive definite, with R_ij = Σ_{e∈𝒫_i∩𝒫_j} r_e.
- Restricted to 𝒥: V_𝒥(t) = a(t) + X_𝒥𝒥 q_𝒥(t), where the **exogenous** part a(t) = V₀𝟙 + R_𝒥: p(t) + X_𝒥:\𝒥 q_load(t) contains unmeasured loads. Below, X denotes X_𝒥𝒥.

**Time** [A9 T5]:
- Quasi-static (QS) control interval Δt_c (1 min in the pilot); base tick t.
- Level ℓ = 1…K has chunk length C_ℓ (ticks), period τ_ℓ = C_ℓΔt_ℓ, step size η_ℓ and retention β_ℓ (NL's α_t).
- Learner state θ^ℓ, with key κ and value ν.

**Volt/VAR curve:** φ_i: ℝ → [−q̄_i, q̄_i], non-increasing and piecewise linear, with slope magnitude ≤ k_i, a deadband and saturation.

**`case33bw` facts used** [MEASURED, `feeder.py`, `k3.py`, `acvar.py`]:
- Inverters at pandapower buses 8, 13, 17, 24, 29, 32.
- ‖X‖₂ = 1.014 pu, σ_min(X) = 0.047, cond(X) = 21.6.
- LinDistFlow versus AC (pandapower finite-difference dV/dQ): relative spectral-norm error 15.3 % at full load (V_min 0.913) and 6.6 % at half load.
- The AC sensitivity itself changes by 8.8 % of ‖X‖ between half and full load. This is the time variation a continual estimator must track.

---

## 2. Problem formulation sketches

| | **C-A** (O5+O2): continual Volt/VAR *policy* | **C-B** (O1+O2): adaptive GFM inertia/damping | **C-C**: keyed multi-rate *estimator* + fixed controller |
|---|---|---|---|
| Plant | QS feeder V_𝒥 = a(t) + X(t) q | Reduced microgrid swing/VSG model δ̇ = ω, M(t)ω̇ = −D(t)ω − ∇U(δ) + u (RMS; inner loops neglected) | As C-A (feeder). Optional second task: microgrid secondary frequency |
| Learned | Policy parameters θ of q = π_θ(V, features): curve breakpoints, slopes, V_ref offsets (or a small network) | Schedules M_i(t), D_i(t) = g_θ(operating features) | Sensitivity estimate X̂ = X₀ + Σ_ℓ Δθ^ℓ (and R̂ if needed), from physics targets ν = ΔV_𝒥 and keys κ = [Δq; Δp_PV] (normalised) |
| Levels (illustrative) | ℓ=1: V_ref offsets, τ₁ ≈ 15 min<br>ℓ=2: slopes, τ₂ ≈ 1 day<br>ℓ=3: keyed regime memory (season, topology) | ℓ=1: τ₁ ≈ 1–10 s (event-scale)<br>ℓ=2: hours<br>ℓ=3: keyed regime. τ₁ is *not* well separated from electromechanical modes (≈ 0.1–2 s) | ℓ=1: τ₁ ≈ 15–60 min (loading-dependent drift)<br>ℓ=2: τ₂ ≈ 1 day<br>ℓ=3: keyed by regime ID (switch states, season) |
| Fixed | Physics; inverter limits; the policy *class* (Lipschitz bound, §4.2) | Network; GFM inner loops; box and rate limits on M, D | The controller (projected OFO, §4.3), its gains ε, ρ, and the prior ball B(X₀, r) |
| Learning signal | Voltage-violation and loss cost. A model-based gradient needs X; a model-free gradient needs variation of θ | Frequency nadir and RoCoF after events | Prediction error ‖ΔV − X̂κ‖² (supervised; ground truth exists in simulation) |

---

## 3. K0 — identifiability under exploration-free operation

### 3.1 General conditions

[FACT, standard; Boyd & Sastry 1986; Forssell & Ljung 1999 for the closed-loop taxonomy]

Consider a regression y(t) = Θ*ᵀφ(t) + e(t). Least squares or RLS (λ → 1) is consistent iff both of the following hold:
- **(PE)** There are W, α > 0 with Σ_{s=t}^{t+W} φ(s)φ(s)ᵀ ⪰ αI for all t.
- **(Orthogonality)** E[φ(t)e(t)ᵀ] = 0.

In closed loop, φ contains the control q, which depends on e through the feedback. The standard remedies are:
- the **direct** method, which is consistent if the feedback is strictly causal *and* the noise model is correct (e white in the chosen representation);
- the **indirect** method, which needs a known controller *and an external excitation*;
- **instrumental variables**, which need an instrument that is correlated with φ and independent of e (e.g. a dither).

### 3.2 C-A / C-C on the feeder

**Proposition K0-1 (observational equivalence, settled loop)** [DERIVED].

Assumptions:
- At each sample, q_𝒥(t) = −K(V_𝒥(t) − V_ref), with K = diag(k_i) ⪰ 0 on a fixed linear segment (the active set).
- The only measured exogenous inputs are p_PV; the rest of a(t) is unmeasured: a(t) = V₀𝟙 + R_𝒥𝒥 p_PV(t) + w(t).

Then for any X′, w′(t) := w(t) + (X − X′)q(t) generates *identical* data (V_𝒥, q, p_PV). Hence X is not identifiable without assumptions on w.

Under the usual assumption that the residual is orthogonal to the regressors, LS selects X′ = −K⁻¹ on the active block:
- Then V_𝒥 − X′q = V_ref identically.
- This makes the residual a function of measured p_PV only, with zero residual on the active rows.
- Inverters in the deadband have Δq_i ≡ 0, so their column has **no** excitation (λ_min = 0).
- Saturated inverters likewise have Δq_i ≡ 0.

**Proposition K0-2 (bias with dither, scalar)** [DERIVED; consistent with the pilot trend].

Let q = −k(V − V_ref) + d, where d is i.i.d. with variance σ_d² and independent of the disturbance increments (variance σ_a²). Then direct LS converges to

  x̂ = (x − r/k)/(1 + r),  with r = k²σ_a²/σ_d².

The estimate interpolates between the plant (r → 0) and the controller inverse (r → ∞). **Larger natural variation (σ_a) increases r and therefore the bias.** Natural excitation is *loop-correlated* excitation.

**Proposition K0-3 (lagged loop)** [FACT for the principle (direct method); DERIVED for the specifics].

If q(t) depends only on measurements up to t−1, direct LS on differenced data is consistent **iff** the equation error ΔV − XΔq − RΔp is white and independent of the past, and PE holds. Two violations are generic on feeders:
1. **Coloured disturbances.** With an OU load the single-inverter estimate is +8.8 % biased (0.620 against 0.570).
2. **Noise feeding back through the controller.** q(t) contains n(t−1), the measurement noise at t−1, and differencing puts −n(t−1) in the equation error. This gives an MA(1)-induced bias that does not vanish with more data.

In addition, all inverters respond to the common-mode voltage, so the Δq block is ill-conditioned (inverse condition number ≈ 10⁻⁴ per 60-min window, noise-free).

**Proposition K0-4 (IV with dither)** [DERIVED].

On a fixed active set:
- Δq = (I + KX)⁻¹(Δd − KΔa).
- The eigenvalues of KX equal those of K^{1/2}XK^{1/2} ⪰ 0, so I + KX is invertible.
- With i.i.d. dither, E[Δd Δqᵀ] = 2σ_d²(I + KX)^{−ᵀ}, which is nonsingular.

Hence the instrument z = [Δd; Δp_PV] gives a consistent X̂ provided:
- d_i is independent across inverters;
- no inverter is saturated (a clipped dither excites nothing);
- Δp_PV is PE, or the R-block is dropped from the regression.

The rate is O(1/(σ_d√N)) [ANALYSIS; matches the pilot in §3.3].

**Proposition K0-5 (C-A model-free variant)** [ANALYSIS].

For a policy whose parameters θ are frozen within a window, K0-1 applies unchanged. ∂J/∂θ depends on X, so it is not identifiable from in-window data.

The only "free" excitation is the learner's own updates between windows. These are slow (τ_ℓ) and correlated with the disturbance that caused them, so they are biased in the same way as K0-2. Model-free C-A therefore needs parameter perturbation, i.e. exploration.

### 3.3 Numerical pilot (EXP-A5-1)

**Setup** [MEASURED setup; synthetic data]:
- **Plant:** `case33bw` with LinDistFlow R and X (§1), V₀ = 1.02 pu, 6 PV inverters of 0.6 MW each, q̄ = 0.264 MVAr.
- **Volt/VAR curve:** illustrative 1547-like shape with breakpoints 0.92 / 0.98 / 1.02 / 1.08 pu and slope k = 0.44 pu/pu. The standard's default values were not verified in this session.
- **Profiles:** 3 days at 1-min sampling, with a daily load profile.
  - Load fluctuations: OU processes with τ = 30 min, σ = 0.05 common + 0.05 per-bus, multiplied by an excitation scale s.
  - PV: clear-sky shape × cloud OU (τ = 10 min), with cloud depth up to 0.3·s.
- **Measurement noise:** σ_n = 5·10⁻⁴ pu, plus one 2·10⁻³ case.
- **Dither:** d ~ U(±a·q̄), i.i.d. per inverter.
- **Control modes:**
  - *static*: settled local Volt/VAR, solved by fixed-point iteration each sample;
  - *lagged*: q(t) = q(t−1) + 0.5(φ(V_meas(t−1)) − q(t−1)) + d(t).
- **Estimators:**
  - multi-output RLS (λ = 0.999) on y = ΔV_meas,𝒥 with φ = [Δq; Δp_PV];
  - batch IV with z = [Δd; Δp_PV].
- **Metric:** relative Frobenius error of X̂ on the block of the 5 inverters that leave the deadband. The inverter at bus 24 is in the deadband 100 % of the time.
- **Seeds:** 5 per cell. Cells report mean ± s.d.

**Table P1. Relative error ‖X̂ − X‖_F/‖X‖_F, excited block, 3 days, σ_n = 5·10⁻⁴** [MEASURED]

| Mode | Dither a (±·q̄) | ΔV RMS from dither (pu) | RLS, s = 0.25 | RLS, s = 1 | RLS, s = 4 | IV, s = 0.25 | IV, s = 1 | IV, s = 4 |
|---|---|---|---|---|---|---|---|---|
| static | 0 | 0 | 4.32 ± 0.27 | 4.35 ± 0.65 | 5.51 ± 0.47 | – | – | – |
| static | 0.02 | 1.4e-4 | 0.48 ± 0.05 | 2.11 ± 0.07 | 3.06 ± 0.18 | 0.144 ± 0.011 | 0.206 ± 0.023 | 0.66 ± 0.09 |
| static | 0.05 | 3.5e-4 | 0.111 ± 0.018 | 0.86 ± 0.06 | 2.47 ± 0.06 | 0.058 ± 0.004 | **0.083 ± 0.010** | 0.265 ± 0.039 |
| static | 0.10 | 7.0e-4 | 0.044 ± 0.008 | 0.278 ± 0.034 | 1.79 ± 0.05 | 0.029 ± 0.002 | **0.041 ± 0.005** | 0.132 ± 0.021 |
| lagged | 0 | 0 | 5.81 ± 0.10 | 4.25 ± 0.06 | 3.15 ± 0.54 | – | – | – |
| lagged | 0.02 | 1.4e-4 | 0.54 ± 0.03 | 0.54 ± 0.05 | 0.81 ± 0.25 | 0.176 ± 0.014 | 0.248 ± 0.028 | 0.80 ± 0.15 |
| lagged | 0.05 | 3.5e-4 | 0.119 ± 0.014 | 0.153 ± 0.032 | 0.389 ± 0.122 | 0.070 ± 0.006 | 0.099 ± 0.011 | 0.316 ± 0.057 |
| lagged | 0.10 | 7.0e-4 | 0.046 ± 0.007 | 0.065 ± 0.017 | 0.208 ± 0.062 | 0.035 ± 0.003 | 0.049 ± 0.006 | 0.158 ± 0.028 |

**Higher measurement noise (s = 1, σ_n = 2·10⁻³)** [MEASURED]:

| Mode | No dither (RLS) | a = 0.05, RLS | a = 0.05, IV |
|---|---|---|---|
| static | 5.15 | 0.91 | 0.23 |
| lagged | 6.37 | 1.16 | 0.28 |

**Diagnostics** [MEASURED, `diag.py`, `extra.py`]:
- **Single inverter, linear droop, no deadband:**
  - static loop: x̂ = −2.273 = −1/k exactly (truth 0.570);
  - lagged loop with white-increment disturbance: x̂ = 0.577 (consistent);
  - lagged loop with OU disturbance: x̂ = 0.620 (biased).
- **No dither: more data does not help.**
  - static: 4.08 at 3 days, 4.67 at 12 days (σ_n = 0);
  - lagged: 4.29 → 4.24 (σ_n = 5·10⁻⁴, a bias);
  - lagged, σ_n = 0: 2.39 ± 1.60 → 1.94 ± 0.76 (variance-limited).
- **Sign check:** the static no-dither estimates have negative diagonal entries, e.g. X̂₃₃ = −0.50 against a true +0.57. A sign check is a cheap runtime detector of the controller-inverse failure.
- **K0 audit metric (A4 K0):** inverse condition number of the 60-min-window Δq covariance on the excited block.
  - Without dither it is below 10⁻³ in **97 %** of windows (static, and lagged noise-free) and in 52 % (lagged with noise).
  - With any dither a ≥ 0.02 it is below 10⁻³ in **0 %** of windows (median 0.02–0.37).
- **IV error against window length (static, s = 1; median over windows and seeds):**

| Dither a | 6-h window | 24-h window | 72-h window |
|---|---|---|---|
| 0.05 | 0.31 | 0.16 | 0.082 |
| 0.10 | 0.16 | 0.082 | 0.041 |
| 0.20 | 0.079 | 0.041 | 0.020 |

  This is consistent with error ∝ 1/(a√N).

### 3.4 C-B

[ANALYSIS] For C-B, M and D are the *controller's own* parameters, so they are known exactly. What must be learned is the map from operating condition to the performance gradient ∂J/∂(M, D), and J (nadir, RoCoF) is only informative during frequency events.

Excitation is therefore **event-driven**: PE holds only on windows that contain sufficiently large power imbalances. Between events, ambient ω carries little information about ∂J/∂M.

Probing M or D is not free, because it changes the transient response the user is paying for. The identifiable alternative is to estimate grid-side quantities (equivalent inertia, Thevenin strength) from ambient data. That is a C-C-type estimator and would move C-B toward C-C.

### 3.5 K0 verdicts

| Candidate | Exploration-free identifiable? | What restores it | Cost |
|---|---|---|---|
| C-A | **No** in the settled regime (K0-1, K0-5). Lagged regime: biased and ill-conditioned | Dither ±5–10 % of q̄ plus an IV/PEM-type learning signal | Abandons the "exploration-free" claim (A4 E-A4-1 redirect) |
| C-B | Only during events | Event windows; or estimate grid-side parameters (→ C-C) | Long gaps; few samples per regime |
| C-C | Same physics as C-A, but probing is natural for an estimator and measurable against ground truth | Dither plus IV. To track the 9 % loading drift at τ₁ ≈ 6 h, a ≈ 0.2 is needed at 1-min sampling | Probing amplitude, or faster sampling [HYPOTHESIS: 1-s data would allow about 8× smaller a if per-sample noise is unchanged; not measured] |

---

## 4. K3 — stability certificates

### 4.1 Principle

[DERIVED] Frozen-parameter stability does not imply stability under variation (A5 Gate 0 §3.4).

A certificate is **weight-independent** if one Lyapunov or contraction function, not depending on θ, holds for *every* parameter value the architecture can output. This is achieved by an architectural map (projection, Lipschitz parameterisation, rate limiter) placed between the learner and the plant. Closed-loop stability then holds for any learner, including a diverging one. Learner stability (FR-E1, §4.5) matters only for performance.

### 4.2 C-A: contraction of a Lipschitz-bounded policy class

**Lemma A-1** [DERIVED].

Assumptions:
- **(A1)** QS sampled loop: q_{t+1} = Π_Q[π_{θ_t}(a_t + X_t q_t)], with Q a box.
- **(A2)** The architecture enforces ‖π_θ(u) − π_θ(w)‖₂ ≤ L̄‖u − w‖₂ for all θ. Examples: diagonal curves with slope ≤ L̄, or spectral normalisation.
- **(A3)** ‖X_t‖₂ ≤ X̄, a prior bound.
- **(A4)** ρ̄ := L̄X̄ < 1.

Then each map T_t(q) is a ρ̄-contraction, because Π_Q is non-expansive. It has a unique fixed point q*_t, and

  ‖q_{t+1} − q*_{t+1}‖ ≤ ρ̄‖q_t − q*_t‖ + ‖q*_{t+1} − q*_t‖,  with ‖q*_{t+1} − q*_t‖ ≤ (‖Δπ‖_∞ + L̄(‖Δa_t‖ + q̄_max‖ΔX_t‖))/(1 − ρ̄).

This is an incremental ISS bound with respect to (policy drift, disturbance drift, model drift). The Lyapunov function ‖q − q*_t‖₂ does not depend on θ.

**Facts and caveats:**
- **`case33bw`:** L̄ < 1/‖X‖₂ = 0.986 pu/pu. The pilot curve (k = 0.44) satisfies it with ρ̄ = 0.446.
- **Conservatism:** the bound restricts gains. Local control with bounded slopes has known optimality limits; this is consistent with Farivar et al. 2013 and Zhu & Liu 2016 (titles verified, content not re-read).
- **Novelty:** low. This is a classical slope condition.
- **Phase 3:** provable, about one page.
- **Not covered:**
  - inverter dynamics comparable to Δt_c (needs a continuous-time analysis);
  - AC nonlinearity beyond the bound X̄;
  - policies that use X̂ with gain above 1/X̄.

### 4.3 C-C: projected online feedback optimisation with an estimated sensitivity

**Controller (fixed):** q_{t+1} = Π_Q[q_t − ε(X̂_tᵀ(V_t − V_ref) + ρ q_t)], with V_t = X_t q_t + a_t. The iteration matrix is H_t = X̂_tᵀX_t + ρI, which is non-symmetric when X̂ ≠ X.

**Lemma C-1 (exact robustness radius)** [DERIVED; num. with 20,000 random directions per ρ].

Let X have singular values in [σ_, σ̄] and let ‖X̂ − X‖₂ ≤ t. Then

  λ_min(½(H + Hᵀ)) ≥ μ(t) := min_{s∈[σ_, σ̄]} (s² − ts) + ρ,

and μ(t) > 0 iff t < δ*(ρ) := min_{s∈[σ_, σ̄]} (s + ρ/s).

*Proof sketch.* For a unit vector v, let s = ‖Xv‖ ∈ [σ_, σ̄]. Then vᵀXᵀXv = s², and |vᵀ(X̂ − X)ᵀXv| ≤ ts. Tightness: take E = −t(Xv)vᵀ/s at the minimising s; any s in the range is attained by some unit v, by continuity. ∎

**Numbers (`case33bw`):** δ*(0) = 0.047 (4.6 % of ‖X‖₂); δ*(0.01) = 0.20 (19.7 %); δ*(0.05) = 0.447 (44 %); δ*(0.1) = 0.632 (62 %). The random-search thresholds are 5.0, 20.0, 44.3 and 63.5 %, all at or above the bound, consistent with tightness.

**Remark:** a pure gain error, X̂ = cX with c > 0, never violates the condition (the symmetric part is cX² ≻ 0). Only directional errors are dangerous.

**Theorem C-2 (weight-independent ISS)** [DERIVED from C-1 plus the non-expansiveness of Π_Q; not yet written out in full].

Assumptions:
- **(B1)** QS loop as in (A1).
- **(B2)** The true X_t ∈ B(X₀, r) for all t, where X₀ is the LinDistFlow nominal and r is a known prior radius.
- **(B3)** The estimator output is projected, X̂_t ← Π_{B(X₀,r)}(X̂_t^{learner}). This is architectural, so it holds for any learner weights.
- **(B4)** 2r < δ*(ρ), and 0 < ε < 2μ(2r)/h̄², where h̄ = (σ̄ + 2r)σ̄ + ρ.

Then T_t is a contraction with modulus ρ_A = (1 − 2εμ + ε²h̄²)^{1/2} < 1, uniformly in t. The ISS bound of Lemma A-1 holds with ρ_A, and drift terms come from (a_t, X̂_t, X_t).

The learner affects only the fixed point q*(X̂_t), i.e. the **optimality gap**. That gap is bounded by ‖X̂ − X‖‖V* − V_ref‖/μ [DERIVED sketch].

- **Applicability [ANALYSIS]:** with ρ = 0.05, r < 22 % of ‖X‖₂ is admissible. The LinDistFlow-to-AC error is 6.6–15.3 % and the loading drift 8.8 %, so the ball can plausibly contain the AC truth. This is checked at two load levels only, without PV-induced voltage rise or topology changes; topology changes need one ball per regime, i.e. keyed X₀.
- **Honest limitation:** the same certificate holds with X̂ ≡ X₀ (no learning). Learning cannot be *needed* for stability under (B2). Its value is performance only, so C-C's NL contribution must be shown in K2.
- **Uncertainty larger than δ*/2:** this needs certainty equivalence with a *high-probability* error bound. A design option [HYPOTHESIS] is to project the NL estimate onto the confidence ellipsoid of a classical IV/RLS estimator. That keeps weight-independence, but the certificate becomes probabilistic and needs sub-Gaussian / martingale noise assumptions. K0-3 shows these fail with feedback-correlated noise unless IV is used.

### 4.4 C-B: time-varying inertia

**Lemma B-1** [DERIVED].

Take the reduced, lossless, constant-|V| model δ̇ = ω, M(t)ω̇ = −D(t)ω − ∇U(δ) + u, with energy H = ½ωᵀM(t)ω + U(δ). Then

  Ḣ = −ωᵀ(D(t) − ½Ṁ(t))ω + ωᵀu.

So the system is passive from u to ω, with a strict dissipation margin, if **Ṁ(t) ⪯ 2(D(t) − εI)**. A rate limiter on the learner output (|Ṁ_i| ≤ 2(D_min − ε), together with M and D boxes) makes this weight-independent.

**Constant-inertia certificates do not transfer** [MEASURED, `extra.py`]:
- M(t) = 1 + 0.6 sin 2t with D = 0.02 (max|Ṁ|/2D = 30) shows parametric pumping: energy ×5·10²² over 200 s.
- With D = 0.5 (ratio 1.2) the energy decays (×10⁻²⁵). The condition is sufficient, not necessary.

This is consistent with the "parameter-rate terms" point attributed to N4-03 in the RD/A4 summaries; I did not re-read its abstract.

**Gaps:**
1. With droop and no secondary control, the equilibrium ω* depends on D(t), so an incremental or ISS version is needed.
2. Lossy lines and voltage dynamics break the gradient structure.
3. **The model-reduction gap:** the GFM inner loops are ignored, including the ~77 Hz mode reported by A7. A reduced-model certificate does not certify the RMS or EMT model.
4. No validated GFM case exists yet (FR §7.6).

The certificate is provable in Phase 3 for the reduced model only.

### 4.5 FR-E1 applied to the memory update (convention stated)

**Convention (project, from Phase 1):**
- Column convention, θ^ℓ ∈ ℝ^{d_ν×d_κ}.
- Inner loss 𝓛(θ) = ½‖θκ − ν‖², with ν a **measured** physics target (ΔV). No self-generated values.
- Retention toward a prior: θ̄^ℓ_t = β_ℓθ^ℓ_t + (1 − β_ℓ)θ^ℓ_prior, with β_ℓ ≤ β̄ < 1. The prior is X₀ or the slower level's state. Retention toward 0 biases X̂ toward 0.

| Update form | Factor along κ | Strict-contraction guard |
|---|---|---|
| Explicit, single shrinkage: θ⁺ = θ̄ − η(θ̄κ − ν)κᵀ | β − η‖κ‖² | η‖κ‖² ≤ β + β̄ − ε'. *Not* the FR-E1 number |
| Explicit, NL-CR Eq. 71 form (double shrinkage; FR-E1) | β − 2η‖κ‖² | **η_t‖κ_t‖² ≤ (1+β_t)/2 − ε, β_t ≤ β̄ < 1** (FR-E1) |
| **Implicit (recommended):** θ⁺ = argmin ½‖θκ − ν‖² + (1/2η)‖θ − θ̄‖² = θ̄(I − η′κκᵀ) + η′νκᵀ, with η′ = η/(1+η‖κ‖²) | Eigenvalues of the factor β(I − η′κκᵀ) lie in [β/(1+η‖κ‖²), β] | **None on η.** Frobenius contraction with modulus β̄ for every η > 0 [DERIVED; closed form num. checked, error 8·10⁻¹⁶] |

**Multi-level learner on a shared residual** [DERIVED, num.]:
- With prediction Σ_ℓ θ^ℓκ, the levels that fire on the same tick (set A_t, all ℓ with C_ℓ | t) act on the sum, and their step sizes **add**. In the explicit single-shrinkage form the sum-mode eigenvalue is β − Σ_{ℓ∈A_t}η_ℓ‖κ‖².
- **Counterexample:** three levels, each with η‖κ‖² = 0.94 ≤ (1+0.9)/2 − 0.01 (FR-E1 satisfied per level), β = 0.9, firing together, give spectral radius **1.92**. With the double-shrinkage form it is worse.
- **A per-level guard is therefore insufficient.**
- **Fix:** a **joint implicit update over A_t**. The residual is r = (Σ_A θ̄^ℓκ + c − ν)/(1 + Σ_A η_ℓ‖κ‖²), where c is the inactive levels' contribution, and θ^ℓ⁺ = θ̄^ℓ − η_ℓrκᵀ. This needs no step-size bound: the sum-mode factor is β/(1 + Σ_A η_ℓ‖κ‖²) in the fixed-direction analysis, giving radius 0.9 in the counterexample.

**Remaining issue — [CONJECTURE K3-L].** The level split is redundant: only Σθ^ℓ is identified by the data, so difference modes decay only through retention.

The conjecture: with the joint implicit update, retention β_ℓ ≤ β̄ < 1 applied at each firing, and ‖κ‖ ≤ κ̄, the stacked learner is uniformly exponentially stable for arbitrary key sequences, with a per-hyperperiod rate ≤ max_ℓ β_ℓ and a bounded overshoot.

Evidence [MEASURED, `ml2.py`; random keys, not worst case]:
- K = 3, C = (1, 4, 16), d = 4, β = (0.95, 0.98, 0.995).
- Over 2000 random key sequences, the hyperperiod-product spectral radius is ≤ 0.995.
- The **Euclidean norm is not ≤ 1**: worst case 1.67 after one hyperperiod, 1.08 after 20, 0.69 after 60 (100 trials).
- The explicit rule with η = 5 diverges (×6·10⁵ per hyperperiod).

A proof needs a lifted, hyperperiod joint-spectral-radius argument or a non-Euclidean Lyapunov function. **Status: open; Phase 3, owner A5.**

Under Theorem C-2 / Lemma A-1, K3-L is *not* needed for closed-loop stability; it is needed only to rule out estimator bursting.

---

## 5. Comparative mathematical risk table

| Criterion | C-A | C-B | C-C |
|---|---|---|---|
| K0 exploration-free | **Fails structurally** (K0-1, pilot 430–550 % error) | Event-driven only | Fails exploration-free like C-A, but **probing plus IV works** (3–10 %/3 days at a = 0.05–0.1); ground truth available |
| K3 weight-independent certificate | Lemma A-1 (Lipschitz class): clean, ~1 page, conservative gains | Lemma B-1 (rate condition): clean **only** on the reduced model; reduction gap and no validated GFM case | Theorem C-2: clean, explicit tight margin δ*(ρ), applicable margins on `case33bw` |
| Assumptions most at risk | QS settling; X̄ bound; "exploration-free" premise | Lossless/constant-|V| model; inner loops; equilibrium shift with D | Prior ball contains the AC truth across regimes (B2); QS |
| Learner stability (FR-E1) | Needed for performance only | Needed for performance only | Needed for performance only; K3-L conjecture open for the multi-level stack |
| NL-specific provable content | Low (the certificate is classical) | Low | Low for the certificate. The NL contribution must come from K2 (tracking/retention against MFF-RLS, NLMS bank, oracle bank) |
| Phase 3 provability | High | Medium (reduced model only) | High |
| **Overall math risk** | **High** (K0) | **High** (K3 scope plus K0) | **Low–medium** (cleanest) |

[ANALYSIS] **Cleanest provable story: C-C.** Its stability is separated from learning by design, the margin is exact, and identifiability is a measurable estimator property.

The trade-off must be stated in the paper: the theory proves that learning *cannot hurt* stability, not that it helps. C-A would need to be renamed "probing-light" to survive K0.

---

## 6. Inputs to the Gate 1 packet (A1/A4)

1. **K0 wording:** "exploration-free" is withdrawn for C-A and C-C. Use "probing-light (dither ≤ ±10 % q̄, ≤ 0.07 % RMS voltage) with IV". The K0 audit metric and threshold are as in §3.3.
2. **K2 baselines for C-C should include IV-RLS with dither,** not only direct MFF-RLS. Direct RLS is biased in closed loop (Table P1), so a comparison against it would flatter any learner.
3. **The K3 claim, per candidate,** is limited to Lemma A-1, Theorem C-2 or Lemma B-1 under the stated assumptions. Never claim "stable for any learned weights" without naming the projection.
4. **The memory update uses the joint implicit form (§4.5).** FR-E1's per-level bound is quoted only for the Eq. 71 form.

---

## Issues identified

| ID | Severity | Issue |
|---|---|---|
| A5-P1-1 | Critical | Exploration-free identification of X is impossible in the settled Volt/VAR regime (K0-1). This affects the C-A premise (O5) and any C-C claim without probing. |
| A5-P1-2 | Major | Direct RLS / MFF-RLS is a biased baseline in closed loop. The K2 baseline set needs an IV (or PEM) variant. |
| A5-P1-3 | Major | The FR-E1 per-level guard is insufficient for multi-level updates on a shared residual. Use a joint implicit update; stacked stability is conjecture K3-L. |
| A5-P1-4 | Major | The C-C certificate makes learning unnecessary for stability. The paper's contribution rests on K2. |
| A5-P1-5 | Minor | LinDistFlow underestimates the AC sensitivity by up to 15 % at heavy load. The pilot plant is linear, so AC effects on K0 are untested. |
| A5-P1-6 | Minor | At 1-min sampling, tracking loading drift at τ₁ ≈ 6 h needs a ≈ 0.2. The required sampling or dither must be set by EXP design. |

## Open questions

1. Is ±5–20 % q̄ dither acceptable for the evidence bar and for reviewer perception (TSG)? This is a user / A4 decision.
2. Is the IEEE 1547 default curve the right baseline, and do its values change the deadband fraction? A7 to verify.
3. Can the prior ball B(X₀, r) be justified from utility model-error data rather than from my two-load-level check?
4. Does C3-12's certificate use a parameter-independent Lyapunov function? It is still unread (U2). Lemma A-1 and Theorem C-2 do not depend on it.

## What I could not do

- **AC plant:** no closed-loop pilot on the AC power flow (time); AC was used only for the sensitivity checks.
- **Inputs:** no real (OPSD) profiles; the sequences are **synthetic**.
- **Sampling:** no 1-s sampling run.
- **Estimators not tested:** no PEM / Box–Jenkins estimator; no recursive IV.
- **Proofs:**
  - no worst-case (joint-spectral-radius) analysis for K3-L, only random trials;
  - Theorem C-2 is a proof sketch, not a full proof.
- **Literature:**
  - no IEEE Xplore search (D-006);
  - N4-03 and C3-12 were not read (paywall, U2).
  - The verified references below were checked for bibliographic identity only. The classical results I attribute to them are from my own knowledge of these works, not re-read in this session.

## Sources consulted

| Source | Status |
|---|---|
| Project files: `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, `FR_gate0_decision.md` §4–§7, `gate0/A5_gate0_review.md`, `gate0/A4_gate0_review.md` (K0/K2/K3), `gate0/RD_gate0_recommendations.md` (C-C row), `A9_review.md` §5, `A5_math_breakdown.md` §2.2.6 | Internal |
| Baran, Wu, "Network reconfiguration in distribution systems for loss reduction and load balancing", IEEE TPWRD 1989, doi:10.1109/61.25627 | **VERIFIED** (Crossref API: title, authors, year) |
| Forssell, Ljung, "Closed-loop identification revisited", Automatica 1999, doi:10.1016/S0005-1098(99)00022-9 | **VERIFIED** (Crossref) |
| Boyd, Sastry, "Necessary and sufficient conditions for parameter convergence in adaptive control", Automatica 1986, doi:10.1016/0005-1098(86)90002-6 | **VERIFIED** (Crossref) |
| Sontag, "Smooth stabilization implies coprime factorization", IEEE TAC 1989, doi:10.1109/9.28018 (ISS) | **VERIFIED** (Crossref) |
| Farivar, Chen, Low, "Equilibrium and dynamics of local voltage control in distribution systems", IEEE CDC 2013, doi:10.1109/cdc.2013.6760555 | **VERIFIED** (Crossref); content not re-read |
| Zhu, Liu, "Fast local voltage control under limited reactive power: optimality and stability analysis", IEEE TPWRS 2016, doi:10.1109/tpwrs.2015.2504419 | **VERIFIED** (Crossref); content not re-read |
| Jahangiri, Aliprantis, "Distributed Volt/VAr control by PV inverters", IEEE TPWRS 2013, doi:10.1109/tpwrs.2013.2256375 | **VERIFIED** (Crossref); content not re-read |
| pandapower `case33bw` (pandapower 3.5.6, in the A7 scratch venv) | Software; used as is |
| N4-03, C3-12 | **UNVERIFIED** content (not read; cited only via the RD/A4 summaries) |
