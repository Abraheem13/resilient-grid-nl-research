# A1 — Pre-registration document, DRAFT v2 (P3-T06; FR1-4; FR interim rulings R1–R7, D-013)

| Field | Value |
|---|---|
| Agent | A1, Principal Research Scientist |
| Date | 2026-12-22 (task prompt dated 2026-12-19) |
| Task | Phase 3 wave 3, section "A1 — Pre-registration v2" (`AGENT_REPORTS/_prompts/2026-12-19_phase3_wave3.md`) |
| Supersedes | `A1_preregistration_draft.md` (v0.1, 2026-12-18), which is kept unchanged as the record |
| Binding inputs | `FR_phase3_interim_rulings.md` R1–R7 (D-013, binding); D-014 (WSL2 approved by the user); `docs/PHASE3_BRIEF.md` (X₀ line amended per R3) |
| Also read | `A10_phase3_early_review.md`; `A5_G2_value_gate_and_CERT.md`; `A6_method_specification.md`; `A7_G1_regime_gate.md` (§3); `A8_software_architecture_and_runplan.md`; `A9_figures_tables_plan.md`; `ISSUE_TRACKER.md` I-033…I-038; `DECISION_LOG.md` D-009…D-014 |
| Status | **PARTIAL by design.** Every FR R1–R7 edit for A1 is applied (checklist in §B2). The only open slots are values that A5 is still producing; they are marked **[SLOT-A5-n]** and listed in §A17. No number is invented for any slot. |
| Not | This is **not** the frozen version. Freeze = A5 + A7 ratification, FR Gate 3, HOD approval, SHA-256 in DECISION_LOG, by **2027-02-26** (KR-6). |
| HOD status | **PENDING HOD APPROVAL** (this draft is not approved by anyone). |

**Tags.** [FROZEN-CANDIDATE] text proposed for freezing as written. [RULED] text fixed by an FR ruling (cited). [PROPOSED] my design choice, needs A5/A7 ratification. [FACT] from a named report. **[SLOT-A5-n]** value still being produced by A5. Numbers quoted from A5's G2 v1 are labelled "G2 v1": they were measured without dither, without OU variability, without projection and with PV ratio 1.000 (A5 §5), and they are superseded by the re-run [SLOT-A5-3] wherever the re-run exists.

**How to read this file.** Part A (§A1–§A18) is the pre-registration document, written so that it can be lifted out and frozen. §A16 is the ID/symbol reconciliation across A6, A8 and A9. §A17 is the one-page freeze checklist. Part B is my report.

---

# PART A — PRE-REGISTRATION DOCUMENT (draft v2)

## A1. Study identity [RULED: R1, R2]

| Item | Entry |
|---|---|
| Title (final, FR interim ruling R1) | **FR-A: "Benchmarking Adaptive Sensitivity Learning for Stability-Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes"** (D-011, user "Keep FR-A"). FR-A-R and FR-A-Rr are withdrawn (KR-1 triggered). The user may still choose FR-B or FR-C from the Gate 2 shortlist. |
| Venue | Energies (MDPI), Special Issue "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management" (D-007). Quality bar: Scopus CiteScore Q1 as reported by MDPI (D-008). |
| SI framing [RULED: R1-4] | Title, abstract and keywords carry **no** "resilience", "reconfiguration" or "restoration" (KR-1). The SI link rests on safe/trustworthy learning, physics-informed/hybrid AI (an AC physics bank inside a certified projection), voltage stability and adaptive control of PV-rich networks. Results and Discussion **may** report the post-fault restoration cell 33-iii as a measured negative result. The cover letter may state factually that post-fault restoration topologies were tested and found below the value floor. "Improves resilience" is forbidden (FR §6.2). |
| Direction | C-O2R (D-009): an outcome-neutral, pre-registered benchmark of adaptive sensitivity estimators that feed one fixed, learner-independent, stability-certified projected OFO Volt/VAR controller. |
| Validation level | SIL, quasi-static (1-min ticks), simulation only. No HIL, no real-time claim. |
| Real / synthetic | Real: exogenous load and PV profiles (SimBench `1-MV-rural--0-sw`, 2016). Synthetic and declared: `case33bw` PV placement, sub-15-min variability, measurement noise, switching and event schedules, label latency, voltage band (FR2-5; A10 m-8). |
| **Primary contribution** [RULED: R2, verbatim] | "One primary contribution: a pre-registered, gated evaluation protocol and benchmark for adaptive sensitivity estimation feeding one fixed, learner-independent, stability-certified projected OFO Volt/VAR controller, in which an identifiability gate (G1) and a value-of-information gate (G2) are computed and reported before any learner is evaluated. The pre-registered principal finding is a quantified, physically explained null: on the tested PV-rich radial feeders, perfect sensitivity knowledge is worth at most **[SLOT-A5-3: X] % (CI)** of the no-control cost after topology changes and 0 violation-minutes, because (a) recurring load/PV regimes are scale-type, (b) the certified closed loop is only second-order sensitive to model error, (c) a no-learning AC library identifier recovers most topology value, and (d) residual violations at high PV are reactive-capacity-limited. The NL-derived design point and its classical twins are evaluated as pre-registered methods inside this protocol." |
| What is predicted | No AI "improvement" is predicted anywhere. Every cell is predicted null or tie from the G2 ceilings **before any learner runs**; the single sub-cell where a win is arithmetically possible (33-ii-T5) is also predicted T (§A11). A null K2 is a reported result, not a kill. |
| Prior expectation [RULED: R6] | The null is expected **in principle** from OFO robustness theory and experiment (Colombino et al. 2019/2020; Ortmann et al. 2020; Hauswirth et al. 2024; Zagorowska & Imsland 2025; Chan et al. 2025; He et al. 2026; reconciled with Picallo et al. 2022). The pre-registered question is its **size**, under recurring and topology regimes, with matched budgets and gates. |

## A2. Research questions and pre-registered hypotheses [RULED: R1, R2, R6; additions marked]

All hypotheses are stated with their predicted direction **before** any K2 run. Each maps to outcome rows OC-n (§A11).

| ID | Hypothesis (falsifiable form) | Predicted | Basis | OC |
|---|---|---|---|---|
| H1 (safety) | (a) With every estimate projected onto 𝓗, no run shows a certificate breach or sustained oscillation (KR-5). (b) **Violation-minutes are non-inferior** to B0 for every certified arm (upper 95 % CI of ΔVM ≤ +1 VM per event/revisit). Violation-minutes are reported for every arm and are not guaranteed to be 0. | Holds | Prop. CERT, **conditional on A5's frozen certificate (I-037, [SLOT-A5-1])**; G2 v1: VM = 0 for every certified method on `case33bw` (A5 §4.2) | OC-9, OC-10 |
| H2 (ceilings bound gains) | In every cell, the measured gain of the best learner over the best no-learning baseline does not exceed the G2 ceiling beyond its CI. **Note (R6):** the null is expected in principle from OFO robustness theory (§A1 list); the pre-registered question is its size. | Holds | Definition of the ceiling (FR1-6) | OC-13 (and all K2 rows) |
| H3 (33-i, scale-type) | In 33-i every learner **ties** (TOST, §A10.2) with B0 and with the best Tier-1 arm on J_exc. | T | G1 FAIL (directional residual ≤ 0.013 vs IV error 0.049, A7); G2 v1 ceiling −0.02 % J_nc | OC-1 |
| H4 (KR-4, 33-ii) | N1 (M0 + M1) does **not** beat B5 (Xu-style library identifier) on J_exc in 33-ii. | T or L | G2 v1: no-learning identifiers capture 86 % of the topology value (1.99 of 2.30 % J_nc) | OC-4 |
| **H5 (33-ii-T5)** [RULED: R2] | 33-ii restricted to T5 windows: N3 vs the best label-free Tier-1 arm, J_exc in W; VM non-inferior. **Predicted T.** It is the only eligible sub-cell (K0-active ∧ KR-2 mean ceiling ≥ 0.5 % J_nc). A win is arithmetically possible only if N3 recovers more than half of the T5 gap to U1. | **T** (written) | G1 PASS 5/5 (A7); G2 v1 T5 mean 0.93 %, p90 2.06 %; eligibility to be re-confirmed under K2 conditions [SLOT-A5-3] | OC-3 |
| H6 (MV-mix, stiff feeder) | On MV-rural ×2 (one merged year), all learners tie with the best Tier-1 arm of set R in every family-tagged window. | T | G1 FAIL in all families; dither signature 10–20× below σ_n (A7 §4.2); MV-rural G2 [SLOT-A5-2] | OC-8 |
| H7 (closed-loop identification) | An exploration-free LS estimator in the settled droop loop converges to the controller slope −1/k_q, not to the plant (an instance of Forssell & Ljung 1999). | Holds (deterministic demonstration) | FR §2.3(b) | OC-12 |
| **H8 (feeder screen)** [RULED: R2] | Every G-screen candidate feeder (§A4.4) has its G1 and G2 computed and reported, pass or fail. A feeder enters the K2 matrix **only** by the frozen rule (some family K0-active ∧ G2 mean ceiling ≥ 0.5 % J_nc). The denominator is always reported. | Reported (no direction) | R2, A10 S3 | (Tab. 3 rows; adds a cell only by rule) |
| **H9 (identifiability law)** [RULED: R2] | The pooled IV estimator error scales as σ_n/(a_d √N). Feeder stiffness (dither voltage signature vs σ_n) decides whether any learner can see a regime change within the declared data budget; this is the screening rule of H8. | Holds | A7 §4.1–4.2 (measured scaling); FR R1 check | (Fig. 3–4) |
| H10 (33-iii, predicted null) [PROPOSED, A1 addition] | In 33-iii (label unobservable to the local controller; KR-1 triggered), N3 ties with the best label-free Tier-1 arm of its arm set on J_post; VM non-inferior. The value of a prompt label (B8 vs B7) is reported descriptively. | T | G2 v1 ceiling 0.16 % [0.12, 0.20]; 30-min label delay costs 0.15 % (A5 §4.2) | OC-6, OC-7 |
| H11 (classical value of information) [PROPOSED, A1 addition] | The classical, non-AI value is positive and measurable: B6 and B7 beat B0 on J_exc in 33-ii; certified B0 beats droop B1 on J_exc and VM. | W (B6/B7 vs B0 in 33-ii; B0 vs B1) | G2 v1 step 2: 2.30 % J_nc mean (ii); droop G2 row [SLOT-A5-3] | OC-11 |

H10 and H11 are my additions so that every OC row of FR's table maps to a hypothesis; they introduce no new contrast beyond FR's OC-6, OC-7 and OC-11. "P(win) ≤ 1/3" (v0.1 H5) is deleted (R2).

## A3. Testbed [FROZEN-CANDIDATE; RULED: R3, R5]

### A3.1 Feeders and declarations

| Feeder | Role | Declaration |
|---|---|---|
| `case33bw` (pandapower) | **Primary.** The only feeder with a K0-active family. | 10-MVA base; peak load 3.715 MW. **Author-added, synthetic PV:** 6 units × 0.65 MW at buses 8, 13, 17, 24, 29, 32, all driven by **one aggregate SimBench PV shape** (A7 layout; **peak PV / peak load = 1.05**; R3 rejects A5's six-shape layout at 1.000, which sits on the FR2-2 boundary). Inverter S_i = 1.1 × 0.65 = 0.715 MVA. **Q limit (R3): Q_max,i(t) = min(0.44 S_i, √(S_i² − p_i(t)²))**, applied identically in G2 re-runs and K2 runs. Load profile: normalised SimBench MV-rural 2016 aggregate load; PV profile: normalised lv_RES + PV_MV aggregate (A7 §3.1). |
| SimBench `1-MV-rural--0-sw` | **Second feeder: cell MV-mix, one merged predicted-null year, PV ×2** (R5). ×3 only as a supplementary row. | lv_RES + PV_MV scaled ×2 (peak PV / peak load 1.92). DER buses 28, 17, 80, 12, 74, 82. S_i = 1.1 × scaled PV rating; Q limit as above. Tie switches: the 6 open loop switches. 2 of 89 restoration configurations (faults on lines 77, 78 via switch 199) are outside the hull and **dropped from the event set** (R5; A7 §4.3). Controller reference and deadband for this feeder: frozen with A5/A6 (A8 I-A8-4) **[SLOT-A5-2]**. **Eligibility follows the K0 ∧ KR-2 rule; a high MV G2 ceiling alone does not make the cell eligible while K0 is inactive** (R5). |
| G-screen candidates | Admitted only by the §A4.4 rule | SimBench `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw` (R2). |
| IEEE-123 (OpenDSS, unbalanced) | Supplementary stretch; runs only after the core matrix is complete and by 2027-04-30 (KR-6) | Certificate checked numerically (vertex pairs, per phase). No three-phase theorem. |

The six SimBench LV feeders are **excluded a priori**: they have 0 open line switches, so families (ii)/(iii) are undefined there and (i) is scale-type [FACT, FR R2, `fr_r2_cands.log`].

### A3.2 Testbed share table (FR2-1) [FACT: v0.1 §A3.2, `pilot_code/a1p3/share33.py`; unchanged because it already used A7's layout]

| Feeder × scaling | Peak load (MW) | Installed PV | Other generation (MW) | Peak PV / peak load | IBR share of local generation energy, wind = IBR / wind = non-IBR | % steps PV > load | % steps reverse flow | Annual PV energy / load |
|---|---|---|---|---|---|---|---|---|
| `case33bw`, 6 × 0.65 MW (author-added) | 3.715 | 3.90 MW, synthetic | none | **1.05** | 1.00 / 1.00 | 7.6 | 7.6 (losses ignored) | 0.292 |
| MV-rural, lv_RES + PV_MV ×2 (core) | 7.509 | 25.68 MW | wind 11.40; biomass + hydro 1.32 | **1.92** | 0.93 / 0.32 | 18.9 | 64.2 | 0.534 |
| MV-rural ×3 (supplementary row only) | 7.509 | 38.52 MW | as above | 2.88 | 0.94 / 0.42 | 25.9 | 67.8 | 0.800 |

### A3.3 AC truth, nominal model, norm [RULED: R3]
- **AC truth:** fixed-point Z-bus solver on pandapower's Ybus, validated against pandapower NR to ≤ 1e-8 p.u. on every feeder × configuration × operating point used (A8 §3 protocol; A7 5.8·10⁻¹¹ / 1.3·10⁻¹¹; A8 8.4·10⁻¹¹ on 782 `case33bw` checks). Re-validated in the Phase 4 code, including the ±Q_max operating points.
- **Sensitivity:** X = ∂|V|/∂Q at the DER buses (6 × 6), from the polar power-flow Jacobian, p.u./MVAr.
- **Nominal X₀ (R3; PHASE3_BRIEF as amended):** X₀ := AC voltage-magnitude sensitivity ∂|V|/∂Q at the DER buses, **base topology, annual-mean snapshot** of the declared profiles, per feeder × PV scaling. It is the **only** norm reference (every distance, error, Chebyshev radius and ρ̄ = ρ/‖X₀‖₂² in the same units), the **B0 model**, and a **vertex of 𝓗**.
  - ‖X₀‖₂ = **0.1064 p.u./MVAr** (`case33bw`, PV 1.05 layout; = 1.0636 in 10-MVA p.u.) [FACT, A7 §3.2; FR R3 `fr_r3_x0.log`].
  - ‖X₀‖₂ = **0.01786 p.u./MVAr** (MV-rural, **×2**) [FACT, `pilot_code/a7p3/gate.log` line 44; ×3: 0.01784, line 87].
  - **LinDistFlow is not a core arm** and is not the X₀ source. "B0-LDF" may appear only as a supplementary row if time permits (R3).
- **Norm (FR X2, TV11):** every distance and estimator error is ‖·‖₂ (spectral) / ‖X₀‖₂ of the AC nominal. The manuscript reports **ρ̄ only** (A9 N-3); the conversion to A5's 10-MVA units (ρ = 1.13 ρ̄ on `case33bw`) is given once, in Appendix B.
- **Correction carried (R3, A10 K2):** A5's G2 v1 sentence "ρ̄ = 0.073" is wrong in this normalisation; for ρ = 0.1 (10-MVA units) ρ̄ = **0.088**.

## A4. Regime families, cells and gates [FROZEN-CANDIDATE; RULED: R1, R2, R4, R5]

### A4.1 Family definitions
- **(i) Recurring load/PV regimes:** k-means (n_c = 8) on hourly [total load, total PV] (MV-rural adds wind) from real 2016 profiles; representative = the real 15-min snapshot nearest each centroid, plus the peak and maximum-reverse-flow snapshots (A7 §3.3). Recurrence measured: 116–735 visits/yr, median dwell 2–6 h (`case33bw`).
- **(ii) Declared tie-switch topologies:** `case33bw` T1–T5 (T5 = Baran–Wu loss-optimal configuration); MV-rural: per-ring loss-minimising branch exchange at peak, plus all six combined (7).
- **(iii) Post-fault restoration topologies:** single permanent fault on every in-service non-tie line; open it; close **one** tie that re-energises the whole island; admissible only if radial, fully energised and AC-feasible (0.90–1.10 p.u.; MV-rural loading ≤ 100 %) at peak-without-PV and at maximum reverse flow (A7 rule). Admissible: 28 (`case33bw`); 89 → 87 in the event set (MV-rural ×2). Every event is fault-initiated (FR2-6). The paper does not perform reconfiguration or restoration; it observes the topologies they produce.
- **Mixture regimes are not a cell** (R4). J_mix is a secondary metric **inside 33-i**, generated by A6 §7: a mixture visit draws two distinct family-(i) regimes r₁ ≠ r₂ and u ~ U(0.25, 0.75), and rescales the real profile segment so that its visit-mean (load, PV) multipliers equal u·centroid(r₁) + (1 − u)·centroid(r₂). Mixture points never enter the offline episodes, the bank or the tuning draws. A8's cell C4 ("family (iv)") is **deleted** (FR X3 withdrew it).

### A4.2 Cells, status and label observability (FR1-11)

| Cell (A9 ID) | Feeder × family | G1 (A7) | Cell status | Regime label: observable/unobservable — to whom, with source |
|---|---|---|---|---|
| **33-i** | `case33bw` (i) | FAIL (scale-type) | **Predicted-null cell** (equivalence). J_mix windows inside. | Observable to the simulator; not needed (no topology change). |
| **33-ii** | `case33bw` (ii) | PASS 5/5 (7 d pooled) | **Active cell**; mechanism ablation runs here. **Sub-cell 33-ii-T5 is the only eligible sub-cell** (K0 ∧ KR-2, §A10.2); all other 33-ii contrasts predicted T or L. | Operator-known by assumption (commanded switching); **unobservable to a purely local controller** (no topology channel; P3/P4 by design, P5 accepted problem setting; abstract level, A7 §4.5). The labelled banks B7/B8 are reference rows, not comparators (§A10.2). |
| **33-iii** | `case33bw` (iii) | Marginal PASS (1/28 at a_d = 0.10, 2 h; the pass disappears at σ_n = 2.3·10⁻³, FR R1) | **Predicted-null cell 33-iii** (KR-1 triggered; KR-2 below floor). Reported as a negative result in Results/Discussion; carries no claim. | **Unobservable to a purely local Volt/VAR controller** (no topology channel; P3/P4 by design, P5 accepted problem setting; abstract level). Context only: a DMS may receive the label late (P1, P2), but **no source gives a latency value**, so it is not a premise; latency is swept (§A4.3). Saleh 2019 does not carry this premise. |
| **MV-mix** | MV-rural ×2, (i) as background, (ii) switch windows and (iii) event windows tagged | FAIL in all families | **Predicted-null cell, one merged year** (A8 C5, accepted by R5). Per-family statistical isolation is knowingly given up; metrics are reported per tagged window type. Role: external-validity null on a stiff feeder. | As for the `case33bw` families. |
| G-screen cells | per §A4.4 | per screen | Enter only by rule | per feeder |

### A4.3 Declared budgets, excitation, noise and event processes
- **Data budgets (A7):** (i), (ii): 7 d pooled multi-visit; (iii): W = 2 h single visit; 24 h reported as an upper-bound sensitivity on restoration-to-repair dwell.
- **Dither amplitude (R5, frozen):** **a_d = 0.10 Q_max primary in every cell; a_d = 0.20 Q_max secondary in 33-iii only** (secondary item 2, §A6.3). Reasons: 0.10 was the Gate 1 default fixed before G1; choosing 0.20 now would choose the setting that makes G1 pass; 0.20 gives 1.4·10⁻² p.u./min steps not checked against flicker limits; G2 shows a_d cannot make 33-iii eligible.
- **Measurement noise:** σ_n = 2·10⁻³ p.u. primary; {5·10⁻⁴, 5·10⁻³} only in the G1/G2 sweeps (A7 table 4.1).
- **Sub-15-min variability (synthetic):** load ±3 % OU (15 min), PV ±10 % OU (5 min) (A7 §3.5).
- **Voltage band (declared, unsourced):** 0.95–1.05 p.u. Not changed after the G2 results (A5 §4.4).
- **33-ii switching schedule** [PROPOSED, A1; mirrors A5's G2 (ii) design (A5 §3.3) so that the G2 re-run [SLOT-A5-3] and the K2 runs share conditions; A5/A7 to ratify, A8 to implement in `schedules.py`]: per schedule draw, each of T1–T5 is assigned to 24 days of the simulated year (120 switch days, assignment and days drawn from the draw's schedule stream); the network switches from base to T_k at 06:00 and returns to base at 24:00. The W = 2 h post-switch window starts at 06:00. Every entry is tagged first-occurrence or repeat.
- **33-iii event process** (declared, swept; no cited reliability source, X4): fault events at λ_ev = 12 per simulated year (primary; {4, 24} supplementary); faulted line uniform over the admissible configurations; restoration-to-repair dwell **D_r = 2 h primary** (24 h supplementary); after repair, return to the base topology.
- **Label latency (R1, swept, not sourced):** **L ∈ {0 (= B7), 30 min, ∞}** primary. **L = 2 h is dropped from the primary**: with D_r = 2 h and W = 2 h a 2-h label arrives when the window ends and repair restores the base topology, so B8(2 h) ≡ B8(∞) on J_post. L = 2 h returns only with D_r = 24 h (supplementary). In 33-ii, B8 runs at L = 30 min only (R4).
- **First vs repeat tag:** every event and every regime entry is tagged first-occurrence (FWT-type) or repeat (BWT-type) (A3 §3.3).

### A4.4 Pre-registered gates G-screen and G2-HO [RULED: R2]
Both gates admit a cell **only** by the frozen rule below; the denominator is always reported. No new K2 stress cell is added (R2: higher PV, larger noise, faster events and an estimate-dependent VM design were each assessed a priori and not adopted).

**G-screen (owner A7, then A5 for G2).**
- Candidate list (frozen now): SimBench `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw` (8, 11 and 7 open line switches).
- Declaration per candidate: lv_RES + PV-type sgens scaled to peak PV / peak load = 2.0 ± 0.1; DER buses = the six largest PV buses; the same G1 procedure and budgets as A7 (§A4.3, §A10.1); G2 as in §A10.1 with the frozen controller.
- **Entry rule:** a feeder enters the K2 matrix iff some family is K0-active **and** its G2 mean ceiling is ≥ 0.5 % J_nc. It then runs as **one reduced-set cell (set R, 3 draws × 10 seeds)**, funded by the re-budget ladder (§A6.3).
- Every candidate's G1 and G2 are reported, pass or fail (H8).
- **Time box:** results by **2027-02-12**; otherwise the screen is reported as not done and nothing enters.

**G2-HO (owner A5).**
- Closed-loop G2 of 33-iii with a library that misses a **seeded, stratified 7-of-28 hold-out** (stratified by directional residual; the seed is frozen in `prereg/thresholds.yaml`). The held-out configurations stay in 𝓗 (architectural) and are withheld from every arm's offline set and from the offline episodes.
- **Entry rule:** it enters as a cell only if its mean ceiling is ≥ 0.5 % J_nc; otherwise it is reported as a G2 result ("library completeness is not binding").
- Prior expectation [FACT, FR R2 `fr_r2_heldout.log`, static]: withholding one configuration costs a static mean 0.024 % J_nc; 27 of 28 configurations have a near-duplicate. A predicted null a priori. Closed-loop value: **[SLOT-A5-4]**.

## A5. Shared controller (identical for every OFO arm) [FROZEN-CANDIDATE; RULED: R3; values SLOT-A5-1]

Interface, fixed for every estimator arm (A6 §2.2): measured data → shared IV front-end F_IV → the arm's estimate X̂ᴸ_t → **exact projection** X̃_t = Π_𝓗(X̂ᴸ_t) → projected OFO step.

1. **Projection:** Π_𝓗(X̂) = argmin_{X∈𝓗} ‖X − X̂‖_F, by the **exact Wolfe min-norm-point algorithm** (A6 §2.3), warm-started, **unit-tested against a QP to ≤ 1e-8**. Fixed-iteration FISTA is **banned** (A10 R6, M-9; R3). Π_𝓗 is applied to **every** arm's output at every tick; it is the identity when the estimate is already inside 𝓗. No arm skips it by declaration (scaled bank outputs ĉ·X_j can leave 𝓗; see §A16 item R-A8-6).
2. **𝓗 = conv(𝒱)**, where 𝒱 is **A5's single frozen vertex set** (configurations × load levels × PV {0, rated} × feasible q-extremes), the same set on which ρ̄ and α are certified and onto which every arm projects (FR §8 item 1; A10 C-1). **[SLOT-A5-1a: 𝒱 per feeder, |𝒱|, and the truth-in-hull margin δ_out measured over a full closed-loop year with the exact projection.]**
3. **OFO step:** q_c,t+1 = Π_Q[q_c,t − α (X̃_tᵀ(V_t − V_ref) + ρ q_c,t)], Q the inverter box |q_i| ≤ Q_max,i(t) (§A3.1), V_ref = 1 p.u. at the DER buses (`case33bw`); MV-rural reference/deadband per [SLOT-A5-2].
4. **Dither:** d(t) i.i.d. U(−a_d Q_max, a_d Q_max) per inverter, from the CRN dither stream, added to the applied q in **every** OFO arm (B0, B5–B8, U1, U2 included); B3 replaces it with its built-in excitation at matched RMS. B1 droop has no OFO and no dither.

| Parameter | Value | Source |
|---|---|---|
| ρ̄ (certificate), `case33bw` | **[SLOT-A5-1b: certified ρ̄ on the frozen vertex set, normalised by the annual-mean AC X₀]**. Reported as is, even if > 0.1 (R3). Diagnostics already known: ρ̄_need = 0.060 on A7's q = 0 union (A7 §4.3); 0.0825 with A10's q-extreme vertices (A10 C-1); A10's passing point ρ = 0.12 (A5 units) would be ρ̄ = 0.106 (R3). See issue B-1. | A5 (I-037) |
| ρ̄ (certificate), MV-rural ×2 | **[SLOT-A5-1b]** (A7 q = 0 diagnostic: ρ̄_need = 0.022 after dropping 2 configurations) | A5 |
| α (OFO step size; ε in A5's reports) | **[SLOT-A5-1c: α per feeder such that the exact vertex-pair contraction max_{i,j}‖I − α(X_iᵀX_j + ρI)‖₂ < 1 on 𝒱]**. (A5's (ρ, ε) = (0.1, 0.1) fails on q-extreme vertices: 1.00067, A10 C-1.) | A5 (I-037) |
| Worst-case contraction rate and settling time vs W | **[SLOT-A5-1d]** (A10 M-5; G2 v1 value 0.99791/min on the old bank, ≈ 8 h time constant, not valid for the frozen set) | A5 |
| Prop. CERT wording | **A5 §4.1 wording verbatim** (R6): "Closed-loop stability does not depend on the learner. Every estimate is projected onto the convex hull of the declared AC sensitivity bank. We then apply the polytopic robust-monotonicity test of Colombino et al. [CDC 2019] to the vertex pairs (S_i, S_j) of that bank, and use a ridge term as in the robust feedback optimisation of Chan et al. [CDC 2025]. For reference we also give two elementary closed-form margins for spectral-norm balls (2√ρ; r* = √(ρ + σ_min²/2)). None of these results is claimed as new." | A5 §4.1, R6 |
| Certificate scope sentence | "Stability is certified over the declared regime set; voltage-limit violations are measured and reported, not guaranteed." (FR2-3). "Stability-certified" for the plant is used **only** once [SLOT-A5-1a] shows truth inside 𝓗 up to the stated δ_out. | FR2-3; R2 OC-10 |

## A6. Methods evaluated (Tier-1, FR1-7) and arm sets per cell [RULED: R3, R4]

### A6.1 Arm list (IDs frozen; specifications = A6 §4–§5, adopted)

| ID | Method | Role / twin | Label access | Offline AC library | Spec |
|---|---|---|---|---|---|
| B_nc | No control (q ≡ 0, no dither) | Defines J_nc and the absolute floor | none | no | A8 |
| B0 | Nominal X₀ OFO (no learning; **AC annual-mean X₀**, R3) | Floor of the OFO family | none | X₀ only | A6 §4.1 |
| B1 | Tuned IEEE-1547-type droop (no OFO) | Classical controller | none | no | A6 §4.2 (ranges illustrative, not verified against IEEE 1547-2018) |
| B2 | IV-RLS with dither | Classical adaptive | none | no | A6 §4.3 |
| B3 | Amuda-style RLS with built-in excitation | Prior-art adaptive ("-style", abstract level) | none | no | A6 §4.4 |
| B4 | MFF-RLS (two-rate RLS, MFF family) | **M0 twin** | none | yes | A6 §4.5 |
| B5 | Xu-2020-style known-library identifier | Realistic rival (KR-4) | none (identifies) | yes | A6 §4.6 |
| B6 | IMM over the precomputed AC physics bank | Realistic rival | none (identifies) | yes | A6 §4.7 |
| B7 | Labelled bank with communications (L = 0) | Reference row (X4, §6.2) | label at L = 0 | yes | A6 §4.8 |
| B8 | Labelled bank with delayed labels | Reference rows, L per §A4.3 | label at L | yes | A6 §4.8 |
| B9 | Sparse GP keyed on the same features | **M1 twin** | none | yes | A6 §4.9 |
| B10 | Meta-features + adaptive last layer | **M2 twin** | none | yes (meta-training) | A6 §4.10 |
| N0 | NL design point, M0 only | Ablation arm | none | yes | A6 §5 |
| N1 | NL M0 + M1 (keyed slow memory) | Ablation arm | none | yes | A6 §5 |
| N2 | NL M0 + M2 (scheduled-reset meta-prior) | Ablation arm | none | yes | A6 §5 |
| N3 | NL M0 + M1 + M2 (full design point) | **K2 test arm** | none | yes | A6 §5.6 |
| U1 | Oracle-regime bank (true regime label, AC X per regime) | Upper bound; defines J_exc, J_post, T_ε | oracle | yes | A6 §4.11 |
| U2 | True X (AC Jacobian every tick), **projected onto 𝓗** (certified upper bound); the unprojected value is logged as a diagnostic only (R3) | Upper bound; G2 ceiling | oracle | n/a | A6 §4.11 |

Counts: 13 non-NL Tier-1 arms (B0–B10, U1, U2) + 4 NL arms = 17, + B_nc = **18 = set F**. (A6's "14 Tier-1 arms" is 13, A10 m-2.) Composition: cascade (A6 §5.5, A5 Gate-1 (ii)); joint implicit update across co-written slots; the heterogeneous joint update (K3-L) is not claimed. No equation is transcribed from the reference paper (I-004). Tier 2 runs only after the core matrix and never enters KR-3.

### A6.2 Arm sets and cells [RULED: R4.2]
- **Set F (18):** B_nc, B0–B10, N0–N3, U1, U2 (B8 at one latency).
- **Set R (10):** B_nc, B0, B1, B2, B4, B5, B6, N3, U1, U2.

| Cell | Former A8 ID | Arms | Eval. draws × seeds | CPU-h [FACT, FR `fr_r4_budget.py`, A8 cost classes] |
|---|---|---|---|---|
| **33-ii** (incl. sub-cell 33-ii-T5) | C2 | F, B8 at L = 30 min | 5 × 10 | 47.1 |
| **33-iii** (predicted null) | C1 | R + B7 + B8 at L ∈ {30 min, ∞} (13 arms) | 5 × 10 | 24.9 |
| **33-i** (predicted null; J_mix windows inside) | C3 | R | 3 × 10 | 12.6 |
| **MV-mix** (predicted null, merged year) | C5 | R, with U2 refreshed every 15 ticks (A8 ladder step 2) | 3 × 10 | 24.0 |
| ~~family (iv)~~ | ~~C4~~ | deleted | — | 0 |
| Tuning TP-1 (`case33bw`), TP-2 (MV-rural) | T1, T2 | 13 + 6 arms × 32 trials × 3 tuning draws × 30 d × 1 seed | — | 9.6 + 6.6 |
| Validation V | V | AC validation suite, golden hashes | — | 0.1 |
| **Core total** | | | | **124.9** (≤ 130; cap 150) |

- **Mechanism ablation (N0–N2) runs in 33-ii only.** Its post-switch W = 2 h windows are post-event transients, so M2 is still tested there. 33-iii carries N3 only.
- **Main-text 8 (frozen once, R4):** B0, B1, B2, B5, B6, B9, B10, N3; **U1 and B7 shown as reference lines.** B3, B4, B8, N0–N2 go to supplementary tables. Exception (A9 §3.1): if a cell's selected comparator is not among the 8, it is added to that cell's rows. U2 appears in the G2 figure and as an upper-bound row in Tab. 6 [PROPOSED; R4 is silent on U2's display].

### A6.3 Reduced-arm escalation, secondaries and re-budget ladder [RULED: R4]
- **Reduced-arm rule:** in a predicted-null cell, if N3 beats every arm of R, the cell is rerun with F before any claim (≈ 15.7 CPU-h). **The escalation has priority over every secondary.**
- **Secondaries, in this order while ≤ 150 CPU-h:**
  1. Unprojected B2 and N3 in 33-ii, draws 0–2: +4.1 → 129.0 ("certified vs uncertified learner" safety evidence, FR §7; A9 Fig. 8).
  2. a_d = 0.20, 33-iii, set R, 3 draws: +12.6 → 141.6.
  3. No-dither probe-cost run (B0, B5, B6, U1, U2), 33-ii, draws 0–2: +5.3 → 146.9.
- Everything else (λ_ev ∈ {4, 24}, D_r = 24 h with L = 2 h, MV ×3, IEEE-123, B0-LDF) is supplementary, after the core.
- **Re-budget checkpoint (A8 §7.2, outcome-blind):** once A6's arms are implemented, re-time every arm (1 seed × 7 d, both feeders). If the projected core exceeds 150 CPU-h, apply in order: (1) drop the secondaries; (2) on MV-mix, U2 every 15 ticks (already applied); (3) cut tuning trials 32 → 16 (keeps a power of 2 for the Sobol sequence) [PROPOSED; A8's ladder said 30 → 20, written for random search]; (4) shorten MV-mix to 6 months. Each step is logged in DECISION_LOG before any evaluation run. A G-screen cell, if admitted, is funded from this ladder.

## A7. Matched-budget rule [RULED: R4.1; A6 MB-1…MB-8 adopted]

1. **Budget vector** B = (n_float, n_write, n_off, n_trial) (A6's S, U, O, T, renamed to avoid symbol collisions, §A16):
   - n_float = persistent floats (estimates, covariances or precisions, memories, keys, bank entries, accumulators, buffers; front-end and feature pipeline when used);
   - n_write = **learned-parameter writes per simulated hour** (A6 MB-1), not data accumulators or features;
   - n_off = offline AC configurations used for estimation (𝓗 not counted, it is architectural);
   - n_trial = tuning trials.
   - **FLOPs and wall time are a reported primary metric (CPS, §A9), not matched.**
2. **Reference:** N3 at its frozen size.
3. **Offline set:** every arm that uses offline configurations uses the **identical** declared library set (0 % deviation). Other arms use n_off ≤ 1 (X₀).
4. **Trials:** **n_trial = 32 scrambled-Sobol trials** for every arm with ≥ 1 tuned parameter, over A6's declared ranges (log-uniform where marked), scramble seed fixed per arm; one configuration per arm per feeder, used in every cell of that feeder.
5. **Tuning data:** 3 tuning schedule draws (ids ≥ 1000) × 1 seed × 30-d event-dense episodes, disjoint from every evaluation draw (R4 table; A8 T1/T2). This supersedes A6's proposal of 2 draws × 2 seeds.
6. **Tuning objective:** J_tune = J_exc + w_v·VM per day, with w_v = 1 % J_nc per violation-minute [PROPOSED by A6 §7; A5/A7 to ratify]. Trials with a KR-5 event are infeasible.
7. **Size knobs:** every non-oracle arm with a size knob (K, k_w for N1/N3; K_GP, C_GP for B9; d_a for B10) is set within ±5 % of N3 on n_float; k_w is chosen so that N3 matches B6 on n_write (A6 MB-5, MB-7).
8. **Flags, not exclusion (R4.1, A6 MB-6):** arms that cannot reach the band run at their natural size with an **L** (lighter) or **H** (heavier) flag. **No arm is excluded from the comparator set for being outside ±5 %.** An NL win over an L-flagged arm is reported with the budget ratio; an NL win over an H arm is conservative.
9. **Exempt:** U1, U2 (upper bounds), B_nc, B0 and B1 (no learned state): reported, never matched.
10. **Data:** identical measurement stream on the same CRN triple: V at DER buses, applied q, PV injection p, dither d. No arm receives AC truth, regime labels or future data beyond its row in §A6.1 (enforced by A8's `test_no_label_leak.py`).

**Budget table, `case33bw`:** A6 §6.2 (`pilot_code/a6p3/budget.log`) is adopted as the table for **N_b = 110** (A7's q = 0 configuration set: 10 + X₀ + 15 + 84). It is recomputed by `budget.py` before the freeze **if the library set changes** after A5's certificate fix (§A16 item R-A6-3); the q-extreme and PV-rated vertices of 𝒱 enter 𝓗 but are not library entries unless A5/A6 decide otherwise [PROPOSED]. KR-1 variant: not needed — family (iii) stays in the library because 33-iii runs (R1).

## A8. Schedule draws, seeds, common random numbers, inference [RULED: R5; A8 §4 adopted verbatim]

### A8.1 Counts
- **Evaluation draws:** **5** (ids 0–4) in the event-driven cells **33-ii and 33-iii**; **3** (ids 0–2) in **33-i and MV-mix**. **Tuning draws:** 3 (ids ≥ 1000), disjoint by construction.
- **Seeds:** **≥ 10** replicate seeds per (cell, draw), common random numbers.
- **Unit:** one closed-loop **one-year** episode at 1-min ticks = (cell, draw, seed, arm).

### A8.2 Common random numbers and seed tree (A8 §4, verbatim adoption)
- All seeds come from `numpy.random.SeedSequence(entropy = ROOT, spawn_key = …)`; **ROOT is a fixed integer frozen in `prereg/thresholds.yaml`** (generated at freeze, not before).
- Streams: schedule (feeder, cell, draw, 0); OU load (…, seed, 1); OU PV (…, seed, 2); measurement noise (…, seed, 3); dither (…, seed, 4); learner-internal randomness (…, seed, 100 + arm_id); tuning draws ids ≥ 1000.
- Every stream is pre-generated in full as an array before the loop; `test_crn.py` asserts byte-identical exogenous, noise and dither arrays across arms of a triple.
- Environment pins (`_env.py`, imported first): `OMP/OPENBLAS/MKL/NUMBA_NUM_THREADS = 1`, `OPENBLAS_CORETYPE = Haswell`, threadpoolctl assertion; numba `parallel=False`, `fastmath=False`.

### A8.3 Execution platform [RULED: R7; D-014]
- The core matrix runs on the user's Windows workstation **under WSL2 (Ubuntu) with the same `uv.lock`** as the container (D-014, user-approved), so the Linux wheels and the container golden hashes apply. Native Windows CPython 3.13 is the fallback, with per-platform golden hashes and A8's tolerance test (every pre-registered metric ≤ 1e-9 relative), recorded in `env.json`.
- On every platform the runner is **spawn-safe** (no lambdas/closures; state passed explicitly or rebuilt from config; every entry point under `if __name__ == "__main__"`; `_env.py` imported first) and **resumable** (skip runs whose `manifest.json` has status OK). A CI job runs the smoke matrix with start method `spawn`. Results go to a local, non-synced directory excluded from real-time scanning; power and sleep settings fixed.
- These are implementation requirements; they do not change any pre-registered quantity. Physical core count (U5) is still open and affects only wall time.

### A8.4 Inference rules (replace v0.1 §A10.4 caveat)
- **5-draw cells (33-ii, 33-iii):** paired hierarchical bootstrap (resample draws, then seeds within draws), B = 10,000, percentile 95 % CI. **Robustness check:** draw-level t-interval (df = 4) on the 5 paired draw means. **A win, tie or non-inferiority is declared only if both agree; otherwise "inconclusive".** Justification [FACT, FR R5 `fr_r5_boot.log`]: with schedule-effect SD s_u = 1.0 the hierarchical bootstrap covers 0.873 at 5 draws (0.787 at 3); the draw-level t-interval is exact under normality whatever s_u.
- **3-draw cells (33-i, MV-mix):** stratified bootstrap (draws fixed as strata, seeds resampled within strata), inference stated as **conditional on the drawn schedules**. Justification: 33-i has no events and a fixed real profile year (s_u ≈ 0); MV-mix is predicted null by non-identifiability.
- **Every cell:** the between-draw variance component is reported.
- **Dither across arms:** the same d(t) realisation in every OFO arm (§A5 item 4), so trajectories differ only through X̂; the probe cost is measured by secondary item 3.

## A9. Metrics (unified table; FR1-9, TV12, A3 GEM mapping) [FROZEN-CANDIDATE; RULED: R2, R4]

**Definitions.** Ticks t of Δt = 1 min. Per-tick cost on AC truth: c(t) = ½ Σ_{i∈DER} (V_i(t) − 1)² + ½ ρ ‖q(t)‖². Per-tick violation: v(t) = Σ_{i∈all buses} max(0, |V_i(t) − 1| − 0.05) (band 0.95–1.05 p.u., declared, unsourced). Superscript "orc" = U1; "nc" = B_nc. Event or entry e at time t_e; W = 2 h. All excess costs are paired on the same CRN triple.

| # | Metric | Symbol | Definition | Tier | GEM analogue |
|---|---|---|---|---|---|
| P1 | Violation-minutes during adaptation | VM_W | Σ_e #{t ∈ [t_e, t_e+W) : max_i dev_i(t) > 0}, per event/entry | **Primary (safety; non-inferiority endpoint where the cell's G2 VM ceiling < 1 VM per event/revisit)** (R2) | none |
| P2 | Violation integral during adaptation | VI_W | Σ_e Σ_{t∈W_e} v(t) Δt (p.u.·min) | **Primary (safety; reported with P1)** | none |
| P3 | Post-event transient excess cost | J_post | mean over events of Σ_{t∈W_e}(c(t) − c^orc(t)) / J^nc_W | **Primary** (33-iii, MV-mix event windows) | FWT (first) / BWT (repeat) |
| P4 | Excess cost over oracle | J_exc | (Σ c − Σ c^orc)/Σ c^nc, in %; in 33-ii also restricted to the W windows after each switch ("J_exc in W") | **Primary** | ACC (sign-flipped) |
| P5 | Compute per step | **CPS** (was κ) | mult-adds and wall time per tick (median, p99), single thread | **Primary (reported, not matched)** | CPU time |
| P6 | Certificate breaches / sustained oscillation | n_br | ticks with X̃ ∉ 𝓗 after projection, or q-trajectory non-contraction for ≥ 30 consecutive ticks | Safety (KR-5) | none |
| S1 | Revisit recovery cost | J_rev | mean over repeat entries of Σ_{t∈W_e}(c − c^orc)/J^nc_W | Secondary | BWT (closed loop) |
| S2 | Revisit latency | T_ε | min τ ≥ 0 such that the 15-min trailing mean c̄(t_e+τ) ≤ (1+ε) c̄^orc(t_e+τ) + ε_abs; **ε = 0.10; ε_abs = 0.1 % of mean per-tick c^nc** (ε_abs was κ_abs in v0.1); censored at min(W, visit end), censored fraction reported | Secondary | learning curves |
| S3 | Mixture cost | J_mix | J_rev on the held-out mixture visits of 33-i (§A4.1 generator) | Secondary (predicted null) | FWT |
| S4 | Steady-state cost | J_ss | mean c over the last 50 % of each visit; non-inferiority margin 5 % vs best Tier-1 | Secondary | ACC |
| D1 | Estimator probe | E_{e,j} | ‖X̂(end of visit e) − X_j‖₂/‖X₀‖₂ vs every regime j's AC truth | **Diagnostic** (A9 §3.4 recommendation adopted) | R matrix |
| D2 | Estimator BWT / FWT | BWT_X, FWT_X | as A3 §3.3 (a) | **Diagnostic** | BWT / FWT |
| D3 | K0 excitation audit | λ_min/λ_max, IV error, dither signature | per 1-h window (A7 §3.5) | Diagnostic | none |
| D4 | Projection activity and truth distance | — | fraction of ticks with Π_𝓗 active; ‖X_true − Π_𝓗(X_true)‖₂/‖X₀‖₂ at 15-min checkpoints (δ_out audit) | Diagnostic | none |

Ranking (FR1-9): safety metrics and post-event cost first; mean revisit cost is secondary (FR §2.3(c)).

## A10. K0 / K2 definitions and statistics [RULED: R2, R5]

### A10.1 K0 (identifiability gate) and G2 (value gate), per cell
- **K0-active** iff at least one configuration has a directional residual min_c ‖X_k − c X_ref‖₂/‖X₀‖₂ greater than the pooled IV error at σ_n = 2·10⁻³ and the declared a_d and data budget, inside a hull certified at ρ̄ ≤ 0.1 (FR1-5, KR-1). Status per cell = A7's G1 (§A4.2). **See issue B-1:** if A5's frozen certificate needs ρ̄ > 0.1, FR must say whether "certified at ρ̄ ≤ 0.1" refers to A7's G1 identifiability hull or to the controller certificate.
- **G2 ceiling** (FR1-6): step 1 = (J_best no-learning − J_U1)/J_nc (also vs U2); step 2 = (J_B0 − J_library)/J_nc; mean, p90, VM; W = 2 h. **Before the freeze the eligible and the predicted-null event cells are re-run under the K2 run conditions** (a_d = 0.10 dither, OU variability, exact projection, frozen certificate, Q limit per §A3.1), with a droop (B1) row: **[SLOT-A5-3]**.

### A10.2 K2 (value of the NL design point) — endpoints, win, tie, eligibility [RULED: R2 items 1–5]
Changes from v0.1 were made **before any learner run**, justified only by the no-learning G2 results, so they are not outcome hacking; they are logged as such (R2).

1. **Endpoints:** (a) excess cost over U1 — J_post in 33-iii and MV-mix event windows; J_exc in W in 33-ii; J_exc in 33-i and MV-mix background. (b) **VM as a non-inferiority (safety) endpoint** in every cell whose G2 VM ceiling is < 1 VM per event/revisit (all `case33bw` cells; MV-rural per [SLOT-A5-2]). **Criterion:** the upper 95 % CI of ΔVM (arm − B0) ≤ +1 VM per event/revisit. A VM **reduction** of ≥ 1 is required for "win" only in cells whose VM ceiling is ≥ 1.
2. **Win** (per cell, Holm family F1): relative reduction of the comparator's excess cost over U1 ≥ **Δ_K2 = 15 %** **and** absolute reduction ≥ **0.5 % of J_nc** (cell mean per window), 95 % CI excluding 0 in favour of N3, **and** VM non-inferior. Δ_K2 and the floor are **not** lowered (A5 §4.4).
3. **Tie** (TOST, Holm family F2): equivalence margin **= max(±Δ_K2/2 of the comparator's excess cost, ±0.25 % of J_nc)**, significance level α_sig = 0.05 per side (90 % CI inside the margin). Reason: in 33-ii the comparator's excess is ≈ 0.31 % J_nc, so a purely relative ±7.5 % margin would be ±0.023 % J_nc and equivalence would be undemonstrable by construction (R2).
4. **Eligibility for an NL-positive outcome = K0-active ∧ KR-2 mean ceiling ≥ 0.5 % J_nc** (mean, because K2 tests a mean; p90 reported), the ceiling judged on schedule draws disjoint from the K2 runs. On present evidence (G2 v1) only **33-ii restricted to T5 windows** is eligible; confirmation **[SLOT-A5-3]**. In a non-eligible cell the only admissible outcomes are tie, lose or inconclusive (KR-2 overlay, §A11).
5. **Comparator:** the best **non-oracle** arm in the cell's information set **among all arms, flagged or not** (R4.1), chosen on the **tuning draws** by the primary endpoint and frozen before evaluation; the test-set rank is also reported (A9 §3.3). In every `case33bw` cell and MV-mix the comparator is **label-free** (labels are unobservable to the local controller, §A4.2): **B7 (L = 0) and B8 are mandatory reference rows, never comparators.** Expected comparator in 33-ii-T5: B6 or B5. Any T5 win must be worded "for a controller without a topology channel" and reported next to the B7 gap (FR §6.2: no claim on operator-known labels without the labelled bank).
6. **Lose:** the CI of (a) excludes 0 against N3, or VM non-inferiority fails.
7. **Inconclusive:** none of the above, or the two 5-draw procedures disagree (§A8.4). Reported as such, never as a tie.
8. **Mechanism credit (KR-3; 33-ii only):** M1 credited only if the CIs of (N1 − N0) and (N3 − N2) both exclude 0 in favour; M2 likewise with (N2 − N0) and (N3 − N1). Otherwise the mechanism is not claimed.

### A10.3 Statistical procedure
- **Unit:** one closed-loop one-year run = (cell, evaluation draw, seed); per-run metrics aggregated over events/entries.
- **Paired difference:** Δ = m(arm) − m(comparator) on the same CRN triple; relative effects as the ratio of means.
- **CIs:** per §A8.4 (hierarchical bootstrap + draw-level t in 5-draw cells; stratified, conditional bootstrap in 3-draw cells); BCa as a sensitivity check.
- **Multiplicity (Holm), families fixed now:**
  - **F1** = K2 win tests (eligible cells only: 33-ii-T5, plus any cell admitted by §A4.4);
  - **F2** = equivalence (TOST) tests in every cell where a tie is predicted, **and** the VM non-inferiority tests [PROPOSED: NI tests placed in F2; R2 does not name their family];
  - **F3** = mechanism ablations (4 contrasts, 33-ii);
  - **F4** = classical value-of-information contrasts (OC-11) (R2).
  - G2 ceilings and descriptive comparisons (OC-7, OC-13) are not tested.
- **Missing or failed runs:** solver non-convergence or a crash is counted and reported per arm; re-executed once with the same seed; never silently dropped; never outlier-trimmed. CERT_BREACH runs are reported (KR-5).

### A10.4 Power and minimum detectable effect
- The MDE at 10 seeds × 5 draws (33-ii, 33-iii) and 10 × 3 (33-i, MV-mix) depends on the run-to-run variance of J_post, J_exc and VM: **[SLOT-A5-5: run-to-run variance from G2 replicates]**.
- Rule: if, for a cell, the MDE exceeds the tie margin of §A10.2 item 3, equivalence cannot be shown and "inconclusive" is the reported outcome for that cell, stated in advance.

## A11. Outcome table with predicted outcomes (written before any K2 run) [RULED: R2, verbatim content; H column and basis status added]

Prediction codes: **W** win, **T** tie (TOST, §A10.2 margin), **L** lose, NI non-inferior. Comparator = best non-oracle, label-free arm in the cell's arm set, chosen on tuning draws (§A10.2 item 5), unless named.

| OC | H | Cell | Contrast | Endpoint | Predicted | Basis (G2 v1 unless stated) |
|---|---|---|---|---|---|---|
| 1 | H3 | 33-i | every learner vs B0 and vs best Tier-1 | J_exc (TOST) | T | scale-type; ceiling −0.02 % |
| 2 | H4 | 33-ii (all windows) | N3 vs best label-free Tier-1 | J_exc in W | T | ceiling 0.31 % < floor |
| 3 | H5 | 33-ii, T5 windows | N3 vs best label-free Tier-1 (B7, B8 as reference rows) | J_exc in W; VM NI | **T written**; W arithmetically possible (needs > ½ of the 0.93 % gap) | only eligible sub-cell; re-run under K2 conditions **[SLOT-A5-3]** |
| 4 | H4 | 33-ii | N1 vs B5 (KR-4) | J_exc | T or L; W → leakage/budget audit before any claim | library sufficiency (86 % of topology value captured) |
| 5 | — (KR-3) | 33-ii | M1: N1−N0, N3−N2; M2: N2−N0, N3−N1 | J_exc in W | no mechanism credited | KR-3 |
| 6 | H10 | 33-iii | N3 vs best label-free Tier-1 (its arm set) | J_post; VM NI | T | KR-1 triggered; ceiling 0.16 % [0.12, 0.20]; re-run **[SLOT-A5-3]** |
| 7 | H10 | 33-iii | B8(30 min), B8(∞) vs B7 | J_post | descriptive (value of a prompt label) | 30-min delay costs 0.15 % |
| 8 | H6 | MV-mix | N3 vs best Tier-1 in R, per tagged family window | J_exc / J_post | T | G1 fail (K0 inactive); MV-rural G2 **[SLOT-A5-2]** |
| 9 | H1(b) | all | every certified arm vs B0 | VM (NI, +1 VM) | holds | G2: 0 VM (`case33bw`); MV-rural **[SLOT-A5-2]** |
| 10 | H1(a) | all | every projected arm | n_br | 0 | Prop. CERT, **conditional on A5's frozen certificate (I-037, [SLOT-A5-1])** |
| 11 | H11 | 33-ii, 33-iii, 33-i | classical value of information: B6 − B0, B7 − B0, B0 − B1 (OFO vs droop) | J_exc, VM | B6/B7 W vs B0 in 33-ii (≈ 2 % J_nc); B0 W vs B1 | A5 step 2; droop G2 row **[SLOT-A5-3]**. Separate Holm family F4. |
| 12 | H7 | settled droop loop | exploration-free LS slope | −1/k_q | reproduces −1/k_q | FR §2.3(b), Forssell–Ljung instance |
| 13 | H2 | all | G2 ceilings (U1/U2 vs best no-learning; library vs nominal) | mean, p90, VM | reported, not tested | FR1-6 |

**KR-2 overlay (kept from v0.1):** any cell or sub-cell whose G2 ceiling, as re-run under the K2 conditions, is below Δ_K2 and the floor becomes predicted-null automatically, whatever is written above. In particular, if [SLOT-A5-3] puts the 33-ii-T5 mean ceiling below 0.5 % J_nc, OC-3 becomes a non-eligible T row, F1 is empty, and the abstract states that **no cell was eligible for an NL win**.

**Cells admitted by §A4.4** (G-screen, G2-HO) are appended here by rule at the freeze, each with predicted outcome T, set R and 3 draws; if none is admitted, this sentence records that.

## A12. Kill / redirect rules (FR §5, with status)

| ID | Trigger | Action | Status on 2026-12-22 |
|---|---|---|---|
| KR-1 | G1 fails for family (iii), or no citable premise for label latency to the local controller | No resilience/reconfiguration/restoration wording in title, abstract, keywords or claims; report the failure | **Triggered (FR interim R1, 2026-12-19; D-013).** Family (iii) runs as predicted-null cell 33-iii; no resilience wording in title/abstract/keywords/claims. |
| KR-2 | G2 ceiling below Δ_K2 and the floor in a cell | Cell runs as predicted-null; ceiling reported | **Applied** (G2 v1): 33-i, 33-ii (all windows), 33-iii predicted null; 33-ii-T5 eligible pending [SLOT-A5-3]; MV-mix pending [SLOT-A5-2] (K0 inactive in any case). |
| KR-3 | N3 loses to or ties the best Tier-1 twin in every pre-registered cell | NL contribution killed; Tier 2 cannot rescue it; null reported with TOST; mechanism credited only by ablation CI | Pre-registered (OC-5); testable after freeze |
| KR-4 | M1 on library-modelled regimes | Predicted null vs Xu-style identifier; a win triggers a leakage/budget audit first | Pre-registered (OC-4) |
| KR-5 | Sustained oscillation or certificate breach in a projected learner | Stop and audit; every violation by the certified architecture reported, never filtered | Pre-registered (P6, OC-10); conditional on [SLOT-A5-1] |
| KR-6 | Time box | G1 + G2 by **2027-02-12**; freeze (SHA-256 in DECISION_LOG) by **2027-02-26**; core matrix ≤ 150 CPU-h by **2027-04-30** (IEEE-123 only if this holds); draft **2027-05-31**; audit/QA/FR **2027-06-25**, then HOD; SI deadline **2027-07-15** | G1 done (A7, 2026-12-18); G2 `case33bw` v1 done; MV-rural G2, K2-condition re-run and G2-HO running (A5); G-screen due 2027-02-12 (A7/A5) |

Not a kill: a null K2. The direction fails (back to Phase 1) only if AC truth cannot be validated or the core matrix cannot run within ≤ 150 CPU-h plus the workstation.

## A13. Frozen figure and table set [FACT: A9 §3–§4 adopted, with the edits below]

A9's 10 main figures, 7 main tables and supplementary items are adopted by ID, purpose, data source, axes, comparators and reference lines. Edits required by R1–R5 (for A9 to apply in its plan):
1. Cells are **33-i, 33-ii (with 33-ii-T5 sub-rows), 33-iii, MV-mix** (not MV-i/ii/iii); outcome rows **OC-1…OC-13**.
2. **Fig. 6:** the TOST band is the §A10.2 margin, max(±Δ_K2/2 relative, ±0.25 % J_nc), drawn in % J_nc; the VM side panel shows the **+1 VM non-inferiority line**, not a win threshold.
3. **Fig. 5 / Tab. 3:** add the G-screen candidates and the G2-HO row; hatch predicted-null cells (KR-2).
4. **Main-text 8** = B0, B1, B2, B5, B6, B9, B10, N3; references U1 and B7 (R4). A9's list (B4 in place of B9; U2 as a reference) is superseded.
5. **Fig. 8** uses secondary item 1 (unprojected B2 and N3, 33-ii, draws 0–2); if not run, A9 §6.3's fallback applies.
6. **Abstract template (A9 §6.1):** must state that every cell was predicted null or tie from the G2 ceilings **before any learner ran** (R2), and carry no resilience wording (R1). Keyword slot 10 = "PV-rich distribution networks" (KR-1 triggered).
7. **Fig. 7 representative event** (result-blind rule): A9's 33-iii rule stands (33-iii is kept); a second panel for the first 33-ii-T5 entry in draw 0, seed 0 is [PROPOSED] because 33-ii-T5 is the only eligible sub-cell.
8. **SI "measurable improvements" table:** the resilience row reads "post-fault restoration cell: measured negative result", never "resilience".

## A14. Deviations policy
After freezing, any change is an **amendment**: dated, reasoned, logged in DECISION_LOG with the new SHA-256, made before the affected K2 results are seen, and reported in Methods and the Supplementary (Tab. S5). Any analysis not listed here is labelled exploratory. The pre-freeze endpoint changes of §A10.2 are logged as "justified by no-learning G2 results only" (R2).

## A15. Notation and terms (FR1-11, A9 §7; R4)
- Δ_K2 (K2 relative threshold, 15 %); a_d (dither amplitude, fraction of Q_max); w(t) (exogenous disturbance); N_b (library size); n_c (number of clusters); s_v (variation scale); X, X̂, X̂ᴸ, X̃, X₀ (true, estimate, learner output, projected estimate, AC nominal); X_v (vertex v ∈ 𝒱); X_j (regime j); 𝓗 = conv(𝒱); ‖·‖₂/‖X₀‖₂ (the only reference norm); ρ, ρ̄ = ρ/‖X₀‖₂² (manuscript reports ρ̄ only).
- **α = OFO step size** (ε in A5's reports); **α_sig = significance level** (0.05; A9 used α); **ε, ε_abs** = T_ε tolerances; **CPS** = compute per step (was κ); κ_t, ν_t = F_IV key and target (A6); h_c, c_k = memory query key and slot keys (A6).
- k_q = droop slope; learning level ℓ with update period τ_ℓ, chunk length C_ℓ, step size η_ℓ, retention β_ℓ; K = number of memory slots in N1/N3 (A6; the number of learning levels is written in words).
- Terms: OFO (not FO); SIL (never HIL); "stability-certified" (never "Safe"); "PV-rich" (not "inverter-dominated"); "update period" (never "frequency"); "regime label observable/unobservable (to whom, with source)".
- IDs: cells 33-i / 33-ii / 33-ii-T5 / 33-iii / MV-mix; outcome rows OC-n; tuning rows TP-n; topologies T1–T5; hypotheses H1–H11; arm sets F, R; figures/tables Fig. n / Tab. n / Fig. Sn / Tab. Sn; gates G1, G2, G-screen, G2-HO; kill rules KR-n. Full reconciliation in §A16.

## A16. ID and symbol reconciliation across A5, A6, A8, A9 and A1 v0.1 [R3, R4; A10 §3 K1–K22]

**Scoping rule** [PROPOSED]: symbols defined inside one method's pseudocode in A6 §4–§5 (e.g. c_j, g, s_j, ζ, μ_a, κ_cs, h_cs, R₀, F, A_t, H, E) are **local** to that method's subsection and to Tab. S1. They do not enter Appendix A. Only the global symbols below are frozen, and a local symbol may never be reused globally.

### A16.1 Cell, row and run IDs

| # | Source | Was | Now | Ruling |
|---|---|---|---|---|
| ID-1 | A8 §7.2 | C1 (iii) / C2 (ii) / C3 (i) / C4 (iv) / C5 (MV merged) | **33-iii / 33-ii / 33-i / deleted / MV-mix** | R4 |
| ID-2 | A8 §7.2 | T1, T2 (tuning rows) | **TP-1 (`case33bw`), TP-2 (MV-rural)** | R4 ("tuning TP-n") |
| ID-3 | A9 §7.3, N-2 | TP1–TP5 = topologies | **T1–T5 = topologies** (as A5, A7, R2, D-013 "33-ii-T5"); tables are "Tab. n", so the old T-collision with tables is gone | R2/R4 IDs; A9 to update |
| ID-4 | A9 §2.1 | MV-i, MV-ii, MV-iii | **MV-mix** with tagged windows MV-mix/(i), /(ii), /(iii) | R5 |
| ID-5 | A1 v0.1 §A11 | outcome rows C1–C13 | **OC-1…OC-13** (content re-derived, not renumbered): v0.1 C1, C2 → OC-1; C3 → OC-2; C4 → OC-4; C5, C6 → OC-6; C7 deleted (B7 is a reference row, not a comparator); C8 → OC-7 (L = 2 h dropped); C9 → OC-8; C10 → OC-11 (+ OC-1); C11 → OC-10; C12 → OC-12; C13 → OC-13; new: OC-3, OC-5, OC-9 | R2 |
| ID-6 | A9 §2.2 | H-SAFE, H-G2, H-K2a/b/c, H-CLID, H-LAB, H-ABL, H-K0, H-G1 | H1 (SAFE), H2 (G2), H3/H4/H6 (K2c, K2a), **H5 = 33-ii-T5 (replaces H-K2b on 33-iii)**, H10 (33-iii, H-LAB), H7 (CLID), OC-5/KR-3 (ABL), H9 (K0), G1 gate (H-G1) | R2 |
| ID-7 | A1 v0.1 H5, A9 H-K2b | K2 test arm in (iii) = "NL M0+M2" (N2) | **N3** in every K2 contrast; N2 only in the ablation | A10 K10 |
| ID-8 | A8 §4 | evaluation draw ids 0, 1, 2 | **0–4** in 33-ii, 33-iii; 0–2 in 33-i, MV-mix; tuning ≥ 1000 | R5 |
| ID-9 | A8 `configs.py` | regime sets (i)–(iv) | **(i)–(iii)** | R4 |
| ID-10 | A9 §2.1, A6 §5.4, A1 v0.1 | "(iii) = the only NL-positive-possible cell" | **33-ii-T5 is the only eligible sub-cell**; 33-iii is predicted null | R1, R2 |

### A16.2 Arms, sets and budgets

| # | Source | Was | Now | Ruling |
|---|---|---|---|---|
| R-A6-1 | A6 §0 | "14 Tier-1 arms" | 13 non-NL (B0–B10, U1, U2) + 4 NL = 17; + B_nc = 18 = set F | A10 m-2 |
| R-A6-2 | A1 v0.1 §A6 | count conflict vs X7 "≤ 12" | resolved by cell: F only in 33-ii; R (+B7/B8) elsewhere | R4 |
| R-A6-3 | A6 §2.3, §6.2 | one 110-vertex set used as both 𝓗 and the library (N_b) | **𝒱 = A5's frozen certificate vertex set [SLOT-A5-1a]**; library = A7's q = 0 configuration set (N_b = 110) unless A5/A6 change it; budget table recomputed if the library changes [PROPOSED] | R3, FR §8-1 |
| R-A6-4 | A1 v0.1 §A7 items 2, 7 | FLOPs ±5 %; arms outside ±5 % excluded | writes per hour matched; FLOPs/wall time reported as CPS; L/H flags, no exclusion | R4.1 |
| R-A6-5 | A1 v0.1 §A7 item 5; A8 | T_tune = 30 random | **32 scrambled-Sobol** | R4 |
| R-A6-6 | A6 §7 | tuning 2 draws × 2 seeds × 30 d | **3 draws × 1 seed × 30 d** (A8/FR table) | R4 |
| R-A6-7 | A6 §6.1 | budget vector (S, U, O, T) | **(n_float, n_write, n_off, n_trial)**: S collides with inverter rating S_i, U with slots U_k, T with horizon | notation [PROPOSED] |
| R-A6-8 | A6 §4.8; A1 v0.1 §A4.3 | B8 at L ∈ {30 min, 2 h, ∞} | 33-iii: {30 min, ∞}; 33-ii: 30 min; 2 h only with D_r = 24 h (supplementary) | R1, R4 |
| R-A6-9 | A6 §6.2 | KR-1 variant budget (N_b = 26) | not used: family (iii) stays in the library because 33-iii runs | R1 |
| R-A6-10 | A6 §7 | optional held-out-library condition | **G2-HO gate** (§A4.4) | R2 |
| R-A6-11 | A6 §4.5 | "MFF-RLS" | "MFF-RLS (two-rate RLS, MFF family)" with A6's naming note | A6 §9 |
| R-A8-1 | A8 C1 | F + 3 latencies = 20 arms | R + B7 + B8{30 min, ∞} = 13 arms | R4 |
| R-A8-2 | A8 §7.2 | core 130.0 CPU-h | **124.9 CPU-h** | R4 |
| R-A8-3 | A8 S1/S2 order; `budget3_setupfix.txt` (reverse) | a_d first, probe second | unprojected B2/N3 → a_d = 0.20 → probe (A10 m-4 moot) | R4 |
| R-A8-4 | A8 ladder step 3 | trials 30 → 20 | 32 → 16 (power of 2 for Sobol) | [PROPOSED] |
| R-A8-5 | A8 `budget.py` | ±5 % check on FLOPs vs N3 | ±5 % check on n_float and n_write (MB) | R4.1 |
| R-A8-6 | A8 §2 loop | projection "identity" by declaration for B5–B8, U1; 30-iteration FISTA proxy | exact Wolfe applied to every arm; scaled bank outputs ĉ·X_j can leave 𝓗 | R3; A10 M-9 |
| R-A8-7 | A8 C5 | U2 every tick | U2 every 15 ticks in MV-mix (ladder step 2, pre-applied) | R4 |
| R-A9-1 | A9 §3.1 | main-8 B0, B1, B2, B4, B5, B6, B10, N3; refs U1, U2, B7 | **B0, B1, B2, B5, B6, B9, B10, N3; refs U1, B7** (A1 v0.1's list also superseded) | R4 |

### A16.3 Definitions and symbols

| # | Source | Was | Now | Ruling |
|---|---|---|---|---|
| S-1 | A5 §3.2 | X₀ = AC base topology, α = 1 (peak), PV = 0; ‖·‖ = 1.172 | X₀ = AC base topology, **annual-mean** snapshot; ‖X₀‖₂ = 1.0636 (10-MVA) = 0.1064 p.u./MVAr | R3 |
| S-2 | A5 §3.2, §4.4 | ρ̄ = 0.073 for ρ = 0.1 | **0.088** | R3 |
| S-3 | PHASE3_BRIEF (old); A8 `ldf.py`; A9 X_LDF | LinDistFlow = X₀ source | not a core arm; B0-LDF supplementary only (brief now amended) | R3 |
| S-4 | A5 (ε), A6/A1 (α), A9 (α = Holm level) | three uses | **α = OFO step; α_sig = significance level; ε, ε_abs = T_ε tolerances** | R4 (A9 m-3) |
| S-5 | A1 P5 (κ), A1 T_ε (κ_abs), A6 (κ_t key), A9 (κ, ν = M1 key/value) | four uses | **CPS** = compute per step; **ε_abs** in T_ε; **κ_t, ν_t** = F_IV key/target only; M1 query key h_c, slot keys c_k, slot contents U_k (A6) | R4; A6-5 |
| S-6 | A9 §7.3 (K = number of learning levels); A6 (K = slots) | two uses | **K = number of memory slots** (A6, budget-fixed); number of learning levels written in words | [PROPOSED] |
| S-7 | A5 (S_i vertex sensitivities); A6 (X_v); A9 (X_j) | three names | **X_v** = vertex v ∈ 𝒱; **X_j** = regime j; S_i = inverter rating only | [PROPOSED] |
| S-8 | A6 (set R, Θ₀ = [X₀, R₀]; fast state F) vs FR (sets F, R) | collision | sets always written "set F", "set R"; R₀, F local to A6 (scoping rule) | [PROPOSED] |
| S-9 | A5 (|q| ≤ min(0.44 S, √(S² − p²))) vs A7/A6/A8/A9 (fixed 0.44 S) | two Q limits | **min(0.44 S_i, √(S_i² − p_i(t)²))** everywhere | R3 |
| S-10 | A5 (six PV shapes, ratio 1.000) vs A7 (one shape, 1.05) | two layouts | **A7 layout, 1.05** | R3 |
| S-11 | A5 (U2 unprojected) vs A6 (projected) | two U2 | **projected onto 𝓗**; unprojected logged as diagnostic | R3 |
| S-12 | A5 G2 (no dither, no OU, no projection) vs K2 runs | different conditions | G2 re-run under K2 conditions [SLOT-A5-3] | R2/FR §8-3 |
| S-13 | A1 v0.1 §A10.2; A9 floor row | win needs cost floor **and** ≥ 1 VM reduction | VM non-inferiority (+1 VM) where VM ceiling < 1; VM reduction ≥ 1 needed only where ceiling ≥ 1 | R2 |
| S-14 | A1 v0.1; A9 Fig. 6 | TOST ±Δ_K2/2 relative | **max(±Δ_K2/2 relative, ±0.25 % J_nc)** | R2 |
| S-15 | A9 N-4; FR §2.3b | k (droop) | **k_q** | A9 N-4 |
| S-16 | A9 symbols | r̄* = √(ρ̄ + σ̄_min(X₀)²/2) vs A5 r* = √(ρ + σ_min²/2) | same quantity, A9 form in normalised units; manuscript uses the normalised form | consistent |
| S-17 | A8 `metrics.py`; A1 v0.1 D1/D2 | estimator BWT/FWT among metrics | **diagnostics** (not K2 metrics) | A9 §3.4 adopted |
| S-18 | A9 §7.3 N_d ≥ 3 | draws | **N_d = 5** (33-ii, 33-iii), **3** (33-i, MV-mix) | R5 |
| S-19 | A9/A1 title and keyword rows | FR-A-R if G1 passes; keyword "resilience of power systems" if KR-1 passes | FR-A final; keyword slot 10 = "PV-rich distribution networks" | R1 |
| S-20 | A6 §2.3; I-035 | truth outside 𝓗 by 0.57 % | FISTA artefact (exact 0.16 % at q = 0); superseded by A5's δ_out audit on 𝒱 [SLOT-A5-1a] | A10 R6, C-1 |

## A17. Freeze checklist (what remains before the SHA-256)

**A. Values A5 is still producing (the only open slots in this document)**

| Slot | Content | Feeds | Owner, due |
|---|---|---|---|
| SLOT-A5-1a | Frozen vertex set 𝒱 per feeder (configurations × loads × PV {0, rated} × feasible q-extremes), |𝒱|, and δ_out (truth-in-hull over a full closed-loop year, exact projection) | §A5 item 2, OC-10, "stability-certified" wording | A5 (I-037), checker A6; before 2027-02-12 |
| SLOT-A5-1b | Certified ρ̄ per feeder, normalised by the annual-mean AC X₀ | §A5 table; K0 wording (issue B-1) | A5 |
| SLOT-A5-1c | OFO step α per feeder, exact vertex-pair contraction < 1 on 𝒱 | §A5 table | A5 |
| SLOT-A5-1d | Worst-case contraction rate and settling time vs W = 2 h | §A5 table; Methods | A5 (A10 M-5) |
| SLOT-A5-2 | MV-rural ×2 G2 (ceilings, VM ceiling) and the frozen MV-rural controller reference/deadband | §A3.1, OC-8, OC-9, VM NI rule in MV-mix | A5 |
| SLOT-A5-3 | G2 re-run of 33-ii (T5) and 33-iii under the K2 run conditions, with a droop (B1) row; gives the [X] % of the primary contribution and confirms or removes 33-ii-T5 eligibility | §A1, §A10.1–2, OC-3, OC-6, OC-11 | A5 |
| SLOT-A5-4 | G2-HO row (closed loop, 7-of-28 seeded hold-out) | §A4.4 | A5 |
| SLOT-A5-5 | Run-to-run variance of J_post, J_exc, VM from G2 replicates (MDE) | §A10.4 | A5 |

**B. Decisions needed (not slots; nothing in the text is invented for them)**

| # | Item | Who |
|---|---|---|
| B-1 | K0's "inside a hull certified at ρ̄ ≤ 0.1" if the frozen certificate needs ρ̄ > 0.1 (A10's passing point implies 0.106): does the bound apply to A7's G1 identifiability hull or to the controller certificate? Read literally, it would make 33-ii-T5 ineligible. | FR, before freeze |
| B-2 | Ratify my [PROPOSED] items: 33-ii switching schedule (§A4.3); w_v = 1 % J_nc/VM (§A7 item 6); NI tests in Holm family F2 (§A10.3); ladder step 32 → 16 trials; library vs 𝒱 split (R-A6-3); H10, H11; U2 display; Fig. 7 second panel; symbol choices S-6, S-7, S-8, R-A6-7 | A5 + A7 (FR1-4), A9 for notation |
| B-3 | A5 + A7 ratification of the R2 K2 text (§A10.2) | A5, A7 (FR §8-6) |
| B-4 | G-screen result (G1 by A7, G2 by A5) by 2027-02-12; admitted cells appended to §A11 by rule, or "none admitted" | A7, A5 |
| B-5 | A6: recompute the §6.2 budget table if the library set changes; A9: apply the §A13 edits and ID-3/S-5/S-6 to its plan | A6, A9 |

**C. Freeze mechanics**

| # | Item | Who |
|---|---|---|
| C-1 | Generate and record ROOT and the G2-HO hold-out seed in `prereg/thresholds.yaml` (never chosen after seeing results) | orchestrator / A8, at freeze |
| C-2 | `run_matrix.yaml` matching §A6.2 (124.9 CPU-h), secondaries in R4 order | A8 |
| C-3 | Lift Part A into `prereg/preregistration.md`, resolve all slots, remove all [PROPOSED]/[SLOT] tags | A1 |
| C-4 | FR Gate 3, then HOD approval | FR, HOD |
| C-5 | SHA-256 of the frozen files in DECISION_LOG, by **2027-02-26** | orchestrator |
| C-6 | Optional: public pre-registration DOI (Zenodo/OSF) so the abstract can carry a registration code (Energies IFA) — outbound, needs the user's go-ahead | user |

**D. Not blocking the freeze, but blocking later steps**
- Phase 4 start: workstation physical core count (U5); WSL2 install commands to the user at Phase 5 start (D-014).
- Discussion text: A3's full readings of Picallo 2022 and Ortmann 2020 (R6) before any Discussion is written.
- Snapshot A5's G2 scripts into `pilot_code/a5p3/` (A10 m-1).

## A18. Slots table (v0.1 §A13) — status
v0.1 slots S-A6, S-A8, S-A9 and S-FR are **filled** (A6 §2–§7; A8 §3–§7 with R4/R5 changes; A9 §3–§4 with §A13 edits; FR R1–R7). S-A5 is split into SLOT-A5-1…5 above.

---

# PART B — REPORT

## B1. Purpose
Rewrite the pre-registration (v0.1 kept unchanged) to apply every A1 edit in FR's interim rulings R1–R7 (D-013, binding), re-centre it on the null-result headline, reconcile IDs and symbols across A5, A6, A8 and A9, and leave slots only for A5's pending values.

## B2. FR edit checklist (FR §6 table) — all applied

| FR § | Edit | Where in v2 | Applied |
|---|---|---|---|
| A1 | Title final FR-A; new primary-contribution paragraph | §A1 | yes (verbatim; [X] = SLOT-A5-3) |
| A2 | H5 rewritten (33-ii-T5); H8, H9; H2 note; "P(win) ≤ 1/3" deleted | §A2 | yes (+ H10, H11 as marked additions) |
| A3.1 | PV 1.05 layout; Q limit formula; MV-rural ×2 as MV-mix + eligibility sentence | §A3.1 | yes |
| A3.3 | X₀ single definition; LinDistFlow removed; ‖X₀‖₂ per feeder × scaling | §A3.3 | yes (MV ×2 = 0.01786, from A7 `gate.log`) |
| A4.1–A4.4 | Mixture cell deleted; 33-iii predicted-null; label premise text; L ∈ {0, 30 min, ∞}; new §A4.4 | §A4 | yes |
| A4.3 | a_d 0.10 primary, 0.20 secondary in 33-iii | §A4.3 | yes |
| A5 | ρ̄, α slots in annual-mean normalisation; exact Wolfe + QP test; Prop. CERT wording | §A5 | yes |
| A6 | Count-conflict bullet deleted; F/R sets; per-cell table; main-8; U2 projected | §A6 | yes |
| A7 | writes not FLOPs; 32 Sobol; flags not exclusion; A6 §6.2 as budget table | §A7 | yes |
| A8 | 5/3 draws; inference rules; A8 seed tree; §A10.4 caveat deleted | §A8 | yes |
| A9 | VM non-inferiority wording in P1/P2; κ → CPS | §A9 | yes |
| A10 | Win/Tie/eligibility; absolute TOST arm; Holm F4 | §A10 | yes |
| A11 | OC-1…OC-13; KR-2 overlay kept | §A11 | yes |
| A12 | KR-1 triggered | §A12 | yes |
| A15 | α, α_sig, CPS | §A15 | yes |
| R7/D-014 | WSL2, spawn-safe, resumable | §A8.3 | yes (not an FR edit for A1, added for completeness) |

No FR edit was left unapplied.

## B3. Method
Read the binding rulings, A10's review and every Phase 3 report named in the header; took numbers only from named reports or preserved logs (one new lookup: MV-rural ×2 ‖X₀‖₂ = 0.01786 from `pilot_code/a7p3/gate.log` line 44). No simulations were run; no pilot was needed. No A5 interim scratchpad files were used.

## B4. Results / verdict
Part A is complete except for the eight A5 slots (§A17-A) and the decisions in §A17-B. My estimate of readiness for the freeze: **about 80 %** of the document (FR estimated 75 % before this rewrite). The rest is A5's certificate fix and G2 runs, FR's answer on B-1, and A5/A7 ratification.

## Issues identified
1. **B-1 (Major, new).** If A5's frozen certificate needs ρ̄ > 0.1 (A10's passing point gives 0.106, R3), the K0 definition (FR1-5: "inside a hull certified at ρ̄ ≤ 0.1") read literally makes every cell K0-inactive, so 33-ii-T5 would lose eligibility and F1 would be empty. FR must say which hull the bound refers to before the freeze.
2. **33-ii switching schedule was undefined** in A6/A8. I proposed one that mirrors A5's G2 (ii) design so G2 re-run and K2 runs share conditions (§A4.3). Needs ratification.
3. **ID clash between A9 and FR:** A9 used TP1–TP5 for topologies; FR R4 uses TP-n for tuning rows and R2/D-013 use T5 for the topology. I followed FR (topologies T1–T5, tuning TP-n); A9 must update.
4. **A8's projection-identity shortcut is wrong** for scaled bank outputs (ĉ·X_j with ĉ ∈ [0.7, 1.5] can leave 𝓗). Π_𝓗 must run for every arm (R-A8-6).
5. **Library vs certificate vertex set** were the same 110-element set in A6. After I-037 they should differ (q-extreme vertices are not regimes). Proposed split in R-A6-3; A5/A6 to confirm.
6. **R2 does not assign the VM non-inferiority tests to a Holm family**; I placed them in F2 [PROPOSED].

## Open questions
1. FR: B-1.
2. A5/A7: ratify the §A17-B2 list.
3. A9: accept the symbol choices S-5…S-8 and ID-3.

## What I could not do
- Fill any A5 slot (A5's outputs are not yet in `AGENT_REPORTS/phase3/`).
- Verify the G-screen candidates or G2-HO (owners A7/A5).

## Sources consulted
- Project files listed in the header; `pilot_code/a7p3/gate.log` (MV-rural ‖X₀‖₂); `pilot_code/a1p3/share33.out` (share table, v0.1); FR evidence logs as cited by FR (`pilot_code/frp3/`), not re-run.
- No external references were added; every cited paper is as verified in A3's master CSV, A5 §4.1 or FR R6.
