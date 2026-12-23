# A1 — Pre-registration document, DRAFT v2 (P3-T06; FR1-4; FR interim rulings R1–R7, D-013)

| Field | Value |
|---|---|
| Agent | A1, Principal Research Scientist |
| Date | 2026-12-22 (v2; task prompt 2026-12-19) · v2.1, 2026-12-22: D-015 applied (prompt `AGENT_REPORTS/_prompts/2026-12-22_A1_A5_after_D015.md`) · **v2.2, 2026-12-22: final fill, D-016/D-017 and I-043 applied** (prompt `AGENT_REPORTS/_prompts/2026-12-22_phase3_close.md`) · **v2.3, 2026-12-22: Gate 3 conditions applied (D-019) and the clipping ruling (D-018)** (prompt `AGENT_REPORTS/_prompts/2026-12-22_phase4_wave1.md`) · **v2.4, 2026-12-23: D-018 re-run entered by rule (RERUN-1…20), D-020 exact texts, D-021 (wolfe3), A5 §14.9(a) (B3 ISS wording), I-060; `prereg/` drafts written** (prompt `AGENT_REPORTS/_prompts/2026-12-23_A1_v24.md`) · **v2.5, 2026-12-23: orchestrator corrections: D-022 (tuning schedules), measured offline budget (I-059), 33-ii unit rule and sensitivity, fourth placeholder; §A10.2–§A10.3 outcome rules marked pending (I-062)** (prompt `AGENT_REPORTS/_prompts/2026-12-23_A1_v25.md`) |
| Task | Phase 3 wave 3, section "A1 — Pre-registration v2" (`AGENT_REPORTS/_prompts/2026-12-19_phase3_wave3.md`) |
| Supersedes | `A1_preregistration_draft.md` (v0.1, 2026-12-18), which is kept unchanged as the record |
| Binding inputs | `FR_phase3_interim_rulings.md` R1–R7 (D-013, binding); **`FR_blind_rulings_I039_I040.md` (D-015, binding; reverses the part of D-013 R2 that made 33-ii-T5 eligible), with its B-6 addendum (D-016)**; **D-017 (values frozen; 0 of 15 cells eligible; F1 empty; confirmatory null)**; I-043 (two reasons for a null kept apart); **`gate3/FR_gate3_decision.md` (D-019, Gate 3 PASS WITH CONDITIONS) and `gate3/FR_ruling_clipping.md` (D-018), binding**; D-014 (WSL2 approved by the user); `docs/PHASE3_BRIEF.md` (X₀ line amended per R3) |
| Also read | `A10_phase3_early_review.md`; `A5_G2_value_gate_and_CERT.md` (incl. addenda §7–§13, 2026-12-22, complete); `A7_G_screen.md`; `A6_method_specification.md`; `A7_G1_regime_gate.md` (§3–§4); `A8_software_architecture_and_runplan.md` (incl. §7.6 v3, wolfe2 and re-cost); `A9_figures_tables_plan.md`; `ISSUE_TRACKER.md` I-033…I-040; `DECISION_LOG.md` D-009…D-019; Gate 3 reviews `gate3/{A5,A6,A7,A8,A10}_review.md`; A8 §7.6 (e4)–(e6). **v2.4:** A5 report §14 (incl. §14.9); `a5p3/an4_box_*.txt`, `an4_old.txt` and A5's `code/an4.py` (values recomputed by A1 from A5's box pickles with `an4.cell`, read-only, where §14 does not print them); `phase4/FR_spec_rulings_D020.md`; DECISION_LOG D-020, D-021; ISSUE_TRACKER I-059, I-060; `phase4/A6_tuning_schedules.md` (referred to only); **v2.5:** `phase4/FR_ruling_tuning_schedules.md` (D-022), ISSUE_TRACKER I-059, I-061, I-062, A5's `run_g2b.py` header and `an3_33_rb0.25_ab0.15.txt` (file times) |
| Status | **v2.5:** v2.4 (the D-018 re-run entered by rule in every [RERUN-n] slot; D-020, D-021, A5 §14.9(a), I-060; §B2e) plus the orchestrator's five corrections (§B2f): D-022 applied (§A7 items 11–12, §A6.3, §A13 item 9, §A17 item 6); budget with the measured offline initialisation, **C ≈ 140 / 149 of 150 CPU-h**, to be confirmed at the checkpoint; the 33-ii one-seed-per-configuration rule stated beside the headline with two sensitivity variants (§A1, §A4.5, §A10.1); **the outcome rules of §A10.2–§A10.3 are under review (I-062) and are left unchanged until FR rules.** Re-derived by the unchanged rule: **0 of 15 cells is eligible, F1 is empty, confirmatory null study** (D-017). Values not printed in A5 §14 were computed by A1 from A5's box pickles with A5's `an4.cell` and are labelled. |
| Not | This is **not** the frozen version. Freeze (FR Gate 3 §1) only when (a) this file carries every edit (v2.5: done, except the outcome-rule text pending FR on I-062), (b) the D-018 re-run is entered by rule (**done, v2.4**), (c) the 7-day timing checkpoint and the ladder outcome are logged, including `offline_init` (I-059), (d) the projection is fixed: wolfe3 is ratified by A5 (D-021), but **any wolfe3 cap hit at the checkpoint reverts every arm to wolfe2 v2 before the freeze**; then the SHA-256 manifest (§A17 C) in DECISION_LOG, by **2027-02-26** (KR-6). `prereg/SHA256SUMS` is **not** created by A1: its existence unlocks the evaluation draws. HOD approval of D-013…D-022 is still pending. |
| HOD status | **PENDING HOD APPROVAL** (this draft is not approved by anyone). |

**Tags.** [FROZEN-CANDIDATE] text proposed for freezing as written. [RULED] text fixed by an FR ruling (cited). [PROPOSED] my design choice, needs A5/A7 ratification. [FACT] from a named report. **[SLOT-A5-n]** value produced by A5 (all filled in v2.2; the tag survives only in §A17 as a record). **[RERUN-n]** = a value of the D-018 re-run, entered by rule (§A17 A.2); **all 20 are filled in v2.4** and the tag survives only in §A17 A.2 as a record. G2 values in Part A are now D-018-box values unless labelled "pre-D-018", "full box" or "G2 v1"; Part B keeps earlier values as the record. **[PROPOSED]** items listed in §A17 B-2 were all ratified at Gate 3 (D-019) except the ladder step "32 → 16 trials", which is deleted; the tag is kept only to show provenance. **N-V / N-I** = the two reasons for a predicted null (§A4.5). Numbers quoted from A5's G2 v1 are labelled "G2 v1": they were measured without dither, without OU variability, without projection and with PV ratio 1.000 (A5 §5), and they are superseded by the K2-condition re-run at the frozen controller (A5 §9–§11) wherever it exists.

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
| **Primary contribution** [RULED: R2, verbatim; principal-finding sentence replaced by FR Gate 3 item 2 (D-019)] | "One primary contribution: a pre-registered, gated evaluation protocol and benchmark for adaptive sensitivity estimation feeding one fixed, learner-independent, stability-certified projected OFO Volt/VAR controller, in which an identifiability gate (G1) and a value-of-information gate (G2) are computed and reported before any learner is evaluated. The pre-registered principal finding is a quantified, physically explained null: in none of 15 feeder × regime-family cells did adaptive sensitivity estimation pass both the identifiability and the value-of-information gate. Where topology changes were identifiable (`case33bw`, five tie-switch configurations), perfect sensitivity knowledge is worth on average **0.19 %** of the no-control cost (95 % cluster-bootstrap CI **0.03–0.47**; t-interval upper limit **0.58**, so this bound is marginal), concentrated in one configuration (**0.52 %**) that was singled out post hoc and is reported as exploratory; where the value is larger (MV-rural restoration, **0.37 %**, CI to **0.54 %**), the changes are not identifiable within the data budget. The reasons are (a) recurring load/PV regimes are scale-type, (b) the certified closed loop is only second-order sensitive to model error, (c) a no-learning AC library identifier recovers most topology value, and (d) residual violations at high PV are reactive-capacity-limited. The NL-derived design point and its classical twins are evaluated as pre-registered methods inside this protocol." Values: D-018 re-run at the frozen controller (A5 §14.2–§14.3): 33-ii family 0.187 % [0.028, 0.473], t-interval [−0.210, 0.584]; T5 0.524 % [0.373, 0.713]; MV-rural ×2 (iii) 0.365 % [0.228, 0.536]. |
| **33-ii unit rule, beside the headline** [orchestrator v2.5 item 3; mandatory wherever the headline value is quoted] | "The 33-ii value (0.187 %) is the mean over the five tie-switch configurations with **one seed per configuration, 24 windows each** (A5's first seed); T5 alone was run with five seeds. Two other weightings are reported as sensitivity: all 216 windows pooled, so that T5 counts five times, 0.349 % (95 % cluster-bootstrap CI 0.057–0.482; t-interval upper 0.480); equal configuration weights with all five T5 seeds, 0.181 % (0.028–0.454; t-interval upper 0.560). Both means are below the 0.5 % floor, so neither changes eligibility. At (0.15, 0.10) the pooled value is 0.495 % (0.042–0.697), just below the floor." Whether the one-seed weighting was fixed before the G2 values were known **cannot be shown** (§A10.1). |
| **Controller dependence, beside the headline** [I-060; mandatory wherever the headline value is quoted] | "At the L2-only sensitivity setting (ρ̄, ᾱ) = (0.15, 0.10), under the same box, the 33-ii family value is 0.281 % (95 % cluster-bootstrap CI 0.006–0.800; t-interval −0.432 to 0.994). Its upper limit, 0.800 %, is above the 0.5 % floor, so the 33-ii null code holds at the frozen controller (0.25, 0.15) and not at (0.15, 0.10)." The null is **never** described as robust to ρ̄ (§A10.1). |
| Headline scope [D-017; I-043; D-019 item 2; mandatory with the sentence above] | The figures are per-window means (FR Gate 3 item 1). The average is over the `case33bw` topology family (33-ii, its K0 unit). **Banned (FR Gate 3 item 2):** "at most", "no learner can gain more than", "0 violation-minutes", and any blanket "learning adds nothing" wording, unless a measured value supports the phrase. Two reasons for a null are kept apart, cell by cell (§A4.5): **N-V, "no value to gain"**: the upper 95 % cluster-bootstrap CI of the G2 ceiling is below the 0.5 % J_nc floor; **N-V (marginal)** when that holds but the t-interval upper limit is above the floor (33-ii: **0.584**); **N-I, "value may exist but is not identifiable"**: K0 inactive within the declared data budget, the value not necessarily negligible (MV-rural ×2 (iii) **0.365 % [0.228, 0.536]**, G1 0/89). The ceilings are gaps between A5's untuned no-learning identifiers and the oracle bank, not bounds for every possible learner (§A10.1). ΔVM ceilings are reported per cell as measured: 0 in every cell except 33-iii (0.001 VM per window, max 1) and G2-HO (the same) (A5 §14.2–§14.5). |
| What is predicted [RULED: D-015 Q-2; D-017] | No learning win is predicted in any cell, each for a stated reason (N-V or N-I, §A4.5) fixed **before any learner runs**. **F1 is empty: 0 of 15 cells is eligible** (D-017), re-derived by the unchanged rule on the D-018 re-run (A5 §14): **0 of 15**. **The study is confirmatory for the null, not for a learning win:** its confirmatory tests are TOST equivalence and VM non-inferiority (F2), the mechanism ablation (F3) and the classical value-of-information contrasts (F4). **33-ii-T5 is not confirmatory:** it was selected after its G2 value was known, so it is a pre-specified **exploratory** contrast (OC-3, predicted T, set E); any positive result there is labelled exploratory and needs replication. urban-ii, the only K0-active screen cell, was **not admitted** (ring-288 ceiling **−0.002 %** [−0.220, 0.166], re-derived on its ring-288 unit under the shrunken box, D-018; A5 §14.4). A null K2 is a reported result, not a kill. |
| Prior expectation [RULED: R6] | The null is expected **in principle** from OFO robustness theory and experiment (Colombino et al. 2019/2020; Ortmann et al. 2020; Hauswirth et al. 2024; Zagorowska & Imsland 2025; Chan et al. 2025; He et al. 2026; reconciled with Picallo et al. 2022). The pre-registered question is its **size**, under recurring and topology regimes, with matched budgets and gates. |
| Denominator and scope [RULED: D-015, multiplicity] | "Cells were admitted by pre-registered gates; results are reported for all 15 cells; an admitted-cell result is conditional on the gate and is not evidence about unscreened feeders." Every result is quoted with its denominator (0 of 15 cells eligible; the cells and configurations it rests on), scoped to that cell, never generalised to a feeder class. |

## A2. Research questions and pre-registered hypotheses [RULED: R1, R2, R6; additions marked]

All hypotheses are stated with their predicted direction **before** any K2 run. Each maps to outcome rows OC-n (§A11).

| ID | Hypothesis (falsifiable form) | Predicted | Basis | OC |
|---|---|---|---|---|
| H1 (safety) | (a) With every estimate projected onto 𝓗, no run shows a certificate breach or sustained oscillation (KR-5). (b) **Violation-minutes are non-inferior** to B0 for every certified arm (upper 95 % CI of ΔVM ≤ +1 VM per event/revisit). Violation-minutes are reported for every arm and are not guaranteed to be 0. | Holds | Prop. CERT on the sampled operating envelope with the measured margin (§A5): `case33bw` closed-loop-year δ_out max 0.0125, every minute inside the certified region (A5 §7.8); MV-rural ×2 passes all three layers on its 874-vertex set (A5 §8.4). K2-condition G2 under the D-018 box (A5 §14): ΔVM ceiling 0 in every cell except 33-iii (0.001 per window, max 1). Absolute VM per window, B0 / droop: 33-iii 0.08 / 1.13; 33-iii unit f31 c35 0.52 / 6.54; MV-rural ×2 (ii) 0.10 / 5.58; **MV-rural ×2 (iii) 3.74 / 5.74** (B0 rose from 3.62 at the full box: the 10 % headroom loss; identical across estimators); 33-ii, urban-ii 0 / 0; comm-ii 0.00 / 2.79. B0 is below droop in every cell | OC-9, OC-10 |
| H2 (ceilings bound gains) | In every cell, the measured gain of the best learner over the best no-learning baseline does not exceed the G2 ceiling beyond its CI. **Note (R6):** the null is expected in principle from OFO robustness theory (§A1 list); the pre-registered question is its size. **Note (D-017):** G2 was measured with A5's untuned identifiers; H2 is therefore checked against the tuned comparator's own measured gap to U1 (and U2) in the K2 runs (§A10.1). | Holds | Definition of the ceiling (FR1-6) | OC-13 (and all K2 rows) |
| H3 (33-i, scale-type) | In 33-i every learner **ties** (TOST, §A10.2) with B0 and with the best Tier-1 arm on J_exc. | T (**N-I**; value ≈ 0, G2 v1) | G1 FAIL (directional residual ≤ 0.013 vs IV error 0.049, A7); G2 v1 ceiling −0.02 % J_nc | OC-1 |
| H4 (KR-4, 33-ii) | N1 (M0 + M1) does **not** beat B5 (Xu-style library identifier) on J_exc in 33-ii. | T or L (**N-V**) | K2-condition G2 under the D-018 box (A5 §14.2; F4 rows computed by A1 with A5's `an4.cell`): B0 − U1 1.77 % J_nc [0.33, 3.80], B0 − IMM 1.56 % [0.27, 3.44], so no-learning identifiers capture ≈ 88 % of the topology value; family ceiling 0.187 % [0.028, 0.473] (G2 v1: 86 %) | OC-4 |
| **H5 (33-ii-T5, exploratory)** [RULED: R2, amended by D-015 Q-2] | 33-ii restricted to T5 windows: N3 vs the best label-free Tier-1 arm, J_exc in W; VM non-inferior. **Predicted T.** **Pre-specified exploratory contrast, outside F1:** T5 was selected after its G2 value was known (G2 v1), so it is a post-hoc element; the test is run and reported as specified but is never called a confirmatory win. Any positive result is labelled exploratory and needs replication. The confirmatory eligibility unit for 33-ii is the whole family (all 5 configurations are K0-identifiable), whose mean ceiling (0.187 % [0.028, 0.473] at the frozen controller, D-018 box) is below the floor with its upper CI. **T5 itself has value and it is identifiable**; it is excluded from F1 only because it was selected post hoc. | **T** (written) | G1 PASS 5/5 (A7); K2-condition G2 under the D-018 box (A5 §14.2; unchanged to every printed digit): T5 0.524 % [0.373, 0.713], ratio-of-sums 0.348 %; a W needs N3 within 0.02 % J_nc of the oracle bank. At ρ̄ 0.15 (box): 0.765 % [0.542, 1.046], above the floor (§A10.1). G2 v1: 0.93 % | OC-3 |
| H6 (MV-mix, stiff feeder) | On MV-rural ×2 (one merged year), all learners tie with the best Tier-1 arm of set R in every family-tagged window. | T (**N-I**) | G1 FAIL in all families (0/89 in (iii)); dither signature 10–20× below σ_n (A7 §4.2). K2-condition G2 at the frozen certificate under the D-018 box (A5 §14.3): (ii) 0.025 % [−0.001, 0.058] (also N-V); **(iii) 0.365 % [0.228, 0.536]: the upper CI is above the floor, so value is not excluded; a tie is predicted because no estimator can identify the configuration within the data budget, not because the value is shown to be negligible**; the MV null rests on N-I (G1 0/89), and Results cite that, not the MV-mix TOST, which may be inconclusive (FR Gate 3 item 4); (i) 0.000 % (G2 v1, §8.2). Post hoc subset ≥ 0.28 ‖X₀‖ from base: 0.697 % [0.502, 0.905] (computed by A1 with `an4.cell` and A5's `an3.py` selection rule), **descriptive only** (selected after the run and by distance, not by K0; cannot be a unit under D-015 Q-2) | OC-8 |
| H7 (closed-loop identification) | An exploration-free LS estimator in the settled droop loop converges to the controller slope −1/k_q, not to the plant (an instance of Forssell & Ljung 1999). | Holds (deterministic demonstration) | FR §2.3(b) | OC-12 |
| **H8 (feeder screen)** [RULED: R2, D-015] | Every G-screen candidate feeder (§A4.4) has its G1 and G2 computed and reported, pass or fail. A feeder enters the K2 matrix **only** by the frozen rule (the family's K0-identifiable configurations are K0-active ∧ their G2 mean ceiling ≥ 0.5 % J_nc). All 15 feeder × family cells are reported in one table (§A4.5). | Reported (no direction) | R2, A10 S3; G1 and G2 done (A7 G-screen; A5 §9): 1 of 9 screen cells K0-active (urban-ii), not admitted (−0.002 %) | (Tab. 3; adds a cell only by rule) |
| **H9 (identifiability law)** [RULED: R2] | The pooled IV estimator error scales as σ_n/(a_d √N). Feeder stiffness (dither voltage signature vs σ_n) decides whether any learner can see a regime change within the declared data budget; this is the screening rule of H8. | Holds | A7 §4.1–4.2 (measured scaling); FR R1 check | (Fig. 3–4) |
| H10 (33-iii, predicted null) [PROPOSED, A1 addition] | In 33-iii (label unobservable to the local controller; KR-1 triggered), N3 ties with the best label-free Tier-1 arm of its arm set on J_post; VM non-inferior. The value of a prompt label (B8 vs B7) is reported descriptively. | T (**N-V**) | K2-condition G2 under the D-018 box (A5 §14.2): entry unit f31 c35 0.077 % [0.050, 0.114] (lib_ML, family-best arm); family 0.064 % [0.044, 0.086]; G2-HO 0.087 % [0.050, 0.132]; a 30-min label delay costs 0.16 % [0.09, 0.24] (computed by A1 with `an4.cell`). G2 v1: 0.16 % | OC-6, OC-7 |
| H11 (classical value of information) [PROPOSED, A1 addition] | The classical, non-AI value is positive and measurable: B6 and B7 beat B0 on J_exc in 33-ii; certified B0 beats droop B1 on J_exc and VM. | W (B6/B7 vs B0 in 33-ii; B0 vs B1) | K2-condition G2 under the D-018 box (computed by A1 from A5's box pickle with `an4.cell`): B0 − IMM 1.56 % [0.27, 3.44] (33-ii family), 5.28 % (T5), 0.44 % (33-iii); droop_ref − B0 +46.3 % (33-ii), +43.8 % with ΔVM +1.055 per window (33-iii); both droop rows untuned, so the B1 contrast will shrink after B1 is tuned (A6 §4.2). Under D-018 B1 keeps the full ±Q_max box while every OFO arm has (1 − a_d)·Q_max, so the OFO-vs-droop contrast is **conservative for OFO** (disclosed) | OC-11 |
| ~~H12 (urban-ii, conditional)~~ | **Withdrawn (D-017): urban-ii was not admitted** (ring-288 G2 mean ceiling −0.002 % [−0.225, 0.173]; family 0.031 %; A5 §9.2). Reason **N-V**: the configuration is identifiable (K0 3.26) and matters (B0 − U1 = 1.50 %), but a no-learning hull-centre estimate already captures all of it. Kept as a record; no test. | — | A5 §9.2; A7 G-screen | OC-14 (deleted) |

H10 and H11 are my additions so that every OC row of FR's table maps to a hypothesis (H12 is withdrawn); they introduce no new contrast beyond FR's OC-6, OC-7 and OC-11. "P(win) ≤ 1/3" (v0.1 H5) is deleted (R2).

## A3. Testbed [FROZEN-CANDIDATE; RULED: R3, R5]

### A3.1 Feeders and declarations

| Feeder | Role | Declaration |
|---|---|---|
| `case33bw` (pandapower) | **Primary.** K0-active in families (ii) and (iii). | 10-MVA base; peak load 3.715 MW. **Author-added, synthetic PV:** 6 units × 0.65 MW at buses 8, 13, 17, 24, 29, 32, all driven by **one aggregate SimBench PV shape** (A7 layout; **peak PV / peak load = 1.05**; R3 rejects A5's six-shape layout at 1.000, which sits on the FR2-2 boundary). Inverter S_i = 1.1 × 0.65 = 0.715 MVA. **Q limit (R3): Q_max,i(t) = min(0.44 S_i, √(S_i² − p_i(t)²))**, applied identically in G2 re-runs and K2 runs. Load profile: normalised SimBench MV-rural 2016 aggregate load; PV profile: normalised lv_RES + PV_MV aggregate (A7 §3.1). |
| SimBench `1-MV-rural--0-sw` | **Second feeder: cell MV-mix, one merged predicted-null year, PV ×2** (R5). ×3 only as a supplementary row. | lv_RES + PV_MV scaled ×2 (peak PV / peak load 1.92). DER buses 28, 17, 80, 12, 74, 82. S_i = 1.1 × scaled PV rating; Q limit as above. Tie switches: the 6 open loop switches. 2 of 89 restoration configurations (faults on lines 77, 78 via switch 199) are outside the hull and **dropped from the event set** (R5; A7 §4.3). Controller reference: **V_ref = 1.025 p.u. at the DER buses, no deadband** (the substation set-point is 1.025; with V_ref = 1.0 every OFO arm saturates Q and all ceilings are exactly 0) [FACT, A5 §8.1, §8.4; **frozen per feeder, D-017**]. **Controller certified at the frozen (ρ̄, ᾱ) = (0.25, 0.15) on A5's q-densified 874-vertex set** (`a5p3/VMV_mvr_x2.npy`; L2 contraction 0.98063 main / 0.98047 hold-out; L3 bound 0.98510 at the measured exit 0.0132; A5 §8.4; D-017). The A5 §8.2 G2 v1 runs used an uncertified (0.1, 0.1) controller and are superseded by A5 §11. **Not modelled on MV-rural:** the DER reconnect delay after restoration (A5 §11.1, §13 item 4). **Eligibility follows the K0 ∧ KR-2 rule; a high MV G2 ceiling alone does not make the cell eligible while K0 is inactive** (R5). |
| G-screen candidates | Admitted only by the §A4.4 rule | SimBench `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw` (R2). G1 done (A7 G-screen); G2 done (A5 §9.2): urban-ii, the only K0-active screen cell, is **not admitted** (−0.002 %); comm-ii 0.117 % (non-admitting row; D-018 box, A5 §14.4–§14.5). **No screen cell enters** (D-017). Declarations in §A4.4. |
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
| **33-ii** | `case33bw` (ii) | PASS 5/5 (7 d pooled) | **K0-active, not eligible, reason N-V** (family mean ceiling 0.187 % [0.028, 0.473] at the frozen controller under the D-018 box, upper CI < floor; the eligibility unit is the family because all 5 configurations are K0-identifiable, D-015 Q-2). Mechanism ablation runs here. **Sub-cell 33-ii-T5 = pre-specified exploratory contrast** (post hoc selection, D-015), outside F1. All 33-ii contrasts predicted T or L. | Operator-known by assumption (commanded switching); **unobservable to a purely local controller** (no topology channel; P3/P4 by design, P5 accepted problem setting; abstract level, A7 §4.5). The labelled banks B7/B8 are reference rows, not comparators (§A10.2). |
| **33-iii** | `case33bw` (iii) | Marginal PASS (1/28 at a_d = 0.10, 2 h; the pass disappears at σ_n ≥ 2.30·10⁻³ (ratio 1.150), FR R1) | **Predicted-null cell 33-iii, reason N-V** (KR-1 triggered; KR-2 below floor: entry unit f31 c35 0.077 % [0.050, 0.114]; family 0.064 % [0.044, 0.086]). Reported as a negative result in Results/Discussion; carries no claim. | **Unobservable to a purely local Volt/VAR controller** (no topology channel; P3/P4 by design, P5 accepted problem setting; abstract level). Context only: a DMS may receive the label late (P1, P2), but **no source gives a latency value**, so it is not a premise; latency is swept (§A4.3). Saleh 2019 does not carry this premise. |
| **MV-mix** | MV-rural ×2, (i) as background, (ii) switch windows and (iii) event windows tagged | FAIL in all families | **Predicted-null cell, one merged year, reason N-I** (A8 C5, accepted by R5). **Value is not excluded in (iii)** (0.365 % [0.228, 0.536], A5 §14.3); the null is predicted because no regime change is identifiable (G1 0/89). Per-family statistical isolation is knowingly given up; metrics are reported per tagged window type. Role: external-validity null on a stiff feeder. | As for the `case33bw` families. |
| **urban-ii** (not admitted) | SimBench `1-MV-urban--0-sw` (ii), entry unit = ring-288 windows | **K0-active** (ratio 3.26; 1 of 11 configurations, ring 288, via the transformer-loop fallback) | **Not admitted, reason N-V** (ring-288 G2 −0.002 % [−0.225, 0.173]; family 0.031 %; A5 §9.2; D-017). Reported G2 row only. | Operator-known by assumption (commanded switching); unobservable to a purely local controller (as 33-ii). |
| Other screen cells (8) | semiurb (i)–(iii), urban (i), (iii), comm (i)–(iii) | K0-inactive (§A4.5) | Reported only; comm-ii G2 reported as a non-admitting row (family 0.117 % [−0.058, 0.465]; A5 §14.5) | — |

### A4.3 Declared budgets, excitation, noise and event processes
- **Data budgets (A7):** (i), (ii): 7 d pooled multi-visit; (iii): W = 2 h single visit; 24 h reported as an upper-bound sensitivity on restoration-to-repair dwell.
- **Dither amplitude (R5, frozen):** **a_d = 0.10 Q_max primary in every cell; a_d = 0.20 Q_max secondary in 33-iii only** (secondary item 2, §A6.3). Reasons: 0.10 was the Gate 1 default fixed before G1; choosing 0.20 now would choose the setting that makes G1 pass; 0.20 gives 1.4·10⁻² p.u./min steps not checked against flicker limits; G2 shows a_d cannot make 33-iii eligible.
- **Measurement noise:** σ_n = 2·10⁻³ p.u. primary; {5·10⁻⁴, 5·10⁻³} only in the G1/G2 sweeps (A7 table 4.1).
- **Sub-15-min variability (synthetic):** load ±3 % OU (15 min), PV ±10 % OU (5 min) (A7 §3.5).
- **Voltage band (declared, unsourced):** 0.95–1.05 p.u. Not changed after the G2 results (A5 §4.4).
- **33-ii switching schedule** [PROPOSED, A1; **ratified at Gate 3** (A5, A7 with C4, A10; D-019); mirrors A5's G2 (ii) design (A5 §3.3) so that the G2 re-run and the K2 runs share conditions (A5's G2 windows start at 05:00 from q = 0, immaterial at τ ≤ 1 h); A8 implements it in `schedules.py`]: per schedule draw, each of T1–T5 is assigned to 24 days of the simulated year (**120 distinct days, drawn without replacement**, assignment and days drawn from the draw's schedule stream) [A7 C4]; the network switches from base to T_k at 06:00 and returns to base at 24:00. The W = 2 h post-switch window starts at 06:00. Every entry is tagged first-occurrence or repeat.
- **33-iii event process** (declared, swept; no cited reliability source, X4): fault events at λ_ev = 12 per simulated year (primary; {4, 24} supplementary); faulted line uniform over the admissible configurations; restoration-to-repair dwell **D_r = 2 h primary** (24 h supplementary); after repair, return to the base topology. **Onsets [A7 C1, text as given, year length corrected by A7 (I-053)]:** "Exactly λ_ev events per draw-year (fixed count). Onset minutes are drawn uniformly without replacement from the 527,040 minutes of the simulated year (366 days, 2016 profile year), from the draw's schedule stream. An onset whose interval [t, t + max(W, D_r)] overlaps an earlier event's interval is redrawn. The G2 used four fixed onsets (08, 12, 17, 20 h); K2 uses the uniform rule, so night events (low PV, low value) are included and the K2-condition ceiling is expected to be below the G2 value." **[RULED: D-020 item 3, text as given]** "An onset whose interval [t, t + max(W, D_r)] passes the last minute of the simulated year (or of the episode) is redrawn."
- **Reconnect at the event minute [RULED: D-020 item 2, text as given]:** "At the event minute, every DER on a bus re-energised by the restoration switching has p = q = 0 for 5 min. Its set-point q_c (OFO) or droop state (B1) is reset to 0, and its dither is 0 while it is disconnected. The rule is A5's G2 rule, applied to every arm. MV-rural: not modelled (§A3.1)." A8 ports A5's G2 code verbatim and cites its file and line here before the freeze (D-020 item 2).
- **PV clip [RULED: D-020 item 4, text as given]:** "PV output after OU variability is clipped to [0, 1.1 × rating] on every feeder (rating = S on `case33bw`). The MV-rural G2 had no upper clip; the share of PV-minutes affected is reported in Tab. S." Measured (A5 §14.9 b): the share is 0 on MV-rural ×2, urban and comm, so the MV ceilings are unaffected.
- **MV-mix event and switch process** [PROPOSED, A1 v2.2; **ratified at Gate 3 with A7 C1, C2, C5** (D-019)]: the same event process (**λ_ev = 12 per year**, kept by FR Gate 3 item 4; D_r = 2 h; onsets as above) over its 87 admissible configurations, and the §A4.3 switching rule over its 7 (ii) configurations (24 distinct days each, drawn without replacement). **Collisions [A7 C2, text as given, day count corrected by A7 (I-053)]:** "(iii) onsets are drawn only from minutes of non-switch days (198 days = 366 − 168); no fault occurs on a switch day. The 168 switch days are drawn without replacement. Everything else is family-(i) background, tagged as such." The simulated year is the 366-day 2016 profile year; counts and onset ranges refer to 366 days. λ_ev = 24 stays a declared **supplementary** run (FR Gate 3 item 4; A6 C6's λ_ev = 36 and A10 C-4's 24 × 6 draws × 5 seeds are refused, with reasons recorded in I-049).
- **Label latency (R1, swept, not sourced):** **L ∈ {0 (= B7), 30 min, ∞}** primary. **L = 2 h is dropped from the primary**: with D_r = 2 h and W = 2 h a 2-h label arrives when the window ends and repair restores the base topology, so B8(2 h) ≡ B8(∞) on J_post. L = 2 h returns only with D_r = 24 h (supplementary). In 33-ii, B8 runs at L = 30 min only (R4).
- **First vs repeat tag:** every event and every regime entry is tagged first-occurrence (FWT-type) or repeat (BWT-type) (A3 §3.3).

### A4.4 Pre-registered gates G-screen and G2-HO [RULED: R2]
Both gates admit a cell **only** by the frozen rule below; the denominator is always reported. No new K2 stress cell is added (R2: higher PV, larger noise, faster events and an estimate-dependent VM design were each assessed a priori and not adopted).

**G-screen (owner A7, then A5 for G2).** [RULED: R2; D-015 Q-1–Q-4, A-3]
- Candidate list (frozen before any number): SimBench `1-MV-semiurb--0-sw`, `1-MV-urban--0-sw`, `1-MV-comm--0-sw` (8, 11 and 7 open line switches).
- Declaration per candidate: lv_RES + PV-type sgens scaled to peak PV / peak load = 2.0 ± 0.1 (s = 3.600 / 6.791 / 6.366, A7 G-screen §1.2); the same G1 procedure and budgets as A7 (§A4.3, §A10.1), including G1's constant Q_max = 0.44 S (A7 G-screen §1.5); G2 as in §A10.1 with the frozen controller.
- **DER buses** [D-015 Q-1, insert]: "DER buses: the buses of the six largest individual PV-type units (rule a; tie-break by sgen index). The largest-total-PV-per-bus rule (b) is reported as a non-admitting G1 sensitivity wherever its set differs (semiurb, comm, MV-rural)." The frozen MV-rural set (28, 17, 80, 12, 74, 82) is rule (a) and stays.
- **Ties** [D-015 Q-4]: every open **line** switch (et = 'l') whose closure creates exactly one cycle, including comm's remote-station CB line switches; bus–bus couplers excluded. A loop_line_switch-only sensitivity is reported for comm (ii).
- **Transformer-loop fallback** [D-015 A-3, disclosure]: Methods state that 6 of 11 urban rings close only through the HV/MV transformers and that the family-(ii) rule was amended mid-run (after a crash, before any (ii) number existed for urban) to find the loop through the transformers, opening lines only. **The sole K0-active configuration (ring 288) is such a ring.** A sensitivity "MV-only loops" is reported (urban-ii is then K0-inactive). Every fallback configuration is AC-validated.
- **Entry unit** [D-015 Q-2, insert in §A10.2 item 4]: the family's K0-identifiable configurations, fixed by G1 before any G2 value. For **urban-ii the entry test is the ring-288 sub-cell** (its windows only), declared blind to its G2; the family mean is reported alongside. This choice raises the admission chance compared with the family mean, and is disclosed.
- **Entry rule:** a feeder enters the K2 matrix iff the entry unit of some family is K0-active **and** its G2 mean ceiling is ≥ 0.5 % J_nc. An admitted cell would have run under D-016 (R + B7, 5 draws × 10 seeds, 6-month episode, own 70 CPU-h ceiling outside the core). **Outcome: no screen cell entered** (D-017).
- **comm-ii** [D-015 Q-3, insert]: "comm-ii: K0-inactive by 0.6 % (inside the seed spread; flips under rule b). G2 reported for transparency; non-admitting." G2 on the family, ring 221 shown descriptively. No extra seeds are added. **Value (D-018 box, A5 §14.5):** family 0.117 % [−0.058, 0.465] (N-I and N-V (marginal), §A4.5); ring 221 0.308 % [0.114, 0.530], descriptive (low-J_nc days; ratio-of-sums 0.095 %).
- Every candidate's G1 and G2 (where computed) are reported, pass or fail (H8), in the 15-cell table (§A4.5).
- **Time box:** results by **2027-02-12**; otherwise the screen is reported as not done and nothing enters.
- **Status (2026-12-22, final):** G1 (A7 G-screen §7) and G2 (A5 §9) complete, inside the time box. urban-ii ring 288 **−0.002 % [−0.220, 0.166]** under the D-018 box (A5 §14.4: trajectories identical to the full box; family 0.031 %): **not admitted**. comm-ii family 0.117 %: non-admitting. **No screen cell enters the K2 matrix.**

**G2-HO (owner A5).**
- Closed-loop G2 of 33-iii with a library that misses a **seeded, stratified 7-of-28 hold-out** (the seed is frozen in `prereg/thresholds.yaml`). **Strata (as run by A5 §10.1):** quartiles of ‖S_k(α = 1) − S_base‖₂, draw counts (2, 2, 2, 1). v2.1 said "stratified by directional residual"; A5's run used the distance from base. I adopt A5's definition because it is the one that produced the value; Gate 3 to note the change (§A17 B-7). The held-out configurations stay in 𝓗 (architectural) and are withheld from every arm's offline set and from the offline episodes.
- **Entry rule:** it enters as a cell only if its mean ceiling is ≥ 0.5 % J_nc; otherwise it is reported as a G2 result ("library completeness is not binding").
- Prior expectation [FACT, FR R2 `fr_r2_heldout.log`, static]: withholding one configuration costs a static mean 0.024 % J_nc; 27 of 28 configurations have a near-duplicate. A predicted null a priori. **Closed-loop value under the D-018 box: 0.087 % [0.050, 0.132]** (A5 §14.2, A5's declared seed 20261222); held-out windows only 0.165 % [0.043, 0.294] (IMM_HO); HO − full library 0.023 % [0.002, 0.051] (both computed by A1 with `an4.cell`) → **not a cell: "library completeness is not binding"** (N-V). **Rule (A5 Gate 3 Q1 ii):** the frozen-seed re-run value replaces the earlier value whatever it is; G2-HO is reported only and changes no eligibility code. **Procedure:** at the freeze the seed is replaced by the `thresholds.yaml` seed and the row is re-run before tuning (A5 §13 item 6).

### A4.5 All 15 feeder × family cells [RULED: D-015 multiplicity; values FACT from the named reports, ratios ANALYSIS from A7's tables]

K0 ratio = (largest directional residual inside the G1 identifiability hull) / (pooled IV error at the budget), at σ_n = 2·10⁻³, a_d = 0.10; K0 active iff > 1 (K0 does not change under D-018, because a_d is unchanged). **G2 = step-1 ceiling vs the oracle bank U1, the per-window mean of (c − c^orc)/J^nc_W over windows, % J_nc** (FR Gate 3 item 1), W = 2 h (per day for (i)), on the entry unit, at the frozen controller (ρ̄, ᾱ) = (0.25, 0.15) under the K2 run conditions **and the D-018 set-point box**. The ratio of sums is a reported secondary column. 95 % CIs are cluster bootstrap. Every G2 entry is the D-018 re-run value (A5 §14; `an4_box_*.txt`), entered by rule (§A17 A.2); the null codes are re-derived by the unchanged rule on these values.

**Null reason** [I-043; FR Gate 3 item 2; fixed before any learner runs]:
- **N-V, "no value to gain":** the upper 95 % cluster-bootstrap CI of the G2 ceiling is below the 0.5 % J_nc floor.
- **N-V (marginal):** N-V, but the t-interval upper limit (over the unit's configuration means) is above the floor. Applied by rule.
- **N-I, "value may exist but is not identifiable":** K0 inactive; the regime change is not identifiable from the data within the declared budget. The value is either not computed, or not shown to be below the floor.
- Both N-I and N-V apply when K0 is inactive **and** the upper CI is below the floor.
- **Literal-reading sensitivity (B-1; A6 Gate 3 Q2, accepted):** "Under the literal reading of K0 the 33-ii, 33-iii and urban-ii codes would read N-I instead of N-V; F1 is empty under both."

| # | Cell | K0 ratio | K0 | G2 per-window mean ceiling [95 % CI] (entry unit), D-018 box | Ratio of sums (secondary) | Null reason (re-derived) | Admission status | Flag |
|---|---|---|---|---|---|---|---|---|
| 1 | 33-i | 0.27 (0.013 / 0.049) | inactive | −0.02 % (G2 v1, the pre-registered cell; no K2-condition run). K2-condition **proxy** under the box (base topology, no event, 96 background windows, 1 seed; not the pre-registered cell): −0.006 % [−0.011, −0.001] (A5 §14.6) | −0.002 (proxy) | **N-I** (value ≈ 0) | predicted null | — |
| 2 | 33-ii | 15.1 (0.739 / 0.049; 5/5 configurations) | **active** | **0.187 [0.028, 0.473]** (unit = family, **one seed per configuration, 24 windows each**; t-interval [−0.210, 0.584], 5 configurations; ρ̄ 0.15, box: 0.281 [0.006, 0.800], I-060. Sensitivity: all windows pooled (T5 × 5) 0.349 [0.057, 0.482], t upper 0.480, at ρ̄ 0.15 0.495 [0.042, 0.697]; equal configuration weights with all T5 seeds 0.181 [0.028, 0.454], t upper 0.560; §A10.1) | 0.076 | **N-V (marginal: 5 configurations; t-interval upper 0.584; ρ-dependent)** | **not eligible** | ρ-sensitive: upper CI 0.800 at ρ̄ 0.15 (§A10.1, I-060) |
| 2a | 33-ii-T5 (sub-cell) | (part of row 2) | active | 0.524 [0.373, 0.713] (ρ̄ 0.15, box: 0.765 [0.542, 1.046]) | 0.348 | none: value exists and is identifiable | **exploratory (E), outside F1, whatever its value** | post-hoc sub-cell (D-015) |
| 3 | 33-iii | 1.15 (0.636 / 0.553; 1/28, f31 c35) | **active** (fragile: vanishes at σ_n ≥ 2.30·10⁻³, ratio 1.150) | **entry unit f31 c35: 0.077 % [0.050, 0.114] (lib_ML, family-best no-learning arm; t-interval [0.027, 0.126], 6 days); IMM chosen on the unit 0.049 % [0.025, 0.078]; family 0.064 % [0.044, 0.086]; largest configuration 0.245 % (f6 c34, lib_ML)** [FR Gate 3 on A7 C3 / A10 C-7; the family-best rule makes the larger value primary, against the null] | 0.075 (unit); 0.034 (family) | **N-V** | **not eligible**; predicted null (KR-1) | near-threshold K0 |
| 3a | G2-HO (33-iii, 7-of-28 hold-out) | — | — | 0.087 [0.050, 0.132] (held-out windows 0.165 [0.043, 0.294]) | 0.046 | **N-V** | not a cell; reported only | frozen-seed re-run at freeze (§A4.4) |
| 4 | MV-rural ×2 (i) | 0.009 (0.005 / 0.582) | inactive | 0.000 % (G2 v1, uncertified controller; not re-run under the box) | — | **N-I** (value ≈ 0, G2 v1) | predicted null (MV-mix) | — |
| 5 | MV-rural ×2 (ii) | 0.29 (0.166 / 0.582) | inactive | **0.025 [−0.001, 0.058]** (t-interval [−0.016, 0.065], 7 configurations) | 0.006 | **N-I + N-V** | predicted null (MV-mix) | — |
| 6 | MV-rural ×2 (iii) | 0.21 (1.224 / 5.951) | inactive (0/89) | **0.365 [0.228, 0.536]** (t-interval [0.208, 0.521], 89 configurations; p90 0.741) | 0.191 | **N-I only: upper CI above the floor; value not excluded** | predicted null (MV-mix); the MV null rests on G1, not on TOST | value not excluded (I-043); reconnect delay not modelled |
| 6a | MV-rural ×2 (iii), configurations ≥ 0.28 ‖X₀‖ from base | — | inactive | 0.697 [0.502, 0.905] (15 configurations; computed by A1) | 0.085 | — | **descriptive only, post hoc** (selected after the run, by distance, not by K0; cannot be a unit, D-015 Q-2) | post hoc |
| 7 | semiurb (i) | 0.03 | inactive | not computed | — | N-I | not admitted | — |
| 8 | semiurb (ii) | 0.57 | inactive | not computed | — | N-I | not admitted | — |
| 9 | semiurb (iii) | 0.12 | inactive | not computed | — | N-I | not admitted | — |
| 10 | urban (i) | 0.01 | inactive | not computed | — | N-I | not admitted | — |
| 11 | **urban (ii)** | **3.26** (1/11, ring 288) | **active** | **−0.002 [−0.220, 0.166]** (ring 288; t-interval [−0.213, 0.208]; family 0.031 [−0.006, 0.061]) | 0.141 (ring 288); 0.062 (family) | **N-V** | **not admitted** (D-017; re-derived on ring 288 under the D-018 box) | 1 of 11 configurations; transformer-loop fallback |
| 12 | urban (iii) | 0.48 | inactive | not computed | — | N-I | not admitted | 1 of 171 dropped for the hull |
| 13 | comm (i) | 0.06 | inactive | not computed | — | N-I | not admitted | — |
| 14 | comm (ii) | 0.994 | inactive (by 0.6 %) | **0.117 [−0.058, 0.465]** (family; t-interval [−0.307, 0.542], 7 configurations; ring 221 0.308 [0.114, 0.530], descriptive) | 0.020 (family); 0.095 (ring 221) | **N-I + N-V (marginal)** (t-interval upper 0.542 > floor; coded by the §A4.5 rule) | not admitted, G2 reported | **near-threshold N-1**; flips under DER rule (b) |
| 15 | comm (iii) | 0.42 | inactive | not computed | — | N-I | not admitted | — |

Sources: K0 for rows 1–6 from A7 G1 §4.1, §4.3–4.4 (all recomputed by A7 at Gate 3), rows 7–15 from A7 G-screen §3–§7. G2 under the D-018 box from A5 §14 and `a5p3/an4_box_33_rb0.25.txt`, `an4_box_mvr_x2.txt`, `an4_box_urban.txt`, `an4_box_comm_33i.txt` (every value checked against these files): rows 2, 2a, 3 (family, IMM-on-unit), 3a, 5, 6, 11, 14 and the 33-i proxy. **Computed by A1** with A5's `code/an4.py` (`an4.cell`; B = 2,000, rng 0, day clusters for single-configuration cells) on A5's box pickles, because A5 §14 does not print them: row 3 unit lib_ML [CI] (`arm='lib_ML'`), largest configuration, row 3a held-out windows and HO − full library, row 6 p90, row 6a. Row 4 from A5 §8.2 (G2 v1). Rows 2a, 3a and 6a are sub-rows, not cells. The ratio-of-sums column uses the same arm as the per-window mean (v2.3's urban value 0.071 was lib_ML's; the per-window arm is cheb_centre).

**Totals under the D-018 box (15 cells): K0-active 3 (33-ii, 33-iii, urban-ii), each N-V (33-ii marginal). K0-inactive 12, all N-I; of these, the value is bounded below the floor in 2 (MV-rural (ii), comm-ii (marginal)), ≈ 0 in 2 (33-i, MV-rural (i), G2 v1), not computed in 7, and not excluded in 1 (MV-rural (iii)). Eligible: 0 of 15** (unchanged from D-017; no eligibility changed under the shrunken box).

## A5. Shared controller (identical for every OFO arm) [FROZEN-CANDIDATE; RULED: R3, D-015 B-1; values FACT from A5 §7 unless marked]

Interface, fixed for every estimator arm (A6 §2.2): measured data → shared IV front-end F_IV → the arm's estimate X̂ᴸ_t → **exact projection** X̃_t = Π_𝓗(X̂ᴸ_t) → projected OFO step.

1. **Projection [D-017; A5 §12.1; A8 §7.6]:** Π_𝓗(X̂) = argmin_{X∈𝓗} ‖X − X̂‖_F by the Wolfe min-norm-point algorithm in **`wolfe2.py` v2, SHA-256 `47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a`, implementing A5 (a) gap/KKT cold restart for exterior points and (b) output Σ w_s v_s with w ≥ 0 and |Σw − 1| ≤ 1e-12 asserted** [A8 Gate 3 C1, text as given; A5 C2 done]. The orchestrator archives that file; the copy in `pilot_code/a8p3_v2/wolfe2.py` (SHA-256 `e8885d09…`) is the pre-ratification v1 and is **not** the frozen projection. **wolfe3** (`src/cvvbench/control/wolfe3.py`, identical to `pilot_code/a8p3_v2/wolfe3.py`, SHA-256 `7f498a10b9986b8fedf309369adc960c024489e19a4348c57570c81cd224c6dc`) **is ratified by A5 [D-021; A5 §14.9 c], only for the four frozen vertex sets** (`case33bw` 613, MV-rural ×2 874, urban 109, comm 73), under the unit tests below: exterior KKT ≤ 2.1·10⁻¹¹; closed-loop difference to wolfe2 v2 1.8·10⁻¹⁵ Q_max over 10,080 ticks. **Revert rule [D-021]:** if the 7-day timing checkpoint logs any wolfe3 cap hit in any arm, every arm reverts to wolfe2 v2 before the freeze; any change to a vertex set repeats A5's test (`t_w3.py`) before use; the file is not changed otherwise. Disclosed: wolfe3 is less robust than wolfe2 on degenerate sets (A5's artificial stress set: 16 cap hits per 1,000 calls; wolfe2 0). The projection is warm-started from the previous active set and weights. Π_𝓗 is applied to **every** arm's output at every tick; no arm skips it by declaration (scaled bank outputs ĉ·X_j can leave 𝓗; §A16 R-A8-6). Fixed-iteration FISTA is **banned** (A10 R6, M-9; R3).
   - **Run-time setting:** absolute stop **abst = 1e-6·‖X₀‖₂ of the feeder** (not raw units; 60× tighter than raw on a p.u./MVAr feeder). Interior accuracy ≤ abst; the trajectory difference this causes stays at the tolerance and does not accumulate (A8 §7.6 c: ≤ 1.1·10⁻⁶ Q_max over 10,080 ticks).
   - **Certificate quantities** (δ_out, ρ̄_need, the L1–L3 checks, the D4 diagnostic of §A9 when quoted as a certificate number) use the **tight solver, abst = 1e-12·‖X₀‖₂** [A5 Gate 3 C3; abst = 0 hit the iteration cap in 115 of 3,000 calls], never the run-time setting. Tight mode is **not usable in closed loop** (A8 Gate 3: 18.5 s/day on MV B6).
   - **A5 condition (a):** the Wolfe gap test is kept, and for exterior points a KKT check with a **cold restart** on failure is kept (an absolute stop alone does not end exterior projections; the `j ∈ S` exit can fire with a residual gap).
   - **A5 condition (b):** the returned matrix is formed as **Σ w_s v_s from the stored vertices**, never x + X̂; on return the code **asserts w ≥ 0 and |Σw − 1| ≤ 1e-12**, so membership is checkable in the run log. With (b), the output lies in 𝓗 for any stopping tolerance, so the tolerance affects accuracy, not the certificate (A5 §12.1).
   - **Also required (A8 §7.6 a):** hits of the iteration cap are counted and logged per run, retried cold, and the in-hull point kept; 0/0 in the ratio test is guarded.
   - **Unit tests:** exterior points farther than abst from 𝓗: normalised KKT certificate ≤ 1e-8 (measured ≤ 5.6·10⁻¹⁴; tight mode agrees with A5's exact Wolfe to ≤ 2.1·10⁻¹⁶); points within abst of 𝓗 (interior or boundary): ‖Π̂ − X̂‖ ≤ abst (measured ≤ 1.0·10⁻⁶ ‖X₀‖; every vertex returns itself); A5's crash case reproduced and fixed (A8 §7.6 b). Projection failures in the 7-day closed-loop check: 0 (A8 §7.6 c).
2. **𝓗 = conv(𝒱)**, 𝒱 = A5's single frozen vertex set, the same set on which ρ̄ and α are certified and onto which every arm projects.
   - **`case33bw`: |𝒱| = 613** = X₀ + 612 AC sensitivities = 34 configurations (base, T1–T5, the 28 admissible restoration configurations) × load level α_L ∈ {0.2, 0.6, 1.0} of nominal × PV ∈ {0, rated} × common-mode q ∈ {−Q_max, 0, +Q_max} (Q limit per §A3.1). File `a5p3/VC612.npy` (+ X₀); σ_𝓗 = max vertex norm = 2.1186 (A5 §7.3).
   - **MV-rural ×2: |𝒱| = 874** = X₀ (AC, base topology, annual mean) + every declared configuration (base, A7's (ii) and (iii)) × 3 operating points (peak load without PV, maximum reverse flow, annual mean) × q ∈ {−Q_max, 0, +Q_max}; file `a5p3/VMV_mvr_x2.npy`; σ_𝓗 = 1.995 (A5 §8.4; D-017). MV-rural ×3 (supplementary): 793 vertices.
3. **OFO step:** q_c,t+1 = Π_Q[q_c,t − α (X̃_tᵀ(V_t − V_ref) + ρ q_c,t)]. **Set-point box [RULED: D-018, `gate3/FR_ruling_clipping.md`]:** for every arm that carries dither a_d, Q = {|q_c,i| ≤ (1 − a_d)·Q_max,i(t)}, Q_max,i(t) per §A3.1 recomputed every tick from the locally measured p. q_c is re-projected onto the current box **before** the dither is added, so in the 1-min quasi-static model the dither never clips (D = I).

| Arm or run | Set-point box | Why (D-018) |
|---|---|---|
| Every dithered OFO arm: B0, B2–B10, N0–N3, U1, U2, and the **unprojected safety-pair arms** | (1 − a_d)·Q_max = 0.90·Q_max at a_d = 0.10 | Same box for all, so the certified-vs-uncertified contrast isolates the projection only |
| a_d = 0.20 secondary | 0.80·Q_max | Its cost includes the 20 % headroom; stated as such |
| **B1 droop** (no dither) | full ±Q_max,i(t) | Real inverter capability; the OFO-vs-droop contrast (F4) becomes **conservative for OFO**; disclosed |
| No-dither probe-cost secondary | full ±Q_max,i(t) | The probe cost then includes the headroom loss; reported in two parts, headroom and excitation |

   The 10 % loss of usable Q is a real cost of probing, charged to the dithered architecture and disclosed. A tick in which the box shrinks below the previous q_c is a moving-constraint step outside the fixed-set contraction statement: it is logged as a **box-change minute** (per arm and cell, KR-5 log, §A9 D5) and reported. V_ref = 1 p.u. at the DER buses on `case33bw`; **1.025 p.u., no deadband, on MV-rural** (§A3.1). **(ρ̄, ᾱ) = (0.25, 0.15) on every feeder**, each normalised by its own annual-mean X₀ (D-017).
4. **Dither:** d(t) i.i.d. U(−a_d Q_max, a_d Q_max) per inverter, from the CRN dither stream, added to the box-projected set-point q_c in **every** OFO arm (B0, B5–B8, U1, U2 included); B1 droop has no OFO and no dither. **B3 [RULED: D-020 item 9, text as given; B3's section is A6 §4.4, which D-020 cites as §4.3]:** "B3: |q_c| ≤ (1 − a_d)Q_max(t); applied q = q_c + ξ_t with |ξ_i| ≤ a_d Q_max,i(t), enforced by uniform scaling (count logged); a_x ≤ a_d. ξ_t replaces the dither and does not enter the set-point recursion." a_x is calibrated by the rule in A6 §4.4 (§A17 item 6). q then never clips, so D = I as for every other arm.

**Normalisation.** ρ̄ = ρ/‖X₀‖₂² and ᾱ = α‖X₀‖₂² (A5's convention; on `case33bw` ‖X₀‖₂² = 1.1312 in 10-MVA p.u.).

**The certificate in three layers (A5 §7.4)** — the operating map is q ↦ Π_Q[q − α(X̃ᵀ(V − V_ref) + ρq)] with X̃ ∈ 𝓗, X the true AC sensitivity and Q the D-018 box. **Dither enters only through the D-018 set-point box (1 − a_d)·Q_max(t); box-change minutes are outside the certificate and logged** [A5 Gate 3 C5 as amended by FR]. Without the box the certificate would not cover clipping (A5 Gate 3 C1: 56 of 64 clip masks give contraction ≥ 1); the measured share of inverter-minutes at the limit at the full box was 3–4 % (33-ii), 13–14 % (33-iii), 9 % (MV-rural (iii)), 0–2 % (urban, comm) [A5 C1, pre-D-018]. Under the box the L1–L3 status at (0.25, 0.15) **stands: pass** (A5 §14.8). The applied q = q_c + d still lies in |q_i| ≤ Q_max,i(t), the set from which the sampled envelope was built, so the envelope exit (≤ 0.0649) and the L3 margin (0.0305) are unchanged; the U2-arm hull exit in the re-run G2 windows is not larger under the box (max 0.0172 in 33-iii, 0.0186 at the full box). The closed-loop year was not re-run (A5 §14.8 caveat). The re-run had 0 clip minutes in every cell; box-change minutes were 1.09 % of OFO arm-minutes on `case33bw` (ii, iii), 0.49 % in the 33-i proxy and 0 on the three MV feeders (A5 §14.7; G2 no-learning arms only, D-020 item 5).
- **L1 (estimate and truth in 𝓗; Colombino 2019 vertex-pair form):** λ_min(sym(X_iᵀX_j)) ≥ −0.1122 over all 613² pairs. It certifies nothing about the plant on its own, because **no sampled truth lies inside 𝓗** (exits up to 6.5 % from per-inverter mixed-sign q).
- **L2 (estimate in 𝓗, truth in a sampled envelope 𝓔; exact at every sample):** 𝓔 = 16,320 main samples (34 configurations × 24 days × 4 hours × 5 q-modes) + 4,000 hold-out samples = **20,320 AC truths**; ρ̄_need = 0.117.
- **L3 (truths not sampled; Weyl margin):** covering radius of 𝓔 (hold-out to nearest main sample) max **0.0305**, p99 0.018 — estimated from samples, not proved.

| Parameter (`case33bw`) | Frozen value [PROPOSED by A5 for freeze, A5 §7.7] | Source |
|---|---|---|
| ρ̄ (certificate, normalised by the annual-mean AC X₀) | **0.25** (ρ = 0.2828 in 10-MVA p.u.). ρ̄_need = 0.117 (L2); the λ margin 0.133 absorbs truths up to 0.0305 from 𝓔. **ρ̄ = 0.25 > 0.1 is reported as is** (R3). Per D-015 B-1 the Gate-1 bound 0.1 applies to K0's G1 identifiability hull, not to the controller; the paper states that 0.1 was a design target which the frozen controller exceeds. | A5 §7.4, §7.7 (`twoset*.log`, `certCC.txt`) |
| ᾱ (OFO step α; ε in A5's reports) | **0.15** (α = 0.1326 in 10-MVA p.u.) | A5 §7.7 |
| Worst-case contraction, truths in 𝓔 (exact, L2) | **0.98451 per minute**: τ = 64 min; c¹²⁰ = 0.152, so ≥ 85 % of any initial error decays within W = 2 h | A5 §7.7 |
| Worst-case contraction, any truth within 0.0305 of 𝓔 (L3 bound) | **0.99420**: τ = 172 min; c¹²⁰ = 0.50 | A5 §7.7 |
| Nominal pair (X̂ = X = X₀) | 0.96219: τ = 26 min | A5 §7.7 |
| Truth-in-hull distance in 𝓔 (exact Wolfe) | max 0.0631 (main) / **0.0649** (hold-out); median 0.0009 / 0.0084; q = 0 and common-mode q exits < 1 % | A5 §7.5 (`dout_env.txt`) |
| Closed-loop-year δ_out at the frozen (ρ̄, ᾱ) = (0.25, 0.15) | U2 arm, 527,040 minutes: **max 0.0125**, p99.9 0.0065, p99 0.0042, median 0.0013 (B0 arm, 15-min checkpoints: max 0.0090) [full box, pre-D-018]. True X is never exactly in 𝓗 but always close. Margin lemma at δ = 0.0125: λ_min + ρ̄ ≥ 0.111; contraction ≤ **0.98800** (τ = 83 min; c¹²⁰ = 0.235): **every closed-loop minute of the year is inside the certified region**. Base topology only; families (ii)/(iii) are covered by the G2-window exits (max 0.0191 → contraction ≤ 0.99010) | A5 §7.8, §10.2 (`yr_rb0.25.log`) |
| Rejected alternatives and the full grid [A10 Gate 3 C-8] | A5's grid (L2 main / L3 bound at δ = 0.0305): (0.0884, 0.113) FAIL (L2 1.00072); (0.13, 0.08) FAIL; **(0.15, 0.10)** L2 passes (0.99849; τ ≈ 11 h) but L3 fails (λ + ρ̄ ≥ −0.032), slower than W (A10 M-5) — **reported as the ρ sensitivity of the G2 ceilings (§A10.1)**; **(0.20, 0.10)** passes with an L3 contraction margin of only 3·10⁻⁵ (0.99997; L2 τ ≈ 150 min); (0.20, 0.15) L3 fails (1.0017); **(0.25, 0.15)** PASS, L3 0.99420; (0.25, 0.20) PASS, L3 0.99501; A10 reports (0.25, 0.10) also passes. **Reason for (0.25, 0.15):** the largest L3 margin in the grid (λ + ρ̄ ≥ 0.068; L3 0.99420) with L2 τ = 64 min ≈ W/2. File times are consistent with (0.25, 0.15) being fixed (`certCC.txt` 10:15:50, `twoset_grid.log` 10:16:04) before any K2-condition G2 value (first `resK2_*` 10:50; `case33bw` 11:16) [A5, A7, A10 Gate 3; file times are not tamper-proof] | A5 §7.4, §7.7, §10.2; gate3 reviews |
| MV-rural ×2 ρ̄, ᾱ | **0.25, 0.15** (frozen controller; ρ̄_need 0.109). Contraction L1 0.98115 / L2 main 0.98063 / L2 hold-out 0.98047; exact hull exit max 0.0126 / 0.0132; covering radius 0.0122; L3 bound c ≤ 0.98510. The old (0.1, 0.1) **fails** (L2 1.00152), so A5 §8.2's MV runs were uncertified | A5 §8.4 |

**Prop. CERT wording (Methods)** — A5 §4.1 wording (R6), with the §7 extension [A5 §7.7 positioning]:
> "Closed-loop stability does not depend on the learner. Every estimate is projected onto the convex hull of the declared AC sensitivity bank. We then apply the polytopic robust-monotonicity test of Colombino et al. [CDC 2019] to the vertex pairs (S_i, S_j) of that bank, and use a ridge term as in the robust feedback optimisation of Chan et al. [CDC 2025]. For reference we also give two elementary closed-form margins for spectral-norm balls (2√ρ; r* = √(ρ + σ_min²/2)). None of these results is claimed as new."
> Added: "Because the true sensitivity at the applied reactive set-points is not inside the hull, we certify the estimate-in-hull / truth-in-envelope pair exactly on a sampled operating envelope of 20,320 AC truths, and extend it to unsampled truths within a measured covering margin (0.0305 of ‖X₀‖₂) by Weyl's inequality; both steps are elementary extensions of the polytopic argument."

**B3 and the certificate [A5 §14.9 a, text as given; D-020 item 9]:** "For B3, whose bounded excitation ξ_t (|ξ_i| ≤ a_d·Q_max,i(t)) enters at the dither's position and not the set-point recursion, L1–L3 give **input-to-state stability** with respect to ξ: ‖q_c,t − q̄_c,t‖ ≤ c^t‖q_c,0 − q̄_c,0‖ + α‖X̃ᵀX‖·sup_s‖ξ_s‖/(1 − c), where q̄_c is the ξ ≡ 0 recursion driven by the same estimate sequence X̃_t ∈ 𝓗 and c is the certified contraction factor. This holds for any bounded ξ, including a state-dependent one, because the projection is non-expansive and the L1–L3 bound is uniform over X̃ ∈ 𝓗. Because ξ_t may depend on the state, the **incremental contraction between trajectories** is not claimed for B3. For every other arm the additive input (the dither) is exogenous and common, and contraction holds as certified." The ISS gain is large (≈ 43 on `case33bw`, A5), so B3's boundedness in practice rests on the box. **Wording: B3 is "stability-certified (ISS in the excitation)", never "contraction-certified".**

**Certificate scope [RULED wording: A5 §7.7; mandatory]:** "Stability is **certified on a sampled operating envelope (20,320 AC truths) with a measured covering margin**; voltage-limit violations are measured and reported, not guaranteed." Never "for all operating points". Methods list what is **not** covered (A5 §7.7):
1. true X farther than 0.0305 from every sampled truth (the covering radius is estimated from 4,000 hold-out points, not proved);
2. per-inverter mixed-sign q extremes beyond the sampled sign corners (the hull route fails there by 3·10⁻⁴ in λ at ρ̄ = 0.25) [A5 C5];
3. configurations outside the 34 declared, load outside the sampled profile year, PV above rated;
4. MV-rural: configurations outside the declared (ii)/(iii) sets; DER loss during (iii) reconnect (not modelled); MV-rural ×3 has a certificate but no K2-condition G2;
5. inverter dynamics (the OFO is quasi-static with a one-tick delay);
6. a full closed-loop year exists for the `case33bw` base topology only;
7. **box-change minutes** (PV ramps that shrink the D-018 box below the previous q_c): "contraction is certified for every minute with an unchanged box; box-change minutes are logged and reported" [D-018, certificate sentence].

"Stability-certified" for the plant (OC-10) is used for `case33bw` and MV-rural ×2 within this scope (A5 §7.8, §8.4); for B3 only in the ISS sense above.

## A6. Methods evaluated (Tier-1, FR1-7) and arm sets per cell [RULED: R3, R4]

### A6.1 Arm list (IDs frozen; specifications = A6 §4–§5, adopted)

| ID | Method | Role / twin | Label access | Offline AC library | Spec |
|---|---|---|---|---|---|
| B_nc | No control (q ≡ 0, no dither) | Defines J_nc and the absolute floor | none | no | A8 |
| B0 | Nominal X₀ OFO (no learning; **AC annual-mean X₀**, R3) | Floor of the OFO family | none | X₀ only | A6 §4.1 |
| B1 | Tuned IEEE-1547-type droop (no OFO) | Classical controller | none | no | A6 §4.2 (ranges illustrative, not verified against IEEE 1547-2018) |
| B2 | IV-RLS with dither | Classical adaptive | none | no | A6 §4.3 |
| B3 | Amuda-style RLS with built-in excitation | Prior-art adaptive ("-style", abstract level); stability-certified in the ISS sense only (§A5) | none | no | A6 §4.4; D-020 item 9 |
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

| Cell | Former A8 ID | Arms | Eval. draws × seeds | CPU-h, FR R4 (v1 classes) | (e4) median, central / conservative (ratified wolfe2 v2, no cuts) | **(e6) median, central, cuts 1–4** |
|---|---|---|---|---|---|---|
| **33-ii** (incl. exploratory sub-cell 33-ii-T5) | C2 | F, B8 at L = 30 min | 5 × 10 | 47.1 | 60.4 / 74.8 | **48.7** |
| **33-iii** (predicted null) | C1 | R + B7 + B8 at L ∈ {30 min, ∞} (13 arms) | 5 × 10 | 24.9 | 33.9 / 36.3 | **26.8** |
| **33-i** (predicted null; J_mix windows inside) | C3 | R | 3 × 10 | 12.6 | 17.9 / 19.4 | **13.9** |
| **MV-mix** (predicted null, merged year) | C5 | R, with U2 refreshed every 15 ticks (A8 ladder step 2) | 3 × 10 | 24.0 | 20.9 / 20.9 | **17.4** |
| **Safety pair** (unprojected B2 and N3, 33-ii, draws 0–2; **moved into the core**, FR Gate 3 item 6) | — | 2 arms, D-018 box | 3 × 10 | (was secondary 1, 4.1) | — | **+4.0 / +4.5** (central / conservative) |
| ~~family (iv)~~ | ~~C4~~ | deleted | — | 0 | 0 | 0 |
| Tuning TP-1 (`case33bw`) | T1 | 13 tuned arms × **32 trials (d ≤ 4) or 64 (N0–N3)** (§A7 item 4) × 3 tuning draws × 30 d × 1 seed | — | 9.6 | 10.4 / 12.7 (32 trials) | **6.3** (32 trials) |
| Tuning TP-2 (MV-rural) | T2 | 6 tuned arms × 32 trials (N3: 64) × 3 tuning draws × 30 d × 1 seed | — | 6.6 | 6.7 / 6.7 (32 trials) | **3.6** (32 trials) |
| Tuning parity (64 trials for N0–N3) | — | — | — | — | — | **≈ +3 / +3.5** (FR, scaled from A8's TP rows; measured at the checkpoint) |
| Validation V | V | AC validation suite, golden hashes | — | 0.1 | 0.1 / 0.1 | 0.1 |
| D-020 additions (D4 hourly in every arm plus every 15 min inside W-windows, item 1) | — | every arm | — | — | — | **≈ +7** (FR estimate, D-020; measured at the checkpoint) |
| Offline initialisation (D-020 item 7; **I-059, measured**) | — | B4, B9, B10, N0–N3: once per tuning trial; once per (arm, feeder) for evaluation | — | — | — | **+8.0 / +9.0** (measured by A6 on synthetic data, shared host, ±25 %; I-059); Step 0 and evaluation initialisation ≤ +0.9 (D-022 item 6); the 36-day recording adds about 0 (D-022 item 3) |
| **Core total** | | | | 124.9 | 150.3 / 170.8 | **116.8 / 123.6 without the pair and parity; ≈ 124 / 132 with them; ≈ 131 / 139 with the D-020 additions; **C ≈ 140 / 149 of 150 CPU-h with the measured offline initialisation, Step 0 and evaluation initialisation** (D-022 item 6), to be confirmed at the checkpoint; almost no margin on the conservative branch. If C > 150 at the checkpoint, the §A6.3 ladder applies unchanged (step (iii) acts first); no trial cut** |

Sources: A8 §7.6 (e4), (e6) (`budget_v4.txt`), replacing the v2.2 columns (A8 Gate 3 C2); FR Gate 3 items 3, 5, 6, 9. Timing on the ratified wolfe2 v2 at abst = 1e-6·‖X₀‖, median of repeated runs; MV-mix and TP-2 timed on the frozen 874-vertex set. **Central:** N3, B9, B10, N0–N2 cost B2 + 0.30 s/day; **conservative:** max(B2, B6) + 0.30 s/day (A6 Gate 3: NL estimates land outside 𝓗, so their cost grows with how fast they move; they are timed at the top of their η̃₁ range at the checkpoint). Host-noise envelope at maxima, cuts 1–4: 143.6 / 159.9. The D-018 box (an elementwise clip) was not in these timings; its cost is estimated as negligible [A8, ANALYSIS]. **Cuts 1–4 (A8 §7.6 e5) apply to every arm that has the cost** (FR Gate 3 item 9): (1) per-worker build cache; (2) no projection call for B0; (3) wolfe3, ratified (D-021; §A5 item 1), with its revert rule; (4) broadcast exact sensitivity. **Cut 5 (seed vectorisation) is not budgeted**; it is allowed only if golden-hashed before the checkpoint. Expected at median/central: core ≈ 124, + secondary 2 ≈ 138, + secondary 3 ≈ 145 (FR item 9).

- **Mechanism ablation (N0–N2) runs in 33-ii only.** Its post-switch W = 2 h windows are post-event transients, so M2 is still tested there. 33-iii carries N3 only.
- **Main-text 8 (frozen once, R4):** B0, B1, B2, B5, B6, B9, B10, N3; **U1 and B7 shown as reference lines.** B3, B4, B8, N0–N2 go to supplementary tables. Exception (A9 §3.1): if a cell's selected comparator is not among the 8, it is added to that cell's rows. U2 appears in the G2 figure and as an upper-bound row in Tab. 6 [PROPOSED; R4 is silent on U2's display].

### A6.3 Reduced-arm escalation, secondaries and re-budget ladder [RULED: R4]
- **Reduced-arm rule:** in a predicted-null cell, if N3 beats every arm of R, the cell is rerun with F before any claim (≈ 15.7 CPU-h in v1 cost classes; to be re-costed at the checkpoint). **The escalation has priority over every secondary.**
- **Secondaries** (R4 order, after the safety pair moved into the core; **S-T first, D-022 item 4**): (S-T) the sparse-density tuning check of §A7 item 11 (about 3 CPU-h; reported, never used), placed before secondary 2 under the first-misfit rule; (2) a_d = 0.20, 33-iii, set R, 3 draws (box 0.80·Q_max, D-018); (3) no-dither probe-cost run (B0, B5, B6, U1, U2), 33-ii, draws 0–2 (full box, D-018; probe cost reported as headroom + excitation).
- Everything else (λ_ev ∈ {4, 24}, D_r = 24 h with L = 2 h, MV ×3, IEEE-123, B0-LDF) is supplementary, after the core.
- **Freed hours go, in this order** (FR Gate 3 item 9): (1) the safety pair into the core; (2) tuning parity (§A7 item 4); (3) the escalation reserve, protected (15–18 CPU-h); (4) S-T, then secondaries 2 and 3, under "first misfit ends the list". Nothing is reallocated after outcomes exist.
- **Deterministic ladder [RULED: R4; FR Gate 3 item 3 (D-019); ratified B-2 items].** Applied **once**, at the 7-day timing checkpoint, from **timing only**, and logged in DECISION_LOG before the freeze:
  1. **Timing statistic [A8 Gate 3 C3, text as given]:** the projected core C is the sum of the rows above "at the **median of 3 repeated 7-day timing runs per arm** (1 seed, timing draw 2000) **on the production host** (WSL2 workstation, no other user load, D-014); the maximum is reported beside it". Learning arms are timed at the top of their η̃₁ range (A6 Gate 3). Frozen 𝒱 per feeder; wolfe3 run-time setting (D-021; wolfe2 v2 if the revert rule fires); D-018 box; `offline_init` timed (D-020 item 7). **[RULED: D-022 item 6, text as given]** "C includes the measured `offline_init`, Step 0 and D4 costs, all timed by the median of 3 runs on the production host; container figures are priors only."
  2. **If C ≤ 150:** run the core (including the safety pair and tuning parity). Then the escalation reserve, then secondaries 2 and 3, each only if the running total stays ≤ 150 CPU-h; **the first secondary that does not fit ends the list**.
  3. **If C > 150 [FR Gate 3 item 3, replaces v2.2 steps 3–4]:** take the steps in order, stopping at the first that gives C ≤ cap:
     - (i) drop secondaries 2–3;
     - (ii) U2 every 15 ticks on MV-mix (already applied);
     - (iii) MV-mix shortened to 6 months, **with event and switch counts scaled** (6 faults, 12 days per (ii) configuration per draw; the "possibly inconclusive" statement applies a fortiori) [A7 Gate 3 C5];
     - (iv) **seeds 10 → 8 in every core cell, for every arm**;
     - (v) cap raised to 170 CPU-h, if the wall-time projection meets KR-6 (core by 2027-04-30) with ≥ 14 days of margin;
     - (vi) seeds 8 → 5, every cell, every arm;
     - (vii) if the core still does not fit, KR-6 applies.
  4. **No step may cut trials, arms or twins.** The v2.2 step "tuning trials 32 → 16" is **deleted** (FR Gate 3 items 3, 5).
  5. **If 8 or 5 seeds prove too few:** no seeds are added after outcomes exist; the pre-stated realised-margin rule (§A10.4) makes the cell **"inconclusive"**, never "tie"; the learner seed SD is reported for each arm and cell.
- **Seeds stay at 10** (FR1-4 kept; FR Gate 3 item 3). A10 Gate 3 C-3's pre-emptive cut to 5 seeds is refused: it would lower the power of the harm-side and VM contrasts, which are the informative ones, while the learner seed SD is unmeasured.
- **Escalation priority:** the reduced-arm escalation has priority over every secondary. The runner order is core → escalation test → secondaries (ratified at Gate 3; A8). The escalation is funded from the protected reserve (15–18 CPU-h; A8 e6: 15.4–24.2) and otherwise from the workstation reserve outside the cap; it never cuts a planned cell.
- **No reallocation because F1 is empty** [RULED: D-016 (d)]: the core is run as planned; the null headline needs every cell (TOST in every cell, VM non-inferiority, F4, the safety pair, F3 and KR-4 in 33-ii, exploratory T5).
- **If the re-run makes a cell eligible** (FR Gate 3 item 8 a): it enters F1 by rule with its declared arm set and draws, funded by D-016's rule (outside the cap, 70 CPU-h ceiling, its own reduction order); FR rules only if more than one cell is admitted or the cell needs arms outside R and F.

### A6.4 urban-ii run-matrix consequence — **SUPERSEDED (D-016, D-017)**

v2.1 costed an admitted urban-ii cell with a bus-count proxy (47.0 / 69.8 CPU-h) funded from the core ladder. D-016 replaced that: an admitted gate cell would have been funded **outside** the 150 CPU-h core from the workstation reserve (ceiling 70 CPU-h incl. tuning; R + B7, 5 draws × 10 seeds, 6-month episode, 32 tuning trials; own reduction order U2/15 → 3 draws → "admitted, not run"), and could never trigger cuts in other cells. **D-017: urban-ii was not admitted** (−0.002 %), so no urban-ii cell, TP-3 row or reserve is planned. The v2.1 proxy table is not carried forward; the FR addendum (D-016) records the figures it saw.

## A7. Matched-budget rule [RULED: R4.1; A6 MB-1…MB-8 adopted]

1. **Budget vector** B = (n_float, n_write, n_off, n_trial) (A6's S, U, O, T, renamed to avoid symbol collisions, §A16):
   - n_float = persistent floats (estimates, covariances or precisions, memories, keys, bank entries, accumulators, buffers; front-end and feature pipeline when used);
   - n_write = **learned-parameter writes per simulated hour** (A6 MB-1), not data accumulators or features;
   - n_off = offline AC configurations used for estimation (𝓗 not counted, it is architectural);
   - n_trial = tuning trials.
   - **FLOPs and wall time are a reported primary metric (CPS, §A9), not matched.**
2. **Reference:** N3 at its frozen size.
3. **Offline set:** every arm that uses offline configurations uses the **identical** declared library set (0 % deviation). Other arms use n_off ≤ 1 (X₀).
4. **Trials [RULED: FR Gate 3 item 5 (D-019), text as given]:** "Every arm receives at least 8 Sobol trials per tuned dimension, rounded up to a power of 2 and at least 32. That gives 32 trials for d ≤ 4 (B2–B6, B9, B10) and 64 for d = 5–8 (N0–N3)." Scrambled Sobol over A6's declared ranges (log-uniform where marked), scramble seed fixed per arm; one configuration per arm per feeder, used in every cell of that feeder. This favours the learners, against our own prediction (A6 Gate 3 C4: equal trials would have favoured the predicted null). **Convergence report [A6 Gate 3 C4, text as given]:** "For every arm, the best-so-far J_tune against trial index is reported (Tab. S). An arm whose best trial lies in the last quarter of its sequence is flagged 'tuning not converged' in every result row. The tuned dimension count (B2 3, B3 4, B4 4, B5 3, B6 4, B9 4, B10 4, N0 5, N1 8, N2 5, N3 8) is stated next to each TOST result." An arm flagged "not converged" at 64 trials keeps its flag; no trials are added.
5. **Tuning data:** 3 tuning schedule draws (ids ≥ 1000) × 1 seed × 30-d event-dense episodes, disjoint from every evaluation draw (R4 table; A8 T1/T2). This supersedes A6's proposal of 2 draws × 2 seeds.
6. **Tuning objective:** J_tune = J_exc + w_v·VM per day, with w_v = 1 % J_nc per violation-minute [PROPOSED by A6 §7; ratified at Gate 3 for tuning only]. On MV-rural, controlled VM is 3.74 per (iii) window under the D-018 box (A5 §14.3), so **w_v dominates J_tune there** [A5 Gate 3, accepted by FR]. Trials with a KR-5 event are infeasible.
7. **Size knobs:** every non-oracle arm with a size knob (K, k_w for N1/N3; K_GP, C_GP for B9; d_a for B10) is set within ±5 % of N3 on n_float; k_w is chosen so that N3 matches B6 on n_write (A6 MB-5, MB-7).
8. **Flags, not exclusion (R4.1, A6 MB-6):** arms that cannot reach the band run at their natural size with an **L** (lighter) or **H** (heavier) flag. **No arm is excluded from the comparator set for being outside ±5 %.** An NL win over an L-flagged arm is reported with the budget ratio; an NL win over an H arm is conservative.
9. **Exempt:** U1, U2 (upper bounds), B_nc, B0 and B1 (no learned state): reported, never matched.
10. **Data:** identical measurement stream on the same CRN triple: V at DER buses, applied q, PV injection p, dither d. No arm receives AC truth, regime labels or future data beyond its row in §A6.1 (enforced by A8's `test_no_label_leak.py`).
11. **Tuning episodes and J_mix visits [RULED: D-020 item 6, text as given]:** "Tuning episodes and J_mix visits: as specified in `A6_tuning_schedules.md` (SHA-256 in the freeze manifest); any change after the freeze is an amendment (§A14)." Status: **approved with changes by FR (D-022, `phase4/FR_ruling_tuning_schedules.md`; A6 has applied the changes)**; its counts are not copied here except where D-022 states them. D-022 fixes, among others: **J_tune weights the families equally** (item 1); a J_mix block with no valid visit after **100 redraws** has no visit, logged (item 2); a **sparse-density check**: after tuning, the top 4 trials of every arm by J_tune are re-run on one 90-day episode per feeder (draw 1003, 12 events per year), and the rank correlation and whether the selected trial stays first are **reported, never used for selection or comparators** (item 4, secondary S-T); **if every trial of an arm is infeasible**, its rows read "no feasible configuration" in every cell, it is excluded from the comparator choice and counted as not beating its comparator, with no ruling and no added trials (item 8); **G2-HO is reported only** and the library and tuning set are complete (item 7). FR's constraints (D-020 item 6), all met: (a) tuning draws ≥ 1000, disjoint from evaluation and timing draws; (b) every arm sees the same episodes and streams (CRN); (c) every count fixed, none adaptive; (d) hold-out configurations never appear; (e) the J_tune weights fixed before any tuning run; (f) the same J_mix visits for every reporting arm.
12. **Offline phase [RULED: D-020 items 7, 8, text as given]:** "Exact accumulators (posterior precision, RLS information, counts) are formed from one pass over the E_off recorded days; iterative updates use N_pass = 3 passes over the same days. Per-arm classification: `A6_tuning_schedules.md`." **Recording [RULED: D-022 item 3]:** B0 (dither on, no learning), base topology forced, seed 0, on the dedicated recording key `cell = "REC"` (draw 1000, tuning draw class, refused before the freeze), over **36 profile days** spread over the year (day 10r + U{0,…,9}, r = 0…35); its streams are disjoint from every tuning, evaluation, timing and audit stream; **Γ̂₀ is pooled over the 36 days**, and offline surrogate day e uses recorded day e mod 36 (E_off = 200 and N_pass unchanged). The recording is shared by every offline arm. This replaces the single recorded day of the draft, which coincided with day 0 of a tuning episode (I-061); it favours the offline arms (N0–N3 and their twins B4, B9, B10), against the predicted null, and is disclosed. offline initialisation is repeated for every tuning trial (it depends on the tuned hyper-parameters) and run once per (arm, feeder) for evaluation with the frozen hyper-parameters, stored as checkpointed state (§A17 item 6). The one-pass rule favours B9, a classical twin of N3, and so leans toward the predicted null; it was chosen blind and is disclosed (D-020 item 8). A6 reading R-21 is overruled.

**Library and budget knobs [A6 Gate 3 C2, text as given]:** "Library (offline AC set, n_off): `case33bw` = A7's q = 0 set, N_b = 110 (A6 §6.2 table, unchanged). MV-rural ×2 = A7's 97-entry q = 0 bank, N_b = 97: N3 K = 82, k_w = 40 (C₂ = 15); B9 K_GP = 9, C_GP = 23; B10 d_a = 10. 𝒱 (613 / 874) is architectural and is not counted." On MV-rural, N3 n_float = 7,936; IMM 0.966, GP 1.048, B10 1.024, Xu-style 0.954 of it, all within ±5 % on n_float; on n_write, Xu-style and B10 are flagged L, as on `case33bw` (A6 `budget_mv.log`). The library is frozen; the v2.2 clause "recomputed if the library set changes" is deleted. KR-1 variant: not needed — family (iii) stays in the library because 33-iii runs (R1).

## A8. Schedule draws, seeds, common random numbers, inference [RULED: R5; A8 §4 adopted verbatim]

### A8.1 Counts
- **Evaluation draws:** **5** (ids 0–4) in the event-driven cells **33-ii and 33-iii**; **3** (ids 0–2) in **33-i and MV-mix**. **Tuning draws:** 3 (ids ≥ 1000), disjoint by construction.
- **Seeds:** **10** replicate seeds per (cell, draw), common random numbers (FR1-4 kept, FR Gate 3 item 3). Only ladder steps (iv) and (vi) of §A6.3 can lower this, for every arm of every core cell at once.
- **Unit:** one closed-loop **one-year** episode at 1-min ticks = (cell, draw, seed, arm).

### A8.2 Common random numbers and seed tree (A8 §4, verbatim adoption)
- All seeds come from `numpy.random.SeedSequence(entropy = ROOT, spawn_key = …)`; **ROOT is a fixed integer frozen in `prereg/thresholds.yaml`** (generated at freeze, not before).
- Streams: schedule (feeder, cell, draw, 0); OU load (…, seed, 1); OU PV (…, seed, 2); measurement noise (…, seed, 3); dither (…, seed, 4); learner-internal randomness (…, seed, 100 + arm_id); tuning draws ids ≥ 1000; **timing draw id 2000** (timing only; the runner refuses to write J, V or violation fields for draw ≥ 2000 in timing mode, A8 Gate 3); **SeedSequence branch `audit`, ids 0–4, reserved now** for the §A10.2 item 9 audit (FR Gate 3 item 6), funded from the escalation reserve.
- **Offline state [RULED: D-020 item 11, text as given]:** "The runner refuses to run an arm with an offline phase unless its offline state is loaded and its hash matches the recording and hyper-parameters (I-055)." Valid = the hashes of the recording, the hyper-parameters and the draw class match; the manifest records the offline-state hash; a test exists for every offline arm (B4, B9, B10, N0–N3). A recording on the timing draw (2000) is used for timing only; the runner refuses it on any other draw (D-020 item 7).
- Every stream is pre-generated in full as an array before the loop; `test_crn.py` asserts byte-identical exogenous, noise and dither arrays across arms of a triple.
- Environment pins (`_env.py`, imported first): `OMP/OPENBLAS/MKL/NUMBA_NUM_THREADS = 1`, `OPENBLAS_CORETYPE = Haswell`, threadpoolctl assertion; numba `parallel=False`, `fastmath=False`.

### A8.3 Execution platform [RULED: R7; D-014]
- The core matrix runs on the user's Windows workstation **under WSL2 (Ubuntu) with the same `uv.lock`** as the container (D-014, user-approved), so the Linux wheels and the container golden hashes apply. Native Windows CPython 3.13 is the fallback, with per-platform golden hashes and A8's tolerance test (every pre-registered metric ≤ 1e-9 relative), recorded in `env.json`.
- On every platform the runner is **spawn-safe** (no lambdas/closures; state passed explicitly or rebuilt from config; every entry point under `if __name__ == "__main__"`; `_env.py` imported first) and **resumable** (skip runs whose `manifest.json` has status OK). A CI job runs the smoke matrix with start method `spawn`. Results go to a local, non-synced directory excluded from real-time scanning; power and sleep settings fixed.
- These are implementation requirements; they do not change any pre-registered quantity. Physical core count (U5) is still open and affects only wall time.

### A8.4 Inference rules (replace v0.1 §A10.4 caveat)
- **5-draw cells (33-ii, 33-iii):** paired hierarchical bootstrap (resample draws, then seeds within draws), B = 10,000, percentile 95 % CI. **Robustness check:** draw-level t-interval (df = 4) on the 5 paired draw means. **A win, tie or non-inferiority is declared only if both agree; otherwise "inconclusive".** Justification [FACT, FR R5 `fr_r5_boot.log`]: with schedule-effect SD s_u = 1.0 the hierarchical bootstrap covers 0.873 at 5 draws (0.787 at 3); the draw-level t-interval is exact under normality whatever s_u.
- **3-draw cells (33-i, MV-mix) [A5 Gate 3 C6, text as given; FR]:** "resample event windows within draws, then seeds within windows (two-stage, draws as strata); the TOST uses this CI." This two-stage bootstrap is the TOST CI in every 3-draw cell, so the CI carries the window variance that the §A10.4 power calculation uses. Inference is stated as **conditional on the drawn schedules at the between-draw level only**. Justification for 3 draws: 33-i has no events and a fixed real profile year (s_u ≈ 0); MV-mix is predicted null by non-identifiability.
- **Every cell:** the between-draw variance component is reported.
- **Dither across arms:** the same d(t) realisation in every OFO arm (§A5 item 4), so trajectories differ only through X̂; the probe cost is measured by secondary item 3. **"B3 contrasts are paired on load, PV and noise streams only."** [A6 Gate 3 C8, text as given; B3 replaces the shared dither with its own excitation.]

## A9. Metrics (unified table; FR1-9, TV12, A3 GEM mapping) [FROZEN-CANDIDATE; RULED: R2, R4]

**Definitions.** Ticks t of Δt = 1 min. Per-tick cost on AC truth: c(t) = ½ Σ_{i∈DER} (V_i(t) − 1)² + ½ ρ ‖q(t)‖². Per-tick violation: v(t) = Σ_{i∈all buses} max(0, |V_i(t) − 1| − 0.05) (band 0.95–1.05 p.u., declared, unsourced). Superscript "orc" = U1; "nc" = B_nc. Event or entry e at time t_e; W = 2 h. All excess costs are paired on the same CRN triple.

| # | Metric | Symbol | Definition | Tier | GEM analogue |
|---|---|---|---|---|---|
| P1 | Violation-minutes during adaptation | VM_W | Σ_e #{t ∈ [t_e, t_e+W) : max_i dev_i(t) > 0}, per event/entry | **Primary (safety; non-inferiority endpoint where the cell's G2 VM ceiling < 1 VM per event/revisit)** (R2) | none |
| P2 | Violation integral during adaptation | VI_W | Σ_e Σ_{t∈W_e} v(t) Δt (p.u.·min) | **Primary (safety; reported with P1)** | none |
| P3 | Post-event transient excess cost | J_post | mean over events of Σ_{t∈W_e}(c(t) − c^orc(t)) / J^nc_W | **Primary** (33-iii, MV-mix event windows) | FWT (first) / BWT (repeat) |
| P4 | Excess cost over oracle | J_exc | whole run: (Σ c − Σ c^orc)/Σ c^nc, in % (33-i, MV-mix background). **"J_exc in W"** (33-ii switch windows; every W-window use): **per-window mean of (c − c^orc)/J^nc_W over windows**; the ratio of sums over windows is a reported secondary | **Primary** | ACC (sign-flipped) |
| P5 | Compute per step | **CPS** (was κ) | mult-adds and wall time per tick (median, p99), single thread | **Primary (reported, not matched)** | CPU time |
| P6 | Certificate breaches / sustained oscillation | n_br | ticks with X̃ ∉ 𝓗 after projection, or q-trajectory non-contraction for ≥ 30 consecutive ticks | Safety (KR-5) | none |
| S1 | Revisit recovery cost | J_rev | mean over repeat entries of Σ_{t∈W_e}(c − c^orc)/J^nc_W | Secondary | BWT (closed loop) |
| S2 | Revisit latency | T_ε | min τ ≥ 0 such that the 15-min trailing mean c̄(t_e+τ) ≤ (1+ε) c̄^orc(t_e+τ) + ε_abs; **ε = 0.10; ε_abs = 0.1 % of mean per-tick c^nc** (ε_abs was κ_abs in v0.1); censored at min(W, visit end), censored fraction reported | Secondary | learning curves |
| S3 | Mixture cost | J_mix | J_rev on the held-out mixture visits of 33-i (§A4.1 generator) | Secondary (predicted null) | FWT |
| S4 | Steady-state cost | J_ss | mean c over the last 50 % of each visit; non-inferiority margin 5 % vs best Tier-1 | Secondary | ACC |
| D1 | Estimator probe | E_{e,j} | ‖X̂(end of visit e) − X_j‖₂/‖X₀‖₂ vs every regime j's AC truth, **for both the raw estimate X̂ᴸ and the projected X̃**, with the per-arm compression ratio ‖Π(X̂ᴸ) − Π(X)‖/‖X̂ᴸ − X‖ [A6 Gate 3 C5] | **Diagnostic** (A9 §3.4 recommendation adopted) | R matrix |
| D2 | Estimator BWT / FWT | BWT_X, FWT_X | as A3 §3.3 (a) | **Diagnostic** | BWT / FWT |
| D3 | K0 excitation audit | λ_min/λ_max, IV error, dither signature | per 1-h window (A7 §3.5) | Diagnostic | none |
| D4 | Projection activity and truth distance | — | **[RULED: D-020 item 1, text as given]** "D4 (projection activity, truth distance δ_out) is computed at minute 0 of every hour and every 15 min inside each W-window, with the same schedule in every arm. It is a diagnostic, not an endpoint." Quantities: fraction of ticks with Π_𝓗 active; ‖X_true − Π_𝓗(X_true)‖₂/‖X₀‖₂ (δ_out audit); projection cap hits, cold restarts and membership-assertion counts per run | Diagnostic | none |
| D5 | Box-change minutes (D-018) | n_box | per arm and cell, ticks in which the (1 − a_d)·Q_max,i(t) box shrinks below the previous q_c; per-tick `box_change` flag in the run log [A8 Gate 3 C6] | Diagnostic; KR-5 log; reported (outside the certificate); **withheld for every arm before the freeze** (D-020 item 5) | none |

Ranking (FR1-9): safety metrics and post-event cost first; mean revisit cost is secondary (FR §2.3(c)).

**Aggregation rule [RULED: FR Gate 3 item 1, I-047; A10 Gate 3 C-1, text as given]:** "Every W-window endpoint, the floor, the TOST margin and the G2 ceilings use the per-window mean of (c − c^orc)/J^nc_W over windows. The ratio of sums is reported as a secondary." The outcome codes use the same rule. FR's reason: the rule was the definition of the floor and of the G1/G2 quantities before any value existed; it gives ceilings about 2× higher than the ratio of sums and wider TOST CIs, so it leans **against** the predicted null.

## A10. K0 / K2 definitions and statistics [RULED: R2, R5]

### A10.1 K0 (identifiability gate) and G2 (value gate), per cell
- **K0-active** iff at least one configuration has a directional residual min_c ‖X_k − c X_ref‖₂/‖X₀‖₂ greater than the pooled IV error at σ_n = 2·10⁻³ and the declared a_d and data budget, inside a hull that passes the **G1 hull compatibility test (q = 0)** at ρ̄ ≤ 0.1 (FR1-5, KR-1) [renamed, A10 Gate 3 C-9: the q = 0 vertex-pair test certifies nothing about the plant]. Status per cell = A7's G1 and G-screen (§A4.5).
- **[RULED: D-015 B-1, insert]** "'Certified at ρ̄ ≤ 0.1' refers to the G1 identifiability hull (family vertices ∪ (i) vertices, q = 0, vertex-pair test). The controller's certified ρ̄ (§A5) is a separate frozen parameter, reported as is; it enters K2 eligibility only through the G2 ceilings recomputed with the frozen controller."
- **Blinding disclosure (D-015):** B-1 was ruled **after** FR had seen A5's interim certificate values (≈ ρ̄ 0.12 passes, 0.088 fails), so it was **not blind**. FR states that this reading is favourable to a learning win relative to the literal one (the literal reading would make every cell K0-inactive and empty F1). Gate 3 reviewers must examine B-1 specifically. The frozen controller in fact needs ρ̄ = 0.25 (§A5).
- **G2 ceiling** (FR1-6): step 1 = (J_best no-learning − J_U1)/J_nc (also vs U2); step 2 = (J_B0 − J_library)/J_nc; mean, p90, VM; W = 2 h. **Before the freeze 33-ii (as a family, with T5 reported as exploratory) and 33-iii are re-run under the K2 run conditions** (a_d = 0.10 dither, OU variability, exact projection, frozen certificate (ρ̄, ᾱ) = (0.25, 0.15), Q limit per §A3.1, post-restoration reconnect delay at the event minute), with a droop (B1) row: **done** (A5 §10) and **repeated under the D-018 box** (A5 §14; §A4.5 rows 2–3a). MV-rural ×2 (ii)/(iii) was re-run at the frozen certificate on the 874-vertex set (A5 §11) and under the box (A5 §14.3; rows 5–6a); MV-rural (i) has only its G2 v1 value (row 4). urban-ii and comm-ii: A5 §9 and §14.4–§14.5 (rows 11, 14).
- **What a G2 ceiling is, and is not [D-017; mandatory in Methods and Limitations].** Each ceiling is the gap between the best of A5's **no-learning arms (B0, Chebyshev centre, lib_ML, IMM), one identifier design per feeder, untuned**, chosen after the run (**favourable to the null; the per-identifier values are given in Tab. S-x**) [A10 Gate 3 C-6: taking the minimum of 4 baselines lowers the ceilings; ≤ 0.024 % J_nc on the `case33bw` K0 units, but on MV (iii) lib_ML 1.046 against IMM 0.365 under the D-018 box, computed by A1 with `an4.cell`], and the oracle bank U1. It is **not** a bound on what every possible learner could gain: a better-tuned or differently designed estimator changes the no-learning baseline, and the MV identifiers are weak (linear pseudo-measurement model, A5 §13 item 5), so the MV ceilings are generous. **The operative bound is the gap to the oracle:** in every K2 run the tuned comparator's measured gap to U1 (and to U2) is reported next to the K2 contrast (OC-13), and no learner claim may exceed it. U1 and U2 differ by ≤ 0.017 % J_nc on `case33bw` under the D-018 box (computed by A1 with `an4.cell`; 0.013 at the full box, A5 §10.2).
- **Effect of the frozen controller on the ceilings [D-017 disclosure; mandatory in Results].** ρ̄ = 0.25 was set on certificate grounds (A5 §7.7: it certifies the covering neighbourhood and contracts within W; ρ̄ 0.15 does neither). A larger ρ̄ makes the closed loop less sensitive to model error, so it can lower the value ceilings. Under identical K2 run conditions and the D-018 box at both settings (A5 §14.2; `a5p3/an4_box_33_rb0.25.txt` and `an4_box_33_rb0.15.txt`; ρ̄ 0.15 / ᾱ 0.10 is L2-certified only, 1 seed in 33-iii):

| Unit | ρ̄ 0.25 (frozen) | ρ̄ 0.15 (sensitivity) | Verdict changes? |
|---|---|---|---|
| 33-ii family (K0 unit) | 0.187 [0.028, 0.473]; t [−0.210, 0.584] | **0.281 [0.006, 0.800]**; t [−0.432, 0.994] (best no-learning arm lib_ML; IMM at the full box) | Eligibility: no (mean < 0.5 at both). **The null code is controller-dependent (I-060):** the upper limit 0.800 is above the floor at ρ̄ 0.15, so N-V holds only at the frozen ρ̄. |
| 33-ii-T5 (exploratory) | 0.524 [0.373, 0.713] | **0.765 [0.542, 1.046]: above the floor, lower CI included** | Not for F1: T5 is outside F1 because of post-hoc selection, whatever ρ̄. Reported. |
| 33-iii family | 0.064 [0.044, 0.086] | 0.031 [0.008, 0.055] | No; here the frozen ρ̄ gives the **higher** ceiling |
| 33-iii entry unit f31 c35, lib_ML (computed by A1, `an4.cell`) | 0.077 [0.050, 0.114] | 0.091 [0.053, 0.138] | No: below the floor at both; here the frozen ρ̄ gives the lower value |
| G2-HO | 0.087 [0.050, 0.132] | 0.058 [0.016, 0.105] | No; frozen ρ̄ higher |
| MV-rural (iii) | 0.365 [0.228, 0.536] | not run (v1 at (0.1, 0.1), uncertified: 0.288) | No: N-I either way |

  So the frozen ρ̄ **lowers** the 33-ii ceilings (family by 0.09, T5 by 0.24 % J_nc) but **raises** those of 33-iii and G2-HO, and on MV-rural (iii) the K2-condition value exceeds the v1 value. The eligibility verdict (0 of 15) is the same at both ρ̄. The exploratory T5 contrast and the 33-ii family upper CI do depend on it, and this is stated where they are reported. **[I-060, mandatory]** At (0.15, 0.10) the 33-ii upper limit is 0.800 % J_nc, above the 0.5 % floor; this is stated beside the headline (§A1) and in this table, and the null is never described as robust to ρ̄. The 33-iii entry unit moves the other way (0.077 at the frozen ρ̄, 0.091 at ρ̄ 0.15), below the floor at both.
- **33-ii family unit: weighting rule and sensitivity [orchestrator v2.5 item 3; computed by A1 with A5's `an4.cell` and `an4.tint` on the box pickles; best no-learning arm chosen by the cell mean, as in every ceiling].** The headline unit uses **one seed per configuration, 24 windows each** (A5's first seed, `seed == 100`; 120 windows). T5 alone has five seeds (A5 §10.1). Sensitivity, reported and never used for eligibility:

| Weighting | (0.25, 0.15) frozen: mean [95 % cluster-bootstrap CI]; t-interval upper | (0.15, 0.10): mean [CI] | Arm | Changes eligibility? |
|---|---|---|---|---|
| One seed per configuration (**headline, primary**) | 0.187 [0.028, 0.473]; 0.584 | 0.281 [0.006, 0.800] | lib_ML | — |
| All 216 windows pooled (T5 counts five times) | 0.349 [0.057, 0.482]; 0.480 | **0.495 [0.042, 0.697]: the mean is just below the 0.5 % floor and the upper limit is above it** | IMM | No: mean < 0.5 at both |
| Equal configuration weights, all five T5 seeds | 0.181 [0.028, 0.454]; 0.560 | 0.271 [0.006, 0.768] | lib_ML | No: mean < 0.5 at both |

  Under the pooled weighting the code at the frozen controller would read N-V (t upper 0.480 < floor), not N-V (marginal). The orchestrator's "about 0.136" for the equal-weight variant is reproduced only if the best arm is chosen **per configuration** (0.136 [0.018, 0.330]; t upper 0.409), which is not the ceiling rule (one arm per cell); the table uses the ceiling rule. **Was the one-seed rule fixed before the G2 values were known? This cannot be shown.** The run design (T5 × 5 seeds, T1–T4 × 1) is in the header of A5's driver `run_g2b.py` and in A5 §10.1, but no document dated before the values fixes how the family mean weights T5's extra seeds: D-015 Q-2 (`FR_blind_rulings_I039_I040.md`, 2026-12-22 10:40 UTC) fixes the unit as the K0-identifiable configurations and is silent on seeds; the first file with the one-seed cell is A5's `an3_33_rb0.25_ab0.15.txt` (11:21 UTC), written after the result pickle `resK2_ii_iii_rb0.25_ab0.15.pkl` (11:16 UTC); `an3.py` was last modified at 11:32. File times are not tamper-proof. Disclosed in Methods. **Gate 3 finding (B-7 a, closed):** A5, A7 and A10 report file times consistent with ρ̄ = 0.25 being fixed before any K2-condition G2 value existed (§A5 grid row); file times are not tamper-proof.
- **Projection compresses estimator differences [A6 Gate 3 C5, text as given; mandatory with every tie]:** "Projection onto the thin hull removes roughly half of a random estimation error; differences between estimators are therefore compressed before they reach the controller. This is stated with every tie." Measured: median ‖Π(X + E) − Π(X)‖/‖E‖ 0.45–0.49 on `case33bw`, 0.33–0.45 on MV (A6 `pilot_code/a6g3/`). D1 reports it per arm (§A9). Projection costs a learner nothing relative to U2 (U2 is projected too).

### A10.2 K2 (value of the NL design point) — endpoints, win, tie, eligibility [RULED: R2 items 1–5]
**[PENDING FR RULING: I-062, Critical.]** The outcome rules in §A10.2 and §A10.3 (win, tie, lose, inconclusive, "exceeds prediction", VM non-inferiority) are under review: on synthetic checks they mislabel results (ISSUE_TRACKER I-062). **The text below is left unchanged until FR rules**; it is not frozen in this form.

Changes from v0.1 were made **before any learner run**, justified only by the no-learning G2 results, so they are not outcome hacking; they are logged as such (R2).

1. **Endpoints:** (a) excess cost over U1 — J_post in 33-iii and MV-mix event windows; J_exc in W in 33-ii; J_exc in 33-i and MV-mix background. (b) **VM as a non-inferiority (safety) endpoint** in every cell whose G2 VM ceiling is < 1 VM per event/revisit (all `case33bw` cells; **MV-rural: VM ceiling 0, max 1 per window, although controlled VM is non-zero and Q-capacity-limited, identical across estimators** (A5 §8.2; confirmed at the frozen certificate under the D-018 box: VM ceiling 0, controlled VM 3.74 per (iii) window, Q-limited, A5 §14.3), so NI applies there too). **Criterion:** the upper 95 % CI of ΔVM (arm − B0) ≤ +1 VM per event/revisit. A VM **reduction** of ≥ 1 is required for "win" only in cells whose VM ceiling is ≥ 1.
2. **Win** (per cell, Holm family F1; **F1 is empty under D-017, so no win test is run** unless the re-run makes a cell eligible by rule; the definition is kept because it defines the "exceeds prediction" pattern of item 9): relative reduction of the comparator's excess cost over U1 ≥ **Δ_K2 = 15 %** **and** absolute reduction ≥ **0.5 % of J_nc** (per-window mean of (c − c^orc)/J^nc_W, §A9 aggregation rule), 95 % CI excluding 0 in favour of N3, **and** VM non-inferior. Δ_K2 and the floor are **not** lowered (A5 §4.4).
3. **Tie** (TOST, Holm family F2): equivalence margin **= max(±Δ_K2/2 of the comparator's excess cost, ±0.25 % of J_nc)**, significance level α_sig = 0.05 per side (90 % CI inside the margin), on the per-window mean (§A9 aggregation rule). Reason: in 33-ii the comparator's excess was ≈ 0.31 % J_nc (G2 v1; 0.19 % at the frozen controller), so a purely relative ±7.5 % margin would be ±0.023 % J_nc and equivalence would be undemonstrable by construction (R2). **At the frozen values the absolute arm ±0.25 % J_nc binds in every K2 cell** (7.5 % of any measured ceiling is ≤ 0.06 % J_nc). Because the 33-ii family (0.187 %) and 33-iii (unit 0.077 %, family 0.064 %) ceilings are themselves below 0.25 %, the upper ("N3 better") side of the TOST is **structural** there [A10 Gate 3 C-9]: the margin exceeds the whole ceiling, so TOST in 33-ii/33-iii is in effect a harm-side non-inferiority test; **the informative side is harm** (N3 worse than the comparator by more than 0.25 %), and this is stated with the result. On MV-mix (iii) windows (ceiling 0.365 %) both sides are informative.
4. **Eligibility for an NL-positive outcome = K0-active ∧ KR-2 mean ceiling ≥ 0.5 % J_nc** (mean, because K2 tests a mean; p90 reported), the ceiling judged on schedule draws disjoint from the K2 runs. **[RULED: D-015 Q-2, insert]** "The eligibility unit is the set of K0-identifiable configurations of the family, fixed by G1 before any G2 value. 33-ii-T5 was selected after its G2 value was known (G2 v1); it is reported as a pre-specified exploratory contrast (OC-3) outside F1. Any positive result there is labelled exploratory and needs replication." Units and values (D-018 box, A5 §14; re-derived by the unchanged rule): 33-ii = the family (all 5 configurations K0-identifiable; 0.187 % [0.028, 0.473] → not eligible, N-V (marginal)); 33-iii = **entry unit f31 c35: 0.077 % [0.050, 0.114] (lib_ML, family-best no-learning arm); IMM chosen on the unit 0.049 %; family 0.064 %; largest configuration 0.245 %** (FR Gate 3 on A7 C3 / A10 C-7; the comparator is the family's best no-learning arm, so the larger unit value is primary, against the null) → not eligible, N-V; urban-ii = the ring-288 windows (−0.002 % → not admitted, N-V); MV-rural, semiurb, comm: no K0-identifiable configuration (N-I; MV-rural (iii) value not excluded). **Eligible cells: none, 0 of 15.** In a non-eligible cell the only admissible confirmatory outcomes are tie, lose or inconclusive (KR-2 overlay, §A11).
5. **Comparator:** the best **non-oracle** arm in the cell's information set **among all arms, flagged or not** (R4.1), chosen on the **tuning draws** by the primary endpoint and frozen before evaluation; the test-set rank is also reported (A9 §3.3). In every `case33bw` cell and MV-mix the comparator is **label-free** (labels are unobservable to the local controller, §A4.2): **B7 (L = 0) and B8 are mandatory reference rows, never comparators.** Expected comparator in 33-ii-T5: B6 or B5. Any positive T5 result (exploratory) must be worded "for a controller without a topology channel" and reported next to the B7 gap (FR §6.2: no claim on operator-known labels without the labelled bank).
6. **Lose:** the CI of (a) excludes 0 against N3, or VM non-inferiority fails.
7. **Inconclusive:** none of the above, or the two 5-draw procedures disagree (§A8.4). Reported as such, never as a tie.
8. **Mechanism credit (KR-3; 33-ii only):** M1 credited only if the CIs of (N1 − N0) and (N3 − N2) both exclude 0 in favour; M2 likewise with (N2 − N0) and (N3 − N1). Otherwise the mechanism is not claimed.
9. **"Exceeds prediction" in a non-eligible cell [PROPOSED, A1 v2.2; ratified at Gate 3; audit criteria RULED by FR Gate 3 item 6 (A10 C-5 amended)]:** if N3 meets the item-2 win pattern in any cell, or an N3 gain exceeds the comparator-to-U1 gap, or N3 beats every arm of R, it is reported as an **unexpected** finding (unadjusted CI, never "confirmatory", never "win"), with its G2 ceiling and the comparator's gap to U1 beside it, and audited. **All of the following must pass:**
   - (a) `test_no_label_leak` passes on the frozen code tree;
   - (b) the budget flags (L/H) are reported;
   - (c) the gain reproduces, same sign and ≥ half the size, on 5 fresh seeds of the same draws (SeedSequence branch `audit`, ids 0–4, reserved now, §A8.2; funded from the escalation reserve);
   - (d) N3's cost is not below U1's cost by more than U1's 95 % CI half-width.

   If all pass, the result is reported as **exploratory**, with the reduced-arm escalation run first. If any fails, it is reported as a **defect**, with the failing criterion named.

### A10.3 Statistical procedure
**[PENDING FR RULING: I-062; text unchanged until FR rules.]**

- **Unit:** one closed-loop one-year run = (cell, evaluation draw, seed); per-run metrics aggregated over events/entries.
- **Paired difference:** Δ = m(arm) − m(comparator) on the same CRN triple; relative effects as the ratio of means.
- **CIs:** per §A8.4 (hierarchical bootstrap + draw-level t in 5-draw cells; two-stage window-then-seed bootstrap, draws as strata, in 3-draw cells); BCa as a sensitivity check.
- **Multiplicity (Holm), families fixed now:**
  - **F1** = K2 win tests in **confirmatory admitted cells only**, Holm across them [RULED: D-015]. **Empty (D-017): 0 of 15 cells eligible; urban-ii not admitted.** No confirmatory test of a learning win is run. 33-ii-T5 (OC-3) is **not** in F1.
  - **E** = pre-specified exploratory contrasts, reported with unadjusted 95 % CIs, never called confirmatory: OC-3 (33-ii-T5). [PROPOSED label "E"; D-015 names no family]
  - **F2** = equivalence (TOST) tests in every cell where a tie is predicted, **and** the VM non-inferiority tests [PROPOSED: NI tests placed in F2; R2 does not name their family]. **F2 is the primary confirmatory family of this study** (confirmatory null, D-016 d, D-017): OC-1, OC-2, OC-6, OC-8 (TOST) and OC-9 (VM NI) per cell, Holm across F2. **"The study-level confirmatory-null statement is an intersection–union claim (all F2 tests must pass); Holm controls the per-cell claims."** [A5 Gate 3, accepted by FR] If any F2 test is inconclusive (e.g. MV-mix), the study-level statement is not made and the paper says so; the per-cell claims stand on their own, and the MV null rests on N-I (G1), not on TOST;
  - **F3** = mechanism ablations (4 contrasts, 33-ii);
  - **F4** = classical value-of-information contrasts (OC-11) (R2).
  - G2 ceilings and descriptive comparisons (OC-7, OC-13) are not tested.
- **Reporting rule [RULED: D-015, insert]:** "Cells were admitted by pre-registered gates; results are reported for all 15 cells; an admitted-cell result is conditional on the gate and is not evidence about unscreened feeders." Every K2 result carries its denominator (cells screened; configurations the result rests on).
- **Missing or failed runs:** solver non-convergence or a crash is counted and reported per arm; re-executed once with the same seed; never silently dropped; never outlier-trimmed. CERT_BREACH runs are reported (KR-5).

### A10.4 Power and minimum detectable effect [FACT: A5 §10.4 variances; ANALYSIS: A1 v2.2 margin check]
**Inputs (A5 §10.4, from G2 replicates, 80 % power, two-sided 5 %):** SE² = s_b²/N_w + s_w²/(N_w·n_seed), s_b = between-window SD of the IMM excess, s_w = paired IMM − B0 seed SD (proxy for an arm contrast), N_w = distinct event or switch windows.

**Correction to one A5 assumption.** A5 gave 33-iii two cases: events shared across seeds (60 windows) or drawn per seed (600 windows, "A1 §A8.2: the seed fixes the event process"). §A8.2 keys the schedule stream on (feeder, cell, draw), **not** on the seed, so events are **shared across seeds within a draw**. The 60-window case applies; the 600-window case does not.

**Check against the §A10.2 tie margin (±0.25 % J_nc, binding in every cell).** TOST at α_sig = 0.05 per side has 80 % power at a true difference of 0 when margin ≥ (z₀.₉₅ + z₀.₉₀)·SE = 2.93·SE (normal), or ≥ (t₀.₉₅,₄ + t₀.₉₀,₄)·SE = 3.67·SE for the draw-level t-interval with 5 draws (§A8.4 requires both procedures to agree). Required margin = factor × SE:

| Cell | Variance source | N_w | SE | A5 MDE (2.80·SE) | TOST needs (normal / t, df 4) | vs ±0.25 | Verdict |
|---|---|---|---|---|---|---|---|
| 33-ii-T5 (E) | measured (T5, 5 seeds) | 24 × 5 = 120 | 0.041 | 0.12 | 0.12 / 0.15 | below | adequately powered |
| 33-ii family | **proxy:** T5 SDs on all windows (T1–T4 ceilings are smaller) | 120 × 5 = 600 | 0.018 | 0.05 | 0.05 / 0.07 | below | adequately powered, if the proxy holds |
| 33-iii | measured (2 seeds) | 12 × 5 = 60 (shared events) | 0.030 | 0.08 | 0.09 / 0.11 | below | adequately powered |
| 33-i | **not measured** (no G2 replicates for (i)) | 3 draws, whole-year J_exc | — | — | — | unknown | **unverified**; the §A10.4 rule decides at analysis |
| MV-mix, (iii) event windows | **measured on MV-rural ×2 (iii)** [A5 Gate 3 C4; A7 C6]: s_b = 1.398 (IMM excess, 2,136 windows, 1 seed; s_w borrowed; full-box run, not re-estimated on the D-018 re-run). Urban / comm proxies (normal both; A8 C7): s_b 0.769 / 1.775, s_w 0.153 / 0.090 | 12 × 3 = 36 (§A4.3; λ_ev = 12 kept, FR Gate 3 item 4) | measured ≈ 0.23; proxies 0.128 / 0.296 | — | measured: needs ≈ 270 / 420 windows (normal / t) [A7 C6; A5: 269]; urban proxy 0.38 (82 windows), comm proxy 0.87 (432 windows) | **above** | **"possibly inconclusive" accepted** (FR Gate 3 item 4); the MV null rests on N-I |
| MV-mix, (ii) switch windows | measured [A7 C6]: s_b 0.150 (IMM) to 1.575 (lib_ML) | 7 × 24 × 3 = 504 | — | — | N_w needed 3–535 vs 504 planned | proxy-dependent | adequate with the IMM SD (A5 C4); **proxy-dependent** with the lib_ML SD |

**Caveats.** The learner seed SD is unmeasured; it is reported for each arm and cell (FR Gate 3 item 3). The draw-level t-interval also carries the between-draw schedule effect s_u, which G2 did not measure (FR R5 used s_u = 1.0 for coverage only); the t column is therefore optimistic in 33-ii and 33-iii. The 33-ii family row rests on a proxy. Paired seed SDs are IMM − B0, not N3 − comparator.

**Rule (stated in advance):** if, for a cell, the realised (post hoc, from the evaluation runs) required margin exceeds ±0.25 % J_nc, equivalence cannot be shown and **"inconclusive"** is the reported outcome for that cell, never "tie". **Expected in advance: MV-mix event windows may end "inconclusive"** [RULED: FR Gate 3 item 4, B-8 closed]; the paper says so, and the MV-mix null then rests on N-I (G1 0/89), which the abstract and Results cite, never the MV-mix TOST (A7's condition). The 3-draw TOST CI is the two-stage window-then-seed bootstrap (§A8.4), so an "inconclusive" there is honest. No events, draws or seeds are added (A10 C-4 and A6 C6 refused; I-049 records the disagreement); the 7-day checkpoint prints timing only and cannot inform this check.

## A11. Outcome table with predicted outcomes (written before any K2 run) [RULED: R2, verbatim content; H column and basis status added]

Prediction codes (rows OC-1…OC-13; **OC-14 deleted**, urban-ii not admitted): **W** win, **T** tie (TOST, §A10.2 margin), **L** lose, NI non-inferior. Null reason per §A4.5: **N-V** no value to gain; **N-I** value may exist but is not identifiable. Comparator = best non-oracle, label-free arm in the cell's arm set, chosen on tuning draws (§A10.2 item 5), unless named.

| OC | H | Cell | Contrast | Endpoint | Predicted | Basis (D-018 box values, A5 §14 or computed by A1 where stated; G2 v1 where stated) |
|---|---|---|---|---|---|---|
| 1 | H3 | 33-i | every learner vs B0 and vs best Tier-1 | J_exc (TOST) | T (N-I) | scale-type, K0 0.27; ceiling −0.02 % (G2 v1); TOST power unverified (§A10.4) |
| 2 | H4 | 33-ii (all windows) | N3 vs best label-free Tier-1 | J_exc in W | T (N-V, marginal) | K2-condition ceiling 0.187 % [0.028, 0.473] < floor; t-interval upper 0.584 (A5 §14.2; A10 Gate 3); upper limit 0.800 at ρ̄ 0.15 (I-060) |
| 3 | H5 | 33-ii, T5 windows — **exploratory (E), outside F1** (D-015) | N3 vs best label-free Tier-1 (B7, B8 as reference rows) | J_exc in W; VM NI | **T written**; a positive result is reported as exploratory only and needs replication | T5 chosen after its G2 value (0.93 %, G2 v1) was known; K2-condition 0.524 % [0.373, 0.713] (ρ̄ 0.15: 0.765 %; D-018 box); a W needs N3 within 0.02 % of U1 |
| 4 | H4 | 33-ii | N1 vs B5 (KR-4) | J_exc | T or L; W → leakage/budget audit before any claim | library sufficiency (86 % of topology value captured) |
| 5 | — (KR-3) | 33-ii | M1: N1−N0, N3−N2; M2: N2−N0, N3−N1 | J_exc in W | no mechanism credited | KR-3 |
| 6 | H10 | 33-iii | N3 vs best label-free Tier-1 (its arm set) | J_post; VM NI | T (N-V) | KR-1 triggered; entry unit f31 c35 0.077 % [0.050, 0.114] (lib_ML; IMM on the unit 0.049); family 0.064 % [0.044, 0.086]; largest configuration 0.245 % (G2 v1 0.16 %) |
| 7 | H10 | 33-iii | B8(30 min), B8(∞) vs B7 | J_post | descriptive (value of a prompt label) | 30-min delay costs 0.16 % [0.09, 0.24] (D-018 box; computed by A1 with `an4.cell`) |
| 8 | H6 | MV-mix | N3 vs best Tier-1 in R, per tagged family window | J_exc / J_post | T (**N-I**; not N-V in (iii)) | G1 fail (0/89); K2-condition ceilings under the D-018 box (ii) 0.025 % [−0.001, 0.058], **(iii) 0.365 % [0.228, 0.536], value not excluded** (A5 §14.3); (i) 0.000 % (G2 v1). Post hoc ≥ 0.28 subset 0.697 %, descriptive only. TOST likely underpowered on event windows (§A10.4) |
| 9 | H1(b) | all | every certified arm vs B0 | VM (NI, +1 VM) | holds | K2-condition G2 under the D-018 box: ΔVM ceiling 0 in every cell except 33-iii (0.001 per window, max 1); MV-rural controlled VM non-zero (3.74 per (iii) window) but estimator-independent (A5 §14.2–§14.3) |
| 10 | H1(a) | all | every projected arm | n_br | 0 | Prop. CERT on the sampled envelope with the measured margin (§A5); `case33bw` closed-loop-year δ_out max 0.0125 (A5 §7.8); MV-rural ×2 certified on 874 vertices (A5 §8.4) |
| 11 | H11 | 33-ii, 33-iii, 33-i | classical value of information: B6 − B0, B7 − B0, B0 − B1 (OFO vs droop) | J_exc, VM | B6/B7 W vs B0 in 33-ii (≈ 2 % J_nc); B0 W vs B1 | D-018 box (computed by A1 with `an4.cell`): B0 − IMM 1.56 % [0.27, 3.44] (33-ii); droop_ref − B0 +43.8 % (33-iii) to +46.3 % (33-ii) (untuned droop); B8(30 min) − U1 0.46 % (33-ii), 0.16 % (33-iii). Under D-018 droop keeps the full box, so OFO vs droop is conservative for OFO. Separate Holm family F4. |
| 12 | H7 | settled droop loop | exploration-free LS slope | −1/k_q | reproduces −1/k_q | FR §2.3(b), Forssell–Ljung instance |
| 13 | H2 | all | G2 ceilings (U1/U2 vs best no-learning; library vs nominal) | mean, p90, VM | reported, not tested | FR1-6 |
| ~~14~~ | ~~H12~~ | ~~urban-ii~~ | **Deleted (D-017):** urban-ii not admitted (ring 288 −0.002 % [−0.220, 0.166] under the D-018 box, N-V). Row kept as the record required by v2.1. | — | — | — |

**KR-2 overlay (kept from v0.1):** any cell or sub-cell whose G2 ceiling, as re-run under the K2 conditions, is below Δ_K2 and the floor becomes predicted-null automatically, whatever is written above. **Applied (D-017) and re-applied mechanically to the D-018 re-run values (FR Gate 3 item 8; A5 §14): no cell is eligible and F1 is empty.** The abstract uses the §A1 principal-finding sentence (FR Gate 3 item 2) and gives the reason per cell group (N-V, 33-ii marginal, for the three K0-active cells; N-I for the twelve K0-inactive cells, with MV-rural restoration as the cell whose value is not excluded); the one exploratory contrast (33-ii-T5) was selected post hoc and stays exploratory whatever its value.

**Cells admitted by §A4.4** (G-screen, G2-HO): **none.** urban-ii was not admitted (OC-14 deleted, as v2.1 required); G2-HO is a reported G2 row (0.087 %, D-018 box). The G2-HO row is re-run with the frozen seed at the freeze (§A4.4); if it then reached ≥ 0.5 % J_nc it would enter by rule as a 33-iii sub-cell with predicted T, set R, 5 draws [PROPOSED: v2.1 said 3; 33-iii and D-016's logic give 5], the amendment logged before any K2 run.

## A12. Kill / redirect rules (FR §5, with status)

| ID | Trigger | Action | Status on 2026-12-22 |
|---|---|---|---|
| KR-1 | G1 fails for family (iii), or no citable premise for label latency to the local controller | No resilience/reconfiguration/restoration wording in title, abstract, keywords or claims; report the failure | **Triggered (FR interim R1, 2026-12-19; D-013).** Family (iii) runs as predicted-null cell 33-iii; no resilience wording in title/abstract/keywords/claims. |
| KR-2 | G2 ceiling below Δ_K2 and the floor in a cell | Cell runs as predicted-null; ceiling reported | **Applied to every cell (D-017; re-applied by rule to the D-018 re-run, A5 §14):** 33-i (N-I), 33-ii family 0.187 % (N-V, marginal; controller-dependent, I-060), 33-iii unit 0.077 % / family 0.064 % (N-V), MV-mix (N-I; (iii) 0.365 %, value not excluded), urban-ii −0.002 % (N-V, not admitted), comm-ii 0.117 % (non-admitting); 33-ii-T5 exploratory (D-015). **F1 empty.** |
| KR-3 | N3 loses to or ties the best Tier-1 twin in every pre-registered cell | NL contribution killed; Tier 2 cannot rescue it; null reported with TOST; mechanism credited only by ablation CI | Pre-registered (OC-5); testable after freeze |
| KR-4 | M1 on library-modelled regimes | Predicted null vs Xu-style identifier; a win triggers a leakage/budget audit first | Pre-registered (OC-4) |
| KR-5 | Sustained oscillation or certificate breach in a projected learner | Stop and audit; every violation by the certified architecture reported, never filtered | Pre-registered (P6, OC-10). Certificates frozen at (0.25, 0.15): `case33bw` (613 vertices; closed-loop year inside the certified region) and MV-rural ×2 (874 vertices) (A5 §7.8, §8.4; D-017). Under D-018 the dither cannot clip; box-change minutes, projection (wolfe3 / wolfe2) cap hits and membership assertions are logged in the KR-5 log and reported. |
| KR-6 | Time box | G1 + G2 by **2027-02-12**; freeze (SHA-256 in DECISION_LOG) by **2027-02-26**; core matrix ≤ 150 CPU-h by **2027-04-30** (IEEE-123 only if this holds); draft **2027-05-31**; audit/QA/FR **2027-06-25**, then HOD; SI deadline **2027-07-15** | **G1 and G2 complete on 2026-12-22**, inside the time box (A7 G1, G-screen; A5 §7–§13). **Gate 3 passed with conditions on 2026-12-22 (D-019).** **D-018 re-run done (A5 §14); F1 still empty.** Remaining before the freeze: implementation, FR's ruling on the A6 tuning schedules, 7-day timing checkpoint incl. `offline_init` (§A17 order of work); KR-6 dates unchanged. |

Not a kill: a null K2, nor an empty F1 (D-016 d). The direction fails (back to Phase 1) only if AC truth cannot be validated or the core matrix cannot run within ≤ 150 CPU-h plus the workstation.

## A13. Frozen figure and table set [FACT: A9 §3–§4 adopted, with the edits below]

A9's 10 main figures, 7 main tables and supplementary items are adopted by ID, purpose, data source, axes, comparators and reference lines. Edits required by R1–R5 (for A9 to apply in its plan):
1. Cells are **33-i, 33-ii (with 33-ii-T5 sub-rows marked "exploratory, post hoc"), 33-iii, MV-mix** (not MV-i/ii/iii); urban-ii was not admitted; outcome rows **OC-1…OC-13**. Every cell row carries its null reason (N-V / N-I). In **Fig. 6 and Tab. 7, OC-3 is drawn in a separate "exploratory" block** (open markers, no Holm adjustment, caption: "selected after its G2 value was known; needs replication"); there are **no F1 rows** (F1 empty, D-017); the confirmatory panel is the TOST/NI panel (F2) [RULED: D-015 Q-2].
2. **Fig. 6:** the TOST band is the §A10.2 margin, max(±Δ_K2/2 relative, ±0.25 % J_nc), drawn in % J_nc; the VM side panel shows the **+1 VM non-inferiority line**, not a win threshold.
3. **Fig. 5 / Tab. 3:** carry **all 15 feeder × family cells** (§A4.5) with K0 ratio, G2 per-window mean [95 % CI] where computed, **the ratio-of-sums column** (secondary; A10 Gate 3 C-1), **null reason (N-V / N-V (marginal) / N-I)** and admission status, near-threshold cells flagged (33-iii, comm-ii), MV-rural (iii) flagged "value not excluded", plus the G2-HO row and the post hoc MV-rural ≥ 0.28 row marked "descriptive, post hoc"; a ρ̄-sensitivity column (ρ̄ 0.15) for the `case33bw` rows (§A10.1); hatch predicted-null cells (KR-2) [RULED: D-015].
4. **Main-text 8** = B0, B1, B2, B5, B6, B9, B10, N3; references U1 and B7 (R4). A9's list (B4 in place of B9; U2 as a reference) is superseded.
5. **Fig. 8** uses the **safety pair**, now in the core (unprojected B2 and N3, 33-ii, draws 0–2, same D-018 box; FR Gate 3 item 6), so A9 §6.3's fallback is no longer needed.
6. **Abstract template (A9 §6.1, replaced by the confirmatory-null template below) [D-017; I-043; R1, R2, D-015; FR Gate 3 item 2: "the abstract uses the same sentence"].** Only the null variant exists; **A9's positive variant (§6.2) is withdrawn** while F1 is empty (if the re-run makes a cell eligible, FR rules on the abstract, Gate 3 item 8 a). Square-bracketed K2 items are filled from the K2 results; the G2 values are the D-018 re-run values (A5 §14), entered by rule; nothing else may change without an amendment.
   > "We report a pre-registered, gated benchmark of adaptive sensitivity estimators feeding one fixed, learner-independent projected online-feedback-optimisation Volt/VAR controller, stability-certified on a sampled operating envelope, in PV-rich distribution networks. Before any learner ran, an identifiability gate and a value-of-information gate were computed for 15 feeder × regime-family cells. The pre-registered principal finding is a quantified, physically explained null: in none of 15 feeder × regime-family cells did adaptive sensitivity estimation pass both the identifiability and the value-of-information gate. Where topology changes were identifiable (`case33bw`, five tie-switch configurations), perfect sensitivity knowledge is worth on average 0.19 % of the no-control cost (95 % cluster-bootstrap CI 0.03–0.47; t-interval upper limit 0.58, so this bound is marginal), concentrated in one configuration (0.52 %) that was singled out post hoc and is reported as exploratory; where the value is larger (MV-rural restoration, 0.37 %, CI to 0.54 %), the changes are not identifiable within the data budget. The study is therefore confirmatory for the null: across [n] cells and [N] closed-loop years, [the NL design point and its classical twins were equivalent to the best no-learning or classical estimator within ±0.25 % of the no-control cost / result per cell], violation-minutes were [non-inferior] to the nominal model, and [mechanism ablation result]. Classical information mattered: [the certified controller reduced cost by [x] % against droop; a topology-aware identifier reduced it by [y] % against the nominal model]. [Result of the exploratory comparison; needs replication.] Cells were admitted by pre-registered gates; results are reported for all 15 cells; an admitted-cell result is conditional on the gate and is not evidence about unscreened feeders."
   - **Banned (FR Gate 3 item 2):** "at most", "no learner can gain more than", "0 violation-minutes", unless a measured value supports them; and any blanket wording ("learning adds nothing", "no value in learning", "AI cannot help") anywhere in the paper. The two reasons for a null are named separately. The value figures are A5's untuned-identifier ceilings, per-window means (§A9, §A10.1), and are described as such in Methods. The ρ̄ sensitivity (§A10.1) is in Results, and the I-060 sentence (§A1, controller dependence) stands beside the headline value wherever it is quoted in the main text. The MV null is attributed to N-I (G1 0/89), never to the MV-mix TOST.
   - Carries no resilience wording (R1; KR-1 ban stands). The certificate sentence reads "stability certified on a sampled operating envelope", never "for all operating points". Keyword slot 10 = "PV-rich distribution networks" (KR-1 triggered). If a pre-registration DOI exists (§A17 C-6), the registration code is added.
7. **Fig. 7 representative event** (result-blind rule): A9's 33-iii rule stands (33-iii is kept); a second panel for the first 33-ii-T5 entry in draw 0, seed 0 is [PROPOSED; ratified at Gate 3], labelled exploratory (it shows the largest topology change, chosen by regime distance, not by outcome).
8. **SI "measurable improvements" table:** the resilience row reads "post-fault restoration cell: measured negative result", never "resilience".
9. **Methods/Limitations text [RULED: D-015 Q-2, plain words]:** "The T5 sub-cell of the 33-bus topology family was singled out after its value ceiling was known. We therefore report it as a pre-specified exploratory comparison, not as a confirmatory test; any positive result there would need replication." Plus the A-3 disclosure (§A4.4) and the certificate scope list (§A5). **Further Methods/Limitations text required at Gate 3 (D-019):**
   - "The slow-memory hyper-parameters are tuned on 30-day event-dense episodes, shorter than the evaluation year." [A6 C7, text as given]
   - [RULED: D-022 item 5, text as given] "Tuning, offline recording and evaluation share the single 2016 profile year. Their streams are disjoint, but the load and PV shapes are not. The optimism this creates applies to every tuned arm, and is possibly larger for arms with more hyper-parameters."
   - The 33-ii unit weighting (one seed per configuration), its two sensitivity variants, and the statement that the weighting cannot be shown to predate the G2 values (§A10.1).
   - Projection compression, with every tie (§A10.1) [A6 C5].
   - D-018: the (1 − a_d)·Q_max set-point box for every dithered OFO arm (10 % less usable Q, charged to probing), the full box for droop (OFO-vs-droop conservative for OFO), the probe cost in two parts (headroom, excitation), box-change minutes outside the certificate; if eligibility changed under the shrunken box, the sentence "eligibility changed under the shrunken box" [`gate3/FR_ruling_clipping.md`].
   - Tuning: 32 trials for d ≤ 4, 64 for N0–N3; the convergence flags and dimension counts (§A7 item 4).
   - The best-no-learning choice in G2 is favourable to the null (§A10.1).
10. **Cover letter and abstract emphasis [FR Gate 3 §4; desk-reject risk ≈ 30 %]:** lead with the gate as a reusable method, the certified-versus-uncertified safety evidence with VM non-inferiority, and the F4 classical value contrasts (OFO against droop, library against nominal). FR advises a pre-submission enquiry to the guest editors with the abstract; that is an outbound contact and needs the user's go-ahead (§A17 C-6).

## A14. Deviations policy
After freezing, any change to any file of the freeze package (§A17 C, including the analysis code) is an **amendment**: dated, reasoned, logged in DECISION_LOG with the new SHA-256, made before the affected K2 results are seen, and reported in Methods and the Supplementary (Tab. S5). Any analysis not listed here is labelled exploratory. The pre-freeze endpoint changes of §A10.2 are logged as "justified by no-learning G2 results only" (R2).

## A15. Notation and terms (FR1-11, A9 §7; R4)
- Δ_K2 (K2 relative threshold, 15 %); a_d (dither amplitude, fraction of Q_max); w(t) (exogenous disturbance); N_b (library size); n_c (number of clusters); s_v (variation scale); X, X̂, X̂ᴸ, X̃, X₀ (true, estimate, learner output, projected estimate, AC nominal); X_v (vertex v ∈ 𝒱); X_j (regime j); 𝓗 = conv(𝒱); ‖·‖₂/‖X₀‖₂ (the only reference norm); ρ, ρ̄ = ρ/‖X₀‖₂² (manuscript reports ρ̄ only).
- **α = OFO step size** (ε in A5's reports); **α_sig = significance level** (0.05; A9 used α); **ε, ε_abs** = T_ε tolerances; **CPS** = compute per step (was κ); κ_t, ν_t = F_IV key and target (A6); h_c, c_k = memory query key and slot keys (A6).
- k_q = droop slope; learning level ℓ with update period τ_ℓ, chunk length C_ℓ, step size η_ℓ, retention β_ℓ; K = number of memory slots in N1/N3 (A6; the number of learning levels is written in words).
- Terms: OFO (not FO); SIL (never HIL); "stability-certified" (never "Safe"); "PV-rich" (not "inverter-dominated"); "update period" (never "frequency"); "regime label observable/unobservable (to whom, with source)".
- IDs: cells 33-i / 33-ii / 33-ii-T5 (exploratory) / 33-iii / MV-mix / urban-ii (not admitted; reported row) / comm-ii (reported row); null reasons N-V (no value to gain) / N-V (marginal) (bootstrap upper CI below the floor, t-interval upper above it) / N-I (value may exist, not identifiable); box-change minute (D-018); RERUN-n (D-018 re-run slot); Holm families F1–F4 and exploratory set E; outcome rows OC-n; tuning rows TP-n; topologies T1–T5; hypotheses H1–H11 (H12 withdrawn); arm sets F, R; figures/tables Fig. n / Tab. n / Fig. Sn / Tab. Sn; gates G1, G2, G-screen, G2-HO; kill rules KR-n. Full reconciliation in §A16.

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
| ID-6 | A9 §2.2 | H-SAFE, H-G2, H-K2a/b/c, H-CLID, H-LAB, H-ABL, H-K0, H-G1 | H1 (SAFE), H2 (G2), H3/H4/H6 (K2c, K2a), **H5 = 33-ii-T5, exploratory (replaces H-K2b on 33-iii)**, H12 (urban-ii, conditional), H10 (33-iii, H-LAB), H7 (CLID), OC-5/KR-3 (ABL), H9 (K0), G1 gate (H-G1) | R2 |
| ID-7 | A1 v0.1 H5, A9 H-K2b | K2 test arm in (iii) = "NL M0+M2" (N2) | **N3** in every K2 contrast; N2 only in the ablation | A10 K10 |
| ID-8 | A8 §4 | evaluation draw ids 0, 1, 2 | **0–4** in 33-ii, 33-iii; 0–2 in 33-i, MV-mix; tuning ≥ 1000 | R5 |
| ID-9 | A8 `configs.py` | regime sets (i)–(iv) | **(i)–(iii)** | R4 |
| ID-10 | A9 §2.1, A6 §5.4, A1 v0.1; A1 v2 (2026-12-22 first version) | "(iii) = the only NL-positive-possible cell"; then "33-ii-T5 = the only eligible sub-cell" | **No eligible cell (0 of 15); 33-ii-T5 = exploratory contrast (E)**; urban-ii not admitted; 33-iii predicted null; F1 empty | R1, R2, **D-015, D-017** |
| ID-11 | A7 G-screen | cells semiurb/urban/comm (i)–(iii) | IDs **semiurb-i…comm-iii**; only **urban-ii** and **comm-ii** carry rows beyond Tab. 3 | D-015 |
| ID-12 | A1 v2.1 | H12, OC-14 (urban-ii, conditional) | **withdrawn / deleted** (urban-ii not admitted) | D-017 |
| ID-13 | A1 v2.1 "predicted null" (one reason) | — | **N-V** (no value to gain) / **N-I** (value may exist, not identifiable), per cell | I-043 |

### A16.2 Arms, sets and budgets

| # | Source | Was | Now | Ruling |
|---|---|---|---|---|
| R-A6-1 | A6 §0 | "14 Tier-1 arms" | 13 non-NL (B0–B10, U1, U2) + 4 NL = 17; + B_nc = 18 = set F | A10 m-2 |
| R-A6-2 | A1 v0.1 §A6 | count conflict vs X7 "≤ 12" | resolved by cell: F only in 33-ii; R (+B7/B8) elsewhere | R4 |
| R-A6-3 | A6 §2.3, §6.2 | one 110-vertex set used as both 𝓗 and the library (N_b) | **𝒱 = A5's frozen certificate vertex set (613 vertices, `case33bw`, §A5)**; library = A7's q = 0 configuration set (N_b = 110) unless A5/A6 change it; budget table recomputed if the library changes [PROPOSED] | R3, FR §8-1 |
| R-A6-4 | A1 v0.1 §A7 items 2, 7 | FLOPs ±5 %; arms outside ±5 % excluded | writes per hour matched; FLOPs/wall time reported as CPS; L/H flags, no exclusion | R4.1 |
| R-A6-5 | A1 v0.1 §A7 item 5; A8 | T_tune = 30 random | **scrambled Sobol, 32 (d ≤ 4) / 64 (N0–N3)** | R4; FR Gate 3 item 5 |
| R-A6-6 | A6 §7 | tuning 2 draws × 2 seeds × 30 d | **3 draws × 1 seed × 30 d** (A8/FR table) | R4 |
| R-A6-7 | A6 §6.1 | budget vector (S, U, O, T) | **(n_float, n_write, n_off, n_trial)**: S collides with inverter rating S_i, U with slots U_k, T with horizon | notation [PROPOSED] |
| R-A6-8 | A6 §4.8; A1 v0.1 §A4.3 | B8 at L ∈ {30 min, 2 h, ∞} | 33-iii: {30 min, ∞}; 33-ii: 30 min; 2 h only with D_r = 24 h (supplementary) | R1, R4 |
| R-A6-9 | A6 §6.2 | KR-1 variant budget (N_b = 26) | not used: family (iii) stays in the library because 33-iii runs | R1 |
| R-A6-10 | A6 §7 | optional held-out-library condition | **G2-HO gate** (§A4.4) | R2 |
| R-A6-11 | A6 §4.5 | "MFF-RLS" | "MFF-RLS (two-rate RLS, MFF family)" with A6's naming note | A6 §9 |
| R-A8-1 | A8 C1 | F + 3 latencies = 20 arms | R + B7 + B8{30 min, ∞} = 13 arms | R4 |
| R-A8-2 | A8 §7.2; FR R4; A8 §7.6 (d) | core 130.0 → 124.9 → 135.9 / 167.1 CPU-h | **(e4) 150.3 / 170.8 without cuts; (e6) 116.8 / 123.6 with cuts 1–4; ≈ 124 / 132 with the safety pair and tuning parity** | A8 Gate 3 C2; FR Gate 3 items 3, 9 |
| R-A8-3 | A8 S1/S2 order; `budget3_setupfix.txt` (reverse) | a_d first, probe second | unprojected B2/N3 → a_d = 0.20 → probe (A10 m-4 moot) | R4 |
| R-A8-4 | A8 ladder step 3; A1 v2.2 | trials 30 → 20; then 32 → 16 | **deleted**; new arm-neutral ladder (seeds, cap) | FR Gate 3 items 3, 5 |
| R-A8-5 | A8 `budget.py` | ±5 % check on FLOPs vs N3 | ±5 % check on n_float and n_write (MB) | R4.1 |
| R-A8-6 | A8 §2 loop | projection "identity" by declaration for B5–B8, U1; 30-iteration FISTA proxy | Wolfe applied to every arm (now **wolfe2**, §A5 item 1); scaled bank outputs ĉ·X_j can leave 𝓗 | R3; A10 M-9; D-017 |
| R-A8-7 | A8 C5 | U2 every tick | U2 every 15 ticks in MV-mix (ladder step 2, pre-applied) | R4 |
| R-A9-1 | A9 §3.1 | main-8 B0, B1, B2, B4, B5, B6, B10, N3; refs U1, U2, B7 | **B0, B1, B2, B5, B6, B9, B10, N3; refs U1, B7** (A1 v0.1's list also superseded) | R4 |
| R-A8-8 | A1 v2.3 §A6.2 | core ≈ 124 / 132 CPU-h | **≈ 131 / 139 with the D-020 additions; ≈ 140 / 149 with the measured offline initialisation, Step 0 and evaluation initialisation** | D-020; D-022 item 6; I-059 |

**A6 Phase 4 readings [RULED: D-020 item 10, text as given]:** "A6 Phase 4 readings R-1…R-25 ratified by D-020, except R-21 (superseded) and R-2/R-5 (pending listing)." R-9 (B3 S = 274) and R-18 (Λ₀ = K_uu⁻¹ ⊗ I_n) are ratified as corrections (A6 §4.3 and §4.9 fixed, D-020 item 10).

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
| S-9 | A5 (\|q\| ≤ min(0.44 S, √(S² − p²))) vs A7/A6/A8/A9 (fixed 0.44 S) | two Q limits | **min(0.44 S_i, √(S_i² − p_i(t)²))** everywhere | R3 |
| S-10 | A5 (six PV shapes, ratio 1.000) vs A7 (one shape, 1.05) | two layouts | **A7 layout, 1.05** | R3 |
| S-11 | A5 (U2 unprojected) vs A6 (projected) | two U2 | **projected onto 𝓗**; unprojected logged as diagnostic | R3 |
| S-12 | A5 G2 (no dither, no OU, no projection) vs K2 runs | different conditions | G2 re-run under K2 conditions: done (A5 §9–§11) | R2/FR §8-3 |
| S-13 | A1 v0.1 §A10.2; A9 floor row | win needs cost floor **and** ≥ 1 VM reduction | VM non-inferiority (+1 VM) where VM ceiling < 1; VM reduction ≥ 1 needed only where ceiling ≥ 1 | R2 |
| S-14 | A1 v0.1; A9 Fig. 6 | TOST ±Δ_K2/2 relative | **max(±Δ_K2/2 relative, ±0.25 % J_nc)** | R2 |
| S-15 | A9 N-4; FR §2.3b | k (droop) | **k_q** | A9 N-4 |
| S-16 | A9 symbols | r̄* = √(ρ̄ + σ̄_min(X₀)²/2) vs A5 r* = √(ρ + σ_min²/2) | same quantity, A9 form in normalised units; manuscript uses the normalised form | consistent |
| S-17 | A8 `metrics.py`; A1 v0.1 D1/D2 | estimator BWT/FWT among metrics | **diagnostics** (not K2 metrics) | A9 §3.4 adopted |
| S-18 | A9 §7.3 N_d ≥ 3 | draws | **N_d = 5** (33-ii, 33-iii), **3** (33-i, MV-mix) | R5 |
| S-19 | A9/A1 title and keyword rows | FR-A-R if G1 passes; keyword "resilience of power systems" if KR-1 passes | FR-A final; keyword slot 10 = "PV-rich distribution networks" | R1 |
| S-21 | A5 §7 | ᾱ (normalised step) | **ᾱ = α‖X₀‖₂²**, reported with ρ̄; raw α only in Appendix B | A5 convention |
| S-22 | A8 pilot (V_ref 1.0, MV-rural), A1 v2 §A5 | MV-rural reference | **V_ref = 1.025 p.u., no deadband** on MV-rural (substation set-point; all three SimBench feeders) | A5 §8.1, §8.4; D-017 |
| S-20 | A6 §2.3; I-035 | truth outside 𝓗 by 0.57 % | FISTA artefact (exact 0.16 % at q = 0); superseded by A5's exact audit on the 613-vertex 𝒱 (envelope max 0.0649, §A5) and the closed-loop year (max 0.0125, A5 §7.8) | A10 R6, C-1 |
| S-23 | A5 `wolfe.py` (exact Wolfe, relative stop, warm start keeps S not w); A8 `wtest.py` | crash on hull-interior estimates (I-042) | **wolfe2**: abst = 1e-6·‖X₀‖₂ at run time, tight (abst = 0) for certificate quantities; A5 conditions (a), (b) | A5 §12.1; A8 §7.6; D-017 |
| S-24 | A1 v2.1 §A4.4 | G2-HO strata = directional residual | **quartiles of ‖S_k(α = 1) − S_base‖₂** (as run) | A5 §10.1 |
| S-25 | A5 §10.4 (600-window case) | 33-iii events drawn per seed | **shared across seeds within a draw** (§A8.2 stream key) | §A10.4 |
| S-26 | A1 v2.2 §A9 P4 vs gates | "J_exc in W" as a ratio of sums; ceilings and floor as per-window means | **per-window mean everywhere**; ratio of sums secondary | FR Gate 3 item 1; A10 C-1 |
| S-27 | A1 v2.2 §A5 item 3 | Q = full inverter box; dither clip possible | **(1 − a_d)·Q_max box** for dithered OFO arms; full box for B1 and the no-dither probe; box-change minutes | D-018 |
| S-28 | A1 v2.2 §A5 item 1 | tight solver abst = 0 | **abst = 1e-12·‖X₀‖₂** for certificate quantities | A5 Gate 3 C3 |
| S-29 | A1 v2.2 §A7 item 4; R-A6-5 | 32 trials for every arm; ladder 32 → 16 | **≥ 8 per tuned dimension, power of 2, ≥ 32** (32 / 64); step deleted | FR Gate 3 item 5 |
| S-30 | A1 v2.2 §A10.1 | "certified at ρ̄ ≤ 0.1" | **G1 hull compatibility test (q = 0)** | A10 Gate 3 C-9 |
| S-31 | A1 v2.2 §A4.5 row 3 | 33-iii unit quoted as the family value | **unit f31 c35 (family-best arm lib_ML) primary**; IMM-on-unit, family, largest configuration alongside | FR Gate 3 on A7 C3 / A10 C-7 |
| S-32 | A1 v2.3 §A5 item 1 | wolfe3 only if ratified | **wolfe3 ratified for the four frozen vertex sets; any checkpoint cap hit reverts every arm to wolfe2 v2 before the freeze** | D-021 |
| S-33 | A1 v2.3 §A5 item 4 | B3 excitation "at matched RMS" in place of the dither | **ξ at the dither's position, \|ξ_i\| ≤ a_d Q_max,i, uniform scaling, a_x ≤ a_d; ISS-certified, not contraction-certified** | D-020 item 9; A5 §14.9 a |
| S-34 | A1 v2.3 §A9 D4 | 15-min checkpoints | **hourly in every arm, plus every 15 min inside each W-window** | D-020 item 1 |
| S-35 | A1 v2.3 §A17 item 4 | checkpoint may print box-change counts | **withheld for every arm before the freeze** | D-020 item 5 |
| S-36 | A1 v2.3 §A10.1 | "the null does not hinge on the choice of ρ̄" | **deleted** (made false by the box re-run at (0.15, 0.10): upper limit 0.800) | I-060; FR Gate 3 item 8 d |

## A17. Freeze checklist (what remains before the SHA-256)

**0. Order of work (binding) [D-017; FR Gate 3 §1 and items 7, 8 (D-019)]**
1. **Gate 3** (FR): **passed with conditions, 2026-12-22 (D-019)**; this file carries the conditions (§B2d) and, in v2.4, D-020, D-021 and the re-run (§B2e).
2. **Implementation, may start now** (FR Gate 3 item 7). Phase 4 code, A8 layout; A6's arms; wolfe3 (ratified, D-021) with wolfe2 v2 as the revert target, both with A5's conditions (a), (b); the D-018 box and `box_change` log; AC validation suite. **[A8 Gate 3 C4, text as given:]** "Before the 7-day checkpoint the runner applies, to every arm that has the cost: (1) a per-worker build cache; (2) no projection call for B0 (X₀ ∈ 𝒱, exact); (3) wolfe3 (Gram/KKT affine step), if A5 ratifies it under the §A5 unit tests, otherwise wolfe2; (4) the broadcast form of the exact sensitivity. None changes an arm's specification; trajectory change ≤ 5·10⁻¹² Q_max. No implementation change after the freeze." Cut 5 (seed vectorisation) is not budgeted and is allowed only if golden-hashed before the checkpoint.
   - **Allowed before the freeze:** coding all arms; unit tests and the AC validation suite; golden hashes; analysis scripts, tested only on A5's no-learning G2 pickles and synthetic data; schedule generation under A7 C1 and C2; the D-018 re-run, with no learner; the timing checkpoint on draw 2000, which prints timing only.
   - **Not allowed before the freeze:** any tuning run (TP-1, TP-2); any learning arm on a tuning or evaluation draw; any J, VM, J_exc or violation output from a learning arm; any change of an arm specification after the checkpoint.
3. **D-018 re-run: done** (A5 §14, 2026-12-22): all G2 ceilings at the frozen controller under the D-018 box; entered in v2.4 by rule (A.2 below); 0 of 15 cells eligible, no code changed except comm-ii, which the §A4.5 rule now codes N-I + N-V (marginal).
4. **7-day timing checkpoint:** every arm, 1 seed × 7 d, `case33bw` and MV-rural ×2, frozen 𝒱 per feeder, timing draw id 2000 (disjoint from tuning and evaluation draws; ratified), **median of 3 repeated runs per arm on the production host (WSL2 workstation, no other user load), maximum reported** (A8 C3); learning arms timed at the top of their η̃₁ range (A6). **It may print timing only:** CPU-s per simulated day per arm (including `offline_init`, D-020 item 7), projection iterations, cap hits, restarts, projection failures, assertion results. **[RULED: D-020 item 5, text as given]** "The checkpoint prints timing and numerical-health counters only; `box_change` counts are outcome fields and are withheld for every arm until the freeze." Tests assert on the box-change flag path and do not print counts. A wolfe3 cap hit here triggers the D-021 revert rule (§A5 item 1). No J, VM, J_exc, J_post or other outcome metric is computed for output, printed or stored. The deterministic ladder (§A6.3) is applied to the timing; the outcome is logged in DECISION_LOG.
5. **Freeze** only when FR Gate 3 §1 (a)–(d) hold (header "Not" row): generate ROOT (incl. the `audit` branch) and the G2-HO seed into `prereg/thresholds.yaml` (the v2.4 draft holds both as placeholders); record the SHA-256 manifest (C below) in DECISION_LOG (by 2027-02-26). Then re-run the G2-HO row with the frozen seed (reported only; §A4.4).
6. **Tuning** (TP-1, TP-2 on tuning draws ≥ 1000; 32 Sobol trials for d ≤ 4, 64 for N0–N3; no trial cut; episodes and J_mix visits per `A6_tuning_schedules.md` as ruled by D-022, §A7 item 11; S-T after tuning), comparators chosen on tuning draws and frozen. **[RULED: D-020 item 7, text as given]** "Step 0 of TP-1/TP-2: one B0 nominal-loop recording per feeder on the tuning seed, and B3's a_x calibration by the rule in A6 §4.3. Offline initialisation is repeated per tuning trial and is run once per arm and feeder for evaluation. A recording on the timing draw (2000) may be used only for timing." (B3's rule is in A6 §4.4; D-020 cites §4.3.) **The recording in this step is the 36-day REC recording of D-022 item 3 (§A7 item 12)**, which replaces D-020's "one … recording per feeder on the tuning seed".
7. **Evaluation** (core cells including the safety pair; escalation if triggered; then secondaries per §A6.3).

**A. Value slots**

*A.1 SLOT-A5-1…9: all filled in v2.2* (A5 §7–§13; full-box, pre-D-018 values; the G2 entries among them are superseded by A.2 at fill).

| Slot | Value (source) | Where used |
|---|---|---|
| SLOT-A5-1a–d | `case33bw` 𝒱 = 613; ρ̄ 0.25, ᾱ 0.15 on every feeder; contraction 0.98451 (𝓔) / 0.98800 (closed-loop year) / 0.99420 (L3) (A5 §7.7–§7.8, §13) | §A5 |
| SLOT-A5-2 | MV-rural ×2: (ii) 0.027 %, (iii) 0.389 % [0.236, 0.567], VM ceiling 0; V_ref 1.025 (A5 §11, §13) | §A3.1, §A4.5, H6, OC-8 |
| SLOT-A5-3 | 33-ii family 0.188 % [0.029, 0.473]; T5 0.524 % (E); 33-iii 0.065 %; droop rows (A5 §10.2) | §A1 (X = 0.19 %), §A4.5, §A10, OC-2/3/6/11 |
| SLOT-A5-4 | G2-HO 0.088 % [0.049, 0.137]; held-out windows 0.172 % (A5 §10.2) | §A4.4 (re-run with the frozen seed at the freeze) |
| SLOT-A5-5 | Seed SDs; MDE T5 ≈ 0.12 %, 33-iii ≈ 0.08 % (A5 §10.4) | §A10.4 |
| SLOT-A5-6 | Closed-loop-year δ_out max 0.0125; every minute certified (A5 §7.8) | §A5, OC-10 |
| SLOT-A5-7 | MV-rural ×2: 874 vertices; L2 0.98063; L3 0.98510 (A5 §8.4); K2-condition G2 (A5 §11) | §A3.1, §A5, OC-8, OC-10 |
| SLOT-A5-8 | urban-ii ring 288 −0.002 % [−0.225, 0.173] → not admitted (A5 §9.2) | §A4.4, §A4.5, H12/OC-14 deleted |
| SLOT-A5-9 | comm-ii family 0.122 % [−0.059, 0.482]; ring 221 0.334 % descriptive (A5 §9.2) | §A4.4, §A4.5 |


*A.2 [RERUN-n] slots: the D-018 re-run (all G2 ceilings at the frozen controller (0.25, 0.15) under the (1 − a_d)·Q_max box; per-window mean; cluster-bootstrap 95 % CI). **All filled in v2.4** from A5 §14 and `a5p3/an4_box_*.txt` (each value checked against the file; "A1" = computed by A1 from A5's box pickle with A5's `an4.cell`). None of FR's cases (a)–(d) arose; one clause was deleted under (d)'s rule (§B2e).*

| Slot | Quantity | Pre-D-018 value (reference only) | Used in | **Filled, v2.4 (D-018 box)** [source] |
|---|---|---|---|---|
| RERUN-1 | 33-ii family (K0 unit) ceiling, mean [CI] | 0.188 [0.029, 0.473] | §A1 headline, §A4.5 row 2, §A10.2 item 4, OC-2, §A13 item 6 | 0.187 [0.028, 0.473] (lib_ML) [A5 §14.2; an4_box_33_rb0.25] |
| RERUN-2 | 33-ii t-interval (df 4) upper limit over the 5 configuration means | 0.58 | §A1, §A4.5 row 2 (N-V marginal test), OC-2 | 0.584 (t-interval [−0.210, 0.584], 5 configurations) [same] |
| RERUN-3 | 33-ii-T5 ceiling, mean [CI] | 0.524 [0.373, 0.713] | §A1, §A4.5 row 2a, §A13 item 6 | 0.524 [0.373, 0.713] (IMM; unchanged) [same] |
| RERUN-4 | 33-iii entry unit f31 c35, lib_ML (family-best no-learning arm), mean [CI] — **primary unit value** | 0.072 [0.032, 0.123] | §A4.5 row 3, §A10.2 item 4, OC-6 | **0.077 [0.050, 0.114]**; t-interval [0.027, 0.126]; ratio of sums 0.075 [A1: `an4.cell(arm='lib_ML')`, day clusters, B = 2,000, rng 0; point value = orchestrator's 0.077] |
| RERUN-5 | 33-iii f31 c35, IMM chosen on the unit | 0.035 [0.016, 0.056] | same | 0.049 [0.025, 0.078] [A5 §14.2; an4] |
| RERUN-6 | 33-iii family, mean [CI] | 0.065 [0.042, 0.090] | same | 0.064 [0.044, 0.086] [A5 §14.2; an4] |
| RERUN-7 | 33-iii largest single configuration | 0.268 (f6 c34) | same | 0.245 (f6 c34, lib_ML) [A1: `an4.cell` per configuration] |
| RERUN-8 | G2-HO, mean [CI]; held-out windows only | 0.088 [0.049, 0.137]; 0.172 [0.040, 0.320] | §A4.4, §A4.5 row 3a (then replaced again by the frozen-seed re-run at the freeze) | 0.087 [0.050, 0.132] [A5 §14.2; an4]; held-out windows 0.165 [0.043, 0.294] (IMM_HO); HO − full library 0.023 [0.002, 0.051] [A1] |
| RERUN-9 | MV-rural ×2 (ii), mean [CI] | 0.027 [−0.002, 0.064] | §A4.5 row 5 | 0.025 [−0.001, 0.058] [A5 §14.3; an4_box_mvr_x2] |
| RERUN-10 | MV-rural ×2 (iii), mean [CI] | 0.389 [0.236, 0.567] | §A1, §A4.5 row 6, H6, OC-8, §A13 item 6 | 0.365 [0.228, 0.536] (IMM); p90 0.741 [A5 §14.3; an4; p90 A1] |
| RERUN-11 | MV-rural ×2 (iii), configurations ≥ 0.28 ‖X₀‖ from base (post hoc, descriptive) | 0.737 [0.524, 0.955] | §A4.5 row 6a | 0.697 [0.502, 0.905] (15 configurations) [A1: `an4.cell`, A5's `an3.py` ≥ 0.28 rule] |
| RERUN-12 | urban-ii ring 288 (entry unit), mean [CI]; family | −0.002 [−0.225, 0.173]; 0.031 [−0.006, 0.061] | §A1, §A4.5 row 11 | −0.002 [−0.220, 0.166] (cheb_centre); family 0.031 [−0.006, 0.061] [A5 §14.4; an4_box_urban] |
| RERUN-13 | comm-ii family, mean [CI]; ring 221 (descriptive) | 0.122 [−0.059, 0.482]; 0.334 [0.150, 0.553] | §A4.5 row 14 | 0.117 [−0.058, 0.465]; ring 221 0.308 [0.114, 0.530] [A5 §14.5; an4_box_comm_33i] |
| RERUN-14 | Ratio-of-sums column for every row above (secondary) | 0.077, 0.348, 0.037, 0.005, 0.214, 0.094, 0.071, 0.024 | §A4.5 | 33-ii 0.076; T5 0.348; 33-iii family 0.034 (unit 0.075); G2-HO 0.046; MV (ii) 0.006; MV (iii) 0.191; MV ≥ 0.28 0.085; urban ring 288 0.141 (family 0.062); comm 0.020 (ring 221 0.095) [an4; A1 for the unit and ≥ 0.28 rows] |
| RERUN-15 | ΔVM ceiling per cell; absolute VM of B0 and B1 per window | 0 except 33-iii 0.003 (max 2); MV (iii) B0 3.63 | §A1 scope row, H1, OC-9 | ΔVM 0 except 33-iii and G2-HO 0.001 (max 1); B0 / droop VM per window: 33-iii 0.08 / 1.13, f31 c35 0.52 / 6.54, MV (ii) 0.10 / 5.58, MV (iii) 3.74 / 5.74, comm 0.00 / 2.79, 33-ii and urban 0 / 0 [an4] |
| RERUN-16 | F4 reference rows: B0 − U1, B0 − IMM, B8(30 min) − U1, droop_ref − B0, droop_tight − B0, no control − B0 (per cell) | A5 §10.2, §11.2 | H11, OC-11 | 33-ii: B0 − U1 1.77 [0.33, 3.80], B0 − IMM 1.56 [0.27, 3.44], B8(30) − U1 0.46 [0.07, 1.03], droop_ref − B0 46.3, droop_tight − B0 10.6, B_nc − B0 58.3; T5: 5.80, 5.28, 1.58, 35.5, 3.4, 40.5; 33-iii: 0.51 [0.32, 0.71], 0.44 [0.28, 0.63], 0.16 [0.09, 0.24], 43.8, 10.2, 63.6; MV (iii): 0.74, 0.37, 0.28, 42.7, 39.3, 42.9 (% J_nc) [A1: `an4.cell(arm, ref)`] |
| RERUN-17 | ρ̄ 0.15 sensitivity rows (only if A5 re-runs them; otherwise the full-box values stay, labelled) | 0.282 / 0.767 / 0.031 / 0.059 | §A10.1 | ρ̄ 0.15, box: 33-ii 0.281 [0.006, 0.800] (t [−0.432, 0.994]); T5 0.765 [0.542, 1.046]; 33-iii 0.031 [0.008, 0.055]; G2-HO 0.058 [0.016, 0.105]; unit f31 c35 lib_ML 0.091 [0.053, 0.138] (A1) [an4_box_33_rb0.15; I-060] |
| RERUN-18 | L1–L3 status of (0.25, 0.15) under the box; box-change minutes per cell | pass (full-box certificate) | §A5 | pass: operating set unchanged, U2 hull exit not larger (A5 §14.8; year not re-run); 0 clip minutes; box-change 1.09 % (`case33bw`), 0.49 % (33-i proxy), 0 (MV) [A5 §14.7] |
| RERUN-19 | Eligible cells by the unchanged rule (K0 ∧ per-window mean ≥ 0.5 % J_nc on the pre-declared unit, draws disjoint from K2) | 0 of 15 | §A1, §A4.5 totals, §A10.2 item 4 | **0 of 15** (rule applied to the values above) |
| RERUN-20 | 33-i and MV-rural (i), only if re-run | −0.02 (v1); 0.000 (v1) | §A4.5 rows 1, 4 | 33-i proxy only (not the pre-registered cell): −0.006 [−0.011, −0.001]; MV-rural (i) not re-run [A5 §14.6] |

**Fill rules [RULED: FR Gate 3 item 8; D-018]:**
- The re-run values replace every pre-D-018 G2 value, using the per-window mean; the ratio of sums fills the secondary column.
- Eligibility is K0 ∧ per-window mean ≥ 0.5 % J_nc on the pre-declared unit; N-V, N-V (marginal) and N-I follow the I-043 definitions (§A4.5); K0 does not change (a_d unchanged).
- The headline slots (§A1, §A13 item 6), the §A4.5 table and G2-HO are filled mechanically. Every other quoted pre-D-018 G2 value in the text is replaced by the slot of the same quantity.
- 33-ii-T5 stays exploratory whatever its value (Q-2); the wording ban (§A1) stays; the KR-1 ban stays even if 33-iii became eligible; urban-ii is admitted or not on its ring-288 unit.
- If a cell becomes eligible it enters F1 by rule, with its declared arm set and draws and Holm across F1, with the disclosure "eligibility changed under the shrunken box"; if one loses eligibility, the same disclosure.
- **FR rules only if:** (a) a cell becomes eligible (F1 not empty) **and** more than one cell is admitted or the admitted cell needs arms outside R and F (one admitted cell is funded by D-016's rule: outside the cap, 70 CPU-h ceiling, its own reduction order); (b) (0.25, 0.15) fails L1–L3 under the shrunken box; (c) the re-run cannot be reproduced by a second agent; (d) a value changes sign in a way that makes a headline clause (a)–(d) false: that clause is then **deleted, not reworded**.
- Returning to the full box (D-018 option b) after seeing re-run values is barred.

**B. Decisions (status after Gate 3, D-019)**

| # | Item | Status |
|---|---|---|
| B-1 | K0's ρ̄ ≤ 0.1 = G1 hull compatibility test (q = 0) (D-015; renamed, A10 C-9) | **Examined at Gate 3: right on its merits** (A5, A6, A7, A8, A10); not blind, but moot for the outcome (F1 empty under both readings); literal-reading sensitivity sentence added (§A4.5) |
| B-2 | [PROPOSED] items | **All ratified, except ladder step "32 → 16 trials", deleted** (FR Gate 3 §2); MV-mix process ratified with A7 C1, C2, C5; timing draw 2000 ratified with learning arms timed at the top of η̃₁ |
| B-3 | K2 text §A10.2 | **Ratified** (A5; A7 with C3; A10 with C-1, C-2), as edited here |
| B-4 | urban-ii admission | Closed (D-017); re-derived on ring 288 under the box: −0.002 %, not admitted (v2.4) |
| B-5 | A6: no table recompute needed (library frozen, §A7); A9: apply §A13 (ratio-of-sums column; N-V (marginal); no F1 rows; new abstract; Fig. 8 from the core safety pair) and ID-3/ID-11/S-5/S-6 | A9 |
| B-6 | urban-ii funding | Closed (D-016, D-017) |
| B-7 | (a) ρ̄ ordering; (b) G2-HO strata; (c) ρ-dependent 33-ii code | **Closed at Gate 3:** (a) file times consistent (§A5); (b) disclosed (S-24); (c) coded "N-V (marginal …; ρ-dependent)" |
| B-8 | MV-mix TOST power | **Closed (FR Gate 3 item 4):** "possibly inconclusive" accepted; λ_ev 12; MV null cites N-I |
| B-9 | wolfe2 / MV re-time | **Closed:** wolfe2 v2 ratified (SHA `47963a60…`); MV-mix and TP-2 re-timed (A8 e4). **Closed (v2.4):** wolfe3 ratified by A5 for the four frozen vertex sets (D-021), with the revert rule at the checkpoint |
| B-10 | **New (v2.3):** simulated-year length in A7 C1/C2 (525,600 minutes, 197 non-switch days) vs the 366-day 2016 profile year (527,040 minutes) | **RESOLVED 2026-12-22:** A7 confirmed 366 days (527,040 min; 198 days); §A4.3 corrected; no value affected (gate3/A7_addendum_year_length.md) |
| B-11 | **New (v2.3):** HOD approval of D-013…D-022 | HOD |
| B-12 | **v2.4 → v2.5:** offline initialisation measured (+8.0 / +9.0 CPU-h, I-059); C ≈ 140 / 149 of 150 CPU-h | A8 (checkpoint, median of 3 on the production host); ladder unchanged if C > 150 |
| B-13 | `A6_tuning_schedules.md` (D-020 item 6) | **Closed (v2.5):** approved with changes (D-022); applied in §A7 items 11–12, §A6.3, §A13 item 9, §A17 item 6 |
| B-16 | **New (v2.5):** outcome rules mislabel results on synthetic checks (I-062, Critical) | FR, before the freeze; §A10.2–§A10.3 unchanged until then |
| B-17 | **New (v2.5):** 33-ii one-seed weighting cannot be shown to predate the G2 values | disclosed (§A10.1, §A13 item 9) |
| B-14 | **New (v2.4):** D-020 items 7 and 9 cite B3's rules as "A6 §4.3"; B3 is A6 §4.4 (A6 says so in `A6_tuning_schedules.md` §1.6). The ruled text is quoted as given, with the correction beside it | FR to confirm |
| B-15 | **New (v2.4):** A6 readings R-2 and R-5 pending listing (D-020 item 10) | A6 |

**C. Freeze package and mechanics [RULED: FR Gate 3 item 10; A6 C1, A8 C5 merged]**

The freeze is recorded in DECISION_LOG with **each file's SHA-256**; any change after that is an amendment under §A14 (including analysis code). The package contains:
- A1 v2.4 or later (this file, RERUN slots filled) and its Part A lifted into `prereg/preregistration.md` (tags removed, provenance kept in this file; draft written in v2.4);
- `prereg/thresholds.yaml` (every number the code reads; ROOT entropy incl. the `audit` branch and the G2-HO seed, generated at the freeze; draft with placeholders written in v2.4);
- `A6_tuning_schedules.md`, as ruled by FR (D-022), with its SHA-256, and `phase4/FR_ruling_tuning_schedules.md`;
- `A6_method_specification.md` §2–§7 (arm pseudocode, tuning ranges, MB rule, J_mix generator) [A6 C1];
- `wolfe2.py` v2 (SHA-256 `47963a60…`) and `wolfe3.py` (`7f498a10…`, ratified, D-021), with the checkpoint's projection decision (revert rule);
- the whole Phase 4 code tree, **including the analysis scripts** (aggregation, two-stage bootstrap, TOST, outcome-code mapping, audit) [A8 C5];
- `run_matrix.yaml` after the ladder;
- the schedules and their generator;
- `uv.lock` and the golden hashes;
- the 613- and 874-vertex sets and the X₀ pickles;
- the D-018 re-run result files and the filled 15-cell table;
- the FR rulings, including `gate3/FR_gate3_decision.md`, `gate3/FR_ruling_clipping.md` and `phase4/FR_spec_rulings_D020.md`.

**`prereg/SHA256SUMS` is written only at the freeze, by the orchestrator (C-5):** its existence unlocks the evaluation and tuning draws in the runner (`src/cvvbench/data/seeds.py`, `runner/manifest.py`). No agent creates it before then.

| # | Item | Who |
|---|---|---|
| C-1 | Generate and record ROOT (incl. the `audit` branch) and the G2-HO hold-out seed in `prereg/thresholds.yaml` (never chosen after seeing results) | orchestrator / A8, at freeze |
| C-2 | `run_matrix.yaml` matching §A6.2 after the checkpoint's ladder outcome (expected C ≈ 140 / 149 of 150 CPU-h, with the measured offline initialisation; confirmed at the checkpoint), secondaries per §A6.3 | A8 |
| C-3 | Fill the RERUN slots by rule; lift Part A into `prereg/preregistration.md`; remove [PROPOSED]/[SLOT]/[RERUN] tags there | A1: **done as drafts in v2.4** (re-lifted after FR rules on B-13/B-14 and after the checkpoint) |
| C-4 | HOD approval (D-013…D-022 all PENDING HOD APPROVAL) | HOD |
| C-5 | SHA-256 manifest of the package above in DECISION_LOG, by **2027-02-26** | orchestrator |
| C-6 | Optional, outbound, needs the user's go-ahead: public pre-registration DOI (Zenodo/OSF) for the abstract's registration code; FR's advised pre-submission enquiry to the guest editors (FR Gate 3 §4) | user |

**D. Not blocking the freeze, but blocking later steps**
- Phase 4 wall time: workstation physical core count (U5, OQ-4) is needed before 2027-04-30 (A8: about 117–160 CPU-h); WSL2 install commands to the user (D-014). Cross-host equality under the Haswell pin is checked by the golden-hash test before any core run (I-A8-1).
- Discussion text: A3's readings of Picallo 2022 and Ortmann 2020 (R6). **A5 confirmed Picallo 2022 from the arXiv source at Gate 3:** its contraction assumption uses the true sensitivity, and the estimate error enters only additively, so Picallo does not certify the estimated-gradient loop; our L2/L3 test with X̃ ∈ 𝓗 against sampled true X is the missing step.
- Snapshot A5's G2 and certificate scripts (incl. `wolfe.py`, `gs5_*.py`, `an3.py`, `yr.py`) and A8's `wpatch/wolfe2.py` into `pilot_code/` (A10 m-1).
- Supplementary, not core: MV-rural ×3 K2-condition G2; MV-rural (iii) reconnect delay; closed-loop years for families (ii)/(iii) (A5 §13).

## A18. Slots table (v0.1 §A13) — status
v0.1 slots S-A6, S-A8, S-A9 and S-FR are **filled** (A6 §2–§7; A8 §3–§7 with R4/R5 changes; A9 §3–§4 with §A13 edits; FR R1–R7 and D-015). S-A5 is split into SLOT-A5-1…9; **all are filled (v2.2)**. The D-018 re-run adds RERUN-1…20 (§A17 A.2), open by design in v2.3 and **all filled in v2.4**.

---

# PART B — REPORT

## B1. Purpose
Rewrite the pre-registration (v0.1 kept unchanged) to apply every A1 edit in FR's interim rulings R1–R7 (D-013, binding), re-centre it on the null-result headline, reconcile IDs and symbols across A5, A6, A8 and A9, and leave slots only for A5's pending values.

## B2. FR edit checklist (FR §6 table) — all applied

| FR § | Edit | Where in v2 | Applied |
|---|---|---|---|
| A1 | Title final FR-A; new primary-contribution paragraph | §A1 | yes (verbatim; [X] = SLOT-A5-3 = 0.19 % [0.03, 0.47], v2.2, with the mandatory scope row) |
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

## B2b. D-015 insert checklist (FR blind rulings I-039/I-040) — all applied

| D-015 item | Where in v2.1 | Applied |
|---|---|---|
| B-1 insert (G1 hull; controller ρ̄ separate) + not-blind disclosure | §A10.1; §A5 ρ̄ row; §A17 B-1 | yes |
| Q-1 DER-bus insert (rule a; rule b as sensitivity, incl. MV-rural) | §A4.4 | yes |
| Q-2 eligibility-unit insert; 33-ii-T5 → exploratory OC-3 outside F1; urban-ii ring-288 entry unit with disclosure; 33-iii unit f31 c35 | §A1, H5, §A4.2, §A4.4, §A4.5, §A10.2 item 4, §A10.3, §A11, §A12, §A13 items 1, 6, 7, 9 | yes |
| Q-2 Methods/Limitations plain-words insert | §A13 item 9 | yes |
| Q-3 comm-ii insert (non-admitting G2 row) | §A4.4; §A4.5 row 14; SLOT-A5-9 | yes |
| Q-4 tie definition | §A4.4 | yes |
| A-3 transformer-loop disclosure + "MV-only loops" sensitivity | §A4.4 | yes |
| 15-cell table; F1 only confirmatory admitted cells; denominator rule; §A10.3 + abstract insert | §A4.5; §A10.3; §A1; §A13 item 6 | yes |
| urban-ii pending G2 with run-matrix consequence | §A4.2, §A6.4, H12, OC-14 | yes (cost is a proxy) |
| SLOT-A5-1, -2 filled with A5's scope wording ("sampled operating envelope with a measured margin") | §A3.1, §A5, §A4.5 | yes |

No "only eligible" or "confirmatory" wording for 33-ii-T5 remains, except in §A16 ID-10, which records the superseded text.

## B2c. Final-fill checklist (close prompt; D-016, D-017; I-043) — all applied

| Item | Where in v2.2 | Applied |
|---|---|---|
| SLOT-A5-3…9 filled from A5 §8.3–§13 (incl. §11 MV-rural, now in the report) | §A1, §A2, §A3.1, §A4.2–§A4.5, §A5, §A10, §A11, §A12, §A17 A | yes; no slot open |
| F1 empty, 0 of 15; confirmatory null (TOST, VM NI, F3/F4); abstract template | §A1, §A10.2 items 2, 9, §A10.3 (F2 primary), §A11, §A13 item 6 | yes; positive abstract variant withdrawn |
| ρ̄ 0.25 vs 0.15 disclosure (0.282 / 0.767 / 0.031); T5 above floor at 0.15 | §A10.1 table; H5; §A4.5 rows 2–3 | yes, with the direction correction (§B4) |
| Ceilings = one untuned identifier design; bound = gap to the oracle | §A10.1; H2; §A1 scope row | yes |
| MDE vs tie margin per cell; where TOST may be underpowered | §A10.4 | yes (MV-mix event windows; 33-i and MV-mix (ii) unverified) |
| wolfe2 setting; A5 conditions (a), (b) | §A5 item 1; S-23 | yes |
| Budget A8 §7.6 135.9 / 167.1 with deterministic ladder | §A6.2, §A6.3 | yes |
| Order of work: Gate 3 → implementation → 7-day timing checkpoint (timing only) → freeze → tuning → evaluation | §A17 0 | yes |
| D-016: urban-ii funding; §A6.4 superseded; OC-14/H12 deleted | §A6.4; §A2; §A11 | yes |
| I-043: N-V vs N-I per cell; no blanket wording; post hoc ≥ 0.28 row descriptive | §A1 scope row; §A4.5 (column and totals); H3–H6, H10; OC-1, 2, 6, 8; §A13 items 3, 6 | yes |

## B2d. Gate 3 (D-019) and D-018: reviewer condition → where applied (v2.3)

FR codes: A accept, Am amend, R refuse. "As given" = the reviewer's exact text is in the document.

| Source | Condition | FR | Where applied in v2.3 |
|---|---|---|---|
| FR item 1 / A10 C-1 | Per-window mean everywhere; ratio of sums secondary; column in §A4.5 | A | §A9 aggregation rule and P4 (as given); §A10.2 items 2–3; §A4.5 header and column; S-26 |
| FR item 2 / A10 C-2 | New principal-finding sentence; bans; N-V (marginal) | Am | §A1 primary contribution and scope row; §A4.5 null-reason definitions and row 2; OC-2; §A13 item 6; banned phrases removed (only the ban lists quote them) |
| FR item 3 / A6 C3, A10 C-3, I-045, I-049 | Seeds stay 10; cap 150; arm-neutral ladder (i)–(vii); no trial/arm/twin cuts; inconclusive rule; learner seed SD reported | A / Am (seed cut refused) | §A6.3 ladder; §A8.1; §A10.4 caveats |
| FR item 4 / A5 Q3, A7 Q3, A6 C6 (R), A10 C-4 (R) | "Possibly inconclusive" accepted; λ_ev 12; MV null cites N-I; λ_ev 24 supplementary | A | §A4.3 MV-mix; §A10.4 rows and rule; H6; §A13 item 6 |
| FR item 5 / A6 C4 | ≥ 8 Sobol trials per dimension (32 / 64); convergence flags and dimension counts (as given); 32 → 16 deleted; projection compression disclosed | A | §A7 item 4; §A6.2 TP rows and parity row; §A6.3 step 4; S-29; R-A8-4 |
| FR item 6 / A10 C-5 | Safety pair into the core; audit criteria (a)–(d); `audit` seeds | Am | §A6.2 row; §A6.3; §A10.2 item 9; §A8.2; §A13 item 5 |
| FR item 7 | Implementation allowed now; allowed / not-allowed lists | — | §A17 order of work item 2 |
| FR item 8 | Re-run values enter by rule; FR rules only in (a)–(d) | — | §A17 A.2 slots and fill rules; §A6.3 last bullet |
| FR item 9 / A8 C4 | Cuts 1–4 for every arm (as given); median of 3; freed-hours order; cut 5 not budgeted | A | §A6.2 source note; §A6.3; §A17 item 2 |
| FR item 10 / A6 C1, A8 C5 | Freeze package with SHA-256 per file, code tree incl. analysis scripts | A | §A17 C; §A14 |
| FR §1 | Freeze conditions (a)–(d); KR-6 unchanged | — | header "Not" row; §A17 item 5; §A12 KR-6 |
| FR §4 | Desk-reject risk; cover-letter lead; pre-submission enquiry | — | §A13 item 10; §A17 C-6 (user's go-ahead) |
| D-018 (A5 C1) | (1 − a_d)·Q_max box for every dithered OFO arm incl. unprojected; 0.80 at a_d 0.20; full box for B1 and the probe run; re-projection before dither; box-change minutes; certificate sentence; eligibility re-derived; option (b) barred | ruled (a) | §A5 item 3 table, item 4, certificate paragraph, scope item 7; §A9 D5; §A12 KR-5; H1, H11, OC-11; §A13 item 9; §A17 A.2 fill rules; RERUN slots throughout |
| A5 C2 | wolfe2 text–code match | A (done) | §A5 item 1 (wolfe2 v2) |
| A5 C3 | Tight solver abst = 1e-12·‖X₀‖₂ | A | §A5 item 1; S-28 |
| A5 C4 | Measured MV s_b 1.40, ≈ 269 windows; (ii) adequate | A | §A10.4 MV rows |
| A5 C5 | Dither only through the box; saturation shares; "3·10⁻⁴ in λ at ρ̄ = 0.25" | Am | §A5 certificate paragraph; scope item 2 |
| A5 C6 | Two-stage window-then-seed bootstrap in 3-draw cells (as given) | A | §A8.4; §A10.3 CIs; §A10.4 rule |
| A5 (other) | F2 intersection–union sentence; w_v dominates J_tune on MV | A | §A10.3 F2; §A7 item 6 |
| A6 C2 | Library and MV budget knobs (as given) | A | §A7 library paragraph |
| A6 C5 | Projection-compression sentence (as given); D1 raw and projected | A | §A10.1; §A9 D1; §A13 item 9 |
| A6 C7 | Limitations: 30-day tuning episodes (as given) | A | §A13 item 9 |
| A6 C8 | B3 paired on load, PV and noise only (as given) | A | §A8.4 |
| A6 Q2 | Literal-reading K0 sentence | A | §A4.5 null-reason list |
| A7 C1 | Fixed count, uniform onsets, overlap redraw (as given) | A | §A4.3 33-iii process (A1 note on year length, §A17 B-10) |
| A7 C2 | MV-mix switch/fault collisions (as given) | A | §A4.3 MV-mix |
| A7 C3 / A10 C-7 | 33-iii unit value: family-best arm primary, with slots | Am | §A4.5 row 3; §A10.2 item 4; OC-6; RERUN-4…7; S-31 |
| A7 C4 | 120 distinct days without replacement | A | §A4.3 33-ii schedule |
| A7 C5 | Ladder MV-mix 6 months scales event/switch counts | A | §A6.3 step (iii) |
| A7 C6 | MV-rural measured s_b; (ii) row | A | §A10.4 |
| A7 C7 | σ_n ≥ 2.30·10⁻³ (ratio 1.150) | A | §A4.2; §A4.5 row 3 |
| A8 C1 | wolfe2 v2 path and SHA-256 (as given) | A | §A5 item 1 |
| A8 C2 | Budget columns from (e4)/(e6) | A | §A6.2 table; R-A8-2 |
| A8 C3 | Median of 3 on the production host (as given) | A | §A6.3 step 1; §A17 item 4 |
| A8 C6 | `box_change` flag in the log schema | A | §A9 D5 |
| A8 C7 | MV proxy labels; 82 windows | A | §A10.4 MV row |
| A10 C-6 | "Favourable to the null; Tab. S-x" | A | §A10.1 |
| A10 C-8 | Full ρ grid and reason | A | §A5 grid row |
| A10 C-9 | "G1 hull compatibility test (q = 0)"; TOST upper bound structural | A | §A10.1; §A10.2 item 3; S-30 |
| B-2 | Ratifications | A (32 → 16 deleted) | Tags paragraph; §A17 B-2; ratified tags at §A4.3, §A7 item 6, §A10.2 item 9, §A13 item 7 |

## B2e. v2.4: D-018 re-run, D-020, D-021, A5 §14.9(a), I-060 → where applied

| Input | What | Where |
|---|---|---|
| D-018 re-run (A5 §14; `an4_box_*.txt`) | RERUN-1…20 filled; every value checked against the an4 file; values §14 does not print computed by A1 with `an4.cell` (labelled) | §A1, §A2, §A4.2–§A4.5, §A5, §A7, §A10, §A11, §A12, §A13 item 6, §A17 A.2 |
| Prompt item 1 | unit f31 c35, lib_ML: 0.077 (= orchestrator's value), CI [0.050, 0.114] from `an4.cell(arm='lib_ML')` | §A4.5 row 3, RERUN-4 |
| D-020 items 1–11 | exact texts for A1, quoted as given | §A9 D4 (1); §A4.3 (2, 3, 4); §A17 item 4 and §A9 D5 (5); §A7 item 11 (6); §A17 item 6 and §A7 item 12 (7); §A7 item 12 (8); §A5 item 4 (9); §A16 (10); §A8.2 (11); budget §A6.2 |
| D-021 | wolfe3 ratified for the four frozen sets; revert rule; stress-set disclosure | §A5 item 1, §A6.2 cut 3, §A6.3, §A17 items 2, 4, C; B-9; S-32 |
| A5 §14.9(a) | B3: ISS in the excitation, "stability-certified (ISS)", never "contraction-certified" | §A5 (after Prop. CERT), §A6.1 B3 row, OC-10 wording; S-33 |
| I-060 | (0.15, 0.10): 33-ii upper limit 0.800 > floor; stated beside the headline and in the sensitivity table; "robust to ρ̄" not used | §A1 new row; §A4.5 row 2; §A10.1 table and text; OC-2; §A12 KR-2; §A13 item 6 bullet |
| Prompt item 4 | `prereg/preregistration.md` (Part A, clean) and `prereg/thresholds.yaml` drafted; `prereg/SHA256SUMS` **not** created | `prereg/` |
| Prompt item 5 | `A6_tuning_schedules.md` referred to, no number copied | §A6.2, §A7 items 11–12, §A17 item 6, B-13 |

**Clauses made false by a filled value (FR Gate 3 item 8 d; deleted, not reworded):**
1. §A10.1: "the null does not hinge on the choice of ρ̄" — false under the box re-run at (0.15, 0.10) (33-ii upper limit 0.800 > 0.5; I-060). **Deleted** (S-36).
No other sentence became false. Checked: the four headline reasons (a)–(d); "t-interval upper limit … so this bound is marginal" (0.584 > 0.5); "concentrated in one configuration" (T5 0.524); "where the value is larger … MV-rural" (0.365 > 0.187); H4's "≈ 88 %" (1.56 / 1.77); "the family-best rule makes the larger value primary" (0.077 > 0.049); "MV (iii) upper CI above the floor" (0.536); "the frozen ρ̄ raises the 33-iii and G2-HO ceilings" (family 0.064 vs 0.031; G2-HO 0.087 vs 0.058; the entry unit moves the other way, added as its own row); "lowers the 33-ii ceilings by 0.09 / 0.24" (0.094 / 0.241); "MV (iii) exceeds the v1 value" (0.365 > 0.288).

**Code re-derived by rule:** comm-ii was coded "N-I + N-V" in v2.3 although its t-interval upper limit was already above the floor (0.561); under the box it is 0.542, so the §A4.5 rule gives **N-I + N-V (marginal)**. Non-admitting either way; no eligibility changes.

**Discrepancies found while checking (none changes a code):**
1. A5 §14.2 quotes the 33-iii unit as IMM 0.049; by the family-best rule (FR Gate 3 on A7 C3) the primary unit value is lib_ML 0.077, which §14.2 does not print.
2. v2.3's ratio-of-sums value for urban (0.071) was lib_ML's; the per-window arm is cheb_centre (0.141). The column now uses the per-window arm throughout.
3. v2.3's unit CI [0.032, 0.123] (A7, day × start-time clusters, B = 4,000) and an4's day clusters (B = 2,000) differ in cluster key; on the full-box pickle an4 gives 0.072 [0.044, 0.110]. v2.4 uses an4's rule, as the prompt asks.
4. an4's draws reproduce A5's old CIs to within 0.01 (e.g. MV ≥ 0.28 subset 0.737 [0.529, 0.959] against A5's [0.524, 0.955]); A5 states the same (§14.0).
5. D-020 cites B3's rules as A6 §4.3; B3 is A6 §4.4 (B-14).
6. s_b = 1.398 (MV power) is from the full-box run and was not re-estimated (§A10.4, labelled).

## B2f. v2.5: orchestrator corrections → where applied

| # | Correction | Where |
|---|---|---|
| 1 | D-022 applied: 36-day REC recording with pooled Γ̂₀; J_tune equal family weights; 100-redraw rule; 90-day sparse-density check (reported, never used; secondary S-T before S2); "all trials infeasible" rule; G2-HO reported only; shared-profile-year limitation; "FR ruling pending" removed | §A7 items 11–12; §A6.3 (step 1, secondaries, freed hours); §A13 item 9; §A17 items 6, C; B-13; `prereg/thresholds.yaml` (tuning, recording, sparse check) |
| 2 | Offline initialisation measured (+8.0 / +9.0, I-059): C ≈ 140 / 149 of 150 CPU-h, confirmed at the checkpoint | §A6.2 rows, §A6.3 step 1, C-2, R-A8-8, B-12, header |
| 3 | 33-ii unit: one seed per configuration, 24 windows each, stated beside the headline; pooled (0.349 [0.057, 0.482], t upper 0.480; at (0.15, 0.10) 0.495 [0.042, 0.697], just below the floor) and equal-weight (0.181 [0.028, 0.454], t upper 0.560) variants; provenance of the rule: **cannot be shown** | §A1 new row; §A4.5 row 2; §A10.1 table; §A13 item 9; B-17 |
| 4 | Four placeholders in `thresholds.yaml`: `root_entropy`, `g2_ho_holdout_seed`, `analysis_entropy`, `schedules_document_sha256` | `prereg/thresholds.yaml` header |
| 5 | §A10.2–§A10.3 outcome rules marked PENDING (I-062), text unchanged | §A10.2, §A10.3; B-16 |

**Discrepancy found:** the orchestrator's "about 0.136" for the equal-weight variant is reproduced only when the best no-learning arm is chosen per configuration (0.136 [0.018, 0.330]). The ceiling rule picks one arm per cell; under that rule the value is 0.181 [0.028, 0.454] (lib_ML). §A10.1 reports the ceiling-rule value and names the other. Neither changes eligibility.

## B3. Method
Read the binding rulings, A10's review and every Phase 3 report named in the header; took numbers only from named reports or preserved logs (one new lookup: MV-rural ×2 ‖X₀‖₂ = 0.01786 from `pilot_code/a7p3/gate.log` line 44). No simulations were run; no pilot was needed. No A5 interim scratchpad files were used.

## B4. Results / verdict
**v2.3 (Gate 3 conditions):** every FR Gate 3 ruling, the D-018 clipping ruling and every accepted reviewer edit are applied (§B2d); the refused items (A6 C6, A10 C-4, A10 C-3's seed cut) are recorded with FR's reasons. Banned phrases occur only inside the ban lists. **Open by design:** RERUN-1…20 (§A17 A.2), filled by rule from the D-018 re-run. **Readiness for the freeze:** blocked only by FR §1 (b) re-run values, (c) the 7-day checkpoint and ladder outcome, (d) the wolfe3 decision, and HOD approval.

**Inconsistencies found in v2.3 work:**
1. **Year length:** A7 C1/C2 (accepted as given) use 525,600 minutes and 197 non-switch days; the 2016 profile year has 366 days (527,040 minutes). Raised as §A17 B-10; **corrected in §A4.3 by A7's addendum (I-053)**.
2. **33-iii unit CI:** A7 gives [0.032, 0.123] for the lib_ML unit value; A10 reports the point values only. The slot takes the re-run value, so nothing is chosen here.
3. **(0.25, 0.10):** A10 says it passes; A5's printed grid does not list it. Quoted as A10's statement.
4. **"τ ≤ W/2" (A10 C-8):** L2 τ is 64 min against W/2 = 60 min, so I wrote "≈ W/2".
5. The earlier v2.2 list (ρ direction, 600-window case, G2-HO strata) is closed or disclosed (S-24, S-25; §A10.1).

**v2.4:** the D-018 re-run is entered by rule; **0 of 15 cells is eligible; F1 is empty; the study stays a confirmatory null study.** D-020, D-021, A5 §14.9(a) and I-060 are applied (§B2e). One clause was deleted under FR Gate 3 item 8 d. `prereg/preregistration.md` and `prereg/thresholds.yaml` are drafts; `prereg/SHA256SUMS` was not created. **Readiness for the freeze:** blocked by FR's ruling on the A6 tuning schedules (B-13), the 7-day timing checkpoint with `offline_init` (I-059) and the wolfe3 revert test, and HOD approval.

## Issues identified
- **(v2.3)** See §B4 items 1–4.
- **(v2.2)** Items 1–7 of the v2.2 verdict are closed at Gate 3 (B-7, B-8, B-9). Earlier issues below are kept for the record; 0 and 0b are closed by D-016/D-017 (urban-ii not admitted; MV-rural ×2 certified).
0. **(v2.1) urban-ii cost is unmeasured.** If admitted, the core rises to ≈ 172–195 CPU-h before the ladder and ≈ 147–167 after it (bus-count proxy, §A6.4); the quadratic case breaches the 150 cap and needs an FR ruling. All three secondaries (including the certified-vs-uncertified safety pair behind Fig. 8) are lost either way.
0b. **(v2.1) The `case33bw` certificate is a sampled-envelope certificate**, not a proof over all operating points, and MV-rural has none yet: the manuscript's "stability-certified" claim is scoped accordingly (§A5).
1. **B-1 — RULED (D-015)**, not blind; see §A10.1. Original text kept for the record: **B-1 (Major, new).** If A5's frozen certificate needs ρ̄ > 0.1 (A10's passing point gives 0.106, R3), the K0 definition (FR1-5: "inside a hull certified at ρ̄ ≤ 0.1") read literally makes every cell K0-inactive, so 33-ii-T5 would lose eligibility and F1 would be empty. FR must say which hull the bound refers to before the freeze.
2. **33-ii switching schedule was undefined** in A6/A8. I proposed one that mirrors A5's G2 (ii) design so G2 re-run and K2 runs share conditions (§A4.3). Needs ratification.
3. **ID clash between A9 and FR:** A9 used TP1–TP5 for topologies; FR R4 uses TP-n for tuning rows and R2/D-013 use T5 for the topology. I followed FR (topologies T1–T5, tuning TP-n); A9 must update.
4. **A8's projection-identity shortcut is wrong** for scaled bank outputs (ĉ·X_j with ĉ ∈ [0.7, 1.5] can leave 𝓗). Π_𝓗 must run for every arm (R-A8-6).
5. **Library vs certificate vertex set** were the same 110-element set in A6. After I-037 they should differ (q-extreme vertices are not regimes). Proposed split in R-A6-3; A5/A6 to confirm.
6. **R2 does not assign the VM non-inferiority tests to a Holm family**; I placed them in F2 [PROPOSED].

## Open questions
1. ~~A7/A8: B-10 (year length in the onset rule).~~ Resolved (I-053).
2. ~~A5: wolfe3 ratification.~~ Done (D-021).
3. A9: apply §A13 (null-reason and ρ̄ columns; no F1 rows; confirmatory-null abstract) and the symbol choices S-5…S-8, ID-3.
4. ~~FR: rule on `A6_tuning_schedules.md`.~~ Done (D-022). FR: confirm the B3 section number (B-14) and rule on the outcome rules (I-062).
5. A5 (optional): print the lib_ML unit value and the other A1-computed rows in §14, so that a second agent's numbers stand beside mine.

## What I could not do
- (v2.4) Re-run anything: every value comes from A5's pickles and A5's code; I re-ran no simulation. The closed-loop year under the box was not re-run by A5 either (§A5).
- (v2.3) Fill the RERUN slots: the D-018 re-run values are not yet available to me, and I did not open A5 §14 or A5's scratchpad.
- (v2.3) Year-length detail (B-10): resolved after v2.3 by A7 (I-053).
- (v2.2, still true) Check TOST power for 33-i: no replicate variance exists for it.

## Sources consulted
- (v2.4) A5 §14 (incl. §14.9); `a5p3/an4_box_33_rb0.25.txt`, `an4_box_33_rb0.15.txt`, `an4_box_mvr_x2.txt`, `an4_box_urban.txt`, `an4_box_comm_33i.txt`, `an4_old.txt`; A5's `code/an4.py` and `code/an3.py` (≥ 0.28 rule), run read-only on A5's box pickles from `scratchpad/a1p3w3/v24/` (`fill.py`, `ho.py`, `urb.py`, `u2.py`, `chk_old.py`; outputs `fill.out`); `phase4/FR_spec_rulings_D020.md`; DECISION_LOG D-020, D-021; ISSUE_TRACKER I-059, I-060; `phase4/A6_tuning_schedules.md` (header and §1.6 only); `src/cvvbench/data/seeds.py`, `runner/manifest.py`, `control/projection.py`, `data/schedules.py`, `configs/feeders/*.yaml` (for the thresholds keys).
- (v2.3) `gate3/FR_gate3_decision.md`, `gate3/FR_ruling_clipping.md`, `gate3/{A5,A6,A7,A8,A10}_review.md`; DECISION_LOG D-018, D-019; A8 §7.6 (e4)–(e6); A5 §7.4 grid. A5 §14 and A5's scratchpad were not opened (re-run values stay blind).
- (v2.2) `A5_G2_value_gate_and_CERT.md` §8.3–§13; `A8_software_architecture_and_runplan.md` §7.6; `FR_blind_rulings_I039_I040.md` addendum (D-016); DECISION_LOG D-016, D-017; coordinator note on I-043. TOST power arithmetic in-line (§A10.4), no simulation.
- (v2.1) `FR_blind_rulings_I039_I040.md`; `A5_G2_value_gate_and_CERT.md` §7–§8; `A7_G_screen.md`; DECISION_LOG D-015; SimBench 1.6.3 bus counts (`/tmp/claude-0/s/127954732872/scratchpad/a1p3w3/nbus.py`, venv `a7/venv_grid`).
- Project files listed in the header; `pilot_code/a7p3/gate.log` (MV-rural ‖X₀‖₂); `pilot_code/a1p3/share33.out` (share table, v0.1); FR evidence logs as cited by FR (`pilot_code/frp3/`), not re-run.
- No external references were added; every cited paper is as verified in A3's master CSV, A5 §4.1 or FR R6.
