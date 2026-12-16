# R&D Director — Independent Research Scan and Formal Recommendations (Phase 0)

| Field | Value |
|---|---|
| Agent | R&D Research Director |
| Role | Cross-cutting, independent research advisor (challenges assumptions; does not approve other agents' work) |
| Date | 2026-12-16 |
| Deliverable(s) covered | P0-T07 "Independent research scan and recommendations" (feeds D4 theme mapping, D6 opportunity report and D7 feasibility; NOT a substitute for them) |
| Status | **COMPLETE**, with the limitations listed in "What I could not do" (Semantic Scholar rate-limited, per-repository GitHub API and zenodo.org not reachable, no full texts behind paywalls read) |
| Inputs read in full | `_inputs/special_issue_page.txt` (complete); `_inputs/nested_learning_neurips2025.txt` (all 1,920 lines: main text, references, checklist, Appendices A–F); PDF page 9 viewed to confirm Eqs. 28–31 |

Conventions. **[F]** = established fact with a source; **[A]** = my analysis; **[H]** = hypothesis to be tested. References are cited as [Rn]; every [Rn] is listed with its verification status in §12. "NL" = Nested Learning [R1]; "CMS" = Continuum Memory System; "level period" = the update period C^(ℓ) of an NL level. No paper title is proposed (Phase 0 rule).

---

## 1. Executive summary

1. **The premise is defensible only in a narrow form.** "Apply Nested Learning / HOPE to power grids" as stated is a buzzword transplant: grids already are designed as explicit multi-time-scale hierarchies [R40, R41, R43], and the core NL mechanisms reduce, in a control setting, to things power engineers know as multi-rate adaptive estimation, two-time-scale stochastic approximation and singular-perturbation design [R64–R66] [A]. The defensible form is: **multi-rate online (continual) adaptation of a learned controller/estimator whose level periods are deliberately separated from the physical modes it acts on, with a stability argument and a fair continual-learning evaluation.** That is what NL's "levels ordered by update frequency" and CMS (Eq. 31) actually contribute that is new to grid control [A].
2. **The reference paper's own evidence is thin for our purposes** [F, from R1]: the camera-ready reports only language-modelling results (Table 1), with small margins (Titans beats HOPE on 2 of 11 columns at 1.3B — LMB ppl, ARC-e — and on Wiki ppl at 760M; Samba beats HOPE on LMB acc and ARC-e at 760M), no error bars shown although the checklist claims multiple runs, no theorems although the checklist answers "Yes" to theory, continual-learning results deferred to the arXiv version, and code not released (checklist Q5 "[No]"). Independent work since mid-2025 questions the "test-time memorisation" interpretation [R8, R9] and the robustness of Titans' gains [R7]. **We must not import NL's claims as established facts.**
3. **No paper applying NL/HOPE/CMS to power-grid control was found** (arXiv search, OpenAlex list of 152 works citing NL [R1], Energies-restricted OpenAlex search; see §2). NL has, however, already been transplanted to time-series classification [R14], traffic forecasting [R13], federated learning [R12], and receives its first convergence theory [R10]. Test-time training already exists for power-flow surrogates [R32]. Novelty must therefore come from the **closed-loop control + stability + continual evaluation** angle, not from "first use of HOPE on energy data".
4. **Recommended Phase 1 investigation (decisions in §5):**

| ID | Candidate direction (Phase 1 investigation only) | Ambition | Decision |
|---|---|---|---|
| D1 | Multi-rate continual estimator for time-varying inertia / frequency-response indicators under drift | Conservative | **Keep as backup** (or sub-study of D2) |
| D2 | Stability-preserving multi-rate continual adaptation of grid-forming virtual inertia & damping | Moderate | **Pursue** (primary) |
| D3 | Continual-learning evaluation protocol / benchmark for grid control under structured non-stationarity | Moderate | **Pursue** (as the evaluation backbone of D2; stand-alone fallback) |
| D4 | Time-scale-separation stability conditions for closed-loop multi-level learning controllers | Ambitious (theory) | **Pursue as a feasibility investigation** (go/no-go by mid-Phase 1) |
| D5 | Continually memorising grid surrogate (dynamic equivalent) feeding a safety filter | Ambitious (systems) | **Keep as backup** |
| D6 | A HOPE-style foundation model for power systems / train HOPE on grid time series | Ambitious (scale) | **Reject** |

5. **Biggest early warnings (§7):** the word "frequency" collides (NL update frequency vs 50/60 Hz electrical frequency); a "single-rate online adaptation" ablation and a "tuned fixed-gain Pareto front" baseline are mandatory (a Dec-2026 benchmark asks precisely whether DRL pays off for adaptive virtual inertia [R44]); no HIL or digital-twin claims are possible with our resources; the NL inner update (Eq. 28/71) is only contractive under input-norm conditions, which a naive port to unnormalised grid measurements will violate.

---

## 2. Method of the scan

| Source | What I did | Outcome |
|---|---|---|
| arXiv API (`export.arxiv.org`) | ~25 fielded queries (e.g. `abs:"nested learning" AND (abs:power OR abs:energy OR abs:grid)`, `all:"continuum memory system"`, `abs:Titans AND abs:"time series"`, `abs:"test-time" AND abs:"power system"`, `abs:"grid-forming" AND abs:learning`, `abs:"catastrophic forgetting" AND abs:inverter`, …); `id_list` look-ups for every arXiv item cited | All arXiv items in §12 checked against the arXiv record (title, authors, date, journal-ref) |
| OpenAlex API | Topic searches (2018–2026) on continual learning in power systems, adaptive/RL virtual inertia, GFM + RL, safe RL with certificates, grid foundation models, TSFMs for load, test-time adaptation for time series, multi-time-scale control, two-time-scale SA; **full list of works citing NL** (`filter=cites:W7196999530`, 152 works); Energies-only searches (`issn:1996-1073`) | Citation map of NL; no grid-control use of NL found |
| Crossref API | DOI look-ups and bibliographic queries for every DOI-bearing reference | Verified (see §12); several 429 rate limits, retried successfully |
| Semantic Scholar API | NL record and citations | NL record retrieved (118 citations, DBLP `conf/nips/BehrouzRZM25`); citation list blocked by HTTP 429 |
| PyPI JSON API / GitHub search API | Availability and licences of implementations and simulators | `titans-pytorch` 0.7.0 (MIT), `nested-learning` 0.2.0 (Apache-2.0, unofficial reproduction), `andes` 2.0.0 (GPL-3.0+), `pandapower` 3.5.6, `grid2op` 1.13.0; several unofficial HOPE repos (≤7 stars) |
| WebSearch | Not used for any claim; all discovery came from the scholarly APIs above | — |

Coverage caveat [A]: OpenAlex/arXiv coverage of very recent and of Chinese-language venues is incomplete; "not found" means "not found by these queries on 2026-12-16", not "does not exist". The A4 Novelty agent must repeat the check in Phase 1.

---

## 3. Emerging literature since mid-2025 (with implications)

### 3.1 Nested Learning, Titans/Atlas/Miras: follow-ups and critiques

| Ref | What it shows [F] | Implication for us [A] |
|---|---|---|
| R1 (NL, NeurIPS 2025; arXiv 2512.24695 posted 2025-12-31) | Levels ordered by update frequency (Def. 2); CMS = chain of MLPs, level ℓ updated every C^(ℓ) steps with accumulated gradient (Eq. 31); HOPE = self-modifying Titans + CMS; LM results only in camera-ready | The transferable object is Eq. 31 + Def. 2 + meta-learned initial states (App. C, E), not HOPE as an LM |
| R2 Titans, R3 Miras ("It's All Connected", ICLR 2026 per OpenAlex), R4 Atlas (ICML 2026 per OpenAlex), R5 TTT layers, R6 test-time regression | Sequence layers = online optimisers of an inner regression objective; family is unified by R6 independently of NL | NL's associative-memory view is not unique; cite R6 to avoid over-crediting NL |
| R7 Di Nepi et al. 2025, *Titans Revisited* | Lightweight reimplementation: Titans "does not always outperform established baselines due to chunking", incl. on time-series forecasting; the neural memory component does help vs attention-only | Chunked (period-C) updates — exactly the CMS mechanism — can hurt; chunk size must be an ablation, not a hyper-parameter we silently tune |
| R8 Liu et al. 2026 (ICML 2026), *TTT with KV binding is secretly linear attention* | A broad class of TTT layers reduces to learned linear attention; phenomena contradict the memorisation interpretation | "Test-time memorisation" is an interpretation, not a mechanism we can claim; describe what is updated and when |
| R9 Kim et al. 2026 (Dec), In-place TTT empirical study | Pretrained models learn to *suppress* reliance on fast-weight updates | Adaptive components may be silently ignored → we must measure whether online updates are actually used (e.g., freeze-at-test ablation) |
| R10 Su & Wu 2026 (Dec 9), *NL as a clocked neural ODE* | First convergence theory for NL-style multi-clock recursions (open-loop): finite-horizon convergence to an augmented NODE, error from discretisation, timing mismatch and update noise; sparse-update lower bounds | Theory on NL exists now (one week old). A closed-loop result with a physical plant (D4) would be complementary, not first-of-kind for NL theory |
| R11 Anbar Jafari et al. 2026 (Frontiers in AI) | Claims dynamic numbers of levels/frequencies with convergence and regret proofs | Low-evidence venue/claims; cite with caution, if at all |
| R12 FedNL 2026; R13 NeST-S6 2026; R14 KairosHope 2026; R15 Hydra 2025 (Behrouz co-author); R19 EEG-Titans 2026 | NL/Titans already transplanted to FL, spatio-temporal forecasting (nested memory lowers MAE 48–65% vs a no-memory ablation under drift stress tests in R13), TS classification, multivariate TS, EEG | "NL for time series" is no longer novel; forecasting-only directions are crowded |
| R16 TTT-E2E 2025 | Long-context LM framed as continual learning at test time with meta-learned initialisation | Supports the framing "meta-learned prior + online adaptation" |
| R17 Control Map 2026 | Same update count, different schedules → 19.7–34.2% accuracy; evaluations must log update histories | Directly informs D3 metrics: report schedules, not just counts |
| R18 Anand et al. 2026, stratified retention | In non-stationary environments, standard forgetting metrics penalise *correct revision*; propose invariant retention vs revision latency | Grid analogue: physics (network laws) must never be forgotten, operating-point knowledge must be revised → ideal metric design for D3 |

Unofficial code exists (PyPI `titans-pytorch`, MIT; `nested-learning`, Apache-2.0) [F]; no official NL code [F, R1 checklist Q5]. My recommendation is to implement the few equations needed (Eq. 31, a delta-rule memory) ourselves rather than depend on an unofficial LM-scale reproduction [A].

### 3.2 Test-time training / adaptation for time series and power systems

- Test-time adaptation for non-stationary forecasting is an established line: TAFAS [R21, AAAI 2025], PROCEED [R22, KDD 2025], TTT for TSF [R23], black-box residual adaptation of TSFMs (ORCA) [R24] [F].
- In power systems specifically: physics-informed TTT of AC power-flow surrogates reduces residuals/constraint violations by 1–2 orders of magnitude [R32]; grid foundation models (GENCO, LUMINA, GridSFM) degrade under topology/load shifts and "behave more like meta-models requiring test-time fine-tuning" [R31]; learned residual models for sim-to-real discrepancy [R80] [F].
- Implication [A]: "test-time learning helps under shift" is already shown for steady-state grid surrogates. The open space is **dynamic, closed-loop** adaptation where the update itself perturbs the physical system.

### 3.3 Continual learning for power systems

- Continual TSA with clustered replay [R38]; continual/federated load forecasting under concept drift (several 2025–2026 papers found via OpenAlex, mostly conference-level); continual adversarial RL for FDIA detection shows catastrophic forgetting [R81] [F].
- Generic CL foundations: EWC [R33], loss of plasticity [R34], continual-RL definitions/reviews [R35, R36], Continual World benchmark [R37] [F].
- **Gap [A]:** I found no continual-learning *benchmark or protocol for grid control* that defines regime sequences (inertia decline, topology changes, renewable share, rare events) with revision-vs-forgetting metrics and safety-during-adaptation accounting. L2RPN/Grid2Op [R76] is a topology-control benchmark, not a CL protocol.

### 3.4 Learning-based grid-forming control and adaptive virtual inertia

- The field is **crowded**: dozens of DRL/MADDPG/TD3/SAC schemes for VSG inertia/damping (e.g., Energies [R47], fault ride-through MARL [R49], virtual impedance MORL [R50]), classical adaptive schemes [R48], RL voltage-forming with a safeguard on a 250 kVA inverter test bench [R45], physics-informed safe RL for VSG primary frequency control [R46] [F].
- **Critical signal [F]:** a code/data deposit (2026-12-10) for a paper titled "Does Deep Reinforcement Learning Pay Off for Adaptive Virtual Inertia? A Pareto-Based Benchmark of Grid-Forming Inverter Tuning in Low-Inertia Microgrids" compares SAC/TD3 (3 seeds) against a fixed-tuning Pareto front with small-signal verification [R44]. The paper itself is "submitted"; its conclusion is not public. [A] Whatever its verdict, reviewers will now expect fixed-tuning Pareto baselines.
- Meta-RL for fast adaptation of emergency control exists [R51] [F].

### 3.5 Foundation models for power systems / TSFMs in energy

- Perspective [R30]; grid FMs for PF/OPF and their generalisation failures [R31]; TSFM load-forecasting benchmarks, including CPU-only consumer hardware with ERCOT data and robustness to COVID/Winter Storm Uri [R28, R29]; Chronos/TimesFM/Moirai [R25–R27] [F].
- Implication [A]: TSFMs are a *baseline* we must beat in any forecasting/estimation sub-study (cheap, CPU-feasible), not a direction to pursue ourselves.

### 3.6 Safe RL with certificates for grid control

- Lyapunov-based optimal primary frequency control [R53]; structured neural-PI control with end-to-end stability guarantees [R54]; Lyapunov-regularised RL [R55]; barrier-certificated RL for transient stability [R56]; AdapSafe/AdapSafe2 [R57, R58]; stability-constrained voltage control [R59]; distributed transient frequency control with guarantees [R60]; two major 2025 reviews [R61, R62]; Lyapunov safe RL for microgrid EMS [R63] [F].
- **Key enabling idea [A]:** the Cui–Zhang line [R53, R54] makes stability hold *by construction*, i.e. for any value of the learned weights within the structured class: per the abstracts, controllers are parameterised as strictly monotone maps (gradients of strictly convex neural networks) and stability follows from equilibrium-independent passivity of the plant [F]. If the online-updated part of a multi-rate learner stays inside such a structurally stable class, then online updates at any level cannot destabilise the loop (only performance changes). This is the cleanest way to make NL-style continual adaptation acceptable in a safety-critical loop, and it is the technical hinge of D2.

### 3.7 Multi-time-scale theory (pre-existing, must be cited)

Singular perturbation methods in control [R64]; two-time-scale stochastic approximation [R65] and its K-scale extension [R66], recent Markovian two-time-scale results [R67]; online optimisation as a feedback controller with stability and tracking [R68]; operator-theoretic time-scale separation (2026, found via OpenAlex, not yet verified in detail) [F]. [A] Any "multi-frequency learning" claim that ignores this literature will be judged naïve by control-literate reviewers.

---

## 4. Challenging the premise

### 4.1 What NL actually contributes, stripped of framing [A, derived from R1]

| NL element | Mechanism | Closest classical counterpart | What is genuinely new for grid control |
|---|---|---|---|
| Def. 2 (levels by update frequency) | Order components by how often their state changes | Time-scale separation, multi-rate control, cascaded loops [R64] | Applying the ordering to *learning* (parameter adaptation), not only to control loops |
| Eq. 31 (CMS) | Level ℓ accumulates gradients over C^(ℓ) steps, then updates (zero-order hold) | Multi-rate adaptive filtering; two-/K-time-scale SA with deterministic clocks [R65, R66] | A *spectrum* of persistent learners whose periods can be matched to the spectrum of grid non-stationarity (events, diurnal, seasonal) |
| App. C (nested / sequential / head-wise CMS; meta-learned initial states) | Initial state of faster level meta-learned at slower level | Meta-learning, adaptive control with learned priors, meta-RL [R51] | Offline-learned prior + online multi-rate refinement in one formalism |
| Eq. 28–29 / Eq. 71 (delta-rule "DGD") | W ← W(αI − η k kᵀ) − η∇L | NLMS / Widrow–Hoff / RLS-type projections | None per se; but it carries a stability condition (below) |
| Self-modifying Titans (Eqs. 66–68) | Memory generates its own keys, values, learning rate η_t and retention α_t | Self-tuning regulators with variable gain | Data-dependent η_t and α_t — a **certification red flag** in a control loop |
| CMS forgetting argument (App. C) | Knowledge erased in fast block persists in slower blocks | Complementary learning systems | Testable [H]: multi-rate memory retains rare-event responses better than single-rate online learning |

Stability remark on Eq. 28/71 [A, my derivation]: the linear part W ← W(αI − η k kᵀ) has eigenvalues α (multiplicity d−1) and α − η‖k‖². It is non-expansive only if |α − η‖k‖²| ≤ 1; for α = η = 1 (Eq. 28) this requires ‖x‖² ≤ 2. NL relies on L2-normalised q, k (App. E.2). Grid measurements (frequency deviation, RoCoF, power) are not normalised and change scale during faults, so a naïve port can make the *learner itself* unstable precisely during disturbances.

### 4.2 Strength of the reference paper's evidence [F, from R1, then A]

- Main-text evidence = Table 1 (LM/common-sense reasoning, 760M/30B and 1.3B/100B tokens, TPUv5). HOPE has the best average at both scales; Titans is better on Wiki ppl at 760M (20.04 vs 20.53) and on LMB ppl (11.41 vs 11.63) and ARC-e (72.43 vs 72.30) at 1.3B; TTT is absent from the 1.3B block although App. F lists more baselines (RWKV-7, Comba, Miras, DLA) than Table 1 shows. No error bars or seeds reported in the table.
- Checklist claims theory with proofs ("Yes") but the camera-ready contains no theorem; "Adam is the optimal associative memory for L2 regression on gradients" is asserted (Sec. 2.3, App. D.2) without proof in this version.
- Continual-learning and long-context results are referred to the appendix/arXiv but are not in the supplied camera-ready (App. F covers LM setup only).
- [A] Therefore NL is an *inspiring formalism with modest, domain-specific evidence*. Our paper must generate its own evidence for any continual-learning benefit.

### 4.3 Grid properties: where multi-rate nested learning fits, and where it is risky

| Grid property | Evidence | Fit with NL/CMS | Risk / mismatch |
|---|---|---|---|
| Multi-time-scale dynamics (EMT µs–ms; electromechanical ~0.1–10 s; frequency/secondary control s–min; dispatch min–h) | Stability classification [R40, R41]; low-inertia control review [R43]; low-inertia challenges [R42] (approximate ranges — A5/A7 should confirm against R40) | **Good** [A]: a natural spectrum to match level periods to | Already the organising principle of grid control → "multi-time-scale" alone is not novel; learning updates overlapping a physical mode's time scale can destabilise the loop |
| Non-stationarity from renewables (diurnal/seasonal), inertia decline, topology changes (discrete events), aging (slow) | [R42, R43]; FM generalisation failures under topology/load shift [R31]; drift in load forecasting (§3.3) | **Good** [A]: structured, multi-scale drift is the CMS use case | Discrete topology switches are not "slow drift"; a periodic clock reacts with delay up to C^(ℓ) (revision latency) |
| Rare extreme events (N-k, storms) | Winter Storm Uri used as a robustness case in [R29] | **Plausible** [H]: slow levels might retain rare-event responses that single-rate online learners overwrite | No learner can memorise an event it never saw; risk of overclaiming "resilience to unseen extremes" |
| Hard safety constraints, stability certification | Safe-RL reviews [R61, R62]; certificates [R53–R60] | **Poor by default** [A]: NL has no constraint handling; self-generated η_t, α_t are uncertifiable | Must wrap adaptation in a structurally stable class or a safety filter (D2/D5) |
| Edge compute (inverter controllers) | — (engineering judgement) | **Mixed** [A]: CMS updates few parameters per step (App. C, cost ∝ 1/f) | Per-step backprop through deep memory at inner-loop rates (kHz) is not credible; adaptation is credible at outer/secondary rates (≈0.1–10 Hz) — [H], to be quantified by A8 |
| Interpretability demanded by operators | SI topic list ("explainable, trustworthy") | **Partial** [A]: levels have physical meaning if periods are tied to physical scales | MLP chains are opaque; self-modification is hard to explain |
| Data scarcity / simulation-only | §7 | **Poor for HOPE-scale models**; fine for small per-level adapters | HOPE's results were at 0.76–1.3B parameters; benefits may not exist at control-model scale |

### 4.4 Verdict [A]

"Apply NL to grids" is **a buzzword transplant if** the contribution is a HOPE/Titans backbone swapped into a forecasting or DRL pipeline. It is **scientifically meaningful if** the project (i) treats NL levels as *learning time scales that must be separated from plant time scales*, (ii) constrains online updates so that the closed loop remains stable for any learned weights (or provably under period/learning-rate conditions), and (iii) tests the one substantive NL hypothesis — that multi-rate persistent memory beats single-rate online adaptation in retention/revision trade-offs — under fair, grid-specific non-stationarity. Everything in §5 is built around these three conditions.

---

## 5. Candidate research directions — formal recommendations

All directions are for **Phase 1 investigation only**. Compute assumptions: dev in the 4-CPU / 15 GB container, heavy runs on the user's RTX 5080 (16 GB); **no physical HIL lab**.

### D1 — Multi-rate continual estimator for time-varying inertia / frequency-response indicators (conservative)

| Item | Content |
|---|---|
| Identified issue / opportunity | Inertia and frequency-response capability vary with dispatch (diurnal/seasonal) and events; ML inertia estimators are trained offline and drift. SI explicitly lists "AI-based adaptive virtual inertia estimation". |
| Supporting evidence | Inertia estimation reviews and ML estimators (OpenAlex-found reviews, e.g. Tan et al. 2021 IJEPES, Diggikar 2025 Energy Informatics — UNVERIFIED in detail, see §12); drift in grid forecasting/estimation [R21, R22, R38]; nested memory reduced MAE under drift stress in traffic forecasting [R13]; open frequency data [R74, R75]; OPSD [R73]. |
| Proposed direction | A small backbone with CMS-style adapters at 2–3 periods (event / hourly / seasonal) estimating inertia (or RoCoF/nadir predictors) from PMU-like signals; compare with single-rate online fine-tuning, replay/EWC, TTA methods [R21, R22, R24] and zero-shot TSFMs [R25–R27]. |
| Expected scientific benefit | Clean, quantifiable test of the NL retention/revision hypothesis on a grid quantity with physical ground truth (in simulation). |
| Implementation requirements | Simulated ground truth (ANDES [R69] or custom swing-equation multi-machine model with time-varying inertia); real frequency data only for realism checks (no inertia labels). CPU-feasible; GPU optional. |
| Risks and limitations | Crowded (forecasting/estimation + TTA + TSFMs); ground-truth inertia only in simulation; easily becomes "model X on dataset Y". Already-done risk: medium-high. |
| **Decision** | **Keep as backup**, or run as a *sub-study inside D2* (the estimator's output can schedule the controller). |

### D2 — Stability-preserving multi-rate continual adaptation of grid-forming virtual inertia & damping (moderate) — PRIMARY

| Item | Content |
|---|---|
| Identified issue / opportunity | Adaptive VSG/GFM inertia–damping is SI-central but saturated with single-rate DRL tuners that are (a) trained for a fixed scenario distribution, (b) uncertified, (c) seldom compared with tuned fixed gains. No work found that adapts these parameters continually at several *separated* learning rates with a stability-by-construction argument. |
| Supporting evidence | Crowded DRL-VSG field [R45–R50]; benchmark challenging DRL for adaptive inertia [R44]; meta-RL fast adaptation [R51]; stability-by-construction neural controllers [R53, R54]; Lyapunov/barrier safe RL [R55–R60]; low-inertia context [R42, R43]; NL Eq. 31 and App. C [R1]. |
| Proposed direction | Controller = certified base law (droop/VSM) + learned adaptive gains. Gains produced by a multi-level learner: level 0 (event, seconds) — bounded fast correction; level 1 (operating point, minutes–hours) — CMS-style accumulated update; level 2 (seasonal/structural) — slow consolidation; initial states meta-learned offline (App. C/E idea). Online updates are projected onto a parameter set certified stable (small-signal region computed offline, or a structurally stable neural class à la [R54]). Evaluate on regime sequences from D3. |
| Expected scientific benefit | Tests whether multi-rate continual adaptation gives a *measurable resilience gain under distribution shift* (frequency nadir/RoCoF/settling, constraint violations during adaptation) over fixed-gain Pareto tuning, single-rate online adaptation, DRL and meta-RL — with stability preserved throughout. Directly matches SI topics (adaptive virtual inertia, safe learning, GFM). |
| Implementation requirements | Averaged-model GFM/VSM + SG microgrid and a multi-machine system (e.g., Kundur two-area / IEEE 39-bus) in ANDES [R69] or a vectorised PyTorch/JAX swing-equation model for training speed, with ANDES or OMG [R71] cross-checks; small-signal tools (eigenvalues) for certification; ≥5 seeds; CPU for simulation, GPU for meta-training (small models, ≪16 GB). |
| Risks and limitations | (i) Incremental-looking unless the multi-rate + certification + CL evaluation are all present; (ii) [R44]'s finding may be that fixed tuning is enough — our result could be negative (acceptable if reported honestly); (iii) averaged models cannot speak to inner-loop/EMT phenomena; (iv) certification region may be conservative, limiting gains; (v) a close competitor exists in safe-RL VSG primary control [R46] — A4 must read it in full. |
| **Decision** | **Pursue for Phase 1 investigation** (primary). Phase 1 must answer: Q1 is single-rate online adaptation already sufficient? (pilot ablation); Q2 does the certified parameter set leave room for gains? (pilot eigen-analysis); Q3 can [R46]/[R44] be obtained and read in full? |

### D3 — Continual-learning evaluation protocol / benchmark for grid control under structured non-stationarity (moderate)

| Item | Content |
|---|---|
| Identified issue / opportunity | Grid-control learning papers evaluate on i.i.d. scenario draws; CL papers evaluate on stationary targets. No grid-control CL protocol was found that separates *forgetting* from *correct revision* and counts *safety violations during adaptation*. |
| Supporting evidence | CL definitions/benchmarks [R35–R37]; plasticity loss [R34]; stratified retention (invariants vs revisable knowledge) [R18]; update-schedule-aware evaluation [R17]; grid FM shift failures [R31]; L2RPN is not a CL protocol [R76]; continual TSA/FDIA studies show forgetting [R38, R81]. |
| Proposed direction | Define regime sequences (inertia decline as SG units retire; line outages/topology changes; renewable share and load-composition shifts; rare-event re-occurrence after long gaps) on 2–3 open test systems; metrics: performance on current regime, *invariant retention* (physics-consistent behaviour never degraded), *revision latency* after a regime change, *recall after long gap* for rare events, *safety violations during adaptation*, compute per update; log update schedules per [R17]. |
| Expected scientific benefit | A reusable, citable instrument; makes D2's claims falsifiable; stand-alone value even if D2's method gives a null result. |
| Implementation requirements | Same simulators as D2; scenario generator + open code; moderate CPU time. |
| Risks and limitations | Benchmark papers need breadth (several tasks/baselines) to be credible; risk of scope creep; Energies readers may value a method more than a protocol. |
| **Decision** | **Pursue** as the evaluation backbone of D2; keep as stand-alone fallback contribution if D2's method is negative. |

### D4 — Time-scale-separation stability conditions for closed-loop multi-level learning controllers (ambitious, theory)

| Item | Content |
|---|---|
| Identified issue / opportunity | NL gives no stability statement; R10 proves open-loop convergence of NL clocks to a NODE; adaptive-control theory gives closed-loop results for single-rate adaptation. A closed-loop statement for K learning levels interacting with a plant with known modal time constants is missing (as far as found). |
| Supporting evidence | Singular perturbation [R64]; two-/K-time-scale SA [R65–R67]; feedback optimisation stability [R68]; NL clock theory [R10]; Lyapunov frequency-control certificates [R53]. |
| Proposed direction | Model plant + base controller + K learning levels as a singularly perturbed / multi-rate system; derive sufficient conditions on level periods C^(ℓ), step sizes and plant time constants (e.g., slowest controlled mode faster than fastest learning level, or learning confined to a structurally stable class) for practical stability; validate numerically on SMIB/VSM and multi-machine cases (D2). |
| Expected scientific benefit | This is what would make the paper stand out (§6): a design rule "how fast may each level learn" with proof and numerical confirmation. |
| Implementation requirements | Mathematician time (A5); symbolic/numeric tools; low compute. |
| Risks and limitations | May reduce to known averaging/adaptive-control results (incremental theory); bounds may be conservative; 7-month timeline; requires rigour beyond typical Energies papers (reviewers may not reward it proportionately). |
| **Decision** | **Pursue as a feasibility investigation** in Phase 1 with an explicit go/no-go: if no non-trivial statement beyond [R64–R66] emerges by mid-Phase 1, downgrade to a "design-rule + empirical verification" section of D2. |

### D5 — Continually memorising grid surrogate (dynamic equivalent) feeding a safety filter (ambitious, systems)

| Item | Content |
|---|---|
| Identified issue / opportunity | Grid models drift from reality (new IBRs, parameter drift); learned residual/equivalent models are trained offline. A multi-rate memory could keep a surrogate of an external area or DER aggregate current, and a predictive safety filter could use it. |
| Supporting evidence | Neural dynamic equivalents [R52]; learned sim-to-real residuals [R80]; PI-TTT for PF surrogates [R32]; FM shift failures [R31]; barrier/safety filters [R56]. |
| Proposed direction | Titans/CMS-style multi-rate memory for the residual dynamics; safety filter (CBF/MPC) consumes surrogate predictions with error inflation. |
| Expected scientific benefit | Links SI "digital twin" and "safe AI" topics with NL principles. |
| Implementation requirements | Two coupled components; heavier engineering; GPU useful for surrogate training. |
| Risks and limitations | Safety guarantees depend on surrogate error bounds we cannot certify; strong temptation to overclaim "digital twin" without a live data stream; scope too large for 7 months together with D2. |
| **Decision** | **Keep as backup** (only if D2 stalls on certification). |

### D6 — HOPE-style foundation model for power systems (ambitious, scale)

| Item | Content |
|---|---|
| Identified issue / opportunity | Grid FMs are fashionable [R30, R31]; HOPE claims continual-learning ability. |
| Supporting evidence | HOPE trained at 0.76–1.3B params on 30–100B tokens on TPUv5 [R1]; HOPE-based TS models already exist [R14, R15]; grid FMs generalise poorly [R31]. |
| Proposed direction | Pre-train a HOPE backbone on grid time series and fine-tune for control/estimation. |
| Expected scientific benefit | Low relative to cost; contribution would be "model X on data Y". |
| Implementation requirements | Far beyond RTX 5080 for anything comparable to R1; no large open grid-dynamics corpus. |
| Risks and limitations | Already done in neighbouring domains; poor SI fit (SI stresses control, stability, deployment). |
| **Decision** | **Reject.** Also considered and rejected: using NL "deep optimisers" (DMGD, Muon-as-memory) to train grid RL agents — orthogonal to the SI and incremental. |

---

## 6. Ambition check

| Would stand out in this SI [A] | Would be incremental [A] |
|---|---|
| A closed-loop stability (or practical-stability) condition linking learning-level periods/step sizes to plant time scales, verified numerically (D4 inside D2) | "HOPE/Titans backbone replaces LSTM in a DRL-VSG agent; 3–8% lower frequency nadir on one test system" |
| A continual-learning protocol for grid control with revision-vs-forgetting and safety-during-adaptation metrics, released as open code (D3) | Reporting only final-episode reward after training on i.i.d. scenario draws |
| Demonstrated resilience gain under *sequences* of distribution shifts against tuned fixed gains, single-rate online adaptation, DRL and meta-RL, with ≥5 seeds and CIs (D2) | Beating only an untuned PI/fixed-gain baseline |
| An honest negative/qualified result (e.g., "multi-rate memory helps rare-event recall but not steady performance") with mechanism analysis | Claims of HIL validation, digital twins or "resilience to unseen extreme events" without supporting experiments |
| A precise, checkable explanation of *which* NL ingredient matters (period separation, meta-learned initial state, retention gating) via ablations | Importing NL's neuroscience narrative and terminology without operational content |

Fallback for article type [A]: the SI accepts review articles; if Phase 1 shows the method route is weak, a *critical review/perspective* on "multi-time-scale continual learning for grid control" (built on §3–4 here) is a lower-risk fallback — but it is a weaker contribution and should be a conscious decision at Gate 1, not a drift.

---

## 7. Early warnings for the team

| # | Pitfall | Phase | Recommended guard |
|---|---|---|---|
| W1 | **Terminology clash:** NL "update frequency" vs grid electrical frequency (50/60 Hz) and "frequency control" | All, esp. manuscript | Use "update period / level period / learning rate", never bare "frequency" for NL levels; add a notation table |
| W2 | Missing the key ablation: is multi-rate needed at all? | 3–5 | Mandatory single-rate online adaptation with the same parameter count, same total number of updates and same compute; log update schedules [R17] |
| W3 | Weak baselines | 3–5 | Tuned fixed-gain Pareto front [R44]; classical adaptive inertia (analytic/fuzzy [R48]); MPC or LQR where applicable; DRL (SAC/TD3) and meta-RL [R51] with equal tuning budgets; TSFM zero-shot for any estimation sub-study |
| W4 | Evaluation unfairness / leakage | 5 | Regimes used for tuning never used for testing; hyper-parameter search budget reported per method; ≥5 seeds; CIs; report adaptation-period behaviour, not only end-of-run |
| W5 | Simulator credibility | 4–5 | State model fidelity per time scale (averaged/phasor models OK for 0.1–10 s inertia/frequency, not for inner current loops/EMT); use established tools (ANDES [R69], pandapower [R70], OMG [R71]; see GFM simulator survey [R72]); reproduce a known benchmark response before any new result |
| W6 | Overclaiming HIL / digital twin / real-time | 6 | We have no HIL lab: no HIL or "real-time validated" claims. At most: CPU inference/update latency measurements labelled as software timing on stated hardware. "Digital twin" only if a model is synchronised with a live data stream — we have none |
| W7 | Learner instability during faults | 4–5 | Normalise inputs; enforce |α − η‖k‖²| ≤ 1 (§4.1); clip/project updates; freeze or slow learning during detected faults and report this as part of the method |
| W8 | "Adaptation is silently unused" | 5 | Freeze-at-test ablation (online updates off) to show the updates matter [R9] |
| W9 | Citing NL claims as facts | 6 | Cite NL for the formalism; cite our own results for benefits; acknowledge R7–R9 |
| W10 | Copying NL narrative/equations | 6 | Do not reuse brain/amnesia framing or reproduce HOPE equations; derive our level structure from grid time scales |
| W11 | Compute planning | 4–5 | Simulator time, not GPU, is the bottleneck: build a vectorised batch simulator for training, use ANDES for validation; estimate seed × scenario × method budget before Phase 5 |
| W12 | Rare-event claims | 5–6 | Evaluate "recall after long gap" of *seen* rare events; do not claim handling of unseen extremes |
| W13 | Timeline (deadline 15 July 2027) | All | D4 must have a go/no-go by mid-Phase 1; keep D3 scope to 2–3 test systems |
| W14 | Close competitors appearing (R44 under review; R46 preprint) | 1, 6 | A4 to monitor monthly; read full texts of R44/R46 as soon as available |

---

## 8. Suggested Phase 1 questions and kill criteria (for the orchestrator)

1. **Pilot ablation (D2/D3):** on a two-area system with a 3-regime sequence, does a 2-level learner outperform single-rate online adaptation on revision latency or rare-event recall at equal update count? *Kill/redirect if no difference beyond seed noise.*
2. **Certification headroom (D2):** compute the small-signal-stable (J, D) region per regime; does the optimal adaptive trajectory lie inside it with meaningful performance gain over the best fixed gain? *Redirect to D1/D3 if headroom is negligible.*
3. **Theory scoping (D4):** can a K-level statement be proved that is not a corollary of [R64–R66]? *Downgrade to design-rule section if not.*
4. **Competitor reading:** obtain and analyse R44's paper and R46 in full.

---

## 9. Issues identified

| # | Issue | Severity | Owner suggestion |
|---|---|---|---|
| I1 | NL camera-ready: checklist claims theory with proofs and multi-run statistics, but no theorems and no error bars appear; continual-learning experiments absent from this version | High (for how we cite NL) | A6/A5 to confirm against arXiv 2512.24695 full version |
| I2 | No official NL/HOPE code (checklist Q5 "[No]"); only unofficial reproductions | Medium | A8: implement needed equations ourselves |
| I3 | Independent critiques of Titans/TTT mechanisms [R7–R9] | Medium | A3 to include in literature map |
| I4 | Field of DRL adaptive virtual inertia is saturated; a benchmark questioning DRL is under review [R44] | High (novelty) | A4 |
| I5 | Terminology collision "frequency" | Medium | A9 glossary |
| I6 | NL inner update non-expansive only under norm conditions (§4.1) | Medium | A5 to formalise |
| I7 | NL-for-time-series already published by others [R13–R15] | Medium (novelty) | A4 |

## 10. Open questions (for the Final Researcher / user)

1. Is a theory-heavy component (D4) acceptable given team capacity and the 15 July 2027 deadline, or should theory be limited to a design rule plus numerical verification?
2. Can the user obtain any real PMU/frequency recordings with event labels beyond public databases [R74]? (Affects realism checks only.)
3. Confirm that no HIL/RT-simulator access (e.g., via a collaborator) exists, so we can definitively scope out HIL claims.
4. Preference between a method paper (D2+D3+D4) and a benchmark-first paper (D3-led) if the D2 pilot is inconclusive?
5. Should the team adopt R18's "stratified retention" vocabulary or define grid-specific metric names?

## 11. What I could not do

- **Semantic Scholar citations API:** HTTP 429 (rate limit) on the citation list; I used OpenAlex `cites:` instead (152 citing works). The S2 paper record itself was retrieved.
- **GitHub per-repository API** (e.g., lucidrains/titans-pytorch) returned "access not enabled for this session"; I relied on PyPI metadata and GitHub search results instead.
- **zenodo.org** (DOI 10.5281/zenodo.25073270 redirects there) was not fetched; record verified via doi.org resolution (HTTP 302 to zenodo.org) and OpenAlex metadata. The associated paper [R44] is "submitted" and its results are not public.
- I did not read full texts of paywalled or SSRN papers (e.g., R46 has no abstract in OpenAlex/Crossref); claims about them are limited to titles/metadata.
- I did not verify the numeric time-scale ranges in §4.3 against the full text of R40/R41 (marked approximate; A5/A7 should confirm).
- Two OpenAlex-discovered inertia-estimation reviews (Tan et al. 2021 IJEPES; Diggikar et al. 2025 Energy Informatics) were seen only as OpenAlex search hits and are marked UNVERIFIED pending a DOI check.
- No experiments were run (Phase 0 scope).

## 12. Sources consulted (verification status)

Verification keys: **V-arXiv** = arXiv API record (id_list) checked; **V-CR** = Crossref `/works/<DOI>` record checked; **V-OA** = OpenAlex record checked; **V-PyPI** = PyPI JSON checked. "Venue per OpenAlex" means the venue is taken from OpenAlex and not independently confirmed.

| Ref | Work | Identifier | Status |
|---|---|---|---|
| R1 | Behrouz, Razaviyayn, Zhong, Mirrokni. Nested Learning: The Illusion of Deep Learning Architectures. NeurIPS 2025 | DOI 10.52202/085713-1565; arXiv 2512.24695 | VERIFIED (V-CR, V-arXiv; S2 record) |
| R2 | Behrouz, Zhong, Mirrokni. Titans: Learning to Memorize at Test Time | arXiv 2501.00663 | VERIFIED (V-arXiv) |
| R3 | Behrouz et al. It's All Connected (Miras) — ICLR 2026 per OpenAlex | arXiv 2504.13173 | VERIFIED (V-arXiv; venue per OpenAlex) |
| R4 | Behrouz et al. ATLAS — ICML 2026 per OpenAlex | arXiv 2505.23735 | VERIFIED (V-arXiv; venue per OpenAlex) |
| R5 | Sun et al. Learning to (Learn at Test Time): RNNs with Expressive Hidden States | arXiv 2407.04620 | VERIFIED (V-arXiv) |
| R6 | Wang, Shi, Fox. Test-time regression | arXiv 2501.12352 | VERIFIED (V-arXiv) |
| R7 | Di Nepi, Siciliano, Silvestri. Titans Revisited | arXiv 2510.09551 | VERIFIED (V-arXiv) |
| R8 | Liu et al. Test-Time Training with KV Binding Is Secretly Linear Attention — ICML 2026 per OpenAlex | arXiv 2602.21204 | VERIFIED (V-arXiv; venue per OpenAlex) |
| R9 | Kim et al. Test-Time Training for Pretrained LLMs: Limited Fast-Weight Utilization | arXiv 2612.20740 | VERIFIED (V-arXiv) |
| R10 | Su, Wu. Nested Learning as a Clocked Neural ODE | arXiv 2612.14959 | VERIFIED (V-arXiv) |
| R11 | Anbar Jafari, Ozcinar, Anbarjafari. Dynamic nested hierarchies. Frontiers in AI 2026 | DOI 10.3389/frai.2026.1804338; arXiv 2511.14823 | VERIFIED (V-CR, V-arXiv) |
| R12 | Chen et al. Federated Nested Learning | arXiv 2605.16350 | VERIFIED (V-arXiv) |
| R13 | Bettouche et al. Spatial PDE-aware SSM with Nested Memory (NeST-S6) | arXiv 2603.12353 (TMA 2026 version DOI 10.23919/tma71232.2026.11695412 per OpenAlex) | VERIFIED (V-arXiv); TMA DOI V-OA only |
| R14 | Balderas et al. KairosHope | arXiv 2605.18657 | VERIFIED (V-arXiv) |
| R15 | Meskin, Mirrokni, Najar, Behrouz. Hydra | arXiv 2511.00989 | VERIFIED (V-arXiv) |
| R16 | Tandon et al. End-to-End Test-Time Training for Long Context | arXiv 2512.23675 | VERIFIED (V-arXiv) |
| R17 | Zhao et al. Beyond Update Counts: A Control Map | arXiv 2610.36109 | VERIFIED (V-arXiv) |
| R18 | Anand, Duraiswami, Manocha. What Should World Models Forget? | arXiv 2610.03713 | VERIFIED (V-arXiv) |
| R19 | Pham, Tran. EEG-Titans | arXiv 2601.13748 | VERIFIED (V-arXiv) |
| R20 | Jia. SRNLJSCC (self-referential NL for JSCC) | arXiv 2612.14817 | VERIFIED (V-arXiv) |
| R21 | Kim et al. Battling the Non-stationarity in TSF via Test-time Adaptation. AAAI 2025 | DOI 10.1609/aaai.v39i17.33965 | VERIFIED (V-CR) |
| R22 | Zhao et al. Proactive Model Adaptation Against Concept Drift (PROCEED). KDD 2025 | DOI 10.1145/3690624.3709210 | VERIFIED (V-CR) |
| R23 | Christou et al. Test Time Learning for Time Series Forecasting | arXiv 2409.14012 | VERIFIED (V-arXiv) |
| R24 | Dai et al. Learning the Context of Errors (ORCA) | arXiv 2606.14222 | VERIFIED (V-arXiv) |
| R25 | Ansari et al. Chronos | arXiv 2403.07815 | VERIFIED (V-arXiv) |
| R26 | Das et al. A decoder-only foundation model for time-series forecasting (TimesFM) | arXiv 2310.10688 | VERIFIED (V-arXiv) |
| R27 | Woo et al. Unified Training of Universal TSF Transformers (Moirai) | arXiv 2402.02592 | VERIFIED (V-arXiv) |
| R28 | Meyer et al. Benchmarking TSFMs for Short-Term Household Load Forecasting. IEEE Access 2025 | DOI 10.1109/access.2025.3648056 | VERIFIED (V-CR) |
| R29 | Simeone. TSFMs for Energy Load Forecasting on Consumer Hardware | arXiv 2602.10848 | VERIFIED (V-arXiv) |
| R30 | Hamann et al. Foundation models for the electric power grid. Joule 2024 | DOI 10.1016/j.joule.2024.11.002 | VERIFIED (V-CR) |
| R31 | Jolotia, Pareek. Generalization Testing of Grid Foundation Models | arXiv 2611.19194 | VERIFIED (V-arXiv) |
| R32 | Dogoulis et al. Test Time Training for AC Power Flow Surrogates | arXiv 2511.22343 | VERIFIED (V-arXiv) |
| R33 | Kirkpatrick et al. Overcoming catastrophic forgetting. PNAS 2017 | DOI 10.1073/pnas.1611835114 | VERIFIED (V-CR) |
| R34 | Dohare et al. Loss of plasticity in deep continual learning. Nature 2024 | DOI 10.1038/s41586-024-07711-7 | VERIFIED (V-CR) |
| R35 | Khetarpal et al. Towards Continual RL: A Review. JAIR 2022 | DOI 10.1613/jair.1.13673 | VERIFIED (V-CR) |
| R36 | Abel et al. A Definition of Continual RL. NeurIPS 2023 | DOI 10.52202/075280-2192 | VERIFIED (V-CR) |
| R37 | Wołczyk et al. Continual World | arXiv 2105.10919 | VERIFIED (V-arXiv) |
| R38 | Chen et al. Continual learning scheme for data-driven TSA. EPSR 2025 | DOI 10.1016/j.epsr.2025.111704 | VERIFIED (V-CR) |
| R39 | Schliserman et al. Convergence of Continual Learning in Homogeneous Deep Networks (COLT 2026 per OpenAlex) | arXiv 2606.30559 | VERIFIED (V-arXiv); consulted, not cited in body |
| R40 | Hatziargyriou et al. Definition and Classification of Power System Stability – Revisited & Extended. IEEE TPWRS 2021 | DOI 10.1109/tpwrs.2020.3041774 | VERIFIED (V-CR) |
| R41 | Kundur et al. (IEEE/CIGRE JTF). Definition and Classification of Power System Stability. IEEE TPWRS 2004 | DOI 10.1109/tpwrs.2004.825981 | VERIFIED (V-CR) |
| R42 | Milano et al. Foundations and Challenges of Low-Inertia Systems. PSCC 2018 | DOI 10.23919/pscc.2018.8450880 | VERIFIED (Crossref bibliographic match) |
| R43 | Dörfler et al. Control of Low-Inertia Power Systems. Annu. Rev. Control Robot. Auton. Syst. 2023 | DOI 10.1146/annurev-control-052622-032657 | VERIFIED (V-CR) |
| R44 | Martins. Code and data for "Does Deep RL Pay Off for Adaptive Virtual Inertia? A Pareto-Based Benchmark…" (Zenodo, 2026-12-10) | DOI 10.5281/zenodo.25073270 | VERIFIED (doi.org resolves; V-OA metadata); paper itself not available |
| R45 | Weber, Lange, Wallscheid. RL-Based Control of Voltage-Forming Grid Inverters With Arbitrary Loads. IEEE JESTIE 2026 | DOI 10.1109/jestie.2026.3654784 | VERIFIED (V-CR) |
| R46 | Ibn Mahmood, Zhang, She, Cui. Physics-Informed Safe RL for Primary Frequency Control of VSG-Based GFM Inverters. SSRN 2026 | DOI 10.2139/ssrn.7166776 | VERIFIED (V-CR, metadata only) |
| R47 | Zhang et al. Adaptive Control of VSG Inertia Damping Based on MADDPG. Energies 2024 | DOI 10.3390/en17246421 | VERIFIED (V-CR) |
| R48 | Kerdphol et al. Self-Adaptive Virtual Inertia Control-Based Fuzzy Logic. IEEE Access 2019 | DOI 10.1109/access.2019.2920886 | VERIFIED (V-OA) |
| R49 | Chand et al. Data-Driven Fault Ride-Through of Distributed GFM Inverters Using MARL. Energies 2026 | DOI 10.3390/en19174228 | VERIFIED (V-CR) |
| R50 | Ma et al. MORL for Virtual Impedance Scheduling in GFM Converters. Energies 2025 | DOI 10.3390/en18246621 | VERIFIED (V-CR) |
| R51 | Huang et al. Learning and Fast Adaptation for Grid Emergency Control via Deep Meta RL | arXiv 2101.05317 | VERIFIED (V-arXiv) |
| R52 | Shen et al. Scalable Neural Dynamic Equivalence for Power Systems | arXiv 2309.16950 | VERIFIED (V-arXiv) |
| R53 | Cui et al. RL for Optimal Primary Frequency Control: A Lyapunov Approach. IEEE TPWRS 2023 | DOI 10.1109/tpwrs.2022.3176525 | VERIFIED (V-CR) |
| R54 | Cui et al. Structured Neural-PI Control with End-to-End Stability and Output Tracking Guarantees | arXiv 2305.17777 (also 2206.00261) | VERIFIED (V-arXiv); venue not confirmed |
| R55 | Cui, Zhang. Lyapunov-Regularized RL for Power System Transient Stability | arXiv 2103.03869 | VERIFIED (V-arXiv) |
| R56 | Zhao et al. A Barrier-Certificated RL Approach for Enhancing Transient Stability. IEEE TPWRS 2023 | DOI 10.1109/tpwrs.2022.3233770 | VERIFIED (V-CR) |
| R57 | Wan et al. AdapSafe. AAAI 2023 | DOI 10.1609/aaai.v37i4.25660 | VERIFIED (V-CR) |
| R58 | Wan et al. AdapSafe2. IEEE TPWRS 2025 | DOI 10.1109/tpwrs.2024.3483994 | VERIFIED (V-CR) |
| R59 | Feng et al. Stability Constrained RL for Decentralized Real-Time Voltage Control. IEEE TCNS 2024 | DOI 10.1109/tcns.2023.3338240 | VERIFIED (V-CR) |
| R60 | Yuan et al. RL for distributed transient frequency control with stability and safety guarantees. Syst. Control Lett. 2024 | DOI 10.1016/j.sysconle.2024.105753 | VERIFIED (V-CR) |
| R61 | Su et al. A Review of Safe RL Methods for Modern Power Systems. Proc. IEEE 2025 | DOI 10.1109/jproc.2025.3584656 | VERIFIED (V-CR) |
| R62 | Yu et al. Safe RL for power system control: A review. RSER 2025 | DOI 10.1016/j.rser.2025.116022 | VERIFIED (V-CR) |
| R63 | Hao et al. Lyapunov-Based Safe RL for Microgrid Energy Management. IEEE TNNLS 2025 | DOI 10.1109/tnnls.2024.3496932 | VERIFIED (V-CR) |
| R64 | Kokotović et al. Singular Perturbation Methods in Control. SIAM 1999 | DOI 10.1137/1.9781611971118 | VERIFIED (V-CR) |
| R65 | Borkar. Stochastic approximation with two time scales. Syst. Control Lett. 1997 | DOI 10.1016/s0167-6911(97)90015-3 | VERIFIED (V-CR) |
| R66 | Deb, Bhatnagar. Multi Timescale Stochastic Approximation: Stability and Convergence | arXiv 2112.03515 | VERIFIED (V-arXiv) |
| R67 | Mahadevan et al. Convergence of Two-Timescale Markovian SA (ICML 2026 per OpenAlex) | arXiv 2605.31172 | VERIFIED (V-arXiv) |
| R68 | Colombino et al. Online Optimization as a Feedback Controller. IEEE TCNS 2020 | DOI 10.1109/tcns.2019.2906916 | VERIFIED (V-CR) |
| R69 | Cui et al. Hybrid Symbolic-Numeric Framework for Power System Modeling and Analysis (ANDES). IEEE TPWRS 2021; `andes` 2.0.0 GPL-3.0+ | DOI 10.1109/tpwrs.2020.3017019 | VERIFIED (V-CR, V-PyPI) |
| R70 | Thurner et al. pandapower. IEEE TPWRS 2018; `pandapower` 3.5.6 | DOI 10.1109/tpwrs.2018.2829021 | VERIFIED (Crossref bibliographic match, V-PyPI) |
| R71 | Bode, Heid, Weber, Hüllermeier, Wallscheid. Towards a Scalable and Flexible Simulation and Testing Environment Toolbox for Intelligent Microgrid Control (OMG) | arXiv 2005.04869 | VERIFIED (V-arXiv) |
| R72 | Su, Peng, Selim, Zhao, Tan. Survey of Open-Source Power System Dynamic Simulators with GFM for ML | arXiv 2412.08065 | VERIFIED (V-arXiv) |
| R73 | Wiese et al. Open Power System Data. Applied Energy 2019 | DOI 10.1016/j.apenergy.2018.11.097 | VERIFIED (V-CR) |
| R74 | Rydin Gorjão et al. Open database analysis of power grid frequencies. Nat. Commun. 2020 | DOI 10.1038/s41467-020-19732-7 | VERIFIED (V-CR) |
| R75 | Kruse et al. Revealing drivers and risks for power grid frequency stability with explainable AI. Patterns 2021 | DOI 10.1016/j.patter.2021.100365 | VERIFIED (V-CR) |
| R76 | Marot et al. Learning to run a power network with trust. EPSR 2022; `grid2op` 1.13.0 | DOI 10.1016/j.epsr.2022.108487 | VERIFIED (V-CR, V-PyPI) |
| R77 | Hansen et al. Self-Supervised Policy Adaptation during Deployment | arXiv 2007.04309 | VERIFIED (V-arXiv); consulted, not cited in body |
| R78 | Hassouna et al. Graph RL for power grids: survey. Energy and AI 2026 | DOI 10.1016/j.egyai.2025.100671 | VERIFIED (V-CR); consulted |
| R79 | Pian et al. Adaptive VSG control based on exponential inertia and nonlinear damping. Energies 2025 | DOI 10.3390/en18143822 | VERIFIED (V-OA); consulted |
| R80 | Mukherjee, Kwon, Hossain, Elizondo. Learning-Based Augmentation and Adaptation for Grid Sim-to-Real Model Discrepancy | arXiv 2609.21986 | VERIFIED (V-arXiv) |
| R81 | Aslami et al. Continual Adversarial RL of FDI detection: forgetting and explainability | arXiv 2411.10367 | VERIFIED (V-arXiv) |
| — | Tan et al. 2021 (IJEPES) inertia estimation review; Diggikar et al. 2025 (Energy Informatics) ML inertia estimation review | DOIs seen in OpenAlex hits only | **UNVERIFIED** (not checked against Crossref) |
| — | Software: `titans-pytorch` 0.7.0 (MIT), `nested-learning` 0.2.0 (Apache-2.0, unofficial) | PyPI | VERIFIED (V-PyPI) |
| — | Special Issue page text (`_inputs/special_issue_page.txt`) | local input | Read in full |
