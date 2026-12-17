# A1 — Research Theme Mapping (Deliverable 4) and Scientific Positioning Report

| Field | Value |
|---|---|
| Agent | AGENT 1 |
| Role | Principal Research Scientist (team lead for the scientific direction) |
| Date | 2026-12-17 (the brief's template date is 2026-12-16; this report was written after all round-1 Phase 0 reports were complete) |
| Deliverable(s) covered | Deliverable 4 "Research Theme Mapping", plus a scientific positioning report, a cross-report consistency check, a challenge of round-1 assumptions, and a consolidated list of user inputs needed before Gate 1 |
| Status | **COMPLETE.** Limits: (a) I did not read the full text of any closest-competitor paper (C4-17 and R44/R46 were read at abstract or metadata level only); (b) I re-checked the round-1 claims against the primary inputs by spot checks, not by a full re-audit; (c) my ANDES grid-forming smoke test did not get past initialisation (§2, item 13). Details are under "What I could not do". |
| Inputs read | `docs/PHASE0_BRIEF.md` (incl. venue update D-004); all round-1 reports in `AGENT_REPORTS/phase0/` (A2_special_issue_journal, A2_jcr_q1_venues, A6, A5, A3 .md + .csv, A7, A8, RD_director_scan); `ISSUE_TRACKER.md`; `DECISION_LOG.md`; `PROJECT_STATE.md`; `APPROVAL_GATES.md`. Primary inputs consulted: `_inputs/special_issue_page.txt`; `_inputs/nested_learning_neurips2025.txt`; `_inputs/nested_learning_neurips2025.pdf` (p. 9 rendered at 200 and 400 dpi) |

**Labels.**
- **[FACT]**: established, with source. **[CHECKED]** marks a fact I re-checked myself in this task against a primary input or an authoritative record.
- **[ANALYSIS]**: my reasoning (team analysis).
- **[HYPOTHESIS]**: a claim that still has to be tested.

**Conventions.**
- Literature IDs (C1-01, T-05, N-01, …) are A3 entry IDs. R-numbers (R44, R46, …) are the R&D Director's references (`RD_director_scan.md` §12).
- Works I verified in this task that are in neither list are marked **NEW**, with DOI and verification route.
- "NL" means Nested Learning (Behrouz et al., NeurIPS 2025). "CR" means the NeurIPS camera-ready PDF.
- No paper title is proposed. All directions remain preliminary until Gate 1.

---

## 0. Bottom line

1. **[ANALYSIS] NL maps substantively onto only one scientific question in this scope.** When learned components of a grid controller or estimator adapt online under structured, recurring non-stationarity, does adaptation split into **period-separated levels with retention** (NL levels, CMS) beat single-rate online adaptation, offline gain scheduling and robust fixed tuning on control-relevant and safety-during-adaptation metrics? The answer must hold while the learner's update periods stay slower than the plant modes it acts on. Every other NL element either reduces to a known mechanism or has no grid payoff:
   - the delta rule is NLMS-type adaptation;
   - deep optimisers have no grid payoff;
   - self-modification is uncertifiable in a control loop.
2. **[FACT, CHECKED] The R&D Director's primary direction D2 faces stronger prior art than the round-1 reports state.** C4-17 (Alduaij, Chao, Weng, IEEE TCST 2026, doi:10.1109/tcst.2026.3692709) states in its abstract (read via OpenAlex) that it uses "online neural schedulers that adapt controller parameters to changing operating conditions while preserving stability certificates", "learned neural schedulers operating at multiple timescales", and a "differentiable simulation environment", for grid-forming inverters.
   - That is D2's "certified set + multi-rate adaptive gains" hinge.
   - What C4-17's abstract does **not** claim is retention or revision across recurring regime sequences, i.e. continual-learning memory. If a gap remains, it is there. The full text must confirm it.
3. **[FACT, CHECKED] "Continual learning for fast frequency control is missing" (A3 G2) is overstated.**
   - Liu et al., IEEE TSTE (Crossref issue 2025-04), doi:10.1109/tste.2024.3488062 (**NEW**), targets catastrophic forgetting in multi-area AGC with orthogonal weight modification.
   - Rashid et al., Energy Convers. Manag. X 2026, doi:10.1016/j.ecmx.2026.101896 (**NEW**), adapts frequency control "without catastrophic forgetting" and validates on OPAL-RT.
4. **[ANALYSIS] Venue fit.** For IEEE TSG with no HIL, the lowest-risk placement of the learning is at **secondary/supervisory time scales** (seconds to hours), where RMS or quasi-static simulation is accepted evidence. Inner converter loops are the wrong place. The grid-forming theme (A2 cluster C1) is the most SI-central, but also has three risks: the highest HIL expectation in TSG (A7 §2.2), RMS-fidelity limits, and the C4-17 overlap.
5. **[FACT, CHECKED] Round-1 reports contradict each other on several points** (§2). The ones that matter:
   - the CMS chunk-size definition (A6 misreads the CR; A5 is right);
   - the Newton–Schulz gradient factor (A5 is right);
   - the DGD stability condition (RD's guard is necessary but not sufficient);
   - ANDES-in-the-loop RL feasibility (A7 and A8 differ because they assume different control intervals);
   - D2's novelty statement (contradicted by C4-17).
6. **[FACT, MEASURED] No bundled ANDES 2.0.0 case contains a grid-forming or VSG unit.** I scanned every bundled `.xlsx` case and none has a REGF/REGCV sheet. A naive insertion into IEEE-14 failed TDS initialisation. Every GFM experiment therefore needs a hand-authored, validated case. A7's E2 compute estimate is extrapolated from a Kundur case with no GFM units.
7. **Before Gate 1 the user must decide or supply** (§5): confirmation of the JCR quartile for TSG; any HIL/real-time access through collaborators; a target submission date (the Energies deadline no longer binds); a paper-type preference (method / protocol-led / theory-heavy) and whether a qualified or negative result is acceptable; workstation specifications; and library access to the closest-competitor full texts.

---

## 1. Theme map

### 1.1 NL principles, reduced to operational content (from A6, A5 and the CR)

| Code | NL principle | Operational content for an engineer [ANALYSIS] | Evidence status in the NL paper | Mathematical status (A5) |
|---|---|---|---|---|
| P-L | **Multi-time-scale levels** (Def. 2; ordering ≻) | Components are grouped by how often their state is updated; slower levels condition faster ones. | Framework, re-derivations only; no theorem [FACT, A6 §3 C0] | Well defined only after fixing decomposition, time unit and phase; =_f is not transitive (A5 §4) |
| P-AM | **Associative memory / context-flow compression** (Def. 1) | Each adaptive part solves a key→value regression online. A *design language*: choose objective, memory class, optimiser, retention. | True by construction; "compression" never quantified [FACT, A6 §3 C1] | Ordinary ERM; linear surrogates have no minimiser (A5 §5.1) |
| P-CMS | **Continuum Memory System** (Eqs. 30–31; App. C) | A chain (or parallel bank) of blocks, block ℓ updated every C^(ℓ) steps from accumulated errors: a multi-rate zero-order-hold learner. | Specification only. No ablation, no forgetting measurement in CR [FACT, A6 §3 C7]. The continual-learning argument is verbal [CHECKED: CR App. C, "hardly forgetting important knowledge"]. | (31) sums C+1 terms; C^(ℓ) is defined implicitly (§2, item 2); the cost claim is unsupported (A5 E25) |
| P-DR | **Delta-rule online adaptation** (Eqs. 27–29, 36, 71) | W ← W(αI − η k kᵀ) + η v kᵀ: normalised-LMS / projection-type adaptation. | No standalone evaluation in CR [FACT, A6 §4f] | (28) does not follow from (27). The **implicit (proximal) form is unconditionally non-expansive**; the explicit form is expansive if ‖x‖² > 2 (A5 §2.2.6) |
| P-MI | **Meta-learned initial states** (App. C Eq. 40–41; App. E) | An offline-learned prior for each fast level, re-initialised at slow-level boundaries. | Asserted "essential" (App. E), no evidence in CR (A5 U7) | Bilevel / MAML-type; theory exists for 2 levels (A5 §5.2) |
| P-DO | **Deep optimisers** (Eqs. 17–24, App. D) | Momentum/Adam/Muon read as memories of gradients; DMGD, delta momentum. | No experiment in CR; arXiv has a 2-D toy and M3 (A6 §1.3) | Several sign/order errors (A5 E1, E2, E7, E18) |
| P-SM | **Self-modification** (self-modifying Titans, Eqs. 62–77) | Memories generate their own targets, learning rates η_t and retention α_t. | Only as part of HOPE in Table 1 (A6 §3 C6) | Stability needs η ≤ (1+α)/2 plus bounds on self-generated values; can grow exponentially (A5 §2.2.12) |

### 1.2 Grid phenomena that could justify an NL principle

The time-scale ranges below are background **[UNVERIFIED in detail]**. RD §4.3 cites R40/R41 for them, but nobody has checked the numeric ranges against the full texts.

| Phenomenon | Time scale | Why it might call for an NL principle [ANALYSIS] |
|---|---|---|
| Inner converter / EMT dynamics | µs–ms | **None**: learning here is neither needed nor certifiable (A6 §8.2; A5 P5) |
| Electromechanical / inertial response, primary frequency control, GFM virtual inertia/damping | ~0.1–10 s | The plant modes that adaptation must **not** overlap (A5 P5: closed-loop stability is plausible only when adaptation is much slower) |
| Secondary control / AGC, Volt-VAR set-points | s–min | A natural home for the fastest **learning** level |
| Operating-point drift: dispatch, renewable share, inertia online | min–h (diurnal) | Medium level; recurring daily, so retention matters |
| Seasonal and structural change: unit retirements, DER growth, ageing | weeks–years | Slow level; consolidation |
| Discrete events: line trips, topology switches, islanding, extreme weather | instantaneous, rare, sometimes recurring | A periodic clock reacts with latency up to C^(ℓ) (RD §4.3). Retention of *seen* rare events is a testable CMS hypothesis; handling *unseen* events is not (RD W12) |
| Telemetry at mixed native rates (PMU tens of Hz, SCADA seconds, metering 15 min) | mixed | Chunk-wise or multi-rate updates aligned to data cadence (A6 §8.1) |
| Absence of online labels | — | Inner objectives must be self-supervised, e.g. prediction error or physics residuals (P-AM; precedent C5-07) |
| Safety-critical operation | — | Bounds needed on the learner itself (P-DR implicit form) and on the closed loop (time-scale separation, structural stability) |

### 1.3 Theme map matrix (A2 clusters × NL principles)

The clusters are A2's C1–C6 (`A2_special_issue_journal.md` §2.3). I split C1 and C5 where the mapping differs. Verdict legend:
- **S** = substantive: an NL principle addresses a named grid phenomenon, and the claim can be tested.
- **C** = conditional: substantive only under the stated conditions.
- **X** = superficial: a vocabulary transplant, or not testable with our resources.

| Cluster (SI topics) | (a) NL principles that could genuinely address it | (b) Grid phenomenon that would justify it | (c) Strongest existing literature (A3 IDs; RD refs; NEW) | (d) Verdict and reasons | TSG evidence bar and feasibility (A7/A8) |
|---|---|---|---|---|---|
| **C1a** Adaptive inertia / frequency-response **estimation** (topic 7) | P-CMS as a multi-rate estimator (event / diurnal / seasonal); P-DR as the per-level update; P-MI for new-system priors | Online inertia varies with dispatch on a diurnal cycle and declines structurally; offline-trained estimators drift | C4-09, C4-10 (reviews); T-05 (estimation-in-the-loop control); C5-04 (Bayesian PINN identification); A2 §7 #13 (Energies residual PINN); drift analogues C2-08–C2-10; generic memory time-series models C1-16, C1-17, N-01 | **C.** A clean test of the retention/revision hypothesis with physical ground truth, in simulation. Conditions: (i) beat **multi-forgetting-factor RLS / Kalman banks** (the classical multi-rate memory; §4, item L) and TTA baselines; (ii) accept that labels exist only in simulation. Already-done risk is medium–high (RD D1). | QS/RMS evidence is acceptable for estimation. **No open measured-inertia dataset** (A7 §1.2). CPU-feasible. |
| **C1b** Grid-forming / VSG **adaptive control** of virtual inertia and damping (topics 7, 12) | P-L (learning periods separated from plant modes), P-DR (bounded implicit updates), P-CMS (retain regime-specific gains), P-MI (prior gains). **Not** P-SM. | Inertia decline, changing grid strength (SCR), topology events. Controller gains tuned for one regime are sub-optimal in another. | C4-01–C4-03, C4-07, C4-08 (rule-based adaptive), C4-11, C4-12, C4-13, C4-15, C4-16, T-06, T-12; **C4-17 (closest)**; C3-02 / R53, R54 (stability by construction); C4-19 (current limiting); RD R44 (Pareto benchmark), R46 (physics-informed safe RL VSG) | **C, at high risk.** (i) C4-17's abstract already claims multi-time-scale online neural gain scheduling inside Lyapunov certificates [CHECKED]. (ii) Adaptation must be at least an order of magnitude slower than 0.1–10 s modes, which removes "event-level" learning (§4, item C). (iii) A field crowded with DRL VSG tuners; R44 asks whether DRL pays off at all. What remains open: **retention/revision across recurring regime sequences** with safety-during-adaptation accounting. That is unconfirmed until C4-17 is read in full. | **Highest evidence bar.** HIL/real-time/test-bed wording in 18 of 100 sampled TSG GFM/inertia abstracts (A7 §2.2; crude regex). RMS fidelity cannot show current limiting or PLL/EMT effects (A7 R-E2). **No bundled ANDES GFM case** (§2, item 13). |
| **C1c** Frequency/voltage stability control at **secondary** level (topic 13; LFC/AGC, oscillation damping) | P-L, P-CMS, P-DR, P-MI | Secondary/AGC loops act over seconds to minutes. Non-stationarity comes from inertia decline, EV and renewable fluctuation, and changing area composition. | C3-01, C3-02, C3-03 (RL LFC / PFC / emergency); C7-04 (meta-RL fault-tolerant LFC); T-07 (online Koopman secondary control); **NEW** TSTE PBPO (forgetting-aware AGC); **NEW** ECM-X 2026 (frequency control with OPAL-RT); TSA continual learning C2-12, C2-13; C5-08, C5-09 (neural Lyapunov) | **C.** A good fit with the time-scale-separation condition (the learning sits above primary dynamics). Novelty is narrower than A3 G2 suggests, because forgetting-aware AGC exists (NEW). Substantive if the contribution is the multi-rate retention/revision structure plus a stability design rule, not "CL for AGC" as such. | RMS and reduced-order multi-area models are common in LFC papers (my reading, not measured). Batched reduced-order models are fast (A8 §6.2). Moderate HIL expectation [HYPOTHESIS]. |
| **C2** Learning-based autonomous control under uncertainty (topics 1, 2; keyword 5 transfer/meta-learning) | P-L + P-CMS (fast adaptation, slow consolidation); P-MI (knowledge transfer via initialisation); P-DR | Structured, **recurring** non-stationarity (diurnal, seasonal, contingency revisits). Offline-trained-then-frozen controllers (A3 G3). Plasticity loss in always-on learners (C2-07). | C3-01–C3-16, T-02 (online MARL VVC), T-03, C3-04, C7-08, C7-09 (multi-timescale *actions*); C7-01–C7-05 (meta); C7-11–C7-13 (TTA; online topology learning); C2-06, C2-07; C2-15, C2-16 (continual RL scheduling) | **S.** This is the natural home of NL's one testable hypothesis: multi-rate persistent memory vs single-rate online learning on retention and revision. Reasons: (i) grids have recurring regimes, unlike drift-only settings (A3 §2 contradiction note); (ii) existing multi-timescale RL assigns time scales to *actions*, not to *learning* (A3 G7). NL contributes a **structure** (period-separated levels), not a new algorithm. | Must include continual-RL baselines (fine-tuning, EWC, replay, meta-RL) that need in-house code (A7 §3.1). 10 seeds × 6 methods is borderline in the container and feasible on the workstation (A7 E2). |
| **C3** Trustworthy / physics-integrated AI (topics 3, 4) | P-DR in implicit form (provably non-expansive learner); P-L (time-scale separation as a stability design rule); P-AM with a **physics residual as the inner objective** | Labels are unavailable online. The learner itself must not become unstable during faults, when measurement scales jump (RD §4.1). Operators need to know what adapts and how fast. | C5-01–C5-05; C5-07/C5-14 (physics-informed TTT for power-flow surrogates); C5-08, C5-09; C3-02, C3-12, C3-14, C4-13; reviews C3-08, C3-09 | **Mixed.** *S* for learner safety: bounded gates, implicit updates, and a time-scale-separation condition (A5 §6, P1/P3/P5 plausible). *C/H* for physics-residual inner objectives: a hypothesis (A6 §8.1) with precedent only for surrogates (C5-07). *X* for XAI: NL's "white-box" is not a demonstrated interpretability property (A6 §3 C9). | Analysis is CPU-cheap. Theory risk: results may be corollaries of singular-perturbation / two-time-scale SA (RD D4). |
| **C4** Resilience, self-healing, restoration (topic 6; parts of 5, 11) | P-CMS only, as **recall of previously seen rare-event responses** after long gaps | Rare, recurring contingencies (N-1, storms) are overwritten by normal-operation learning | C6-01–C6-10, T-09, T-13; C6-06 (distributionally robust RL: robustness, not adaptation); metrics C6-07, C6-08; L2RPN C8-06–C8-08 | **Mostly X.** Restoration and reconfiguration are discrete sequential decisions solved on QS simulators. NL memory plays no role in the decision. "Resilience" can be claimed only as rare-event recall of *seen* events (RD W12). Robust vs adaptive head-to-head (A3 G9) is interesting but not NL-specific. | Full L2RPN data is on huggingface.co, blocked in the container (A7, A8 I-2). QS only: no dynamic security checks (A7 §2.1). |
| **C5a** Coordinated energy management: storage, EV/V2G, DER (topics 8, 9) | P-L (multi-horizon learning aligned with intra-day / day-ahead / seasonal); P-CMS inside the predictive layer; P-DO for online feedback optimisation (weak) | EV behaviour drift, battery ageing (slow), seasonal patterns | C3-13, C2-11 (CL-for-EMS review), C2-14–C2-17, T-01, T-04, C7-05, C7-14; benchmarks C8-09, C8-10; data C8-11 | **C.** Multi-time-scale *scheduling* is classic hierarchical MPC, so P-L adds little unless it concerns learning rates. The substantive part is the forecasting/predictive layer, which the SI de-emphasises ("Beyond traditional forecasting and optimization applications" [CHECKED: SI page line 141]) and which is crowded (N-01, C1-16, C1-17, T-01; RD R13–R15). | CityLearn is feasible (A7). QS/hourly evidence is accepted for EMS. A TSG fit is plausible [HYPOTHESIS]. |
| **C5b** Hydrogen integration (topic 10) | None identifiable | Electrolyser and storage flexibility | None in A3 | **X.** No open RL benchmark and no electrolyser dynamics (A7 §2.1); weak AI angle. | Self-built environment needed. |
| **C6** Validation, deployment, cyber-physical (topics 5, 11, 14) | P-CMS / chunk-wise updates for bounded per-tick compute; P-AM for a continually updated surrogate (digital-twin-like, RD D5) | Edge compute limits; telemetry cadences; model–plant drift | C5-06, C5-10, C5-12, C5-13, T-11; C8-14, C8-15 | **X for HIL/DT claims**: we have no HIL and no live data stream (A7 R-E1; RD W6). *S only as evaluation content*: worst-case per-tick update cost (not App. C's average; A5 E25), per-stream memory, latency against the control interval. These are metrics, not a theme. | Software timing on stated hardware only; never "real-time validated". |
| Cross-cutting: **P-DO** deep optimisers, **P-SM** self-modification | — | — | NL lineage C1-01–C1-11; critiques C1-20 / R8, R7, R9 | **X for every cluster.** P-DO is orthogonal to the SI (RD D6 note). P-SM makes η_t and α_t data-generated, which is a certification red flag (A6 §8.2; A5 P2; RD §4.1). | — |

### 1.4 Inverse view: where each principle is substantive

| Principle | Substantive in | Superficial in | Non-negotiable condition |
|---|---|---|---|
| P-L levels | C2, C1c, C3 (as a design rule), C1b (only if slower than plant modes) | C4, C6 | Level periods defined in **physical time** and separated from plant modes; RD W1 terminology ("update period", never bare "frequency") |
| P-CMS | C1a, C2, C1c (retention of recurring regimes) | C4 (beyond seen-event recall), C5b, C6 | Must beat a classical multi-rate memory (multi-forgetting-factor RLS/Kalman bank) and single-rate online adaptation at equal update count (RD W2) |
| P-DR | All adaptive parts, as the **update rule** | As a novelty claim anywhere (it is NLMS) | Implicit/proximal form, or normalised inputs with η‖k‖² < 1 (A5 §2.2.6) |
| P-MI | C1a, C1b, C2 (new systems/regimes) | — | Meta-RL and MAML baselines (C7-01, C7-04) |
| P-AM | C1a and C3 (choice of inner objective, e.g. physics residual) | Generic "memory" language | Strong linear-recurrent baselines (C1-08, C1-20) |
| P-DO, P-SM | none | all | — |

### 1.5 Ranking of the mappings [ANALYSIS]

1. **C2 + C1c** (continual adaptation at secondary/supervisory time scales): substantive, compatible with time-scale separation, and moderate on the TSG evidence bar.
2. **C1a** (multi-rate estimator): substantive and clean, but crowded. Best used as a sub-study or a fallback.
3. **C1b** (GFM adaptive inertia/damping): the most SI-central, with the highest novelty and evidence risk (C4-17, R44, HIL norm, RMS fidelity, no GFM cases).
4. **C3**: as *method content* inside 1–3 (learner safety, stability design rule), not as a stand-alone theme.
5. **C5a**: plausible but forecasting-centred and crowded. **C4, C5b, C6**: superficial for NL.

---

## 2. Cross-report consistency check

"Primary evidence" means what I re-checked myself in this task. Where I could not check, I say so.

| # | Topic | Reports | What they say | Primary evidence | Resolution / owner |
|---|---|---|---|---|---|
| 1 | **Number of equation errors in the CR** | A5, A6, ISSUE_TRACKER I-004 | A5: "12 equations or derivations are wrong" within a 30-item catalogue (E1–E29 + E18b). A6: "more than 25 notational, sign or indexing errors", 27 items (E1–E27, including Table 1 and a header typo). I-004 cites "A5: 12 confirmed". | The counts use different units. A5 counts mathematical errors among all errata; A6 counts all errata, including cosmetic ones. The core overlaps: both flag (7)–(8), (10), (15)/(16) sign, (22), (27)–(28), (31), (34), (36), (37)–(38), (39), (55), (57)–(58), (73)/(74)/(77), (76), and q ∈ □. Only A6 flags the missing momentum (App. A vs Eqs. 71/81) and the "no backprop through M" contradiction. Only A5 flags the double kk⊤ shrinkage in (71)/(77) and the undefined Θ, Φ, ℓ in (40)–(41). [CHECKED] (7)–(8) at lines 250–251 of the text give gradient ascent; (73) uses C×⌈t/C⌉ (lines 1826–1830). | The tracker should state: "about 12 substantive mathematical errors (A5) within about 27–30 catalogued errata of all severities (A5 ∪ A6)". For implementation, use the **union** of behaviour-changing items. Owner: A5 + A6 to produce one merged errata table in Phase 3. |
| 2 | **CMS chunk-size definition C^(ℓ)** | A6 vs A5 | A6 (§4g, E8): circular "as printed (C^(ℓ) := max C^(ℓ)/f_ℓ)"; "the arXiv version corrects it to max_i C^(i)/f_ℓ". A5 (§2.2.7, E9): the CR prints max_t C^(t)/f_ℓ (confirmed at 300 dpi); the issue persists in arXiv. | [CHECKED] CR p. 9 rendered at 400 dpi shows **C^(ℓ) := max_t C^(t) / f_ℓ**. The CR already takes the maximum over another index. The arXiv "max_i" only renames t → i. | **A5 is right; A6 misread the CR.** The real issues are the implicit self-inclusion, the reuse of t (a time index), and the units (A5). A6's claim of an arXiv "fix" should be withdrawn. Owner: A6. |
| 3 | **Eqs. 57–58 (Newton–Schulz as GD)** | A6 vs A5 | A6 (§4e): one GD step on ‖OᵀO − I‖² gives (1+2ζ)g − 2ζ ggᵀg, the cubic NS at ζ = 1/4, rated cosmetic (E15). A5 (E18): the true gradient is 4O(OᵀO − I), so (58) is not GD on (57); NS is recovered only at the first step; iterates diverge; rated High (claim). | [CHECKED] Finite differences on a random 4×6 matrix: ∇‖OᵀO − I‖²_F = 4O(OᵀO − I) (max error 5e-10). The 2O(...) form is off by 0.50. | **A5 is right.** A6's (1+2ζ) holds only for ½‖·‖² and contradicts A6's own E15 note ("factor 4 absorbed into ζ"). Low practical impact: we will not use Muon-as-memory. |
| 4 | **Eq. 31 sums C+1 terms** | A6 vs A5 | A6: cosmetic (E9). A5: Medium (boundary tokens counted twice). | [CHECKED] Text lines 497–501: the sum runs t = i − C^(ℓ) … i. | Behaviour changes if implemented literally, so treat it as substantive for our code. |
| 5 | **NL Table 1 summary** | RD vs A6 | RD §1 and §4.2: Titans beats HOPE on 2 of 11 columns at 1.3B (LMB ppl, ARC-e) and on Wiki ppl at 760M; Samba beats HOPE on LMB acc and ARC-e at 760M. | [CHECKED] Text line 543: at 1.3B **Samba also beats HOPE on BoolQ** (62.11 vs 61.46), as A6 §6.3 reports. TTT 760M Avg: recomputed 49.37 vs printed 47.32 (A6 §6.4 confirmed). | RD omits one loss. Minor, but every NL performance statement in our manuscript must be copied from A6 §6.3, not from RD. |
| 6 | **CMS efficiency** | RD vs A5 | RD §4.3: "CMS updates few parameters per step (App. C, cost ∝ 1/f)". A5 E25: the App. C bound is inverted with respect to Def. 2, and "/5" cannot be reconstructed; the worst-case tick, when all levels update at once, is what binds real-time use. | [CHECKED] CR App. C states the O(·) claim (lines 1556–1574) and gives no derivation. | **RD's edge-compute argument must not rest on App. C.** Use A5's worst-case per-tick cost. Owner: RD / A8. |
| 7 | **Stability condition of the NL inner update** | RD vs A5 | RD §4.1 and W7: non-expansive iff \|α − η‖k‖²\| ≤ 1; the guard is to enforce it. A5 §2.2.12: in Eq. 71 with the L2 inner loss, the kk⊤ shrinkage is applied **twice** (eigenvalue α − 2η for unit k; stable only if η ≤ (1+α)/2). Self-generated values add feedback (eigenvalue 1.49 example). The implicit form is unconditionally non-expansive. | Not re-derived by me. A5 verified numerically (scratch `a5/checks.py`). | RD's condition is **necessary, not sufficient**. The guard should be: use the implicit (proximal) form or bound η‖k‖² < 1 for the full update; no self-generated targets. Learner non-expansiveness is also **not** closed-loop stability (A5 P5). Owner: A5 in Phase 3. |
| 8 | **D2 novelty vs C4-17** | RD vs A3 | RD D2: "No work found that adapts these parameters continually at several separated learning rates with a stability-by-construction argument." A3 C4-17: a title-level "partial counter-example", rated must-read (I-006). | [CHECKED] Crossref confirms C4-17 (IEEE TCST, issue 2026-07). Its OpenAlex abstract describes "online neural schedulers that adapt controller parameters to changing operating conditions while preserving stability certificates", "nested Lyapunov stability conditions as explicit gain-ratio inequality constraints", "learned neural schedulers operating at multiple timescales", and "differentiable simulation". | **RD's novelty statement is contradicted at abstract level.** The remaining possible gap is retention/revision across recurring regimes (continual memory), which the abstract does not mention. It is unconfirmed until the full text is read. I-006 should be upgraded from "overlaps" to "covers D2's stability-by-construction hinge". Owner: A4 (full text), R&D Director (re-scope D2). |
| 9 | **"Continual learning for fast frequency control is missing"** | A3 G2 (medium–strong), RD §3.3, A2 §7 | A3: CL for fast frequency/voltage/GFM control is "missing from our results". | [CHECKED] **NEW** doi:10.1109/tste.2024.3488062 (Crossref: IEEE TSTE, issue 2025-04). Abstract (OpenAlex): multi-agent AGC policies "would suffer from catastrophic forgetting"; uses orthogonal weight modification. **NEW** doi:10.1016/j.ecmx.2026.101896 (Crossref title/journal match): domain adaptation for multi-microgrid frequency control "without catastrophic forgetting", with OPAL-RT validation. | **G2 is overstated.** Restate it narrowly: "continual adaptation across *recurring regime sequences* with retention/revision and safety-during-adaptation metrics was not found". A3 to add both works. |
| 10 | **Coverage gaps between A3 and RD** | A3, RD | RD relies on R7 (Titans Revisited), R9 (limited fast-weight use), R13 (NeST-S6), R17, R18, R44 (DRL-vs-Pareto benchmark, Zenodo), R46 (SSRN safe RL VSG), R54 (structured neural-PI). None is in A3's 148 rows [CHECKED: CSV grep]. RD misses C4-17 and N-01. RD marks Tan et al. 2021 IJEPES UNVERIFIED. | [CHECKED] A3 C4-09 verifies Tan et al. (doi:10.1016/j.ijepes.2021.107362; Crossref year 2022). [CHECKED] R44 OpenAlex metadata: SAC/TD3 with three seeds each; averaged SG + VSM microgrid Gymnasium env; fixed-tuning Pareto front; MATLAB small-signal check; paper "submitted to the Journal of Control, Automation and Electrical Systems". R46: no abstract in OpenAlex. | Merge into one literature map before Gate 1. The RD's UNVERIFIED Tan et al. entry is now verified via A3. Owner: A3. |
| 11 | **ANDES-in-the-loop RL feasibility** | A7 vs A8 | A7: `AndesEnv` 6 ms/step at dt = 0.1 s; PPO 62 steps/s; 1M steps ≈ 4.5 CPU-h; "feasible". A8: full-order ANDES at a fixed 10 ms step takes 7–17 s wall per simulated minute; "too slow as the inner environment of on-policy RL that needs ≥10⁶ control steps"; "interactive stepping overhead not measured". | [CHECKED] A7's script (`scratchpad/a7/scripts/smoke_andes_rl.py`) uses `kundur/kundur_gentrip.xlsx`, observes GENROU ω, acts on SynGen `paux`, dt = 0.1 s, tf = 10 s: **no GFM/VSG unit**. | **Not contradictory; the assumptions differ.** 10⁶ steps at 0.1 s is 27.8 h of simulated time; at 10 ms it is 2.8 h. Feasibility hinges on the **control/learning interval**, which is itself a research choice (§1.2). A8's "not measured" is answered by A7's 6 ms/step. A7's timings were taken under contention (load ≈ 4.1), so they are upper bounds. |
| 12 | **E2 compute budget basis** | A7 | E2 assumes IEEE-39 with GFM/VSG units at about 60 steps/s. | The measured basis is Kundur without GFM (item 11). A8's idle numbers show IEEE-39 (8.0 s/min) close to Kundur (7.4 s/min), and IEEE-14 oddly slower (15.7–16.8 s/min), unexplained. | The E2 budget is an **extrapolation**; re-measure with real GFM cases in Phase 1. |
| 13 | **GFM simulation readiness** | A7, A8, RD | A7 lists `REGF1-3` and `REGCV1-2` from docstrings. RD D2 assumes "averaged-model GFM/VSM … in ANDES". | [MEASURED] All bundled ANDES 2.0.0 `.xlsx` cases scanned: **0** contain REGF/REGCV/VSG sheets. A naive insertion of each model into IEEE-14 (replacing generator 5) converged the power flow but **failed TDS initialisation**: the replaced machine's TGOV1 residual stayed at 0.300, so its governor was still connected. I did not debug further. | Nobody has yet run a GFM unit in ANDES. Authoring and validating GFM cases (with a reproduced reference response; RD W5) is a Phase 1 prerequisite for C1b. Owner: A7/A8. |
| 14 | **Seed count** | A7, A8, RD, R44 | A7: ≥10 headline, ≥5 ablation. A8: 5–10. RD D2 and W4: ≥5. R44: 3 seeds. | — | Adopt A7's rule. With fewer seeds we would match R44's weakness. |
| 15 | **Licences** | A7 vs A8 | A8 Open Q4: ANDES GPL / grid2op MPL "[UNVERIFIED from package metadata in this session]". A7: verified from LICENSE files and PyPI. | — | Closed by A7. The repository-licence decision remains a user input (§5). |
| 16 | **Venue baseline used** | RD, A2 (D1), A7, A3 | RD's timeline (W13: "deadline 15 July 2027"), its "Energies readers" remark (D3) and its "SI-central" rationale predate D-004. A2's guest-editor analysis targets Energies. A7 and A3 updated to TSG. | [FACT] D-004 (2026-12-17): the Energies deadline no longer binds; the SI themes are scope only. | RD recommendations must be re-baselined to TSG (§4, items F–H). The GE-alignment argument for GFM (A2 §4.3) no longer counts as a selection criterion. |
| 17 | **TSG HIL norm** | A7, I-009 | I-009: "~18% of a 100-abstract sample of recent TSG grid-forming/inertia papers report HIL/real-time/test-bed evidence". | A7 §2.2: a crude regex on 100 of 279 OpenAlex hits; "test-bed" mentions are not the same as HIL evidence. | Treat as **indicative only**. It also means about 82% did not mention it, so HIL is competitive, not mandatory. |
| 18 | **Adam derivation location** | A5 Open Q3 vs A6 | A5 asks whether the arXiv version derives Adam optimality. A6 §4e answers: yes, arXiv App. B (Eqs. 100–105), with "≈", targeting an objective built to yield Adam. | — | Closed by A6. Irrelevant to the grid work (P-DO rejected). |
| 19 | **Torch pin** | A7 vs A8, I-007 | A7 notes the default 2.15.0+cu132 has sm_120. A8 recommends 2.10.0+cu128 for a lower driver minimum; I-007 adopts it. | — | Not a contradiction. The decision waits on the user's `nvidia-smi` output (§5). |
| 20 | **Free disk** | A7 vs A8 | A7: 59 GB free, "disk is fine". A8: 25 GB free after its tests (24 GB uv cache). | [MEASURED] `df -h /` now shows 35 GB available. | Housekeeping (A8 I-7). Not a research issue. |
| 21 | **"No NL in power-system control"** | A3 §10, RD §2 | Both conclude that no NL/HOPE/CMS work in grid control was found. A3 leaves N-03 (IGI book chapter "Nested Learning for Continual Autonomous Smart City Optimization", incl. energy balancing) unresolved. | Not checked (paywalled). | Consistent, but **N-03 must be resolved** before any positioning sentence. Coverage excludes IEEE Xplore and Google Scholar (A3). |

---

## 3. Scientific positioning

### 3.1 Established facts that bound the contribution

| # | Fact | Source |
|---|---|---|
| F1 | The target venue is IEEE TSG, regular paper. Its JCR quartile has **not** been verified; IEEE page limits and review model are unverified. | D-004; A2_jcr_q1_venues §1.2 and §5 |
| F2 | The Energies SI themes are scope only; there is no deadline. | D-004 |
| F3 | Compute: a 4-vCPU / 15 GB container with no GPU; heavy runs on the user's RTX 5080 (16 GB). Workstation OS, driver and CPU are unknown. | Brief §3; A8 §1, Open Q1; A7 OQ-4 |
| F4 | No HIL or real-time simulator. The open simulators are RMS (ANDES) or quasi-static (pandapower, Grid2Op, OpenDSS, CityLearn). | A7 §1, R-E1, R-E2 |
| F5 | Measured costs: ANDES `AndesEnv` 6 ms/step at 0.1 s on Kundur; full-order ANDES 7–17 s per simulated minute at 10 ms; a batched reduced-order swing model about 4,000 episode-minutes per wall-second; PPO about 60 steps/s on ANDES/CityLearn. | A7 §1.1; A8 §6 |
| F6 | No bundled ANDES case contains a GFM/VSG unit; naive insertion failed initialisation. | §2 item 13 [MEASURED] |
| F7 | NL's CR offers no evidence for continual learning, CMS or self-modification. Its only experiment is LM Table 1, with copied baselines and small margins. | A6 §0, §6 |
| F8 | Closest prior work: C4-17 (multi-time-scale certified neural gain scheduling for GFM); R44 (DRL-vs-Pareto benchmark for adaptive virtual inertia, paper not public); R46 (physics-informed safe RL VSG, metadata only); C5-07 (physics-informed TTT for power-flow surrogates); N-01 (Titans for load forecasting); NEW TSTE PBPO (forgetting-aware AGC). | §2 items 8–10; A3 |
| F9 | Critiques of the TTT/memory mechanism: C1-20 / R8 (TTT with KV binding ≈ linear attention); R7 (Titans gains not robust under chunking); R9 (pretrained models under-use fast weights). | A3; RD §3.1 |

### 3.2 Team analysis: what "credible and significant" means here

**[ANALYSIS] Credible means** that a TSG power-systems reviewer cannot dismiss the work on grounds of:
1. fidelity: claims stay within RMS or QS validity, at time scales where those models are accepted;
2. baselines: tuned fixed gains / Pareto front (R44), offline gain scheduling (the C4-17 class), single-rate online adaptation at equal update count (RD W2), classical multi-rate estimators (RLS/Kalman banks), continual-learning baselines (fine-tuning, EWC, replay), and meta-RL;
3. statistics: ≥10 seeds, IQM with bootstrap CIs, paired per-scenario tests (A7 §5);
4. overclaiming: no HIL, digital-twin, "real-time validated" or "first" claims;
5. stability: the learner cannot destabilise the loop, by construction or under stated conditions.

**[ANALYSIS] Significant means** the work answers a question that neither NL nor the closest power-systems work answers:
- NL never tests retention or forgetting in the CR.
- C4-17 (per its abstract) provides certified multi-time-scale *scheduling*, not memory across *recurring* regimes.
- R44 asks whether DRL beats fixed tuning, not whether multi-rate continual adaptation does.

The question that remains open in all of them: **under realistic, recurring grid non-stationarity, what does period-separated, retentive online adaptation buy over single-rate adaptation and offline scheduling, and at what safety cost during adaptation?** Either answer, if mechanistically explained, is informative.

**[ANALYSIS] What will not be credible or significant at TSG:**
- a HOPE/Titans backbone swapped into a DRL or forecasting pipeline (RD §6; A2 §8.2);
- a GFM paper with an RMS-only, single-case result against untuned baselines;
- an un-certified self-modifying controller;
- a protocol-only paper with no method [HYPOTHESIS: TSG regular-paper norms were not checked];
- any "first application of NL/test-time memory to power systems" claim. It is false for test-time memory in general (N-01, C5-07) and fragile for control (C4-17; N-03 unresolved).

### 3.3 The preliminary contribution shape (not a direction decision, not a title)

**[ANALYSIS] Ingredients that any Gate-1 direction should have:**

1. **A physically placed learner.** Adaptive parameters of an established, certifiable base controller or estimator (droop/VSM gains, AGC/secondary gains, Volt-VAR curves, or estimator weights). The **fastest learning period must be an order of magnitude slower** than the controlled modes (A5 P5). This favours secondary and supervisory placement.
2. **The NL ingredient, stated operationally.** Two to three learning levels with periods defined in physical time and tied to identifiable non-stationarity scales (operating point, diurnal, seasonal), with retention between levels (CMS-like). Per-level updates use implicit/normalised delta-rule steps. Priors are meta-learned offline. **No** self-modification. **No** deep optimisers.
3. **A safety argument at two levels:**
   - the learner is non-expansive (implicit updates, bounded gates);
   - the closed loop stays stable, via time-scale separation (singular perturbation / two-time-scale SA, A5 §5.2) or via a structurally stable controller class (R53/R54, C4-17-style certified sets).

   The argument should be a design rule with a proof sketch for a linearised or matrix-memory case and numerical confirmation, not a claimed general theorem (RD D4 risk).
4. **A falsifiable evaluation.** Regime sequences with revisits (D3 idea) on two test systems. Metrics: current-regime performance, revision latency, recall after a long gap, invariant retention, violations during adaptation, and worst-case update cost. Mandatory ablations: single-rate at equal update count, freeze-at-test (R9), no-retention, no-meta-prior.
5. **Honest scope.** RMS/QS software-in-the-loop; latency is software timing on stated hardware; seen-event recall only.

**Application choice at Gate 1 [ANALYSIS]:** A4's opportunity report should carry at least two applications under this shape:
- **C1b**: GFM inertia/damping adaptation. SI-central, but with the C4-17, HIL and GFM-case risks.
- **C1c or C2**: secondary frequency/AGC or inverter Volt-VAR under topology/PV regime sequences on IEEE 33/123. A lower TSG evidence-bar risk, per A7 §2.2 and §8.

The decision should follow two Phase 1 pilots: the single-rate vs multi-rate kill test (RD §8.1) and the C4-17 full-text comparison.

**Compute positioning [ANALYSIS, from F3, F5]:**
- Learners are small (≪1M parameters each). The GPU is needed only for meta-training and batched differentiable simulation. Simulator CPU time is the bottleneck (RD W11).
- Pilots (A7 E1) fit the container. Headline studies (E2) need the workstation.
- Training on batched reduced-order models requires validation on ANDES full-order (A8 §6.2), with the sim-to-sim gap reported.

### 3.4 Hypotheses to test in Phase 1 (with kill criteria)

| ID | Hypothesis [HYPOTHESIS] | Pilot | Kill / redirect if |
|---|---|---|---|
| H1 | Under a regime sequence with revisits, a 2–3-level period-separated learner has lower revision latency **and** better recall after a long gap than single-rate online adaptation at equal update count and parameter count. | Two-area or IEEE-33 pilot, 3 regimes with a revisit, 5 seeds (A7 E1) | No difference beyond seed noise on both metrics (RD §8.1) |
| H2 | The gain comes from retention, not from any multi-rate filtering: the multi-level learner beats a bank of RLS/Kalman estimators with multiple forgetting factors. | Same pilot plus a classical multi-rate baseline | The classical bank matches it. The contribution then becomes "classical multi-rate adaptation suffices", which is reportable but not NL-inspired. |
| H3 | Offline gain scheduling (the C4-17 class) cannot match continual retention when regimes drift outside the scheduler's training range. | Scheduler trained on regimes 1–2, tested on a drifted 3 and a revisited 1 | The scheduler matches it: no gap left beside C4-17 |
| H4 | The time-scale-separation design rule (learning period ≥ k × slowest controlled mode, with implicit updates) keeps the closed loop stable, and violating it produces measurable degradation. | Sweep of learning period vs plant time constant | No measurable boundary: theory adds nothing (RD D4 no-go) |
| H5 | Online updates are actually used (freeze-at-test degrades performance). | Freeze-at-test ablation (RD W8) | No degradation: adaptation is inert |

### 3.5 Positioning against the closest works

| Work | What it does (level of reading) | Where a contribution could still differ [ANALYSIS] |
|---|---|---|
| C4-17 (TCST 2026) | Certified neural gain scheduling for GFM PI loops at multiple time scales; differentiable simulation (abstract) | Continual retention/revision across recurring regimes; out-of-range drift; safety accounting *during* adaptation. **Must be read in full.** |
| R44 (Zenodo 2026-12-10; paper submitted elsewhere) | DRL (SAC/TD3, 3 seeds) vs fixed-tuning Pareto front for adaptive virtual inertia; averaged SG+VSM microgrid (metadata) | Continual adaptation under regime sequences; ≥10 seeds; the Pareto front used as a baseline, not as the contribution |
| R46 (SSRN 2026) | Physics-informed safe RL for VSG primary frequency control (title/metadata only) | Unknown until read |
| C3-02 / R53, R54 | Stability by construction for any learned weights in a structured class (abstract) | Possibly adopted *as the safety mechanism*; not our novelty |
| NEW TSTE PBPO (2025) | Forgetting-aware multi-agent AGC via orthogonal weight modification (abstract) | Period-separated retention vs OWM-style protection; recurring regimes; a stability design rule |
| T-02, C7-13, T-07 | Online learning for VVC / voltage under topology uncertainty / secondary control (titles, A3) | Single-rate online learning: they are the natural single-rate baselines |
| C5-07 / C5-14 | Physics-informed TTT for power-flow surrogates (abstract via A3) | Closed-loop and dynamic, versus steady-state surrogates |
| N-01; C1-16; C1-17 | Titans / test-time memory for load or generic time-series forecasting | Control rather than forecasting |

---

## 4. Challenges to weak assumptions in the round-1 work

| # | Assumption (where) | Why it is weak (evidence) | What should change |
|---|---|---|---|
| A | **D2 (GFM adaptive inertia/damping) as primary** (RD §5) | (i) C4-17 covers the certified multi-time-scale adaptive-gain hinge (§2 item 8). (ii) It is the TSG theme with the highest HIL expectation (A7 §2.2). (iii) RMS cannot show the current limiting that A3 G6 itself names as the open GFM problem. (iv) No GFM case exists in ANDES yet (§2 item 13). (v) R44 tests exactly whether adaptive-inertia learning pays off. | Demote D2 from "primary" to "one of two candidates" pending the C4-17 full text and pilots H1–H3. Carry a secondary-level candidate (C1c/C2) into Gate 1. |
| B | **"No work adapts these parameters continually at separated rates with stability by construction"** (RD D2) | C4-17's abstract contradicts it. The stability-by-construction mechanism RD calls "the technical hinge" is borrowed from R53/R54. | Novelty must be stated as continual retention/revision under recurring regimes, if C4-17 lacks it. Stability by construction is a means, not the contribution. |
| C | **A "level 0 (event, seconds)" learning level inside D2** (RD §5 D2) | Seconds overlap the 0.1–10 s electromechanical/VSM modes being controlled. RD's own D4 condition and A5 P5 require learning to be much slower than the plant. | Remove event-scale *learning*. Fast event responses belong to the certified base controller, not to an adapting memory. |
| D | **"Enforce \|α − η‖k‖²\| ≤ 1" makes the NL update safe** (RD §4.1, W7) | It ignores the second kk⊤ term from the L2 gradient in Eq. 71 and the feedback through self-generated values (A5 §2.2.12). Learner non-expansiveness also does not imply closed-loop stability. | Use the implicit (proximal) update; forbid self-generated targets; state closed-loop conditions separately (§3.3 item 3). |
| E | **CMS is edge-cheap because "cost ∝ 1/f"** (RD §4.3) | The App. C bound is inverted relative to Def. 2 and unexplained (A5 E25). The worst-case tick is binding. | Report worst-case per-tick FLOPs and latency against the control interval (A7 §4). |
| F | **D3 benchmark, or a review paper, as a safe fallback** (RD D3, §6) | Under TSG, a protocol-only or review submission as a regular paper is unverified and likely weaker [HYPOTHESIS; TSG guidelines unread, A2]. RD's own D3 risk note was written for Energies. | Treat D3 as the evaluation backbone only. If the method fails, decide the fallback venue/article type at that point, with the user. |
| G | **Timeline anchored to 15 July 2027** (RD W13, D4 go/no-go "mid-Phase 1") | D-004 removes the deadline, and TSG review cycles are long and unverified. | Ask the user for a target submission date (§5) and re-plan gates against it. |
| H | **GE / SI-centrality as a selection argument** (A2 §4.3; RD D2 "SI-central") | TSG reviewers are not the Energies guest editor. Topical scope stays, but GE alignment no longer adds acceptance value. | Select by TSG fit, novelty against C4-17/R44, and the feasibility evidence bar. |
| I | **G1 "strong gap": NL-lineage memories not used in closed-loop control** (A3 §9) | The absence of an architecture in a domain is not a scientific gap. Reviewers will ask "why this memory?" (A2 §8.2; RD §4.4). | Lead with the problem gap (recurring-regime retention with safety), not the architecture gap. |
| J | **G2 "CL for fast frequency control missing"** (A3 §9) | NEW TSTE PBPO and NEW ECM-X 2026 (§2 item 9); also C2-12/C2-13 for TSA. | Narrow G2 as in §2 item 9. A3 to extend the CL-in-control searches (OWM, "catastrophic forgetting" AND AGC/LFC/VSG). |
| K | **G6 "weakened by C4-17", a partial counter-example** (A3) | The C4-17 abstract shows multi-time-scale online neural adaptation with certificates, which is more than "partial". | Re-rate G6 to "largely closed for certified multi-time-scale gain adaptation; open only for retention/current limiting". |
| L | **Baseline lists without a classical multi-rate memory** (A7 §3.2; RD W3) | The obvious non-NL alternative to CMS is a bank of RLS/Kalman estimators or EMAs with several forgetting factors. Only A6 §8.1 mentions multi-rate Kalman/RLS. Without it, crediting NL is unjustified. | Add a "multi-forgetting-factor RLS/Kalman bank" and "single-rate online + replay" baselines to the mandatory list (H2). |
| M | **CMS reduces forgetting** (implicit in RD D1–D3; A6 §8.1 "High (concept)") | CR evidence is verbal only [CHECKED: App. C lines 1540–1550]. The "circle back" mechanism relies on offline meta-learned initial states (A5 P6). R9 and C1-20/R8 show fast weights can be inert or equivalent to linear attention. | Treat CMS retention as H1/H5, with a kill criterion. No design should assume it. |
| N | **TSG "expects" HIL for GFM** (A7 §2.2, I-009) | A crude regex on 100 of 279 abstracts; 82% show no such mention. But real-time validation also appears in mid-tier journals (NEW ECM-X uses OPAL-RT). | HIL is a competitive disadvantage, not a disqualifier. Mitigate with a second simulator, parameter-mismatch tests and latency evidence, and ask the user about collaborator access. |
| O | **E2 compute budget for IEEE-39 + GFM** (A7 §6.2) | Extrapolated from Kundur with no GFM (§2 items 11–12). | Re-measure after authoring GFM cases. |
| P | **Train on batched reduced-order models, validate on ANDES** (A8 §6.2) | This is a feasibility observation, but it creates a sim-to-sim gap. Reduced swing models cannot represent converter current limits or voltage dynamics. | If adopted, report reduced-vs-full transfer error explicitly and keep claims to what the full model validates. |
| Q | **DGD/delta rule as a transferable NL contribution** (A6 §8.1; RD §4.1) | Both reports note it is NLMS-type. Any "NL optimiser for grids" claim would be superficial. | Use the implicit delta rule as an implementation choice, credited to the classical literature plus NL's framing (A6 §7.9). |
| R | **"Levels" can be imported as defined** (implicit across reports) | Def. 2 is undefined for event-triggered or irregular data and depends on phase and time unit (A5 §4.3). The word "frequency" collides with electrical frequency (RD W1). | Define levels by update period in seconds, separated from plant modes, in our own notation (Phase 3). |
| S | **≥5 seeds is enough** (RD D2, W4) | A7 cites power-analysis literature for ≥10. R44 uses 3, which is exactly the weakness to avoid. | ≥10 seeds for headline results (A7 §5). |
| T | **TSG satisfies "JCR Q1"** (D-004 risk accepted) | Unverified. The user's stated requirement is JCR Q1. | Confirm before Gate 1. If TSG were not Q1 in the user's chosen category, the scoping above would change little, but the venue decision would reopen. |

---

## 5. Inputs needed from the user before Gate 1 (deduplicated, prioritised)

| Pri. | Question for the user | What it decides | Raised by |
|---|---|---|---|
| **P0** | 1. Please confirm in JCR that **IEEE Transactions on Smart Grid** is Q1 in the category you require, and name the category (any category, or Eng. Electrical & Electronic only?). | Venue lock-in (D-004 risk) | A2 Open Q1/Q3, I-005, D-004 |
| **P0** | 2. Do you or any co-author have **any HIL / real-time platform** (OPAL-RT, RTDS, Typhoon, dSPACE, lab microgrid), even through a collaborator? | Whether the GFM theme (C1b) is competitive at TSG; framing as software-in-the-loop | A2 OQ4, A7 OQ-1, RD OQ3, I-002, I-009 |
| **P0** | 3. What is your **target submission date** now that the Energies deadline (15 July 2027) no longer binds? | Gate schedule; whether a theory component (RD D4) fits | RD W13 (re-baselined here) |
| **P0** | 4. Paper-type preference: (a) method paper, (b) evaluation-protocol-led paper, or (c) method plus a theory/design-rule section? Is a **qualified or negative result** (e.g. "multi-rate retention helps rare-event recall but not steady performance") acceptable as the outcome? | Gate 1 direction choice; kill criteria in §3.4 | RD OQ1, OQ4; A1 |
| **P1** | 5. Workstation details: OS (Linux/WSL2/Windows), `nvidia-smi` output (driver, CUDA version), CPU core count, RAM. | Torch pin (2.10 cu128 vs 2.15 cu132); whether E2/E3 studies are feasible | A7 OQ-4, A8 Open Q1, I-007 |
| **P1** | 6. Can the workstation reach huggingface.co, zenodo.org and osf.io? Or may we ask for these hosts (plus download.pytorch.org) to be allowed in this cloud environment? | L2RPN/MAPDN/frequency data; CPU torch wheels | A7 OQ-3, A8 Open Q2, I-007 |
| **P1** | 7. Can you obtain full texts through your library: C4-17 (IEEE TCST 2026, doi:10.1109/tcst.2026.3692709), R46 (SSRN 2026), N-03 (IGI book chapter), and R44's paper when it appears? Do you have IEEE Xplore access for a full-text novelty search? | Novelty boundary of every candidate direction | A3 Open Q1; RD Q3, W14; I-006 |
| **P1** | 8. Do you have **MATLAB/Simulink (Simscape Electrical) or PSCAD** licences? | An EMT cross-check of a subset of GFM results | A7 OQ-2 |
| **P1** | 9. Which **licence** should the repository use (GPL-compatible if ANDES is linked)? | Code release; dependency choices | A7 OQ-5, A8 Open Q4 |
| **P2** | 10. Do you have any **real PMU/frequency recordings with event labels** beyond the public databases? | Realism checks only | RD OQ2 |
| **P2** | 11. Is open access required (funder mandate) and is there an APC budget for TSG's OA option (2645 USD per OpenAlex, not publisher-verified)? | Cost planning | A2 Open Q3; A2_jcr Open Q4 |
| **P2** | 12. Author list and affiliations. | Conflict-of-interest and reviewer suggestions | A2 Open Q5 |
| **P2** | 13. Do you accept a disclosure of AI-agent assistance in the manuscript, per the IEEE policy (to be verified at source before Phase 6)? | Compliance (I-003 was written for MDPI) | A2 Issue 2, I-003 |
| **P2** | 14. Do you have a preferred application domain or a collaborator dataset that should weigh the Gate-1 choice? | Tie-break between C1b and C1c/C2 | A7 OQ-6 |

Internal questions that do **not** need the user (terminology, R18 vocabulary, CMS variant choice) are omitted. The team resolves them.

---

## 6. Issues identified

| # | Issue | Severity | Suggested owner |
|---|---|---|---|
| 1 | C4-17's abstract covers D2's certified multi-time-scale adaptive-gain hinge; I-006 understates this (§2 item 8). | Major (novelty) | A4, R&D Director |
| 2 | A3 G2 is overstated: forgetting-aware AGC (TSTE) and frequency control with domain adaptation and OPAL-RT (ECM-X) exist (§2 item 9). | Major (novelty) | A3, A4 |
| 3 | No bundled ANDES case has a GFM/VSG unit. Naive insertion failed initialisation. A7's GFM compute budget is extrapolated (§2 items 12–13). | Major (feasibility for C1b) | A7, A8 |
| 4 | A6 misreads the CR C^(ℓ) definition and the arXiv "fix"; A6's Newton–Schulz factor is wrong (§2 items 2–3). | Minor (internal accuracy) | A6 |
| 5 | The RD stability guard for the NL update is insufficient (§2 item 7; §4 D). RD relies on the unsupported App. C cost claim (§2 item 6). | Major (method safety) | R&D Director, A5 |
| 6 | The literature map and the RD scan have disjoint key references (R7, R9, R44, R46, R54 vs C4-17, N-01) (§2 item 10). | Major (positioning) | A3 |
| 7 | The equation-error count in I-004 does not match A6; a merged errata table is needed (§2 item 1). | Minor | A5, A6 |
| 8 | RD's recommendations are partly anchored to Energies (deadline, readership, GE fit) (§2 item 16; §4 F–H). | Major (planning) | R&D Director |
| 9 | Mandatory baselines omit a classical multi-rate memory (multi-forgetting-factor RLS/Kalman) (§4 L). | Major (evaluation validity) | A7, A4 |
| 10 | TSG quartile still unverified; the user requires JCR Q1. | Major (scope) | User |

## Open questions

1. Does C4-17's full text include any continual or retention mechanism across recurring regimes, or only state-dependent gain scheduling? This decides whether C1b keeps a novelty gap.
2. Does N-03 build on Behrouz et al.'s NL? If yes, it is a direct NL-in-energy-control precedent.
3. Which time-scale ranges in §1.2 does R40 (IEEE stability classification, 2021) actually state? RD marks them approximate and nobody has checked.
4. Does TSG accept evaluation-protocol-led or review-type regular submissions? The author guidelines are unread (A2).
5. Can a GFM-augmented ANDES case (IEEE-39 or Kundur) be initialised and reproduce a reference response from the literature? Prerequisite for C1b.

## What I could not do

- **Full texts:** I did not read C4-17, R44's paper (not public), R46 or N-03. C4-17 and the two NEW works were read at **abstract level via OpenAlex**; R46 has no abstract there. Positioning statements about them are therefore provisional.
- **Re-audit:** I did not re-audit A5/A6 in full. I spot-checked Eqs. (7)–(8), (30)–(31) with the C^(ℓ) definition (p. 9 image), (57) (finite-difference gradient), (73)–(74), and Table 1 (TTT average; 1.3B BoolQ).
- **Literature search:** I ran only five OpenAlex gap-check queries ("continual learning voltage control", "catastrophic forgetting frequency control", "continual reinforcement learning virtual inertia", "online learning virtual synchronous generator forgetting", "multi-timescale online adaptation grid-forming"). The last three returned 0 hits. This is not a systematic search. IEEE Xplore and Google Scholar were not searched.
- **ANDES GFM smoke test:** incomplete. After a first insertion failed, I disabled the replaced GENROU and tried to disable its controllers, but my lookup of the linked TGOV1 did not match. Initialisation still failed with a TGOV1 residual of 0.300. I stopped there; this is a Phase 1 engineering task.
- **Venue:** I did not verify IEEE TSG's JCR quartile, page limits or review model (hosts not reachable from this session, per A2).
- **R40/R41:** I did not verify the numeric time-scale ranges.

## Sources consulted (with verification status)

| Source | Use | Status |
|---|---|---|
| `docs/PHASE0_BRIEF.md`, `ISSUE_TRACKER.md`, `DECISION_LOG.md`, `PROJECT_STATE.md`, `APPROVAL_GATES.md` | Rules, decisions, open issues | Read in full |
| Round-1 reports: A2_special_issue_journal, A2_jcr_q1_venues, A6_reference_paper_technical, A5_math_breakdown, A3_literature_map (.md + .csv, 148 rows), A7_experimental_feasibility, A8_software_feasibility, RD_director_scan | All of §1–§5 | Read in full. Their own references carry their own verification statuses. |
| `_inputs/special_issue_page.txt` | SI quotes (lines 141, 143, 151, 158, 174) | CHECKED (primary input) |
| `_inputs/nested_learning_neurips2025.txt` | Eqs. 7–8 (l. 250–251), 27–31 (l. 468–501), 73–74 (l. 1826–1830), App. C (l. 1520–1574), Table 1 (l. 535–544) | CHECKED (primary input) |
| `_inputs/nested_learning_neurips2025.pdf`, p. 9 rendered at 200/400 dpi (scratch `/tmp/claude-0/s/127954732872/scratchpad/a1/`) | C^(ℓ) definition | CHECKED (primary input) |
| A7 script `/tmp/claude-0/s/127954732872/scratchpad/a7/scripts/smoke_andes_rl.py` | Case and settings behind A7's ANDES RL timing | CHECKED (read) |
| ANDES 2.0.0 (A7's venv) bundled cases; my insertion test | GFM readiness | MEASURED (§2 item 13) |
| Numerical check (numpy finite differences) of ∇‖OᵀO − I‖²_F | §2 item 3 | MEASURED |
| C4-17: Alduaij, Chao, Weng, "Adaptive Optimal PI Control for Grid-Forming Inverters With Provable Multitime-Scale Stability via Lyapunov-Constrained Learning", IEEE TCST, doi:10.1109/tcst.2026.3692709 | Novelty boundary | **VERIFIED** (Crossref: title, journal, issue 2026-07). Abstract read via OpenAlex. |
| **NEW** Liu, Xi, Quan, Cheng, "Brain-Inspired Collaborative Automatic Generation Control With Large-Scale Electric Vehicles Integration", IEEE TSTE, doi:10.1109/tste.2024.3488062 | Challenge to A3 G2 | **VERIFIED** (Crossref: title, journal, issue 2025-04). Abstract via OpenAlex. |
| **NEW** Rashid et al., "Domain-guided intelligent distributed control for enhancing frequency resilience in multi-microgrids under limited and noisy data", Energy Convers. Manag. X 2026, doi:10.1016/j.ecmx.2026.101896 | Challenge to A3 G2; OPAL-RT example | **VERIFIED** (Crossref: title and journal match). Abstract via OpenAlex. |
| R44: Zenodo deposit doi:10.5281/zenodo.25073270 | Benchmark design (seeds, model, target journal) | Metadata via OpenAlex (record exists; RD verified doi.org resolution). Paper not public. |
| R46: SSRN doi:10.2139/ssrn.7166776 | Competitor | OpenAlex record exists; **no abstract**; content UNVERIFIED |
| OpenAlex works search API (5 queries listed above) | Gap checks | Executed 2026-12-17; relevance search, not exhaustive |
