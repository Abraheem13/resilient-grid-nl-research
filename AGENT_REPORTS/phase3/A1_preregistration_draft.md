# A1 — Pre-registration document, DRAFT v0.1 (P3-T06; FR1-4)

| Field | Value |
|---|---|
| Agent | A1, Principal Research Scientist |
| Date | 2026-12-18 |
| Task | P3-T06: pre-registration skeleton with every frozen item of FR1-4 (prompt `AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md`, section A1) |
| Status | **PARTIAL (draft by design).** All FR1-4 items are drafted. Values that belong to other agents are left as marked slots: **[PENDING-A5]** (G2 ceilings, Δ_K2 and floor values, Prop. CERT wording, ρ̄), **[PENDING-A6]** (method specifications, budget numbers), **[PENDING-A8]** (run matrix, seeds implementation, software), **[PENDING-A9]** (frozen figure/table set), **[PENDING-FR]** (KR-1 ruling, I-033). No number is invented for any slot. |
| Not | This is **not** the frozen version. Freeze = A5 + A7 ratification, FR Gate 3, SHA-256 in DECISION_LOG, by **2027-02-26** (KR-6). |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a1p3/` (`share33.py` → `share33.out`) |

**Tags.** [FROZEN-CANDIDATE]: text proposed for freezing as written. [PROPOSED]: my design choice, needs ratification. [FACT]: from a named report. [MEASURED]: computed by my pilot in this session. [PENDING-x]: slot owned by agent x.

**How to read this file.** Part A (§A1–§A15) is the pre-registration document itself, written so it can be lifted out and frozen. Part B (§B) is my report on it in the PHASE0_BRIEF format.

---

# PART A — PRE-REGISTRATION DOCUMENT (draft v0.1)

## A1. Study identity

| Item | Entry |
|---|---|
| Working title | FR-A: "Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes" (D-011). The final title is fixed after G1, by 2027-02-12 (FR2-7). Under A7's G1 result the G1-conditional variant FR-A-R is **not** recommended (I-033) [PENDING-FR]. |
| Venue | Energies (MDPI), SI "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management" (D-007). Quality bar: Scopus CiteScore Q1 as reported by MDPI (D-008). |
| Direction | C-O2R (D-009): an outcome-neutral, pre-registered benchmark of adaptive sensitivity estimators that feed one fixed, learner-independent, stability-certified projected OFO Volt/VAR controller. |
| Validation level | SIL, quasi-static (1-min ticks), simulation only. No HIL, no real-time claim. |
| What is real / synthetic | Real: exogenous load and PV profiles (SimBench `1-MV-rural--0-sw`, 2016; OPSD only if added by A8). Synthetic and declared: `case33bw` PV placement, sub-15-min variability, measurement noise, plant regimes, event schedules, label latency (FR2-5). |
| Primary contribution | One: the proposed evaluation protocol and benchmark (FR1-1). The NL-derived design point (M1 keyed slow memory + M2 scheduled-reset meta-prior) is one evaluated method. A null K2 is a reported result, not a kill. |

## A2. Research questions and pre-registered hypotheses

All hypotheses are stated with their predicted direction **before** any K2 run. Each maps to cells in the outcome table (§A11).

| ID | Hypothesis (falsifiable form) | Predicted | Basis |
|---|---|---|---|
| H1 (safety, architecture) | With every estimator projected onto the certified set, no run shows a certificate breach or sustained oscillation (KR-5). Violation-minutes are reported for every arm and are **not** guaranteed to be 0. | Holds | Prop. CERT holds for any projected X̂, including X̂ ≡ X₀ (A5 Phase 1 §4.3; FR §3.2 X1) |
| H2 (value ceilings explain outcomes) | In every cell, the measured gain of the best learner over the best no-learning baseline does not exceed the G2 ceiling (true-X OFO vs best no-learning physics/library baseline) beyond its CI. | Holds | Definition of the ceiling (FR1-6) |
| H3 (scale-type regimes, family i) | All learners **tie** (TOST at ±Δ_K2/2) with nominal X₀ OFO on excess cost over oracle. | Tie (predicted null) | G1 FAIL on both feeders; directional residual ≤ 0.013 vs IV error 0.049 (A7 §4.3–4.4); FR §2.3 median 0.0 % |
| H4 (KR-4, M1 on library-modelled regimes) | NL M0+M1 does **not** beat the Xu-2020-style library identifier on family (ii). | Tie or lose | FR §2.3(c): library identifier median 0.0 %, p90 0.2 % excess cost |
| H5 (K2, the only NL-positive-possible cell) | In `case33bw` family (iii), with the label absent or late to the local controller, NL M0+M2 reduces post-event excess cost over oracle **and** violation-minutes in W = 2 h vs the best non-oracle Tier-1 baseline by ≥ Δ_K2 and the absolute floor. | **Tie** written as the prediction; P(win) ≤ 1/3 by reviewer judgement (A6, FR §1.3) | FR §3.2 X3; A7 G1 marginal PASS (1/28 configurations at a_d = 0.10) |
| H6 (stiff feeder) | On MV-rural ×2, all learners tie with X₀ OFO in every family (they cannot see the regime change within the data budget). | Tie (predicted null) | G1 FAIL; dither signature 10–20× below σ_n (A7 §4.2) |
| H7 (closed-loop identification) | An exploration-free estimator in the settled droop loop converges to the controller slope −1/k, not to the plant (an instance of Forssell and Ljung 1999). | Holds (deterministic demonstration) | FR §2.3(b) |

## A3. Testbed (feeders) [FROZEN-CANDIDATE]

### A3.1 Feeders and declarations

| Feeder | Role | Declaration |
|---|---|---|
| `case33bw` (pandapower) | **Primary.** The only feeder where any family passed G1. | 10 MVA base; peak load 3.715 MW. **Author-added, synthetic PV:** 6 units of 0.65 MW at buses 8, 13, 17, 24, 29, 32. Inverter S = 1.1 P_rated = 0.715 MVA; Q_max = 0.44 S = 0.3146 MVAr per unit. Load profile: normalised SimBench MV-rural 2016 aggregate load; PV profile: normalised lv_RES + PV_MV aggregate (A7 §3.1). |
| SimBench `1-MV-rural--0-sw` | **Second feeder, predicted-null cells only** (G1 FAIL in all families). | PV scaling: lv_RES + PV_MV **×2** [PROPOSED; A7 to ratify; ×3 only as a sensitivity row if A8's budget allows]. DER buses 28, 17, 80, 12, 74, 82. Inverter S = 1.1 × scaled PV rating per bus; Q_max = 0.44 S (0.18–0.34 MVAr at ×2). Tie switches: the 6 open loop switches. |
| IEEE-123 (OpenDSS, unbalanced) | Stretch, external validity. Runs only if the core matrix is complete by 2027-04-30 (KR-6). | Certificate checked numerically (vertex pairs, per-phase). No three-phase theorem. |

Why ×2 for MV-rural [PROPOSED]: it is the smallest declared scaling meeting FR2-2's ≥ 1.0 with margin (1.92), it reproduces the FR Gate 2 reference row exactly, and both ×2 and ×3 fail G1 in every family, so a second scaling adds compute but no active cell. Note that ×2 needs 2 of 89 restoration configurations (faults on lines 77, 78 via switch 199) removed from the declared set to fit the hull at ρ̄ ≤ 0.1 (A7 §4.3); they are excluded from the event set.

### A3.2 Testbed share table (FR2-1) [MEASURED, `a1p3/share33.py`, SimBench 1.6.3, numpy 2.4.6, 35,136 quarter-hours of 2016]

| Feeder × scaling | Peak load (MW) | Installed PV, scaled types named | Other generation (MW) | Peak PV / peak load | IBR share of local generation energy, wind = IBR / wind = non-IBR | % steps PV > load | % steps reverse flow (all generation > load) | Annual PV energy / load |
|---|---|---|---|---|---|---|---|---|
| `case33bw`, 6 × 0.65 MW (author-added) | 3.715 | 3.90 MW, synthetic PV | none | **1.05** | 1.00 / 1.00 (PV only) | 7.6 | 7.6 (PV only; losses ignored) | 0.292 |
| MV-rural, lv_RES + PV_MV ×2 | 7.509 | 25.68 MW (lv_RES + PV_MV scaled) | wind 11.40; biomass + hydro 1.32 | **1.92** | 0.93 / 0.32 | 18.9 | 64.2 | 0.534 |
| MV-rural, lv_RES + PV_MV ×3 (sensitivity only) | 7.509 | 38.52 MW | as above | 2.88 | 0.94 / 0.42 | 25.9 | 67.8 | 0.800 |

The MV-rural rows reproduce FR Gate 2 §4.2 exactly (1.92/2.88; 0.93/0.32; 0.94/0.42; 19/26 %; 64/68 %). Both feeders are ≥ 1.0, so "PV-Rich" stands (FR2-2).

### A3.3 AC truth, nominal model, norm [FROZEN-CANDIDATE]
- **AC truth:** fixed-point Z-bus solver on pandapower's Ybus; validated against pandapower NR to ≤ 1e-8 p.u. on every feeder × configuration × operating point used (A7 achieved 5.8·10⁻¹¹ / 1.3·10⁻¹¹; FR1-8). Re-validation is required in the Phase 4 code [PENDING-A8].
- **Sensitivity:** X = ∂|V|/∂Q at the DER buses (6 × 6), from the polar power-flow Jacobian, p.u./MVAr.
- **Nominal X₀:** AC sensitivity, base topology, annual-mean snapshot. ‖X₀‖₂ = 0.1064 (`case33bw`), 0.0179 (MV-rural) p.u./MVAr (A7 §3.2). LinDistFlow is used only as the source of the nominal-model baseline if A6 specifies it so [PENDING-A6].
- **Norm (FR X2, TV11):** every distance and estimator error is ‖·‖₂ (spectral) / ‖X₀‖₂ of the AC nominal. Regularisation is reported normalised: ρ̄ = ρ / ‖X₀‖₂².

## A4. Regime families and cell status [FROZEN-CANDIDATE except where marked]

### A4.1 Family definitions
- **(i) Recurring load/PV regimes:** k-means (n_c = 8) on hourly [total load, total PV] (MV-rural adds wind) from real 2016 profiles; representative = real 15-min snapshot nearest each centroid, plus peak and maximum-reverse-flow snapshots (A7 §3.3). Recurrence measured: 116–735 visits/yr, median dwell 2–6 h (`case33bw`).
- **(ii) Declared tie-switch topologies:** `case33bw` T1–T5 (T5 = Baran–Wu loss-optimal); MV-rural: per-ring loss-minimising branch exchange at peak + all six combined (7).
- **(iii) Post-fault restoration topologies:** single permanent fault on every in-service non-tie line; open it; close **one** tie that re-energises the whole island; admissible only if radial, fully energised, AC-feasible (0.90–1.10 p.u.; MV-rural loading ≤ 100 %) at peak-without-PV and maximum-reverse-flow. Admissible: 28 (`case33bw`), 89 → 87 in the hull (MV-rural ×2). Every event is fault-initiated (FR2-6). The paper does not perform reconfiguration or restoration; it observes the topologies they produce (FR2-6).
- **Mixture regimes (for J_mix):** operating points between family-(i) centroids held out of every method's tuning and library [PROPOSED; A6 to define the generator].

### A4.2 Cell status after G1 (A7) and label observability (FR1-11)

| Feeder | Family | G1 (A7) | Cell status | Regime label: observable/unobservable — to whom, with source |
|---|---|---|---|---|
| `case33bw` | (i) | FAIL (scale-type) | **Predicted-null cell** (equivalence test) | Observable to the simulator; not needed (no topology change). |
| `case33bw` | (ii) | PASS 5/5 (7 d pooled) | **Active cell**; M1 vs library = predicted null (KR-4) | Operator-known by assumption (declared switching); unobservable to a purely local controller (P3/P4 in A7 §4.5, abstract level). Labelled bank with comms is the comparator. |
| `case33bw` | (iii) | **Marginal PASS** (1/28 at a_d = 0.10, 2 h; 13/28 at a_d = 0.20) | **Optional active cell, pending FR KR-1 ruling** [PENDING-FR] | Unobservable to a purely local controller (no topology channel: A7 P3, P4; accepted problem setting: P5); possibly late at the DMS (P1, P2). **No source gives a latency value**, so latency is swept (X4). Saleh 2019 does not carry this premise (A3 §3.2). |
| MV-rural ×2 | (i), (ii), (iii) | FAIL all | **Predicted-null cells** (or dropped if A8's budget requires; [PENDING-A8]) | as above |

### A4.3 Declared data budgets, excitation and noise [PROPOSED where marked]
- Data budgets (A7): (i), (ii): 7 d pooled multi-visit; (iii): W = 2 h single visit; 24 h reported as an upper-bound sensitivity on restoration-to-repair dwell.
- **Dither amplitude a_d (I-G1-2: freeze before any K2 run).** Proposal: **a_d = 0.10 Q_max primary** for all cells; **a_d = 0.20 Q_max as a pre-registered secondary arm for `case33bw` (iii) only**, with its voltage signature reported (max step 1.4·10⁻² p.u./min at one bus; not checked against EN 50160 flicker limits). Reason: the primary setting must not be chosen because it makes G1 pass; reporting both prevents that. [PENDING-FR, A5]
- Measurement noise σ_n: **2·10⁻³ p.u. primary**; {5·10⁻⁴, 5·10⁻³} secondary (A7 table 4.1).
- Sub-15-min variability: load ±3 % OU (15 min), PV ±10 % OU (5 min) (A7 §3.5), synthetic.
- **Event process for (iii)** [PROPOSED; no cited reliability source found, so swept per X4]: fault events at rate λ_ev ∈ {4, 12, 24} per simulated year (12 primary); faulted line uniform over admissible configurations; restoration-to-repair dwell D_r ∈ {2 h, 24 h} (2 h primary); after repair, return to base topology.
- **Label latency L for the delayed-label bank** [PROPOSED, swept]: L ∈ {0 (= labelled bank with comms), 30 min, 2 h, ∞ (absent)}.
- **First vs repeat tag:** every event and every regime entry is tagged first-occurrence (FWT-type) or repeat (BWT-type) (A3 §3.3).

## A5. Shared controller (identical for every arm) [FROZEN-CANDIDATE; values PENDING-A5/A6]

Interface, fixed for every estimator arm: estimate X̂_t → projection onto the certified set → projected OFO step.

1. Learner output X̂ᴸ_t (any method).
2. **Projection:** X̂_t = Π_𝓗(X̂ᴸ_t), with 𝓗 the convex hull of the declared AC-modelled regime set of the feeder (all three families' vertices), Frobenius-nearest point [PENDING-A6: projection algorithm].
3. **OFO step:** q_{t+1} = Π_Q[q_t − α (X̂_tᵀ(V_t − V_ref) + ρ q_t)], Q the inverter box |q_i| ≤ Q_max,i, V_ref = 1 p.u. at the DER buses (consistent with A5's G2 simulator definitions; no A5 numbers used).
4. Dither d(t) added to the applied q for the arms that need excitation (see §A8.3).

| Parameter | Value | Source |
|---|---|---|
| ρ̄ (certificate) | ρ̄_need = 0.060 for the `case33bw` union of families (A7 §4.3), plus a margin → **[PENDING-A5]** (FR X1 indicated ρ = 0.06 in A5's units at Gate 1) | A5 Prop. CERT |
| ρ̄ (MV-rural ×2) | ρ̄_need = 0.022 after dropping 2 configurations → **[PENDING-A5]** | A5 |
| α (OFO step size; ε in A5 Phase 1) | **[PENDING-A5/A6]** (an α with max vertex-pair ‖I − α(X̂ᵀX + ρI)‖₂ < 1) | A5 |
| Prop. CERT wording (applied tool vs new; 2√ρ margin, tight r*, vertex-pair form vs Chan 2025 / Colombino 2019) | **[PENDING-A5]** (FR1-3) | A5 |

The tuned IEEE-1547-type droop arm does **not** use this controller; it is the classical no-OFO comparator (FR1-7).

## A6. Methods evaluated (Tier-1, FR1-7) [FROZEN-CANDIDATE list; specifications PENDING-A6]

| ID | Method | Role / twin | Label access | Uses offline AC library? | Spec |
|---|---|---|---|---|---|
| B0 | Nominal X₀ OFO (no learning) | Floor of the OFO family | none | no (X₀ only) | [PENDING-A6] |
| B1 | Tuned IEEE-1547-type droop (no OFO) | Classical controller | none | no | [PENDING-A6] |
| B2 | IV-RLS with dither | Classical adaptive | none | no | [PENDING-A6] |
| B3 | Amuda-style RLS with built-in excitation | Prior-art adaptive (Amuda 2026) | none | no | [PENDING-A6] |
| B4 | MFF-RLS | **M0 twin** | none | no | [PENDING-A6] |
| B5 | Xu-2020-style known-library identifier | Realistic rival (KR-4) | none (identifies) | yes, N_b configs | [PENDING-A6] |
| B6 | IMM over the precomputed AC physics bank | Realistic rival | none (identifies) | yes, N_b configs | [PENDING-A6] |
| B7 | Labelled bank with communications | Comparator for any resilience wording (X4, §6.2) | label at L = 0 | yes | [PENDING-A6] |
| B8 | Labelled bank with delayed labels | Same, at L ∈ {30 min, 2 h, ∞} | label at L | yes | [PENDING-A6] |
| B9 | Sparse GP keyed on the same features | **M1 twin** | none | per A6 | [PENDING-A6] |
| B10 | Meta-features + adaptive last layer | **M2 twin** | none | meta-training set, matched | [PENDING-A6] |
| N0 | NL design point, M0 only (multi-level base) | ablation arm | none | per A6 | [PENDING-A6] |
| N1 | NL M0 + M1 (keyed slow memory) | ablation arm | none | per A6 | [PENDING-A6] |
| N2 | NL M0 + M2 (scheduled-reset meta-prior; triggered reset only as a knob) | ablation arm | none | per A6 | [PENDING-A6] |
| N3 | NL M0 + M1 + M2 (full design point) | K2 test arm | none | per A6 | [PENDING-A6] |
| U1 | Oracle-regime bank (true regime label, AC X per regime) | Upper bound; defines excess cost | oracle | yes | [PENDING-A6] |
| U2 | True X (AC Jacobian at every tick) | Upper bound; G2 ceiling | oracle | n/a | [PENDING-A6] |

- Multi-level NL arms: update periods τ_ℓ, chunk lengths C_ℓ, step sizes η_ℓ, retention β_ℓ; when learning levels share a tick, the joint implicit update with common retention (A5 §3.4 (i)) or the cascade (ii) is used (I-021). The heterogeneous joint update is conjecture K3-L and is not claimed. Derived from first principles, never transcribed from the reference paper (I-004) [PENDING-A6].
- **Count conflict (flag):** FR1-7 lists 13 non-NL arms; with 4 NL arms that is 17, against X7's indicative "≤ 12 Tier-1 methods including 4 NL arms". B8 multiplies by the latency sweep. A8 must size it; my proposal is in §B Issue 2.
- Main text shows ≤ 8 methods (X7); the rest go to supplementary tables. Which 8 is fixed here, before results [PROPOSED]: B0, B1, B2, B5, B7, B9 or B10 (the better on tuning schedules), N3, U1.
- Tier 2 (A4's full list) runs only after the core matrix and never enters KR-3 (KR-3).

## A7. Matched-budget rule [FROZEN-CANDIDATE]

For every pair of compared learning arms, within a feeder:

1. **State:** persistent floats (estimates, covariances, memories, keys, bank entries, GP inducing points, meta-parameters) within **±5 %** of the K2 test arm N3.
2. **Updates:** parameter-update operations per tick, averaged over the run (floating-point operations counted by the A8 instrumented counter), within **±5 %**. Update periods τ_ℓ are part of this count.
3. **Offline configurations:** the number of AC-modelled configurations a method uses **for estimation** (library size N_b, meta-training regimes), within **±5 %** — or exactly equal when the count is small (≤ 20). The certified hull used by the shared projection is architectural and is **not** counted for any arm.
4. **Data:** identical measurement stream (same CRN seed): V at DER buses, applied q, PV injection p_PV, dither d; no arm receives AC truth, regime labels or future data beyond its row in §A6.
5. **Tuning:** an equal number of tuning trials T_tune per arm [PROPOSED: T_tune = 30, random search over A6's ranges], run **only on tuning schedule draws disjoint from the evaluation draws**; the configuration selected on tuning draws is frozen before evaluation.
6. **Exempt:** U1, U2 (upper bounds) and B0, B1 (no learned state). They are reported, never budget-matched.
7. **Mismatch handling:** if an arm cannot be brought within ±5 % on (1)–(3), it is reported with its actual budget and excluded from the K2 comparator set; it is never silently re-scaled.

**Budget numbers for `case33bw`** (floats, updates/tick, offline configurations, tuning trials, ±5 % check per arm): **[PENDING-A6]** (A6 is computing them in parallel).

## A8. Seeds, schedules, common random numbers [FROZEN-CANDIDATE; implementation PENDING-A8]

### A8.1 Counts
- **Seeds:** ≥ 10 replicate seeds per (cell, schedule draw).
- **Schedule draws:** ≥ 3 evaluation draws per cell (event times, faulted lines, regime sequence, mixture points); **plus ≥ 3 disjoint tuning draws** never used for evaluation.
- Recommended, if A8's budget allows: 5 evaluation draws (see the statistics caveat in §A10.4).

### A8.2 Common random numbers
- One seed fixes the full exogenous realisation: OU load/PV variability, measurement noise, dither sequence, event process. Every arm in a (cell, draw, seed) triple sees the **same** realisation. Paired differences are taken on these triples.
- Seed scheme (e.g. a hash of feeder, family, draw, replicate) and the numba/BLAS determinism rules: [PENDING-A8].

### A8.3 Dither across arms [PROPOSED]
- The same d(t) realisation (a_d per §A4.3) is applied in **every** OFO-based arm, including B0, B5, B6, B7/B8, U1 and U2, so trajectories differ only through X̂. B3 replaces it with its built-in excitation at matched RMS amplitude.
- A secondary run of B0, B5, B6, U1, U2 without dither reports the cost of probing (violation-minutes and excess cost attributable to d).

## A9. Metrics (unified table; FR1-9, TV12, A3 GEM mapping) [FROZEN-CANDIDATE]

**Definitions.** Ticks t of Δt = 1 min. Per-tick cost on AC truth: c(t) = ½ Σ_{i∈DER} (V_i(t) − 1)² + ½ ρ ‖q(t)‖². Per-tick violation: v(t) = Σ_{i∈all buses} max(0, |V_i(t) − 1| − 0.05) (band 0.95–1.05 p.u. [PROPOSED, declared; not sourced to a standard in this session]). U1 superscript "orc"; no-control (q ≡ 0, no dither) superscript "nc". Event or entry e at time t_e; window W = 2 h. All excess costs are paired on the same CRN triple.

| # | Metric | Symbol | Definition | Tier | GEM analogue (A3 §3.3) |
|---|---|---|---|---|---|
| P1 | Violation-minutes during adaptation | VM_W | Σ over e of #{t ∈ [t_e, t_e+W) : max_i dev_i(t) > 0}, per event/entry | **Primary** | none |
| P2 | Violation integral during adaptation | VI_W | Σ_e Σ_{t∈W_e} v(t) Δt (p.u.·min) | **Primary** | none |
| P3 | Post-event transient excess cost | J_post | mean over (iii) events of Σ_{t∈W_e} (c(t) − c^orc(t)) / J^nc_W | **Primary** | first event: FWT; repeat: BWT |
| P4 | Excess cost over oracle (whole run) | J_exc | (Σ_t c − Σ_t c^orc) / Σ_t c^nc, in % | **Primary** | ACC (sign-flipped) |
| P5 | Compute per step | κ | flops and wall-time per tick (median, p99), single thread | **Primary** | CPU time (GEM Table 1) |
| P6 | Certificate breaches / sustained oscillation | n_br | count of ticks with X̂ ∉ 𝓗 after projection, or q-trajectory non-contraction for ≥ 30 consecutive ticks [PROPOSED detector] | Safety (KR-5) | none |
| S1 | Revisit recovery cost | J_rev | mean over re-entries e (repeat visits) of Σ_{t∈W_e}(c − c^orc) / J^nc_W | Secondary | BWT (closed loop) |
| S2 | Revisit latency | T_ε | min τ ≥ 0 s.t. the 15-min trailing mean c̄(t_e+τ) ≤ (1+ε) c̄^orc(t_e+τ) + κ_abs; ε = 0.10; κ_abs = 0.1 % of mean per-tick c^nc [PROPOSED, avoids division by ~0]; censored at min(W, visit end), censored fraction reported; on closed-loop cost (A7 amendment) | Secondary | learning curves |
| S3 | Mixture cost | J_mix | J_rev evaluated on held-out mixture regimes (family i) | Secondary (predicted null) | FWT |
| S4 | Steady-state cost | J_ss | mean c over the last 50 % of each visit; non-inferiority margin 5 % vs best Tier-1 | Secondary | ACC |
| D1 | Estimator error probe | E_{e,j} | ‖X̂(end of visit e) − X_j‖₂ / ‖X₀‖₂ vs every regime j's AC truth | Diagnostic [PENDING-A9/FR: diagnostic or frozen secondary] | R matrix |
| D2 | Estimator BWT / FWT | BWT_est, FWT_est | as A3 §3.3 (a) | Diagnostic | BWT / FWT |
| D3 | K0 excitation audit | λ_min/λ_max, IV error, dither signature | per 1-h window, as A7 §3.5 | Diagnostic | none |

Primary-metric ranking follows FR1-9: violation metrics and post-event cost first; mean revisit cost is secondary (FR §2.3(c)).

## A10. K0 / K2 definitions and statistics [FROZEN-CANDIDATE; numbers PENDING-A5]

### A10.1 K0 (identifiability / regime gate, per cell)
A cell is **K0-active** iff at least one configuration has a directional residual min_c ‖X_k − c X_ref‖₂/‖X₀‖₂ greater than the pooled IV error at σ_n = 2·10⁻³ and the declared a_d and data budget, inside a hull certified at ρ̄ ≤ 0.1 (FR1-5, KR-1). Status per cell is A7's G1 result (§A4.2). K0-inactive cells run only as predicted-null cells.

### A10.2 K2 (value of the NL design point; FR §3.2 X8, verbatim intent)
- **Endpoint pair:** (a) excess cost over U1 — J_post in family (iii), J_exc in (i)/(ii); (b) VM_W.
- **Comparator:** the best non-oracle Tier-1 arm **whose information set does not exceed the cell's label observability**: in label-unobservable cells, B7 (labelled with comms) is excluded from the comparator set and reported as a reference row; B8 enters at the cell's latency. "Best" is chosen **on the tuning draws** by the primary endpoint, before evaluation (no winner's-curse selection on evaluation data) [PROPOSED].
- **Win** (all must hold, Holm-adjusted): relative reduction of (a) ≥ **Δ_K2**; absolute reduction of (a) ≥ **0.5 % of the no-control cost**; reduction of (b) ≥ **1 violation-minute per event or revisit**; 95 % CIs of both differences exclude 0 in favour of N3.
  - Interpretation flag: I read X8's absolute floor as requiring **both** cost and VM reductions (strict). A5/A7 must ratify or relax.
- **Tie:** TOST equivalence on (a) at **±Δ_K2/2** (relative), significance level 0.05 per side (90 % CI inside the margin), Holm-adjusted across the equivalence family.
- **Lose:** CI of (a) or (b) excludes 0 against N3.
- **Inconclusive:** none of the above; reported as such, never as a tie.
- **Values:** Δ_K2 = 15 % relative and the floor above are the Gate 1 values; A5's G2 may propose revised values from the ceilings → **[PENDING-A5]**. Any revision must be frozen before the first K2 run.
- **Mechanism credit (KR-3):** M1 credited only if the CI of (N1 − N0) and of (N3 − N2) both exclude 0 in favour; M2 likewise with (N2 − N0) and (N3 − N1). Otherwise the mechanism is not claimed.

### A10.3 Statistical procedure
- **Unit:** one closed-loop run = (cell, evaluation draw, seed). Per-run metric aggregated over events/entries in the run.
- **Paired difference:** Δ = m(N3) − m(comparator) on the same CRN triple; relative effects as the ratio of means.
- **CI:** hierarchical bootstrap, B = 10,000 resamples: resample draws, then seeds within draws; percentile 95 % CI (BCa as a sensitivity check).
- **Multiplicity (Holm):** three separate families, fixed now: F1 = K2 win tests (active cells × 2 endpoints); F2 = equivalence tests (all cells where a tie is predicted); F3 = mechanism ablations (4 contrasts × active cells). G2 ceilings and descriptive comparisons are not tested.
- **Missing or failed runs:** solver non-convergence or a crash is counted and reported per arm; the run is re-executed once with the same seed; never silently dropped; never outlier-trimmed.

### A10.4 Statistical caveat (to resolve before freeze)
With only 3 evaluation draws, the top level of the hierarchical bootstrap has 3 clusters, so draw-level resampling is degenerate (27 distinct resamples) and CIs will be anti-conservative or unstable. Options: (a) ≥ 5 draws; (b) treat draws as fixed strata and bootstrap seeds within strata, stating that inference is conditional on the drawn schedules. **I recommend (a) if A8's budget allows, else (b) declared explicitly** [PENDING-A8, FR].

### A10.5 Power
Minimum detectable effect at ≥ 10 seeds × ≥ 3 draws depends on run-to-run variance of J_post and VM_W, which A5's G2 pilots will give [PENDING-A5]. If the MDE exceeds Δ_K2/2, equivalence cannot be shown, and "inconclusive" must be the reported outcome for that cell.

## A11. Outcome table with predicted outcomes (written before any K2 run) [FROZEN-CANDIDATE]

Prediction codes: **W** win, **T** tie (TOST), **L** lose, n/a. Comparator = best non-oracle Tier-1 arm within the cell's information set (§A10.2) unless named.

| # | Feeder | Family | Contrast | Endpoint | Predicted | Reason |
|---|---|---|---|---|---|---|
| C1 | `case33bw` | (i) | N3 vs best Tier-1 | J_exc, VM_W | **T** | Scale-type; no memory value (H3) |
| C2 | `case33bw` | (i) | N1 vs N0 (M1) | J_exc | **T** | as C1 |
| C3 | `case33bw` | (ii) | N3 vs best Tier-1 (B5/B6 expected best) | J_exc, VM_W | **T or L** (written: **T**) | Library recovers the value (H4) |
| C4 | `case33bw` | (ii) | N1 vs B5 (KR-4) | J_exc | **T or L**; a W triggers a leakage/budget audit before any claim | KR-4 |
| C5 | `case33bw` | (iii) [PENDING-FR] | N3 vs best Tier-1, label absent | J_post, VM_W | **T** (P(W) ≤ 1/3) | H5 |
| C6 | `case33bw` | (iii) [PENDING-FR] | N2 vs N0 (M2) | J_post | **T** (only cell where W is possible) | H5 |
| C7 | `case33bw` | (iii) [PENDING-FR] | N3 vs B7 (labelled with comms) | J_post, VM_W | **L** | Comms gives the label at L = 0 |
| C8 | `case33bw` | (iii) [PENDING-FR] | N3 vs B8 at L ∈ {30 min, 2 h} | J_post | **T** | — |
| C9 | MV-rural ×2 | (i), (ii), (iii) | N3 vs best Tier-1 | J_exc / J_post, VM_W | **T** | G1 FAIL; learner cannot see the change (H6) |
| C10 | both | all | every learner vs B0 (X₀) | J_exc | **T** in (i); **W for B5/B6** in (ii)/(iii) on p90, **T** on median (`case33bw`) | FR §2.3(c) |
| C11 | both | all | every projected arm | n_br | 0 breaches (H1) | Prop. CERT |
| C12 | `case33bw` | settled droop loop | exploration-free LS slope | −1/k | reproduces −1/k (H7) | FR §2.3(b) |
| C13 | both | all | G2 ceilings (U2 vs best no-learning; library vs nominal) | mean, p90, VM_W | reported, not tested [PENDING-A5 values] | FR1-6 |

**KR-2 overlay:** any cell whose G2 ceiling is below Δ_K2 and the floor becomes predicted-null automatically, whatever is written above [PENDING-A5].

## A12. Kill / redirect rules (restated from FR §5, with dates and current status)

| ID | Trigger | Action | Status on 2026-12-18 |
|---|---|---|---|
| KR-1 | G1 fails for family (iii): no post-event configuration with directional distance > pooled IV error at σ_n = 2·10⁻³ inside the hull at ρ ≤ 0.1, **or** no citable premise for label latency to the local controller | Drop resilience/reconfiguration/restoration from title, abstract, claims; keep families (i)–(ii); report the failure | **A7: triggered on MV-rural; marginal on `case33bw` (1/28); latency premise unmet as written.** A7 recommends KR-1 triggered, title FR-A. **FR ruling pending (I-033)** [PENDING-FR]. |
| KR-2 | G2 ceiling below Δ_K2 and the floor in a cell | Cell runs as predicted-null; ceiling reported | [PENDING-A5] |
| KR-3 | N3 loses to or ties the best Tier-1 twin in every pre-registered cell | NL contribution killed; Tier 2 cannot rescue it; report null with TOST; mechanism credited only if its ablation CI excludes 0 | Not yet testable (after freeze) |
| KR-4 | M1 on library-modelled regimes | Predicted null vs Xu-type identifier; a win triggers a leakage/budget audit first | Pre-registered (C4) |
| KR-5 | Sustained oscillation or certificate breach in a projected learner | Stop and audit; every violation by the certified architecture reported, never filtered | Pre-registered (P6) |
| KR-6 | Time box | G1 + G2 results by **2027-02-12**; pre-registration frozen (SHA-256 in DECISION_LOG) by **2027-02-26**; core matrix ≤ 150 CPU-h done by **2027-04-30** (IEEE-123 only if this holds); draft by **2027-05-31**; audit/QA/FR by **2027-06-25**, then HOD; SI deadline **2027-07-15**. G1/G2 slipping past 2027-02-26 drops family (iii) as in KR-1 | G1 done 2026-12-18 (A7); G2 running (A5) |

Not a kill: a null K2. The direction fails (back to Phase 1) only if AC truth cannot be validated or the core matrix cannot run within ≤ 150 CPU-h plus the workstation.

## A13. Slots filled by parallel wave-2 work

| Slot | Owner | Content to insert before freeze |
|---|---|---|
| S-A6 | A6 (`A6_method_specification.md`) | Pseudocode, equations, state size, per-step cost, data, hyperparameters and tuning ranges for B0–B10, N0–N3, U1, U2; budget table for `case33bw`; projection algorithm; NL τ_ℓ, C_ℓ, η_ℓ, β_ℓ; mixture generator |
| S-A8 | A8 (`A8_software_architecture_and_runplan.md`) | Core run matrix ≤ 150 CPU-h (cells × arms × seeds × draws × horizon); seed scheme; determinism; software versions; container vs workstation split; solver re-validation protocol; result schema |
| S-A9 | A9 (`A9_figures_tables_plan.md`) | Frozen figure/table set (Gate 1 proposal: F-audit, F-K0, F-ceiling, F-phase diagram, F-safety, F-compute), each with the hypothesis it serves and how a null looks |
| S-A5 | A5 (`A5_G2_value_gate_and_CERT.md`, running) | G2 ceilings (mean, p90, VM_W, W = 2 h) per cell; Δ_K2 and floor values; Prop. CERT wording; ρ̄ and ε per feeder; run-to-run variance for §A10.5 |
| S-FR | FR | KR-1 ruling (family iii in or out); a_d primary; Tier-1 count vs ≤ 12 |

## A14. Deviations policy
After freezing, any change is an **amendment**: dated, reasoned, logged in DECISION_LOG with the new SHA-256, made before the affected K2 results are seen, and reported in the paper's Methods and supplementary material. Any analysis not listed here is labelled exploratory in the paper.

## A15. Notation and terms (FR1-11, A9 glossary)
Δ_K2 (K2 threshold); a_d (dither amplitude, fraction of Q_max); w(t) (exogenous disturbance); N_b (bank or library size); n_c (number of clusters); s_v (variation scale); X, X̂, X₀ (true, estimated, nominal sensitivity); ‖·‖₂/‖X₀‖₂ (the only reference norm); ρ, ρ̄ = ρ/‖X₀‖₂²; α (OFO step size; written ε in A5 Phase 1, renamed here [PROPOSED] because ε is the T_ε tolerance); learning level ℓ with update period τ_ℓ, chunk length C_ℓ, step size η_ℓ, retention β_ℓ; K = number of learning levels; K0/K2 test IDs; M0/M1/M2 mechanisms (named in words in the manuscript); "regime label observable/unobservable (to whom, with source)". Terms: OFO (not FO); SIL (never HIL); "stability-certified" (never "Safe" for the certificate); "PV-rich" (not "inverter-dominated"); "update period" (never "frequency" for an update rate).

## A16. Freeze checklist

| # | FR1-4 item | Section | Status |
|---|---|---|---|
| 1 | Feeders and regime families | §A3, §A4 | Drafted; MV-rural scaling ×2 and family (iii) [PENDING-FR/A7] |
| 2 | Metrics table (J_rev / J_mix / T_ε / violation-minutes unified) | §A9 | Drafted; estimator BWT/FWT status [PENDING-A9/FR] |
| 3 | K0/K2 definitions | §A10 | Drafted; values [PENDING-A5]; strict-floor reading to ratify |
| 4 | Tier-1 list | §A6 | Drafted; count conflict to resolve; specs [PENDING-A6] |
| 5 | Matched-budget rule | §A7 | Drafted; numbers [PENDING-A6]; T_tune = 30 proposed |
| 6 | Seeds (≥ 10, CRN) and draws (≥ 3) | §A8 | Drafted; 3-draw caveat; implementation [PENDING-A8] |
| 7 | Shared figure/table set | §A13 S-A9 | [PENDING-A9] |
| 8 | Outcome table with predictions | §A11 | Drafted |
| 9 | Ratification | — | A5, A7 (FR1-4); then FR Gate 3 |
| 10 | SHA-256 in DECISION_LOG | — | Orchestrator, at freeze (by 2027-02-26) |

---

# PART B — REPORT

## B1. Purpose
Draft the FR1-4 pre-registration skeleton for A5/A7 ratification and Gate 3, using A7's G1 and A3's metric mapping, and leave clean slots for A5, A6, A8 and A9.

## B2. Inputs
`docs/PHASE3_BRIEF.md`, `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`; `phase1/FR_gate1_decision.md` (full); `phase2/FR_gate2_decision.md` (§1–§6); `phase3/A7_G1_regime_gate.md` (full); `phase3/A3_bibliography_and_protocol.md` (full); `phase1/A4_gate1_hypotheses_novelty.md` (metric definitions); `phase1/gate1/A9_gate1_review.md` (§2.2–2.3, TV1–TV14); `phase1/gate1/A6_gate1_review.md` and `A7_gate1_review.md` (floor and T_ε lines); `phase1/A5_identifiability_stability.md` (B1–B4, OFO form); `DECISION_LOG.md` (D-007–D-011); `ISSUE_TRACKER.md` (I-030–I-033). A5's G2 report did not exist when I wrote this; I read only A5's in-progress simulator **definitions** (cost and violation formulas in `a5p3/code/sim.py`) to keep metric definitions consistent, and took **no numbers** from it.

## B3. Method
- Restated every FR1-4 item as freeze-ready text; marked my own design choices [PROPOSED].
- One pilot: the FR2-1 testbed share table (`a1p3/share33.py`, `a7/venv_grid`, SimBench 1.6.3, `python -I`). It reproduces the FR Gate 2 MV-rural rows exactly and adds the `case33bw` row under A7's PV declaration (peak PV/peak load 1.050; PV > load in 7.6 % of steps; PV energy/load 0.292).

## B4. Results / verdict
The draft covers all FR1-4 items. Ready to freeze as written: study identity, hypotheses H1–H7, testbed and share table, family definitions, controller interface, Tier-1 list, matched-budget rule, CRN, metrics table, K0/K2 logic, statistics procedure, outcome table, KR table, deviations policy and notation. Blocked by other agents: G2 values and Δ_K2/floor (A5), method specifications and budget numbers (A6), run matrix and seeds (A8), figure set (A9), KR-1 ruling (FR). Estimated completeness of the frozen document: about 70 %; the rest is the parallel slots.

## Issues identified
1. **KR-1 unresolved (I-033).** Cells C5–C8 depend on FR's ruling. If KR-1 is triggered with no `case33bw`-only cell, H5 disappears and **no cell is left where the NL design point can win** (every remaining cell is predicted T or L). That is consistent with C-O2R, but the abstract must then say plainly that the NL arm was tested only in predicted-null cells.
2. **Arm count vs compute.** FR1-7 + 4 NL arms = 17 arms (more with the B8 latency sweep), against X7's indicative ≤ 12. Proposal: count U1, U2, B0 as non-tuned references (cheap, no tuning trials); run B8 only in family (iii) at L ∈ {30 min, 2 h}; drop MV-rural ×3 entirely. A8 to size.
3. **Three schedule draws make the top bootstrap level degenerate** (§A10.4). Needs ≥ 5 draws or a declared stratified bootstrap.
4. **Strict vs loose reading of the K2 absolute floor** (cost AND violation-minutes). I drafted the strict reading.
5. **Dither a_d must be frozen now** (I-G1-2): the `case33bw` (iii) G1 pass depends on it. I propose 0.10 primary and 0.20 as a declared secondary arm.
6. **Unsourced declared values:** the voltage band 0.95–1.05 p.u., the event rate λ_ev, the dwell D_r and the latency L have no cited source in this session. They are declared and swept, and must be presented as such.

7. **Symbol clash ε** (TV-type): A5 uses ε for the OFO step size, while T_ε uses ε = 0.10 as a tolerance. I renamed the OFO step size α [PROPOSED]; A9 to confirm in the notation freeze.

## Open questions
1. FR: KR-1 — is family (iii) kept as a `case33bw`-only cell (label unobservable to the local controller, latency swept)?
2. A5/A7: ratify the strict K2 floor reading, the comparator information-set rule, and "best comparator chosen on tuning draws".
3. A8/FR: 3 vs 5 evaluation draws; T_tune = 30.
4. A9/FR: are estimator BWT/FWT (D1, D2) frozen secondary metrics or diagnostics?
5. A7: ratify MV-rural ×2 as the only MV-rural scaling in the core matrix.

## What I could not do
- Insert A5's G2 numbers, Δ_K2 revision or Prop. CERT wording: A5's report did not exist when this draft was written.
- Insert A6 budget numbers or A8 run-matrix numbers: written in parallel.
- Source the voltage band, event rates or label latency from a standard (IEEE Xplore waived, D-006).

## Sources consulted
- Project reports listed in §B2 (no external references were added; every cited paper is as verified in A3's master CSV or A7 §4.5).
- Pilot evidence: `/tmp/claude-0/s/127954732872/scratchpad/a1p3/share33.py` and `share33.out` [MEASURED; SimBench data fetched at runtime, ODbL, not redistributed].
