# A4 — Gate 1 packet: NL-specific hypotheses, kill criteria, baselines and novelty for C-A, C-B, C-C

| Field | Value |
|---|---|
| Agent | A4, Research Gap and Novelty Scientist |
| Phase | 1 (Research Discovery and Novelty Investigation) |
| Date | 2026-12-18 |
| Deliverable | FR §7 entry condition 4 (one falsifiable NL-specific hypothesis per candidate, with K0/K2/K3 and mandatory baselines) and entry condition 5 (literature searches per candidate, with query strings and hit counts) |
| Status | **COMPLETE**, with the limits in "What I could not do". **No direction is chosen and no title is proposed.** |

**Evidence tags:** [FACT] has a verified source. [ANALYSIS] is my reasoning. [HYPOTHESIS] is to be tested. Numerical thresholds marked *(proposed)* are pre-registration proposals for A5 (stability) and A7 (statistics) to ratify at Gate 1.

**Coverage statement (user waiver D-006).** Every novelty statement below rests **only** on OpenAlex, Crossref, arXiv and (partly rate-limited) Semantic Scholar searches. **IEEE Xplore was not searched, and no paywalled full text was read.** Comparisons with competitors are at **abstract level**. "Not found" means "not found in these four indexes with these queries", never "does not exist".

**Binding inputs used:** FR §4 errata (E-A4-1 … E-A4-11, FR-E1), A9 glossary (update period τ_ℓ in s, chunk length C_ℓ, step size η_ℓ). From other Phase 1 reports, which I cite and do not modify:
- `A5_identifiability_stability.md` §0: K0 fails structurally for exploration-free Volt/VAR; a dither plus an IV estimator restores identifiability. It also gives weight-independent K3 certificates per candidate, and finds the per-level FR-E1 guard insufficient for stacked levels.
- `A7_recurrence_data.md` §0: daily profile regimes recur in real data, but they form a continuum. dV/dQ varies by only 1.0–2.3 % over a year of SimBench profiles, so estimand regimes must be synthetic. No real frequency or inertia data were available.

---

## 0. Key findings

1. **What is NL-specific (E-A4-2, E-A4-5, E-A4-6).** Only two mechanisms are testable as NL-specific:
   - **M1:** a keyed, retrievable slow memory with label-free retrieval;
   - **M2:** a slow-level, meta-learned prior that resets or initialises the fast level.

   Period separation alone (**M0**: levels at τ₁ < τ₂ < τ₃) is approximately emulated by multi-forgetting-factor RLS and NLMS banks. It is **not** claimed as NL-specific. All three hypotheses are therefore stated as "M1 + M2 beat the best classical memory at a matched budget".
2. **The strongest classical rival is the same in all three candidates.** Interacting-multiple-model (IMM) or MMAE banks, and change-detection plus library (bank) methods, already perform **label-free regime inference over a stored model set**: Magill 1965; Blom and Bar-Shalom 1988; Narendra and Balakrishnan 1997; Cavraro and Arghandeh 2017.
   - So M1 can win only through **interpolation to unseen regime mixtures** and **compactness**. A7's finding that regimes form a continuum (low silhouette) is the one piece of evidence that interpolation could matter [ANALYSIS].
3. **C-C's base architecture is already done.** An online-estimated sensitivity that feeds a feedback controller with a convergence certificate is published:
   - Picallo et al. 2022 (RLS + OFO, certified convergence, IEEE-123);
   - Nowak et al. 2020; Wang et al. 2024 (TPWRS); Li et al. 2025 (TCST, with a persistent-excitation strategy);
   - Feng, Shi and Deka 2026 (topology-aware sparse sensitivity update).

   C-C's novelty rests **entirely** on M1/M2 beating these estimators (K2). This agrees with A5 §0 item 5.
4. **C-B is the most crowded at abstract level:** C4-17, N4-03, N4-05, N4-01/02 and Afshar and Farasat 2025. There is also a structural weakness: the inertia regime is often **known** to the operator from unit-commitment status, so the "oracle" bank is a realistic baseline, not just an upper bound [ANALYSIS].
5. **C-A has the clearest search gap** but the worst K0:
   - "catastrophic forgetting volt/var" returns 0 hits in OpenAlex and arXiv. "non-stationary volt/var control adaptation regime" and "safe online learning volt/var stability guarantee" return 0 in OpenAlex and arXiv.
   - Close work does exist: meta-learning for topology change (Zhao et al. 2023; Ge et al. 2025), temporal prototypes (Xu et al. 2024), topology-aware policy adaptation (Feng et al. 2026) and stability-constrained RL (Feng et al. 2023).
   - "Exploration-free" is already falsified structurally by A5. It must become "probing-light".

---

## 1. Shared definitions (used by all three hypotheses)

| Item | Definition |
|---|---|
| Regime sequence | Piecewise-stationary sequence over regimes r ∈ {1,…,R}, R ≥ 3, each visited ≥ 3 times, plus **held-out mixture regimes** (convex combinations of trained regimes, never seen in training). Per A7, the estimand regimes (topology, taps, PV-penetration scaling, inertia levels) are **synthetic**, and the disturbance profiles are OPSD/SimBench-derived. This must be declared in any paper. |
| Revisit recovery cost J_rev | Mean over all re-entries e (visit k ≥ 2) of ∫_{t_e}^{t_e+W} c(t) dt. Here c is the candidate's task cost (§2–§4), and the window is W = 2 h *(proposed)* for QS feeders or N_ev = 5 disturbance events for C-B. |
| Revisit latency T_ε | Time after re-entry until the running cost or estimation error is within ε = 10 % *(proposed)* of the regime's steady value. |
| Interpolation cost J_mix | J_rev evaluated on the held-out mixture regimes. |
| Steady-state cost J_ss | Mean cost over the last 50 % of each visit. NL must not be worse than the best baseline by more than 5 % *(proposed)*. |
| Matched update budget | Over the run, all methods match within ±5 % on (a) scalar parameter updates per simulated hour, (b) persistent stored state (floats, including bank slots or memory keys), and (c) the offline data used for meta-training or bank construction. A bank gets as many slots as the NL memory has keys. |
| NL mechanisms | **M0**: period-separated levels τ_ℓ (not NL-specific). **M1**: keyed slow memory with label-free retrieval. **M2**: meta-learned prior for the fast level. |
| Learner guard | FR-E1: η_t‖k_t‖² ≤ (1+α_t)/2 − ε, with α_t ≤ ᾱ < 1, or an implicit update. Per A5 §0 item 4, a **joint implicit update over simultaneously active levels** is required, because per-level guards do not compose. |
| Statistics | ≥ 10 seeds (R5). Paired differences against the best non-oracle baseline, with 95 % bootstrap CIs. Minimum effect δ = 15 % relative reduction in J_rev *(proposed)*. |

---

## 2. Candidate C-A: continual multi-rate Volt/VAR control (O5 + O2)

### 2.1 Hypothesis H-A [HYPOTHESIS]

> On a QS distribution feeder (`case33bw`, and IEEE-123 for scale), the setting is as follows:
> - the regime sequence of §1 comprises topology, tap and PV-penetration regimes, with OPSD/SimBench profiles;
> - inverter Volt/VAR policy parameters (per-inverter slope, deadband and set-point, inside A5's Lipschitz-bounded class L̄‖X‖₂ < 1) are adapted online with **probing-light** excitation (A5: dither ≤ ±5 % of the inverter Q rating);
> - the adaptation uses a nested multi-rate learner with **M1 + M2**.
>
> Under these conditions, this controller achieves a **lower revisit recovery cost J_rev^V** than the **best of** {MFF-RLS-driven incremental Volt/VAR, NLMS bank at matched τ_ℓ, learned-ID regime bank, OFO with RLS sensitivity}, at a matched update budget. J_rev^V is the time-integrated voltage-band violation Σ_i max(0, |V_i − 1| − 0.05), in p.u.·h, plus a reactive-effort term with a fixed weight.
> - Expected direction: NL < best non-oracle baseline by ≥ δ, and the CI excludes 0.
> - Also expected: J_mix(NL) < J_mix(best bank), and NL ≥ oracle-ID bank (an upper bound that is not to be beaten).

**Falsified if** either the J_rev or the J_mix comparison fails, as the kill criteria specify.

### 2.2 Kill criteria

| ID | Test | Kill / redirect result |
|---|---|---|
| **K0** | Excitation audit. In each 1-h window, compute λ_min/λ_max of the normalised regressor covariance and the IV-estimate error on the excited block (A5 method), with no dither and with dither at ±5 % and ±10 %. | **Already triggered for "exploration-free"**: A5 shows structural non-identifiability under settled local Volt/VAR. The claim must become "probing-light". **Kill C-A** if, at ±10 % dither, the per-regime-visit sensitivity error stays > 20 % *(proposed)*, or if the voltage perturbation from the dither exceeds 0.005 p.u. RMS. Either result means the policy cannot be adapted within a visit. |
| **K2** | Matched-budget ablation, ≥ 10 seeds. Methods: NL (M0 + M1 + M2); NL − M1 (plain CMS); NL − M2; single-rate; MFF-RLS; Kalman random-walk; NLMS bank; learned-ID bank; oracle-ID bank; certified switching among droop curves (N4-05 analogue). | **Kill the NL contribution** if NL does not beat the best of {MFF-RLS, Kalman, NLMS bank, learned-ID bank, OFO + RLS} on J_rev **and** on J_mix by ≥ δ with the CI excluding 0. The result is then reported as a null result, and Gate 2 decides between O2-led and redirect. **Mechanism-level kill:** if removing M1 (or M2) changes J_rev by less than the seed noise (CI includes 0), that mechanism may not be claimed. |
| **K3** | A weight-independent certificate. Contraction or ISS of V ↦ a + X φ_θ(V) **uniformly over the admissible class Θ** (A5: L̄‖X‖₂ < 1), plus the joint implicit learner update. | **Kill** if the certified class Θ caps the achievable gain at < 50 % *(proposed)* of the oracle bank's improvement over tuned fixed droop, which would make the certified set too conservative to matter. **Kill** if any seed shows a sustained oscillation (an empirical contradiction of the certificate). If only frozen-parameter stability can be proved, the claim is **restricted**, not killed (E-A4-7). |

### 2.3 Mandatory baselines and who could win (honest)

| Baseline | Role | Could plausibly win? |
|---|---|---|
| Fixed IEEE 1547-type droop; tuned fixed droop (Pareto per season) | Classical | **Yes, on J_ss**. Profile regimes barely change the plant (A7: dV/dQ varies by 1–2 %). |
| MFF-RLS / Kalman random-walk sensitivity + incremental Volt/VAR | Mandatory | Possible on J_rev if the regime spacing matches a forgetting horizon. |
| NLMS bank at matched τ_ℓ | Mandatory | Unlikely to beat MFF-RLS, but it is the fair M0 control. |
| Learned-ID bank (change detection + clustering) | Mandatory | **Yes**, if the regimes are discrete and well separated (topology). |
| Oracle-ID bank | Upper bound | It should win. Losing to it is expected. |
| OFO + RLS sensitivity (Picallo et al. 2022) | Domain, strong | **Yes**, on tracking. It has a convergence certificate. |
| Topology-aware sparse sensitivity update + policy adaptation (Feng, Shi, Deka 2026) | Domain, strong | **Yes, on topology regimes.** It exploits physics (line sparsity) and needs about 15 samples. |
| Stability-constrained RL (Feng et al. TCNS 2023, C3-12) | Standard safe RL | Possible on J_ss. It learns during training as well as deployment. |
| Offline RL from logs (N4-15) | Optional | Possible if logs cover the regimes. |

[ANALYSIS] The window in which NL can win is narrow: label-free retrieval plus interpolation on **continuum** regimes (A7 finding 2) where banks must quantise. On discrete topology regimes, Feng–Shi–Deka and the learned-ID bank are the expected winners.

### 2.4 Closest works (VERIFIED, abstract level) and how C-A differs

| # | Work | Overlap | Difference (abstract-level) |
|---|---|---|---|
| 1 | Feng, Shi, Deka, arXiv 2602.10355 (2026); also EPSR 2026, doi 10.1016/j.epsr.2026.113622 (metadata via OpenAlex search) | Online adaptation of an RL voltage policy to topology changes via estimated sensitivity | No retention across recurring regimes, no keyed memory, no meta-prior across visits |
| 2 | Feng, Shi, Qu, Low, Anandkumar, TCNS 2023 (C3-12) | Stable during learning and deployment; monotone policies | Single-rate. Not evaluated on recurring regimes. Whether the certificate is parameter-independent is unknown (full text unread). |
| 3 | Zhao et al., TPWRS 2023 letter, "Meta-learning based voltage control … against topology change" | A meta-learned adaptation to a new topology | Offline meta-learning with few-shot data per topology. No online multi-rate memory, no retention test. |
| 4 | Ge et al., TSTE 2025 (N4-14), graph meta-RL | Meta-RL for PV voltage regulation | Same as row 3. No stability certificate in the abstract. |
| 5 | Xu et al., KDD 2024 (N4-13), temporal prototype-aware MARL | Long-term temporal patterns (prototypes ≈ a keyed memory) | Policy-level prototypes inside MARL. No matched-budget comparison with classical estimators, no certificate. |
| 6 | Peng et al., TSTE 2026, stability-constrained hierarchical RL for VVC | LMI-bounded admissible droop slopes, two timescales | Offline TD3 training. No online continual adaptation. |
| 7 | Yuan, Alduaij, Weng, TSG 2026 (N4-15) | Learns sensitivity from logs. Argues that online RL is impractical. | Offline, so no retention issue. This is the objection C-A must answer. |
| 8 | Alduaij, Weng, OAJPE 2024 (N4-16) | Online regulation with decreasing exploration | Single-rate, no memory |

### 2.5 Novelty verdict, C-A (OpenAlex/Crossref/arXiv/S2 only; no IEEE Xplore)

| Axis | Verdict | Evidence |
|---|---|---|
| Conceptual | **MEDIUM** | Searches S15–S21, S41, S42 and S48 found no Volt/VAR work on retention versus revision over *recurring* regimes. Rows 1, 3 and 5 cover adaptation and temporal memory. |
| Mathematical | **LOW–MEDIUM** | Lipschitz/slope stability for local Volt/VAR exists (Zhu and Liu 2016; Peng et al. 2026). New mathematics would exist only if K3 produced a uniform certificate under the joint multi-level update, and A5 marks the stacked learner's stability as a [CONJECTURE]. |
| Methodological | **MEDIUM** | A matched-budget continual-learning protocol against MFF-RLS, IMM and banks was not found (S16 = 0/0). This is absence-based. |
| Experimental | **LOW–MEDIUM** | QS on standard feeders is routine, and the regimes are synthetic (A7). |

---

## 3. Candidate C-B: multi-rate adaptive GFM inertia and damping (O1 + O2)

**Precondition:** FR §7 item 6 still applies. C-B **cannot be ranked** until a validated GFM case (parameters, step ≤ 1 ms) exists and the IEEE-39 `AndesEnv` crash (I-014) is diagnosed. That is A7/A8 work and is not assessed here.

### 3.1 Hypothesis H-B [HYPOTHESIS]

> The setting is a microgrid-scale reduced-order swing + VSM model, validated against the ANDES GFM case once that case exists. Inertia and damping regimes (SG commitment states and IBR-share levels) are synthetic, R ≥ 3, each revisited ≥ 3 times, with mixture regimes held out. Virtual inertia M_v and damping D_v are adapted online by an M1 + M2 nested learner, inside the certified set of A5 (Ṁ ≺ 2(D − εI), box bounds).
>
> Under these conditions, the GFM achieves a **lower J_rev^f** than the **best of** {N4-05-style certified switching bank with a *learned* trigger, MFF-RLS inertia estimate + gain schedule, NLMS bank, tuned fixed VSM gains}, at a matched budget. J_rev^f is the ITAE of Δf over the first N_ev = 5 disturbance events after re-entry, plus a penalty per event with |RoCoF| > 1 Hz/s or nadir below 49.5 Hz *(proposed limits)*.
> - Expected direction: NL < best baseline by ≥ δ, and J_mix(NL) < J_mix(bank).

### 3.2 Kill criteria

| ID | Test | Kill / redirect result |
|---|---|---|
| **K0** | Identifiability of (M, D) per regime visit. Accumulated Fisher information from disturbance events, at realistic event rates (synthetic per A7, since no real frequency data are available). | **Kill** if, after a median-length visit, the posterior std of M exceeds 20 % of nominal *(proposed)*. The learner cannot then adapt within a visit, and multi-rate memory has nothing to store. |
| **K2** | As C-A K2. Add the N4-05 bank and a monotone-NN controller (N4-01/02 style). | **Kill the NL contribution** if NL does not beat the best of {N4-05 bank with learned trigger, MFF-RLS schedule, NLMS bank} by ≥ δ. **Additional kill:** if the regime is observable from commitment status (realistic), a commitment-indexed bank (an "oracle" in practice) is a legitimate baseline. If NL does not come within the seed noise of it while offering another benefit (compactness or J_mix), C-B has no use case. |
| **K3** | A certificate under time-varying M_v: A5's energy function requires Ṁ ≺ 2(D − εI). It is valid for the reduced swing model only. | **Kill** if the rate bound forces adaptation slower than the median regime dwell (it cannot adapt within a visit), or if the certificate fails to transfer to the validated GFM case (model-reduction gap). Otherwise the claim is restricted to the reduced model. |

### 3.3 Mandatory baselines and who could win

| Baseline | Could plausibly win? |
|---|---|
| Tuned fixed-gain VSM, Pareto front (R44 idea) | **Yes** on J_ss |
| N4-05: certified Neural-PI controllers with online event-triggered switching (Feng, Cui, Cortés, Shi, TPWRS 2025) | **Yes**. Inertia levels are discrete modes, which is its design case. |
| Commitment-indexed (oracle) bank | **Yes**, and in practice the label is often available [ANALYSIS] |
| MFF-RLS inertia estimation (cf. Makolo et al. 2021; Liu, Chen, Milano 2021) + gain schedule | Possible |
| NLMS bank at matched τ_ℓ | Fair M0 control |
| Monotone / partially-monotone NN RL (N4-01, N4-02); safe RL (stability-constrained, C3-12 style) | Possible on J_ss |
| MRAC inertia control (Afshar and Farasat, TSTE 2025) | Possible. It needs no inertia estimate. |

### 3.4 Closest works (VERIFIED, abstract level)

| # | Work | Difference from C-B |
|---|---|---|
| 1 | C4-17, Alduaij, Chao, Weng, TCST 2026 | Multi-time-scale certified learned PI for GFM. It may already cover period-separated online learning (full text unread, D-006). No retention claim in the abstract. |
| 2 | N4-03, Alduaij and Weng, NAPS 2026 | Slow adaptation / fast safety branches under time-varying virtual inertia (passivity restoring). No keyed memory or recurrence test in the abstract. |
| 3 | N4-05, Feng et al., TPWRS 2025 | A bank of certified controllers + online switching. This is a classical regime bank, with predefined modes. |
| 4 | N4-01 / N4-02, Alduaij and Weng 2025 | An input-conditioned (inertia-aware) certified map. Not online learning. |
| 5 | Afshar and Farasat, TSTE 2025 | DOB-MRAC for unknown inertia. Single-rate, no memory. |
| 6 | Derbas et al., IEEE Access 2026 (RT-NAT) | Online neural adaptation of virtual inertia/damping projected onto an offline-screened admissible set. This is exactly the "projection" ingredient. Single-rate, DC microgrid. |
| 7 | N4-06, Breesam et al., TSG 2026 | Online FNN-adaptive VSG with HIL. Sets the experimental bar. |

### 3.5 Novelty verdict, C-B (no IEEE Xplore; abstract level)

| Axis | Verdict | Evidence |
|---|---|---|
| Conceptual | **LOW** | Rows 1–3 and 6 together cover multi-time-scale, certified and projected adaptation. Only retention over recurring regimes is absent from the abstracts. Searches S22–S26, S43, S44, S50: 0–7 relevant OpenAlex hits. |
| Mathematical | **LOW** | Certificates under time-varying inertia exist (rows 1–3). A5's bound is a standard energy-function argument. |
| Methodological | **MEDIUM** | The retention protocol, as for C-A |
| Experimental | **LOW** | RMS/reduced-order only. No validated GFM case yet, no HIL (the competitor N4-06 has HIL), and no real inertia data (A7). |

Not **ALREADY DONE** at abstract level, but the incremental-contribution risk is **high** (unchanged from Phase 0).

---

## 4. Candidate C-C: keyed multi-rate estimator feeding a fixed, certifiable controller

### 4.1 Hypothesis H-C [HYPOTHESIS]

> **Primary instance.** The setting is the feeder voltage sensitivity S = ∂V/∂Q restricted to the inverter buses (`case33bw`; IEEE-123 for scale), with ground truth from AC power flow. Regimes in S are created synthetically (topology/tap changes and PV-penetration scaling; A7 shows profile-only regimes move S by only 1–2 %), with a probing-light dither (A5).
>
> A nested multi-rate estimator with **M1** (a keyed slow memory of S-corrections, keyed on measured features and retrieved without labels) and **M2** (a meta-learned prior that initialises the fast RLS/LMS level at a detected change) achieves both of the following, at a matched budget:
> 1. **A lower revisit estimation error**
>    E_rev = mean_e ∫_{t_e}^{t_e+W} ‖Ŝ(t) − S_r‖_F / ‖S_r‖_F dt
>    than the **best of** {MFF-RLS, Kalman random-walk, IMM/MMAE bank with learned models, learned-ID bank, Picallo-style RLS, Feng–Shi–Deka sparse topology update};
> 2. When Ŝ (projected onto A5's ball B(X₀, r)) feeds the **same fixed OFO controller**, a **lower closed-loop J_rev^V**.
>
> - Expected direction: NL < best baseline by ≥ δ on both E_rev and J_rev^V, and E_mix(NL) < E_mix(best bank).
> - The true-S controller and the oracle-ID bank are upper bounds.
>
> **Secondary instance**, only if the primary passes: inertia/damping estimation feeding a fixed robust frequency controller. All data for it are synthetic (A7).

### 4.2 Kill criteria

| ID | Test | Kill / redirect result |
|---|---|---|
| **K0** | Ground-truth identifiability: the IV-estimate error on the excited block per regime visit, versus dither amplitude (A5 method). | **Kill** if no estimator, including oracle-bank-initialised RLS, reaches error ≤ A5's robustness radius δ*(ρ) within a median visit at dither ≤ ±10 %. For example, δ*(ρ = 0.01) = 20 % of ‖X‖₂ on `case33bw`. Estimation-based control is then unsupported. **Redirect** if only the unexcited directions fail: restrict S to the excited block. |
| **K2** | Matched-budget ablation, ≥ 10 seeds, on E_rev, E_mix and J_rev^V. Methods as in C-A K2, plus the **IMM bank** and **concurrent-learning** (recorded-data) estimators. | **Kill the NL contribution** if NL does not beat the best of {MFF-RLS, Kalman, IMM bank, learned-ID bank, Feng–Shi–Deka} by ≥ δ on E_rev **and** on E_mix. **Partial kill:** if the estimation gain does not translate into J_rev^V (CI includes 0), the paper becomes an estimation paper and loses its control claim. **Mechanism kill:** as in C-A. |
| **K3** | Certificate of the fixed controller, uniform over the admissible estimate set: A5's exact radius δ*(ρ) for OFO with Ŝ ∈ B(X₀, r). Time variation of Ŝ is handled with a slow-variation / finite-gain ℓ₂ argument; Bartos et al. 2025 (LMS + certainty-equivalent LQR, finite-gain ℓ₂) is a template. | **Kill** if the projection radius r required for the certificate is smaller than the regime-to-regime distance in S. Projection would then erase the regime information that M1 stores. A5's radius at ρ = 0.01 (20 %) exceeds the 8.8 % loading-driven variation, but topology regimes may exceed it: **test this first**. Otherwise the certificate is independent of the learner weights (A5). |

### 4.3 Mandatory baselines and who could win

| Baseline | Could plausibly win? |
|---|---|
| Nominal-model S (no learning) | On profile-only regimes, **yes** (A7: 1–2 % variation) |
| MFF-RLS (Vahidi et al. 2005; Fraccaroli et al. 2015); Kalman random-walk | Possible. It tracks several rates by construction. |
| Multi-layered RLS (Towliat et al. 2021) | Possible. It is a classical layered RLS for fast time variation. |
| NLMS bank at matched τ_ℓ | Fair M0 control |
| **IMM / MMAE bank** with learned models (Magill 1965; Blom and Bar-Shalom 1988) | **Most likely winner** on discrete regimes. It already does label-free inference over a stored model set. |
| Learned-ID bank; topology library matching (Cavraro and Arghandeh 2017) | **Yes**, on topology regimes |
| Feng–Shi–Deka sparse topology update | **Yes**, on single-line switching (physics prior) |
| Picallo et al. 2022 (RLS + certified OFO); Nowak et al. 2020; Wang et al. 2024 | Strong. These are the base architecture. |
| Concurrent learning (Chowdhary and Johnson 2010) | Possible. Recorded-data memory relaxes persistent excitation, which addresses K0 directly. |
| Meta-learned features + adaptive last layer (Richards et al. 2021; O'Connell et al. 2022; He et al. 2024) | **Possible**, and these **are** M2 in classical-adaptive form. They must be included or explicitly argued out. |
| Oracle-ID bank; true S | Upper bounds |

### 4.4 Closest works (VERIFIED) and how C-C differs

| # | Work | What it already does | What C-C would add (abstract-level) |
|---|---|---|---|
| 1 | Picallo, Ortmann, Bolognani, Dörfler, EPSR 2022 | RLS sensitivity estimation inside OFO, with analytically certified convergence, on IEEE-123 | Keyed memory across recurring regimes (M1) and a meta-prior (M2). A retention evaluation. |
| 2 | Li et al., TCST 2025 | Distributed OFO + real-time sensitivity estimation + a persistent-excitation strategy, robust to topology change | Same as row 1 |
| 3 | Feng, Shi, Deka, arXiv 2602.10355 (2026) | Detects topology change, updates only the affected sensitivity entries, then adapts the policy | Retention or recall of earlier topologies without re-identification; interpolation |
| 4 | Nowak, Chen, Wang, TPWRS 2020; Wang et al., TPWRS 2024; Wang et al., PESGM 2024; Razeghi-Jahromi et al., Access 2026 | Recursively estimated sensitivity feeding DER dispatch. Adapts to topology and operating-point changes. | Same as row 1 |
| 5 | Vahidi et al. 2005; Fraccaroli et al. 2015; Towliat et al. 2021 | Multiple forgetting factors or layered RLS for parameters varying at different rates | Keyed retrieval, which a forgetting factor cannot do (E-A4-6) |
| 6 | Magill 1965; Blom and Bar-Shalom 1988; Narendra and Balakrishnan 1997 | Multiple-model estimation and control with switching and label-free regime probabilities | Continuous, compact keyed memory with interpolation, versus a finite bank. **This is the decisive comparison.** |
| 7 | Richards et al. 2021; O'Connell et al. (Neural-Fly) 2022; He et al. 2024; Huang and Michailidis 2026 (PAC-Bayes meta-prior for LTI system identification) | A meta-learned prior or features + online adaptation, with stability guarantees (robotics) | Power-system estimand; multi-rate keyed memory; recurrence |
| 8 | Chowdhary and Johnson, CDC 2010 | A recorded-data memory that makes convergence possible without PE | Keyed and retrievable *per regime*, versus a single history stack |
| 9 | Bartos, Köhler, Dörfler, Zeilinger, arXiv 2511.08236 (2025) | LMS + certainty-equivalent LQR with finite-gain ℓ₂ stability under time-varying parameters | A template for K3, not a competitor |

### 4.5 Novelty verdict, C-C (no IEEE Xplore; abstract level)

| Axis | Verdict | Evidence |
|---|---|---|
| Conceptual | **LOW**. The base architecture is **ALREADY DONE**: "online-estimated sensitivity feeding a certified feedback controller" (rows 1, 2, 4). | M1 has a classical analogue (row 6), and so does M2 (row 7). The specific combination "keyed multi-rate memory + meta-prior inside a grid-sensitivity or inertia estimator, evaluated on recurring regimes" was not found (S02 = 12, S14 = 1, S36 = 2 hits, none relevant; S37 = 0). |
| Mathematical | **LOW–MEDIUM** | The certificates are classical (row 1; A5 robustness radius; row 9). Something new arises only if retrieval-induced jumps in Ŝ are covered by a dwell-time or ℓ₂ bound. |
| Methodological | **MEDIUM** | Ground-truth, matched-budget comparison of NL memory against IMM, MFF-RLS and concurrent learning on recurring grid regimes: not found. Absence-based. |
| Experimental | **LOW–MEDIUM** | QS feeders and synthetic estimand regimes (A7) |

[ANALYSIS] C-C is the cheapest and most decisive test of the NL hypothesis. However, a positive C-C result is publishable only if it beats IMM and MFF-RLS. A null result there is a clean "classical multi-rate suffices" finding.

---

## 5. Search log (entry condition 5)

**Method.**
- Script: `/tmp/claude-0/s/127954732872/scratchpad/A4/search.py`; raw JSON in `…/A4/out/r1–r3.json`.
- Run on 2026-12-18 with User-Agent `research-client/1.0`.
- **OpenAlex:** `filter=title_and_abstract.search:<q>`; count = `meta.count`.
- **arXiv:** `search_query=all:w1 AND all:w2 …`; count = `opensearch:totalResults`.
- **Semantic Scholar:** `/graph/v1/paper/search`; count = `total`. "429" means rate-limited after 3 retries with exponential backoff. In batches B2 and B3 it was not run, to respect the rate limit.
- **Crossref:** `query.bibliographic`, rows = 0; count = `total-results`. Crossref matches any term and ranks by relevance, so its count is **not** a precision measure. It is recorded only because the brief requires hit counts.
- The top 5–8 results of every OpenAlex and arXiv query were screened by title. Candidates were then verified by DOI or arXiv ID (§ Sources).
- **No IEEE Xplore, no Google Scholar, no WebSearch** (D-006).

| ID | Batch | Cand. | Query string | OpenAlex | arXiv | S2 | Crossref (OR-match) |
|---|---|---|---|---|---|---|---|
| S01 | B1 | C-C | `multiple forgetting factor recursive least squares` | 229 | 6 | 429 | 1,717,378 |
| S02 | B1 | C-C | `multi-rate recursive least squares parameter estimation time-varying` | 12 | 0 | 429 | 4,589,949 |
| S03 | B1 | C-C | `voltage sensitivity estimation recursive least squares distribution` | 9 | 5 | 429 | 2,156,915 |
| S04 | B1 | C-C | `online measurement-based voltage sensitivity estimation` | 63 | 9 | 31254 | 10,270,689 |
| S05 | B1 | C-C | `online inertia estimation recursive` | 51 | 1 | 429 | 2,353,990 |
| S06 | B1 | C-C | `inertia estimation interacting multiple model` | 12 | 1 | 429 | 4,665,987 |
| S07 | B1 | C-C | `multiple model adaptive estimation power system` | 938 | 50 | 429 | 10,120,207 |
| S08 | B1 | C-C | `multiple model switching adaptive control frequency power system` | 159 | 4 | 22304 | 12,522,955 |
| S09 | B1 | C-C | `adaptive control voltage sensitivity estimation stability guarantee distribution` | 1 | 0 | 429 | 5,922,163 |
| S10 | B1 | C-C | `certainty equivalence adaptive control power system stability` | 9 | 3 | 429 | 8,876,137 |
| S11 | B1 | C-C | `meta-learning system identification prior adaptive estimation` | 6 | 2 | 429 | 8,699,413 |
| S12 | B1 | C-C | `online learning voltage sensitivity Volt/VAR control` | 7 | 0 | 429 | 7,822,845 |
| S13 | B1 | C-C | `inertia estimation meta-learning` | 5 | 0 | 429 | 3,915,630 |
| S14 | B1 | C-C | `regime-switching parameter estimation memory recurring` | 1 | 1 | 429 | 1,576,151 |
| S15 | B1 | C-A | `continual learning voltage control distribution network` | 4 | 12 | 429 | 7,936,534 |
| S16 | B1 | C-A | `catastrophic forgetting volt/var` | 0 | 0 | 2 (both off-topic: "VAR" image models) | 90,134 |
| S17 | B1 | C-A | `multi-timescale online learning volt/var control` | 3 | 0 | 429 | 8,493,859 |
| S18 | B1 | C-A | `meta-learning voltage control distribution network` | 20 | 1 | 429 | 8,399,661 |
| S19 | B1 | C-A | `online learning volt/var control without exploration` | 1 | 0 | 429 | 7,984,604 |
| S20 | B1 | C-A | `lifelong reinforcement learning voltage regulation` | 2 | 0 | 429 | 3,775,044 |
| S21 | B1 | C-A | `incremental Volt/VAR droop adaptive stability` | 0 | 0 | 429 | 1,334,401 |
| S22 | B1 | C-B | `continual learning frequency control microgrid` | 3 | 1 | 429 | 6,234,801 |
| S23 | B1 | C-B | `online learning adaptive virtual inertia grid-forming stability` | 5 | 0 | 283 | 6,311,478 |
| S24 | B1 | C-B | `multi-timescale adaptive virtual synchronous generator learning` | 0 | 0 | 429 | 5,088,819 |
| S25 | B1 | C-B | `meta-learning virtual synchronous generator` | 3 | 2 | 429 | 3,844,864 |
| S26 | B1 | C-B | `catastrophic forgetting frequency control` | 42 | 2 | 429 | 3,516,161 |
| S27 | B1 | ALL | `nested learning power system control` | 163 | 11 | 429 | 10,473,712 |
| S28 | B1 | ALL | `continuum memory system control` | 644 | 32 | 429 | 6,869,118 |
| S29 | B2 | C-C | `online feedback optimization sensitivity estimation` | 42 | 12 | not run | 3,857,457 |
| S30 | B2 | C-C | `Kalman filter voltage sensitivity estimation distribution` | 18 | 2 | not run | 2,256,230 |
| S31 | B2 | C-C | `recursive estimation sensitivity matrix distribution grid measurements` | 1 | 0 | not run | 2,898,840 |
| S32 | B2 | C-C | `inertia estimation regime switching` | 11 | 0 | not run | 908,383 |
| S33 | B2 | C-C | `multiple model adaptive estimation inertia` | 63 | 1 | not run | 5,118,137 |
| S34 | B2 | C-C | `concurrent learning adaptive control power system` | 164 | 10 | not run | 10,894,476 |
| S35 | B2 | C-C | `meta-learning adaptive control stability guarantee` | 42 | 10 | not run | 7,164,195 |
| S36 | B2 | C-C | `continual system identification recurring regimes` | 2 | 0 | not run | 4,478,127 |
| S37 | B2 | C-C | `adaptive volt/var control estimated sensitivity convergence` | 0 | 0 | not run | 3,915,085 |
| S38 | B2 | C-C | `data-driven inertia estimation online microgrid adaptive frequency control` | 3 | 0 | not run | 9,540,739 |
| S39 | B2 | C-C | `multiple forgetting factors power system` | 176 | 1 | not run | 7,454,588 |
| S40 | B2 | C-C | `variable forgetting factor voltage sensitivity` | 4 | 0 | not run | 1,565,626 |
| S41 | B2 | C-A | `non-stationary volt/var control adaptation regime` | 0 | 0 | not run | 5,125,417 |
| S42 | B2 | C-A | `safe online learning volt/var stability guarantee` | 0 | 0 | not run | 5,284,648 |
| S43 | B2 | C-B | `adaptive inertia estimation virtual synchronous generator online` | 7 | 0 | not run | 3,426,688 |
| S44 | B2 | C-B | `multiple model adaptive frequency control inertia` | 103 | 3 | not run | 7,765,733 |
| S45 | B3 | C-C | `distribution topology detection library time-series signature` | 5 | 2 | not run | 6,723,878 |
| S46 | B3 | C-C | `adaptive voltage sensitivity topology change online estimation` | 4 | 1 | not run | 4,582,815 |
| S47 | B3 | C-C | `multi-timescale parameter estimation power system time-varying` | 9 | 0 | not run | 8,988,393 |
| S48 | B3 | C-A | `stability constrained reinforcement learning voltage control` | 59 | 4 | not run | 6,613,311 |
| S49 | B3 | C-A | `online voltage control topology change adaptation` | 8 | 4 | not run | 6,217,324 |
| S50 | B3 | C-B | `safe reinforcement learning virtual inertia stability guarantee` | 1 | 0 | not run | 4,066,862 |

**Reading the counts.**
- Large OpenAlex counts (S07, S27, S28, S34) are dominated by off-topic hits; S27/S28 returned no NL/CMS power-control work in the top results.
- Zero or near-zero counts (S16, S21, S24, S37, S41, S42) are **coverage-limited absence**: no IEEE Xplore, and title/abstract matching only.
- Additional verified discovery came from the top results of S03/S04 (Wang 2024, Gupta 2022), S29 (Picallo 2022, Li 2025), S45/S46/S49 (Cavraro 2017, Nowak 2020, Wang 2024 PESGM, Feng–Shi–Deka 2026), S48 (Peng 2026), S01 (Towliat 2021), S10 (Bartos 2025), S11 (Huang 2026), S35 (He 2024) and S44 (Afshar 2025).

---

## 6. Cross-candidate summary (no ranking, no choice)

| | C-A | C-B | C-C |
|---|---|---|---|
| H falsifiable by | J_rev^V, J_mix vs the best of 5 baselines | J_rev^f, J_mix vs the N4-05 bank and others | E_rev, E_mix, J_rev^V vs IMM, MFF-RLS and others |
| K0 status | **Exploration-free already falsified** (A5). Probing-light is untested at the kill threshold. | Event-driven. Untested; synthetic only. | Ground truth exists. A5's IV pilot gives 3–10 % error over 3 days, but 31 % over 6 h at ±5 %. |
| K3 status | Uniform certificate available (A5). The stacked learner is a conjecture. | Reduced model only; GFM case missing | Cleanest (A5). Risk: projection radius vs regime distance. |
| Most likely winner if NL fails | Feng–Shi–Deka; learned-ID bank; tuned droop | N4-05 bank; commitment-indexed bank | IMM bank; MFF-RLS; Feng–Shi–Deka |
| Novelty (conc./math./meth./exp.) | MED / LOW–MED / MED / LOW–MED | LOW / LOW / MED / LOW | LOW (base ALREADY DONE) / LOW–MED / MED / LOW–MED |

---

## Issues identified
1. **Shared failure mode.** All three hypotheses reduce to "M1 + M2 beat IMM/MMAE and MFF-RLS at a matched budget". A null K2 on any one candidate is strong evidence against all of them. This confirms RD's point that the C-C pilot is the cheapest decisive test.
2. **C-C base architecture is published** (Picallo 2022 and others). Any C-C write-up must cite it as the base and must not claim estimator-plus-certified-controller as new.
3. **IMM/MMAE and meta-learned adaptive control** (Neural-Fly, Richards et al.) were absent from the Phase 0 baseline lists. They should be added as mandatory comparators, in addition to the FR §7 list.
4. **C-B oracle-bank realism.** Commitment status makes the "oracle" label realistic, which removes M1's label-free advantage unless the regimes are continuous.
5. **"Exploration-free" (O5 wording) is falsified** by A5's structural result and must be dropped from C-A.
6. **Semantic Scholar** was rate-limited on 26 of 28 B1 queries. Its counts are mostly missing.

## Open questions
1. Gate 1: should IMM/MMAE, concurrent learning and meta-learned adaptive control become formally mandatory baselines? (I recommend yes.)
2. A5/A7: do you ratify the *(proposed)* thresholds: δ = 15 %, W = 2 h, ε = 10 %, the K0 error caps, and the K3 conservatism cap of 50 %?
3. A7: is the topology-regime distance in S on `case33bw` larger than A5's projection radius r (the C-C K3 risk)?
4. User: is a null-result paper acceptable at TSG if K2 is null (K7 / A1 P0-4)?

## What I could not do
- **No IEEE Xplore and no Google Scholar search, and no paywalled full text read** (D-006, user waiver). This applies especially to C4-17, N4-03 and C3-12, whose relevant mechanisms remain abstract-level.
- Semantic Scholar was mostly rate-limited (HTTP 429). Batches B2 and B3 skipped it.
- The Su et al. 2019 Applied Energy record (10.1016/j.apenergy.2019.05.018) has no abstract in OpenAlex. Its relevance is title-level only.
- For classics verified only through a Crossref title search (Magill 1965; Blom and Bar-Shalom 1988; Zhu and Liu 2016), I checked metadata, not abstracts.
- I ran no experiments. All hypotheses are untested.

## Sources consulted (verification status)
Verified on 2026-12-18 by A4 unless noted. "OA+abs" means the OpenAlex `works/doi:` record was checked with its abstract read. "arXiv+abs" means the `export.arxiv.org` `id_list` record was checked with its abstract read. "CR-meta" means the Crossref metadata record was found by bibliographic search, with title, venue, year and authors checked.

| Reference | ID | Status |
|---|---|---|
| Picallo, Ortmann, Bolognani, Dörfler, "Adaptive real-time grid operation via OFO with sensitivity estimation," EPSR 2022 | 10.1016/j.epsr.2022.108405 | VERIFIED (OA+abs) |
| Li, Liu, Chi, Li, Wang, "Distributed OFO with real-time sensitivity estimation …," IEEE TCST 2025 | 10.1109/tcst.2025.3643507 | VERIFIED (OA+abs) |
| Feng, Shi, Deka, "Efficient policy adaptation for voltage control under unknown topology changes," 2026 | arXiv 2602.10355 | VERIFIED (arXiv+abs). EPSR version 10.1016/j.epsr.2026.113622: OpenAlex search metadata only. |
| Nowak, Chen, Wang, "Measurement-based optimal DER dispatch with a recursively estimated sensitivity model," IEEE TPWRS 2020 | 10.1109/tpwrs.2020.2998097 | VERIFIED (OA+abs) |
| Wang, Liang, Yao, Zhao, Ding, "Online model-free DER dispatch via adaptive voltage sensitivity estimation …," IEEE TPWRS 2024 | 10.1109/tpwrs.2024.3369632 | VERIFIED (OA+abs) |
| Wang, Zhao, Yao, Ding, Liang, "A measurement-based adaptive voltage regulation method considering topology changes," PESGM 2024 | 10.1109/pesgm51994.2024.10688868 | VERIFIED (OA+abs) |
| Razeghi-Jahromi et al., "Centralized hybrid voltage control … RLS for sensitivity estimation," IEEE Access 2026 | 10.1109/access.2026.3680035 | VERIFIED (OA+abs) |
| Gupta, Sossan, Paolone, "Model-less robust voltage control … sensitivity coefficients estimated from measurements," EPSR 2022 | 10.1016/j.epsr.2022.108547 | VERIFIED (OA+abs) |
| Mugnier et al., "Model-less/measurement-based computation of voltage sensitivities …," PSCC 2016 | 10.1109/PSCC.2016.7540852 | VERIFIED (OA+abs) |
| Su, Wang, Li, Li, Liu, Applied Energy 2019 | 10.1016/j.apenergy.2019.05.018 | VERIFIED (OA metadata; no abstract) |
| Cavraro, Arghandeh, "Power distribution network topology detection with time-series signature verification method," IEEE TPWRS 2017 | 10.1109/tpwrs.2017.2779129 | VERIFIED (OA+abs) |
| Vahidi, Stefanopoulou, Peng, "RLS with forgetting for online estimation of vehicle mass and road grade," Veh. Syst. Dyn. 2005 | 10.1080/00423110412331290446 | VERIFIED (OA+abs) |
| Fraccaroli, Peruffo, Zorzi, "A new RLS method with multiple forgetting schemes," CDC 2015 (N4-31) | 10.1109/cdc.2015.7402726 | VERIFIED (OA+abs) |
| Towliat et al., "Multi-layered RLS for time-varying system identification," 2021 | arXiv 2110.11915 | VERIFIED (arXiv+abs) |
| Magill, "Optimal adaptive estimation of sampled stochastic processes," IEEE TAC 1965 | 10.1109/tac.1965.1098191 | VERIFIED (CR-meta). Note: the DOI I first tried, 10.1109/TAC.1965.1098063, resolves to a different paper (Bryson and Johansen) and is **not** Magill. |
| Blom, Bar-Shalom, "The interacting multiple model algorithm for systems with Markovian switching coefficients," IEEE TAC 1988 | 10.1109/9.1299 | VERIFIED (CR-meta) |
| Narendra, Balakrishnan, "Adaptive control using multiple models," IEEE TAC 1997 | 10.1109/9.554398 | VERIFIED (OA+abs) |
| Chowdhary, Johnson, "Concurrent learning for convergence in adaptive control without PE," CDC 2010 | 10.1109/CDC.2010.5717148 | VERIFIED (OA+abs) |
| Richards, Azizan, Slotine, Pavone, "Adaptive-control-oriented meta-learning for nonlinear systems," 2021 | arXiv 2103.04490 | VERIFIED (arXiv+abs) |
| O'Connell et al., "Neural-Fly enables rapid learning for agile flight in strong winds," Sci. Robot. 2022 | 10.1126/scirobotics.abm6597 | VERIFIED (OA+abs) |
| He, Choudhary, Shi, "Self-supervised meta-learning for all-layer DNN-based adaptive control with stability guarantees," 2024 (ICRA 2025) | arXiv 2410.07575; 10.1109/icra55743.2025.11127548 | VERIFIED (arXiv+abs; DOI from OpenAlex search) |
| Huang, Michailidis, "PAC-Bayesian meta-learning for few-shot identification of linear dynamical systems," 2026 | arXiv 2609.24117 | VERIFIED (arXiv+abs) |
| Forgione, Pura, Piga, "From system models to class models: an in-context learning paradigm," IEEE CSL 2023 | 10.1109/LCSYS.2023.3335036 | VERIFIED (OA+abs). Background for M2. |
| Bartos, Köhler, Dörfler, Zeilinger, "Stability of certainty-equivalent adaptive LQR … unknown time-varying parameters," 2025 | arXiv 2511.08236 | VERIFIED (arXiv+abs) |
| Zhu, Liu, "Fast local voltage control under limited reactive power: optimality and stability analysis," IEEE TPWRS 2016 | 10.1109/tpwrs.2015.2504419 | VERIFIED (CR-meta) |
| Peng et al., "Stability-constrained hierarchical RL for Volt/Var control," IEEE TSTE 2026 | 10.1109/tste.2026.3736612 | VERIFIED (OA+abs) |
| Feng, Shi, Qu, Low, Anandkumar, "Stability constrained RL for decentralized real-time voltage control," IEEE TCNS 2023 (C3-12) | 10.1109/tcns.2023.3338240 | VERIFIED (OA+abs, re-checked); full text not read |
| Zhao, Zhang, Hu, Huang, Chen, "Meta-learning based voltage control … against topology change," IEEE TPWRS 2023 | 10.1109/tpwrs.2023.3309536 | VERIFIED (OA+abs) |
| Ge et al., TSTE 2025 (N4-14); Xu et al., KDD 2024 (N4-13); Yuan, Alduaij, Weng, TSG 2026 (N4-15); Alduaij, Weng, OAJPE 2024 (N4-16) | 10.1109/tste.2025.3566469; 10.1145/3637528.3671790; 10.1109/tsg.2026.3737797; 10.1109/oajpe.2024.3412120 | VERIFIED (OA+abs, re-checked) |
| Feng, Cui, Cortés, Shi, "Online event-triggered switching for frequency control … variable inertia," IEEE TPWRS 2025 (N4-05) | 10.1109/tpwrs.2024.3523262 | VERIFIED (OA+abs, re-checked) |
| Alduaij, Chao, Weng, IEEE TCST 2026 (C4-17); Alduaij, Weng, NAPS 2026 (N4-03) | 10.1109/tcst.2026.3692709; 10.1109/naps73692.2026.11800014 | VERIFIED (OA+abs, re-checked); full texts not read (D-006) |
| N4-01, N4-02, N4-06 (Alduaij and Weng 2025 ×2; Breesam et al., TSG 2026) | see `A4_research_opportunities.md` | VERIFIED in Phase 0 (A4, Crossref + abstract); not re-checked today |
| Afshar, Farasat, "DOB-based MRAC for inertia control of unknown-inertia power grids," IEEE TSTE 2025 | 10.1109/tste.2025.3628563 | VERIFIED (OA+abs) |
| Derbas, Nawaya, Bordin, Blaabjerg, "RT-NAT: stability-guided real-time neural adaptation for virtual inertia control …," IEEE Access 2026 | 10.1109/access.2026.3761341 | VERIFIED (OA+abs) |
| Liu, Chen, Milano, "On-line inertia estimation for synchronous and non-synchronous devices," IEEE TPWRS 2021 (N4-33) | 10.1109/tpwrs.2020.3037265 | VERIFIED (OA+abs) |
| Makolo, Zamora, Lie, "Online inertia estimation … recursive parameters estimation," IET RPG 2021 | 10.1049/rpg2.12181 | VERIFIED (OA+abs) |
| Liu, Xu, Gu, Ge, Lu, "A Bayesian approach for online inertia estimation …," IEEE TIM 2024 | 10.1109/tim.2024.3411129 | VERIFIED (OA+abs) |
| Project files | `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, `phase0/gate0/A4_gate0_review.md`, `phase0/gate0/RD_gate0_recommendations.md` (R4), `phase0/FR_gate0_decision.md` §4 and §7, `phase0/A4_research_opportunities.md` (O1, reference list), `phase1/A5_identifiability_stability.md` §0–§1, `phase1/A7_recurrence_data.md` §0 | Read (sections as listed) |
