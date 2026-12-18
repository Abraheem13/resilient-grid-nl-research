# Final Researcher — Gate 0 Decision

| Field | Value |
|---|---|
| Agent | Final Researcher (Principal Investigator; gate authority) |
| Date | 2026-12-18 |
| Gate | Gate 0: Special Issue and reference-paper analysis (Phase 0) |
| Decision | **PASS.** The errata register (§4) is binding. The Phase 1 entry conditions (§7) apply. Gate 0 does not choose the direction, the title or the venue quartile. |
| Independence | I wrote none of the reviewed material. Every statement below marked [FR-CHECKED] was re-run or re-read by me against a primary source in this session. |

---

## 1. Inspection scope

**Read.**
- Governance: `docs/PHASE0_BRIEF.md` (incl. venue update D-004), `PROJECT_STATE.md`, `DECISION_LOG.md`, `ISSUE_TRACKER.md` (I-001 to I-019), `APPROVAL_GATES.md` (11 reviewer verdicts), `gate0/GATE0_INSTRUCTIONS.md`, `RESEARCH_LOG.md`.
- Deliverables: all 13 files in `AGENT_REPORTS/phase0/`. I read the headers, status lines, section structure and key-findings sections. The parts that bear on the Gate 0 criteria I read in full, e.g. A6 §0–§3 and §7.10, and A10 §4–§5.
- Gate 0 reviews: all 12 files in `AGENT_REPORTS/phase0/gate0/`. I checked the accept/reject lines and the errata texts.

**Primary sources re-checked by me.**
- `_inputs/nested_learning_neurips2025.pdf`: pp. 5, 9 and 10 as page images, plus p. 9 re-rendered at 400 dpi.
- Crossref API and arXiv API, User-Agent `research-client/1.0`.
- Numerical checks: `/tmp/claude-0/s/127954732872/scratchpad/fr/chk.py` (numpy).

**Not done by me.**
- I did not re-read the full 35-page paper or the arXiv long version.
- I did not re-run A7/A8 simulator measurements.
- I did not open any paywalled competitor full text. Like the agents, I have no access.

---

## 2. Deliverable checklist (Gate 0 criteria)

| # | Deliverable (file) | Required items | Covered | Gaps |
|---|---|---|---|---|
| 1 | Special Issue Analysis: `A2_special_issue_journal.md`, `A2_jcr_q1_venues.md`, `gate0/A2_gate0_review.md` | SI facts, 14 topics, 12 keywords, theme clusters, explicit and implicit evaluation expectations, guest-editor profile, journal analysis, ranking, competitive landscape, submission checklist | **Yes, for Energies SI.** All items are present and quoted from the input. After D-004, A2's Gate 0 review adds a verified TSG "Information for Authors" sheet: 10-page cap, overlength charges, single-anonymous review, hybrid OA $2,800, ORCID. | (i) **TSG JCR quartile NOT VERIFIED.** This conflicts with the user's hard "JCR Q1" requirement. (ii) IEEE AI-use policy, data/code and preprint policy, and TSG scope list not verified (hosts blocked). (iii) The guest-editor and Energies desk-reject analysis is now topical evidence only (erratum A2-E3). |
| 2 | Reference Paper Technical Analysis: `A6_reference_paper_technical.md`, `gate0/A6_arxiv_long_version_results.md` | Abstract, intro, motivation, related work, theory, equations, architecture, algorithms, figures, tables, methodology, results, ablations, appendices A–F, limitations, references. Also NL concepts: interconnected optimisation, associative memory and context compression, update-frequency levels, optimisers as modules, DMGD, CMS, self-modifying Titans, HOPE, validation. Also problem, why prior approaches fall short, contribution, assumptions, mechanism, validation, limitations and opportunities. | **Yes.** §1.2 maps the structure and appendices. §2 covers problem and motivation. §3 lists each claim with its evidence type. §4(a)–(j) covers every NL concept, incl. DMGD (Eq. 23) and self-modifying Titans (App. E). §5 gives the HOPE spec. §6 covers Tables 1–2, provenance and noise floor. §7 covers assumptions, limitations, the checklist and 27 errata. §8 covers transferability. I-015 is closed: the arXiv continual-learning, long-context and ablation evidence was read, with values given as visual estimates. | (i) The paper's reference list [2]–[120] has no lineage or self-citation analysis; only 4 were verified (A10-11; minor). (ii) Related work (App. A) is summarised only in its relation to SRWM. A3 cluster C1 partly compensates. (iii) OpenReview reviews were not retrieved (host blocked). |
| 3 | Mathematical and Architectural Breakdown: `A5_math_breakdown.md` (+ A6 §5) | Notation, equation audit, re-derivations, formal levels, clean abstraction, links to known theory, properties needed for control | **Yes.** Eqs. (1)–(82) are audited with numerical scripts. "Levels" is formalised with edge cases. A multi-clock abstraction is given. §6 lists the safety-critical properties the paper does not establish. | No merged A5 ∪ A6 errata table yet (I-004, Phase 3). The stability-bound convention needs pinning (§3, check C6). |
| 4 | Research Theme Mapping: `A1_theme_mapping.md` | SI themes mapped to NL principles with evidence; positioning; cross-report consistency | **Yes.** It includes a 21-item contradiction catalogue, each item answered in the Gate 0 reviews. | The mapping is against the Energies SI themes. The TSG scope list was not obtained, so the mapping against the actual venue is unchecked. |
| 5 | Initial Literature Map: `A3_literature_map.md`/`.csv`, `gate0/A3_literature_addendum.csv` | Verified map across clusters; gap signals; "NL in power systems?" check | **Yes.** 148 rows (147 works) plus 134 addendum rows (130 works), all marked VERIFIED. The addendum merges the RD, A4, A1 and A10 references. Gap statements are corrected (G2 and G12 withdrawn; G3, G4 and G6 narrowed). | (i) **No IEEE Xplore search** (refused or blocked). (ii) Closest competitors C4-17, N4-03, C3-12 and N-03 read at abstract level only (paywalled). (iii) No merged `refs.bib`. |
| 6 | Preliminary Research Opportunity Report: `A4_research_opportunities.md`, `gate0/A4_gate0_review.md` | Opportunities each checked against the literature; scored; preliminary only | **Yes.** O1–O7, a closest-prior-work check per opportunity, scoring with corrected values, and kill criteria K0, K2 and K3. No title is proposed. | The A4/RD disagreement is unresolved (I-013; Gate 1 matter). O5 identifiability analysis is still to do (I-017). Scores are indicative only (A10-12). |
| 7 | Research Feasibility Assessment: `A7_experimental_feasibility.md`, `A8_software_feasibility.md`, `gate0/A7_…`, `gate0/A8_…` | Datasets and simulators checked at source; baselines; metrics; statistics protocol; compute; software installs actually run | **Yes, measured.** Installs and timings were run in the container. ANDES GFM/VSG models initialise when added correctly (I-011 resolved). The seed rule is ≥10 headline runs and ≥5 ablation runs. | (i) No validated GFM case. Default REGF2 has an unstable ~77 Hz mode (I-018). (ii) `AndesEnv` on IEEE-39 crashes with zero action (I-014). (iii) Workstation OS, CPU and RAM unknown (I-007). (iv) OPSD/ENTSO-E terms unchecked. (v) No HIL (I-002, I-009). |
| — | Reviews by all agents; R&D Director recommendations | 10 agents + RD | **Yes.** There are 11 verdicts in `APPROVAL_GATES.md` (A1–A10, RD), all PASS WITH ERRATA. RD recommendations are in `gate0/RD_gate0_recommendations.md` (R1–R5). | Tracker statuses are stale: I-010 and I-012 still read OPEN though answered in the Gate 0 reviews, and PROJECT_STATE T10–T12 still read IN PROGRESS. These are administrative and the orchestrator should update them. |

**Conclusion.** All seven deliverables exist and cover their required items. None of the gaps is critical information that would mislead Phase 1. The gaps that matter for choosing a direction are classified in §5.

---

## 3. My spot-check results

| ID | What I ran | Outcome |
|---|---|---|
| C1 | **Crossref, 7 DOIs from different reports.** C4-17 10.1109/tcst.2026.3692709 (A3). N4-03 10.1109/naps73692.2026.11800014 (A4). R30 10.1016/j.joule.2024.11.002 (RD). R78 10.1016/j.egyai.2025.100671 (RD). ANDES 10.1109/TPWRS.2020.3017019 (A7). TSG IFA 10.1109/TSG.2026.3739916 (A2 Gate 0). NL 10.52202/085713-1565 (A6/A3). | **7/7 HTTP 200.** Title, venue, year and first authors match the reports. C4-17 is Alduaij, Chao, Weng, TCST 2026. The IFA is TSG 2026-11. NL is NeurIPS 38 (2025). |
| C2 | **arXiv API:** 2512.24695 (NL long version) and 2501.00663 (Titans). | **2/2 match.** NL v1 was published 2025-12-31T07:59:43Z, authors Behrouz, Razaviyayn, Zhong, Mirrokni. This also confirms the "Peilin" spelling (A6 E27). |
| C3 | **Random addendum rows** (seeded sample, Crossref): G0-024, G0-016, G0-119. | **3/3 match.** G0-016 first returned an empty response, likely a transient rate limit. A retry gave Wang & Wang, *Nonlinear Dynamics* 2026. In total, **12 references were re-verified, with no fabrication found.** |
| C4 | **PDF p. 5, Eqs. 7–8** (image). | **A5/A6 E2 confirmed.** The paper prints W_{t+1} = W_t − m_{t+1} and m_{t+1} = m_t − η∇. Together these move W along +∇, i.e. gradient ascent. |
| C5 | **PDF p. 9, Eqs. 27–29 and 31, and the C^(ℓ) definition** (image, plus 400-dpi crop). | **E7 confirmed:** GD on ‖Wx − ∇_yL‖² gives W(I − 2η′xxᵀ) + 2η′(∇_yL)xᵀ. Eq. 28 prints the opposite sign and the shrink term without a step size. **E9 confirmed:** the sum t = i − C^(ℓ)…i has C^(ℓ)+1 terms. **C^(ℓ):** the 400-dpi crop shows max_t C^(t)/f_ℓ. This confirms that **A6's original E8 ("circular max C^(ℓ)") was a misread** and that the accepted correction (A6 R1, A5 item 5) is right. At normal resolution the subscript is ambiguous, so this one needed the high-resolution check. |
| C6 | **Stability of the Eq. 71-type update** M ← M(αI − ηkkᵀ) − η(Mk − v̂)kᵀ (numpy, unit k). | The eigenvalue along k is α − 2η‖k‖². At α = 0.5, η‖k‖² = 0.9 it is −1.30 (expansive). At η‖k‖² = 0.74 it is −0.98. At α = 0.9 it is −0.98 for η‖k‖² = 0.94 and −1.02 for 0.96. This **confirms the bound η‖k‖² ≤ (1+α)/2** accepted by A1, A5, A6 and RD. **Caveat [FR]:** the factor 2 assumes the ½‖Mk − v̂‖² normalisation (A5's "paper's L2 gradient"). Without the ½, the eigenvalue becomes α − 3η‖k‖². The bound must be re-derived for the loss actually implemented. Also, ≤ gives only non-expansiveness: use strict contraction as in RD E-RD (§4). |
| C7 | **Newton–Schulz** (numpy, finite differences). | ∇‖OᵀO − I‖²_F = 4O(OᵀO − I) (FD error < 1e-9). One GD step of size 1/8 equals the cubic NS step 1.5O − 0.5OOᵀO exactly. This **confirms A5, A1 and the A6 R2 erratum.** |
| C8 | **Table 1, PDF p. 10:** recomputed averages of the 8 accuracy columns. | TTT 760M = **49.37 against a printed 47.32: the error is confirmed** (A6 E26). HOPE 760M = 52.25 (printed 52.26, rounding). HOPE 1.3B = 57.23. Titans 760M = 51.56. Titans 1.3B = 56.83 (printed 56.82). These are consistent with A6 §6.3. |
| C9 | **Errata consistency:** grep of every accept/reject line and of the stability, C^(ℓ) and NS statements across all Gate 0 files. | **No reviewer accepted contradictory corrections.** One rejection exists, A2 R6 "partly reject". It is consistent with A3's withdrawal of G2: A2's claim was restricted to Energies, while A3's map-level gap is withdrawn. One nuance remains: A5 writes "≤ (1+α)/2", meaning non-expansive, and RD requires ρ̄ < 1. These are compatible. The strict form is adopted in §4. |

---

## 4. Consolidated errata register (binding from Phase 1; source files are authoritative)

| Owner | Errata | Location | Key corrected statements |
|---|---|---|---|
| A1 | E-A1-1 … | `gate0/A1_gate0_review.md` §2 | The guard η‖k‖² < 1 is insufficient. Use (1+α)/2 or the implicit update. GFM insertion failure was a setup error. |
| A2 | A2-E1 … A2-E5+ | `gate0/A2_gate0_review.md` | The TSG OA fee is $2,800 (hybrid). Energies GE and desk-reject analysis is topical evidence only. TSG page limits are now verified. Theme clusters are renamed TC1–TC6. |
| A3 | G2 and G12 withdrawn; G3/G4/G6 narrowed; E-C1 erratum row; NL citation set to DOI 10.52202/085713-1565 | `gate0/A3_gate0_review.md`, `gate0/A3_literature_addendum.csv` | The remaining open gap is retention across recurring regimes with safety during adaptation. |
| A4 | E-A4-1 … E-A4-11; kill criteria K0, K2, K3 | `gate0/A4_gate0_review.md` | O1 is only conditionally feasible. RLS equivalence becomes "approximately emulated by". The HIL figure is a regex count. Indicative scores: O5+O2 3.75, O1+O2 3.20. |
| A5 | Three errata to own report; corrections to A1, A6 and RD | `gate0/A5_gate0_review.md` | η‖k‖² ≤ (1+α)/2 (Eq. 71, L2 loss). The C^(ℓ) "arXiv fix" is withdrawn. The C3-12 certificate needs full-text confirmation. |
| A6 | R1 (C^(ℓ)), R2 (Newton–Schulz), R4 (double shrinkage), severity upgrades E9/E11/E15; arXiv evidence report | `gate0/A6_gate0_review.md`, `gate0/A6_arxiv_long_version_results.md` | The CR prints max_t C^(t)/f_ℓ. NS equals a GD step of 1/8 on ‖OᵀO − I‖². The continual-learning evidence for NL is weak to moderate: no seeds, no error bars, baselines not re-run. |
| A7 | I-011 resolution; REGF2 ~77 Hz mode | `gate0/A7_gate0_review.md` | GFM models initialise when added. GFM work needs validated parameters and steps of 1 ms or finer. |
| A8 | A7/A8 timing reconciliation; IEEE-39 `AndesEnv` crash | `gate0/A8_gate0_review.md` | Timing differences come from the control interval and integration step (A9 T5). |
| A9 | Glossary, notation, ID scheme; fact resolutions F1–F13 | `A9_review.md` §3, §5 | Distinguish h, Δt_c, Δt_ℓ, τ_ℓ, C_ℓ and η_ℓ. "Kept six" becomes "kept five" (A4). |
| A10 | A10-1 … A10-14 | `A10_critical_review.md` §5 | Preconditions A10-1 to A10-4 carried into §7. |
| RD | E-RD-1 … E-RD-9 | `gate0/RD_gate0_recommendations.md` §2 | The D2 novelty sentence and the edge-compute claim are withdrawn. D2 is demoted to conditional backup. Stability requires ρ̄ < 1 or an implicit update. |
| **FR** | **FR-E1** | this file, §3 C6 | The stability bound is tied to the ½‖Mk − v̂‖² normalisation. Adopt the strict form **η_t‖k_t‖² ≤ (1+α_t)/2 − ε with α_t ≤ ᾱ < 1**, or the implicit update, re-derived for the implemented loss (I-004). |
| **FR** | **FR-E2** | this file, §3 C5 | Any statement of the C^(ℓ) definition must quote "max_t C^(t)/f_ℓ". It is implicit, not a printing error of the form "max C^(ℓ)". |

A merged A5 ∪ A6 equation-errata table is still owed (I-004). It is not a Gate 0 blocker.

---

## 5. Unresolved issues, classified

**(a) Blocking Gate 0: none.** No deliverable is missing, and no confirmed factual error remains uncorrected in the errata. The reviewed references are genuine (12/12 by me, 17/17 by A10, and the orchestrator's samples).

**(b) Preconditions for Gate 1 (direction choice).**
1. **JCR quartile of IEEE TSG is unverified** (I-005, A10-1). It is the user's hard requirement, and D-004 accepts the risk only provisionally.
2. **No IEEE Xplore novelty search** (I-016, A10-2). Until one is run, every gap must read "not found in Crossref/OpenAlex/arXiv".
3. **Closest competitors are unread in full:** C4-17, N4-03, C3-12 (weight-independent certificate) and N-03 (I-006, I-010, A10-3).
4. **The A4 vs RD direction disagreement is open** (I-013), along with RD's new "model-layer keyed multi-rate adaptation" option, whose novelty has not been searched.
5. **The NL-specific falsifiable contribution and identifiability are not stated** (I-017, A10-6/7). This needs K0 (excitation), K2 (matched-budget ablation against multi-forgetting-factor RLS, an NLMS bank and an oracle regime bank) and K3 (certificate).
6. **Recurring-regime data with revisits is not identified or quantified** (A10-14), and the OPSD/ENTSO-E licence terms are unchecked.
7. **Simulator readiness:** a validated GFM case is needed before O1 or D2 is eligible (I-018), and the IEEE-39 `AndesEnv` crash must be diagnosed before any IEEE-39 design (I-014).
8. **Evidence-bar framing:** the user must answer on HIL access (I-002, I-009). Otherwise the work is framed as software-in-the-loop RMS simulation.
9. **TSG scope list, AI-use policy and data/code policy are unread** (I-003). The theme mapping must be rechecked against the TSG scope.

**(c) Later phases.**
- **Phase 3:** I-004 (first-principles derivations with gradient checks; merged errata); FR-E1; I-019 (10-page design).
- **Phase 4:** I-007 (GPU OS, torch/CUDA pin); I-008 (thread count, idle timing); repository licence against ANDES GPL-3.0.
- **Phase 1, minor:** NL reference-list lineage and self-citation breakdown (A10-11); merged `refs.bib`; adoption of the A9 glossary.
- **Phase 6:** IEEE AI-disclosure compliance (I-003).

---

## 6. Formal decision

**GATE 0: PASS.**

Justification:
1. All seven deliverables are present and cover their required items (§2). The Reference Paper Technical Analysis covers every listed NL concept, the experiments and the appendices. I-015 closed the arXiv evidence gap.
2. The core technical findings survive my independent checks against the primary PDF and APIs (§3): the equation errors E2, E7 and E9, the Table 1 TTT arithmetic error, the stability bound, and Newton–Schulz.
3. The one primary-source misreading I re-examined (A6's C^(ℓ)) had already been caught and corrected in the errata.
4. No fabricated references were found. The errata are mutually consistent.
5. All 11 reviews are filed (all PASS WITH ERRATA), and the R&D Director's recommendations are submitted.
6. The remaining gaps are either inputs for the direction choice, which is a Gate 1 matter, or downstream engineering. They would mislead Phase 1 only if Phase 1 chose a direction or claimed novelty before resolving them. §7 forbids that.

This PASS does not approve any direction, title, novelty claim or venue quartile.

---

## 7. Phase 1 entry conditions

1. The errata register in §4 is binding. Phase 1 documents cite corrected statements, never superseded text, and use the A9 glossary (τ_ℓ, C_ℓ, η_ℓ; h, Δt_c).
2. **No direction may be selected at Gate 1, and no novelty claim made, until** precondition items (b)1–(b)3 are closed or explicitly waived by the user in writing (recorded in DECISION_LOG).
3. A3 runs, or the user supplies, an IEEE Xplore search for each Gate 1 candidate (O5+O2, O1+O2, RD model-layer option). It records the query strings and hit counts.
4. A4 and A1 deliver a Gate 1 packet with one falsifiable NL-specific hypothesis per candidate. Each hypothesis has kill criteria K0, K2 and K3, and the mandatory baselines: multi-forgetting-factor RLS, an NLMS/regime bank and an oracle regime bank.
5. A7 identifies a real dataset with recurring regimes and quantifies the recurrence, or declares that the sequences are synthetic.
6. A7 and A8 deliver one validated GFM case, with parameters and a fine step, before O1 or D2 can be ranked. A8 diagnoses the IEEE-39 `AndesEnv` crash.
7. The stability guard for any adaptive-memory method follows FR-E1 (strict contraction or implicit update, convention-specific).
8. The orchestrator updates the tracker statuses (I-010, I-012, T10–T13) and records this decision in `APPROVAL_GATES.md`.

**User inputs required**
- **U1.** Check the JCR quartile and category of IEEE Transactions on Smart Grid (Clarivate or library), and say which JCR category counts. Alternatively, confirm in writing that you accept the unverified quartile.
- **U2.** Full texts via library: C4-17 (10.1109/tcst.2026.3692709), N4-03 (10.1109/naps73692.2026.11800014), C3-12 (10.1109/tcns.2023.3338240) and N-03 (10.4018/979-8-3373-9200-4.ch008).
- **U3.** IEEE Xplore search access, or run the provided queries yourself.
- **U4.** HIL or real-time platform access, and MATLAB/Simulink/PSCAD licences (OQ-1, OQ-2). Otherwise approve software-in-the-loop framing.
- **U5.** RTX 5080 workstation: OS (Linux, WSL2 or Windows), CPU cores, RAM, driver version (OQ-4, I-007).
- **U6.** Repository licence choice given ANDES GPL-3.0 (OQ-5).
- **U7.** If available, the IEEE AI-generated-content policy text, and the TSG scope and data/code policy.

---

## Sources consulted (verification status)
- `_inputs/nested_learning_neurips2025.pdf` pp. 5, 9 (also at 400 dpi), 10: **read by FR**.
- Crossref `api.crossref.org/works/<DOI>` for 10.1109/tcst.2026.3692709, 10.1109/naps73692.2026.11800014, 10.1016/j.joule.2024.11.002, 10.1016/j.egyai.2025.100671, 10.1109/TPWRS.2020.3017019, 10.1109/TSG.2026.3739916, 10.52202/085713-1565, plus addendum DOIs (G0-016 10.1007/s11071-026-12320-2, G0-024, G0-119): **VERIFIED (FR, 2026-12-18)**.
- arXiv `export.arxiv.org/api/query?id_list=2512.24695,2501.00663`: **VERIFIED (FR)**.
- All project files listed in §1.
