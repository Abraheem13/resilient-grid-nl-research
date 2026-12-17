# A9 — Gate 0 Review: Terminology, Fact Consistency, Manuscript Readiness, TSG Author Requirements

| Field | Value |
|---|---|
| Agent | AGENT 9 |
| Role | Scientific Visualisation and Manuscript Specialist |
| Date | 2026-12-17 |
| Deliverable | Gate 0 review (sections 1, 3, 4, 5 of `gate0/GATE0_INSTRUCTIONS.md`; section 2 skipped as instructed: A9 wrote no Phase 0 report). Also: project glossary and notation convention proposed for adoption from Phase 1. |
| Status | **COMPLETE.** Limit: the TSG author guidelines are on blocked hosts. Only IEEE Xplore's journal metadata could be read (§4). |

Labels: **[FACT]** = read at the named source in this task. **[CHECKED]** = I recomputed or re-read it myself. **[ANALYSIS]** = my reasoning.

---

## 1. Scope reviewed

- **Read:** `docs/PHASE0_BRIEF.md`, `gate0/GATE0_INSTRUCTIONS.md`, `ISSUE_TRACKER.md`, `DECISION_LOG.md`, and every Phase 0 report:
  - A1;
  - A2 (both reports);
  - A3 (`.md` and `.csv`);
  - A4, A5, A6, A7, A8 and RD.
  - Where it bore on my focus, I read in full. Elsewhere I read headers, summaries, tables and the sections that terminology searches pointed to.
- **Re-checked myself:**
  - **A3 CSV statistics** (Python, `csv` module). Results: 148 rows; 148 VERIFIED (119 via Crossref, 28 via the arXiv API, 1 via OpenAlex); 28 TSG and 17 TPWRS entries; 96 entries from 2022–2027; no duplicate IDs or DOIs. **All match A3 §11.**
  - **A4 §5 weighted scores**, including both sensitivity cases. **All arithmetic correct.**
  - **A5 errata catalogue:** 12 rows of class "error" and 6 rows of severity High. **A6 §7.10:** 27 rows (14 S, 12 C, 1 R).
  - **IEEE Xplore metadata for TSG**, fetched live (§4).
- **Not re-done:** the A1 §2 cross-report check (21 items). I build on it and do not repeat it. My new findings are marked **NEW**.

---

## 3. Independent assessment (my area)

### 3.1 Terminology and ID collisions (all NEW unless noted)

| # | Collision | Where | Risk | Fix (adopt via §5 glossary) |
|---|---|---|---|---|
| T1 | **"frequency"** means three things: the NL update rate (Def. 2, $f_\ell$); grid electrical frequency (50/60 Hz); and in NL itself, "updates per sequence" in App. E.1 but "per unit time" in Def. 2 (A5 notation table). | A5, A6, RD; flagged by RD W1 and A1 item R | A reviewer misreads "high-frequency level" as a grid-frequency loop. | Bare "frequency" is reserved for grid frequency. Learning levels are described by their **update period** τ_ℓ. |
| T2 | **RD W1 suggests "learning rate" as a substitute for "frequency"** (RD §7 W1). RD D2 also says "several separated learning rates". | RD | "Learning rate" is the standard term for the step size η. Using it for update period is a **new** ambiguity introduced by the fix itself. | Never use "learning rate" for period. Write **step size η_ℓ**. Time-scale separation depends on both quantities together, via η_ℓ/τ_ℓ (A5 §5.1, fact 1). |
| T3 | **RD defines "level period = C^(ℓ)"**, but C^(ℓ) is a chunk length in tokens or ticks, not a time. A1 requires periods in physical time. | RD header vs A1 §1.4 | Unit errors when the stability rule ("slower than plant modes") is applied. | Chunk length C_ℓ is in ticks. Level period is τ_ℓ = C_ℓ·Δt_ℓ in seconds. |
| T4 | **"level"** has four senses: NL learning level; control-hierarchy level (primary/secondary/tertiary); "K-level" (O3); and voltage level. | A1 §1.2, A3 G7, A4 O3 | High in a control paper. | "learning level ℓ" (NL sense); "control layer" for primary/secondary/tertiary; "voltage level" only with the qualifier. |
| T5 | **Time steps are not distinguished:** integration step h (ANDES 10 ms or 1/30 s), control interval (0.1 s in A7) and learning tick. | A7 vs A8 | This is the root cause of the A7/A8 "contradiction" (A1 item 11). | h = solver step; Δt_c = control interval; Δt_ℓ = base tick of level ℓ; τ_ℓ = level period. |
| T6 | **Theme-cluster labels:** A2 uses theme clusters C1–C6, A3 uses literature clusters C1–C8 (entry IDs C1-01 …), and A1 writes "C1a/C1b" for A2 clusters next to A3 IDs such as "C4-17". In A2, C1 is grid-forming; in A3, C1 is the NL lineage. | A1 §1.3, A2 §2.3, A3 | Wrong cross-references in Gate 1 discussions. | A2 theme clusters are renamed **TC1–TC6** (with A1's TC1a/b/c and TC5a/b). A3 entry IDs (C#-##, T-##, N-##) stay as bibliographic aliases. |
| T7 | **D-codes:** RD directions D1–D6, decisions D-001…D-004, and deliverables ("D7" in the A7 header; "A2 (D1)" in A1 item 16). A4 renumbers the directions as O1–O7 (O1↔D2, O2↔D3, O3↔D4, O4↔D1, O6↔D5; O5 and O7 are new; D6 is rejected). | RD, A4, A7, A1, tracker I-013 | "D2" could mean a direction or Deliverable 2. | **O1–O7 are canonical from Phase 1**, with the D alias in brackets once. Decisions stay D-NNN. Deliverables are written "Del. N". |
| T8 | **E-codes:** A5 errata E1–E29 (+E18b), A6 errata E1–E27 (the same defect has different numbers, e.g. A5 E1 = A6 E2), A7 experiments E1–E4, A7 risks R-E1/R-E2. **I-codes:** A8 local I-1…I-7 vs tracker I-001…I-013. **R-codes:** RD references R1–R81 vs A7 risks R-E*. **N-codes:** A3 N-01…N-04 vs A4 N4-01…N4-33. | A5, A6, A7, A8, A3, A4 | Mis-citation. N-01 and N4-01 are different works. | Merged errata ERR-nn (alias columns A5/A6). Experiments EXP-n. Risks RISK-n. Local issues `<agent>-In`. One master bibliography (§3.3). |
| T9 | **Severity and evidence scales differ.** Severity: A5 uses High/Medium/Low; A6 uses C/S/R; the tracker uses Major/Minor. Evidence tags: [F]/[FACT], [A]/[ANALYSIS], [H]/[HYPOTHESIS], [MEASURED], [DERIVED], [CHECKED], [UNVERIFIED]. | All | Low. It makes merging tables error-prone. | Use the single scale in §5.3. |
| T10 | **Symbol clashes that will reach the manuscript:** NL memory 𝓜 vs swing-equation inertia M (= 2H); NL value v and query q vs voltage V and reactive power Q; NL key k vs gains k_p, k_i; chunk C vs capacitance; length L vs inductance and loss; f_ℓ vs grid f; α retention vs common control α; ℓ as both level index and loss. | A5 notation table, A6 | **High for a TSG paper**: power engineers read M, V, Q, f, C, L as physical quantities. | Use the §5.2 notation. A5's own κ, ν (keys, values) and θ^ℓ (parameters) already avoid most clashes. |
| T11 | **Equation numbering.** A5 and A6 correctly use camera-ready (CR) numbers and mark arXiv numbers ("arXiv (93)", "arXiv Eq. 93"). RD and A1 use bare "Eq. 31", "Eq. 28/71" (CR, implicitly). The two versions number differently (e.g. the CR DGD (27)–(29) is arXiv (54)–(57); the CR chunk index (74) is arXiv (93)). | RD, A1 | Wrong equation cited in the manuscript. | Always write "NL-CR Eq. (n)" or "NL-arXiv Eq. (n)". Our own equations are numbered independently and never mirror NL's numbering. |

### 3.2 Fact consistency (numbers that differ between reports)

Items already settled in A1 §2 are listed by item number only. The primary source for each is in the last column.

| # | Fact | Values found | Primary source / resolution |
|---|---|---|---|
| F1 | Equation errors in the NL camera-ready | A5: "12 wrong"; A6: "more than 25", in 27 rows; I-004: "12 confirmed" | [CHECKED] A5 has 12 rows of class "error" (6 rated High) in a 30-row catalogue. A6 has 27 rows: 14 S, 12 C, 1 R. **Primary: A5 for correctness and A6 for the version comparison.** I-004's sentence should follow A1 item 1. |
| F2 | C^(ℓ) definition and whether arXiv fixes it | A6: circular, fixed in arXiv. A5: max_t, not fixed. | A1 item 2: **A5 is primary.** A6 §1.3 row "CMS" repeats the wrong claim. Add it to the A6 erratum. |
| F3 | HOPE wins in NL Table 1 | A6: wins 7 of 10 metrics per scale. RD: loses on 2 of 11 columns at 1.3B. | Different column counts: A6 excludes Avg, RD includes it. RD also omits BoolQ (A1 item 5). **A6 §6.3 is primary** for any manuscript sentence. |
| F4 | ANDES wall time | A7: a 20 s TDS takes 0.9–1.6 s; 6 ms per RL step at Δt_c = 0.1 s (contended). A8: 7.3–16.8 s per simulated minute at h = 10 ms; 10 s of IEEE-14 takes 0.86 s at h = 1/30 s (idle). | Not contradictory once h and Δt_c are separated (T5). **A8's idle numbers are primary for h; A7's are primary for AndesEnv stepping.** Re-measure with a GFM case (A1 item 13). |
| F5 | grid2op, 14-bus | A7: 0.70 ms/step. A8: 1 315–1 347 steps/s (about 0.75 ms). | Consistent. |
| F6 | pandapower runpp | A7: 22–41 ms. A8: 24–26 ms. | Consistent; the case ranges differ. |
| F7 | Free disk | A7: 59 GB. A8: 60 GB falling to 25 GB. A1: 35 GB. | A time series, not a conflict. Housekeeping only. |
| F8 | Seed count | A7: ≥10 headline, ≥5 ablation. A8: 5–10. RD: ≥5. | A1 item 14: **adopt A7.** |
| F9 | TSG HIL share | A7: 18/100 abstracts mention HIL, real-time or test-bed. I-009 and A4 §0: papers "report HIL/real-time evidence". | **A7's wording is primary.** These are mentions found by a crude regex, not confirmed evidence. I-009 and A4 overstate this (A1 item 17). |
| F10 | TSG APC | A2_jcr: 2645 USD (from OpenAlex). IEEE Xplore metadata: `apc: 2800`, currency not shown (§4). | **NEW.** The publisher record is primary. The currency is unconfirmed. A2's OpenAlex value is outdated or from a different basis. |
| F11 | TSG Impact Factor | A2_jcr, D-004: NOT VERIFIED (IEEE pages unreachable) | **NEW.** IEEE Xplore's journal metadata states Impact Factor "10.1" (year not shown). It is publisher-stated, not read in JCR, and **does not establish the quartile**. I-005 stays open. |
| F12 | Number of A4 opportunities | A4 §0: "seven assessed, one rejected". A4 §1: "kept six directions (two re-scoped), added two". The Rejected table has three rows. | **NEW, internal to A4.** D1–D5 kept (5) + O5 and O7 added (2) = 7. "Kept six" should read "kept five". "One rejected" means one RD direction (D6). The other two rejected rows are framings, not directions. |
| F13 | Literature counts | A3: 148 rows (147 unique works). RD: 81 references (R1–R81; 3 occurrences of "UNVERIFIED"). A4: 33 new works (N4-01…N4-33). A1: at least 2 NEW works with no ID. | **No single count exists.** A3's coverage claims (§10) predate A4's 33 works. Merge before Gate 1 (§3.3). |
| F14 | N-01 year | A3 CSV: 2027 (Crossref issue). A3 §10: "2026/27". | The CSV note is correct. In the manuscript, cite the Crossref issue year with "online 2026". |
| F15 | Energies deadline, "SI-central" | RD W13 and D3 still treat Energies as the venue | Settled by D-004 (A1 item 16). |

### 3.3 Readiness of Phase 0 material for manuscript use

| Phase 0 material | Manuscript use | Ready? | What is missing |
|---|---|---|---|
| A3 CSV + A4 N4 table + RD §12 + A1 NEW | Bibliography | **No** | Four ID schemes. No BibTeX. **The CSV has no volume, issue or page fields**, which a journal reference list needs. Merge into one `refs.bib` with an alias column (C#-##, T-##, N-##, N4-##, R##). Keep the VERIFIED source per entry. |
| A3 §10 closest works, A4 §4 (C4-17, N4-01–06, N4-31/32), A1 §3.5 | **Related-work comparison table** (likely Table I) | **Partial** | No feature matrix yet. Proposed columns: learning at separated update periods / retention across recurring regimes / stability argument during adaptation / time scale of adaptation / fidelity (EMT, RMS or QS) / HIL / baselines incl. multi-forgetting-factor RLS / seeds. C4-17 and N4-03 must be read in full first (I-006). |
| A1 §1.2 time-scale table | Figure: time-scale map (plant modes vs learning-level periods) | **No** | A1 marks the numeric ranges UNVERIFIED (R40/R41 not checked). Each band needs a verified citation. |
| A5 §5.1 multi-clock abstraction | Notation of the method section | **Good basis** | It is A5's own notation, not NL's, so it can be used. Adopt §5.2. Every equation must be re-derived and gradient-checked (I-004). |
| A7 §1 / §2.1 testbed matrix; A8 §7.3 pins | Experimental-setup table; reproducibility appendix | **Partial** | Licence for OPSD primary data is unchecked. Hardware timings must be re-measured on an idle final machine with a fixed thread count (I-008). |
| A7 §5 statistical protocol | Evaluation section; IQM/CI and probability-of-improvement figures | **Ready as a plan** | Choose a figure style (vector PDF, colour-blind-safe palette, consistent method colours across all figures) in Phase 4. |
| A6 §6 Table 1 audit | At most one cautious related-work sentence | Internal only | Criticising the reference paper's numbers is not our contribution. Cite A6 facts only where needed. |
| A1 §1.3 theme map; A4 §5 scores | None | Internal only | — |
| A3 §10 search log | "Novelty search" statement; reviewer response | Partial | IEEE Xplore and Google Scholar searches are still required (A3, A4, I-006). |

---

## 4. Missing critical information (Phase 0 checklist) and TSG author requirements

**TSG source check [FACT, 2026-12-17]:**
- **Readable:** `https://ieeexplore.ieee.org/rest/publication/home/metadata?pubid=5165411` (IEEE Xplore journal record). The `RecentIssue` and `aboutJournal` pages return only a JavaScript shell. The record states:
  - ISSN 1949-3053 (print), 1949-3061 (electronic); sponsor IEEE PES;
  - open-access type "H" (hybrid); `apc` 2800 (currency not stated);
  - Impact Factor "10.1" and CiteScore "21.5" (year not stated);
  - current issue Vol. 17, No. 6, Nov. 2026; `electronicFrequency` "6".
  - Aims and scope (verbatim, start): "a cross disciplinary journal aimed at disseminating results of research on and development of the smart grid, which encompasses energy networks where prosumers, electric transportation, distributed energy resources, and communications are integral and interactive components, as in the case of microgrids and active distribution networks interfaced with transmission systems."
  - Links: submission is via `publishingportal.ieee.org` (not attempted); the author guidelines are at `ieee-pes.org/publications/authors-kit/` and `www.ieee-pes.org/publications/information-for-authors`.
- **Blocked (proxy HTTP 403, "host not allowed"):**
  - `ieee-pes.org` (authors kit, journal page);
  - `journals.ieeeauthorcenter.ieee.org`;
  - `www.ieee.org`;
  - `template-selector.ieee.org`;
  - `mc.manuscriptcentral.com`.
- **Therefore NOT VERIFIED:** page limits, overlength charges, template, review model (single- or double-anonymous), AI-use disclosure policy, and the article types and lengths accepted.
  - I state none of these.
  - Phase 6 needs `ieee-pes.org` and `journals.ieeeauthorcenter.ieee.org` allowed, or the user to save the PES "Information for Authors" page and the IEEE AI-disclosure policy into `_inputs/`.
  - I-003 (AI-use disclosure) currently cites MDPI's policy. It must be re-based on IEEE's.

**[ANALYSIS] Scope implication.** TSG's stated scope centres on **distribution-side** systems: microgrids, active distribution networks, DER, prosumers and data analytics.
- This favours A4's O5 (Volt/VAR in distribution feeders) and microgrid-framed grid-forming work.
- Bulk-transmission GFM studies (IEEE-39 with GFM units) are less central to TSG as stated.
- This is evidence for Gate 1 (I-013).

**Missing for Phase 1 (none critical):**
- (a) a project glossary and notation (§5);
- (b) a merged bibliography and errata table;
- (c) verified citations for the time-scale ranges;
- (d) the JCR quartile (I-005);
- (e) the TSG author guidelines (needed before Phase 6 per D-004; not needed for Phase 1).

---

## 5. Project glossary and notation convention (proposed for adoption from Phase 1)

### 5.1 Glossary

| Term | Definition (project use) | Do not use |
|---|---|---|
| grid frequency *f* (Hz), angular frequency ω | Electrical frequency of the AC system. "Frequency control" means control of *f*. | "frequency" for anything else |
| learning level ℓ = 1…K | One adaptive component of a nested learner, with ℓ = 1 the fastest (A5 §5.1) | bare "level"; "frequency level" |
| control layer | Primary / secondary / tertiary control hierarchy | "control level" |
| update period τ_ℓ (s) | Physical time between parameter updates of level ℓ | "update frequency", "learning rate" |
| chunk length C_ℓ (ticks) | Number of base ticks accumulated per update of level ℓ; τ_ℓ = C_ℓ·Δt_ℓ | "chunk size" used to mean a time |
| step size η_ℓ | Gradient or update gain of level ℓ | "learning rate" for a period |
| retention factor β_ℓ | Decay applied to the previous level-ℓ state (NL's α_t) | α (taken by control usage) |
| h, Δt_c, Δt_ℓ | Solver integration step; control interval; base tick of level ℓ | "step" without a qualifier |
| memory state θ^ℓ | Learned parameters or state of level ℓ | "memory" meaning RAM (write "RAM") |
| online adaptation | Parameter updates during deployment from streaming data | — |
| continual learning | Online adaptation evaluated for **retention** (performance on previously seen regimes) and **revision** (re-adaptation when a regime recurs or changes), plus forgetting and plasticity metrics | used as a synonym for online adaptation |
| regime | A recurring operating condition (season, topology, renewable share) with an identifier in the scenario schedule | — |
| learner stability | Non-expansiveness or boundedness of the update map itself | — |
| closed-loop stability | Stability of the plant with the adapting controller (A5 P5) | conflating it with learner stability |
| SIL / HIL | Software-in-the-loop (our evidence level) / hardware-in-the-loop (not available; never claimed) | "real-time validated" |
| NL, CMS, DGD | Nested Learning [NL-CR]; Continuum Memory System; delta gradient descent (NL-arXiv name) | "nested learning" in the generic nested-optimisation sense (A3 issue 1) |

### 5.2 Notation for the manuscript (avoids T10 clashes)

- **Power system:** *f*, ω, P, Q, V, δ (angle); H (inertia constant) or M = 2H; D (damping); R (droop); k_p, k_i (gains).
- **Learner:** θ^ℓ (state of level ℓ); κ, ν (key, value); 𝓛_ℓ or g_ℓ (inner objective; not ℓ); η_ℓ, β_ℓ, τ_ℓ, C_ℓ, K (number of levels); γ (RL discount).
- **Time:** t (base tick), h, Δt_c, Δt_ℓ.
- **Do not reuse:** 𝓜, q, v, k, C, L, f_ℓ in NL's sense.
- **Equation references:** "NL-CR Eq. (n)" and "NL-arXiv Eq. (n)". Our equations are numbered independently. Erroneous NL equations are never reproduced.

### 5.3 IDs, labels and severity

- **Opportunities:** O1–O7 (with the D alias once).
- **Theme clusters:** TC1–TC6.
- **Bibliography:** BibTeX key plus an alias column (A3/A4/RD IDs).
- **Other IDs:**
  - errata ERR-nn;
  - experiments EXP-n;
  - risks RISK-n;
  - tracker issues I-NNN;
  - decisions D-NNN;
  - deliverables "Del. N".
- **Evidence tags:** [FACT] (with source), [MEASURED], [DERIVED], [ANALYSIS], [HYPOTHESIS], [UNVERIFIED].
- **Severity:** Critical / Major / Minor.

---

## 6. Verdict

**PASS WITH ERRATA.** Nothing in my area would mislead Phase 1. The A1 §2 catalogue already captures the substantive contradictions. Errata to record:
- F2 (A6 §1.3 CMS row);
- F9 (I-009 and A4 wording);
- F10–F11 (TSG APC and Impact Factor are now publisher-stated; quartile still unverified);
- F12 (A4 count);
- T2 (RD W1's "learning rate").

**Conditions:**
- Adopt the §5 conventions at the start of Phase 1.
- Merge the bibliography (A3 + A4 + RD + A1 NEW) before Gate 1.
- Obtain the TSG author guidelines at source before Phase 6.

---

## Issues identified
1. ID collisions (T6–T8) and symbol clashes (T10). Proposed tracker item: Major (consistency), owner A9 + orchestrator.
2. TSG author guidelines are unreadable from this session (blocked hosts listed in §4). Major for Phase 6.
3. I-003 should be re-based from MDPI's AI-disclosure policy to IEEE's.
4. The bibliography has no single source and lacks volume, issue and page fields.

## Open questions
- Can the user allow `ieee-pes.org` and `journals.ieeeauthorcenter.ieee.org`, or save the TSG "Information for Authors" page into `_inputs/`?
- What currency is the IEEE Xplore `apc: 2800` in, and is it the TSG hybrid OA charge?

## What I could not do
- I could not read the TSG author guidelines, the template selector or the submission system (proxy 403).
- I did not open `publishingportal.ieee.org`.
- I did not re-audit NL equations or re-run simulators. I relied on A1/A5/A8 checks, except for the arithmetic and CSV checks listed in §1.

## Sources consulted
- All Phase 0 reports, the tracker and the decision log (read).
- `A3_literature_map.csv`: recomputed [CHECKED].
- IEEE Xplore publication metadata, pubid 5165411: fetched 2026-12-17 [FACT]. The raw JSON is kept outside the repository, in the session scratchpad.
- Blocked hosts: as listed in §4.
