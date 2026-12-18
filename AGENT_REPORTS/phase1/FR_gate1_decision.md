# Final Researcher — Gate 1 Decision (research direction)

| Field | Value |
|---|---|
| Agent | Final Researcher (gate authority; independent of all reviewed reports) |
| Date | 2026-12-18 |
| Gate | Gate 1: research direction (Phase 1) |
| Decision | **PASS WITH CONDITIONS.** Direction **C-O2R**, a justified variant of option (B). C-AC is **not** approved as a committed method paper. |
| Venue basis | Energies (MDPI) SI "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management" (D-007). Quality bar: Scopus CiteScore Q1 only, never JCR Q1 (D-008). Deadline 15 July 2027. |
| Coverage | Novelty statements rest on OpenAlex, Crossref, arXiv and Semantic Scholar searches without IEEE Xplore. Paywalled competitors were compared at abstract level only (D-006). |
| HOD status | **PENDING HOD APPROVAL** |

**Tags.** [FR-CHECKED]: I re-ran or re-read it against a primary source in this session. [FACT]: sourced from a named report. [ANALYSIS]: my reasoning.

**ID namespacing (per A9 TV2–TV5).** Reviewer conditions are cited as `A10-c1`, `RD-C5`, `A5-C1`, `A4-C-1`, `A2-S1`, `A3-c3`, `A6-c3`, `A7-c1`, `A8-S3`, `A9-c2`. Mechanisms are named in words or as M0/M1/M2. My conditions are `FR1-n`. Kill rules are `KR-n`.

---

## 1. Decision and chosen direction

### 1.1 Decision
**PASS WITH CONDITIONS.** Phase 2 (title) may start under the constraints in §6.3. Phase 3 (methodology and pre-registration) may start in parallel.

### 1.2 Chosen direction: C-O2R
**Working name:** C-O2R, a certified continual-adaptation benchmark for Volt/VAR under recurring and reconfiguration regimes, with an embedded, pre-registered test of whether memory helps. It is not a title.

**One primary contribution.** The primary contribution is an outcome-neutral evaluation protocol and benchmark for adaptive sensitivity estimation feeding a fixed, learner-independent certified Volt/VAR controller (projected OFO) in inverter-dominated distribution feeders. It has three features:
- **Regime families:** (i) recurring exogenous load/PV regimes, anchored on measured recurrence; (ii) declared AC-modelled topology regimes; (iii) post-event reconfiguration or restoration topologies whose label reaches the local controller late or never (the resilience family).
- **Metrics:** revisit, mixture and post-event transient costs, violation-minutes during adaptation, a matched budget (state, updates, data **and tuning trials**), and equivalence testing.
- **Pre-computed value-of-memory ceilings** that tell the reader where any memory can and cannot pay.

**What it evaluates.** Classical adaptive estimators, library/IMM identifiers (including a Xu-2020-style known-library topology identifier), GP memory, and the NL-derived design point. The NL design point is a keyed slow memory (M1) plus a scheduled-reset meta-prior (M2), ablated per mechanism. A positive NL result is a reportable *finding* inside the benchmark. It is never a precondition for the paper.

### 1.3 Why C-O2R and not (A), (C) or (D)

**(1) The certifiable-and-valuable space for M1 is empty by construction, not only empirically** [ANALYSIS, FR-CHECKED numbers, §2.3].
- Scale-type (load/PV) regimes have zero memory value under the certified OFO: median excess cost 0.0 %.
- Directional (topology) regimes are valuable, but the hull certificate that makes a wrong retrieval safe requires every regime to be AC-modelled in advance (A5).
- With the regimes modelled in advance, a no-learning library identifier already recovers essentially all of the value. My check gives median 0.0 %, p90 0.2 % excess cost when the topology is known and the load is unknown. This is Xu et al., TPWRS 2020, whose abstract I read: "Assuming the knowledge of feasible network topology configurations … identifying the true network topology configuration … intrinsically adaptive to … unknown topology reconfiguration".
- Regimes that are *not* modelled in advance fall outside the hull. The single-ball alternative needs ρ ≈ 0.28, where the controller is even less sensitive to estimates.
- **So option (A)'s value gate would fail for M1 by logic, before any run.**
- Only M2 (the transient right after an unannounced change) keeps a non-empty cell. A6 puts the odds of a positive result there at ≤ 1/3, by reviewer judgement.

**(2) Option (A) costs schedule and buys little.**
- A C-AC-first framing would delay the title until the kill test ends.
- It would also commit the introduction to a claim that four reviewers (A10, A4, A3, A6) expect to fail, and that A9's D-007 re-score already ranks below C-O2 (3.60 vs 3.50–3.575).
- C-O2R runs the *same* regime and value gates, the same Tier-1 baselines and the same NL arms. Choosing it removes no test; it changes only what the paper depends on.

**(3) Fit with the Special Issue (scope binding, D-007).** C-O2R fits the SI on:
- "safe learning … adaptive control";
- "Explainable, trustworthy, and safe AI … robustness, and safety-constrained AI";
- "Physics-informed and hybrid AI" (AC-physics nominal model plus a learned correction inside a certified projection);
- "voltage stability";
- "adaptive control of inverter-dominated networks";
- the keyword "transfer learning and meta learning" (M2);
- **"adaptive network reconfiguration, service restoration"** (resilience topic). This applies only if the reconfiguration family passes gate G1 (KR-1).

Two limits on the fit:
- **It is not grid-forming.** Nothing may imply that it is.
- **"Measurable improvements"** must be met with numbers: violation-minutes, post-event transient cost and compute (FR1-9). A2 verified a direct Energies precedent: 10.3390/en19235922, a protocol paper in which the explicit physics prior beat the learned policy [FR-CHECKED].

**(4) The user's preference.** The user consistently endorses honest reporting of null results. In C-O2R a null result is a primary, publishable outcome, not a rescue.

**(5) Why not (C) or (D).**
- No reviewer and no evidence produced a better direction.
- C-B remains parked: novelty LOW (I-010, I-023); 25 % GFM share unstable (I-025); no frequency or inertia data.
- The A7 feedforward and q* redirects are closed: value ceiling ≤ 1.7 %, and prior art (A6 §3.2).
- **(D) REJECT is not warranted.** The evidence base is strong, reproducible and cheap to extend. The problem is the *claim*, not the programme.

---

## 2. Evidence reviewed and independent checks

### 2.1 Read
- **Briefs and scope:** `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, and `_inputs/special_issue_page.txt` (full SI text, topics and keywords).
- **Project tracking:** `PROJECT_STATE.md`, `DECISION_LOG.md` (D-001…D-008), `ISSUE_TRACKER.md` (I-001…I-032) and `APPROVAL_GATES.md` (Gate 1 table).
- **Gate 0:** my Gate 0 decision, §7.
- **Gate 1 inputs:** the A1 packet, in full, and all 10 Gate 1 reviews:
  - A10, A6, A5, A9: in full;
  - A2: §0 and §3–§8;
  - A3: §2 and §4–§8;
  - A4: §2–§4;
  - RD: §2–§6;
  - A7: §2 and §4–§5;
  - A8: §2–§5.
- **Phase 1 reports** (A4, A5, A7, A8): only as cited by the packet and the reviews.

### 2.2 References re-verified by me [FR-CHECKED, Crossref / OpenAlex / arXiv API, UA `research-client/1.0`]

| Reference | Result |
|---|---|
| 10.1109/tpwrs.2019.2948138 | **VERIFIED.** "Data-Driven Voltage Regulation in Radial Power Distribution Systems", IEEE TPWRS, 2020-05. Abstract read via OpenAlex: a known library of feasible topologies, topology identification from few measurements, sensitivities feeding DER control, IEEE-123. **Erratum (A3 L6, I-032):** there are **four** authors, Xu, Domínguez-García, Veeravalli **and Sauer**. |
| 10.1109/tsg.2024.3383804 | **VERIFIED.** Yeh, Yu, Shi, Wierman, "Online Learning for Robust Voltage Control Under Uncertain Grid Topology", IEEE TSG 2024. Abstract: nested convex body chasing narrows the set of consistent topologies, with provable finite-time convergence to safe voltages. |
| 10.1109/tpwrs.2026.3708892 | **VERIFIED.** Amuda and Domínguez-García, "A Distributed Data-Driven Voltage Regulation Framework for Power Distribution Systems", IEEE TPWRS 2026-11. Abstract: RLS sensitivities, with persistent excitation guaranteed by a mechanism built into the regulator, IEEE-123. **Dither + RLS/IV is prior art.** |
| 10.3390/en19235922 | **VERIFIED.** Energies, 2026-12-04, "Benchmarking Physics-Guided Learning Against Explicit Control … A Vehicle-Level Evaluation Protocol …". Abstract confirms that the explicit prior beat PR-TCN (Holm-adjusted p = 0.002). It is a fuel-cell vehicle paper, not grid control, and not in this SI. |
| 10.1109/tsg.2020.3023307 | **VERIFIED.** Ma et al., "Nonlinear Multiple Models Adaptive Secondary Voltage Control of Microgrids", IEEE TSG 2021. |
| 10.1109/cdc57313.2025.11312302 | **VERIFIED.** Chan, He, Moffat, Bolognani, Muehlebach, Dörfler, "Robust Feedback Optimization with Model Uncertainty: A Regularization Approach", CDC 2025. A first Crossref call failed transiently; the retry succeeded and doi.org resolves (302). The arXiv twin 2503.24151 is VERIFIED (title, 2025-03-31). |
| 10.3390/en12152926 | **VERIFIED.** Saleh et al., "Impact of Information and Communication Technology Limitations on Microgrid Operation", Energies 2019. This is the source A2 offers for the degraded-communication premise. |

### 2.3 Central numbers re-derived [FR-CHECKED]

All runs used copies in `/tmp/claude-0/s/127954732872/scratchpad/frg1/`, with the `a7/venv_grid` venv (pandapower 3.5.6), one BLAS thread, `python -I`.

**(a) A5 regime and certificate numbers (`a5g1/regimes.py`, `checks2.py`, re-run unchanged). All reproduced:**
- Topology distances from the base topology: 0.26–0.88 of ‖X_LDF‖₂.
- Chebyshev radius of the 24-regime set: 0.519.
- r* = 0.104 / 0.223 / 0.314 at ρ = 0.01 / 0.05 / 0.1.
- Scale/direction split:
  - same topology: median distance 0.081, directional residual 0.011, c 0.83–1.20;
  - other topology: median distance 0.568, directional residual 0.409.
- Vertex-pair minimum λ = −0.0516, so the hull certificate needs **ρ > 0.0516**. The six failing pairs are all T3↔T5 at heavy load. The ball needs ρ ≈ 0.277.
- Tight two-point construction: matches the formula σ_min²/2 − r² to 5 decimals.
- **Static memory value (excess cost / achievable reduction, ρ = 0.05):**
  - wrong regime in the same topology: median **0.000**, p90 0.002;
  - wrong regime in another topology: median **0.197**, p90 1.626.
- **Verdict:** A5's numbers stand.

**(b) Closed-loop identification (I-020), my own script `frg1/fr_check.py`.**
- Static droop q = −kV with V = e + xq gives an LS slope of exactly −1/k for every x.
- Results: (x, k) = (0.570, 0.44) → −2.2727; (0.3, 1.0) → −1.0000; (1.2, 0.2) → −5.0000.
- Analytically, ΔV/Δq = −1/k.
- **Confirmed.** It is an instance of Forssell and Ljung 1999, not new theory.

**(c) New check: what is a library identifier worth, and does it depend on the direction of the disturbance? (`fr_check.py`, 24 AC regimes, 1,000 draws per cell, static fixed point.)**

| Estimate used by the certified OFO | Isotropic w (σ = 0.02), ρ = 0.052 | Common-mode under/over-voltage, ρ = 0.052 |
|---|---|---|
| Nominal base-topology X (no adaptation) | median 5.9 %, p90 122 % | median 0.5–0.6 %, p90 7.3 % |
| Chebyshev centre of all 24 regimes (no learning, hull-safe) | median 35.7 %, p90 170 % | median 3.3–3.5 %, p90 9–10 % |
| **Library: topology known, load unknown** (Xu-2020-type) | **median 0.0 %, p90 0.2 %** | **median 0.0 %, p90 0.0 %** |

ρ = 0.1 gives the same picture.

**Readings [ANALYSIS]:**
1. Once a regime is modelled in the library, a memory that learns online has **nothing left to recover** on that regime. This is I-032, made quantitative.
2. Even topology identification is worth little on the median under common-mode disturbances. Its value sits in the **tails** (p90), so a K2 on *mean* revisit cost is likely null even for topology regimes. Violation-minutes and post-event transient metrics must be primary (FR1-9).
3. The 20 % median of A5 and A10 uses isotropic random deviations. **The value gate G2 must use deviations generated by the actual profiles and events, not isotropic draws** (FR1-6).

Caveats: static analysis, one feeder (`case33bw`), simplified disturbance models.

---

## 3. Reviewer verdicts, disagreements and my resolution

### 3.1 Verdicts
All 10 reviewers returned APPROVE WITH CONDITIONS:
- **RD and A7:** C-AC primary.
- **A10, A5, A4, A3, A6:** kill-test programme only, with C-O2 as the fallback. A10 becomes REJECT C-AC if A10-c1 fails.
- **A9:** C-O2 is a co-equal outcome.
- **A2:** re-scored for the SI; C-O2 is survivable.
- **A8:** feasibility only.

**Reading:** nobody rejects the programme, and six of ten do not support C-AC as a committed paper. My decision follows the evidence in §2.3, not the count.

### 3.2 Resolutions of A9's contradictions X1–X12 and other disputes

| # | Issue | Resolution (binding) |
|---|---|---|
| X1 | Which certificate | **Hull (vertex-pair) projection** over the declared AC-modelled regime set of each feeder, with ρ set by the vertex test plus a margin; on `case33bw` that is ρ = 0.06. A **single spectral ball** is used only where the set's Chebyshev radius < r*. **No switched/dwell-time certificate is required** (RD-C3 and A4's K3 kill clause are withdrawn): the hull already makes a wrong retrieval among declared regimes safe. The supervisory fallback is optional and is not a contribution. **No theorem is claimed as a contribution.** The certificate (renamed **Prop. CERT** per A9 TV3: 2√ρ margin, tight r*, vertex-pair form) is presented as a tool. Chan 2025 (arXiv 2503.24151) and Colombino 2019 (arXiv 1905.07363) are **open-access preprints**, not paywalled, so D-006 does not excuse skipping them: read them in full in Phase 3 before any wording about the vertex-pair form. |
| X2 | I-026 window | A1's arithmetic window is **retired**. The test is set-based: Chebyshev radius or vertex pairs, in the **spectral norm, relative to ‖X₀‖₂ of the AC nominal**, on AC truth. The estimator error is measured in the same norm, as a pooled multi-visit error. A7's audit is re-run with this test (FR1-5). |
| X3 | A4's claim cell (continuous/mixture) vs the A5/A7 null | **A5/A7 are right.** The continuous/mixture claim cell is **withdrawn**. These cells stay in the benchmark as **pre-registered predicted-null cells**. M1's stated edge (interpolation where banks must quantise) is moot: a GP does not quantise, and the cells have no value (A6 E1). The only NL-positive-possible cell is **M2 on the post-event transient** under label latency. M1 is tested on modelled regimes as a **predicted null** against the library identifier. |
| X4 | Which regimes have hidden labels | **Adopt A2's reading.** The label is unavailable *to the local controller* during degraded communications after a fault or restoration; the source premise is 10.3390/en12152926. The comparator is a labelled bank *with* communications. Claims are restricted to operation without communications, or with a stated label latency. Commanded restoration switching is operator-known and is not called hidden (A3-c4). Unmonitored LV switching is a secondary family only if an LV feeder is added. Event schedules are **synthetic and declared**; rates must come from a cited reliability source or be swept as a parameter. |
| X5 | Redirect targets | Feedforward of a(t) and the q* warm start are **closed** (A6: ceiling ≤ 1.7 %, prior art). |
| X6 | Testbed | **Main:** `case33bw` (stress) and SimBench MV-rural with a declared PV scaling of ×2–3, both fixed before any K2 run. **IEEE-123 (OpenDSS, unbalanced):** a stretch external-validity case, run only if the core matrix finishes by the date in KR-6. The certificate there is checked numerically (vertex pairs on per-phase sensitivities); no three-phase theorem. RD-C2 (IEEE-123 as main) is not adopted: it was argued from TSG competitors, and D-007 removed that ground. |
| X7 | Run matrix and compute | Freeze a **core matrix of ≤ 150 CPU-h** (A8-S3). Indicative size: 2 feeders × 4 regime families × ≤ 12 Tier-1 methods (including 4 NL arms) × 10 seeds × 3 schedule draws ≈ 2,900 one-year runs, at about 3 CPU-min each. Main text: ≤ 8 methods. Tier 2 (A4's full list) runs only as supplementary benchmark content, after the core. |
| X8 | K2 definition | **Final K2:** reduction of the **excess cost over the oracle-regime bank** (and of violation-minutes) against the **best non-oracle Tier-1 baseline**. Thresholds: ≥ Δ_K2 = 15 % relative **and** an absolute floor of ≥ 0.5 % of the no-control cost and ≥ 1 violation-minute per event or revisit (A6). Statistics: paired hierarchical bootstrap 95 % CI excluding 0 after Holm correction. A "tie" is reported only via **TOST at ±Δ_K2/2**. T_ε is defined on closed-loop cost (within 10 % of the oracle; A7). A5 and A7 must ratify the final text in the Phase 3 pre-registration (FR1-4). |
| X9 | Role of NL | NL is the **source of a design point**, cited as motivation (A10-c6, A6-c1). Each mechanism is ablated: M0, +M1, +M2, +M1+M2. **M2 uses NL's scheduled (chunk-boundary) reset**; the triggered reset is an ablation knob (A6 E2). |
| X10 | Primary vs backup | Resolved by §1: C-O2R is primary. C-AC is not a separate programme; its tests are embedded. |
| X11 | Venue-stale reasoning | TSG-based arguments (10-page fit, "TSG fit", RD R2 ambition, A10 M5) are void as constraints. **The evidence standards are not relaxed.** A9's "D-003 unresolved" is stale: D-008 superseded it. |
| X12 | Duplicates | One bibliography entry each, using the archival version: Chan → CDC 2025 (10.1109/cdc57313.2025.11312302); Feng–Shi–Deka → EPSR 2027 (A3 L1); Colombino → CDC 2019 (10.1109/cdc40024.2019.9029953, A3-verified; my check was rate-limited). |
| — | FR §7 item 6 (GFM) | Met formally, not in substance (3.6 % share; 25 % unstable). C-B stays parked under A1 §4.4. It is not reactivated before the deadline. |
| — | FR-E1 (I-021) | **Amended.** For multi-level learners whose levels can fire on the same tick, per-level contraction is insufficient. Use A5 §3.4 (i) (common retention + joint implicit update, provable bound) or (ii) (cascade, ISS). The heterogeneous joint update is conjecture K3-L and must not be claimed. Closed-loop stability is carried by the fixed projection in any case. |
| — | Packet errors | A1 D1–D4 are renamed ERR-1…ERR-4 (A9 TV2) and accepted. Also accepted: A3 L1–L6, A8 E1 (1.6–2.5 %), the A7 12–32 % erratum, and A4 E1–E6. "Exploration-free", "retention unstudied in Volt/VAR" and "dither+IV as an opportunity" are withdrawn. |

---

## 4. Binding conditions for Phase 2/3

- **FR1-1. Primary contribution and framing.** One primary contribution, as in §1.2. The C-AC method framing must not reappear as the headline unless KR-3 passes, and then only as a cell-scoped finding.
- **FR1-2. Bibliography before any novelty text.**
  - Merge the A3 addendum (58 rows) with errata L1–L6 and the Xu 2020 author fix.
  - Positioning anchors: Picallo 2022, Xu 2020, Yeh 2024, Amuda 2026, Li TCST 2026, Zheng 2026, Jena 2025, Liu 2024, Ma 2021, Zagorowska 2023, Chan 2025, Colombino 2019, Talkington 2024 and Forssell–Ljung 1999.
  - Cite ≥ 8 Energies/MDPI works (A3 §3).
  - Before submission, run one IEEE Xplore search and one mdpi.com site search (D-006 (c); A4-C-3, A3-c5). If this session is still refused, it needs the user's go-ahead.
- **FR1-3. Read in full in Phase 3:** Chan 2025 and Colombino 2019 (open arXiv) and Lopez-Paz and Ranzato 2017 (protocol metrics). Wording for Prop. CERT follows from them.
- **FR1-4. Pre-registration before any K2 run.**
  - **Frozen items:**
    - feeders and regime families;
    - metrics table, unifying J_rev / J_mix / T_ε and violation-minutes (A9 TV12);
    - K0/K2 definitions (§3.2 X8);
    - Tier-1 list;
    - matched-budget rule, including ±5 % on floats/updates/offline configurations and equal tuning trials on disjoint schedules;
    - seeds (≥ 10, common random numbers) and schedule draws (≥ 3);
    - shared figure/table set (A9 §2.3);
    - outcome table (win/tie/lose per cell, with the predicted outcome written in).
  - **Ratification:** A5 and A7 ratify it.
  - **Record:** the SHA-256 is recorded in DECISION_LOG (A8 layout).
- **FR1-5. Gate G1 (regime gate), per feeder, on AC truth.**
  - Run the set-based audit (X2) and the scale/direction split.
  - Report, for each family:
    - its distance to the pooled IV error at σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³};
    - the dither voltage signature;
    - whether it fits the hull at ρ ≤ 0.1.
  - The reconfiguration/restoration family runs **first** (A2-S1).
- **FR1-6. Gate G2 (value gate).**
  - Compute the value-of-memory ceilings with the **simulated profile- and event-driven deviations** (not isotropic draws, §2.3c), in two steps:
    - true-X OFO vs the best no-learning physics/library baseline;
    - library vs nominal.
  - Report the mean, p90 and violation-minutes.
- **FR1-7. Tier-1 baselines (mandatory).**
  - Nominal X₀ OFO and tuned IEEE-1547-type droop.
  - IV-RLS with dither, and Amuda-style RLS with built-in excitation.
  - MFF-RLS (M0 twin).
  - **Xu-2020-style known-library identifier and IMM over the precomputed AC physics bank** (these are the realistic rivals).
  - Labelled bank with communications, and labelled bank with delayed labels.
  - Sparse GP keyed on the same features (M1 twin).
  - Meta-features + adaptive last layer (M2 twin).
  - Upper bounds: oracle-regime bank and true X.
- **FR1-8. Software and reproducibility** (A8-S1…S6, A7-c3/c4):
  - fixed-point AC solver validated ≤ 1e-8 p.u. on every feeder × topology;
  - 1 BLAS thread per process, numba and all versions pinned;
  - SimBench fetched at runtime (ODbL), never redistributed;
  - code BSD-3 or MIT;
  - SIL label only, never HIL;
  - no project code before Gate 3; pilots in the scratchpad.
- **FR1-9. Measurable improvements (SI) and metrics.** The primary metrics are:
  - violation-minutes and the violation integral during adaptation and in a W = 2 h window after each event;
  - post-event transient cost;
  - excess cost over the oracle;
  - compute per step.

  Mean revisit cost is secondary (§2.3c). Every abstract sentence about improvement must carry a number and its comparator.
- **FR1-10. MDPI compliance from now on** (A2-S3/S4, A9-c5):
  - keep AI_PROVENANCE_LOG.md current;
  - GenAI disclosure in the cover letter, Methods and Acknowledgments, with tools, versions and prompts; human authors take responsibility;
  - Data Availability Statement (DAS) and an archival DOI for code and the synthetic generators;
  - Abbreviations list;
  - "Scopus CiteScore Q1 (as reported by MDPI)" only; re-check CiteScore in mid-2027.
- **FR1-11. Notation freeze.** Apply A9 TV2–TV14 in the pre-registration document: Δ_K2 for the K2 threshold, a_d for dither amplitude, w(t) for the disturbance, N_b for bank size, s_v for variation scale, one reference norm, and "regime label observable/unobservable (to whom, with source)".
- **FR1-12. User questions to put now** (orchestrator). These are not blockers for Phase 2:
  - (a) Go-ahead or no for the optional ~250-word pre-submission abstract to the Energies Editorial Office (outbound action). Earliest sensible time: after G1.
  - (b) How the multi-agent AI workflow will be described under MDPI rules.
  - (c) HIL access (U4); otherwise SIL framing is final.
  - (d) Workstation core count (U5), only if the core matrix exceeds the container budget.

## 5. Pre-registered kill / redirect rules

| ID | Trigger | Action |
|---|---|---|
| KR-1 | **G1 fails for the reconfiguration/restoration family.** No post-event configuration has directional distance > pooled IV error at σ_n = 2·10⁻³ inside the hull at ρ ≤ 0.1, or no citable premise for label latency to the local controller. | Drop "resilience/reconfiguration/restoration" from the title, abstract and claims. Keep the benchmark on families (i)–(ii). The SI link rests on safe/trustworthy/hybrid AI and voltage stability. **Report the failure.** |
| KR-2 | **G2 ceiling below Δ_K2 and the absolute floor** in a cell | No NL-positive claim is possible in that cell. The cell runs only as a predicted-null benchmark cell; its ceiling is reported as a result. |
| KR-3 | **K2 (Tier-1 first).** NL loses to, or ties, the best Tier-1 twin in every pre-registered cell | The NL contribution is killed. Tier 2 cannot rescue it. The paper reports the null with TOST. A mechanism (M1 or M2) may be credited only if its ablation CI excludes 0. |
| KR-4 | M1 on **library-modelled** regimes | Pre-registered **predicted null** against the Xu-type identifier. A positive result there triggers an audit for leakage or a budget mismatch before any claim. |
| KR-5 | Safety | Any sustained oscillation or certificate breach for a projected learner → stop and audit. Any violation by the certified architecture is reported, never filtered out. |
| KR-6 | **Time box** (deadline 15 July 2027, ≈ 30 weeks) | G1 and G2 results by **2027-02-12**. Pre-registration frozen by **2027-02-26**. Core matrix complete by **2027-04-30**; IEEE-123 runs only if this holds. Manuscript draft by **2027-05-31**. Audit, QA and FR approval by **2027-06-25**; then HOD. If G1/G2 slip past 2027-02-26, the reconfiguration family is dropped (as in KR-1) and the benchmark proceeds on families (i)–(ii). |

**What is NOT a kill:** a null K2. C-O2R survives it by design.

**The direction itself fails (FAIL → back to Phase 1) only if:**
- the AC truth cannot be validated, or
- the core matrix cannot be run within ≤ 150 CPU-h plus the workstation.

Neither is expected (A7, A8).

## 6. What may and may not be claimed

### 6.1 Allowed (maximum claim set; every number cell-scoped)
1. "We propose an evaluation protocol …" — a *proposed* protocol, never "first". **Novelty template:** "To our knowledge, based on OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison, no prior study evaluates [revisit, post-event transient and safety-during-adaptation metrics under a matched-budget rule for certified adaptive Volt/VAR]."
2. Measured results with paired 95 % CIs, including nulls, with value-of-memory ceilings that explain them physically: regime distance vs estimator error; scale-type insensitivity of the certified OFO; library sufficiency on modelled regimes.
3. "Closed-loop safety does not depend on the learner." Learner outputs are projected onto a fixed certified set. The certificate is **applied** (Picallo; Chan; Colombino), and its vertex-pair form is stated as a tool. "New" only if FR1-3 shows it is absent from those full texts.
4. If KR-3 passes in a pre-registered cell: "in cell […], the NL-derived scheduled-reset meta-prior reduced excess post-event cost by X % [CI] vs the best Tier-1 baseline". Null cells go in the same table.
5. "Exploration-free sensitivity learning in a settled Volt/VAR loop identifies the controller (−1/k), not the plant": **an instance of** Forssell and Ljung 1999.

### 6.2 Forbidden
- "First" or "novel" for any of the following:
  - continual or retention learning in voltage control (Liu 2024);
  - multiple-model or library approaches (Ma 2021, Xu 2020, Kechroud 2010);
  - estimated sensitivity in certified OFO (Picallo 2022);
  - dither, IV or persistent excitation (Amuda 2026, Gude 2025, Li TCST 2026);
  - certified multiple-model safety (Yeh 2024);
  - in-context topology adaptation (Jena 2025).
- "Exploration-free".
- "Nested learning applied to power systems for the first time".
- NL as new theory.
- "Grid-forming" in any claim.
- "Real-world regimes". Only the exogenous profiles are real; plant regimes and event schedules are synthetic and declared.
- "HIL" or "real-time validated". SIL only.
- "JCR Q1".
- "Improves resilience", unless measured on violation-minutes and post-event cost against the labelled-with-communications comparator.
- Any claim on operator-known labels without the labelled bank as comparator.
- Any theorem presented as a contribution.

### 6.3 Title (Phase 2): may now be proposed, under these constraints
1. **Outcome-neutral.** The title must stay true whether K2 is positive or null: no "improves", "outperforms" or "memory-enhanced …" as a result.
2. **Required elements:** Volt/VAR or voltage regulation; inverter-dominated or DER distribution networks; certified or safe adaptive or continual sensitivity estimation; recurring regimes; evaluation or benchmark.
3. **Forbidden terms:** "Grid-Forming", "Nested Learning", "first", "novel", "real-world", "HIL" or "real-time".
4. **"Reconfiguration", "restoration" or "resilience"** may appear only in a variant that becomes final after G1 passes. Gate 2 may approve a shortlist now. **The final title is fixed after G1 (by 2027-02-12).**
5. Keywords may include "meta learning", "safe learning", "physics-informed/hybrid AI" and "resilience of power systems" (if KR-1 passes).

## 7. Risks

| Risk | Severity | Mitigation |
|---|---|---|
| Null everywhere; the SI's "measurable improvements" wording fits weakly | High | Metrics in FR1-9; physics-explained ceilings; the Energies precedent (10.3390/en19235922); measurable safety comparisons, certified vs uncertified learners, framed as **applied** design evidence. Guest-editor reception unknown; the optional pre-submission abstract (FR1-12a) de-risks it. |
| "Constructed benchmark" criticism (synthetic plant regimes) | High | Exogenous inputs from real data (SimBench, OPSD); event rates sourced or swept; two feeders fixed in advance; G1/G2 reported. |
| Missed prior protocol or method (no Xplore; recall shown to be weak: Xu 2020 surfaced only after ~100 queries) | Medium–High | FR1-2 Xplore and mdpi.com searches before submission; conservative wording (§6). |
| The restoration label-latency premise is rejected by reviewers | Medium | KR-1 fallback; the labelled-with-communications comparator; claims restricted to the stated latency. |
| Run-matrix inflation | Medium | ≤ 150 CPU-h core freeze; Tier 2 supplementary only. |
| Chan/Colombino full texts subsume the vertex-pair form | Low | The certificate is a tool in any case. |
| Simulation-only vs the SI's HIL emphasis | Medium | SIL co-simulation, labelled; disclosed as a limitation (I-002, I-009). |
| MDPI AI-disclosure burden | Medium | FR1-10 from now on; user question FR1-12b. |
| Schedule (≈ 30 weeks) | Medium | KR-6 dates; the IEEE-123 stretch case is dropped first. |

## 8. HOD status

**PENDING HOD APPROVAL.** This decision is the Final Researcher's internal Gate 1 decision only. No HOD approval has been given, simulated or implied.

---

## Sources consulted (verification status)

- **Crossref API:** 10.1109/tpwrs.2019.2948138, 10.1109/tsg.2024.3383804, 10.1109/tpwrs.2026.3708892, 10.3390/en19235922 (with abstract), 10.1109/tsg.2020.3023307, 10.1109/cdc57313.2025.11312302 and 10.3390/en12152926. All VERIFIED (title, venue, date, authors). 10.1109/cdc40024.2019.9029953 was rate-limited (HTTP 429) and was not re-checked by me; it is A3-verified.
- **OpenAlex abstracts:** Xu 2020, Yeh 2024, Amuda 2026 (read).
- **arXiv API:** 2503.24151 (VERIFIED).
- **Re-runs:** `pilot_code/a5g1/regimes.py` and `checks2.py` (unchanged copies; `a5` was copied to `a5p1` to satisfy their relative import); my own `frg1/fr_check.py`. All are in `/tmp/claude-0/s/127954732872/scratchpad/frg1/`.
- **Project files:** as listed in §2.1.
