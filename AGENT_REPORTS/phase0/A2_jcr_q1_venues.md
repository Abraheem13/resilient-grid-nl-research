# A2 — Venue Alternatives Report (JCR Q1 requirement)

| Field | Value |
|---|---|
| Agent | AGENT 2 |
| Role | Special Issue and Journal Specialist |
| Date | 2026-12-16 |
| Deliverable(s) covered | Follow-up to Deliverable 1: venue alternatives under the user's decision that the bar is **JCR (Web of Science) Q1** |
| Status | **PARTIAL**. Publisher-stated JCR quartiles could be read **only for MDPI journals**. The IEEE, Elsevier, Springer and Wiley journal pages, and their call-for-papers pages, could not be read automatically (details in "What I could not do"). For every non-MDPI journal the quartile is therefore "NOT VERIFIED — needs user's JCR access". |

Labels used in this report:
- **[FACT]**: read from the named URL in this session.
- **[ANALYSIS]**: my interpretation.
- **[HYPOTHESIS]**: plausible but unverified.

No quartile, Impact Factor, APC or review time below comes from memory.

---

## 0. Bottom line

1. **Energies does not meet the bar.** MDPI lists Energies' "Highest JCR" as **Q3** (https://www.mdpi.com/about/journals; see A2_special_issue_journal.md §6).
2. **Only MDPI journals could be checked in this session.** For those, MDPI states the JCR quartile on its own pages. Two of them are stated as JCR Q1 in **Engineering, Electrical and Electronic** and have open, on-theme Special Issues:
   - *Smart Cities*
   - *Machine Learning and Knowledge Extraction* (MAKE)
   A third, *AI*, is stated as JCR Q1 in **Computer Science, Artificial Intelligence**.
3. **The best-fitting high-profile venues could not be checked.** These are IEEE Trans. Smart Grid / Power Systems / Sustainable Energy / Industrial Informatics, Applied Energy, Energy and AI, IJEPES and EAAI. All their quartiles are **NOT VERIFIED** and must be checked by the user in JCR before any commitment.
4. **No open calls could be found for those journals.** I found no open IEEE or Elsevier call for papers, because their pages were unreachable (bot challenge or blocked request). This is a gap in what I could check, not evidence that no calls exist.

---

## 1. Candidate journals

### 1.1 Publisher-stated data (MDPI only; all read 2026-12-16)

Each "JCR" entry below is labelled **PUBLISHER-STATED**. Two parts of each MDPI journal home page were read (https://www.mdpi.com/journal/<slug>):
- **Field `quartileRanking`** in the page's embedded data, which lists every JCR category MDPI reports.
- **The visible text "Journal Rank: JCR - … / CiteScore - …"**.

IF, CiteScore, APC and median days to first decision come from the same embedded data.

| Journal (ISSN) | JCR quartile — PUBLISHER-STATED | IF (MDPI) | CiteScore (MDPI) | APC (MDPI `apcChf`) | Median submission→1st decision | Scope relevance |
|---|---|---|---|---|---|---|
| *Smart Cities* (2624-6511) | **Q1 (Urban Studies \| Engineering, Electrical and Electronic)**. Visible text: "JCR - Q1 (Urban Studies)". https://www.mdpi.com/journal/smartcities | 6.6 | 13.0 | 2000 CHF | 25.05 days | Scope lists "smart energy systems & grids", "sustainable & resilient infrastructure", "digital twins", "cyber-physical systems" (https://www.mdpi.com/journal/smartcities/about). The OpenAlex broad grid-control query found 55 works since 2023 (e.g., DC microgrids, digital twins for energy infrastructure). The RL + frequency/voltage/inverter query found **0**. |
| *Machine Learning and Knowledge Extraction* (2504-4990) | **Q1 (Engineering, Electrical and Electronic \| Computer Science, Interdisciplinary Applications \| Computer Science, Artificial Intelligence)**. Visible text: "JCR - Q1 (Engineering, Electrical and Electronic)". https://www.mdpi.com/journal/make | 8.4 | 12.7 | 1800 CHF | 18.73 days | ML-method journal. Scope: ML, transfer learning, uncertainty, among others (https://www.mdpi.com/journal/make/about). The OpenAlex grid-control query found 8 hits, none of them grid control: **weak power-systems presence**. |
| *AI* (2673-2688) | **Q1 (Computer Science, Interdisciplinary Applications \| Computer Science, Artificial Intelligence)**. Visible text: "JCR - Q1 (Computer Science, Interdisciplinary Applications)". CiteScore rank is Q2 (Artificial Intelligence). https://www.mdpi.com/journal/ai | 6.5 | 7.3 | 1800 CHF | 20.43 days | General AI journal (https://www.mdpi.com/journal/ai/about). The OpenAlex grid-control query found 21 hits, mostly off-topic: **weak power-systems presence**. It does have an open on-theme SI (§2). |
| *Technologies* (2227-7080) | **Q1 (Engineering, Multidisciplinary)**. This is not one of the user's three target categories. https://www.mdpi.com/journal/technologies | 5.2 | 6.7 | 1800 CHF | 16.98 days | Publishes power and grid control work: the OpenAlex query found 152 hits, e.g., "Reinforcement-Learning-Based Virtual Inertia Controller for Frequency Support in Islanded Microgrids", 10.3390/technologies12030039 (VERIFIED, Crossref). |
| *Big Data and Cognitive Computing* (2504-2289) | **Q1 (Computer Science, Theory and Methods \| Computer Science, Information Systems)**. These are also not in the user's three categories. https://www.mdpi.com/journal/bdcc | 5.3 | 11.4 | 1800 CHF | 23.3 days | Mostly forecasting work (11 hits). Weak fit for control. |
| *Energies* (1996-1073), reference point | **Highest JCR Q3** (https://www.mdpi.com/about/journals) | 3.9 | 8.3 | 2600 CHF | 16.73 days | Original target; **fails the bar**. |

MDPI journals named in the brief that are **not** JCR Q1 per MDPI:
- *Electronics*: JCR Q2, Engineering, Electrical and Electronic.
- *Applied Sciences*: JCR Q2, Engineering, Multidisciplinary.
- *Sensors*: JCR Q2.
- *Electricity*: no JCR quartile shown; CiteScore Q2.

Source: the same journal home pages.

Caveats [ANALYSIS]:
- MDPI does not state the JCR year on these pages. The Energies flyer ties the IF to the "2025 Impact Factor … (Journal Citation Reports - Clarivate, 2026)", so the quartiles are most likely JCR 2025 (released 2026). This is a **[HYPOTHESIS]** for the non-Energies journals.
- "Highest JCR" means Q1 in **at least one** category. The table therefore lists every category MDPI names for each journal.

### 1.2 Non-MDPI candidates (quartile and IF: NOT VERIFIED)

The publisher pages could not be read (§"What I could not do"). The data below comes from **OpenAlex source records**: aggregator data, not publisher-stated and not JCR. OpenAlex "2-yr mean citedness" is shown only as a rough citation indicator; **it is not an Impact Factor and does not determine a JCR quartile**. "RL-control papers" counts OpenAlex hits since 2024 for `reinforcement learning (frequency OR voltage OR inverter OR inertia OR grid-forming)` in title/abstract. It shows topic presence, not an exhaustive count.

| Journal (ISSN) | JCR quartile | IF | Access model / APC (OpenAlex-reported, NOT publisher-verified) | Review time | OpenAlex 2-yr mean citedness | RL-control papers since 2024 (OpenAlex) | Example on-topic paper (Crossref-verified where marked) |
|---|---|---|---|---|---|---|---|
| IEEE Transactions on Smart Grid (1949-3053) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA/DOAJ; OA option APC 2645 USD | NOT VERIFIED | 12.43 | 42 | "Resilient Control of Networked Microgrids Using Vertical Federated Reinforcement Learning: Designs and Real-Time Test-Bed…", 10.1109/tsg.2024.3466768 (VERIFIED, Crossref; issue 2025-03) |
| IEEE Transactions on Power Systems (0885-8950) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA; OA option 2645 USD | NOT VERIFIED | 9.55 | 16 | (OpenAlex hit, not Crossref-checked) 10.1109/tpwrs.2024.3394398 |
| IEEE Transactions on Sustainable Energy (1949-3029) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA; OA option 2645 USD | NOT VERIFIED | 10.53 | 21 | (OpenAlex hit) 10.1109/tste.2024.3390808 |
| IEEE Transactions on Industrial Informatics (1551-3203) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA; OA option 2645 USD | NOT VERIFIED | 10.41 | 29 | (OpenAlex hit) "Model-Free Load Frequency Control … Deep Reinforcement Learning", 10.1109/tii.2024.3353934 |
| Applied Energy (0306-2619) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA (hybrid); OA option 4430 USD | NOT VERIFIED | 15.1 | 67 | (OpenAlex hit) 10.1016/j.apenergy.2025.126409 |
| Energy and AI (2666-5468) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Fully OA, DOAJ; 3630 USD | NOT VERIFIED | 13.41 | 13 | (OpenAlex hit) 10.1016/j.egyai.2024.100457 |
| Int. J. Electrical Power & Energy Systems (0142-0615) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Fully OA, DOAJ; 3920 USD | NOT VERIFIED | 7.07 | 45 | (OpenAlex hit) 10.1016/j.ijepes.2024.110055 |
| Engineering Applications of AI (0952-1976) | NOT VERIFIED — needs user's JCR access | NOT VERIFIED | Not OA (hybrid); OA option 3200 USD | NOT VERIFIED | 12.14 | 33 | (OpenAlex hit) 10.1016/j.engappai.2024.108677 |

Also considered, lower priority:

| Journal | JCR quartile | Note |
|---|---|---|
| IEEE Trans. Neural Networks and Learning Systems (2162-237X) | NOT VERIFIED | ML-method venue. Only 4 RL-control hits; one is grid-related (10.1109/tnnls.2023.3341334). Very high methodological bar, low power-systems focus. |
| Protection and Control of Modern Power Systems (2367-0983) | NOT VERIFIED | Recent DOIs use prefix 10.23919, i.e. the host has changed since the OpenAlex source record. Only 3 RL-control hits; 2-yr mean citedness 16.95. |
| Journal of Modern Power Systems and Clean Energy (2196-5420) | NOT VERIFIED | The OpenAlex source record is stale (1 work in 2025); recent DOIs use 10.35833/mpce. Very on-topic example: "Safe Reinforcement Learning for Grid-forming Inverter Based Frequency Regulation with Stability Guarantee", 10.35833/mpce.2023.000882 (VERIFIED, Crossref, 2024). |
| CSEE Journal of Power and Energy Systems (2096-0042) | NOT VERIFIED | OA, DOAJ; 2 RL-control hits (e.g., DRL resilience under extreme weather, 10.17775/cseejpes.2022.07450). |
| Sustainable Energy, Grids and Networks (2352-4677) | NOT VERIFIED | 23 RL-control hits. The guest editor of the original Energies SI has published here (A2 report §4.2). |
| IEEE Open Access Journal of Power and Energy (2687-7910) | NOT VERIFIED | OA, APC 2075 USD (OpenAlex); 2-yr mean citedness 4.07. |

---

## 2. Open calls for papers (deadline after 2026-12-31)

### 2.1 What could be searched

- **MDPI (searched):** https://www.mdpi.com/journal/<slug>/special_issues?q=<query>&status=open for *Smart Cities*, *MAKE*, *Technologies*, *AI* and *BDCC*. Queries: grid, power system, energy, reinforcement learning, digital twin, control.
- **IEEE (not found):** IEEE calls for papers are not indexed as works in OpenAlex or Crossref. I searched OpenAlex for "call for papers" / "special section" in TSG, TPWRS, TSTE, TII and TNNLS (2025–2026) and found nothing usable. IEEE PES pages (ieee-pes.org) are not on the allowed-host list and were not attempted.
- **Elsevier (blocked):** www.sciencedirect.com returned a bot challenge (HTTP 403). A second attempt at the call-for-papers page was refused by this session's permission system. No Elsevier call could be read.

### 2.2 Open calls found (all MDPI; all read from the SI page on 2026-12-16)

Fit is rated against the original Energies SI themes: AI for resilient grids, grid-forming / virtual inertia, intelligent control, continual/online learning, digital twins, energy management.

| SI title | Journal (JCR per MDPI) | Deadline | URL | Guest editors (as listed) | Papers so far | Fit | Why |
|---|---|---|---|---|---|---|---|
| Intelligent and Decentralized Energy Systems for Smart Cities: AI, Flexibility, Blockchain, and Energy Communities | *Smart Cities* (Q1 Urban Studies \| Eng. Electrical and Electronic) | 31 Jul 2027 | https://www.mdpi.com/journal/smartcities/special_issues/4J3T39S3HR | Dr. Hamidreza Arasteh, Dr. Anand Rajendran, Prof. Dr. Josep M. Guerrero (all listing CROM, Huanjiang Laboratory, Zhuji) | 0 | **HIGH** | Topic list quotes: "Grid-forming technologies"; "Urban energy resilience"; "Digital twins for smart energy systems"; "AI-supported energy management"; "Explainable artificial intelligence…"; "Microgrids and smart buildings". The submission needs an urban/microgrid framing. |
| AI-Driven Solutions for Smart Energy and Carbon-Neutral Systems | *AI* (Q1 CS-AI \| CS Interdisciplinary Applications) | 30 Sep 2027 | https://www.mdpi.com/journal/ai/special_issues/7C5OJZLM02 | Dr. Chaoyu Gong, Dr. Jichao Hong, Dr. Xianyong Peng, Prof. Dr. Xiaojing Ma, Dr. Tao Zhang | 0 | **HIGH** (method angle), MEDIUM (grid-forming) | Quotes: needs "robustness under changing conditions"; "adaptive … decision-oriented intelligence"; "Physics-Informed and Physics-Guided AI … control of energy conversion and power systems"; "adaptive digital twins"; "reinforcement learning, model predictive control … energy-storage coordination"; "Robust, explainable, uncertainty-aware, safe, and transferable AI"; "validation using realistic energy-system data or platforms, and measurable improvements". Grid-forming is not named. |
| Smart Grids and Microgrids for Smart Cities: Integration and Optimization | *Smart Cities* | 28 Feb 2027 | https://www.mdpi.com/journal/smartcities/special_issues/955MMND075 | Prof. Dr. Carlos León de Mora, Dr. Sebastian Garcia | 1 | MEDIUM | "Optimization, control, and energy management (EMS) for urban microgrids"; data-driven/AI "to enhance grid intelligence, resilience". Deadline is probably too early for this project. |
| AI for Smart Grid Optimization—Technological Advances and Future Perspectives | *Technologies* (Q1 Eng. Multidisciplinary, **not a target category**) | 31 May 2027 | https://www.mdpi.com/journal/technologies/special_issues/65R594M0UO | Dr. Xiaoshun Zhang, Dr. Zhenning Pan | 5 | HIGH scope / **category mismatch** | "Smart grid control (adaptive control strategies, fault diagnosis and self-healing, stability control, etc.)". |
| Smart Grid and Energy Technology | *Technologies* | 30 Apr 2027 | https://www.mdpi.com/journal/technologies/special_issues/75K6T69A9E | Prof. Dr. Jesús María López-Lezama, Dr. Oscar Danilo Montoya | 2 | MEDIUM / category mismatch | "Smart grid planning, operation, control, and optimization"; keywords include "digital twins". |
| Artificial Intelligence for Smart Energy and Power Systems | *BDCC* (Q1 CS Theory & Methods \| CS Information Systems; **not a target category**) | 13 Oct 2027 | https://www.mdpi.com/journal/bdcc/special_issues/5T050JN1W0 | Dr. Chun Wei | 0 | MEDIUM / category mismatch | "Intelligent control strategies for new power systems, microgrids, and virtual power plants"; "power system stability" keyword. |
| Machine Learning and Knowledge Extraction for Data-Driven Modeling and Intelligent Control | *MAKE* (Q1 Eng. Electrical and Electronic \| CS-AI) | 31 Oct 2027 | https://www.mdpi.com/journal/make/special_issues/WA5UZ99798 | Prof. Dr. Péter Galambos, Prof. Dr. Tamás Haidegger, Prof. Dr. Radu-Emil Precup | 3 | LOW–MEDIUM | Keywords include "learning-based control", "reinforcement learning", "uncertainty-aware learning", "digital twins". The SI honours Prof. Levente Kovács, with a stated biomedical emphasis; power grids are not mentioned. |
| Artificial Intelligence for Next-Generation Adaptive Control Systems and Robotics | *AI* | 28 May 2027 | https://www.mdpi.com/journal/ai/special_issues/Q7YV6SI71N | Prof. Dr. Ewa Pawłuszewicz, Dr. Leszek Ambroziak | 1 | LOW | Adaptive control, but framed around robotics and automation. |

Open IEEE / Elsevier / Springer calls: **none verified** (see §2.1). The user, or a session with access to ieee-pes.org and sciencedirect.com, should check:
- IEEE PES "Calls for Papers" for TSG, TPWRS and TSTE special sections;
- the IEEE IES call list for TII;
- the "Call for papers" tabs of Applied Energy, Energy and AI, IJEPES and EAAI on ScienceDirect.

---

## 3. Regular-issue submission vs. matching Special Issue [ANALYSIS unless marked FACT]

| Dimension | Regular issue, IEEE Trans. (TSG/TPWRS/TSTE/TII) | Regular issue, Elsevier (Applied Energy / Energy and AI / IJEPES / EAAI) | MDPI Special Issue (*Smart Cities* / *AI*) |
|---|---|---|---|
| JCR Q1 status | NOT VERIFIED | NOT VERIFIED | PUBLISHER-STATED Q1 (MDPI) in Eng. E&E (*Smart Cities*) or CS-AI (*AI*) |
| Scope pressure | Pure power-engineering framing; the strongest RL/grid-control community (42 TSG hits) | Applied-energy framing (Applied Energy) or AI-method framing (EAAI, Energy and AI) | Must match the SI text. *Smart Cities* requires an **urban/microgrid** framing; *AI* requires an **AI-method** framing with an energy application |
| Length | IEEE page limits / overlength charges: NOT VERIFIED (author pages not reachable) | NOT VERIFIED | [FACT] "no restriction on the maximum length" (*Smart Cities*, *AI*, *Technologies*, *MAKE* about pages) |
| Review time | NOT VERIFIED; [HYPOTHESIS] typically months, with multiple rounds | NOT VERIFIED | [FACT] median first decision 25.05 days (*Smart Cities*), 20.43 days (*AI*) |
| Cost | [OpenAlex-reported] subscription route without APC possible; OA option 2645 USD | [OpenAlex-reported] Applied Energy/EAAI hybrid (OA 4430/3200 USD); Energy and AI 3630 USD, IJEPES 3920 USD (fully OA) | [FACT] 2000 CHF (*Smart Cities*), 1800 CHF (*AI*) |
| Evidence bar | [HYPOTHESIS] highest. Recent TSG RL papers include real-time test beds (e.g., 10.1109/tsg.2024.3466768), which sharpens our HIL gap | High; varies by journal | SI texts ask for "validation using realistic energy-system data or platforms" (*AI*) or AI/optimization for "resilience, and operational efficiency" (*Smart Cities*) |
| Timing | Any time | Any time | Fixed deadlines (31 Jul 2027 / 30 Sep 2027); SI papers are published continuously |
| Reviewer expertise | Power-systems specialists | Mixed | [HYPOTHESIS] Likely fewer power-dynamics specialists, especially in *AI*, so a lower chance of expert-level critique and less visibility to the power-systems community |
| Reputation in the power-systems field | Not measurable here | Not measurable here | Not measurable here. The user should weigh this. |

---

## 4. Ranked shortlist (3 venues)

1. ***Smart Cities* — SI "Intelligent and Decentralized Energy Systems for Smart Cities" (deadline 31 Jul 2027).**
   - Why: the **only** venue found in this session that has both (a) **publisher-stated** JCR Q1 in **Engineering, Electrical and Electronic** and (b) an open call that explicitly names "Grid-forming technologies", "Urban energy resilience", "Digital twins" and "AI-supported energy management". Its deadline is about two weeks later than the original Energies SI.
   - Caveats:
     - The paper must be framed around urban/microgrid energy systems.
     - The journal's power-dynamics output is thin (0 RL-control hits in OpenAlex).
     - Q1 is MDPI's statement, not checked at Clarivate.
     - APC is 2000 CHF.
2. **IEEE Transactions on Smart Grid — regular submission.**
   - Why: the strongest scope and community fit (42 RL-control papers since 2024 in OpenAlex, including real-time-test-bed work).
   - Caveats:
     - Quartile is **NOT VERIFIED**. Do not commit until the JCR check is done.
     - The evidence bar is likely the highest of all options, so the lack of hardware-in-the-loop testing is a real risk.
     - Review time and page rules are unverified.
     - No open special section was verified.
3. ***AI* (MDPI) — SI "AI-Driven Solutions for Smart Energy and Carbon-Neutral Systems" (deadline 30 Sep 2027).**
   - Why: **publisher-stated** JCR Q1 in **Computer Science, Artificial Intelligence**. The call text ("robustness under changing conditions", "adaptive", "physics-aware", "transferable AI", "adaptive digital twins", RL control) fits an adaptation/continual-learning method contribution closely.
   - Caveats:
     - Its JCR Q1 is in CS categories, not Engineering or Energy & Fuels.
     - CiteScore is only Q2 per MDPI.
     - The journal has little power-systems content, so the paper must stand as an AI-method paper.
     - Grid-forming is not named in the call.

Alternates if the user's JCR check confirms Q1:
- IEEE Trans. Sustainable Energy, Applied Energy, IJEPES or EAAI (regular issues).
- *Technologies* SI 65R594M0UO, only if "Engineering, Multidisciplinary" counts for the user.

---

## 5. Exactly what the user must check in JCR before we commit

Use the **latest JCR release** (expected to be the 2025 data year, released 2026; confirm in the tool). For each journal, record: JCR year, Impact Factor, **every** category with its quartile and rank, and the edition (SCIE/ESCI). The user should also decide whether **any category** at Q1 counts or only a **specific category**.

| # | Journal name as in JCR (verify exact spelling) | Categories to check |
|---|---|---|
| 1 | SMART CITIES | Engineering, Electrical & Electronic; Urban Studies (MDPI states Q1 in both) |
| 2 | IEEE TRANSACTIONS ON SMART GRID | Engineering, Electrical & Electronic (and any other listed) |
| 3 | AI (MDPI, ISSN 2673-2688) | Computer Science, Artificial Intelligence; Computer Science, Interdisciplinary Applications (MDPI states Q1 in both) |
| 4 | IEEE TRANSACTIONS ON SUSTAINABLE ENERGY | Engineering, Electrical & Electronic; Energy & Fuels; Green & Sustainable Science & Technology (whichever are listed) |
| 5 | APPLIED ENERGY | Energy & Fuels; Engineering, Chemical (whichever are listed) |
| 6 | INTERNATIONAL JOURNAL OF ELECTRICAL POWER & ENERGY SYSTEMS | Engineering, Electrical & Electronic |
| 7 | ENGINEERING APPLICATIONS OF ARTIFICIAL INTELLIGENCE | Computer Science, Artificial Intelligence; Engineering, Electrical & Electronic; Automation & Control Systems; Engineering, Multidisciplinary (whichever are listed) |
| 8 | ENERGY AND AI | Energy & Fuels; Computer Science, Artificial Intelligence (whichever are listed) |
| 9 | MACHINE LEARNING AND KNOWLEDGE EXTRACTION | Engineering, Electrical & Electronic; Computer Science, AI (MDPI states Q1) |
| 10 | ENERGIES | All categories (MDPI states highest Q3), to confirm and close the original option |

The categories in rows 4–8 are **the categories to look at, not claims** about what is listed. I could not verify any category assignment for non-MDPI journals.

---

## Issues identified

1. **No publisher-verifiable quartile for any IEEE/Elsevier/Springer/Wiley journal.** All the "classic" AI-for-power-grid venues remain unverified, so the ranking depends on the user's JCR check.
2. **The verified Q1 options are MDPI journals outside the power-systems mainstream.** *Smart Cities* and *AI* are Q1 per MDPI, but their power-systems output is small. This affects reviewer expertise and visibility. Reputation was not assessed: no measurable source was available.
3. **Category mismatch.** *Technologies* (Eng. Multidisciplinary) and *BDCC* (CS Theory/Info Systems) are Q1 per MDPI, but not in the categories the user named.
4. **Framing shift.** Moving from the Energies SI to *Smart Cities* requires an urban/microgrid framing. Moving to *AI* requires an AI-method-first framing. Either choice affects the Phase 1 research design, so the user should make it before Phase 1.
5. **MDPI does not state the JCR year** on the journal pages read (only the Energies flyer does). Quartiles may change at the June 2027 JCR release, before the submission deadlines.

## Open questions

1. Does "JCR Q1" mean Q1 in **any** category or in a **specific** category (Eng. E&E / Energy & Fuels / CS-AI)?
2. Is an MDPI journal acceptable to the user if it is JCR Q1, or is a specific publisher or society (IEEE PES) preferred?
3. Will the user check JCR for the 10 journals in §5, and IEEE PES / ScienceDirect call-for-papers pages manually?
4. Is a hybrid journal's subscription (no-APC) route acceptable, or is open access required (e.g., by a funder)?

## What I could not do

| Item | Host | What happened |
|---|---|---|
| Elsevier journal pages (IF, quartile, review time, calls for papers) | www.sciencedirect.com | HTTP 403 with a bot/captcha page for 6 journal home pages. A second attempt at a call-for-papers page was **denied by this session's permission system**, so I did not retry. |
| IEEE journal metrics | ieeexplore.ieee.org | The journal page is a JavaScript app with no metrics in its HTML. A request to its internal metadata endpoint was **denied by this session's permission system**. Not retried. |
| Springer (PCMPS) | link.springer.com | "Client Challenge" (bot check) page. |
| Wiley (IET GTD tested) | onlinelibrary.wiley.com | HTTP 403 "Just a moment..." (bot challenge). |
| Not attempted (not on the allowed-host list) | ieee-pes.org, www.elsevier.com, Clarivate JCR, scopus.com, scimagojr.com, journal-owned sites of JMPSCE / CSEE JPES | — |

- No IEEE CFP notices are indexed in OpenAlex or Crossref, so IEEE special sections could not be found indirectly.
- Page limits, overlength charges and review times for the IEEE and Elsevier journals are unverified.

## Sources consulted

| Source | Status |
|---|---|
| https://www.mdpi.com/about/journals (embedded data, "Highest JCR" column) | VERIFIED (read) |
| https://www.mdpi.com/journal/{smartcities, technologies, ai, make, batteries, bdcc, electricity, applsci, electronics, sensors} (embedded `quartileRanking`, `citeScoreCategoryRank`, IF, CiteScore, `apcChf`, median days; "Journal Rank" text) | VERIFIED (read) |
| https://www.mdpi.com/journal/{smartcities, technologies, ai, make, bdcc}/about | VERIFIED (read) |
| MDPI SI listings `…/special_issues?q=…&status=open` and SI pages 4J3T39S3HR, 955MMND075, 7C5OJZLM02, Q7YV6SI71N, 65R594M0UO, 75K6T69A9E, T5T5W876ZU, 5T050JN1W0, WA5UZ99798 | VERIFIED (read) |
| OpenAlex source records (`/sources/issn:<ISSN>`) for 20 journals | VERIFIED (aggregator data; not JCR) |
| OpenAlex works searches (RL-control and grid-control topic counts; CFP searches) | VERIFIED (relevance search, not exhaustive) |
| Crossref `/works/<DOI>` for 10.3390/technologies12030039, 10.35833/mpce.2023.000882, 10.1109/tsg.2024.3466768 | VERIFIED (title match) |
| Other example DOIs in §1.2 marked "(OpenAlex hit)" | UNVERIFIED at Crossref; listed only as topic indicators |
| Energies data and flyer | See A2_special_issue_journal.md (VERIFIED there) |
