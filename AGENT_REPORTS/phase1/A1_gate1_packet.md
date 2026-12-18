# A1 — Gate 1 packet: gap matrix, entry-condition compliance, decision matrix and recommendation

| Field | Value |
|---|---|
| Agent | A1, Principal Research Scientist (Gate 1 packet lead) |
| Phase | 1 (Research Discovery and Novelty Investigation) |
| Date | 2026-12-18 |
| Deliverable | FR §7 item 4 (A1 part of the Gate 1 packet): gap matrices, compliance with FR §7 items 1–7, decision matrix, recommendation, open disagreements |
| Status | **COMPLETE.** This is a recommendation to the Final Researcher, not a decision. **No title is proposed.** |

**Tags.** [FACT] has a verified or measured source (report and section given). [ANALYSIS] is my reasoning. [HYPOTHESIS] is untested.

**Coverage (D-006).** All novelty statements rest on OpenAlex, Crossref, arXiv and Semantic Scholar searches by A4 (no IEEE Xplore). Competitors are compared at abstract level. "Not found" means "not found in those indexes".

**Inputs read in full:** `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, the four Phase 1 reports (A4, A5, A7, A8), I-013 and I-020…I-025, D-004…D-006, FR §4 and §7.
**Inputs read in part:** A4 Phase 0 §O2/§4.3/§5, `gate0/A4_gate0_review.md` (E-A4-2/3, K2, K7), `gate0/RD_gate0_recommendations.md` (R3–R5).
**Checks:** every number below was compared with the source report's own table, not with the tracker summaries. §6 lists four discrepancies.

---

## 0. Summary

1. **None of the three candidates survives Phase 1 unchanged.**
   - **C-A:** "exploration-free" is falsified (A5 K0-1, I-020).
   - **C-B:** novelty is low and the only validated GFM case has 3.6 % share (A4 §3.5; A8 §3.4; I-025).
   - **C-C:** the base architecture is published (Picallo et al. 2022; I-023), and its estimand barely moves under real profiles (A7 §3.2).
2. **The evidence supports a merged candidate, C-AC.** C-AC keeps C-A's control setting (feeder Volt/VAR under recurring regimes) and adopts C-C's architecture:
   - a probing-light, keyed multi-rate sensitivity estimator;
   - a fixed controller with a weight-independent certificate (A5 Thm C-2);
   - the O2 retention protocol as a named co-contribution, so that a null K2 remains reportable.
3. **A second reformulation, C-O2, is viable:** the evaluation protocol on its own, with NL as one of the evaluated methods.
4. **Decision matrix (§3):** C-AC 3.53, C-O2 3.45, C-A 3.10, C-C 3.10, C-B 2.00.
   - The split into tiers holds under all six weight variations tried: {C-AC, C-O2} > {C-A, C-C} > C-B.
   - The order of C-AC and C-O2 flips under risk-averse weights, so they are within scoring noise of each other.
5. **Recommendation:** **primary C-AC; backup C-O2.** C-O2 is also the pre-registered outcome of C-AC if K2 is null.
   - C-A is not an independent backup: it shares the M1 + M2 hypothesis (I-023), and its model-free form needs exploration (A5 K0-5).
   - C-B is parked, with explicit reactivation conditions (§4.4).
6. **New risk found while assembling this packet** [ANALYSIS, §1.4 item 5]. The certificate and the memory pull in opposite directions.
   - The certified ball must be *larger* than the spread of regimes in the sensitivity.
   - Memory pays only if that spread is *larger* than the estimator's error.
   - On A5's `case33bw` numbers the usable window is narrow, roughly 8–13 % of ‖X‖₂ at ρ = 0.05. It must be measured first.

---

## 1. Research gap matrices (directive format)

The NL-specific mechanisms are as defined by A4 (§1, E-A4-2):
- **M1:** keyed slow memory with label-free retrieval;
- **M2:** meta-learned prior for the fast level;
- **M0:** period separation alone, which is *not* NL-specific.

### 1.1 C-A: probing-light multi-rate continual Volt/VAR policy + evaluation protocol (O5 + O2)

| # | Item | Content |
|---|---|---|
| 1 | Known | Local Volt/VAR with bounded slopes is stable (L̄‖X‖₂ < 1; A5 Lemma A-1). Meta-learning for topology change and policy adaptation exist. Exploration-free identification of X in a settled loop is impossible: LS converges to −1/k (−2.273 against a true 0.570), with 432–551 % error (A5 Table P1, static, no dither). |
| 2 | Studies | Zhao et al. TPWRS 2023 (10.1109/tpwrs.2023.3309536); Ge et al. TSTE 2025 (10.1109/tste.2025.3566469); Xu et al. KDD 2024 (10.1145/3637528.3671790); Feng, Shi, Deka 2026 (arXiv 2602.10355); Feng et al. TCNS 2023 (10.1109/tcns.2023.3338240); Peng et al. TSTE 2026 (10.1109/tste.2026.3736612); Yuan, Alduaij, Weng TSG 2026 (10.1109/tsg.2026.3737797). |
| 3 | Unresolved | Retention versus revision of a Volt/VAR policy over *recurring* regimes. Searches S16, S21, S41 and S42 returned 0 hits in OpenAlex and arXiv (A4 §5). |
| 4 | Why it matters | Regimes recur. At 15-min updates, a 1-day-memory learner has forgotten the regime at 63–91 % of returns (A7 §0.3, "≥2 d" shares). |
| 5 | Why not solved | Prior work trains offline (meta-RL, prototypes, TD3), or adapts once to a new topology without a retention test. A Volt/VAR-specific reason [ANALYSIS]: the closed loop hides the plant (A5 K0-1/K0-5), so a model-free policy learner must explore, and utilities resist that (N4-15's objection). |
| 6 | Opportunity | A policy learner with M1 + M2, dither ≤ ±10 % q̄ plus an IV learning signal, and a Lipschitz policy class. |
| 7 | Validation | `case33bw` with an AC truth (pandapower), and SimBench LV-rural1/MV-rural with a declared PV scaling (A7 I-b). Exogenous inputs: real 2016 SimBench and OPSD household profiles. Plant regimes: synthetic topology, tap and PV-penetration events. Statistics: ≥ 10 seeds, K2 as in A4 §2.2 plus IV-RLS. CPU only. **Weak point:** by A5 K0-5, a model-free policy cannot learn ∂J/∂θ without parameter perturbation. A model-based C-A must estimate X first, which turns it into C-AC [ANALYSIS]. |

### 1.2 C-B: multi-rate adaptive GFM inertia/damping (O1 + O2)

| # | Item | Content |
|---|---|---|
| 1 | Known | Multi-time-scale certified learned PI for GFM. Passivity loss under time-varying inertia. Certified controller banks with online switching. Online neural inertia adaptation projected onto a screened set. An energy certificate holds if Ṁ ⪯ 2(D − εI), on the reduced model only (A5 Lemma B-1). |
| 2 | Studies | C4-17 (10.1109/tcst.2026.3692709); N4-03 (10.1109/naps73692.2026.11800014); N4-05 (10.1109/tpwrs.2024.3523262); N4-01 (10.1109/oajpe.2025.3556142); Derbas et al. 2026 (10.1109/access.2026.3761341); Afshar and Farasat 2025 (10.1109/tste.2025.3628563); N4-06 (10.1109/tsg.2025.3650436, with HIL). |
| 3 | Unresolved | Only retention over recurring inertia regimes is absent from the abstracts. C4-17 and N4-03 are unread in full (D-006). |
| 4 | Why it matters | Low-inertia operation is central to the SI title and a TSG staple. |
| 5 | Why not solved | [ANALYSIS] It may not need solving: the inertia regime is often *known* from unit commitment, so a commitment-indexed bank is a realistic baseline (A4 §3.2 K2). |
| 6 | Opportunity | An M1 + M2 learner for M_v and D_v inside a rate-limited certified set. |
| 7 | Validation | **Not ready.** The only validated case is Kundur + REGF1 at 3.6 % share (A8 §3.1–3.3). At 25 % share every default ANDES GFM model is unstable (0.63–1.19 Hz mode; A8 §3.4). There are no real frequency or inertia data (A7 §0.5). Compute is about 44 CPU-h at 10 ms and 330 CPU-h at 1 ms (A8 §5). The K3 certificate covers the reduced model only. |

### 1.3 C-C: keyed multi-rate estimator feeding a fixed certified controller (RD R4)

| # | Item | Content |
|---|---|---|
| 1 | Known | RLS-estimated sensitivity inside certified OFO; MFF-RLS and layered RLS; IMM/MMAE label-free regime inference; concurrent learning; meta-learned adaptive control. |
| 2 | Studies | Picallo et al. EPSR 2022 (10.1016/j.epsr.2022.108405); Li et al. TCST 2025 (10.1109/tcst.2025.3643507); Nowak et al. TPWRS 2020 (10.1109/tpwrs.2020.2998097); Wang et al. TPWRS 2024 (10.1109/tpwrs.2024.3369632); Blom and Bar-Shalom 1988 (10.1109/9.1299); Fraccaroli et al. 2015 (10.1109/cdc.2015.7402726); Chowdhary and Johnson 2010 (10.1109/CDC.2010.5717148); Richards et al. 2021 (arXiv 2103.04490); O'Connell et al. 2022 (10.1126/scirobotics.abm6597). |
| 3 | Unresolved | Whether keyed memory plus a meta-prior beats IMM, IV-RLS and concurrent learning at a matched budget on recurring grid regimes. Not found: S14 1 hit, S36 2, S37 0, none relevant (A4 §4.5). |
| 4 | Why it matters | Sensitivity errors cost optimality, not stability (A5 Thm C-2). The value of learning is efficiency on revisits. |
| 5 | Why not solved | Classical banks quantise regimes. Forgetting factors cannot retrieve. With real profiles the estimand hardly varies (dV/dQ p95/p5 = 1.010 LV, 1.023 MV; A7 §3.2), so nobody had a reason to remember. |
| 6 | Opportunity | M1 + M2 inside the estimator, a projected certificate, and a secondary inertia instance. |
| 7 | Validation | Ground-truth estimation error is measurable. IV error at 24 h is 16 % at a = 0.05 and 8.2 % at a = 0.10 (A5 §3.3). The inertia instance has no data and no GFM case, so it is not feasible now. |

### 1.4 C-AC (merged): certified continual Volt/VAR with a keyed multi-rate sensitivity estimator, evaluated with the O2 protocol

**What changes relative to C-C:**
- a single task family (feeder Volt/VAR); the inertia instance is dropped;
- the closed-loop revisit cost J_rev^V and the mixture cost J_mix are primary, and the estimation error E_rev is secondary;
- O2 is a named co-contribution;
- the regime set is pre-registered with both discrete regimes (topology) and continuous regimes (PV penetration, loading).

**What it takes from C-A:** the setting, the recurrence data and the search gap (S16, S41, S42 = 0).

| # | Item | Content |
|---|---|---|
| 1 | Known | Everything in 1.1 row 1 and 1.3 row 1. In particular, "estimated sensitivity feeding a certified controller" is **already done** (Picallo 2022) and must be cited as the base. |
| 2 | Studies | Those in 1.1 and 1.3, especially Picallo 2022, Feng–Shi–Deka 2026, Blom and Bar-Shalom 1988 and Zhao 2023 (DOIs above). |
| 3 | Unresolved | (a) Whether M1 + M2 reduce revisit cost and mixture cost against IV-RLS, IMM, a learned-ID bank and Feng–Shi–Deka at a matched budget, with stability certified independently of the learner. (b) A grid-control retention protocol: no grid-control CL protocol with revisits, revision latency and safety-during-adaptation accounting was found (A4 Phase 0 §4.3). |
| 4 | Why it matters | It gives a falsifiable answer to whether NL-style memory adds anything to classical adaptive estimation for DER voltage control, with safety that cannot depend on the answer. |
| 5 | Why not solved | As in 1.1 row 5 and 1.3 row 5. In addition, no published evaluation pairs revisit metrics with a matched-budget classical memory baseline (A4 §4.5, methodological MEDIUM, absence-based). |
| 6 | Opportunity | See the list below the table. |
| 7 | Validation | See the list below the table. |

**Row 6, opportunity:**
- Dither ≤ ±10 % q̄ with an IV signal (A5 §6.1).
- A joint implicit multi-level update (A5 §4.5; I-021).
- Projection of the estimate onto B(X₀, r) and a fixed projected OFO (A5 Thm C-2). The local-droop baselines are certified by Lemma A-1.
- The O2 metrics J_rev, T_ε, J_mix, J_ss and violations during adaptation (A4 §1).

**Row 7, validation:**
- **Feeders:** `case33bw` with an AC truth, and one SimBench feeder with a declared PV scaling. IEEE-123 availability in pandapower was **not checked** by any Phase 1 agent.
- **Inputs:** real SimBench and OPSD profiles. OPSD households are needed for returns after ≥ 90 days, because the SimBench feeders have 0 (§6, D1).
- **Regimes:** synthetic estimand regimes, declared as such (A7 §6).
- **Statistics:** ≥ 10 seeds, paired bootstrap CIs, δ = 15 % (proposed).
- **Compute:** CPU only. A7's AC sweep took about 8–9 min per 17.6k power flows.

**Pre-check 5, to run before any K2 run [ANALYSIS; my arithmetic on A5's numbers].** The estimand-regime distance d between regimes must fall inside a window:
- **Lower bound:** d must exceed the estimator error, or there is nothing to remember. The IV error is about 8–16 % at 24 h, a = 0.05–0.10.
- **Upper bound:** d must fit inside one certified ball, with room left for the loading drift. With r < 22 % at ρ = 0.05 and the 8.8 % loading drift, that leaves d up to about 13 %. Above that, per-regime (keyed) balls are needed, and a retrieval error then puts the projection in the wrong ball, which breaks (B2).
- **Caveats:** the two errors are measured in different norms (Frobenius versus spectral), so the window is indicative only. If X₀ is LinDistFlow rather than AC-nominal, the extra 6.6–15.3 % model error closes the window.
- **Way out:** a larger ρ widens the window (ρ = 0.1 gives r < 31 %) at an optimality cost.
- **If no regime set lands inside the window, K2 is uninformative by construction.**

### 1.5 C-O2: the evaluation-protocol contribution alone

| # | Item | Content |
|---|---|---|
| 1 | Known | CL protocols exist for grid *classification* (N4-23, arXiv 2511.05420) and steady-state surrogates (N4-22, 10.1109/access.2026.3704935). Grid RL benchmarks have no regime-revisit protocol (N4-25, partially verified). N4-13 frames shift across time scales but evaluates final quality only. |
| 2 | Studies | As in row 1, plus A4 Phase 0 §4.3 (13 searches). |
| 3 | Unresolved | A grid-control protocol with real-anchored recurring regimes, revisit and mixture metrics, a matched-budget rule and safety during adaptation. |
| 4 | Why it matters | Without it, "continual" or "adaptive" controller claims, including C4-17-type ones, are not falsifiable against MFF-RLS or banks. |
| 5 | Why not solved | Benchmarks use i.i.d. scenario draws or a single horizon. The distinction between knowledge to retain (physics) and knowledge to revise (operating point) is not formalised. |
| 6 | Opportunity | See the list below the table. |
| 7 | Validation | Same tooling as C-AC. No dependence on any method winning. |

**Row 6, opportunity:**
- Regime generators driven by A7's measured statistics: dwell, revisit gaps, persistence (A7 §6.5).
- The O2 metrics and a K0 excitation audit as a reported quantity.
- Baseline results for the classical and NL learners on Volt/VAR.
- Open code.

**Risk:** acceptance of a protocol-only paper at TSG is unverified (A4 Phase 0 O2; TSG scope unread, I-003).

---

## 2. Entry-condition compliance (FR §7 items 1–7)

| # | Condition | Status | Evidence |
|---|---|---|---|
| 1 | Errata binding; A9 glossary | **Met** | All four reports use τ_ℓ, C_ℓ and η_ℓ, and none cites superseded text. A5 writes retention as β_ℓ (= NL α_t) and states the mapping (A5 §1). **FR-E1 itself needs amending** (see item 7). |
| 2 | (b)1–(b)3 closed or waived in writing | **Met (by waiver)** | D-006: the user waived U1–U3. Its consequences bind all novelty wording. |
| 3 | Xplore search per candidate with query strings and hit counts | **Partly met** | The Xplore part is waived (D-006, U3). Substitute: A4 §5 records 50 queries (S01–S50) with OpenAlex, arXiv, Semantic Scholar and Crossref counts. Semantic Scholar was rate-limited on most queries. There are no queries yet for the C-O2 angle beyond A4 Phase 0 §4.3. |
| 4 | Gate 1 packet: one falsifiable NL hypothesis per candidate with K0/K2/K3; MFF-RLS, NLMS/regime bank and oracle bank | **Met, with two gaps** | H-A, H-B and H-C have K0/K2/K3 and the mandatory baselines (A4 §2–§4), plus IMM, concurrent learning and meta-adaptive baselines. This file is the A1 part. **Gap (i):** the thresholds marked *(proposed)* (δ = 15 %, W = 2 h, ε = 10 %, the K0 caps, the 50 % K3 cap) are not ratified by A5 or A7. **Gap (ii):** IV-RLS with dither, which A5 requires (§6.2, I-020), is missing from A4's K2 baseline lists. |
| 5 | Real data with recurring regimes quantified, or a synthetic declaration | **Met** | A7 §3 (10 series, recurrence metrics) and §6 (the synthetic declaration). Two limits: no bootstrap CIs on the recurrence statistics (A7 §9), and one summary number overstated (§6, D1). |
| 6 | One validated GFM case (parameters, fine step); IEEE-39 crash diagnosed | **Met formally, partly met in substance** | Kundur + REGF1 at bus 7: EIG stable; step-converged at 10 ms for frequency metrics and at 1 ms for power peaks (A8 §3). The I-014 root cause is found and a workaround validated (A8 §1). But the share is 3.6 %, which A8 calls too weak for inertia adaptation, and the 25 % share case is unstable (I-025). No published reference response was available to validate against. |
| 7 | Stability guards follow FR-E1 | **Met; FR-E1 superseded** | A5 §4.5 shows that per-level FR-E1 fails when levels fire together (spectral radius 1.92) and adopts a **joint implicit update**. Stacked stability remains conjecture K3-L. FR should amend FR-E1 (I-021). |

Item 8 (tracker and approval-gate updates) is the orchestrator's administrative task and is not assessed here.

---

## 3. Decision matrix

**Criteria and weights (stated before scoring; total 100).** Each criterion is scored 1–5, with 5 the most favourable.

| Criterion | Weight | What 5 means |
|---|---|---|
| Significance | 10 | Large practical problem, and the gap matters if solved |
| Novelty evidence | 15 | Clear search gap; no close abstract-level competitor |
| K3 provability | 10 | Weight-independent certificate provable in Phase 3 under realistic assumptions |
| K0 identifiability | 10 | Measured identifiability at an acceptable probing cost |
| Data realism | 10 | Real data drive the regimes the hypothesis needs |
| Simulator readiness | 10 | Validated case exists for the claim |
| Compute | 5 | Container or modest workstation CPU |
| TSG scope fit | 10 | Typical TSG regular-paper subject. The TSG scope list is unread (I-003), so this is judged from topic alone. |
| 10-page fit | 5 | One task family, one theorem, one protocol |
| K2-null exposure | 15 | Null K2 unlikely, **or** the paper keeps most of its value if K2 is null |

**Scores**

| Criterion (w) | C-A | C-B | C-C | **C-AC** | C-O2 |
|---|---|---|---|---|---|
| Significance (10) | 3 | 4 | 3 | 3 | 3 |
| Novelty (15) | 3 | 1 | 2 | 2.5 | 3 |
| K3 (10) | 4 | 2 | 5 | 5 | 4 |
| K0 (10) | 2 | 2 | 4 | 4 | 4 |
| Data (10) | 3 | 1 | 2 | 2.5 | 3 |
| Simulator (10) | 4 | 2 | 4 | 4 | 4 |
| Compute (5) | 4 | 2 | 5 | 5 | 4 |
| TSG fit (10) | 4 | 4 | 3 | 4 | 2 |
| 10 pages (5) | 3 | 2 | 3 | 4 | 4 |
| K2-null exposure (15) | 2 | 1 | 2 | 3 | 4 |
| **Weighted (/5)** | **3.10** | **2.00** | **3.10** | **3.53** | **3.45** |

**Rationale for the scores** (evidence in §1):

**C-A**
- Novelty 3: A4 rates it conceptually MEDIUM, the clearest search gap.
- K0 2: exploration-free is falsified, and the model-free form needs exploration (A5 K0-5).
- K3 4: Lemma A-1 is clean but conservative, and the A4 50 % cap is untested.
- K2-null exposure 2: A4 names Feng–Shi–Deka, the learned-ID bank and tuned droop as the likely winners.

**C-B**
- Novelty 1: C4-17, N4-03, N4-05 and Derbas together cover the idea.
- Data 1: there are no frequency or inertia data.
- Simulator 2: only the 3.6 % share case is validated.
- K3 2: the reduction gap.
- Compute 2: 44–330 CPU-h.
- K2-null exposure 1: the commitment-indexed bank is realistic, and nothing is left if K2 is null.

**C-C**
- Novelty 2: the base is ALREADY DONE.
- K3 5: Thm C-2 has an exact margin.
- Data 2: A7 rates it the weakest data position.
- TSG fit 3: a partial K2 kill turns it into an estimation paper.

**C-AC**
- It has C-C's K0 and K3.
- Novelty 2.5: C-C's base plus C-A's Volt/VAR retention gap; it is not higher, because the base is published.
- TSG fit 4 and 10 pages 4: one task family.
- K2-null exposure 3: the same null probability as C-C, but O2 and the certified architecture carry the paper if K2 is null.

**C-O2**
- K2-null exposure 4: the paper does not need NL to win.
- TSG fit 2: acceptance of a protocol-only paper is unverified.
- Novelty 3: methodological MEDIUM, absence-based.

**Sensitivity check** (weighted score /5; the top candidate in each row is in bold)

| Variant | Weight change | C-A | C-B | C-C | C-AC | C-O2 |
|---|---|---|---|---|---|---|
| Base | — | 3.10 | 2.00 | 3.10 | **3.53** | 3.45 |
| W1 Novelty-heavy | Novelty 25, K2-null 5 | 3.20 | 2.00 | 3.10 | **3.48** | 3.35 |
| W2 Venue-heavy | TSG 20, K2-null 5 | 3.30 | 2.30 | 3.20 | **3.63** | 3.25 |
| W3 SI/significance-heavy | Significance 20, Data 5, Simulator 5 | 3.05 | 2.25 | 3.10 | **3.50** | 3.40 |
| W4 Risk-averse | K2-null 30, Novelty 5, Significance 5 | 2.95 | 1.85 | 3.05 | 3.58 | **3.60** |
| W5 Equal weights | 10 each | 3.20 | 2.10 | 3.30 | **3.70** | 3.50 |
| W6 C-B optimistic | Base weights; C-B simulator 2 → 4 (validated high-share case + HIL) | — | 2.20 | — | — | — |

**Reading [ANALYSIS]:**
- The tier order {C-AC, C-O2} > {C-A, C-C} > C-B is stable under every variant.
- C-B stays last even under W6, because its novelty and K2 scores do not depend on simulator work.
- C-AC and C-O2 differ by 0.075 in the base case. A one-point change in any criterion of weight ≥ 10 flips them.
- **The choice between them is therefore not decided by the matrix.** It is decided by containment: C-AC contains C-O2 as its co-contribution and as its null-result fallback, while C-O2 gives up the control contribution from the start.

---

## 4. Recommendation to the Final Researcher

### 4.1 Primary: C-AC

**Pre-registered order of work** (cheapest decisive test first; RD R2 Tier 2):

1. **Ratify the thresholds** (§2, gap i) and add **IV-RLS with dither** as a mandatory K2 baseline (gap ii).
2. **Regime-window audit:** measure the AC sensitivity distance between the planned synthetic regimes and compare it with the IV error and with r (§1.4, pre-check 5).
   - **Kill or redirect** if no regime set lies in the window at ρ ≤ 0.1.
   - Also run the AC dV/dQ variation on the chosen SimBench feeder with real profiles. This reconciles A5's 8.8 % with A7's 1.0–2.3 % (§5, item 4).
3. **K0 on the AC plant:** IV error per regime visit against dither amplitude. The pilot so far is LinDistFlow only (A5-P1-5).
4. **K2 pilot:** ≥ 5 seeds, matched budget. Methods: M1 and M2 ablations; IV-RLS, MFF-RLS, IMM bank, learned-ID bank and oracle-ID bank; nominal X₀; Feng–Shi–Deka.
   - Then go to ≥ 10 seeds only if the pilot effect is ≥ δ.
5. **K3:** write out Thm C-2 in full. K3-L (the stacked learner) is optional, because closed-loop stability does not need it (A5 §4.5).

**Pre-stated expectation (honest).** NL can win only on continuous and mixture regimes (J_mix), where banks have to quantise (A7 silhouette 0.16–0.29; A4 §2.3). On discrete topology regimes, IMM, the learned-ID bank and Feng–Shi–Deka are expected to win. The paper must report both outcomes.

### 4.2 Backup: C-O2

C-O2 is activated if step 2 or step 3 kills C-AC, or if K2 is null. It reuses all of C-AC's code. Its classical and NL learners become *evaluated methods*, not the contribution.

### 4.3 Failure mode if K2 is null

The paper becomes a rigorous benchmark and negative result, built from four parts:
- **(i)** a retention protocol anchored on measured regime recurrence;
- **(ii)** a matched-budget finding that keyed multi-rate memory does not beat IV-RLS, IMM or banks on recurring feeder regimes, with the regime window and the CIs reported;
- **(iii)** a certified architecture showing that safety never depended on the learner;
- **(iv)** a K0 demonstration that exploration-free sensitivity learning in settled Volt/VAR returns the controller, not the plant. This is a known closed-loop identification principle (Forssell and Ljung 1999), applied to Volt/VAR; it is not new theory.

**Caveats:**
- The user values honest null reporting, and the plan is designed for it (A4 Gate 0 row 13).
- **Whether TSG would accept it is uncertain.** That is unverified, and A4 open question 4 / K7 is unanswered.
- The user should decide now whether a null outcome stays at TSG or goes to another venue. D-004 fixes TSG, so a change would need a new decision.

### 4.4 Not recommended

**C-A as stated.** Its model-free form is not identifiable without exploration, and its model-based form *is* C-AC. It shares C-AC's K2 hypothesis, so it is not an independent backup.

**C-B: parked.** It is eligible again only if all four of the following hold:
- C4-17 and N4-03 full texts leave a retention gap;
- a sourced high-share or microgrid GFM parameter set is validated by EIG and at 1 ms;
- the operator-known commitment label is shown not to make the bank sufficient;
- the user confirms HIL access or accepts a simulation-only evidence bar against N4-06.

---

## 5. Open disagreements (stated fairly)

| # | Issue | Side A and evidence | Side B and evidence | Status / my reading |
|---|---|---|---|---|
| 1 | **I-013 direction** | **A4 (Phase 0):** O5 + O2 primary. Clearest search gap; cheap QS compute; O1 overlaps C4-17 and others. | **RD (Phase 0):** D2 (GFM) primary. Matches the SI title "grid-forming"; low inertia is high-impact. RD later demoted D2 to a conditional backup (R3, E-RD-3) and proposed the model-layer option (R4). | **Largely converged.** Neither original primary survives: O5 lost "exploration-free" (I-020); D2 lost novelty (I-010, I-023) and feasibility (I-025). **The residual disagreement is weighting:** SI grid-forming fit versus TSG evidence and feasibility. Under W3 (significance-heavy), C-B still ranks last. Proposed resolution: C-AC, with C-B parked under the conditions in §4.4. RD may still argue that SI-title fit deserves more weight; the venue is now TSG (D-004). |
| 2 | Where the learner sits | **A4 (C-A):** in the policy. Higher conceptual novelty (MEDIUM against LOW). | **RD R4, A5:** in the estimator. K0 is measurable against ground truth, and the certificate is exact (A5 §5). | Evidence favours the estimator (A5 K0-5). **Cost:** under Thm C-2 learning cannot be needed for stability (A5-P1-4), so the contribution rests on K2 alone. |
| 3 | Is C-C a strong position? | **A4 and A5:** the cheapest and most decisive test, and the cleanest proof. | **A7:** the weakest data position; the estimand barely varies under real profiles. | **Both are true, on different axes.** C-AC accepts synthetic estimand regimes, declared, and adds the regime-window audit. |
| 4 | Size of natural estimand drift | **A5:** the `case33bw` AC sensitivity changes by 8.8 % of ‖X‖ between half and full load (spectral norm, 6 inverter buses, heavily loaded, V_min 0.913). | **A7:** the remote-bus dV/dQ on SimBench with real 2016 profiles varies by 1.0 % (LV) and 2.3 % (MV) between p5 and p95 (scalar, lightly stressed). | **Not a contradiction:** different feeders, stress levels, norms and load ranges. But the C-AC design depends on which applies. Resolve with step 2 of §4.1 on the chosen testbed. |
| 5 | Is FR §7 item 6 met for C-B? | **Formally yes:** one case validated with parameters and a fine step (A8 §3). | **A8 itself:** 3.6 % share is "too weak a GFM presence" to evaluate adaptation; 25 % is unstable. | Met formally, not in substance (§2). The FR should state which reading applies. |
| 6 | Unratified thresholds | **A4:** proposes δ = 15 %, W = 2 h, ε = 10 %, the K0 caps and the 50 % K3 cap. | A5 and A7 have not responded. A5's numbers imply that 24-h windows at a ≥ 0.05 meet A4's C-C K0 cap of 20 %. | Open. Ratify at Gate 1. |

---

## 6. Number checks against source reports (discrepancies found)

| ID | Statement | Source check | Correction |
|---|---|---|---|
| D1 | A7 §0.1 and I-022: "3–6 of the 6 return after ≥90 days" | A7 §3.1 table: SimBench LV-rural1 = **0** and MV-rural = **0** (one year of data; maximum gaps 43 and 80 d). Range over all 10 series: 0–6. | "3–6 in 8 of 10 series; 0 in two one-year SimBench feeders". This matters because SimBench is the recommended C-A/C-AC testbed, so seasonal returns need the OPSD household data. |
| D2 | I-020: "±5–10 % dither + IV: 3–10 % error over 3 days" | A5 Table P1: true for natural-variation scale s ≤ 1 (2.9–9.9 %). At s = 4: 13.2–31.6 %. | Add "at s ≤ 1; 13–32 % at s = 4". |
| D3 | A4 §4.2 C-C K3: "A5's radius at ρ = 0.01 (20 %) exceeds the 8.8 % loading-driven variation" | Thm C-2 needs **2r < δ*(ρ)**, so r < 10 % at ρ = 0.01. The ball must also absorb the LinDistFlow-to-AC error (6.6–15.3 %). A5 itself gives ρ = 0.05 (r < 22 %) as the working point. | Use ρ ≥ 0.05 and the factor 2 in the C-C/C-AC K3 test. |
| D4 | A4 K2 baseline lists for H-A and H-C | IV-RLS with dither is absent, although A5 §6.2 requires it (direct RLS is biased in closed loop). | Add IV-RLS to the mandatory K2 list (§2, gap ii). |

Numbers re-confirmed with no discrepancy:
- −2.273 vs 0.570 (A5 §3.3);
- 63–91 % forgotten at return (A7 §3.1, "≥2 d" shares);
- silhouette 0.16–0.29 at K = 6;
- δ*(ρ) = 4.6 %, 20 % and 44 % of ‖X‖₂ for ρ = 0, 0.01 and 0.05;
- spectral radius 1.92 for per-level FR-E1 (A5 §4.5);
- 44 and 330 CPU-h, and about 1.5× parallel throughput (A8 §5);
- 3.6 % and 25 % shares; the 0.63 Hz and 1.19 Hz modes (A8 §3.4).

---

## Issues identified
1. **Certificate–memory tension (new, Major, C-AC/C-C).** The certified ball must contain all regimes, while memory needs regimes separated by more than the estimator error. Keyed balls break the certificate's assumption (B2) when retrieval is wrong. Proposed fix: the pre-check in §1.4 and §4.1 step 2.
2. **FR-E1 needs amending** to a joint implicit update for levels that fire together (I-021).
3. **D1–D4** (§6) should be entered as errata to I-020, I-022 and the A4 report.
4. **A shared hypothesis across all candidates** (I-023). A null K2 on C-AC is evidence against C-A and C-C too. That is why the backup is C-O2 and not C-A.

## Open questions
1. **User:**
   - If K2 is null, does the paper stay at TSG (D-004), or may the venue change?
   - Is ±10 % q̄ dither acceptable, and is ±20 % acceptable if fast-level tracking needs it (A5 §3.5)?
2. **FR:** is FR §7 item 6 read formally or substantively (§5, item 5)?
3. **A5 and A7:** please ratify or amend A4's *(proposed)* thresholds.
4. **A7 and A8:** is IEEE-123 (or another larger feeder) available in pandapower or SimBench for the scale case?
5. **Still open from Gate 0:** U4 (HIL), U5 (workstation), U6 (licence) and U7 (IEEE AI, scope and data policy).

## What I could not do
- I ran no experiments. The regime window in §1.4 is arithmetic on A5's pilot numbers, not a simulation, and it mixes Frobenius and spectral norms.
- I ran no new literature searches. Novelty rests on A4's 50 queries (no IEEE Xplore, D-006), with abstract-level comparison only.
- I did not read the other Phase 0 reports beyond the sections listed in the header.
- The decision-matrix scores and weights are my judgement. The sensitivity table shows which conclusions do not depend on them.

## Sources consulted
| Source | Status |
|---|---|
| Crossref API (User-Agent `research-client/1.0`, 2026-12-18): 10.1016/j.epsr.2022.108405 (Picallo et al., EPSR 2022); 10.1109/tpwrs.2024.3523262 (Feng et al., TPWRS 2025); 10.1109/tcst.2026.3692709 (Alduaij et al., TCST 2026); 10.1109/9.1299 (Blom and Bar-Shalom, TAC 1988); 10.1109/tpwrs.2023.3309536 (Zhao et al., TPWRS 2023) | **VERIFIED by A1**: title, venue, year and first author match |
| arXiv API: 2602.10355 (Feng, Shi, Deka) | **VERIFIED by A1** (title) |
| All other DOIs and arXiv IDs in §1 | VERIFIED by A4 (Phase 1 §Sources) or A4 Phase 0 (N4-xx table). Not re-checked by A1. N4-25 is only PARTIALLY VERIFIED (OpenAlex). |
| Forssell and Ljung 1999 (10.1016/S0005-1098(99)00022-9) | VERIFIED by A5 (Crossref). Not re-checked by A1. |
| Project files | `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, `ISSUE_TRACKER.md`, `DECISION_LOG.md`, `phase0/FR_gate0_decision.md`, `phase1/A4_…`, `A5_…`, `A7_…`, `A8_…` (all in full); `phase0/A4_research_opportunities.md` (§O2, §4.3, §5); `phase0/gate0/A4_gate0_review.md`; `phase0/gate0/RD_gate0_recommendations.md` (R3–R5) |
