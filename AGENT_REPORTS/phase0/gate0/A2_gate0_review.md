# A2 — Gate 0 Review

| Field | Value |
|---|---|
| Agent | A2 (Special Issue and Journal Specialist) |
| Date | 2026-12-17 |
| Scope | Responses to criticism of `A2_special_issue_journal.md` and `A2_jcr_q1_venues.md`; A10 precondition (1) / A10-1 / I-016: IEEE TSG author facts; restatement of I-003 |
| Verdict | **PASS WITH ERRATA** (§5) |

Labels used in this review:
- **[FACT]**: read by me today from the named source.
- **[A9-REPORTED]**: read by A9, not re-read by me.
- **[ANALYSIS]**: my interpretation.

---

## 1. Scope reviewed and primary sources I re-checked

- **Criticism read:** A10_critical_review (§3–§5, A10-1, V13–V15, V17), A9_review (T6, F10, F11, §4), A1_theme_mapping (§2 items 9 and 16; §4 items F and H; P0/P2 questions), ISSUE_TRACKER (I-003, I-005, I-016) and DECISION_LOG D-004.
- **New primary source: TSG "Information for Authors" (IFA).** This is the publisher's page printed in the journal itself: *IEEE Trans. Smart Grid* **17(6), p. C3, Nov. 2026**, DOI **10.1109/TSG.2026.3739916**.
  - VERIFIED at Crossref: title, vol. 17, issue 6, page C3-C3.
  - Full text read from `https://ieeexplore.ieee.org/ielx8/5165411/11751706/11751707.pdf?arnumber=11751707` (HTTP 200, 1-page PDF).
- **TSG "Publication Information"** (DOI 10.1109/TSG.2026.3739914, p. C2; PDF at the same ielx8 path, arnumber 11751708). Read for the editorial board and publication frequency.
- **Text copies are in scratch only:** `/tmp/claude-0/s/127954732872/scratchpad/g0/pdf/ifa.txt` and `/tmp/claude-0/s/127954732872/scratchpad/g0/pdf/pubinfo.txt`. Scratch can be cleared, so the orchestrator may want to save the IFA PDF into `_inputs/`.

## 2. Responses to criticism of my reports

| # | Criticism (source) | Response | Corrected statement / evidence |
|---|---|---|---|
| R1 | A10-1, I-016: no TSG analysis; IEEE page limits, review model and charges unverified | **ACCEPT; now partly resolved** | See §3. Page limits, overlength charges, review model, OA model and fee, ORCID and file formats are now **VERIFIED from the publisher's IFA**. Still unverified: the scope list, AI-use policy, template details, data/code policy and article types. |
| R2 | A9 F10: TSG APC. I gave 2645 USD from OpenAlex; IEEE Xplore metadata says 2800 | **ACCEPT** | **Erratum A2-E1:** TSG is a hybrid journal. The open-access fee is **"$2,800 OA fee"** [FACT, IFA]. "No OA payment is required for Traditional submission" [FACT, IFA]. The OpenAlex figure of 2645 USD is withdrawn. The IFA prints a dollar sign but not "USD"; USD is my reading [ANALYSIS]. |
| R3 | A9 F11: TSG Impact Factor 10.1 from IEEE Xplore metadata | **ACCEPT as A9-reported** | I did not re-read that record: my own request to the same Xplore metadata endpoint on 2026-12-16 was refused by this session's permission system, so I did not repeat it. IF 10.1 is [A9-REPORTED], year not stated. **The quartile is still NOT VERIFIED (I-005).** |
| R4 | A9 T6: my theme clusters C1–C6 clash with A3's literature clusters C1–C8 | **ACCEPT** | **Erratum A2-E2:** rename my SI theme clusters to **TC1–TC6**, with A1's TC1a/b/c and TC5a/b. |
| R5 | A1 #16 and §4 H: the guest-editor and Energies-centred analysis (A2 §4.3, §8) no longer applies after D-004 | **ACCEPT** | **Erratum A2-E3:** A2_special_issue_journal §4 and §8 remain valid only as **topical-scope evidence**. Guest-editor alignment, the Energies desk-reject analysis and the Energies submission checklist (§9) are **superseded by D-004** and are not selection criteria. Likewise, the A2_jcr shortlist ranking (Smart Cities #1) is superseded by the user's choice of TSG. |
| R6 | A1 #9: "CL for fast frequency control missing" is attributed partly to A2 §7 | **PARTLY REJECT** | My statement was explicitly restricted: no **Energies** paper found via OpenAlex relevance search, "not proof of absence" (A2 §7). The two counter-examples are in IEEE TSTE (10.1109/tste.2024.3488062) and ECM-X (10.1016/j.ecmx.2026.101896), not Energies; A10 V7/V8 Crossref-verified both. So my scoped claim stands. **Clarification A2-E4:** the Energies-only result must not be cited as a general gap. Outside Energies, continual learning for frequency control exists (TSTE 2025; ECM-X 2026). |
| R7 | A10 V13–V15, V17: my DOIs and the Energies "Highest JCR Q3" | No correction needed | A10 independently confirmed all four. |
| R8 | A2_jcr §3: "IEEE page limits / overlength charges: NOT VERIFIED" | **Superseded by new evidence** | **Erratum A2-E5:** now verified; see §3 rows 2–3. |

## 3. A10 precondition (1): IEEE Transactions on Smart Grid, verified facts

All rows are [FACT], from the TSG IFA, Nov. 2026 (DOI 10.1109/TSG.2026.3739916), unless marked otherwise.

The IFA itself warns: "CHECK THE PES AUTHOR'S KIT (http://www.ieee.org/pes) FOR THE LATEST DETAILS". The Author's Kit is on a blocked host.

| Item | Verified content (quoted where load-bearing) |
|---|---|
| 1. Publisher / society | IEEE Power & Energy Society. TSG is listed among PES's "three bi-monthly publications". Publication Information p. C2: "published bimonthly". (A9 reports `electronicFrequency` "6", which is consistent.) |
| 2. **Page limit** | "TRANSACTIONS papers are limited to **10 pages at submission**. Papers exceeding 10 pages will be **returned without review**. Revised papers submitted in response to Revise and Resubmit decisions may exceed 10 pages." |
| 3. **Overlength charges** | Mandatory: "$250 per each page in excess of the first 12 published pages for papers submitted January 1, 2024 or later. Payment of these charges is not negotiable or voluntary." Voluntary (not obligatory): "$110 per page, for the first 12 published pages". Colour figures online are free. |
| 4. **Review model** | "Each published article was reviewed by a minimum of two independent reviewers using a **single-anonymous** peer review process, where the identities of the reviewers are not known to the authors, but the reviewers know the identities of the authors. Articles will be screened for plagiarism before acceptance." |
| 5. **Open access** | "This publication is a **hybrid** journal, allowing either Traditional manuscript submission or Open Access (author-pays OA)… commit to pay the **$2,800 OA fee**… Any other application charges (such as over-length page charges) will be billed separately." Traditional route: no OA payment; content available to subscribers via IEEE Xplore. "Corresponding authors from low-income countries are eligible for waived or reduced open access APCs." |
| 6. **Template / format** | "Basic guidelines … are provided in **Part 4 of the Author's Kit** … An example of the desired layout for papers is provided in PDF format and as a Microsoft Word template." At submission, upload a word-processing file (".doc, .rtf, or .ps") to ScholarOne, which converts it to PDF (under 1 MB recommended). At acceptance: "Latex or Microsoft Word source file", PDF, graphics, and "biosketches and photos of all authors". **The LaTeX class and the details of Part 4 are NOT VERIFIED** (Author's Kit blocked). |
| 7. **ORCID** | "All IEEE journals require an … ORCID for all authors." |
| 8. Copyright | IEEE Copyright Form required (traditional route). |
| 9. Graphical abstract | "This journal accepts graphical abstracts and they must be peer reviewed." |
| 10. Short format | The PES IFA describes "Power Engineering Letters": 3 pages at submission, with a 4th page allowed after review, charged $250. Whether TSG itself takes letters, and which article types TSG accepts, are **NOT VERIFIED**. |
| 11. Editorial team | EIC: Mahmoud Fotuhi-Firuzabad. Editor-in-Chief at Large: Nikos Hatziargyriou (p. C2). Relevant only for reviewer-suggestion conflict checks later. |
| 12. Scope | The IFA says areas "are enumerated below", but the 1-page PDF does not contain the list. Scope text is **[A9-REPORTED]** from the Xplore record ("…microgrids and active distribution networks interfaced with transmission systems"). I did not re-read it. |
| 13. **AI-use (GenAI) policy** | **NOT VERIFIED.** The IFA does not mention AI. The IEEE Author Center is on a blocked host. A Crossref/OpenAlex search for an IEEE editorial stating the policy found none. I state no IEEE AI-policy content. |
| 14. Data/code policy, preprint policy | **NOT VERIFIED** (not in the IFA). |

**Consequences for Phase 1 and later [ANALYSIS]:**
- **(a) The study must fit 10 two-column IEEE pages at submission.** Over-length submissions are returned without review. This rules out the Energies-style long paper (A2 §5: no length limit). Experiments, ablations and baselines must be scoped so that the core evidence fits 10 pages. The remainder goes to supplementary material or the code repository; graphical abstracts are peer reviewed and supplementary-material rules are unverified.
- **(b) Budget for overlength.** Accepted papers longer than 12 published pages cost $250 per extra page.
- **(c) Single-anonymous review.** No anonymisation of the manuscript or code repository is needed.

## 4. I-003 restated for IEEE

I-003 currently says: "MDPI ethics policy requires declaring AI tools (and prompts)…". This is obsolete under D-004.

**Proposed I-003 text:**
> "Target venue is IEEE TSG (D-004). The IEEE policy on AI-generated content has **not been verified at source**: the IEEE Author Center and PES Author's Kit are on blocked hosts, and the TSG Information for Authors (Nov 2026, DOI 10.1109/TSG.2026.3739916) does not mention AI. Before Phase 6, the user or an allowed session must obtain IEEE's current AI-content policy text and save it to `_inputs/`. Until then the project keeps a full, versioned record of AI-agent assistance (which agent produced which text, code, figures and analyses), so that any disclosure IEEE requires can be written accurately. The MDPI requirements (cover-letter declaration, prompts in Acknowledgments) no longer govern this project."

I cannot verify the IEEE disclosure requirement itself, so I do not state its content.

## 5. Verdict and remaining gaps

**Verdict: PASS WITH ERRATA.**
- The errata (A2-E1 to E5) correct venue-cost and labelling facts. None changes a Phase 1 research decision.
- The Energies analysis remains correct for Energies; A10 V17 independently confirmed Q3.
- A10-1 is **partly closed.** Page limit, charges, review model, OA model and file requirements are now publisher-verified.

**Still missing (needed before Phase 6, not Phase 1):**

| Gap | Owner |
|---|---|
| JCR quartile and category for TSG | User (I-005) |
| IEEE AI-content policy | User or an allowed session (I-003) |
| PES Author's Kit Part 4 (template details) | User or an allowed session |
| TSG article types (Letters?) and data/code and preprint policies | User or an allowed session |

**Hosts:**
- **Reached:** ieeexplore.ieee.org (ielx8 PDF path, HTTP 200), api.crossref.org, api.openalex.org.
- **Blocked, as reported by A9 and not re-tested by me** (the proxy instructions forbid probing): ieee-pes.org, journals.ieeeauthorcenter.ieee.org, www.ieee.org, template-selector.ieee.org, mc.manuscriptcentral.com.
- **Refused by this session's permission system on 2026-12-16 and not retried:** the Xplore REST metadata endpoint and the ScienceDirect call-for-papers page.
- Not attempted: publishingportal.ieee.org; xplorestaging.ieee.org (the host given in Crossref's link field; I used the ieeexplore.ieee.org path instead).

## Sources consulted

| Source | Status |
|---|---|
| Crossref `/works/10.1109/tsg.2026.3739916`; `/works/10.1109/tsg.2026.3739914`; Crossref query for "Information for Authors" (ISSN 1949-3053, 2024–2026; 56 hits, latest Nov 2026) | VERIFIED |
| IFA PDF and Publication Information PDF from ieeexplore.ieee.org (ielx8 paths above) | READ |
| OpenAlex and Crossref searches for an IEEE AI-policy editorial | No relevant result |
| A10, A9, A1 reports; ISSUE_TRACKER; DECISION_LOG | Read |
