# A10 — Independent Critical Review of the Phase 0 Package (Gate 0)

| Field | Value |
|---|---|
| Agent | AGENT 10 |
| Role | Independent Critical Reviewer (acting as a strict external journal reviewer) |
| Date | 2026-12-17 |
| Deliverable covered | Gate 0 critical review of the whole Phase 0 package (Gate 0 instructions §1, §3, §4, §5; §2 not applicable) |
| Status | **COMPLETE.** Limits are listed under "What I could not do". |
| Verdict | **PASS WITH ERRATA** (§5). There are no CRITICAL issues. Nine MAJOR issues must be corrected or explicitly carried into Phase 1 before any novelty or venue claim is made. |

Labels: **[CHECKED]** = I re-checked it myself in this task against a primary source; **[A]** = my analysis.

---

## 1. Scope reviewed

**Reports read in full:**
- A1_theme_mapping, A2_special_issue_journal, A2_jcr_q1_venues, A3_literature_map (.md; .csv header and sample rows), A4_research_opportunities, A5_math_breakdown, A6_reference_paper_technical, RD_director_scan.
- A7_experimental_feasibility: §0–§7.
- A8_software_feasibility: §0, §1, §6, §9, issues and limits.
- ISSUE_TRACKER.md, DECISION_LOG.md, PROJECT_STATE.md, docs/PHASE0_BRIEF.md, GATE0_INSTRUCTIONS.md.

**Primary-source re-checks I ran myself (2026-12-17):**

| # | Claim (owner) | How I checked it | Result |
|---|---|---|---|
| V1 | C4-17, Alduaij/Chao/Weng, TCST 2026 (A1, A3, A4) | Crossref `/works/10.1109/tcst.2026.3692709` | VERIFIED: title, journal and authors match; issue 2026-07 |
| V2 | N4-01, OAJPE 2025 (A4) | Crossref | VERIFIED |
| V3 | N4-03, NAPS 2026 (A4) | Crossref | VERIFIED: title, authors Alduaij and Weng, 2026-10 |
| V4 | N4-05, TPWRS 2025 (A4) | Crossref | VERIFIED: Feng, Cui, Cortés, Shi |
| V5 | N4-06, TSG 2026 (A4) | Crossref | VERIFIED: Breesam et al., IEEE TSG, 2026-05 |
| V6 | N4-15, TSG 2026 (A4) | Crossref | VERIFIED |
| V7 | N4-19 / A1-NEW, TSTE 2025 (A1, A4) | Crossref | VERIFIED |
| V8 | N4-28 / A1-NEW, ECM-X 2026 (A1, A4) | Crossref (succeeded on the second try) | VERIFIED |
| V9 | N4-31, multi-forgetting RLS, CDC 2015 (A4) | Crossref | VERIFIED |
| V10 | N4-17, arXiv 2412.00629 (A4) | arXiv `id_list` | VERIFIED |
| V11 | R10 (2612.14959), R9 (2612.20740), R17 (2610.36109), R18 (2610.03713) (RD) | arXiv `id_list` | VERIFIED: all four titles match; dates 2026-10/12 |
| V12 | R44 Zenodo DOI (RD) | doi.org | Resolves: HTTP 302 to zenodo.org. Content not readable (host blocked) |
| V13 | 10.3390/en19174228 (A2 §7 #1) | Crossref | VERIFIED: Chand et al., Energies 2026 |
| V14 | 10.1080/14786451.2026.2670834 (A2 §4.2, GE paper) | Crossref | VERIFIED: "Ahshan" is in the author list |
| V15 | 10.1109/tsg.2024.3466768 (A2 JCR) | Crossref | VERIFIED |
| V16 | Nested Learning (NL), DOI 10.52202/085713-1565 (A6) | Crossref | VERIFIED: NeurIPS 38 |
| V17 | A2: Energies "Highest JCR: Q3" | Fetched https://www.mdpi.com/about/journals and read the Energies row | CONFIRMED: the row reads `1996-1073 / 3.9 / 8.3 / Q3 / 2008`. This is MDPI's self-report, not Clarivate |
| V18 | A6: the 760M baseline rows in NL Table 1 are copied from Titans | Downloaded arXiv:2501.00663v1 PDF and compared all six 760M rows, all 11 columns (Transformer++, RetNet, DeltaNet, TTT, Samba∗, Titans-LMM) | CONFIRMED: identical to two decimals |
| V19 | A6: TTT 760M Avg is wrong | Recomputed the mean of the 8 accuracy columns | CONFIRMED: 49.37, against 47.32 printed in both Titans and NL |
| V20 | A5/A6: Eqs. (7)–(8) give gradient ascent | Read PDF p. 5 | CONFIRMED: W_{t+1} = W_t − m_t + η∇ |
| V21 | A5 E8: Eq. (28) does not follow from Eq. (27) | Read PDF p. 9 image and re-derived. One GD step of size β on ‖Wx−u‖² gives W(I − 2βxxᵀ) + 2βuxᵀ. Matching (28) needs 2β = 1 and 2β = −η at once | CONFIRMED: no β > 0 works |
| V22 | A5 E9: Eq. (31) sums C+1 terms; C^(ℓ) definition | Read PDF p. 9 image | CONFIRMED. The sum runs from t = i − C^(ℓ) to i. The CR prints **C^(ℓ) := max_t C^(t) / f_ℓ** (A1 and A5 are right, A6 is wrong) |
| V23 | A5 E20: Eqs. (73)/(74)/(77) index the future | Read PDF p. 34 image | CONFIRMED: the index C×⌈t/C⌉ points to the end of the current chunk, while the text on p. 33 says "previous chunk" |
| V24 | A5 E21: Eq. (76) has the wrong sign | Read PDF p. 34 image. For L = −⟨Mk, v⟩ the paper states the gradient is vkᵀ (true gradient −vkᵀ) and updates with −η v̂ kᵀ | CONFIRMED: the update is gradient ascent on the stated objective |

All 17 references I re-queried (V1–V16) resolved and matched the reports. **I found no fabricated reference.** All six equation claims I re-derived (V20–V24) stand.

---

## 3. Independent assessment of the reports

### 3.1 Errors or overclaims found in individual reports

| Report | Finding | Evidence |
|---|---|---|
| A6 | **The C^(ℓ) definition is misread.** A6 E8 and §4g say the CR prints "max C^(ℓ)/f_ℓ" and that arXiv "corrects" it. The CR already prints max_t C^(t)/f_ℓ. The real defects are self-inclusion, the time-index clash, and the units (A5). | V22 |
| A6 | **Wrong Newton–Schulz factor.** A6 §4e/E15 gives one GD step on ‖OᵀO − I‖² as (1+2ζ)g − 2ζggᵀg. The true gradient is 4O(OᵀO − I), so A5's (1+4ζ) is right. A1 also checked this numerically. | A1 §2 #3; A5 §2.2.11 |
| A6 | **"Without disclosure" is stronger than the text supports.** NL p. 10 says "We follow recent sequence modeling studies [28, 67, 68] and report the results of HOPE and baselines". That hints at reuse but does not state it. The correct wording is "without *explicit* disclosure that the baseline numbers are reused from [28]/Miras/Atlas". | `_inputs/…txt` l. 558–560 |
| A6 | **Severity under-rated.** Eq. (31) C+1 terms is rated "C" (cosmetic). Implemented literally, it double-counts chunk boundaries, so it changes behaviour. It should be "S". | V22; A5 E9 |
| A3 | **The reference paper is cited as an arXiv preprint.** C1-01 cites NL as "arXiv preprint (venue per OpenAlex …)" with no DOI. The authoritative record is NeurIPS 38, DOI 10.52202/085713-1565. The same pattern applies to other ML venue attributions. | V16 |
| A3 | **Gap G2 is overstated.** G2 says CL for fast frequency control is missing; it is contradicted by verified works (V7, V8). G6 was rated "partial counter-example", which understates C4-17 plus N4-01–N4-06. | A1 §2 #9; A4 §0 |
| RD | **D2 novelty sentence is falsified.** "No work found that adapts these parameters continually at several separated learning rates with a stability-by-construction argument" is contradicted by C4-17 and N4-03 (abstract level). | V1, V3 |
| RD | **The stability guard is not sufficient.** The guard \|α − η‖k‖²\| ≤ 1 misses the second kkᵀ term in Eq. (71) and the feedback through self-generated values. | A5 §2.2.12 |
| RD | **Edge-cost argument rests on an unsupported claim.** It uses App. C "cost ∝ 1/f", which A5 shows is unsupported and inverted with respect to Def. 2. | A5 E25 |
| RD | **Table 1 summary omits a loss.** At 1.3B, Samba beats HOPE on BoolQ. RD's plan is also still anchored to the Energies deadline and readership. | A1 §2 #5, #16 |
| A4 | **Combination scoring inflates the primary pick.** "O5 + O2" gets Novelty 4, while O5 alone gets 3 and O2 alone gets 4. Scoring a combination with the better component's novelty is generous [A]. The weights are A4's own choice. The ranking O5 > O1 survives A4's own sensitivity test, so this is minor. | A4 §5 |
| A4 | **O5's NL content is thin.** A4 itself concedes that linear multi-rate learning equals multi-forgetting-factor RLS (N4-31/32). Once self-modification, deep optimisers and HOPE are excluded (A1 §1.4), the NL-specific remainder of O5 is: (i) per-level retention across recurring regimes and (ii) meta-learned initial states. Neither report states this explicitly as the falsifiable NL contribution. | A4 §0.3; A1 §3.3 |
| A4 | **Identifiability is not treated for O5.** O5 relies on "exploration-free" learning from passive measurements. A5 P7 flags persistent excitation and identifiability as a known failure mode ("bursting"), and A4 discusses it only for O7, not for O5. Steady-state feeder data is poorly exciting. | A5 §6 P7; A4 §3 O5/O7 |
| A7 | **GFM readiness is overstated.** "ANDES … has grid-forming models … stock … cases" and the E2 budget ("IEEE-39 with GFM/VSG") read as ready to use. A1 measured 0 bundled GFM cases and a failed insertion (I-011). E2 is an extrapolation from Kundur with no GFM units. | A1 §2 #11–13 |
| A7 | **The HIL statistic is crude.** "18/100" comes from a regex on 100 of 279 abstracts, yet I-009 and A4 use it as a decision weight. | A7 §2.2 |

### 3.2 Overclaiming and unsupported assumptions across the package
1. **Absence-based novelty.** Every gap in A3, A4 and RD rests on OpenAlex, arXiv and partial Semantic Scholar. **IEEE Xplore, the target venue's own database, was never searched.** A4 found 6 close works that A3 and RD both missed, which shows how fragile the coverage is. No "not found" statement may enter Phase 1 documents as a gap without an Xplore search.
2. **C4-17 and N4-03 were read at abstract level only.** A4's inference that C4-17's "multi-timescale" means nested control loops rather than learning rates is labelled [A], but it is load-bearing for O1 and O3.
3. **"Recurring regimes" is assumed, not evidenced.** The core NL hypothesis (retention across revisits) needs regimes that actually recur. Recurrence is asserted (A3 §2, A1, A4), but no source quantifies it: how often feeder topologies or inertia levels revisit a prior state. Topology recurrences would be synthetic.

---

## 4. Missing critical information (Phase 0 checklist)

| Checklist item | Status | Gap |
|---|---|---|
| Special Issue analysis | Done for Energies (A2, thorough, quotes checked against inputs) | **No equivalent analysis of the actual target venue (IEEE TSG).** Missing: scope statement, regular-paper page limit and over-length charges, review model, AI-use disclosure policy, data and code policy, and whether protocol, benchmark or negative-result papers are in scope. I-003 still cites MDPI policy. |
| Full reference-paper study | Strong on the main text, Tables 1–2, Figs. 1–3, Apps. A–F and the checklist (A6) | (a) **The paper's reference list [2]–[120] is not analysed.** Only 4 references were verified, with no self-citation or lineage breakdown. (b) **The arXiv long version's continual-learning and long-context evidence (arXiv Figs. 6–10, Table 6 ablation) was not inspected.** This is the only reference-paper evidence for the hypothesis every candidate direction rests on. (c) OpenReview reviews were not retrieved (host blocked). |
| Math breakdown | Strong (A5); independently confirmed (V20–V24) | No merged A5 ∪ A6 errata table, and A6's errors (§3.1) are not yet corrected. |
| Theme mapping | Done (A1) | Adequate. |
| Literature map | Done (A3, 148/148 verified) | **The map is fragmented.** A3, the RD references (R7, R9, R44, R46, R54) and A4 (N4-01–N4-33) are disjoint. The 6 closest O1 competitors are not in the map. No Xplore coverage. |
| Opportunity report | Done (A4) with a recorded disagreement with RD (I-013) | Identifiability for O5; the NL-specific contribution statement (§3.1). |
| Feasibility | Done (A7, A8, with measurements) | No working GFM case (blocks O1). For O5, regime data with revisits is unidentified, and OPSD/ENTSO-E terms are unchecked. Workstation specifications are unknown. |

---

## 5. Issues, mandatory corrections and verdict

| ID | Severity | Issue | Mandatory correction |
|---|---|---|---|
| A10-1 | MAJOR | The target venue (IEEE TSG) is unverified against the user's hard JCR-Q1 requirement, and there is no TSG journal analysis (§4). | The user confirms the quartile and category in JCR (A1 P0-1). A2 produces a TSG author-guideline and policy sheet once sources are reachable, or the user supplies it, before Gate 1. Re-target I-003 to IEEE policy. |
| A10-2 | MAJOR | IEEE Xplore was never searched; novelty gaps are absence-based on non-IEEE indexes (§3.2-1). | Run an Xplore search (user library or an allowed host) for each Gate-1 candidate before any gap is stated. Until then, every gap is labelled "not found in OpenAlex/arXiv". |
| A10-3 | MAJOR | C4-17 and N4-03 are unread; O1 and O3 novelty depends on them. | Full-text reading via the user's library before O1/O3 can be selected; answer A4 §4.1 points (a)–(e). |
| A10-4 | MAJOR | The literature map is fragmented and misses the closest works (§4). | A3 merges RD R-refs and A4 N4-refs into one verified CSV; corrects G2 and G6; cites NL via DOI 10.52202/085713-1565. |
| A10-5 | MAJOR | The arXiv long version's CL and long-context experiments and ablation (Figs. 6–10, Table 6) were not inspected. | A6 (Phase 1) reads them, values included, and states what evidence NL actually offers for retention. |
| A10-6 | MAJOR | O5 (A4 primary) is missing an identifiability and persistent-excitation analysis for exploration-free learning. | Add it as a Phase-1 kill criterion alongside Q5.1/Q5.2. |
| A10-7 | MAJOR | The NL-specific falsifiable contribution is not stated, so there is a risk that "NL-inspired" is only vocabulary. | Gate-1 packet states the residual NL ingredient (per-level retention across revisits; meta-learned priors) and the ablation that isolates it against multi-forgetting-factor RLS, a regime-indexed lookup and an N4-05-style bank. |
| A10-8 | MAJOR | The RD stability guard is not sufficient, and RD's cost argument relies on the unsupported App. C bound. | Adopt A1 §4 D/E: implicit update, no self-generated targets, worst-case per-tick cost. RD issues errata and re-baselines to TSG. |
| A10-9 | MAJOR | GFM simulation readiness is unproven (0 GFM cases; failed insertion); the A7 E2 budget is extrapolated. | A7/A8 author and validate one GFM case against a published response before O1 is eligible at Gate 1. |
| A10-10 | MINOR | A6 errors: C^(ℓ) misread, Newton–Schulz factor, (31) severity, "without disclosure" wording. | A6 erratum; merged A5 ∪ A6 errata table (I-004/I-012). |
| A10-11 | MINOR | The reference list of NL ([2]–[120]) is not analysed. | A6/A3 add a lineage and self-citation breakdown in Phase 1. |
| A10-12 | MINOR | Crude statistics are used as decision weights (18/100 HIL regex; A4 combination scoring). | Label them as indicative in the Gate-1 packet; report A4's sensitivity results. |
| A10-13 | MINOR | RD's Table 1 summary omits the BoolQ loss. | Take NL performance statements only from A6 §6.3. |
| A10-14 | MINOR | "Recurring regimes" is asserted without data (§3.2-3). | Phase 1 identifies the data source and quantifies recurrence, or declares the sequences synthetic. |

**Verdict: PASS WITH ERRATA.**
- The package is complete against the seven Phase 0 deliverables.
- The references I re-checked are genuine.
- The core technical findings hold under independent re-derivation: the equation errors, the copied baselines, the TTT arithmetic error, and Energies at JCR Q3 as reported by MDPI.
- Limits are disclosed honestly throughout.
- None of the issues above would mislead Phase 1 *provided that* A10-1 to A10-4 are carried as explicit preconditions: no novelty or venue claim before the Xplore search, the C4-17 full text and the JCR confirmation. If Phase 1 proceeds to direction selection without them, I would rate the package FAIL for Gate 1.

---

## Issues identified
See §5 (A10-1 to A10-14).

## Open questions
1. Can the user provide IEEE Xplore and library access (C4-17, N4-03, TSG author guidelines) and a JCR check for TSG?
2. Does Gate 1 accept that NL's contribution to the chosen direction may reduce to "multi-rate retention + meta-learned priors", tested against classical multi-rate baselines?

## What I could not do
- I did not re-read A7 §8–§11, A8 §2–§5 and §7–§8 in detail, or the full A3 CSV (148 rows). I sampled them instead.
- I did not re-run A5's numerical scripts. My equation checks were analytical, from the PDF page images.
- I did not check Miras or Atlas for the 1.3B baseline rows; only the Titans 760M rows were compared.
- I could not read the R44 Zenodo content (zenodo.org blocked), OpenReview reviews, IEEE Xplore, or Clarivate JCR.

## Sources consulted
- Crossref `/works/<DOI>` for V1–V9 and V13–V16: VERIFIED.
- arXiv `export.arxiv.org` `id_list` for V10–V11: VERIFIED.
- doi.org for V12: resolves.
- https://www.mdpi.com/about/journals (V17): read.
- arXiv:2501.00663v1 PDF (V18–V19): read; kept in scratch, not committed.
- `_inputs/nested_learning_neurips2025.pdf` pp. 5, 9, 33, 34 (images and text), and `_inputs/nested_learning_neurips2025.txt` l. 555–560: read.
- Scratch: `/tmp/claude-0/s/127954732872/scratchpad/a10/`.
