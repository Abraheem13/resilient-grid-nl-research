# A9 — Gate 1 review: manuscript feasibility, honest claims, terminology and reviewer contradictions

| Field | Value |
|---|---|
| Agent | A9, Visualisation and Manuscript Scientist |
| Date | 2026-12-18 |
| Reviews | `A1_gate1_packet.md` (primary C-AC, backup C-O2) and the wave-1 reviews A10, RD, A5, A4 and A7 in `gate1/` |
| Status | **COMPLETE.** The task was first issued for IEEE TSG (10-page cap). **D-007 changed the venue back to the Energies (MDPI) Special Issue** while I was working, so the page budgets below are for Energies; the TSG budget was dropped. **No title is proposed.** |

**Tags.** [FACT] = sourced or measured (source given). [ANALYSIS] = my reasoning. [HYPOTHESIS] = untested.
**Coverage (D-006).** All novelty statements in this file rest on the reviewers' OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore), with abstract-level comparison only. I ran no new novelty searches.

---

## 1. Scope and checks

**What I read.** In full: `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md` (the D-007 version), `_inputs/special_issue_page.txt` (the "Special Issue Information" text and keywords), `GATE1_INSTRUCTIONS.md`, the A1 packet and the five reviews. In part: DECISION_LOG D-007; the glossary in `phase0/A9_review.md` §3.1 and §5; A2 Phase 0 §length; A2 Gate 0 review (TSG IFA, now superseded).

**What I checked:**
1. **Energies Instructions for Authors**, fetched today from `https://www.mdpi.com/journal/energies/instructions` (HTTP 200). Verbatim rules are quoted in §2.1.
2. **Typical length of comparable Energies articles**, measured [FACT, measured]. Method:
   - I took the top 12 OpenAlex hits for Energies research articles from 2025–2026 matching "volt var voltage control distribution inverter learning" (source S198098182; 95 matches in total).
   - I downloaded the 12 PDFs from mdpi.com and counted pages (`pdfinfo`), words and figure/table captions (`pdftotext`).
   - Reference counts are OpenAlex `referenced_works_count`.
   - The sample is ranked by relevance, not random. Scripts are in `/tmp/claude-0/s/127954732872/scratchpad/a9g1/`.
3. **Glossary compliance:** I grepped the packet and all reviews (§4).
4. **Decision-matrix arithmetic** under D-007 (§2.4) and **the RD phase-diagram compute** (§5, X7).

**Responses to criticism of my own Phase 1 report:** none. A9 wrote no Phase 1 report.
**Title check:** no title is proposed in the packet or in any review (grep for "title"/"first").

---

## 2. Can each story be told in an Energies SI article? (replaces the 10-page budget)

### 2.1 Venue rules that shape the manuscript [FACT, Energies IFA, read 2026-12-18]

| Rule | Verbatim / content | Consequence |
|---|---|---|
| Length | No maximum. "There is no restriction on the maximum length of the papers" (A2 Phase 0, Energies "about" page). No length rule appears in the IFA. | A1's "10-page fit" criterion and A10's M5 ("two papers in 10 pages") are **void as length constraints**. M5 stays valid as a *clarity* concern. |
| Article structure | "Abstract, Keywords, Introduction, Materials and Methods, Results, Discussion, and Conclusions (optional)" | IEEE-style "Problem formulation / Proposed method" sections become subsections of *Materials and Methods*. |
| Abstract | "about 200 words maximum", one paragraph, structured without headings (Background, Methods, Results, Conclusion); "must not … exaggerate the main conclusions" | The abstract must report the K2 outcome, including a null. |
| Introduction | must state "specific hypotheses being tested" | Fits a pre-registered H-AC / K2 directly. |
| Methods | "Give the name and version of any software used and make clear whether computer code used is available. Include any pre-registration codes." **GenAI use must be disclosed in Methods** ("study design … analysis or interpretation"). | This multi-agent project **must** disclose GenAI use in Methods **and** in the Acknowledgments with the prescribed sentence. GenAI cannot be an author. Open question for the user (§7). |
| Back matter | Supplementary Materials, Author Contributions (CRediT), Funding, **Data Availability Statement (mandatory)**, Acknowledgments, Conflicts of Interest, References | The DAS must name the SimBench and OPSD sources and the code archive. The synthetic regime generator should be archived. |
| Acronyms | Define at first use in each of three places: the abstract, the main text, and the first figure or table | We use more than 20 acronyms (OFO, IV, RLS, MFF-RLS, IMM, MMAE, GP, NL, CMS…), so an Abbreviations list is needed. |

**Comparable articles (n = 12) [FACT, measured]:**

| Measure | Median | Q1–Q3 | Range |
|---|---|---|---|
| Pages | 23.5 | 16–31 | 12–48 |
| Words (including references) | 10,400 | 7,300–14,900 | 6,000–17,300 |
| Words (excluding the reference list) | ≈ 9,200 | — | — |
| Figures | 11 | 7–15 | 4–31 |
| Tables | 5.5 | 3–8.5 | 2–19 |
| References | 30.5 | 26–38 | 18–41 |

**Target for our article [ANALYSIS]:**
- 8,500–10,000 words of main text plus back matter (about 18–24 MDPI pages);
- 8–10 figures and 5–6 tables;
- **45–60 references**, above the sample median. This is forced by the more than 16 close works that RD and A4 require us to position against.

### 2.2 Section budget, C-AC (conditioned: positive K2 in a pre-registered cell)

| Section | Words | Figures / tables |
|---|---|---|
| Abstract + 3–10 keywords | 200 | — |
| 1 Introduction: inverter-dominated feeders; recurring **and reconfiguration** regimes; hypotheses H-AC/K2; positioning; ≤ 3 contributions | 1,300 | **T1** positioning against about 12 closest works (Picallo 2022, Li TII 2025, Amuda 2026, Yeh 2024, Jena 2025, Liu 2024, Zagorowska 2023, Chan 2025, Colombino 2019, Ma 2021, Talkington 2024, Zheng 2026) |
| 2 Materials and Methods | 3,300 | |
| 2.1 Feeders, AC truth, regime families (scale versus direction; observable versus unobservable label) | | **F1** feeder(s) and regime schematic |
| 2.2 Certified projected OFO. Thm C-2 is presented as a tool (closed form 2√ρ, tight r\*, hull/vertex-pair condition); proofs in Appendix A | | |
| 2.3 Estimator: IV fast learning level; keyed slow learning level (M1); meta-learned prior (M2); provable update variant (A5 §3.4) | | **F2** architecture; **T2** τ_ℓ, C_ℓ, η_ℓ, β_ℓ for each learning level |
| 2.4 Evaluation protocol (O2 metrics) | | **T3** metric definitions |
| 2.5 Baselines and matched-budget rule | | **T4** baselines with budget |
| 2.6 Data, seeds, statistics, software versions, code, GenAI disclosure | | |
| 3 Results | 2,800 | **F3** regime audit (distance against e_pool; scale/direction split)<br>**F4** K0: IV error against dither amplitude and σ_n<br>**F5** value-of-memory ceiling against measured gain<br>**T5** main K2 results (paired 95 % CI)<br>**F6** phase diagram (d/e_pool × g/forgetting horizon)<br>**F7** time series of a revisit and a reconfiguration event, with violations during adaptation<br>**F8** M0/M1/M2 factorial ablation<br>**F9** compute cost per step |
| 4 Discussion: when memory helps; limits (simulation-only, synthetic plant regimes, label observability, balanced theory against AC truth) | 1,000 | — |
| 5 Conclusions | 300 | — |
| Back matter + Appendix A (proofs) + Appendix B (second feeder, full baseline set) | about 1,000 | Supplementary: per-cell tables, code |
| **Total** | **≈ 9,900** | **9 figures, 5 tables** |

**C-AC verdict:** this fits comfortably at median Energies length. A1's "C-AC contains C-O2 as a co-contribution" works structurally in Energies (the O2 protocol is §2.4 plus T3), which it did not under the TSG cap.

### 2.3 Section budget, C-O2 (benchmark) and the negative-result variant (C-AC with K2 null)

| Section | Words | Figures / tables |
|---|---|---|
| Abstract + keywords | 200 | — |
| 1 Introduction: why "adaptive/continual" claims for safe grid control are unfalsifiable without revisit accounting; hypotheses | 1,200 | T1 (CL protocols: N4-23, N4-22, N4-25; adaptive Volt/VAR works) |
| 2 Materials and Methods | 3,000 | |
| 2.1 Retain-versus-revise formalism; regime classes (scale/direction × label observable or not) | | — |
| 2.2 Regime generator from measured recurrence (A7 dwell and gap statistics **with bootstrap CIs**) | | **F1** generator; **T2** recurrence statistics |
| 2.3 Metrics: J_rev, T_ε, J_mix, J_ss, forgetting, violations during adaptation, K0 excitation audit; matched-budget rule | | **F2** protocol timeline; **T3** metrics |
| 2.4 Feeders and certified controller (all methods share it) | | — |
| 2.5 Evaluated methods: classical, memory and NL-style | | **T4** methods with budget |
| 3 Results | 2,800 | **F3** regime audit<br>**F4** value-of-memory ceiling<br>**T5** benchmark table<br>**F5** phase diagram<br>**F6** safety during adaptation, certified against uncertified learners<br>**F7** closed-loop identification demonstration (−1/k), cited as a known principle<br>**F8** compute |
| 4 Discussion | 1,000 | — |
| 5 Conclusions | 300 | — |
| Back matter | 400 | — |
| **Total** | **≈ 8,900** | **8 figures, 5 tables** |

**Recommendation [ANALYSIS].** **Pre-register one shared figure set (F-audit, F-K0, F-ceiling, F-phase diagram, F-safety, F-compute) now**, and use it unchanged whichever way K2 comes out. The figures then cannot be chosen after the results are seen, and a switch from C-AC to C-O2 changes only the framing text.

### 2.4 SI-scope framing (D-007: the SI scope is now binding)

The SI title names **grid-forming** and **resilience**. Neither story is a grid-forming paper, so none may imply that it is.

| Story | SI hooks it can honestly use (quoted SI topic or keyword) | Weak spots against the SI |
|---|---|---|
| **C-AC (conditioned)** | • "adaptive control of inverter-dominated networks"<br>• "safe learning frameworks … adaptive control"<br>• "Physics-informed and hybrid AI" (AC-physics nominal X₀ plus a learned correction inside a certified projection)<br>• "safety-constrained AI frameworks"<br>• "voltage stability"<br>• keyword "transfer learning and meta learning" (M2)<br>• **"adaptive network reconfiguration"** under "AI-driven resilience and self-healing": recurring switching states as regimes; safety during unannounced reconfiguration is learner-independent (A5 hull certificate, ρ ≳ 0.052 on 6 topologies × 4 loads) | • Not grid-forming.<br>• Simulation-only: the SI welcomes HIL, but we have none (SIL only, glossary).<br>• The resilience link holds only if reconfiguration regimes are in the claim set, and those are the regimes the operator usually *knows*, so the label-informed bank wins there (A10 C1, A7, A5 §3.2). |
| **C-O2 (benchmark)** | • "trustworthy and safe AI … robustness … safety-constrained AI for mission-critical applications"<br>• "real-time decision-making under uncertainty"<br>• keyword "resilience of power systems" via safety during adaptation | • The SI asks for "**measurable improvements** in stability, resilience, …". A protocol shows no improvement by itself. It must report a measurable comparison, e.g. violations during adaptation, certified against uncertified learners (but the certified architecture is Picallo's base, so it cannot be claimed as ours).<br>• Not grid-forming. |
| **Negative result (C-AC, K2 null)** | As C-O2, plus a *physics-explained* null result. The sensitivity moves ≤ 3.8 % under realistic load/PV on SimBench (A7), and the certified OFO ignores scale-type errors (0.0 % median excess cost; A5). This is "physics-informed" in the SI's sense. | The weakest fit to "measurable improvements". It must lean on measurable safety and compute numbers, and on a clear "when memory can and cannot pay" result. The guest editor's reception is unknown. |

**Effect on the decision matrix (illustrative re-score; my judgement, FR to decide) [ANALYSIS].**
- A1's criteria "TSG fit" (weight 10) and "10-page fit" (weight 5) are obsolete under D-007. I replaced them with "SI-scope fit" and "length fit" (length fit = 5 for all, since there is no cap).
- SI-scope fit scores: C-A 4, C-B 5 (the SI lists "adaptive virtual inertia estimation" and grid-forming explicitly), C-C 4, C-AC 4, C-O2 3.
- Weighted scores: C-A 3.20, C-B 2.25, C-C 3.30, **C-AC 3.575, C-O2 3.60**. With A10's and A4's novelty correction for C-AC (2.5 → 2), C-AC drops to **3.50**.
- **The tier order is unchanged. Within the top tier C-O2 now edges C-AC, so the matrix still does not decide between them.**
- **C-B gains the most from D-007 on scope** (+0.25) but stays last, because its novelty (1), data (1) and simulator (2) scores do not depend on the venue.

---

## 3. Core claims each version could honestly make

These claims are bounded by LOW conceptual novelty (A4, RD), LOW mathematical novelty (A5) and D-006.

### 3.1 Allowed claims

**C-AC (only if K2 passes in a pre-registered cell, after C-1 / RD C5):**
1. "On [feeder(s)], for regime families whose sensitivity changes are mainly directional, whose labels the operator cannot observe [source required], and with d/e_pool > 1, a keyed multi-rate sensitivity estimator reduced the excess revisit cost over an oracle-regime bank by X % (paired 95 % CI) relative to the best non-oracle baseline at a matched budget. This held in cells A–B and not in cells C–D."
   - Every number is cell-scoped.
   - The null cells are reported in the same table.
2. "Closed-loop safety does not depend on the learner. Learner outputs are projected onto a fixed certified set for a projected OFO. We **apply** the robustness condition of [Picallo; Chan; Colombino] and give a vertex-pair (hull) form for a declared regime set."
   - The hull form may be called *new* only after the Chan 2025 and Colombino 2019 full texts are read (A5 C3).
3. "We quantify when memory can pay under a certified OFO: a scale/direction decomposition of the regime distances and a value-of-memory ceiling, compared against measurements."
4. "An evaluation protocol with revisit, mixture and safety-during-adaptation metrics, under a matched-budget rule." This is a secondary contribution.

**C-O2 / negative result:**
1. The protocol (as item 4 above), described as a *proposed protocol*. Its novelty is methodological and absence-based, and the paper must not claim it is first.
2. A regime generator anchored on measured recurrence of the **exogenous** net load. The plant regimes are **synthetic and declared as such**.
3. "At matched budget, keyed multi-rate memory [did / did not] reduce revisit cost against IV-RLS, IMM, GP and forgetting baselines on [feeders]", with the regime window and the CIs. The physical explanation is that regime distance < estimator error, and the certified OFO is insensitive to scale errors.
4. "Exploration-free sensitivity learning in a settled Volt/VAR loop identifies the controller (−1/k), not the plant." This is **an instance of a known closed-loop identification principle** (Forssell and Ljung 1999), distinct from the open-loop conditions of Talkington 2024. It is not new theory.

### 3.2 Forbidden claims (any version)

1. "First" or "novel" for any of the following:
   - continual or retention learning in voltage control (Liu 2024);
   - multiple-model voltage control (Ma 2021; Kechroud 2010);
   - estimated sensitivity in certified OFO (Picallo 2022);
   - dither + IV / persistent excitation in OFO (Amuda 2026; Gude 2025);
   - certified multiple-model safety (Yeh 2024);
   - in-context topology adaptation (Jena 2025).
2. "Exploration-free" (I-020).
3. "Nested learning is applied to power systems for the first time." Q25 and S27/S28 returned 0 hits, but that is index-limited (D-006). A10 also argues that M0–M2 are not NL-specific, so NL is cited as **motivation** only (A10 condition 6).
4. Any claim of "real-world regimes". Only the exogenous profiles are real.
5. "Real-time / HIL validated" (glossary: SIL only).
6. Any claim on regimes whose labels the operator knows, unless the label-informed bank is the comparator.
7. "Grid-forming" in any claim.
8. "JCR Q1" for the venue (D-007: Energies is JCR Q3 per MDPI; Scopus CiteScore Q1).

---

## 4. Terminology consistency against the A9 glossary

**Core rule (τ_ℓ, C_ℓ, η_ℓ; never "frequency" for update rate; never "learning rate" for period): no violation found.**
- Every "frequency" in the packet and the reviews means grid frequency (packet L74, L159, L209; A7 L100). RD L73 "frequent" refers to topology changes.
- No "learning rate", "update frequency" or "chunk size" appears.
- **The packet's compliance claim (§2 item 1, "All four reports use τ_ℓ, C_ℓ and η_ℓ") is slightly overstated.** A8's Phase 1 report contains none of these symbols (grep count 0). That is acceptable for a learner-free GFM report; "none violates" would be the accurate wording.

**Violations and collisions:**

| # | Violation | Where (examples) | Glossary rule | Fix |
|---|---|---|---|---|
| TV1 | Bare "level" / "fast level" / "levels fire together" | Packet L49, L160, L333; A4 L136, L138; A5 §3.4 (L110–117) | "learning level ℓ"; bare "level" not allowed (T4) | Write "fast learning level", "learning levels". Minor. |
| TV2 | **"D1–D4" used for the packet's number discrepancies**, while "D2" also means the GFM direction in the same file (§5 row 1) | Packet §6 vs §5; A4 E7, A7 | T7: D-codes reserved for decisions (D-NNN) and directions (aliased O1–O7) | Rename to ERR-nn. **Major for traceability.** |
| TV3 | **"C" overloaded six ways:** candidates (C-A…C-O2); A5's Thm C-2 and Lemma C-1; conditions in RD (C1–C6), A5 (C1–C4) and A4 (C-1–C-4); A10's critical issues (C1, C2); A3 IDs (C4-17); and chunk length C_ℓ | E.g. "C-2" = A4 condition C-2 **and** Thm C-2 within A4 §4. "C2" = IEEE-123 (RD), K0 on AC (A5), novelty (A10). | T6/T8; C_ℓ is reserved | Namespace: RD-C2, A5-C2, A10-C2, A4-C-2. Rename the theorem (e.g. Thm CERT-2). **Major: the FR will cite conditions across reviews.** |
| TV4 | **"M" overloaded:** mechanisms M0–M2 **and** A10's major issues M1–M6. A5 writes "I agree with A10 M1", which reads as mechanism M1. Also M = 2H (inertia) in the glossary. | A5 §2, §3.2; A4 §1 | T8/T10 | A10-M1 … A10-M6. In the manuscript, name the mechanisms in words (keyed memory; meta-prior). |
| TV5 | **"K" overloaded:** kill criteria K0/K2/K3/K3-L; K = number of learning levels (glossary); IMM bank size K (RD R3, A4); k-means K = 6 (packet L323); A5's "K = 2" (learning levels) | RD, A4, A5, packet | K = number of learning levels | Bank size N_b; clusters n_c. Keep K for learning levels and K0–K3 as test IDs. |
| TV6 | **"a" means two things:** dither amplitude (a = 0.05, 0.10) and exogenous disturbance a(t), Δâ | Packet L86, L119; A10 N4; A4 §1 vs A7 §2, A5 §3.5 | T10 (symbol clash) | Dither amplitude a_d (fraction of q̄); disturbance w(t). |
| TV7 | **"s" means three things:** natural-variation scale (s ≤ 1, s = 4); dummy singular value in min_s(s + ρ/s); s = Σθ^ℓ | Packet D2; A10 N3; A4 E3; A5 §3.1, §3.3, §3.4; RD R4 | T10 | Variation scale s_v; keep s as the dummy variable; write the sum as θ^Σ. |
| TV8 | **"δ" means three things:** K2 effect threshold (15 %), certificate margin δ\*(ρ), and angle δ (glossary) | All | T10 | K2 threshold Δ_K2. |
| TV9 | A5 §3.4 uses "common per-tick retention **b**" | A5 | Retention factor β_ℓ | Write β (common β_ℓ = β). Minor. |
| TV10 | "estimator-**layer** memory" / "policy **layer**" | RD §1, A4 §2, packet | "control layer" means primary/secondary/tertiary | "in the estimator" / "in the policy". Minor. |
| TV11 | **Normalisation of "% of ‖X‖₂" differs:** ‖X_LDF‖₂ = 1.014 (A5); ‖X_ref‖₂, half-load AC (A7); unstated (packet). The IV error is relative Frobenius on a 5×5 excited block (A5 Phase 1), while distances are spectral on 6×6. | A5 §1, A7 §2, packet §1.4 | Not in the glossary; **proposed addition** | One reference norm (spectral; AC nominal X₀) for every distance and error. **Major**: numbers across reviews are not directly comparable (A7's Baran–Wu topology 91 % vs A5's topology median 57 %). |
| TV12 | **Metric names drift:** J_rev^V (packet, A4) vs J_rev (A7, RD). T_ε is defined on estimator error (packet, A4) vs closed-loop cost (A7 amendment). | — | Proposed addition | One metric table (T3 above), frozen at pre-registration |
| TV13 | OFO (packet, A10, RD, A7) vs FO (A5, A4 rows) | — | — | Use OFO throughout. Minor. |
| TV14 | **Glossary "regime"** = "with an identifier in the scenario schedule". Reviews now depend on whether the *operator/learner* sees the label. | RD R3, A4 C-1, A10 C1, A5 | Definition too coarse | Amend: "regime label: always known to the simulator; observable or unobservable to the operator/learner (state which, with a source)". |

Search-query strings ("volt/var") and verbatim paper titles ("Var/Volt") are quoted correctly and are not violations. The manuscript should use one spelling, **Volt/VAR**. The Energies sample uses four variants.

---

## 5. Contradictions between reviewers that the Final Researcher must resolve

| # | Issue | Positions (evidence) | What the FR must decide |
|---|---|---|---|
| X1 | **Which certified set, and is a switched/dwell-time certificate needed?** | • **RD C3/R4:** structured set {cX₀ + E} plus a supervisory fallback with dwell time (Hespanha 2003) as *the* maths contribution.<br>• **A4 K3:** kill or restrict if keyed balls lack a switched/dwell-time proof.<br>• **A5 §3.1(4):** hull/vertex-pair certificate; wrong retrieval among declared regimes is stability-safe at ρ ≳ 0.052; fallback *optional*; maths novelty LOW.<br>• **A10 M1:** Thm C-2 cannot be a contribution without a delta over Chan 2025. | Adopt one certificate route, and state whether *any* theorem is claimed as a contribution. A5's hull route also **contradicts the NL premise** [ANALYSIS]: it needs every regime AC-modelled in advance, which makes an IMM/bank over those exact models a near-oracle baseline and leaves M1 little to learn. |
| X2 | **The I-026 window** | • **Packet:** 8–13 % of ‖X‖₂.<br>• **A5:** mis-specified; with a centred X₀ the bound is d ≲ 35 % (ρ = 0.05); use the set test.<br>• **A7:** audit used the packet's ball test; Baran–Wu topology 91 % "not inside one ball".<br>• **A5's hull** covers T5 at ρ > 0.052. | Freeze the test (set-based or vertex-pair; one norm, TV11), then re-run A7's audit with it. A7's "keyed balls needed" and A5's "one hull suffices" cannot both stand. |
| X3 | **Which regimes can carry the NL claim?** | • **Packet §4.1, RD R3(iv), A4 H-AC claim:** continuous or mixture cells (J_mix), where banks must quantise.<br>• **A5 §3.2:** load/PV regimes are 87 % scale with 0.0 % median memory value; only *directional* (topology-type) regimes matter.<br>• **A7:** SimBench continuous regimes move X by 1.3–3.8 %, "null by construction".<br>• **A4's own prediction table** also says null on load/PV. | A4's claim cell (continuous/mixture) is the cell A4, A5 and A7 predict empty. If the claim moves to directional, label-hidden regimes, these are *discrete* (switching), so banks do not need to quantise and **M1's stated edge over IMM (interpolation) disappears** [ANALYSIS]. The FR must restate what M1 could win on. |
| X4 | **Which label-hidden regimes exist?** | • **RD:** behind-the-meter PV, inverter availability, LV switching without telemetry.<br>• **A10, A7:** topology/tap labels are SCADA-known (unverified).<br>• My reading [ANALYSIS]: BTM PV is a scale-type regime (A5); inverter availability is normally known to the dispatching controller. **The only directional, plausibly hidden candidate is unmonitored LV switching.** But the recommended testbeds (A7, A4) are `case33bw` and SimBench **MV**-rural; LV-rural1 is a secondary case. | Name the regime family **with a source**, and pick a testbed where it occurs (an LV feeder becomes mandatory). Otherwise redirect (X5). |
| X5 | **Redirect target if C-1 fails** | • **A10, RD C5, A4:** go to C-O2.<br>• **A7 §4.1, A5 C1:** alternatively, re-target memory to a feedforward of a(t)/w(t) or a q\* warm start (A5: certifiable).<br>• **RD R1 and A5:** q\* memory gains little. | Is "feedforward memory" a third option? Its **novelty has not been assessed by A4** (no searches), and it is close to forecasting-plus-OFO. It should not be adopted before a search. |
| X6 | **Primary testbed** | • **RD C2:** unbalanced IEEE-123 as the main case, justified by *TSG* competitors.<br>• **A7, A4:** optional third feeder; unbalanced, which breaks A5's balanced theorems.<br>• **A10 M6:** `case33bw` alone is weak. | Under D-007 the TSG argument weakens, but Jena, Pei and Picallo still used IEEE-123. Decide main versus optional, and whether a three-phase theorem extension is in scope. |
| X7 | **Run matrix and compute** | • **RD R3:** 3×3×3 phase diagram, ≥ 10 seeds, "tens of CPU-h".<br>• **A7:** 720 runs (12 methods × 10 seeds × 2 feeders × 3 regime sets) ≈ 25–40 CPU-h.<br>• **A4:** about 23 mandatory baselines + 4 factorial NL variants ≈ 27 methods.<br>• **My arithmetic [ANALYSIS]** at A7's ≈ 2.1–3.3 CPU-min per one-year run: 27 cells × 27 methods × 10 seeds × 2 feeders ≈ 14,600 runs ≈ **510–800 CPU-h**, more than 10× RD's estimate. Learner overhead is unmeasured; GP and transformer baselines may dominate. | Cut methods or cells, shorten runs per cell, or move to the workstation. Pre-register which subset is main-text (≤ 8 methods in T5 and F6; the rest in Supplementary). |
| X8 | **K2 threshold and its ratification** | • **A7 ratifies** δ = 15 % on *relative J_rev reduction*.<br>• **A4** redefines K2 on *excess cost over the oracle* plus an absolute floor.<br>• **A10 M2:** 15 % may be unreachable (median sub-optimality 7.3 % at 15 % estimate error).<br>• **A5:** 0.0 % median on scale regimes.<br>• **ε:** A7 moves T_ε to closed-loop cost; A4 C-4 still lists ε for ratification; A5 ratifies K0 caps only relative and spectral. | A7 ratified a different metric from the one A4 now proposes. The FR must have the *final* K2/K0 definitions ratified by A5 and A7, and compute the ceiling before any run (A4, A10). |
| X9 | **Role of "nested learning" in the claims** | • **A10 condition 6:** remove NL from the claims; cite it as motivation.<br>• **RD R1:** NL memory (M1 + M2) is "the proposed lightweight associative memory" against in-context learning.<br>• **A4:** keeps M1 and M2 as the NL-specific mechanisms. | Decide the manuscript wording now. It drives the introduction and the keywords. My recommendation is §3.2 item 3. |
| X10 | **Primary versus backup** | • **RD, A5, A7:** C-AC primary, C-O2 fallback.<br>• **A4:** "C-O2 is the more likely final form".<br>• **A10:** C-AC only as a kill-test; C-O2 re-scored by a non-proposer.<br>• Under D-007 my re-score puts C-O2 ≥ C-AC (§2.4). | Commit to a kill-test programme with a shared figure set (§2.3) rather than to a paper type. |
| X11 | **Venue-specific reasoning now stale (D-007)** | • A10 §2: "would not survive TSG review".<br>• RD R2: "ambition for TSG".<br>• A10 M5 and the packet's 10-page criterion.<br>• Packet §5 row 1 ("the venue is now TSG") closed the RD argument for SI grid-forming fit, and **D-007 reopens it**. The SI lists "adaptive virtual inertia estimation" explicitly. | Re-read these under the Energies SI. The evidence standards (K0, K2, K3, baselines) **must not be relaxed** because the venue changed. Also, D-007 conflicts with D-003 (JCR Q1), which is still unresolved. |
| X12 | **Bibliographic duplicates** | • Chan et al.: arXiv 2503.24151 (A10, A5) vs CDC 2025, 10.1109/cdc57313.2025.11312302 (A4).<br>• Feng–Shi–Deka: arXiv 2602.10355 (packet) vs EPSR 2026, 10.1016/j.epsr.2026.113622 (A10 m3, no Crossref record). | Merge each into one bibliography entry with an alias. Cite the archival version when it is verified. |

---

## 6. Conditions (manuscript side) before Phase 2/3

1. **Single primary contribution, decided at Gate 1.** Energies length allows method + certificate-as-tool + protocol, but reviewers need one headline. In C-AC the protocol is a subsection.
2. **Pre-register the shared figure/table set** (§2.3), with axes and comparators fixed before any K2 run.
3. **Notation freeze:** adopt the TV2–TV8 and TV11–TV14 fixes in the pre-registration document. Namespace all review IDs in the Gate 1 decision.
4. **Claims ledger:** §3.1 is the maximum claim set and §3.2 is binding. Every manuscript novelty sentence must map to an A4 or RD search row.
5. **MDPI compliance items** go into the Phase 3 manuscript skeleton:
   - GenAI disclosure in Methods and Acknowledgments;
   - Data Availability Statement (SimBench, OPSD, code archive);
   - software versions (pandapower 3.5.6, SimBench 1.6.3, OpenDSSDirect 0.9.4, …);
   - an Abbreviations list.
6. **SI framing:** argue the SI link through safe learning, hybrid physics-AI, meta-learning and reconfiguration resilience. Never imply grid-forming. State simulation-only.

## 7. Verdict

**APPROVE WITH CONDITIONS**, as a kill-test programme with C-O2 as a co-equal outcome, not as a committed C-AC paper.
- Under D-007 both stories fit a median-length Energies article (about 9–10k words, 8–9 figures).
- C-AC has the stronger SI hooks (safe learning, hybrid AI, meta-learning, reconfiguration).
- C-O2 and the negative-result variant are weaker on the SI's "measurable improvements".
- The direction decision depends on X1, X3 and X4, which the FR must resolve first.

## Issues identified
1. ID and symbol collisions TV2–TV8 (Major for FR traceability), plus the norm/normalisation inconsistency TV11 (Major).
2. The run matrix implied by RD + A4 is about 10× RD's compute estimate (X7).
3. The A4 claim cell (continuous/mixture) contradicts the A5 and A7 evidence (X3).
4. D-007 makes the A1 matrix criteria "TSG fit" and "10-page fit" obsolete and reopens the SI grid-forming argument (X11).
5. MDPI requires GenAI disclosure in Methods and Acknowledgments. This needs the user's confirmation of how the multi-agent workflow will be described.

## Open questions
1. **User:**
   - How should GenAI assistance be disclosed (tools, versions, scope) under the MDPI rule?
   - D-003 (JCR Q1) and D-007 (Energies, JCR Q3) conflict. Is that conflict accepted?
2. **FR:** decide X1, X3, X4 and X9 before pre-registration.
3. **A4:** run a novelty search for the "feedforward memory" redirect (X5) if it stays an option.

## What I could not do
- I ran no experiments and no novelty searches.
- The Energies length sample (n = 12) is relevance-ranked, not random.
- I did not read MDPI's separate AI-policy page beyond the IFA text.
- My compute figure (X7) assumes one-year runs and ignores learner overhead.
- The SI-fit re-scores in §2.4 are my judgement.

## Sources consulted

| Source | Status |
|---|---|
| Energies Instructions for Authors, `https://www.mdpi.com/journal/energies/instructions`, fetched 2026-12-18 (HTTP 200, UA `research-client/1.0`) | **VERIFIED** (publisher page, read) |
| `_inputs/special_issue_page.txt` (SI text and keywords) | Project input, read |
| OpenAlex works query (source S198098182, 2025–2026, articles; 95 hits, top 12) | Queried 2026-12-18 |
| 12 Energies PDFs (DOIs 10.3390/en19235823, en18020333, en18154061, en19051170, en19133071, en19215252, en19071789, en19041036, en18164296, en18082135, en18030653, en18133481), via doi.org → mdpi.com | **VERIFIED** (DOI resolved, PDF downloaded, page and word counts measured). Used only for length statistics, not for scientific content. |
| All literature cited in §3 and §5 | As verified by A4, RD, A10 and A5 in their reports. **Not re-checked by A9.** |
| Project files | Briefs, A1 packet, the five Gate 1 reviews, DECISION_LOG D-007, `phase0/A9_review.md` §3.1 and §5, A2 Phase 0 (length), Phase 1 reports (grep only) |
