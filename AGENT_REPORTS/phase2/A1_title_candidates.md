# A1 — Phase 2 Title Candidates (C-O2R)

| Field | Value |
|---|---|
| Agent | Agent 1 — Principal Research Scientist |
| Date | 2026-12-18 |
| Deliverable | Phase 2 title discovery: candidate titles, per-title assessment, ranked top 3 |
| Status | COMPLETE |
| Binding inputs | `FR_gate1_decision.md` §1.2 (C-O2R), §6.1–6.3; `_inputs/special_issue_page.txt` (Energies SI scope, D-007); D-007…D-009 |
| HOD status | Not applicable to this report; the final title is fixed only after G1 (by 2027-02-12, FR §6.3-4) |

**Tags.** [FACT] = from a named source or a script output in this session. [ANALYSIS] = my judgement.

**Scratch work.** All scripts and raw outputs are in `/tmp/claude-0/s/127954732872/scratchpad/a1p2/`: `titles.txt`, `check.py` → `sim_results.txt`; `api.py` → `api_results.txt`; `energies.py` → `energies_results.txt`; `newhits_verify.txt`.

---

## 0. Design rules I applied (from FR §6.3, plus two of my own)

1. **Outcome-neutral.** No "improves", "outperforms", "enhanced", "memory-enhanced", "resilient X" (as an adjective implying a gain). A question title is outcome-neutral by form.
2. **Required elements** (all five in every title): (E1) Volt/VAR or voltage regulation; (E2) inverter-dominated or DER(-rich) distribution networks/feeders; (E3) certified/safe + adaptive/continual sensitivity estimation; (E4) recurring regimes; (E5) benchmark/evaluation/protocol.
3. **Forbidden terms** checked by script (none present): Grid-Forming, Nested Learning, first, novel, real-world, HIL/hardware-in-the-loop, real-time, improve, outperform, memory-enhanced.
4. **(own rule) "Certified" attaches to the control loop, not to the estimator.** The certificate is the fixed projection of the OFO controller (§6.1-3, "closed-loop safety does not depend on the learner"). "Certified sensitivity estimation" would suggest a certified estimator, which nobody has proven. So I write "Adaptive Sensitivity Estimation for Certified Volt/VAR Control", not "Certified Adaptive Sensitivity Estimation".
5. **(own rule) The memory/NL test is not the headline** (FR1-1: the C-AC method framing must not reappear as the headline unless KR-3 passes). Titles that put memory first are marked as higher risk.
6. **Resilience wording only in (b) variants**, each naming its (a) fallback (KR-1). If G1 passes only for restoration topologies and not other reconfiguration, swap "Post-Event Reconfiguration" → "Post-Restoration Topologies" (same length class).

## 1. Energies style norms (Crossref, container ISSN 1996-1073) [FACT]

Query: Crossref `/works?query.bibliographic=Volt/VAR&filter=issn:1996-1073,type:journal-article,from-pub-date:2023-01-01&sort=published&order=desc&rows=100` (total-results 32); kept titles whose text matches `volt[-/ ]v?ar`; 10 most recent:

| Date | DOI | Words | Title |
|---|---|---|---|
| 2026-09-06 | 10.3390/en19174218 | 18 | Phase-Selective Volt/VAR Placement and Sizing of Distributed Generation in Unbalanced Medium-Voltage Feeders: A Constructive Method Under Local-Demand Constraints |
| 2026-06-29 | 10.3390/en19133071 | 14 | Volt/Var Control for Three-Phase Unbalanced Distribution Network Based on Trust Region Safe Reinforcement Learning |
| 2025-07-31 | 10.3390/en18154061 | 10 | Model-Free Cooperative Control for Volt-Var Optimization in Power Distribution Systems |
| 2025-04-24 | 10.3390/en18092185 | 10 | Volt/Var Control of Electronic Distribution Network Based on Hierarchical Coordination |
| 2025-01-14 | 10.3390/en18020333 | 14 | Coordinated Volt/VAR Control in Distribution Networks Considering Demand Response via Safe Deep Reinforcement Learning |
| 2024-12-20 | 10.3390/en17246442 | 9 | Coordinated Volt-Var Control of Reconfigurable Microgrids with Power-to-Hydrogen Systems |
| 2024-11-07 | 10.3390/en17225561 | 15 | Analysis of the Impact of Volt/VAR Control on Harmonics Content and Alternative Harmonic Mitigation Methods |
| 2023-10-11 | 10.3390/en16207045 | 13 | Day-Ahead Operational Planning for DisCos Based on Demand Response Flexibility and Volt/Var Control |
| 2023-06-28 | 10.3390/en16135004 | 15 | Optimal Reactive Power Dispatch in Electric Transmission Systems Using the Multi-Agent Model with Volt-VAR Control |
| 2023-02-11 | 10.3390/en16041812 | 13 | Probabilistic Security-Constrained Preventive Control under Forecast Uncertainties Including Volt/Var Constraints |

**Norms [FACT/ANALYSIS]:** median 13.5 words (range 9–18, mean 12.8); 86–162 characters; Title Case; only 1 of 10 uses a colon subtitle; "Based on"/"via"/"Considering" constructions dominate; spelling of Volt/VAR varies ("Volt/VAR", "Volt/Var", "Volt-Var"); "Safe … Reinforcement Learning" appears twice (2025, 2026) so "safe" is idiomatic in this venue. **Implication:** keep the final title ≤ 18 words; a colon subtitle is acceptable (precedent above) but not the norm. Two of these (en18020333 = lit G0-122; en19133071) are useful for the ≥ 8 Energies citations (FR1-2).

## 2. Candidate titles

Word counts treat hyphenated compounds and "Volt/VAR" as one word; characters include spaces. Similarity = max over 340 titles in the three literature CSVs of token-Jaccard (stop-words removed) and difflib character ratio; "near-identical" threshold = Jaccard ≥ 0.6 or ratio ≥ 0.8.

### 2(a) Base titles — valid if G1 fails (no resilience/reconfiguration/restoration wording)

| ID | Title | Words / chars |
|---|---|---|
| **T1** | Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes | 15 / 143 |
| T2 | An Evaluation Protocol for Continual Sensitivity Learning in Safe Volt/VAR Control of DER-Rich Distribution Networks with Recurring Operating Regimes | 19 / 149 |
| **T3** | Safe Adaptive Voltage Regulation in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark of Sensitivity Estimators under Recurring Regimes | 17 / 153 |
| T4 | Does Remembering Recurring Regimes Help Certified Volt/VAR Control? Benchmarking Adaptive Sensitivity Estimation in Inverter-Dominated Distribution Networks | 16 / 156 |
| T5 | Hybrid Physics-Data Sensitivity Estimation for Certified Volt/VAR Feedback Optimization in Inverter-Dominated Distribution Networks: An Evaluation under Recurring Regimes | 18 / 170 |
| T6 | Online Feedback Optimization with Learned Voltage Sensitivities: A Safety-Constrained Volt/VAR Benchmark for DER-Rich Distribution Feeders under Recurring Regimes | 18 / 162 |
| T7 | Continual Learning of Voltage Sensitivities under a Learner-Independent Safety Certificate: A Volt/VAR Benchmark for Inverter-Dominated Distribution Networks with Recurring Regimes | 20 / 180 |

### 2(b) G1-conditional variants — final only if G1 passes (KR-1); each names its fallback

| ID | Title | Words / chars | Fallback if G1 fails |
|---|---|---|---|
| **T1-R** | Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes and Post-Event Reconfiguration | 18 / 174 | **T1** |
| T2-R | A Resilience-Oriented Evaluation Protocol for Continual Sensitivity Learning in Safe Volt/VAR Control of DER-Rich Distribution Networks under Recurring and Reconfiguration Regimes | 21 / 179 | T2 |
| T3-R | Safe Adaptive Voltage Regulation in Inverter-Dominated Distribution Feeders after Reconfiguration and Restoration: A Matched-Budget Benchmark under Recurring Regimes | 18 / 165 | T3 |
| T4-R | Does Remembering Recurring Regimes Help Certified Volt/VAR Control after Network Reconfiguration? Benchmarking Adaptive Sensitivity Estimation in Inverter-Dominated Distribution Networks | 19 / 186 | T4 |
| T6-R | Online Feedback Optimization with Learned Voltage Sensitivities: A Safety-Constrained Volt/VAR Benchmark for DER-Rich Distribution Feeders under Recurring and Restoration Regimes | 20 / 178 | T6 |

## 3. Per-title assessment

**SI codes** (from `_inputs/special_issue_page.txt`): **E-INV** "adaptive control of inverter-dominated networks" (emphasis paragraph); **T-SAFE** "safe learning frameworks … adaptive control"; **T-TRUST** "Explainable, trustworthy, and safe AI … robustness, and safety-constrained AI"; **T-PHYS** "Physics-informed and hybrid AI"; **T-VSTAB** "voltage stability"; **T-RES** "adaptive network reconfiguration, service restoration … under disturbances"; **E-MEAS** "measurable improvements"; keywords **K-IC** intelligent control, **K-STAB** stability, **K-META** transfer and meta learning, **K-RES** resilience of power systems, **K-ML** machine learning.
**Claims** = FR §6.1 items 1–5 (C1 protocol; C2 measured results incl. nulls and ceilings; C3 learner-independent safety; C4 cell-scoped NL finding if KR-3 passes; C5 −1/k identification as an instance of Forssell–Ljung).

| ID | SI topics / keywords | Claims relied on | Over-claim risk [ANALYSIS] | Searchability (terms a reader would type) | Similarity check [FACT] |
|---|---|---|---|---|---|
| T1 | E-INV, T-SAFE, T-TRUST, T-VSTAB, K-IC, K-STAB | C1, C2, C3 | **Low.** "Benchmarking" is outcome-neutral; "Certified" sits on the control loop (rule 4). Only exposure: "Inverter-Dominated" must be justified by the declared PV share (see Issue 2). | Volt/VAR, sensitivity estimation, adaptive, distribution networks, inverter, benchmark | Not near-identical: Jaccard 0.25, ratio 0.53; nearest T-03 "Two-Stage Volt/Var Control in Active Distribution Networks With Multi-Agent Deep Reinforcement Learning Method" |
| T2 | E-MEAS (protocol), T-SAFE, T-TRUST, K-ML; DER-rich (coordinated DER theme, weaker for E-INV) | C1, C2, C3 | **Low–medium.** "Continual Sensitivity Learning" invites the Liu 2024 comparison (continual learning in voltage control) — fine as long as the text never says "first". "Safe Volt/VAR Control" accurate. 19 words, above the Energies norm. | evaluation protocol, continual learning, Volt/VAR, DER, distribution networks | Not near-identical: 0.29 / 0.54; nearest C3-05 "Multi-Agent Reinforcement Learning for Active Voltage Control on Power Distribution Networks" |
| T3 | E-INV, T-SAFE, T-TRUST, T-VSTAB, K-IC | C1, C2, C3 (matched-budget rule FR1-4) | **Low.** "Safe Adaptive Voltage Regulation" describes the closed loop (true by C3). "Matched-Budget" is accurate and distinctive, and signals the evaluation standard. No "Volt/VAR" token (allowed: "voltage regulation" satisfies E1) — slightly less searchable. | voltage regulation, safe, adaptive, distribution feeders, inverter, benchmark, sensitivity | Not near-identical: 0.17 / 0.47; nearest G1-049 "Data-Driven Voltage Regulation in Radial Power Distribution Systems" (Xu 2020; shares only the 3-word phrase "Voltage Regulation in … Distribution") |
| T4 | E-INV, T-SAFE, K-META (memory), K-IC | C1, C2, C4 | **Medium.** Outcome-neutral by form (a null answers the question), but it makes the memory test the headline, which conflicts with FR1-1 (benchmark is the primary contribution; C-AC framing not as headline unless KR-3 passes). Question titles also prime readers to expect "yes". | Volt/VAR, certified, memory, recurring regimes, sensitivity estimation | Not near-identical: 0.24 / 0.49; nearest G1-037 "Deep Reinforcement Learning-Based Voltage Control to Deal with Model Uncertainties in Distribution Networks" |
| T5 | T-PHYS, E-INV, T-SAFE, K-IC | C1, C2, C3 | **Medium.** "Hybrid Physics-Data" is true for the architecture (AC nominal + learned correction inside the projection) but not for every estimator arm (IV-RLS, GP are purely data-driven on the residual); reviewers may expect a PINN. "Feedback Optimization" accurate. | physics-informed/hybrid, sensitivity estimation, feedback optimization, Volt/VAR | Not near-identical: 0.21 / 0.49; nearest G1-027 "Distributed Online Feedback Optimization With Real-Time Sensitivity Estimation for Coordinated Voltage Regulation in Distribution Grids" (Li TCST 2026, a positioning anchor) |
| T6 | T-SAFE, T-TRUST, T-VSTAB, K-IC; DER-rich | C1, C2, C3 | **Low–medium.** "Safety-Constrained Benchmark" is slightly odd English (the controller is safety-constrained, not the benchmark). Lead phrase "Online Feedback Optimization with Learned Voltage Sensitivities" is the most searchable term for the control community but is close to Li TCST 2026 / Picallo 2022 wording — puts the paper in direct comparison with those. | online feedback optimization, voltage sensitivities, Volt/VAR, DER, benchmark | Not near-identical, but the **highest ratio**: 0.24 / 0.59 vs G1-027 (Li TCST 2026) |
| T7 | T-TRUST, T-SAFE, E-INV, K-ML | C1, C2, C3 | **Medium.** "Learner-Independent Safety Certificate" is exactly C3, but a certificate in the title invites reviewers to look for a theorem (forbidden as a contribution, §6.2; Prop. CERT is a tool). "Continual Learning" as lead invites Liu 2024 comparison. 20 words — too long for Energies norm. | continual learning, voltage sensitivities, safety certificate, Volt/VAR, benchmark | Not near-identical: 0.19 / 0.44; nearest G1-029 "Meta-Learning Based Voltage Control for Renewable Energy Integrated Active Distribution Network Against Topology Change" |
| T1-R | as T1 + **T-RES, K-RES** | C1, C2, C3; resilience wording requires G1 pass + cited label-latency premise (X4) | **Low if G1 passes.** "Post-Event Reconfiguration" names the regime family, not a resilience gain (§6.2 "improves resilience" avoided). | + reconfiguration, post-event | Not near-identical: 0.21 / 0.53; nearest G0-122 "Coordinated Volt/VAR Control in Distribution Networks Considering Demand Response via Safe Deep Reinforcement Learning" (Energies 2025) |
| T2-R | as T2 + T-RES, K-RES | as T2 + G1 | **Medium.** "Resilience-Oriented" is outcome-neutral in grammar but sits close to "improves resilience" in a reader's eye; 21 words (over the Energies max of 18 seen). | + resilience, reconfiguration | Not near-identical: 0.26 / 0.49; nearest G0-122 |
| T3-R | as T3 + T-RES, K-RES | as T3 + G1 | **Low if G1 passes.** "after Reconfiguration and Restoration" is a regime description. Needs both reconfiguration and restoration topologies to pass G1, else drop one word. | + reconfiguration, restoration | Not near-identical: 0.17 / 0.47; nearest G0-018 "Autonomous Voltage Regulation for Smart Distribution Network With High-Proportion PVs: A Graph Meta-Reinforcement Learning Approach" |
| T4-R | as T4 + T-RES | as T4 + G1 | **Medium** (inherits T4's FR1-1 conflict). | + reconfiguration | Not near-identical: 0.21 / 0.49; nearest G1-027 |
| T6-R | as T6 + T-RES, K-RES | as T6 + G1 | **Low–medium** (inherits T6). 20 words. | + restoration | Not near-identical: 0.23 / 0.56; nearest G1-027 |

**Result of the similarity check [FACT]:** across 12 candidates × 340 literature titles the maximum token-Jaccard is 0.29 and the maximum character ratio 0.59 (T6 vs G1-027). No candidate is near-identical to any title in the three literature files.

## 4. External title search for the top 3 (OpenAlex `search=`, Crossref `query.bibliographic=`; 5 results inspected each; UA `research-client/1.0`, 2026-12-18) [FACT]

| Title | Query | OpenAlex count | Crossref total-results | Highest char-ratio among top-5 (OA / CR) and that title |
|---|---|---|---|---|
| T1 | full title | 11 | 27,565 | 0.32 / **0.55** — "Data Driven Model for Combined Volt-Var and Volt-Watt Control in Smart Inverter Enriched Distribution Network" (SSRN 10.2139/ssrn.4266658) |
| T1 | "adaptive sensitivity estimation Volt/VAR benchmark" | 1,074 | 1,571,065 | 0.46 / 0.46 — "Data-Driven Volt/VAR Optimization for Modern Distribution Networks: A Review" (10.1109/access.2024.3403035); CR: "Probabilistic EV hosting capacity enhancement using smart charging and distributed adaptive Volt/VAR support…" |
| T1-R | full title | 4 | 36,508 | 0.31 / 0.49 — same SSRN item |
| T1-R | "Volt/VAR sensitivity estimation reconfiguration restoration benchmark" | 167 | 1,185,814 | 0.47 / 0.47 — "Distributionally Robust Decentralized Volt-Var Control With Network Reconfiguration" (IEEE TSG 2024, 10.1109/tsg.2024.3377910) |
| T3 | full title | 9 | 4,895 | 0.33 / 0.46 — "Adaptive Data-Driven Model Predictive Control for Multibus Voltage Regulation in Inverter-Based Distribution Networks" (SSRN 10.2139/ssrn.7610876); "Adaptive and Distributed Voltage Regulation and Reactive Power Sharing in Islanded Inverter-Based Distribution Networks" (IEEE Access 2026, 10.1109/access.2026.3736825) |
| T3 | "safe adaptive voltage regulation sensitivity estimators benchmark recurring" | 217 | 1,970,661 | 0.40 / 0.48 — "Safe Decentralized Voltage Regulation in Active Distribution Networks Using Multi-Agent Reinforcement Learning" (SSRN 10.2139/ssrn.5371728) |

Crossref `total-results` counts every relevance match (OR semantics), so it measures nothing beyond "common words"; the meaningful number is the best similarity, which stays ≤ 0.55. **No near-identical published title found for T1, T1-R or T3.**

**New, possibly relevant items surfaced (not in any literature CSV; Crossref `/works/DOI` checked, title/venue/date VERIFIED; abstracts NOT read) — pass to A3:**
- 10.1109/eecsi71504.2026.11801480 — "Adaptive Volt-VAR Control Using Real-Time Grid Sensitivity Estimation for Grid-Connected PV Inverters", EECSI 2026-09. **Closest topical overlap with "adaptive sensitivity estimation for Volt/VAR"; needs abstract-level comparison before any novelty text.**
- 10.2139/ssrn.7585068 — "Adaptive Conformal Constraint Tightening for Distribution-Shift-Resilient Volt–VAR Optimization in PV-Rich Distribution Networks", SSRN preprint 2026 (distribution shift + safety tightening; relevant to the safe-adaptation framing).
- 10.1109/tsg.2024.3377910 — "Distributionally Robust Decentralized Volt-Var Control With Network Reconfiguration", IEEE TSG 2024-09 (reconfiguration + VVC; relevant to T1-R positioning).
- 10.1016/j.ecmx.2026.101998 — "Multi-Agent Volt/Var Control in PV-Rich Active Distribution Networks: A Deployment-Oriented Review of Architectures, Safety, and Readiness", ECM:X 2026-09.
- 10.3390/en19030826 — "Comparative Review of Reactive Power Estimation Techniques for Voltage Restoration", Energies 2026-02 (Energies citation candidate).

## 5. Ranked top 3

| Rank | ID | Title | Why |
|---|---|---|---|
| 1 (base) | **T1** | Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes | Shortest (15 words, inside the Energies 9–18 range); all five required elements; true under positive or null K2; "certified" placed on the control loop, matching C3; uses the SI's own phrase "inverter-dominated"; puts the benchmark (FR1-1 primary contribution) first; lowest similarity to prior titles. |
| 2 (G1-conditional) | **T1-R** | Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes and Post-Event Reconfiguration — **fallback T1** | Adds the SI resilience topic ("adaptive network reconfiguration") with a 3-word suffix that describes a regime family, not a gain; dropping it on KR-1 leaves T1 intact, so the switch costs nothing in the abstract/keywords. 18 words = Energies maximum seen. |
| 3 (alternative) | **T3** | Safe Adaptive Voltage Regulation in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark of Sensitivity Estimators under Recurring Regimes (G1 variant T3-R) | Leads with the SI's "safe … adaptive control" wording; "Matched-Budget" signals the evaluation standard reviewers will test; lowest similarity of all (0.17 / 0.47). Weaker on searchability (no "Volt/VAR" token). |

Runner-up: T6 (most searchable for the OFO community, but closest to Li TCST 2026 wording and grammatically awkward). Not recommended: T4/T4-R (FR1-1 headline conflict), T2-R and T7 (> 18 words; "Resilience-Oriented"/"Certificate" over-claim exposure).

## Issues identified

1. **"Certified sensitivity estimation" wording in FR §6.3-2 is ambiguous.** I read it as "adaptive sensitivity estimation feeding certified control"; a title saying "certified estimation" would over-claim (C3 certifies the projection, not the estimator). Recommend FR confirm.
2. **"Inverter-dominated" must be earned.** Test feeders are `case33bw` and SimBench MV-rural with PV ×2–3 (X6). The manuscript should state the inverter-interfaced generation share (e.g., peak PV / peak load) per feeder; if it is modest, switch "Inverter-Dominated" → "DER-Rich" (same length; loses some SI-phrase match).
3. **Possible competitor not yet in the bibliography:** EECSI 2026 "Adaptive Volt-VAR Control Using Real-Time Grid Sensitivity Estimation…" (10.1109/eecsi71504.2026.11801480). Abstract not read. Must be compared at abstract level before the novelty template (§6.1-1) is used.
4. **Spelling of Volt/VAR.** Energies uses "Volt/VAR", "Volt/Var" and "Volt-Var"; pick one ("Volt/VAR", IEEE 1547 style) and use it consistently in title, keywords and text.
5. Titles 19–21 words (T2, T4-R, T2-R, T6-R, T7) exceed every recent Energies Volt/VAR title checked; shorten if shortlisted.

## Open questions

- FR: confirm reading of Issue 1 and whether a question title (T4) is compatible with FR1-1.
- If G1 passes only for restoration (not other reconfiguration), use "Post-Restoration Topologies" in T1-R — FR to confirm at G1.

## What I could not do

- No IEEE Xplore or mdpi.com site search (D-006 waiver; not attempted). External title checks rest on OpenAlex and Crossref only.
- Abstracts of the five newly surfaced items were not read; only their Crossref records were checked.
- Energies norms are from 10 Volt/VAR titles (2023–2026), not a full sample of the SI (no papers published in it yet).

## Sources consulted (verification status)

- Project files: `docs/PHASE0_BRIEF.md`, `docs/PHASE1_BRIEF.md`, `_inputs/special_issue_page.txt`, `DECISION_LOG.md` (D-007…D-009), `AGENT_REPORTS/phase1/FR_gate1_decision.md` (full), the three literature CSVs (340 titles).
- Crossref `/works` query (ISSN 1996-1073) for the 10 Energies titles in §1 — titles, DOIs, dates taken from the Crossref records [VERIFIED, Crossref].
- OpenAlex `/works?search=` and Crossref `/works?query.bibliographic=` for §4 (6 queries each; counts recorded) [FACT, raw output in `api_results.txt`].
- Crossref `/works/<DOI>` for the 5 new items in §4 [VERIFIED: title, venue, date, first authors].
