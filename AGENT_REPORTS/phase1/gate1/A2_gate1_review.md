# A2 — Gate 1 review: Special Issue fit, Energies/MDPI rules and venue survivability

| Field | Value |
|---|---|
| Agent | A2, Special Issue and Journal Requirements Analyst |
| Date | 2026-12-18 |
| Reviews | `A1_gate1_packet.md` (primary C-AC, backup C-O2), read together with the wave-1 reviews (A10, RD, A5, A4, A7; all APPROVE WITH CONDITIONS) |
| Venue basis | **D-007:** the target is the Energies SI "AI-Enabled Resilient Power Grids: Intelligent Control, Grid-Forming Technologies, and Coordinated Energy Management". **D-008:** Scopus Q1 is accepted. TSG appears only in Appendix A. |
| Status | **COMPLETE.** Two limits: SJR was not verified, and no full texts were read (D-006). |

Tags: [FACT] is read from a named source in this session. [ANALYSIS] is my reasoning. [HYPOTHESIS] is untested.

## 0. Bottom line

1. **The Q1 conflict, stated plainly.**
   - MDPI reports Energies as **JCR Q3** (highest quartile) and **Scopus CiteScore Q1**. The CiteScore Q1 is "Control and Optimization", re-read on the journal home page on 2026-12-18.
   - Under D-008, Energies meets the bar only as **Scopus Q1**. "JCR Q1" must never be written in the manuscript or the reports.
2. **The SI title names "Resilient" and "Grid-Forming Technologies".**
   - None of C-AC, C-O2 or a null-result paper touches grid-forming.
   - C-AC and C-O2 fit the SI through topics 2, 3, 4, 12 and 13: safe learning, hybrid AI, robustness, inverter-dominated networks, voltage stability.
   - **A resilience link (topic 6) exists only if I-031 holds.** That makes the I-031 audit the deciding test for scope fit as well as for K2.
3. **Energies is a better home than TSG for C-O2 or an honest null result.**
   - Energies published a benchmarking study in Dec 2026 (10.3390/en19235922) that defines an evaluation protocol. In it, an explicit physics prior beat the learned policy (Holm-adjusted p = 0.002).
   - That is a direct precedent for the null branch.
4. **I-031 (post-fault and restoration topologies):**
   - plausible on property (a): the sensitivity probably moves by more than the estimator error;
   - conditional on property (c): the label is unavailable to the *local controller* more defensibly than to the operator;
   - **unproven on property (b): recurrence.** The project has no switching or outage data.
   - It may also overshoot the certified window from above.
5. **Verdict: APPROVE WITH CONDITIONS S1–S6** (§7).

## 1. Scope

**Read:**
- `docs/PHASE1_BRIEF.md` (updated venue section), D-007, D-008 and I-031;
- `_inputs/special_issue_page.txt`;
- the full packet;
- the verdict and condition sections of the five wave-1 reviews;
- my Phase 0 files `A2_special_issue_journal.md` and `A2_jcr_q1_venues.md`.

**Read at source on 2026-12-18 (HTTP 200):**
- `mdpi.com/journal/energies/instructions`, `/journal/energies/about`, `/ethics`, `/about/article_types`, `/editorial_process`;
- the SI page and the Energies home page.

**OpenAlex searches (UA `research-client/1.0`):**
- 46 queries in all: TSG (Appendix A), Energies, I-031 and comparison journals.
- Key DOIs were checked at Crossref.
- Scripts and raw output: `/tmp/claude-0/s/127954732872/scratchpad/A2g1/` (`q*.py`, `v*.py`, `oa*.json`, `dl/`).

## 2. SI scope fit

Topic numbers follow the SI page (verbatim list in `phase0/A2_special_issue_journal.md` §2.1).

| SI element | C-AC as conditioned | C-O2 (protocol / benchmark) | Null-result paper (limits + benchmark + certified architecture) |
|---|---|---|---|
| **Title: "Resilient"** | **Only via I-031** (post-fault / restoration regimes). Without it, the link is indirect. | Only if the regime generator includes restoration topologies | Same as C-O2 |
| **Title: "Grid-Forming Technologies"** | **None.** GFM/VSG is not addressed. | None | None |
| **Title: "Intelligent Control"** | Yes: an adaptive estimator inside certified OFO | Evaluates intelligent controllers | Yes |
| **Title: "Coordinated Energy Management"** | Weak (coordinated DER reactive power) | Weak | Weak |
| T2: safe learning, adaptive control under uncertainty | **Strong** | Strong (evaluation of adaptive control) | Strong |
| T3: physics-informed / hybrid AI | **Strong** (learned sensitivity inside a physics-based controller) | Medium | Medium |
| T4: robustness, safety-constrained AI | **Strong** (a weight-independent certificate) | **Strong** (violations during adaptation as a metric) | Strong |
| T6: resilience, reconfiguration, service restoration | **Conditional on I-031** | Conditional | Conditional |
| T12: inverter-dominated networks | Medium (PV-inverter Volt/VAR) | Medium | Medium |
| T13: voltage stability | Medium-strong (steady-state voltage regulation) | Medium | Medium |
| T14: HIL / real-time | None. Report CPU latency only. | None | None |
| Keyword 5: transfer and meta learning | Yes (M2 meta-prior) | Yes (evaluated) | Yes |
| "Measurable improvements in stability, resilience, operational security, computational efficiency" | Yes, if K2 is positive | **Risk.** A protocol measures; it does not improve. | **Risk.** It must report a measurable result: certified zero violations, compute cost, regime window. |
| Guest editor's interests (VSG, MARL for ADN, stability and resilience) | Partial: ADN voltage, stability | Low | Low |

**Reading [ANALYSIS].**
- All three outcomes are formally in scope through T2, T3, T4 and T13. The SI lists topics "include"-style, and the GFM part of the title is one of three pillars.
- The weakness is the **headline fit**. An Academic Editor's first-pass scope check reads the title words, and our paper touches neither "Grid-Forming" nor, without I-031, "Resilient".
- C-B, the GFM candidate, regains title fit under D-007. It still fails on novelty and feasibility (A1 §3; I-025), so this does not change the ranking (§6).

## 3. The I-031 hypothesis: post-fault and restoration topologies as a regime family

| Property (wave-1 C-1) | Assessment |
|---|---|
| **(a) Moves dV/dQ by more than the pooled estimator error** | **Plausible, not measured** [ANALYSIS]. A tie-switch transfer changes the path impedance from the substation to the transferred buses, so the affected sensitivity entries should change by far more than the 1–4 % that load and PV cause (A4/A7). **New risk:** the change may exceed the *upper* edge of the certified window (r < 22–31 % at ρ = 0.05–0.1; packet §1.4). That forces per-regime (keyed) balls and brings back the B2 retrieval-error problem. I-031 may move the regimes from below the window to above it. Only the AC audit can tell. |
| **(b) Recurs within the data horizon** | **Weakest leg.** The project has no outage or switching data (A7 §0.5 covers profiles only). Restoration configurations are event-driven. Revisits of the *same* configuration within a year are unquantified, and they are what memory needs. Planned or seasonal reconfiguration recurs more often, but the operator commands it, so it is labelled. The family must therefore be **declared synthetic**, with event rates taken from a cited reliability source that has yet to be found. |
| **(c) Label unavailable** | **Conditional.** Published premises support uncertain topology: Yeh et al. TSG 2024 (10.1109/tsg.2024.3383804; abstract: "accurate topology identification is challenging … increasingly frequent reconfiguration") and Feng–Shi–Deka EPSR 2027 ("unknown topology changes"). But these are premises, not telemetry-coverage evidence. A DMS normally knows the switch states it commands [ANALYSIS]. **The more defensible variant:** the label is unavailable to the *local inverter controller* when communication is degraded, which is a resilience setting in T6/T11. ICT degradation is recognised in Energies (10.3390/en12152926). The realistic baseline then becomes a labelled bank *with* communication, and the claim is restricted to operation without communication. A10 and FR must accept this reading of C-1(c). |
| **Competition in this niche** | Yeh TSG 2024 (certified, set-membership over topologies). Feng–Shi–Deka EPSR 2027 (policy adaptation, unknown topology). Measurement-based adaptation of local sensitivity factors after topology changes, PESGM 2024 (10.1109/pesgm51994.2024.10688868). Dynamic service restoration with Volt/VAR devices, TSTE 2024 (10.1109/tste.2023.3316091). The only unclaimed delta at abstract level is **retention across recurring restoration topologies at a matched budget**. |
| **Energies-specific gap** | Energies has 0 hits for "service restoration" "voltage control" and 0 for "meta-learning" voltage. This is a *venue* gap, not a novelty claim. |

**Verdict on I-031:**
- Test it as the **first** family in the regime-window audit. It is the only candidate that could satisfy C-1 *and* give the paper its resilience headline.
- Pre-register three outcomes:
  - in the window → C-AC framed for resilience;
  - above the window → keyed balls, and A5 must certify the retrieval error;
  - no defensible recurrence or label story → C-O2.

## 4. Energies and MDPI rules (read at source, 2026-12-18)

| Item | [FACT] | Implication [ANALYSIS] |
|---|---|---|
| Article types | Energies about page: "Acceptable paper types are reviews, regular research papers, and communications." The SI invites research articles, review articles and short communications. MDPI-wide "Technical Note … can also be used for describing a new software tool", but it is not in Energies' list. | C-O2 and the null paper go in as an **Article**, which must "provide a substantial amount of new information". |
| Length | "There is no restriction on the maximum length of the papers." | The 10-page cap is gone. A10 M5 (two papers in one) still applies for clarity: keep **one** primary contribution. |
| Data | "It is mandatory for the authors to include a 'Data Availability Statement (DAS)'." Raw data "should preferably be publicly deposited". The ethics page: "Raw data must be made publicly available, unless there is a compelling reason otherwise". | Public repository with an archival DOI. Release the synthetic regime generators and seeds. Check the redistribution licences for SimBench and OPSD (A7). |
| Code | "authors should release the code … GitHub or … supplementary information … include all the parameters". | Release the code with the paper. |
| AI use | Ethics page: "Authors are expected to declare all use of AI tools* (generative and others) during the conduct and reporting of the research"; "must be declared in the cover letter"; Methods must give "the tool used, what prompts were used, the outputs generated … and the ways in which the outputs were edited"; Acknowledgments must give tool, version and "The prompts used". AI "cannot be listed as an author". It must not be used to "generate, alter, or manipulate research data, results". Plain text editing is exempt. | **Heavy for this project.** AI agents did the study design, searches, code and analysis. All of it must be disclosed with prompts, and the human authors take full responsibility. A provenance log is needed from now on (I-003 should be reopened under MDPI rules). |
| Result selection | Ethics page forbids "the selection of results that support a particular conclusion at the expense of contradictory data". | Supports pre-registered reporting of null cells. Hiding them would breach policy. |
| Negative-result policy | No explicit statement was found on the instructions, ethics or editorial-process pages (searched for "negative"). | Neither encouraged nor excluded. The precedent in §5 is what matters. |
| Pre-submission check | SI page: "a title and short abstract (about 250 words) can be sent to the Editorial Office for assessment." | Recommended to de-risk the GFM/resilience fit. This is an outbound action, so it needs the user's go-ahead. |
| SI status | Rendered page on 2026-12-18: "Views 40", no published papers listed. Deadline 15 Jul 2027 (D-007). | No in-SI competitor yet. |

## 5. Does Energies publish benchmark or negative-result papers? (OpenAlex, ISSN 1996-1073)

| Query | Field | Hits | Relevant (Crossref-verified unless marked) |
|---|---|---|---|
| benchmark | title | 121 | Mostly sector benchmarking (buildings, MPPT, nuclear codes) |
| "evaluation protocol" | title + abstract | 9 | **10.3390/en19235922 (Dec 2026).** "This benchmarking study defines a vehicle-level evaluation protocol" with leave-vehicles-out CV, Holm-corrected tests and capacity-matched controls. **The explicit physics prior beat the learned PR-TCN** (p = 0.002), and the abstract also reports that "causal cleaning did not yield a consistent reduction" in cost. |
| comparative evaluation | title | 57 | 10.3390/en18215706 (2025): review plus comparative evaluation of DRL for DC-microgrid voltage control |
| "open-source" benchmark power system | title + abstract | 7 | 10.3390/en19081982 (2026): performance evaluation of an open-source power-system digital twin (OpenAlex only) |
| "negative results" | title + abstract | 9 | None relevant |
| limitations | title | 69 | e.g. 10.3390/en12152926 (ICT limitations in microgrids) |
| "continual learning" / "catastrophic forgetting" | title + abstract | 3 / 3 | None on grid control |
| benchmark reinforcement learning control grid | title + abstract | 10 | Method papers |
| "meta-learning" voltage / "service restoration" "voltage control" | title + abstract | 0 / 0 | — |

**Reading [ANALYSIS].**
- Energies publishes protocol-style benchmark articles, including one whose headline finding is that the learned method lost to an explicit physics prior.
- This matches our null branch closely: a matched-capacity control, paired tests, and the result that "offline accuracy does not predict closed-loop ranking".
- The C-O2 and null outcomes are therefore **survivable at Energies**, provided they still report the measurable outcomes the SI asks for.
- Continual learning for grid control is absent in Energies, so the topic is not crowded at this venue.

## 6. Errors or unsupported claims in the packet

1. **The venue criteria are obsolete under D-007.** Packet §3 scores "TSG fit" (10) and "10-page fit" (5). Re-scoring "TSG fit" as "SI fit" [ANALYSIS]:

   | Candidate | SI-fit score | Weighted total |
   |---|---|---|
   | C-AC, without the resilience link | 3 | 3.43 |
   | C-AC, with I-031 | 4 | 3.53 |
   | C-O2 (precedent in §5) | 3 | 3.55 |
   | C-B (GFM in the title) | 5 | 2.10, still last |
   | C-A | 3 | 3.00 |

   - The 10-page criterion is void.
   - **Consequence:** at the SI, C-O2 edges C-AC unless I-031 delivers the resilience link. This agrees with the wave-1 view that C-O2 is the likelier final form.
2. **A10 m3 is outdated.** Feng–Shi–Deka (10.1016/j.epsr.2026.113622) now resolves at **Crossref**: EPSR, issued 2027-01, title matches. Status: **VERIFIED**.
3. **Packet §1.5 and §4.3 ("protocol-only acceptance unverified") are moot at Energies.** A precedent exists (§5).
4. **Packet §5 #1** (the RD versus A4 dispute over SI grid-forming fit) is reopened by D-007, on scope only. C-B's other scores are unchanged, so the tier order still holds.

## 7. Conditions

- **S1 (blocking for the C-AC framing).** The regime-window audit (wave-1 C-1) runs I-031 restoration topologies as the first pre-registered family, with the three outcomes in §3. A10/FR must rule on the "label unavailable to the controller" reading of C-1(c).
- **S2.**
  - Make no grid-forming claim.
  - The cover letter maps the paper to T2, T3, T4, T6 (if I-031 holds) and T13.
  - Consider the ~250-word pre-submission abstract to the Editorial Office. It needs the user's go-ahead.
- **S3.** AI-use disclosure under MDPI ethics:
  - keep a provenance log (agent, prompt, output, human edit) from now on;
  - disclose in the Methods, the Acknowledgments (with prompts and versions) and the cover letter;
  - reopen I-003.
- **S4.**
  - DAS, public code and data with an archival DOI.
  - A7 confirms the SimBench and OPSD redistribution licences.
- **S5.** The quality bar is worded only as "Scopus CiteScore Q1 (as reported by MDPI)". CiteScore is recalculated around mid-2027, so re-check it before submission. SJR remains unverified.
- **S6.** Keep one primary contribution. Whichever branch wins, the SI's "measurable improvements" sentence must be met with numbers: violations during adaptation, revisit cost, compute time.

## 8. Verdict

**APPROVE WITH CONDITIONS S1–S6.**
- The venue change helps the C-O2 and null branches, which now have a direct Energies precedent and no length cap.
- It weakens C-AC's headline fit, because neither "Grid-Forming" nor, without I-031, "Resilient" is addressed.
- I-031 is worth testing first, but its recurrence leg is unproven, and it may overshoot the certified window.

## Issues identified
1. There is no grid-forming content in any surviving candidate, which is a title-fit risk (§2).
2. Recurrence of restoration topologies is unquantified, and the project has no outage or switching data (§3).
3. AI-use disclosure under MDPI requires prompts and per-use detail for an agent-run study (§4).
4. The packet's venue criteria are obsolete. Re-scored, C-O2 is at least level with C-AC (§6).

## Open questions
1. User: may we send a pre-submission abstract to the Energies Editorial Office (S2)?
2. A10/FR: is "label unavailable to the local controller" acceptable for C-1(c)?
3. A7: is there a citable source for distribution fault and reconfiguration rates per feeder (for the I-031 synthetic declaration)? Are SimBench and OPSD redistributable?

## What I could not do
- I did not measure the I-031 sensitivity change; the §3 table is reasoning only. I did not check whether pandapower `case33bw` contains the tie lines.
- I read no full texts (D-006). Characterisations come from OpenAlex abstracts. SJR is unverified (scimagojr.com is blocked).
- The SI deadline field was not in the rendered text; it is taken from D-007 and my Phase 0 report.

## Sources consulted

| Source | Status |
|---|---|
| mdpi.com: `/journal/energies/instructions`, `/journal/energies/about`, `/ethics`, `/about/article_types`, `/editorial_process`, the SI page, the Energies home page ("CiteScore - Q1 (Control and Optimization)") | Read at source 2026-12-18 |
| Energies JCR Q3 | MDPI journal list, read 2026-12-16 (Phase 0). Not re-read. |
| Crossref: 10.3390/en19235922, en18215706, en12152926; 10.1109/tsg.2024.3383804; 10.1109/tste.2023.3316091; 10.1109/pesgm51994.2024.10688868; 10.1109/rws50334.2020.9241288; 10.1016/j.epsr.2026.113622; and the Appendix A TSG DOIs | **VERIFIED** (title, venue, year) |
| 10.3390/en19081982, 10.1109/tsg.2025.3560976 | OpenAlex only |
| OpenAlex counts (§5, §3, Appendix A) | Relevance search. Not exhaustive. |

---

## Appendix A — IEEE TSG (no longer the target; kept for the record)

Searches on 2026-12-18 used OpenAlex with ISSN 1949-3053 (7,068 works).

**TSG has no "negative result" papers and few benchmark papers:**

| Query | Hits |
|---|---|
| "negative result(s)" | 0 |
| "evaluation protocol" | 0 |
| "continual learning" | 2, neither on control |
| "benchmark" in titles | 3, including GoBuG 2024 (10.1109/tsg.2024.3435549) |

**TSG does publish limits-plus-tool and value papers:**
- Moffat et al. 2020, "…Limitations and Tools" (10.1109/tsg.2019.2956706);
- Deka et al. 2020 (10.1109/tsg.2020.2978541);
- Lusis et al. 2021, "The Added Value of Coordinating Inverter Control" (10.1109/tsg.2020.3030311);
- tool papers: ACN-Sim (10.1109/tsg.2021.3103156) and OpenGridGym (10.1109/tsg.2022.3213240).

All are Crossref-verified.

**Reading [ANALYSIS].**
- At TSG, C-AC would need C-1, IEEE-123 and theory.
- C-O2 would be viable only as a tool plus a theorem.
- A null result would be viable only in a limits-plus-tool framing.
- The 10-page cap did not fit C-AC.

Energies is the more forgiving venue for the null and benchmark branches.
