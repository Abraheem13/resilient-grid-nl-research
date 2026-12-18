# R&D Director — Gate 1 recommendation on direction C-AC

| Field | Value |
|---|---|
| Author | R&D Research Director (independent cross-cutting advisor) |
| Date | 2026-12-18 |
| Subject | (a) Is C-AC the strongest defensible direction? (b) Is the ambition enough for IEEE TSG? (c) A non-trivial, testable K2. (d) The certificate–memory tension (I-026) |
| Status | **COMPLETE.** Literature check limited by D-006 (no IEEE Xplore, abstracts only) |
| Labels | [F] fact with source; [C] I re-checked or computed it in this task; [A] my analysis; [H] hypothesis |

**Verdict: APPROVE WITH CONDITIONS** (§6). C-AC is still the best of the five options. My own searches found **six relevant works that the packet does not cite**. Two of them are TSG papers, and one contradicts the packet's main gap claim. As now scoped, C-AC falls short of TSG level. The conditions below fix that.

**Read:** PHASE0/PHASE1 briefs; GATE1_INSTRUCTIONS; the A1 packet (in full); A4 §0, §1, §4, §5, §6; A5 §0, §4.3, §4.5, §5, §6; A7 §0, §3.2, §4–§6; I-020…I-027; D-004…D-006; my Gate 0 R1–R5.
**Re-checked:**
- A5 Lemma C-1 extended to scaled estimates (numpy, §4);
- A4 S16 "catastrophic forgetting volt/var = 0" against a reworded query (§1);
- Crossref/OpenAlex records of every new work cited here.

---

## 1. Independent literature check (OpenAlex, arXiv, Crossref; 2026-12-18; UA `research-client/1.0`)

**Method.** The query method is the same as A4 §5:
- OpenAlex: `title_and_abstract.search`, count = `meta.count`.
- arXiv: `all:` terms joined with AND.
- Crossref: `query.bibliographic`. It OR-matches, so its counts are not a precision measure.
- The top 5–6 results of each query were screened by title.
- I also ran six queries restricted to TSG (OpenAlex, ISSN 1949-3053).
- Script: `/tmp/claude-0/s/127954732872/scratchpad/RD/s.py`.

**Query log**

| # | Query | OA | arXiv | Crossref |
|---|---|---|---|---|
| Q01 | online feedback optimization multiple model | 728 | 125 | 6,879,420 |
| Q02 | online feedback optimization sensitivity learning | 114 | 39 | 5,910,049 |
| Q03 | model-free feedback optimization voltage | 114 | 7 | 5,462,436 |
| Q04 | feedback optimization time-varying sensitivity topology change | 12 | 0 | error |
| Q05 | switched sensitivity estimation voltage control | 85 | 5 | 4,055,352 |
| Q06 | multiple model voltage control distribution network | 1000 | 40 | 9,020,284 |
| Q07 | meta-learning feedback optimization | 694 | 138 | 4,498,475 |
| Q08 | gaussian process voltage sensitivity distribution | 68 | 2 | 2,840,646 |
| Q09 | voltage sensitivity estimation topology identification adaptive | 6 | 1 | 2,612,224 |
| Q10 | regime memory voltage control | 282 | 16 | 3,759,578 |
| Q11 | continual learning system identification | 633 | 400 | 7,082,010 |
| Q12 | feedback optimization Jacobian estimation | 28 | 12 | 1,880,441 |
| Q13 | feedback optimization gaussian process | 666 | 180 | 2,607,795 |
| Q14 | interacting multiple model distribution network | 2147 | 443 | 6,204,157 |
| Q15 | sensitivity estimation change detection voltage | 68 | 3 | 3,804,630 |
| Q16 | multiple model adaptive control voltage regulation | 249 | 8 | 8,034,684 |
| Q17 | experience replay voltage control | 64 | 9 | 3,880,752 |
| Q18 | voltage control topology change memory | 37 | 3 | 4,834,070 |
| Q19 | online voltage sensitivity estimation recursive least squares forgetting | 7 | 0 | 2,974,816 |
| Q20 | in-context learning voltage control | 423 | 26 | 6,346,380 |
| Q21 | incremental learning voltage control topology catastrophic forgetting | **1** | 0 | 6,026,866 |
| Q22 | continual learning voltage control | 27 | 47 | 5,864,770 |
| Q23 | gaussian process feedback optimization voltage | 22 | 2 | 2,856,858 |
| Q24 | lifelong learning distribution network topology | 4 | 1 | 5,093,376 |
| Q25 | nested learning continuum memory power | 5 | 1 | 5,252,654 |

**TSG-only counts (OpenAlex):**
- "continual learning" 4; none are about voltage control.
- "catastrophic forgetting" 2.
- "meta-learning" 11.
- "feedback optimization" 52.
- "voltage sensitivity estimation" 17.
- "topology change voltage" 40.

**Close works not cited in the packet.** Each was VERIFIED against Crossref and OpenAlex (title, venue, year) and compared at abstract level.

| Work | What the abstract says | Consequence for C-AC |
|---|---|---|
| **Jena, Ding, Wang, Yao, *IEEE TSG* 2025**, 10.1109/tsg.2025.3583934 (Q18) | An LLM uses **in-context learning** to build a topology-adaptive power-flow surrogate inside MPC for inverter Volt/VAR under *frequent, unknown* topology changes (IEEE-123). | **The closest work to C-AC's NL thesis.** NL treats in-context learning as fast associative memory. The abstract mentions no stability certificate and no matched classical baseline. It must be cited and positioned against, and it is the best TSG hook (R1). |
| **Pei, Zhao, Yao, Ding, *IEEE TSG* 2023** (letter), 10.1109/tsg.2022.3233766 | Multi-task DRL for voltage control. Topology is encoded as an extra state (IEEE-123). | Topology-indexed policy. If topology is known, an indexed bank is realistic. |
| **Liu, Chen, Li, Su, ICSmartGrid 2024**, 10.1109/icsmartgrid61824.2024.10578128 (Q21) | MADRL voltage control with **incremental learning that "retain[s] the memory of old topologies … preventing catastrophic forgetting"** (IEEE-33). | **Contradicts the absence claim from A4 S16** (0 hits for "catastrophic forgetting volt/var"). The difference is only the wording: "voltage control" instead of "volt/var". Retention across recurring topologies is therefore *not* open at the policy layer. |
| **Zagorowska, Degner, Ortmann et al., *J. Process Control* 2023**, 10.1016/j.jprocont.2022.12.001 | OFO with online plant-model-mismatch learning by **Gaussian-process regression** (compressor stations). | A GP is a feature-keyed memory that interpolates. It is the classical counterpart of M1's only claimed advantage (A4 §0 item 2). It must be a mandatory K2 baseline. |
| **Li, Liu, Chen, Wang, *IEEE TII* 2025**, 10.1109/tii.2025.3609138 | Model-free OFO for voltage regulation. Gradient estimation by **adaptive-forgetting-factor LS**, with a convergence proof. | A further "base already done" reference (I-023), and a baseline. |
| **Zheng et al., *Sci. Rep.* 2026**, 10.1038/s41598-026-76477-x | A residual trigger detects a topology change, a safety controller recovers, and an active perturbation re-estimates the sensitivity. | A classical analogue of the M2 "reset at detected change", with probing. Use it as a baseline. |
| Nowak, Chen, Wang, *IEEE TSG* 2021, 10.1109/tsg.2021.3139450 | Recursive weighted PLS sensitivity estimation for DER dispatch | A TSG version of A4's base-architecture row 4 |
| Kechroud, Castro Flores, Kling, UPEC 2010 (OpenAlex, no DOI; PARTIALLY VERIFIED) | Multiple-model MPC for distribution voltage control | The multiple-model idea in this exact setting dates from 2010. |

**[A] What follows from the search:**
- In 25 queries I found 6 relevant works missing from A4's 50. Coverage without IEEE Xplore is clearly incomplete, which is the risk D-006 accepted. In particular, **conceptual novelty for "retention across recurring Volt/VAR regimes" is now LOW, not MEDIUM.**
- What remains unoccupied at abstract level is the conjunction of four things:
  - (i) estimator-layer memory;
  - (ii) a learner-independent certificate;
  - (iii) matched-budget comparison against IMM, GP and in-context adaptation;
  - (iv) revisit and mixture metrics.
- **No index returned NL/CMS applied to power control** (Q25; A4 S27/S28).

## 2. Recommendations

### R1 — Direction (a): keep C-AC, but reposition it against in-context and GP memory

| Field | Content |
|---|---|
| Identified issue | Is C-AC the strongest defensible direction? Its novelty is weaker than the packet states (§1). |
| Supporting evidence | • **Alternatives scored lower** (A1 §3): C-A has falsified K0 and its model-based form *is* C-AC; C-B's novelty is low (I-025). C-O2 has unverified TSG fit.<br>• **No better direction emerged.** I looked for one: GFM is crowded; real data move the plant only 1–2 % (A7), which rules out a "real-plant-regime" paper; a memory of the optimal operating point q* gains little because OFO converges far faster than regimes change.<br>• **There is a better *framing* of C-AC:** Jena 2025 shows TSG publishes memory-based ("in-context") adaptation to topology regimes without a certificate or classical baselines. |
| Proposed improvement | **Reframe the research question** as: *"Does memory-based in-context adaptation of the feeder sensitivity improve certified Volt/VAR on recurring, unknown regimes over classical multiple-model, GP and forgetting estimators at a matched budget? If so, when?"*<br>• NL memory (M1 + M2) is the proposed lightweight associative memory.<br>• Jena-style in-context adaptation and GP-OFO are the named rivals.<br>• Remove "retention is unstudied in Volt/VAR" from every novelty statement (Liu 2024). |
| Expected scientific benefit | Positions the paper inside a live TSG thread (foundation-model and in-context control) with a question that matters to reviewers. That question is certification and cost at matched budget, not "NL is new here". |
| Implementation requirements | Run A4's search again with "voltage control" wording in addition to "volt/var". Add the six works to the bibliography. Before submission, run an Xplore search (D-006 (c)). |
| Risks and limitations | Novelty stays at abstract level. An LLM baseline is expensive, so a small transformer in-context estimator at matched parameters is a defensible stand-in. Any departure from Jena's exact method must be stated. |
| Decision | **PURSUE** C-AC with this framing. |

### R2 — Ambition for TSG (b)

| Field | Content |
|---|---|
| Identified issue | As scoped, C-AC means `case33bw` plus one SimBench feeder, synthetic regimes and a certificate that is a robustness radius of Picallo-type OFO (A5: "learning cannot be needed for stability"). That reads as an Energies-level or letter-level study. |
| Supporting evidence | • **Testbeds:** the TSG and TSG-adjacent competitors (Jena, Pei, Picallo) all use **IEEE-123**. IEEE-123 availability is unchecked (A1 §1.4).<br>• **Novelty grades:** A4 rates C-C's mathematical novelty LOW–MEDIUM unless retrieval-induced jumps receive a dwell-time or ℓ₂ bound. |
| Proposed improvement | Raise the ambition on three axes:<br>**(1) Theory beyond Thm C-2:**<br>• a *switched/keyed* certificate that tolerates retrieval errors (§4);<br>• a *value-of-memory bound*: A5's optimality gap ‖X̂−X‖‖V*−V_ref‖/μ turns an E_rev reduction into a **predicted ceiling on the J_rev^V gain**. It is tested against measurement.<br>**(2) Testbed:** an unbalanced IEEE-123 in OpenDSS as the main case, with `case33bw` for the pilots.<br>**(3) Realism:** measurement noise and delay; physically motivated recurring regimes (R3). |
| Expected scientific benefit | Theory, scale and baselines at the level of TSG regular papers. The value-of-memory bound adds value even if K2 is null. |
| Implementation requirements | A5: two propositions. A7/A8: IEEE-123 in OpenDSS or pandapower, plus QS timing. All CPU. |
| Risks and limitations | 10-page cap (I-019). Drop the inertia instance (already dropped) and move the protocol details to a supplement. |
| Decision | **PURSUE.** These are Gate 1 conditions C2 and C3. |

### R3 — A non-trivial, testable K2 (c)

| Field | Content |
|---|---|
| Identified issue | The current K2 asks whether NL beats the best baseline by δ. A pass or a fail would explain little. Two weaknesses: (i) baselines that interpolate (GP) and adapt in context are missing; (ii) regimes whose label the operator *knows* (switch telemetry) make an indexed bank realistic. This is the same flaw that sank C-B. |
| Supporting evidence | • M1 wins only by interpolation and compactness (A4 §0 item 2), and GP covers interpolation (§1).<br>• The IV error is about 31 % over 6 h and 8–16 % over 24 h (A5), so recall on return is where memory *can* pay.<br>• 63–91 % of returns occur after a 1-day forgetting horizon (A7). |
| Proposed improvement | **Pre-register a phase-diagram K2:**<br>**(i) Factorial ablation:** M0, M0+M1, M0+M2, M0+M1+M2.<br>**(ii) Baselines, all at a matched budget:** IV-RLS; adaptive-FF LS (Li 2025); IMM with K varied; **sparse GP keyed on the same features, with inducing points equal to the number of memory keys**; concurrent learning; meta-features plus adaptive last layer; a residual-trigger-plus-probe estimator (Zheng 2026); a small in-context transformer; oracle bank and true X as upper bounds.<br>**(iii) Regimes along two pre-registered axes:**<br>• normalised regime distance d/e_IV;<br>• revisit gap g / forgetting horizon;<br>• each axis × {discrete, continuous, mixture}.<br>Only regimes whose label is **unobservable** to the operator count for the NL claim: behind-the-meter PV, inverter availability, LV switching without telemetry. Regimes with known labels are reported with a label-informed bank.<br>**(iv) Pre-stated prediction:** NL > IMM only where d/e_IV > 1, the regime is inside the certified window, g exceeds the forgetting horizon, and the regime is continuous or a mixture. Any gain must lie under the value-of-memory ceiling.<br>**(v) Pre-stated outcome table** (win / tie / lose per cell); δ = 15 %; ≥ 10 seeds; paired bootstrap CIs. |
| Expected scientific benefit | The claim becomes "memory helps exactly where theory says, by at most the bound". A null result in the predicted cells is then still a sharp finding. |
| Implementation requirements | About 3 × 3 × 3 cells × ≥ 10 seeds on QS. CPU, tens of CPU-h (A7 timing). |
| Risks and limitations | The predicted region may be empty on a real feeder (§4). The matched-budget rule for GP and the transformer needs a written definition. |
| Decision | **PURSUE.** Condition C4. |

### R4 — Certificate–memory tension, I-026 (d)

| Field | Content |
|---|---|
| Identified issue | A1 estimates that regime distances must lie in about 8–13 % of ‖X‖₂: above the estimator error, but inside one certified ball. Keyed balls break (B2) when retrieval is wrong. |
| Supporting evidence | **A5 Remark:** pure gain errors never violate the certificate.<br>**[C] Extension of Lemma C-1.** For X̂ = cX + E with c > 0 and ‖E‖₂ ≤ t, the symmetric part satisfies ≥ min_s(cs² − ts) + ρ. The tolerance on the *directional* error is therefore **t < min_{s∈[σ_,σ̄]}(cs + ρ/s)**, which reduces to δ*(ρ) when c = 1. Numpy check (6×6, random X): at the tight construction, λ_min changes sign at t*, and 3,000 random E below t* stayed positive, for c ∈ {0.7, 1, 1.5} and ρ ∈ {0, 0.05}.<br>**[A] Consequence:** the window in A1 mixes scale and direction, and mixes Frobenius and spectral norms. |
| Proposed improvement | **(1) Regime-window audit (A1 §4.1 step 2):** decompose each regime-to-regime distance on the AC truth into a scale part c and a directional part E, in the spectral norm. Only the directional part and c_min consume the margin.<br>**(2) Certificate over a structured set** {cX₀ + E : c ∈ [c₁, c₂], ‖E‖₂ ≤ r}. The set is convex, so projection stays non-expansive [H, for A5 to derive].<br>**(3) Retrieval errors:** handle them with a **supervisory fallback**. A residual monitor switches to a conservative mode (larger ρ, whose δ* covers the union of regime balls), with hysteresis or dwell time. This is classical estimator-based supervisory control (Hespanha, Liberzon, Morse, *Automatica* 2003, 10.1016/s0005-1098(02)00241-8, VERIFIED via OpenAlex metadata) and should be cited as the foundation, not as a contribution.<br>**(4) Report** the window and the measured regime distances as a result: "when can any memory help a certified OFO?" |
| Expected scientific benefit | Turns I-026 from a hidden kill risk into the mathematical contribution that A4 says is missing (retrieval jumps under dwell time). May widen the usable window considerably for scale-dominated regimes (loading, PV penetration) [H]. |
| Implementation requirements | A5: the structured-set lemma and the switched ISS with dwell time. A7: the decomposition on the AC feeder. This must run **before** any K2 run. |
| Risks and limitations | Topology regimes are mostly directional, so the window may stay narrow for them. Fallback mode costs optimality, which must be counted in J_rev. The probabilistic (confidence-ellipsoid) route of A5 §4.3 remains a backup. |
| Decision | **PURSUE.** Condition C5 (kill gate). |

## 3. Conditions for APPROVE (to be met before Phase 2 or 3 pilots unless stated)

- **C1.** Add the six new works (§1) to the novelty statements and baselines. Downgrade "retention across Volt/VAR regimes" to LOW conceptual novelty. Re-run A4's queries with "voltage control" wording.
- **C2.** Make IEEE-123 (unbalanced) the main testbed, or record its unavailability with evidence.
- **C3.** The theory package is Thm C-2 plus the structured-set lemma plus the switched/dwell-time certificate plus the value-of-memory bound (A5 owns it).
- **C4.** The K2 phase diagram of R3, pre-registered, with GP-keyed, adaptive-FF, residual-trigger and in-context baselines, and with the regimes whose labels are unobservable identified.
- **C5.** The regime-window audit with the scale/direction split runs first. **Kill or redirect to C-O2** if no unobservable-label regime set lies in the window at ρ ≤ 0.1.
- **C6.** The user decides now whether a null-K2 paper stays at TSG (A1 §4.3). I advise preparing for a null result: going by the stakes, my judgement [A] is that a C-AC that clears every condition has roughly even odds of a positive K2 in the predicted cells and low odds elsewhere.

## 4. Issues identified

| # | Issue | Severity | Owner |
|---|---|---|---|
| 1 | The A4 absence claim S16 is contradicted by Liu 2024 (Q21) once the wording changes. | Major (novelty) | A4 |
| 2 | Missing closest works: Jena TSG 2025, GP-OFO (Zagorowska 2023), Li TII 2025, Zheng 2026, Pei TSG 2023, Nowak TSG 2021. | Major (novelty, baselines) | A4, A1 |
| 3 | Operator-known regime labels make a bank realistic, so the NL claim must be restricted to regimes whose labels are unobservable. | Major (validity) | A4, A7 |
| 4 | The I-026 window mixes scale and direction, and two norms. | Major (theory) | A5 |

## 5. Open questions
1. User: if K2 is null, does the paper stay at TSG?
2. A7/A8: is IEEE-123 available in OpenDSS or pandapower within the container?
3. A5: does the structured-set certificate survive the LinDistFlow-to-AC error (6.6–15.3 %)?

## 6. Verdict
**APPROVE WITH CONDITIONS C1–C6.**
- C-AC stays primary and C-O2 stays backup.
- C-AC is defensible and the best available option.
- Its novelty and ambition depend on the conditions above, not on the packet as written.

## 7. What I could not do
- No IEEE Xplore or Google Scholar search, and no full texts (D-006). All comparisons are at abstract level.
- Semantic Scholar was not queried (rate limits reported by A4).
- I screened only the top 5–6 results per query.
- I ran no feeder simulation. The only computation was the Lemma C-1 extension in numpy (scratchpad).
- I did not re-read A8 beyond the packet's summary.

## 8. Sources consulted
| Source | Status |
|---|---|
| 10.1109/tsg.2025.3583934; 10.1109/tsg.2022.3233766; 10.1109/icsmartgrid61824.2024.10578128; 10.1016/j.jprocont.2022.12.001 (Crossref issued 2023-01); 10.1109/tii.2025.3609138; 10.1038/s41598-026-76477-x | **VERIFIED**: Crossref `works/<DOI>` (title, venue, year) and OpenAlex abstract |
| 10.1109/tsg.2021.3139450 (Nowak et al.) | **VERIFIED**: OpenAlex record and abstract |
| 10.1016/s0005-1098(02)00241-8 (Hespanha et al. 2003) | **VERIFIED**: OpenAlex metadata (no abstract) |
| Kechroud et al., UPEC 2010 | **PARTIALLY VERIFIED**: OpenAlex record, no DOI |
| arXiv 2110.00954 (Picallo, Ortmann, Bolognani): preprint of EPSR 2022 | **VERIFIED**: arXiv API |
| Project files listed in the header | Read as stated |
