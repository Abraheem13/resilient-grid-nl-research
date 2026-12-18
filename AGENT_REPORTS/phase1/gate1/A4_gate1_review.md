# A4 — Gate 1 review: novelty of C-AC, restated hypothesis, errata response

| Field | Value |
|---|---|
| Agent | A4, Research Gap and Novelty Scientist |
| Date | 2026-12-18 |
| Reviews | `A1_gate1_packet.md` (primary C-AC, backup C-O2) |
| Status | **COMPLETE.** Novelty rests on OpenAlex, Crossref, arXiv and (mostly rate-limited) Semantic Scholar only. No IEEE Xplore (D-006). Comparisons are at abstract level. |

**Verdict: APPROVE WITH CONDITIONS, as a kill-test programme (§4), not as a committed method paper.** The conceptual novelty of C-AC is **LOW**. Every component of C-AC is published. What remains open (at abstract level) is only the *conjunction* of its parts, and A7's pilot suggests that the realistic regimes may give memory nothing to do. C-O2 is the more likely final form.

## 1. Scope

**Read:**
- the briefs, `GATE1_INSTRUCTIONS.md` and the A1 packet, in full;
- my own Phase 1 report;
- A5 §3.3 (Table P1), §4.3 (Thm C-2, B4) and §0;
- the RD, A10 and A7 Gate 1 reviews (close-work tables, pilot table, verdicts);
- I-020 … I-027.

**Re-checked against source:**
- D3: A5 (B4) requires 2r < δ*(ρ), so D3 is **confirmed**.
- D2: A5 Table P1 gives IV error 2.9–9.9 % at s ≤ 1 and 13.2–31.6 % at s = 4, so D2 is **confirmed**.
- 24-h IV error: 0.16 at a = 0.05 and 0.082 at a = 0.10, **confirmed**.
- δ*(ρ): 4.6 / 19.7 / 44 / 62 % of ‖X‖₂, **confirmed**.
- Abstracts of all works in §2. I re-read them myself; I did not rely on the other reviewers' summaries.

**New searches (2026-12-18).** Script `/tmp/claude-0/s/127954732872/scratchpad/A4g1/search.py`; raw output in `…/A4g1/out/t.json`, `t2.json` and `picallo_citers.json`.
- User-Agent `research-client/1.0`.
- Semantic Scholar was queried with 4 tries and exponential backoff. It answered only 4 of 30 queries (S2 column below; "–" means HTTP 429).
- I screened the top 8 OpenAlex and top 5 arXiv results by title.
- **Forward citations (OpenAlex `cites:`):** Picallo 2022, 75 citers, all screened; Nowak 2020, 62; Wang 2024, 21; Zagorowska 2023, 25.

| ID | Query | OpenAlex | arXiv | S2 | Crossref (OR-match) |
|---|---|---|---|---|---|
| T01 | online feedback optimization multiple model | 728 | 125 | – | 6,879,420 |
| T02 | online feedback optimization regime switching | 8 | 2 | – | 3,215,616 |
| T03 | online feedback optimization sensitivity learning | 114 | 39 | – | 5,910,049 |
| T04 | feedback optimization time-varying sensitivity estimation voltage | 3 | 1 | 1,847 | 4,257,864 |
| T05 | online feedback optimization Gaussian process | 82 | 22 | – | 4,283,383 |
| T06 | model-free feedback optimization voltage control | 92 | 7 | – | 8,079,989 |
| T07 | online feedback optimization topology change | 23 | 4 | – | 4,128,427 |
| T08 | feedback optimization meta-learning | 694 | 138 | 35,026 | 4,498,475 |
| T09 | multiple model adaptive voltage control distribution | 285 | 5 | – | 8,249,880 |
| T10 | interacting multiple model voltage sensitivity | 118 | 9 | – | 4,617,548 |
| T11 | volt/var control multiple models switching | 10 | 0 | 11,926 | 5,098,620 |
| T12 | regime-dependent voltage sensitivity estimation | 4 | 5 | – | 1,868,043 |
| T13 | voltage sensitivity library topology recurring | 0 | 0 | 10 | 1,040,461 |
| T14 | meta-learning voltage sensitivity estimation | 1 | 1 | – | 4,450,566 |
| T15 | continual learning sensitivity estimation power system | 2 | 6 | – | 8,861,277 |
| T16 | memory-based voltage sensitivity estimation | 52 | 2 | – | 8,347,533 |
| T17 | gaussian process voltage sensitivity online | 8 | 1 | – | 3,639,538 |
| T18 | volt/var control recursive least squares sensitivity | 2 | 1 | – | 3,371,876 |
| T19 | volt/var control sensitivity estimation dither probing | 0 | 0 | – | 3,916,986 |
| T20 | instrumental variable sensitivity estimation closed-loop voltage | 0 | 0 | – | 1,690,811 |
| T21 | retention recurring regimes adaptive control benchmark | 2 | 0 | – | 3,574,503 |
| T22 | nested learning volt/var | 0 | 0 | – | 2,890,988 |
| V01 | catastrophic forgetting voltage control | 5 | 0 | – | 3,161,481 |
| V02 | incremental learning voltage control topology | 11 | 2 | – | 6,003,739 |
| V03 | continual learning voltage regulation | 4 | 8 | – | 3,711,363 |
| V04 | non-stationary voltage control adaptation regime | 1 | 0 | – | 5,287,698 |
| V05 | safe online learning voltage control stability guarantee | 2 | 2 | – | 8,210,838 |
| V06 | in-context learning voltage control | 424 | 26 | – | 6,346,583 |
| V07 | multiple model adaptive control voltage regulation | 251 | 8 | – | 8,034,908 |
| V08 | recurring topology voltage control memory | 2 | 0 | – | 3,769,387 |

**Notes on the queries:**
- V01–V05 re-word my Phase 1 queries S16, S41 and S42 from "volt/var" to "voltage control", as RD asked.
- Large counts (T01, T08, T09, T10, V06) are dominated by off-topic hits.
- **Recall caveat:** V06 did *not* rank Jena et al. 2025 in its top 8, although the paper exists. OpenAlex relevance ranking misses close works, so every "not found" below is weak evidence.

## 2. Novelty of C-AC (abstract level)

**Exact conjunction: not found.** No record combines the following in feeder voltage control:
- a regime-indexed, multiple-model or memory-based **sensitivity** estimator;
- inside OFO or Volt/VAR;
- with retention across **recurring** regimes.

The relevant queries are T02, T10–T16, T19–T22 and V04/V08 (0–8 hits each, none relevant), plus the screened forward citations. However, **every component is published**:

| Component of C-AC | Closest verified work (abstract read, OpenAlex) | Consequence |
|---|---|---|
| Estimated sensitivity feeding certified OFO | Picallo 2022; Li TCST 2025; Nowak 2020/2021; **Li, Liu, Chen, Wang, TII 2025** (10.1109/tii.2025.3609138; adaptive-forgetting LS in OFO, convergence proof) | Base, already done (I-023) |
| **Probing-light excitation + RLS inside the regulator** | **Amuda & Domínguez-García, TPWRS 2026** (10.1109/tpwrs.2026.3708892): persistent excitation guaranteed by a mechanism built into the voltage regulator, RLS sensitivities, IEEE-123. **Gude, Zagorowska, Imsland, CCTA 2025** (10.1109/ccta53793.2025.11151454): persistently exciting OFO with minimal perturbations. | **New to the project.** C-AC's dither + IV design is *not* a contribution; it must be positioned against these. Amuda is a mandatory baseline. |
| Memory that interpolates (M1's only claimed edge) | **Zagorowska et al., J. Process Control 2023** (10.1016/j.jprocont.2022.12.001): GP model-mismatch learning inside OFO | Keyed sparse GP is a mandatory baseline (agrees with RD) |
| Label-free inference over a model set + certified safety | **Yeh, Yu, Shi, Wierman, TSG 2024** (10.1109/tsg.2024.3383804): nested convex body chasing narrows the set of consistent topologies online; a robust controller gives provable finite-time convergence to safe voltages. | **Closest certified multiple-model analogue, in TSG.** It was in A3's Phase 0 map (C7-13) but was missing from my Phase 1 report and from the packet. My omission. |
| Multiple-model voltage control | **Ma et al., TSG 2021** (10.1109/tsg.2020.3023307): switching between robust and ANN controllers, BIBO-stable (microgrid secondary voltage). Kechroud et al. 2010, multiple-model MPC (OpenAlex record, no DOI; my T09 also hits it). | No "multiple-model" or "first" wording is possible |
| Regime-indexed / conditional sensitivity models | **Li & Wu, TSG 2023** (10.1109/tsg.2023.3324992): offline piecewise-linear regression model inside LTV-MPC, with convergence. Sampaio et al., EPSR 2022 (10.1016/j.epsr.2022.108316): conditional parametric sensitivity. **Title only**: no abstract in OpenAlex, Crossref or S2. | A piecewise (region-keyed) sensitivity model already exists, though offline |
| Time-varying sensitivity trackers | Tang et al., TPWRS 2023 (10.1109/tpwrs.2023.3329692; adaptive weighted ridge); Wang et al., TSTE 2025 (10.1109/tste.2025.3570218; recursive ridge across topology reconfiguration) | Further adaptive-forgetting baselines |
| Detect change, then re-identify | Zheng et al., Sci. Rep. 2026 (residual trigger + probe); Peng et al., TII 2023 (10.1109/tii.2023.3321022; online topology identification + Var/Volt) | Classical M2 analogue |
| In-context (fast associative) adaptation | **Jena et al., TSG 2025** (10.1109/tsg.2025.3583934) | Closest to the NL thesis (agrees with RD) |
| Retention of old topologies | **Liu et al., ICSmartGrid 2024** (10.1109/icsmartgrid61824.2024.10578128): incremental MADRL "retain[s] the memory of old topologies … preventing catastrophic forgetting" | Retention at the policy layer is **done** |
| Certificate under sensitivity mismatch | Chan et al., CDC 2025 (10.1109/cdc57313.2025.11312302; robust FO via regularisation, distribution grid); He et al., TAC 2026 (10.1109/tac.2026.3693174, gray-box FO) | Thm C-2 is a tool, not a contribution, unless its delta over Chan 2025 is stated (agrees with A10 M1) |
| Sensitivity identifiability | Talkington et al., TPWRS 2024 (10.1109/tpwrs.2023.3237505): **open-loop** uniqueness conditions from voltage magnitudes | K0 must cite it. The closed-loop −1/k result (A5) is distinct, and is in any case classical (Forssell and Ljung 1999). |

**My verdict on C-AC novelty:**

| Axis | Verdict |
|---|---|
| Conceptual | **LOW** |
| Mathematical | **LOW**, unless A5 proves a switched/dwell-time certificate for retrieval jumps |
| Methodological | **LOW–MEDIUM**. A grid-control protocol with revisit and mixture metrics plus a matched-budget classical-memory baseline is still not found, even after V01–V08. |
| Experimental | **LOW–MEDIUM** |

**Is it more than incremental?** Only if K2 wins in a pre-registered cell and the regime-realism condition (§4 C-1) holds. Otherwise the defensible contribution is the C-O2 protocol plus a negative result.

**A1's novelty score of 2.5 should be ≤ 2.** This agrees with A10 C2.

## 3. Errors in the packet, and my responses to criticism (I-027 and the Gate 1 reviews)

| # | Criticism | Response | Corrected statement |
|---|---|---|---|
| E1 | D3: my C-C K3 check omits the factor 2 | **ACCEPT** | Required: r < δ*(ρ)/2, i.e. r < 10 % at ρ = 0.01 and r < 22 % at ρ = 0.05. The ball must also absorb the LinDistFlow-to-AC error (6.6–15.3 %), so **ρ ≥ 0.05**. My sentence "20 % exceeds the 8.8 % drift" is withdrawn. |
| E2 | D4: IV-RLS with dither is missing from my K2 lists | **ACCEPT** | Added (§4) |
| E3 | D2: "3–10 % error over 3 days" (my §6 table) | **ACCEPT** | "2.9–9.9 % at s ≤ 1; 13–32 % at s = 4; 23–28 % at σ_n = 2·10⁻³ (A10 M3)" |
| E4 | Self-found: H-A says dither ≤ ±5 %, while K0 tests ±10 % | **Correct** | Harmonised to ≤ ±10 % q̄ |
| E5 | RD: S16 "catastrophic forgetting volt/var = 0" is contradicted by Liu 2024 | **ACCEPT, Major.** V01 and V02 find Liu 2024 at rank 1. My absence claims S16, S21, S41 and S42 were wording-limited. | C-A conceptual novelty drops from MEDIUM to **LOW**. "C-A has the clearest search gap" (my §0 item 5) is **withdrawn**. |
| E6 | RD/A10: uncited close works (Jena 2025, Liu 2024, Zagorowska 2023, Li TII 2025, Zheng 2026, Pei 2023, Nowak 2021, Ma 2021, Talkington 2024, Chan 2025, Colombino 2019) | **ACCEPT.** I verified Jena, Liu, Ma, Talkington, Zagorowska, Li, Zheng and Chan (OA + abstract). Pei, Nowak 2021 and Colombino were not re-checked by me. **I add five more:** Yeh 2024, Amuda 2026, Gude 2025, Li & Wu 2023, Tang 2023. | §2 table |
| E7 | D1 (SimBench: 0 regimes return after ≥ 90 d) | Not my number; I did not cite it | — |

**Packet errors beyond those already raised by RD and A10:**
- **(i) A1 §1.4 row 6 lists "dither ≤ ±10 % q̄ with an IV signal" as an *opportunity*.** It is prior art (Amuda 2026; Gude 2025).
- **(ii) A1 §1.1 row 3 cites "S16, S41, S42 = 0" as the C-AC search gap.** That gap is void (E5).

## 4. Restated C-AC hypothesis and conditions (pre-registration draft)

**H-AC [HYPOTHESIS]**

**Setting:**
- AC-truth feeders: `case33bw` (stress case) and SimBench MV-rural (PV ×2–3, declared). IEEE-123 via OpenDSS is optional; per A7 it is not in pandapower.
- Plant regimes from the pre-registered families that pass C-1.
- OPSD/SimBench profiles.
- Measurement noise σ_n ≥ 2·10⁻³ p.u., unless a sourced inverter-sensing accuracy says otherwise.

**Estimator:**
- an IV fast level with dither ≤ ±10 % q̄;
- **M1**, a keyed slow memory with label-free retrieval;
- **M2**, a meta-learned prior that resets the fast level at a detected change.

**Certification:** the output is projected onto a *fixed* certified set S_cert. This is either one ball B(X₀, r) with 2r < δ*(ρ) and ρ ≥ 0.05, or RD's structured set once A5 proves it. **Memory may choose a point inside S_cert, never the set itself.** The controller is A5's fixed projected OFO (Thm C-2).

**Claim:** at a matched budget, NL reduces the **excess revisit cost over the oracle-regime bank**, J_rev^V − J_rev^V(oracle), by ≥ δ = 15 % relative **and** above an absolute floor. This must hold against the best non-oracle baseline, in at least one pre-registered continuous or mixture cell (J_mix), with a paired 95 % CI that excludes 0. E_rev is secondary.

**Pre-stated prediction (from A7's pilot):**
- On load/PV-only regimes, X moves by 1.3–3.8 %, which is below the IV error (8–16 % at 24 h; 23–28 % at realistic noise). **Null by construction.**
- On operator-labelled topology regimes, the label-informed bank wins.
- NL can win only on regimes that are label-hidden, recurring, and have d/e_pool > 1.

**Kill criteria:**

| ID | Test | Kill / redirect |
|---|---|---|
| **K0** | On the AC plant at realistic σ_n, measure the per-visit and pooled multi-visit IV error e_pool for each regime family, at dither ±5 % and ±10 % q̄. Measure the directional AC distance d between regimes (spectral norm, after the scale/direction split of RD R4). | **Redirect to C-O2** if no family has d > e_pool and fits S_cert. **Kill** if the dither's voltage signature exceeds 0.005 p.u. RMS. |
| **K2** | ≥ 5-seed pilot, then ≥ 10 seeds. Factorial M0 / M0+M1 / M0+M2 / M0+M1+M2. All methods feed the same OFO. **Before the run:** compute the value-of-memory ceiling (true X vs. nominal X₀ under ρ; A10 M2). | **Kill before the run** if the ceiling is below δ. **Kill the NL contribution** if the claim fails in every predicted cell. **Mechanism kill:** if removing M1 (or M2) leaves the CI covering 0, that mechanism may not be claimed. **Partial kill:** E_rev improves but J_rev does not. |
| **K3** | Thm C-2 written out in full. The S_cert used must contain the AC truth of every regime in the NL claim. | **Kill or restrict** if any claimed regime needs keyed balls without a switched/dwell-time certificate (Hespanha et al. 2003) proved by A5 *before* Phase 3. **Kill** on any sustained oscillation. State the delta over Chan 2025 and Colombino 2019, or present Thm C-2 as a tool. |

**Mandatory K2 baselines (all at a matched budget):**
- **Classical control:** tuned fixed IEEE-1547-type droop; OFO with nominal X₀.
- **Base architecture:** Picallo-style RLS-OFO; IV-RLS with dither; Amuda-style RLS with a built-in excitation mechanism.
- **Forgetting-based trackers:** MFF-RLS; adaptive-forgetting LS (Li 2025) / adaptive ridge (Tang 2023); Kalman random walk; LPV / gain-scheduled RLS on loading and PV.
- **Banks and model sets:**
  - NLMS / regime bank at matched τ_ℓ (the M0 control);
  - IMM / MMAE with learned models, with the bank size K varied;
  - learned-ID bank (change detection + clustering);
  - **label-informed bank**, a *realistic* baseline where switch or tap telemetry exists;
  - consistent-set topology chasing (Yeh 2024).
- **Memory and meta-learning:**
  - sparse GP keyed on the same features, with inducing points equal to the number of memory keys (Zagorowska 2023);
  - concurrent learning (Chowdhary and Johnson 2010);
  - meta-learned features + adaptive last layer (Richards 2021; O'Connell 2022).
- **Change-triggered re-identification:** residual trigger + probe (Zheng 2026); Feng–Shi–Deka sparse topology update.
- **In-context adaptation:** a small in-context transformer as a stand-in for Jena 2025.
- **Controller-side alternative:** robust OFO (Chan 2025).
- **Upper bounds:** oracle-regime bank; true-X OFO.

**Conditions before Phase 2/3:**
- **C-1 (blocking).** Name at least one regime family that:
  - moves the AC X by more than e_pool;
  - recurs within the data horizon;
  - has a label that is **unavailable to the operator, with a source** (e.g. unmonitored LV switching, behind-the-meter PV, inverter availability).

  If no such family exists, C-AC becomes C-O2. This agrees with A10 condition 1 and RD C5.
- **C-2.** Adopt the novelty wording of §2 ("conceptual LOW; open only as a conjunction"). Add the works in §2 and §3 E6 (at least 16) to the bibliography and the baselines. Never claim dither + IV, a multiple-model approach, or retention per se as new.
- **C-3.** Run one IEEE Xplore search before submission (D-006 (c)), because my recall is demonstrably incomplete (V06, E5).
- **C-4.** The thresholds (δ, the absolute floor, W, ε, the K0 caps) are ratified by A5 and A7 before the pilot. The pilot matrix is frozen before any result is seen.

## Sources consulted

**VERIFIED by A4 today (OpenAlex `works/doi:` record, abstract read):**
- Zagorowska 2023; He 2026 (TAC); Li 2025 (TII); Chan 2025 (CDC); Gude 2025 (CCTA); Amuda 2026 (TPWRS);
- Yeh 2024 (TSG); Tang 2023 (TPWRS); Wang 2025 (TSTE); Li & Wu 2023 (TSG); Jena 2025 (TSG);
- Liu 2024 (ICSmartGrid); Ma 2021 (TSG); Talkington 2024 (TPWRS); Peng 2023 (TII); Zheng 2026 (Sci. Rep.);
- Zagorowska & Imsland, ECC 2025 (10.23919/ecc65951.2025.11186978; background).

**VERIFIED (metadata only, no abstract available):**
- Sampaio 2022 (EPSR): Crossref and S2 checked;
- Xiong 2024 (CEP, 10.1016/j.conengprac.2024.105933): title-level only;
- Roy Chowdhury 2025 (EJC, 10.1016/j.ejcon.2025.101252): title-level only.

**Not re-checked by me** (VERIFIED by RD or A10): Pei 2023, Nowak 2021, Colombino 2019, Kechroud 2010 (partial), Hespanha 2003.

All earlier references are as in my Phase 1 report.

**What I could not do:**
- no IEEE Xplore, no full texts;
- Semantic Scholar answered 4 of 30 queries;
- no experiments.
