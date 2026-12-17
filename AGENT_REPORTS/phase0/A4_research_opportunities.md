# A4 — Preliminary Research Opportunity Report (Phase 0, Deliverable 6)

| Field | Value |
|---|---|
| Agent | AGENT 4 |
| Role | Research Gap and Novelty Scientist |
| Date | 2026-12-16 (brief date); searches and writing done 2026-12-17 |
| Deliverable covered | 6 — Preliminary Research Opportunity Report |
| Status | **COMPLETE**, with limits stated in "What I could not do": the full text of C4-17 could not be read (paywalled, no preprint found); Semantic Scholar searches failed with HTTP 429; IEEE Xplore and Google Scholar were not searched. |
| Inputs read | `docs/PHASE0_BRIEF.md` (complete, incl. venue update D-004); `ISSUE_TRACKER.md` (I-004, I-006, I-009 in particular); `DECISION_LOG.md`; `PROJECT_STATE.md`; all round-1 Phase 0 reports: `A2_special_issue_journal.md` (§2–3, §8), `A2_jcr_q1_venues.md` (§0, §4), `A6_reference_paper_technical.md` (§0, §8), `A5_math_breakdown.md` (§0, §4–6), `A3_literature_map.md` (complete) and `.csv`, `A7_experimental_feasibility.md` (complete), `A8_software_feasibility.md` (§0–6, §9, issues), `RD_director_scan.md` (complete). |
| Target venue | IEEE Transactions on Smart Grid (TSG), regular paper (D-004). Energies SI themes = topical scope only. |

**Labels.** **[F]** established fact, with its source (a verified record or an abstract I read). **[A]** my analysis. **[H]** hypothesis to be tested. Reference IDs: `C…`, `T…`, `N-0x` are A3 map IDs; `R…` are R&D Director IDs; `N4-xx` are references I verified for this report (§10). No paper title is proposed. All opportunities below are **preliminary**; selection belongs to Gate 1.

**Terminology (warning W1 of the R&D scan).** "Level period" or "learning period" means how often a learner's parameters are updated. "Frequency" without qualification means the electrical grid frequency (50/60 Hz) only.

---

## 0. Executive summary

1. **The R&D Director's primary direction (D2, adaptive grid-forming inertia/damping with stability preserved) is much more occupied than the Phase 0 reports assumed.** [F] Besides C4-17 (TCST 2026), the same group has published, in 2025–2026, (a) a stability-guaranteed *adaptive* neural Lyapunov frequency controller that adapts to time-varying inertia and damping (N4-01, OAJPE 2025), (b) a provably stable nominal-plus-residual design for unknown, time-varying inertia and damping on IEEE-39 (N4-02, SmartGridComm 2025), and (c) a "tri-branch" grid-forming controller that **separates nominal regulation, slow parameter adaptation and fast safety compensation** under time-varying virtual inertia, with a Lyapunov guarantee (N4-03, NAPS 2026). In addition, a bank of Neural-PI controllers with online event-triggered switching for variable inertia exists (N4-05, TPWRS 2025), and a **TSG 2026 paper adapts VSG inertia, damping and droop with a fuzzy neural network that "trains itself online", validated with hardware-in-the-loop** (N4-06). [A] "Stability-preserving, multi-time-scale, learning-based adaptation of grid-forming parameters" is therefore **not novel as a concept**. What remains open is narrower (§3, O1).
2. **C4-17 (read at abstract level; full text inaccessible).** [F] It combines offline augmented-Lagrangian synthesis of base PI gains with *online neural schedulers* that adapt gains to operating conditions within certified envelopes. Nested Lyapunov conditions are rewritten as gain-ratio inequalities, and "per-converter dynamic adaptation states" are governed by Lyapunov-passivity constraints, with "learned neural schedulers operating at multiple timescales". [A] Its multi-time-scale notion most likely refers to the nested *control loops* (it cites the nested-Lyapunov framework of N4-07), not to separated *learning* periods. That is an inference, not a fact. Exactly how each opportunity differs from it is given in §4.1.
3. **"Continual learning inside a closed loop with Lyapunov guarantees" exists in general adaptive control** (N4-10 ACC 2023; N4-11 TCST 2026; N4-12). In addition, **linear multi-rate learners are classical**: RLS with multiple forgetting factors (N4-31, CDC 2015; N4-32, Energies 2018). [A] Any NL-inspired multi-rate learner must beat multi-forgetting-factor RLS and a bank of regime-specific controllers (N4-05). Otherwise its contribution is vocabulary.
4. **Seven opportunities are assessed (§3) and one rejected.** After the closest-prior-work checks and the TSG evidence analysis of A7 (TSG grid-forming abstracts report HIL/real-time evidence about nine times as often as TSG RL abstracts: 18/100 vs 2/100), the **preliminary ranking (§6) is:**
   - **Primary for Phase 1 investigation: O5 + O2.** O5 is multi-rate continual adaptation for inverter-based Volt/VAR control in distribution feeders under recurring seasonal and topology regimes, with stability by structure and no exploratory actions. O2, the continual-learning evaluation protocol, is its evaluation backbone.
   - **Backup: O1 in narrowed form** (grid-forming inertia/damping). It sits closer to the SI's grid-forming theme, but its novelty and evidence-bar risk are higher. It can reuse O2's protocol and code. It is conditional on reading C4-17 and N4-03 in full and on the user's answer about HIL access (I-009, OQ-1).
   - **This ranking departs from the R&D Director's recommendation (D2 primary).** The reasons are given in §6.3 so that Gate 1 can decide with both views.
5. **No opportunity is claimed novel because a phrase is absent.** Each novelty statement in §3–4 rests on read abstracts and names the closest works. Searches cover OpenAlex, arXiv and Crossref only (§4.5). An IEEE Xplore / Google Scholar check is still required before any novelty claim goes into a manuscript (I-006).

---

## 1. Method

1. **Consolidation.** I started from the R&D directions D1–D6, A3's gap signals G1–G12, A6 §8, A5 §6, and the constraints in A7/A8. I kept six directions (two re-scoped), added two (O5 from A7's evidence analysis, O7 from A6 §8.1 and G8), and rejected D6.
2. **Closest-prior-work searches** (exact list in §4.5), run 2026-12-17:
   - OpenAlex `/works` with `title_and_abstract.search` or `title.search`, plus IEEE-TSG-only runs (`primary_location.source.issn:1949-3053`): **65 queries**.
   - The arXiv API: **14 `search_query` queries** plus 2 `id_list` look-ups.
   - The Semantic Scholar Graph API: 1 record look-up (succeeded); 3 searches attempted, 2 failed with HTTP 429 after 6 retries each and I stopped the third.
   - The OpenAlex citation and author graph for C4-17: its 29 references, and every 2023–2027 work by its three authors.
3. **Reading.** For each candidate close work I read the abstract (OpenAlex inverted index, Semantic Scholar or arXiv). **No full texts were read** (see "What I could not do").
4. **Verification.** Every new reference was checked against Crossref `/works/<DOI>` or the arXiv `id_list` record (title match by eye; authors, venue and date copied from the record), or against OpenAlex where no DOI exists (§10). Raw responses are in `/tmp/claude-0/s/127954732872/scratchpad/a4/raw/` (outside the repository).
5. **WebSearch** was not used. All discovery came from the scholarly APIs above.

---

## 2. Constraints carried into this report

| Constraint | Source | Consequence for opportunities [A] |
|---|---|---|
| NL equations contain confirmed errors (sign errors, non-causal chunk index, double-counted CMS boundaries) | I-004; A5 §0 | Any learner must be derived from first principles (A5 §5.1 abstraction) and checked numerically. No opportunity may depend on transcribing HOPE/CMS equations. |
| Test-time memory is already used in power-system forecasting and surrogates (N-01, C5-07, N-02); closest learned multi-time-scale grid-forming work is C4-17 | I-006; A3 §10 | "First use of NL/test-time memory in power systems" is false. Novelty can only come from closed-loop control and evaluation, and must be positioned against C4-17 and the works found here (§4). |
| No HIL or real-time platform; TSG grid-forming/inertia abstracts mention HIL/real-time/test-bed in 18 of 100 sampled vs 2 of 100 for TSG RL abstracts | I-009; A7 §2.2 | Opportunities whose natural evidence bar is HIL (grid-forming) are at a disadvantage in TSG. Quasi-static (QS) voltage-control studies are commonly accepted in TSG without HIL (A7 §2.2: IEEE 123-bus in 10/100 TSG RL abstracts). |
| The NL inner update is non-expansive only under norm conditions; deep self-modifying memories are not certifiable | RD §4.1; A5 §6 (P1, P2, P5) | Online learners must be linear or structurally constrained, normalised, with bounded steps, and slower than the plant modes they act on, or confined to a structurally stable class. |
| Compute: 4-CPU container plus a user RTX 5080; ANDES 7–17 s per simulated minute; batched reduced-order swing model ~4,000 episode-minutes per wall-second; OpenDSS 0.06–0.42 ms per QS solve; huggingface.co / Zenodo / OSF blocked in the container | A7 §1, §6; A8 §6 | Control studies at the scale of one or two test systems are CPU-feasible. Full L2RPN/MAPDN data must be fetched on the workstation. |
| No title; candidate directions only as preliminary opportunities | Brief §4 | Respected. |

---

## 3. Candidate opportunities

Each opportunity follows the same template. "Novelty risk" is rated separately for **conceptual / mathematical / methodological / experimental** novelty. Each rating is the risk that this kind of novelty is *already taken or will be judged absent* (Low = good, High = bad). "Incremental-contribution risk" is the risk that reviewers judge the paper a small step over the closest works.

### O1 — Stability-preserving multi-rate continual adaptation of grid-forming inertia, damping and droop (R&D D2, narrowed)

| Item | Content |
|---|---|
| What is already known | [F] Adaptive VSG inertia/damping is crowded. Rule-based: C4-07, C4-08. DRL/ADP: C4-11, C4-12, C4-16, T-06, R47, R49. Safe RL with a stability guarantee: C4-13. Offline-trained adaptive NN damping with ISS: N4-20. Fuzzy neural network trained online with HIL, **in TSG**: N4-06. Single-rate "continual real-time adaptation" of virtual inertia in Simulink: N4-18. **Stability-guaranteed adaptation to time-varying inertia/damping**: N4-01, N4-02, N4-03 (slow adaptation + fast safety branches), N4-05 (switching among certified Neural-PI controllers). **Multi-time-scale certified learned GFM gain scheduling**: C4-17. Structural-stability classes: C3-02, R54. A benchmark asking whether DRL pays off over fixed-gain Pareto tuning: R44 (Zenodo record states the paper was "submitted to the Journal of Control, Automation and Electrical Systems"). |
| Which studies address it | C4-17, N4-01, N4-02, N4-03, N4-05, N4-06 are the closest. C4-13, C4-16, R46 (title only), R44 are second tier. |
| What remains unresolved | [A, from abstracts only] None of the closest works states that it (i) **learns online at several separated learning periods** chosen relative to the plant's modal time constants, (ii) evaluates **retention vs revision across recurring regime sequences** (e.g., inertia returning to a level seen months earlier), (iii) compares multi-rate with single-rate online learning **at a matched update budget**, or (iv) accounts for safety *during* long-horizon adaptation. Caveat: C4-17 and N4-03 may cover (i) partly. "Schedulers operating at multiple timescales" and "slow parameter adaptation / fast safety compensation" are both multi-rate structures. This cannot be settled without the full texts. |
| Why it matters | SI topics 7, 12, 13 (grid-forming, virtual inertia, frequency stability) are central to the SI title. Inertia changes with dispatch and recurs seasonally. A controller that forgets a regime it has already seen wastes performance or safety margin. |
| Why existing approaches have not solved it | [A] Gain schedulers and offline-trained adaptive maps generalise only within their training distribution. Single-rate online learners overwrite old regimes. Regime banks (N4-05) need predefined regimes and a switching rule. None is evaluated on retention or revision. |
| Specific contribution (if pursued) | A certified base law (droop/VSM) plus learned adaptive gains whose online parameters are updated at 2–3 separated learning periods (event / operating point / season). Online updates are projected onto an offline-certified parameter set or a structurally stable class (C3-02, R54, N4-01 ideas), so updates cannot destabilise the loop. The evaluation follows O2. The mandatory comparators are a tuned fixed-gain Pareto front (R44), N4-05-style certified controller banks, single-rate online learning, multi-forgetting-factor RLS, and DRL. |
| Experimental validation with available resources | ANDES 2.0 `REGF2`/`REGCV1` models on Kundur and IEEE-39 for validation (7–8 s wall per simulated minute; A8 §6.1). A batched reduced-order swing/governor model for training (A8 §6.2). Small-signal eigen-analysis for the certified set. At least 10 seeds (A7 §5). RMS fidelity only: no current-limiting or EMT claims (A7 R-E2). |
| Novelty risk | Conceptual **High** (C4-17, N4-03, N4-01). Mathematical **High** (gain-ratio/nested-Lyapunov certificates exist: C4-17, N4-07). Methodological **Medium** (the CL evaluation and matched-budget ablation appear new). Experimental **High** (RMS-only vs HIL in N4-06; a TSG grid-forming audience expects HIL, I-009). |
| Incremental-contribution risk | **High.** Without full-text differentiation from C4-17 and N4-03, a reviewer can read O1 as "C4-17 with a different scheduler". |

### O2 — Continual-learning evaluation protocol for grid control under structured non-stationarity (R&D D3)

| Item | Content |
|---|---|
| What is already known | [F] CL in power concentrates on forecasting, TSA and fault diagnosis: C2-08–C2-13, T-01, N4-23 (ProDER: four CL scenarios on the IEEE 13-node feeder for fault classification), N4-22 (continual learning for multi-system power-flow GNNs). Grid RL benchmarks have no CL protocol: L2RPN (C8-06–C8-08; adaptability track partial), MARL2GRID-TR (N4-25, ICLR 2026), MAPDN (C3-05), CityLearn (C8-09, C8-10), Gym-ANM (C8-04). N4-24 (CGMARL) names power-grid topologies as a motivating example, but its benchmark (GRAFO) is formation control. N4-13 (TPA, KDD 2024) targets daily and seasonal shift in active voltage control, but trains offline on short trajectories. Generic metric concepts: R17 (update schedules), R18 (stratified retention vs revision), GEM BWT/FWT (A7 §4). |
| Which studies address it | Partially: N4-13 (shift across time scales, one task, no forgetting metrics), N4-23 (CL protocol, but classification), C8-07 (adaptability track), N4-24 (CL for MARL, not grid). |
| What remains unresolved | [A] No protocol found for **grid control** that defines regime sequences with **revisits** and measures **revision latency**, **recall after a long gap**, **invariant retention** and **safety violations during adaptation**, while logging update schedules. |
| Why it matters | Without it, claims for adaptive or continual controllers (O1, O5) are not falsifiable. Grid regimes recur (season, maintenance topology), so pure drift-tracking and pure retention are both wrong objectives (A3 C2 contradiction). |
| Why existing approaches have not solved it | [A] Benchmarks are built for i.i.d. scenario draws or for one long horizon. CL benchmarks are built for vision, robotics and games. The grid-specific notion of "knowledge that must never be forgotten" (network physics) vs "knowledge that must be revised" (operating point) has not been formalised. |
| Specific contribution (if pursued) | A protocol specification plus open code: regime generators (inertia decline and recovery; line or switch reconfigurations that recur; PV penetration growth; seasonal load), stratified metrics, and a reporting standard (seeds, IQM and CIs, update logs). Instantiated on two task families (frequency/VSG; Volt/VAR) with baseline results. |
| Experimental validation | Same simulators as O1/O5; CPU-feasible at E1/E2 scale (A7 §6). Full L2RPN chronics need the workstation (I-007). |
| Novelty risk | Conceptual **Medium** (CL protocols exist elsewhere; R18 supplies the metric idea). Mathematical **n/a** (Low weight). Methodological **Low–Medium** (no grid-control CL protocol found). Experimental **Low** (simulation is the natural medium). |
| Incremental-contribution risk | **Medium** as a stand-alone TSG paper. I could not verify whether TSG regularly accepts protocol or benchmark-only papers (guidelines not read). **Low** as the evaluation backbone of O5 or O1. |

### O3 — Closed-loop stability conditions for multi-rate (K-level) learning controllers (R&D D4)

| Item | Content |
|---|---|
| What is already known | [F] Nested multi-time-scale Lyapunov framework with explicit, non-ad-hoc bounds for >2 time scales, applied to grid-forming converters: N4-07 (TAC 2021). Required time-scale separation between optimisation dynamics and the physical plant, with explicit bounds: N4-08 (TAC 2021). A condition that removes the separation requirement: N4-09 (EJC 2025). Singular perturbation: R64. Two- and K-time-scale stochastic approximation: R65, R66, R67. NL as a clocked neural ODE (open loop, finite-horizon convergence, sparse-update lower bounds): R10 (re-checked, arXiv 2612.14959). Lyapunov UUB for continual neural adaptive control: N4-10, N4-11. Gain-ratio inequality constraints from nested Lyapunov conditions inside a learned GFM controller: C4-17. |
| Which studies address it | N4-07, N4-08 and C4-17 are the closest. They treat *control or optimisation* states as the slow and fast layers. R10 treats NL clocks without a plant. |
| What remains unresolved | [A] A statement in which the nested layers are **learner parameters updated on clocks** (periodic, accumulated-gradient, zero-order-hold updates as in the corrected CMS form; A5 §2.2.7, §5.1) interacting with plant modes, giving admissible (period, step size) pairs per level. Whether this is more than a corollary of N4-07/N4-08 plus sampled-data averaging is **open and doubtful**. |
| Why it matters | It would give a design rule ("how fast may each level learn") that NL lacks entirely (A5 §6, P5). |
| Why existing approaches have not solved it | [A] Control theory analyses the controller states. ML theory (R10) analyses learning without a plant. Adaptive-control theory analyses single-rate adaptation. |
| Specific contribution (if pursued) | Sufficient conditions on level periods and step sizes relative to the slowest controlled mode, for linear or structurally constrained learners, verified numerically on SMIB/VSM and Kundur. Most realistic as a *section* of O1 or O5. |
| Experimental validation | Low compute; symbolic and numeric checks; eigenvalue sweeps over (period, step) grids. |
| Novelty risk | Conceptual **Medium**. Mathematical **High** (corollary risk with N4-07, N4-08, R66). Methodological **Medium**. Experimental **Low** relevance. |
| Incremental-contribution risk | **High** as a stand-alone paper; TSG is also an unusual venue for control theory. **Medium** as a design-rule section. |

### O4 — Multi-rate continual estimator of inertia / frequency-response indicators (R&D D1)

| Item | Content |
|---|---|
| What is already known | [F] Inertia estimation is mature: C4-09, C4-10 reviews; on-line inertia estimation for synchronous and non-synchronous devices, N4-33 (TPWRS 2021); inertia-estimation-driven adaptive control, T-05. Drift adaptation in grid forecasting: C2-08–C2-10, R21, R22. Adaptive RNN for non-stationary power dynamics via a hypernetwork driven by external data: N4-26. Nested-memory models for time series: R13, R14, C1-16, N-01. Multi-forgetting-factor RLS for online parameter identification: N4-31, N4-32. A7: no open measured-inertia dataset is reachable. |
| Which studies address it | N4-33, T-05 (online estimation, not CL); N4-26 (adaptive, forecasting); N4-31/32 (multi-rate linear identification). |
| What remains unresolved | [A] Searches for "inertia estimation" combined with continual learning or concept drift returned **0 hits** (§4.5). An estimator evaluated on retention vs revision across recurring dispatch regimes was not found. This is absence-based evidence only. |
| Why it matters | SI topic 7 names "AI-based adaptive virtual inertia estimation" explicitly. The estimate can schedule O1's controller. |
| Why existing approaches have not solved it | [A] Offline-trained estimators drift. Online estimators (RLS/Kalman) track but do not retain old regimes. Ground truth is unavailable in real data. |
| Specific contribution | A small learned estimator with 2–3 multi-rate adapter levels, compared with multi-forgetting-factor RLS, Kalman filtering, TTA methods (R21, R22), zero-shot TSFMs (R25–R27) and N4-33-type estimators, on simulated ground truth with real frequency data for realism checks only. |
| Experimental validation | ANDES/reduced-order models with scheduled inertia; CPU-feasible. Real frequency data (Gorjão/Kruse) sits on hosts blocked in the container (A7 §1.2), so it needs the workstation. |
| Novelty risk | Conceptual **High** (multi-rate identification is classical). Mathematical **Medium**. Methodological **Medium**. Experimental **Medium–High** (simulated labels only). |
| Incremental-contribution risk | **High** for TSG ("model X on data Y"). Better as a sub-study of O1. |

### O5 — Multi-rate continual adaptation for inverter-based Volt/VAR control under recurring seasonal and topology regimes (new; motivated by A7 §2.2 and G2/G3/G4)

| Item | Content |
|---|---|
| What is already known | [F] DRL/MARL Volt/VAR is crowded: C3-04–C3-07, C3-16, T-02, T-03, C7-08, C7-09; meta-RL N4-14 (TSTE 2025) and N4-29 (PESGM 2026, title only). Online MARL that keeps learning in operation (constrained SAC): T-02 (TSG 2021). **Stability by structure** with monotone local policies, valid "both during policy learning and deployment": C3-12/R59 (TCNS 2024). Online robust voltage control under **uncertain topology** with provable finite-time convergence to safe limits (convex body chasing + robust predictive control): C7-13 (TSG 2024). Online disturbance-action controller with stability conditions under linearised power flow: N4-17 (arXiv 2024). Online regulation with decreasing exploration and a physical kernel: N4-16 (OAJPE 2024). **Shift across daily and seasonal time scales** handled by a multi-scale encoder plus temporal prototypes, trained on short trajectories: N4-13 (TPA, KDD 2024). Offline RL from operation logs, arguing that online RL is "impractical because it requires exploratory actions that cannot be executed on real feeders": N4-15 (TSG 2026). |
| Which studies address it | Closest: N4-13 (multi-time-scale shift, offline), C7-13 (online, topology), C3-12 (structure for stability), T-02 (online RL), N4-15 (objection to exploration). |
| What remains unresolved | [A, from abstracts] No work found that (i) adapts **online without exploratory actions** (learning only from passively measured voltage/injection responses) at **several separated learning periods** (intra-day / daily / seasonal or topology configuration), (ii) keeps the closed loop stable for any learned weights (monotone structure, C3-12), and (iii) is evaluated on **retention of recurring configurations and revision after reconfiguration**. Searches combining Volt/VAR or voltage control with continual, lifelong or catastrophic forgetting found nothing relevant (§4.5). |
| Why it matters | Feeders are reconfigured, and seasonal PV/load regimes recur every year. TSG publishes this problem class regularly. SI topics 1, 2 and 13 (self-adaptive operation, adaptive and safe learning, voltage stability control) apply. |
| Why existing approaches have not solved it | [A] Offline-trained policies (N4-13, N4-14, N4-15) cannot follow structural change after deployment. Online RL (T-02) needs exploration (the N4-15 objection) and overwrites. Robust online methods (C7-13, N4-17) are memoryless with respect to past configurations: they re-identify each time. |
| Specific contribution (if pursued) | A local monotone Volt/VAR policy family (stable by construction) whose parameters, or whose sensitivity-model inputs, are updated online at 2–3 learning periods from passive measurements. Slow levels consolidate configuration-specific knowledge so that a recurring topology is recalled, not re-learned. Evaluated with O2's protocol against: a fixed Volt-VAR curve; a tuned fixed monotone policy (C3-12, frozen); single-rate online fine-tuning; replay/EWC; multi-forgetting-factor RLS sensitivity tracking (N4-31); a configuration-indexed bank (lookup); TPA-style offline temporal adaptation (N4-13); C7-13 robust online control; and an OPF oracle. Hypothesis [H5]: at an equal update budget the multi-rate learner reduces revision latency after a reconfiguration and violations on a revisited configuration, without degrading the steady state. |
| Experimental validation | pandapower `case33bw` and OpenDSS IEEE-123 (QS; 0.06–0.42 ms per solve in OpenDSS, about 25 ms in pandapower; A7 §1.1, A8 §4). One year of 15–60-min profiles from OPSD (2015–2020; data terms partly unchecked, A7 R-E4) or synthetic profiles. Switch reconfigurations from the feeder data. Ten seeds; paired tests (A7 §5). MAPDN data needs the workstation. No HIL required for credibility in this problem class (A7 §2.2), but the QS limitation must be stated. |
| Novelty risk | Conceptual **Medium** (multi-time-scale shift is recognised by N4-13; online voltage control with guarantees exists: C7-13, N4-17). Mathematical **Medium** (stability-by-structure is known, C3-12; the new part is showing it is preserved under multi-rate online updates without exploration). Methodological **Low–Medium** (the CL evaluation of Volt/VAR appears new). Experimental **Low–Medium** (standard feeders; seasonal-plus-reconfiguration sequences with revisits are uncommon). |
| Incremental-contribution risk | **Medium.** The main risk [A] is that a configuration-indexed lookup or multi-forgetting-factor RLS matches the multi-rate learner. That would be a legitimate, publishable negative finding only if the evaluation itself (O2) carries the paper. |

### O6 — Continually updated dynamic equivalent feeding a safety filter (R&D D5)

| Item | Content |
|---|---|
| What is already known | [F] Neural dynamic equivalents: R52. Sim-to-real residual learning: R80. Physics-informed TTT of power-flow surrogates: C5-07. Adaptive RNN for non-stationary dynamics: N4-26. Continual learning for steady-state power-flow GNNs: N4-22. Barrier certificates: R56. Physics-embedded neural ODE edge digital twins: C5-13. |
| What remains unresolved | [A] A multi-rate continually updated *dynamic* surrogate whose error bound is propagated into a predictive safety filter. |
| Why it matters | SI topics 3, 4, 5 (physics-informed, safe, digital twin). |
| Why not solved | Surrogate error bounds under drift are not certifiable in general (A5 P4/P6 for nonlinear memories). |
| Specific contribution | Residual-dynamics memory plus a CBF/MPC filter with error inflation. |
| Experimental validation | Possible in ANDES, but two coupled components and GPU training; "digital twin" cannot be claimed without a live data stream (RD W6). |
| Novelty risk | Conceptual Medium; Mathematical High; Methodological Medium; Experimental High. |
| Incremental-contribution risk | Medium, but **scope risk High** (two systems to build and validate). |

### O7 — Physics-consistency residuals as the self-supervised signal for online adaptation of grid controllers and estimators (new; from A6 §8.1 last row and gap G8)

| Item | Content |
|---|---|
| What is already known | [F] Physics-residual test-time training exists for steady-state surrogates (C5-07). Self-supervised policy adaptation during deployment exists in robotics (R77). Online passive learning in voltage control uses physical kernels (N4-16). Searches for physics-residual-driven online adaptation of *controllers* in power returned 0–1 irrelevant hits (§4.5). |
| What remains unresolved | [A] Using network-law residuals (power balance, swing-equation consistency) as the inner objective of the *fast* learning level, so that adaptation needs no labels and no exploration. |
| Why it matters | It answers N4-15's objection to exploration and suits the "physics-informed" SI topic. |
| Why not solved | Identifiability: a residual can be minimised by updates that do not improve control. Persistent-excitation issues (A5 P7). |
| Specific contribution | The adaptation-signal design inside O5 or O1, not a stand-alone paper. |
| Experimental validation | As O5/O1. |
| Novelty risk | Conceptual Medium; Mathematical Medium; Methodological Medium; Experimental Medium. |
| Incremental-contribution risk | High stand-alone; Low as a component. |

### Rejected

| Direction | Reason [A] |
|---|---|
| R&D D6: HOPE-style foundation model for power systems | Agreed with the R&D Director: compute far beyond an RTX 5080 for anything comparable to R1; no open grid-dynamics corpus; HOPE-style time-series models already exist (R14, C1-16); grid FMs generalise poorly (R31); weak SI fit. |
| NL "deep optimisers" to train grid RL agents | Orthogonal to the SI, incremental, and built on optimiser claims A5 found unproven or erroneous (A5 E18/U1). |
| "First NL/test-time memory in power systems" framing | False (I-006; N-01, C5-07, N-02). |

---

## 4. Closest-prior-work deep checks

### 4.1 C4-17 in detail

**Record [F]** (Crossref `/works/10.1109/tcst.2026.3692709`, OpenAlex W7161605594, Semantic Scholar CorpusId 288515018):
- Alduaij, H. (Kuwait Institute for Scientific Research), Chao, C. (Shanghai Jiao Tong University), Weng, Y. (Arizona State University).
- *IEEE Transactions on Control Systems Technology*, vol. 34, pp. 1979–1990, July 2026; online 2026-05-18.
- Not open access. OpenAlex lists one location only. The Semantic Scholar externalIds contain no arXiv ID, and the arXiv author query `au:Alduaij` returned 0 records. **No preprint found.**
- Full text: **not read.** IEEE Xplore returned HTTP 202 with an empty body (bot challenge). A further attempt to query IEEE Xplore metadata endpoints was refused by this session's permission system, and I did not pursue it.

**What the abstract states [F, paraphrased; quotes are verbatim]:**
1. Problem: controllers must adapt to changing grid conditions "while maintaining strict stability across nested control loops". The stated trade-off is static-but-provable PI versus adaptive-but-uncertified learning.
2. Method:
   - "a distributed adaptive control framework for grid-forming inverters that combines neural gain scheduling with provable Lyapunov stability across multiple time scales";
   - nested Lyapunov conditions reformulated "as explicit gain-ratio inequality constraints", embedded in (1) offline augmented-Lagrangian base-gain synthesis and (2) "online neural schedulers that adapt controller parameters to changing operating conditions while preserving stability certificates";
   - "per-converter dynamic adaptation states governed by Lyapunov-passivity constraints";
   - "learned neural schedulers operating at multiple timescales".
3. Evaluation: "a physics-informed, differentiable simulation environment"; "large load steps and setpoint changes"; improved regulation with stability preserved. No HIL is mentioned.

**Its references [F]** (OpenAlex, 29 works) include:
- N4-07 (nested Lyapunov multi-time-scale framework, TAC 2021);
- C3-02 (Cui et al., Lyapunov RL);
- C5-08 (neural Lyapunov control);
- a Lyapunov-based safe-RL paper (NeurIPS 2018, arXiv 1805.07708, title from OpenAlex, not verified);
- PPO;
- N4-01;
- N4-16;
- quantitative stability conditions for grid-forming converters with complex droop (TPEL 2024, title only).

[A] The citation of N4-07 together with "gain-ratio inequality constraints" and "nested control loops" makes it likely that the time scales are those of the inner and outer *control loops* (current, voltage, power). That is an **inference**.

**What is unknown without the full text:**
- (a) whether the scheduler *weights* are updated online (online learning) or trained offline and only evaluated online (gain scheduling);
- (b) what the "dynamic adaptation states" adapt and at what rate;
- (c) whether inertia, damping or droop are among the adapted parameters (the title says PI gains);
- (d) the test systems and baselines;
- (e) whether any regime-sequence, forgetting or recurrence evaluation exists.

**The same group's related work [F, abstracts read]:**

| ID | Work | Overlap with our opportunities |
|---|---|---|
| N4-01 | OAJPE 2025: partially monotonic NN controller; monotone in frequency, non-monotone in inertia/damping inputs, so it adapts to varying parameters while keeping the Lyapunov guarantee | O1: adaptation to time-varying inertia/damping with a stability guarantee (as an input-conditioned map, not online learning, per abstract) |
| N4-02 | SmartGridComm 2025: strongly monotone nominal control plus a sign-controlled residual for "unknown and time-varying inertia and damping"; explicit design margins under saturation; IEEE-39 | O1: stable residual adaptation; strong baseline |
| N4-03 | NAPS 2026: tri-branch neural control separating "nominal regulation, slow parameter adaptation, and fast safety compensation" to restore passivity during inertia transients; IEEE-39 with ten grid-forming inverters | O1 and O3: a two-rate controller structure with a Lyapunov guarantee. **The closest conceptual overlap with "multi-rate adaptation" found.** |
| N4-04 | TPWRS 2026: non-monotone droop regions with Lyapunov stability | O1 background |
| N4-15 | TSG 2026: offline RL Volt/VAR from logs; argues online RL is impractical on real feeders | O5: objection to answer; offline baseline |
| N4-16 | OAJPE 2024: online voltage regulation with decreasing exploration and a physical kernel | O5: online, single-rate, passive-learning precedent |
| N4-26 | PESGM 2025 (Weng co-author): ExARNN, external-data-driven adaptive RNN for non-stationary power dynamics | O4, O6 |

**How each top opportunity differs from C4-17 (and its cluster) [A]:**

| Opportunity | Difference from C4-17 | Residual overlap | What Phase 1 must check in the full text |
|---|---|---|---|
| O5 (primary) | Different problem class: distribution-feeder Volt/VAR in QS, not grid-forming inner/outer-loop dynamics. Different object of multi-rate structure: the *learning* of a voltage-response model or policy at intra-day / daily / seasonal-configuration periods, not nested control loops. Different evaluation: revisits and reconfiguration recall. | Shared principle: online adaptation confined to a certified envelope. C4-17 (and C3-12) supply the template, not the result. | Whether C4-17's schedulers are updated online and how the certificate is kept under online updates, since O5 relies on the same idea. |
| O2 (backbone) | C4-17 proposes a controller, not an evaluation protocol. Per the abstract, its evaluation uses load steps and setpoint changes, not regime sequences. | None at the contribution level. C4-17 and N4-03 are candidate methods to evaluate *with* O2, if code or enough detail is available. | Its test protocol, to cite as an example of single-episode transient evaluation. |
| O1 (backup) | O1 must be distinguished by online learning at separated learning periods (if C4-17 only schedules), retention and revision under recurring regimes, and matched-budget single- vs multi-rate ablations. | **High.** Multi-time-scale + learning + grid-forming + Lyapunov are all in C4-17. "Slow adaptation vs fast safety" is in N4-03. Adaptive inertia/damping with guarantees is in N4-01/N4-02. | Points (a)–(e) above. If C4-17 or N4-03 already learns online at several rates, O1's remaining novelty is the CL evaluation only, and O1 should merge into O2. |
| O3 | O3 would treat *learner parameters* as nested layers; C4-17 treats control loops. | **High** mathematically: the same nested-Lyapunov toolbox (N4-07). | Whether C4-17's proof already includes the adaptation-state dynamics as a layer. |
| O4 | Estimation, not control. | Low. | — |

### 4.2 Deep check — O5 (multi-rate continual Volt/VAR)

| Search (exact) | Source | Hits | Relevant results |
|---|---|---|---|
| `online learning volt-var control topology change` | OpenAlex T&A 2019–2027 | 1 | none relevant (GCN RL, Allerton 2022) |
| `continual learning voltage control distribution network` | OpenAlex | 4 | none relevant |
| `lifelong reinforcement learning voltage control` | OpenAlex | 2 | none relevant |
| `adaptive reinforcement learning voltage control distribution shift seasonal` | OpenAlex | 1 | **N4-13 TPA (KDD 2024)** |
| `meta-reinforcement learning voltage control distribution network` | OpenAlex | 5 | **N4-14** (TSTE 2025), **N4-29** (PESGM 2026), others energy-storage/LLM |
| `stability constrained online learning inverter volt-var` | OpenAlex | 1 | attention MADRL VVC (Mathematics 2026), not online |
| `online reinforcement learning voltage control safe adaptation distribution network` | OpenAlex | 0 | — |
| `concept drift voltage control` | OpenAlex | 97 | none relevant in top 12 (devices, forecasting) |
| `non-stationary volt/var control` | OpenAlex | 2 | two-timescale off-policy VVC (TPWRS 2022, action time scales); TSG 2026 attack-defence VVC |
| TSG-only (ISSN 1949-3053) `online adaptation`, `continual learning`, `lifelong`, `catastrophic forgetting`, `non-stationary`, `meta-learning`, 2022–2027 | OpenAlex | 9 / 3 / 1 / 2 / 9 / 9 | CL in TSG = forecasting (T-01), scheduling (C2-15), intrusion detection; one control paper mentions forgetting: **N4-27** (HVAC residual policy, TSG 2026). No Volt/VAR CL. |
| `abs:"voltage control" AND (abs:continual OR abs:lifelong OR abs:"catastrophic forgetting")` | arXiv | 47 | none relevant (matches "continuous"); surfaced **N4-17** (online disturbance-action voltage controller) |
| `abs:"volt-var" AND (abs:"online learning" OR abs:"online adaptation")` | arXiv | 0 | — |
| `abs:"voltage" AND abs:"distribution" AND abs:"seasonal" AND abs:"reinforcement learning"` | arXiv | 1 | N4-13 preprint (2406.17818) |
| Abstracts read for positioning | OpenAlex / arXiv | — | C7-13, T-02, C3-12, N4-13, N4-14, N4-15, N4-16, N4-17 |

**Verdict [A].** The components exist separately:
- multi-time-scale shift awareness (N4-13, offline);
- online guarantees under topology uncertainty (C7-13);
- stability by structure (C3-12);
- online MARL (T-02);
- passive online learning (N4-16).

I found no work that combines exploration-free, multi-rate online learning, structural stability and retention/revision evaluation over recurring configurations. This is a **combination novelty**, and its value must be shown empirically against the strongest memoryless online method (C7-13 / N4-17), a configuration lookup and multi-forgetting-factor RLS. Search coverage is limited (no IEEE Xplore). The 2026 conference literature (PESGM/ISGT) is only partly indexed in OpenAlex.

### 4.3 Deep check — O2 (continual-learning evaluation protocol for grid control)

| Search (exact) | Source | Hits | Relevant results |
|---|---|---|---|
| `continual reinforcement learning benchmark power grid` | OpenAlex | 2 | **N4-24** CGMARL (grid topologies as motivation; benchmark = formation control) |
| `non-stationary benchmark power system reinforcement learning` | OpenAlex | 20 | none relevant |
| `distribution shift benchmark power system control reinforcement learning` | OpenAlex | 13 | N4-13 TPA; others not grid-control CL |
| `continual learning power system benchmark forgetting` | OpenAlex | 14 | **N4-22** (power-flow GNN with replay/EWC; steady state, not control) |
| `grid2op continual` | OpenAlex | 0 | — |
| `concept drift reinforcement learning power system operating conditions` | OpenAlex | 1 | none |
| `RL2Grid benchmark` | OpenAlex | 0 | — |
| `reinforcement learning benchmark power grid operations realistic` | OpenAlex | 11 | **N4-25** MARL2GRID-TR (ICLR 2026): multi-agent, safety constraints; no CL/regime-revisit protocol in the abstract |
| `benchmark frequency control reinforcement learning environment inverter` | OpenAlex | 5 | none (reviews, FFR studies) |
| `out-of-distribution generalization reinforcement learning power system control evaluation` | OpenAlex | 4 | none |
| `abs:"continual" AND abs:"reinforcement learning" AND (abs:"power grid" OR abs:"power system" OR abs:"smart grid")` | arXiv | 27 | N4-24 only (others match "continuous") |
| `abs:"non-stationary" AND abs:benchmark AND (abs:"power grid" OR abs:"power system")` | arXiv | 3 | none (forecasting, bushfire planning) |
| `abs:"catastrophic forgetting" AND (abs:"power grid" OR abs:"power system" OR abs:"smart grid")` | arXiv | 1 | **N4-23** ProDER (CL scenarios for fault classification on IEEE-13) |

**Verdict [A].** CL scenario design has reached grid *classification* (N4-23) and *steady-state surrogates* (N4-22). CL for multi-agent RL uses grid topologies as motivation (N4-24). TSG RL benchmarks emphasise multi-agent and safety (N4-25). I found **no grid-control CL protocol with regime revisits, revision latency and safety-during-adaptation accounting**. The closest conceptual neighbour, N4-13, frames the problem (shift across time scales) but evaluates final control quality, not forgetting or revision. Absence is search-based, not proof.

### 4.4 Deep check — O1 (grid-forming adaptation; the R&D Director's primary)

| Search (exact) | Source | Hits | Relevant results |
|---|---|---|---|
| C4-17 author graph: all 2023–2027 works of Alduaij / Chao / Weng, keyword-filtered | OpenAlex | 12 / 18 / 117 | **N4-01, N4-02, N4-03, N4-04**, N4-15, N4-16, N4-26 |
| `continual learning virtual inertia` | OpenAlex | 5 | **N4-18** (single-rate continual real-time adaptation, Simulink, 2024) |
| `online learning virtual synchronous generator stability guarantee` | OpenAlex | 1 | none |
| `adaptive virtual inertia time-varying stability neural` | OpenAlex | 9 | **N4-03**, **N4-20** |
| `multi-timescale adaptation grid-forming inverter learning` | OpenAlex | 0 | — |
| `catastrophic forgetting frequency control` | OpenAlex | 32 | **N4-19** (orthogonal weight modification against forgetting in multi-area AGC, TSTE 2025); **N4-28** (fine-tuning "without catastrophic forgetting", with OPAL-RT) |
| `lifelong learning power system control` | OpenAlex | 125 | none in grid control (data-centre cooling, buildings) |
| `continual reinforcement learning frequency control` | OpenAlex | 20 | none relevant |
| `meta-reinforcement learning virtual synchronous generator` / `meta-learning virtual inertia` | OpenAlex | 0 / 6 | none relevant |
| `online adaptation reinforcement learning grid-forming non-stationary` | OpenAlex | 0 | — |
| `model reference adaptive control virtual synchronous generator` | OpenAlex | 75 | classical MRAC/MPC/SMC adaptive VSG (2022–2026): the classical-adaptive baseline family |
| `online learning virtual inertia stability` | OpenAlex | 23 | **N4-21** (online RL for predictive VSM, SSRN 2026, title only); several DRL/fuzzy adaptive-inertia papers |
| `stability guaranteed reinforcement learning frequency control time-varying parameters adaptation` | OpenAlex | 3 | N4-01, N4-02, N4-03 |
| `structured neural PI control stability guarantee` | OpenAlex | 15 | R54 (NeurIPS 2023 per OpenAlex); **N4-05** (online event-triggered switching among Neural-PI controllers under variable inertia) |
| `deep reinforcement learning adaptive virtual inertia Pareto benchmark fixed tuning` | OpenAlex | 1 | R44 Zenodo record |
| TSG-only `adaptive virtual inertia`, `time-varying inertia` | OpenAlex | 5 / 2 | **N4-06** (online-trained fuzzy NN adaptive VSG with HIL, TSG 2026) |
| `lifelong learning adaptive control stability catastrophic forgetting`; `continual learning neural network adaptive control Lyapunov stability` | OpenAlex | 9 / 1 | **N4-10**, **N4-12**; and via a related search **N4-11** |
| `abs:continual AND (abs:"grid-forming" OR abs:"virtual inertia" OR abs:"frequency control" OR abs:"virtual synchronous")` | arXiv | 77 | none relevant (stemming matches "continuous") |
| `abs:"online adaptation" AND (abs:"grid-forming" OR abs:"virtual inertia" OR abs:"virtual synchronous")` | arXiv | 0 | — |
| `abs:"multi-timescale" AND abs:learning AND (abs:inverter OR abs:"frequency control")` | arXiv | 1 | not relevant |
| `au:Alduaij` | arXiv | 0 | no preprints of C4-17 or N4-01–N4-04 |
| Semantic Scholar `multi-timescale continual adaptation virtual inertia damping stability`; `continual learning grid-forming inverter control`; `online adaptation virtual synchronous generator neural network stability guarantee time-varying inertia` | S2 | — | **failed** (first two: HTTP 429 after 6 retries with exponential backoff, 10 s to 320 s; third stopped while retrying) |

**Verdict [A].** O1's conceptual space is substantially covered:
- C4-17: multi-time-scale certified learned scheduling;
- N4-03: two-rate controller structure under time-varying inertia;
- N4-01, N4-02: stable adaptation to time-varying inertia and damping;
- N4-05: a memory of regime controllers with certified switching;
- N4-06: an online-trained adaptive VSG in TSG with HIL;
- N4-10, N4-11: continual adaptive control with Lyapunov guarantees, outside power.

The remaining differentiator is the **continual-learning evaluation** (retention, revision, recurrence, matched-budget multi- vs single-rate) and, *if the full texts confirm that these works do not learn online at separated rates*, the multi-rate learning structure itself. The evidence bar (HIL in N4-06 and N4-28) adds a second, independent risk.

### 4.5 Lighter checks — O3 and O4 (and O6/O7)

| Search (exact) | Source | Hits | Relevant results |
|---|---|---|---|
| `timescale separation autonomous optimization` | OpenAlex | 16 | **N4-08** (TAC 2021) and its corrigendum |
| `online feedback optimization time-scale separation stability plant` | OpenAlex | 3 | **N4-09** (EJC 2025) |
| `singular perturbation stability learning-based controller online adaptation` | OpenAlex | 2 | none |
| `multi-rate adaptive control stability learning rates` | OpenAlex | 532 | none relevant in top 12 |
| `two-timescale adaptive control neural network closed-loop stability` | OpenAlex | 4 | none |
| `stability of online learning in closed loop time-varying learning rate singular perturbation` | OpenAlex | 0 | — |
| `time-scale separation learning rate adaptive control power system stability` | OpenAlex | 2 | none |
| `abs:"nested learning" AND (abs:control OR abs:controller OR abs:stability)` | arXiv | 3 | R10 (re-verified), VisionHOPE, federated bilevel. **No NL work for control.** |
| `abs:"multi-timescale" AND abs:"stochastic approximation" AND abs:"closed-loop"` | arXiv | 0 | — |
| `abs:"continual" AND abs:"adaptive control" AND abs:stability` | arXiv | 42 | none on multi-rate learners in closed loop in the top 25 |
| `abs:"time-scale separation" AND abs:"learning" AND abs:"power system"` | arXiv | 1 | reachability analysis of multi-scale voltage dynamics (not relevant) |
| `online inertia estimation concept drift`; `inertia estimation continual learning` | OpenAlex | 0 / 0 | — |
| `inertia estimation deep learning time-varying adaptive online` | OpenAlex | 1 | not relevant |
| `inertia estimation` (title, 2019–2027) | OpenAlex | 601 | mature field; **N4-33** (on-line inertia estimation, TPWRS 2021) |
| `multiple forgetting factors recursive least squares`; `recursive least squares multiple forgetting` (title, 1990–2027) | OpenAlex | 12 / 15 | **N4-31** (CDC 2015), **N4-32** (Energies 2018): multi-rate linear identification is classical |
| `online learning dynamic equivalent model power system`; `adaptive dynamic equivalent neural online update` | OpenAlex | 42 / 32 | none matching O6 (battery and UAV identification dominate) |
| `self-supervised online adaptation controller power system physics residual`; `physics-informed online adaptation neural controller deployment power` | OpenAlex | 0 / 1 | none relevant (O7) |
| `bank of controllers regime switching memory frequency control learning` | OpenAlex | 0 | (N4-05 found through another query) |
| `test-time adaptation controller power system` | OpenAlex | 150 | none relevant in top 12 |

---

## 5. Scored comparison

**Scale.** 1 (poor) to 5 (excellent). **Risk is scored so that 5 = lowest risk**, so higher is better in every column. Weights (stated so others can re-weight): Significance 0.20, Novelty 0.20, Feasibility 0.15, SI-theme fit 0.10, TSG fit 0.15, Evidence achievable without HIL 0.10, Risk 0.10. Scores are [A]. Each rests on the evidence cited in §3–4 and the rationale table below.

| ID | Opportunity | Significance | Novelty (after checks) | Feasibility | SI-theme fit | TSG fit | Evidence w/o HIL | Risk (5 = low) | Unweighted sum /35 | Weighted /5 |
|---|---|---|---|---|---|---|---|---|---|---|
| **O5** | Multi-rate continual Volt/VAR (exploration-free, structurally stable) | 4 | 3 | 4 | 3 | 5 | 4 | 3 | 26 | **3.75** |
| **O2** | CL evaluation protocol for grid control | 3 | 4 | 4 | 3 | 2 | 5 | 3 | 24 | **3.40** |
| O4 | Multi-rate continual inertia estimator | 3 | 2 | 5 | 4 | 3 | 3 | 3 | 23 | 3.20 |
| O1 | Multi-rate continual grid-forming inertia/damping adaptation | 4 | 2 | 3 | 5 | 4 | 2 | 2 | 22 | 3.15 |
| O7 | Physics-residual signal for online adaptation | 3 | 3 | 4 | 4 | 3 | 3 | 2 | 22 | 3.15 |
| O6 | Continually updated dynamic equivalent + safety filter | 4 | 3 | 2 | 4 | 3 | 2 | 1 | 19 | 2.85 |
| O3 | Closed-loop stability conditions for K-level learners | 4 | 2 | 3 | 3 | 2 | 4 | 1 | 19 | 2.75 |
| (combo) **O5 + O2** | O5 evaluated with the O2 protocol as a co-contribution | 4 | 4 | 4 | 3 | 5 | 4 | 3 | 27 | **3.95** |
| (combo) O1 + O2 | O1 evaluated with the O2 protocol | 4 | 3 | 3 | 5 | 4 | 2 | 2 | 23 | 3.35 |

**Scoring rationale [A]**

| Criterion | How scored | Key evidence |
|---|---|---|
| Significance | Size of the practical problem and of the gap if solved | O1/O5/O6: recurring grid regimes plus safety-critical loops. O2: enabler. O3: design rule. O4: estimation input. |
| Novelty (after checks) | Residual novelty after §4; 2 = core idea already present in a close work | O1 = 2 (C4-17, N4-03, N4-01/02, N4-05, N4-06). O3 = 2 (N4-07, N4-08, R66). O4 = 2 (N4-31/32, N4-33). O5 = 3 (combination novelty; N4-13, C7-13, C3-12 nearby). O2 = 4 (no grid-control CL protocol found; generic CL protocols exist). |
| Feasibility | Tools, compute and team skills within the 4-CPU / RTX 5080 budget (A7 §6, A8 §9) | O5: QS solves of ms or less. O4: CPU-only. O1: ANDES feasible, RL borderline E2 (21–50 h wall in the container). O6: two coupled systems plus GPU. O3: depends on mathematical capacity (go/no-go). |
| SI-theme fit | Match to the 14 SI topics (A2 §2.1) | O1 hits topics 7, 12, 13 and the SI title ("grid-forming"). O5 hits 1, 2, 13 but not grid-forming. O4 hits topic 7 verbatim. O2 hits 4 and 14 indirectly. |
| TSG fit | Problem class and evidence type that TSG publishes (A7 §2.2; A3 TSG entries) | Volt/VAR RL is a TSG staple (C3-04, C3-06, C3-07, C3-16, T-02, T-03, C7-13). Grid-forming papers in TSG often carry HIL (A7; N4-06). Protocol-only and theory-only papers fit TSG less [A]. TSG author guidelines were not read. |
| Evidence achievable without HIL | Whether simulation-only evidence is the accepted norm for the claim | QS Volt/VAR: HIL/real-time/test-bed appears in 2/100 TSG RL abstracts (A7). Grid-forming/inertia: 18/100 (A7). RMS-only grid-forming claims are weak (A7 R-E2). Protocols are simulation-native. |
| Risk | Combined novelty-collision, negative-result and scope risk | O1: high collision risk and a high evidence bar. O3/O6: corollary or scope risk. O5: lookup or RLS may match (negative result) but the protocol carries the paper. |

Sensitivity [A]: if the SI-theme weight is raised to 0.25 (taking the weight from TSG fit), O1 (3.30) and O5 (3.45) move closer, but O5 stays ahead. If the user confirms HIL access (OQ-1), O1's evidence score rises to 4 and its weighted score to 3.35. That is still below O5 + O2, because O1's novelty score is unaffected.

---

## 6. Preliminary ranking and recommendation (PRELIMINARY; decision belongs to Gate 1)

### 6.1 Ranking

1. **O5 + O2** (3.95): primary for Phase 1 investigation.
2. **O1 + O2** (3.35): backup.
3. O2 alone (3.40 stand-alone; ranked below the combos because a TSG paper that is a protocol only is uncertain).
4. O4 (3.20): sub-study of O1, or fallback estimation study.
5. O7 (3.15): component of O5/O1 (adaptation signal), not stand-alone.
6. O6 (2.85): park.
7. O3 (2.75): design-rule *section* inside the chosen direction, with the R&D Director's go/no-go kept. Not a stand-alone paper.

### 6.2 Recommended for Phase 1 investigation

**Primary: O5 with O2 as co-contribution.**

Phase 1 questions:
- **Q5.1 (kill criterion).** On `case33bw` with a 3-season × 2-configuration sequence with revisits, does a 2-level learner beat single-rate online learning on revision latency or revisit violations at an equal update budget? Kill or redirect if the difference is within seed noise (≥5 seeds).
- **Q5.2 (kill criterion).** Does a configuration-indexed lookup, or multi-forgetting-factor RLS, match it? If yes, report that honestly and let the protocol (O2) plus the negative finding carry the paper, or redirect.
- **Q5.3.** Can C3-12's structural stability be shown to hold under the proposed exploration-free online updates?
- **Q5.4.** Read C7-13, N4-13 and N4-17 in full (arXiv versions are accessible for N4-13 and N4-17).

**Backup: O1 narrowed, with O2.** Activate if O5 fails Q5.1, or if Gate 1 weights SI grid-forming fit over TSG evidence norms.

Preconditions:
- Obtain and read C4-17 and N4-03 in full (user library access), and answer points (a)–(e) of §4.1.
- The user answers OQ-1 (HIL access).
- The pilot shows that N4-05-style controller banks and fixed-gain Pareto tuning (R44) do not already match adaptive control.

Because O2's code serves both, switching from O5 to O1 costs one task family, not a restart.

### 6.3 Disagreement with the R&D Director (for Gate 1)

The R&D Director recommends D2 (≈ O1) as primary [RD §5]. **I recommend O5 as primary instead**, for three evidence-based reasons that post-date or extend the R&D scan:
1. The **closest-work density around O1** is much higher than the R&D scan could see (N4-01–N4-06 were not in the R&D or A3 lists).
2. The **evidence bar**: TSG grid-forming papers often show HIL (A7 §2.2; N4-06), and we have none (I-009).
3. **Linear multi-rate learners are classical** (N4-31/32), so the NL-inspired element must prove itself empirically. That is cheaper and more credible to test in QS Volt/VAR, where thousands of regime sequences can be simulated (A7/A8 timings).

Points of agreement: D3 (O2) as the evaluation backbone; D4 (O3) as a go/no-go design-rule section; D5 (O6) parked; D6 rejected.

---

## 7. Issues identified

| # | Issue | Severity | Suggested owner |
|---|---|---|---|
| A4-1 | A cluster of 2025–2026 works by the C4-17 group (N4-01–N4-04) plus N4-05 and N4-06 directly overlaps D2/O1. This was not visible in A3's map or the R&D scan. I-006 understates the overlap. | **High (novelty)** | Orchestrator → update I-006; A3 to add N4-01–N4-06 to the map |
| A4-2 | C4-17 and N4-03 full texts are not accessible from this session (paywall; no preprint found). The decisive comparison points (§4.1 a–e) remain open. | High | User (library access) → A4 in Phase 1 |
| A4-3 | Linear multi-rate learning equals multi-forgetting-factor RLS (N4-31, N4-32). Any NL-inspired learner must include this baseline, or the contribution reduces to vocabulary. | High (methodology) | A5/A7 (baseline list) |
| A4-4 | A bank of certified regime controllers with switching (N4-05) is a non-parametric "memory" baseline that could make multi-rate learning unnecessary. It is mandatory for O1 and O5. | Medium–High | A7 |
| A4-5 | N4-15 (TSG 2026) argues that online RL is impractical on real feeders because of exploration. O5 must be exploration-free or it will draw the same objection. | Medium | A1/A5 (method design) |
| A4-6 | Recommendation conflict with the R&D Director (O5 vs D2 as primary). Must be resolved at Gate 1. | Medium (process) | Final Researcher / user |
| A4-7 | Search coverage gaps: no IEEE Xplore, no Google Scholar, Semantic Scholar unusable (429). 2026 PES conference papers are under-indexed in OpenAlex. | Medium | Repeat before Phase 6 (I-006) |

## 8. Open questions

1. Can the user retrieve the full texts of C4-17 (10.1109/tcst.2026.3692709) and N4-03 (10.1109/naps73692.2026.11800014) through a library? They decide whether O1 remains viable.
2. Does Gate 1 weight the SI's grid-forming emphasis (favours O1) over TSG evidence norms without HIL (favours O5)? The SI is now topical scope only (D-004).
3. Is HIL or real-time access available (OQ-1 / I-009)? It changes O1's evidence score from 2 to 4 (§5 sensitivity).
4. Does TSG accept a protocol or benchmark contribution as a main contribution of a regular paper? I could not read the author guidelines. A2 or the user should check.
5. Are one year of OPSD profiles (2015–2020; ENTSO-E terms unchecked, A7 R-E4) acceptable for O5, or should synthetic or feeder-provided profiles be used?

## 9. What I could not do

- **C4-17 full text:** not read. IEEE Xplore returned HTTP 202 with an empty body (bot challenge). A follow-up request to IEEE Xplore metadata endpoints was refused by the session's permission system, and I did not retry it or work around it. No arXiv preprint exists under `au:Alduaij`, and Semantic Scholar lists no arXiv ID. The comparison in §4.1 therefore rests on the abstract, the OpenAlex reference list and the group's other abstracts.
- **N4-03, N4-01, N4-02, N4-06, C7-13, N4-13 full texts:** not read (abstracts only).
- **R46 (SSRN) and N4-21 (SSRN), N4-12, N4-29:** no abstract available in OpenAlex or Crossref, so they are positioned by title only.
- **Semantic Scholar searches:** 3 searches launched; two failed with HTTP 429 after 6 retries each with exponential backoff (10–320 s), and I stopped the third while it was still retrying, so no Semantic Scholar search results are used. The single record look-up for C4-17 succeeded.
- **IEEE Xplore search and Google Scholar:** not used (Xplore bot-protected; Scholar not an allowed host).
- **arXiv:** two rate-limit episodes (HTTP 429, "Rate exceeded"); queries were re-run after waiting. arXiv `abs:continual` also matches "continuous", so hit counts overstate relevance.
- **No experiments or pilots** were run (Phase 0 scope). All [H] statements are untested.
- **TSG author guidelines and acceptance norms** were not read (ieee-pes.org not reachable, per A7). TSG-fit scores rely on OpenAlex abstract evidence.

## 10. Sources consulted (verification status)

**Phase 0 reports and repository files** (read in full or in the sections listed in the header): `docs/PHASE0_BRIEF.md`, `ISSUE_TRACKER.md`, `DECISION_LOG.md`, `PROJECT_STATE.md`, A2 ×2, A3 (md + csv), A5, A6, A7, A8, RD scan.

**References from other reports** (`C…`, `T…`, `N-0x`, `R…`) are cited with the verification status recorded in A3 (all 148 VERIFIED) or in RD §12. I re-checked **C4-17** (Crossref, OpenAlex, Semantic Scholar) and **R10** (arXiv `id_list`, 2612.14959v1). I re-read the **R44** OpenAlex record, which states the paper was "submitted to the Journal of Control, Automation and Electrical Systems".

**New references verified for this report.** V-CR = Crossref `/works/<DOI>` record checked (title, authors, venue, date copied from it). V-arXiv = arXiv `id_list` record checked. V-OA = OpenAlex record only. "Abstract read" = via the OpenAlex inverted index or the arXiv summary.

| ID | Reference | Identifier | Status |
|---|---|---|---|
| N4-01 | H. Alduaij, Y. Weng, "Reinforcement Learning for Stability-Guaranteed Adaptive Optimal Primary Frequency Control of Power Systems Using Partially Monotonic Neural Networks," *IEEE Open Access J. Power Energy*, 2025 | 10.1109/oajpe.2025.3556142 | VERIFIED (V-CR); abstract read |
| N4-02 | H. Alduaij, Y. Weng, "Provable Stability of Reinforcement Learning-Based Frequency Control in Low-Inertia Power Systems," IEEE SmartGridComm 2025 | 10.1109/smartgridcomm65349.2025.11204642 | VERIFIED (V-CR); abstract read |
| N4-03 | H. Alduaij, Y. Weng, "Passivity-Restoring Neural Control of Grid-Forming Inverters Under Time-Varying Virtual Inertia," 58th NAPS, 2026 | 10.1109/naps73692.2026.11800014 | VERIFIED (V-CR); abstract read |
| N4-04 | H. Alduaij, Y. Weng, H. Li, "Beyond Monotonic Droop: Expanding Feasible Control Regions for Optimal Frequency Regulation," *IEEE Trans. Power Syst.*, 2026 (Crossref issue date Jan 2026; online 2025) | 10.1109/tpwrs.2025.3597567 | VERIFIED (V-CR); abstract read |
| N4-05 | J. Feng, W. Cui, J. Cortés, Y. Shi, "Online Event-Triggered Switching for Frequency Control in Power Grids With Variable Inertia," *IEEE Trans. Power Syst.*, 2025 | 10.1109/tpwrs.2024.3523262 | VERIFIED (V-CR); abstract read |
| N4-06 | W. Breesam, R. Alamian, N. Tashakor, B. E. Youcefa, S. M. Goetz, "Frequency Control in Microgrids: A Fuzzy Neural Network-Based Adaptive Virtual Synchronous Generator," *IEEE Trans. Smart Grid*, 2026 | 10.1109/tsg.2025.3650436 | VERIFIED (V-CR); abstract read |
| N4-07 | I. Subotić, D. Groß, M. Colombino, F. Dörfler, "A Lyapunov Framework for Nested Dynamical Systems on Multiple Time Scales With Application to Converter-Based Power Systems," *IEEE Trans. Autom. Control*, 2021 | 10.1109/tac.2020.3047368 | VERIFIED (V-CR); abstract read |
| N4-08 | A. Hauswirth, S. Bolognani, G. Hug, F. Dörfler, "Timescale Separation in Autonomous Optimization," *IEEE Trans. Autom. Control*, 2021 | 10.1109/tac.2020.2989274 | VERIFIED (V-CR); abstract read |
| N4-09 | M. Bianchi, F. Dörfler, "A stability condition for online feedback optimization without timescale separation," *Eur. J. Control*, 2025 | 10.1016/j.ejcon.2025.101308 | VERIFIED (V-CR); abstract read |
| N4-10 | I. Ganie, S. Jagannathan, "Continual Optimal Adaptive Tracking of Uncertain Nonlinear Continuous-time Systems using Multilayer Neural Networks," ACC 2023 | 10.23919/acc55779.2023.10156466 | VERIFIED (V-CR); abstract read |
| N4-11 | M. Geiger, S. Jagannathan, "Online Lifelong Optimal Adaptive Control of Partially Uncertain Strict Feedback Discrete-Time Systems With Application to Quadrotor UAVs," *IEEE Trans. Control Syst. Technol.*, 2026 | 10.1109/tcst.2026.3682792 | VERIFIED (V-CR); abstract read |
| N4-12 | M. Wang, M. Wang, "Lifelong neural learning control for MIMO nonlinear systems in multi-task environment," *Nonlinear Dynamics*, 2026 | 10.1007/s11071-026-12320-2 | VERIFIED (V-CR); no abstract available (title only) |
| N4-13 | F. Xu, S. Liu, Y. Qing, Y. Zhou, Y. Wang, M. Song, "Temporal Prototype-Aware Learning for Active Voltage Control on Power Distribution Networks," KDD 2024; arXiv 2406.17818 | 10.1145/3637528.3671790 | VERIFIED (V-CR, V-arXiv); abstract read |
| N4-14 | L. Ge, J. Li, L. Hou, J. Lai et al., "Autonomous Voltage Regulation for Smart Distribution Network With High-Proportion PVs: A Graph Meta-Reinforcement Learning Approach," *IEEE Trans. Sustain. Energy*, 2025 | 10.1109/tste.2025.3566469 | VERIFIED (V-CR); abstract read |
| N4-15 | J. Yuan, H. Alduaij, Y. Weng, "Making Voltage Sensitivity Learnable from Typical Operation Logs: Reweighted Offline Reinforcement Learning for Volt/VAR Control," *IEEE Trans. Smart Grid*, 2026 | 10.1109/tsg.2026.3737797 | VERIFIED (V-CR); abstract read |
| N4-16 | H. Alduaij, Y. Weng, "Online Voltage Regulation With Minimum Disturbance for Distribution Grid Without System Knowledge," *IEEE Open Access J. Power Energy*, 2024 | 10.1109/oajpe.2024.3412120 | VERIFIED (V-CR); abstract read |
| N4-17 | P. Zhang, B. Zhang, "Online Voltage Regulation of Distribution Systems with Disturbance-Action Controllers," arXiv 2024 | arXiv 2412.00629 | VERIFIED (V-arXiv); abstract read |
| N4-18 | F. Fulda, N. Fulda, M. Bodson, "The Little Network That Could: Adaptive Real-time Frequency Control in a 75+% Renewables Grid," CEEGE 2024 | 10.1109/ceege62093.2024.10744100 | VERIFIED (V-CR); abstract read |
| N4-19 | Z. Liu, L. Xi, Y. Quan, C. Cheng, J. Zhu, "Brain-Inspired Collaborative Automatic Generation Control With Large-Scale Electric Vehicles Integration," *IEEE Trans. Sustain. Energy*, 2025 | 10.1109/tste.2024.3488062 | VERIFIED (V-CR); abstract read |
| N4-20 | L. A. Bediako, A. Hosseinipour, J. Khazaei, "Enhancing resilience of inverter-based resources: Adaptive neural network control for virtual synchronous generator damping under grid impedance uncertainty," *Electr. Power Syst. Res.*, 2025 | 10.1016/j.epsr.2025.111893 | VERIFIED (V-CR); abstract read |
| N4-21 | C. Baraf Cohen, A. Tepljakov, A. Rosin, D. Baimel, "Inverter Telemetry-Driven Predictive Virtual Synchronous Machine Control with Online Reinforcement Learning for Probabilistic Frequency Stability in Zero-Inertia Islanded Microgrids," SSRN, 2026 | 10.2139/ssrn.7286466 | VERIFIED (V-CR, metadata only; preprint; no abstract) |
| N4-22 | C. Ezeakunne, J. E. Tabarez, R. Pokharel, A. Pandey, "PowerModelsGAT-AI: Physics-Informed Graph Attention for Multi-System Power Flow With Continual Learning," *IEEE Access*, 2026 | 10.1109/access.2026.3704935 | VERIFIED (V-CR); abstract read |
| N4-23 | E. Efatinasab et al., "ProDER: A Continual Learning Approach for Fault Classification and Localization in Evolving Smart Grids," arXiv 2025 | arXiv 2511.05420 | VERIFIED (V-arXiv); abstract read |
| N4-24 | T. Marzi, A. Hendawy, J. Peters, C. D'Eramo, A. Cini, C. Alippi, "Continual Graph Multi-Agent Reinforcement Learning," arXiv 2026 | arXiv 2610.10302 | VERIFIED (V-arXiv); abstract read |
| N4-25 | "MARL2GRID-TR: A multi-agent RL benchmark in power grid operations," ICLR 2026 (per OpenAlex; proceedings URL in the OpenAlex record) | OpenAlex W7133591651 (no DOI) | **PARTIALLY VERIFIED** (V-OA only; proceedings page not opened; authors not recorded here) |
| N4-26 | H. Li, M. Guo, Y. Weng, M. Ilić, G. Ruan, "ExARNN: An Environment-Driven Adaptive RNN for Learning Non-Stationary Power Dynamics," IEEE PESGM 2025 | 10.1109/pesgm52009.2025.11225404 | VERIFIED (V-CR); abstract read |
| N4-27 | S. Gao, H. Wen, F. Wang, K. Yang, C. Xiang, "HVAC Control With Optimization-Guided Behavior Cloning and Restricted Residual Policy Learning," *IEEE Trans. Smart Grid*, 2026 | 10.1109/tsg.2026.3665037 | VERIFIED (V-CR); abstract read |
| N4-28 | M. O. Rashid et al., "Domain-guided intelligent distributed control for enhancing frequency resilience in multi-microgrids under limited and noisy data," *Energy Convers. Manag. X*, 2026 | 10.1016/j.ecmx.2026.101896 | VERIFIED (V-CR); abstract read |
| N4-29 | H. An, G. Zhang, J. Li, Y. Mai et al., "Active Distribution Network Voltage Control Strategy Considering the Emergency Faults: A Knowledge Fusion-Enhanced Multi-Agent Meta-Reinforcement Learning Method," IEEE PESGM 2026 | 10.1109/pesgm58988.2026.11693490 | VERIFIED (V-CR); title only |
| N4-30 | (not used; numbering gap kept for stability) | — | — |
| N4-31 | A. Fraccaroli, A. Peruffo, M. Zorzi, "A new recursive least squares method with multiple forgetting schemes," IEEE CDC 2015 | 10.1109/cdc.2015.7402726 | VERIFIED (V-CR); title only |
| N4-32 | B. Xia et al., "Online Parameter Identification of Lithium-Ion Batteries Using a Novel Multiple Forgetting Factor Recursive Least Square Algorithm," *Energies*, 2018 | 10.3390/en11113180 | VERIFIED (V-CR); title only |
| N4-33 | M. Liu, J. Chen, F. Milano, "On-Line Inertia Estimation for Synchronous and Non-Synchronous Devices," *IEEE Trans. Power Syst.*, 2021 | 10.1109/tpwrs.2020.3037265 | VERIFIED (V-CR); title only |
| C4-17 | H. Alduaij, C. Chao, Y. Weng, "Adaptive Optimal PI Control for Grid-Forming Inverters With Provable Multitime-Scale Stability via Lyapunov-Constrained Learning," *IEEE Trans. Control Syst. Technol.*, vol. 34, pp. 1979–1990, 2026 | 10.1109/tcst.2026.3692709 | VERIFIED (V-CR, V-OA, Semantic Scholar record); abstract read; full text NOT read |
| — | Lyapunov-based safe RL (NeurIPS 2018), quantitative stability conditions for GFM with complex droop (TPEL 2024): seen only as titles in C4-17's OpenAlex reference list | arXiv 1805.07708; 10.1109/tpel.2024.3404251 | **UNVERIFIED** (not checked against Crossref/arXiv; not used as evidence) |

**APIs used:** OpenAlex works API (65 searches plus record and author look-ups); arXiv export API (14 searches, 2 `id_list` look-ups); Crossref REST (30 distinct DOIs; some re-tried after HTTP 429); Semantic Scholar Graph API (1 record look-up succeeded; 2 searches failed, 1 stopped). Search logs are in `/tmp/claude-0/s/127954732872/scratchpad/a4/raw/search_log.jsonl` and `arxiv_log.jsonl`; Crossref results are in `crossref_verify.json`.
