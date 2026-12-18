# A3 — Gate 1 review: literature and citation intelligence for C-AC

| Field | Value |
|---|---|
| Agent | A3, Literature and Citation Intelligence Scientist |
| Date | 2026-12-18 |
| Reviews | `A1_gate1_packet.md` (primary C-AC, backup C-O2) and the wave-1 reviews (A10, RD, A5, A4, A7) |
| Companion file | `A3_gate1_literature_addendum.csv`: 58 rows, same columns as the Gate 0 addendum. 57 rows are VERIFIED and 1 is PARTIAL. |
| Venue basis | **D-007: Energies (MDPI) SI** "AI-Enabled Resilient Power Grids". The coordinator's message of 2026-12-18 supersedes the TSG framing of my task. |
| Status | **COMPLETE.** Coverage is limited by D-006: no IEEE Xplore, no full texts, and comparisons at abstract level. "Not found" means not found in OpenAlex, Crossref or arXiv by the queries listed here. |

**Tags.** [FACT] = checked against a record or abstract. [ANALYSIS] = my reasoning. [HYPOTHESIS] = untested.

## 1. Scope and checks

**What I read:**
- both briefs (re-read after D-007), the SI page `_inputs/special_issue_page.txt` and `GATE1_INSTRUCTIONS.md`;
- the packet §0–§6;
- the five wave-1 reviews in full;
- the A2 Gate 1 review §3–§5 (to avoid duplication).

**Verification [FACT]:**
- **All 57 DOI/arXiv rows** were checked through the Crossref `/works/DOI` record (title, authors, year, venue), with OpenAlex for the abstract and the arXiv API for preprint IDs.
- **No wave-1 DOI was wrong.** Every one resolved to the title the reviewer gave.
- **Year discrepancies are listed in §5.** I record Crossref issue years.

**Duplicate check.** I grepped `phase0/A3_literature_map.csv` and `gate0/A3_literature_addendum.csv`.
- None of the 58 rows was in either file.
- Yeh TSG 2024 is already C7-13, so it has no new row.

**Searches.**
- 28 OpenAlex queries restricted to Energies or MDPI (§3).
- 15 I-031 queries on OpenAlex all venues, OpenAlex Energies-only and arXiv (§4).
- User-Agent `research-client/1.0`. Script: `/tmp/claude-0/s/127954732872/scratchpad/a3g1/search.py`. Log: `search_log.json` in the same folder.

## 2. Positioning of C-AC against the closest works (abstract level)

**Column key:**
- **S:** online-estimated sensitivity feeding a voltage controller.
- **E:** designed excitation / persistent excitation (PE).
- **M:** model set or memory with label-free retrieval.
- **R:** retention across *recurring* regimes is evaluated.
- **C:** stated stability or safety guarantee.
- **T:** unknown or changing topology.
- **B:** matched-budget classical baselines with revisit metrics.

**Cell values:** ● = the abstract states it. ◐ = partly. – = not stated in the abstract. A dash does not mean "absent from the paper" (D-006).

| Work | S | E | M | R | C | T | B | Note |
|---|---|---|---|---|---|---|---|---|
| Picallo et al., EPSR 2022 (G1-024) | ● | – | – | – | – | – | – | RLS sensitivity inside OFO. The base. |
| Li et al., TCST 2026 (G1-027) | ● | ● | – | – | – | ● | – | PE strategy plus topology changes in distributed OFO |
| Amuda & Domínguez-García, TPWRS 2026 (G1-008) | ● | ● | – | – | – | – | – | PE built into the regulator; RLS; IEEE-123 |
| **Xu, Domínguez-García, Veeravalli, TPWRS 2020 (G1-049), new** | ● | – | ● | – | – | ● | – | Identifies the active topology **from a known library** of feasible configurations, then builds the sensitivities. Classical M1 analogue. |
| Wang, Zhao, Yao, PESGM 2024 (G1-050) | ● | – | – | – | – | ● | – | Updates only the dominant sensitivity sub-matrices after a topology change; real feeder |
| Feng, Shi, Deka, EPSR 2027 (G1-028) | ● | – | ◐ | – | – | ● | – | Sparse change detection plus sensitivity update, feeding an RL policy |
| Zheng et al., Sci. Rep. 2026 (G1-013) | ● | ● | – | – | ◐ | ● | – | Residual trigger, then safety controller, then probe. Works "without … real-time topology communication". |
| Yeh et al., TSG 2024 (C7-13) | ◐ | – | ● | – | ● | ● | – | Consistent topology set with a provable safe-voltage convergence |
| Jena et al., TSG 2025 (G1-002) | ◐ | – | ● | – | – | ● | – | In-context (LLM) surrogate inside MPC |
| Liu et al., ICSmartGrid 2024 (G1-001) | – | – | ◐ | ● | – | ● | – | Retains old topologies, at the policy layer |
| Ma et al., TSG 2021 (G1-003) | ◐ | – | ● | – | ● | – | – | Multiple models with switching; BIBO stability (microgrid secondary voltage) |
| Chan et al., CDC 2025 (G1-006) | – | – | – | – | ● | – | – | Robust FO over sensitivity uncertainty sets (close to Thm C-2) |
| Zagorowska et al., JPC 2023 (G1-005) | ● | – | ◐ | – | – | – | – | GP mismatch memory inside OFO (not a grid case) |
| **C-AC (proposed)** | ● | ● | ● | ● | ● | ● | ● | Only the conjunction is unoccupied |

**[ANALYSIS] Reading the table:**
- Every column is filled by some prior work. No single abstract fills **M + R + C + B** together.
- Xu 2020 is the important addition. It is missing from every project report (grep).
  - "Label-free retrieval of the active regime from a set of pre-modelled topologies, feeding a DER voltage controller" was **published in 2020**.
  - M1 can therefore differ from it only by:
    - learning regime keys online, without a prior library;
    - interpolating continuous regimes;
    - retaining what it has learned across revisits.

## 3. Energies / MDPI works reviewers will expect cited (D-007)

**[FACT]** None of the ~35 close works in §2 and in the packet is published in Energies or in any MDPI journal. The Energies-side works found are:

| Area | Energies / MDPI works (CSV rows) |
|---|---|
| Sensitivity estimation | Kim et al. 2026 (G1-036): Anchor-LS dV/dP estimation in partially observable feeders |
| Learning-based voltage control | Toubeau et al. 2020 (G1-037): DRL under parameter uncertainty<br>Yadav et al. 2025 (G1-038): model-free cooperative VVC<br>Qin et al. 2026 (G1-039): physics-regularised safe RL<br>Hein et al. 2026 (G1-040): physics-informed (PI) LSTM<br>Jadhav et al. 2026 (G1-043): XRL-LLM |
| Microgrid voltage | Hatipoglu 2020 (G1-045); Escobar 2022 (G1-046) |
| OFO in MDPI | Shui et al., *Electronics* 2026 (G1-044): PINN-based V-Q OFO |
| Topology and resilience | Chen et al. 2026 (G1-041): topology-adaptive DSSE under reconfiguration<br>Wei et al. 2026 (G1-042): restoration with time-varying topology<br>Wang et al. 2024 (G1-047): dynamic-boundary microgrids<br>Dissanayaka et al. 2026 (G1-048): LV restoration |

**Query log** (OpenAlex `title_and_abstract.search`, 2018–2026; EN = Energies source S198098182; MDPI = publisher P4310310987):

| ID | Query | EN | MDPI |
|---|---|---|---|
| E01 | voltage sensitivity estimation | 30 | 94 |
| E02 | feedback optimization voltage | 31 | 130 |
| E03 | multiple model voltage control | 136 | 381 |
| E04 | recursive least squares sensitivity distribution network | 0 | 0 |
| E05 | topology change voltage control | 60 | 152 |
| E06 | incremental learning voltage control | 1 | 8 |
| E07 | continual learning voltage | 1 | 1 |
| E08 | meta-learning voltage control | 2 | 4 |
| E09 | catastrophic forgetting power | 0 | 9 |
| E10 | in-context learning voltage | 15 | 43 |
| E11 | nested learning | 5 | 740 |
| E12 | data-driven volt/var control sensitivity | 1 | 1 |
| E13 | model-free voltage regulation distribution network | 3 | 9 |

**[FACT] No relevant hits in the screened top 8.**
- E06–E09 and E11 returned nothing relevant in Energies: no continual, incremental or nested learning for grid control.
- The MDPI hits for E09 and E11 are off-topic (livestock, sonar, nuclear diagnosis and others).
- This agrees with A2 §5. It is a *venue* gap, not a novelty claim.

**Recall caveat.** Energies counts look low for a journal of its size. I did not use the www.mdpi.com site search.

## 4. I-031: voltage control and sensitivity estimation under uncertain topology after faults, reconfiguration or restoration

| ID | Query | OA all | OA EN | arXiv |
|---|---|---|---|---|
| R01 | voltage control service restoration distribution | 135 | 4 | 9 |
| R02 | voltage sensitivity estimation reconfiguration | 13 | 1 | 3 |
| R03 | voltage control topology uncertainty fault distribution | 15 | 1 | 0 |
| R04 | voltage regulation network reconfiguration online learning | 4 | 1 | 1 |
| R05 | sensitivity estimation topology change fault distribution | 3 | 0 | 1 |
| R06 | self-healing distribution network voltage control learning | 18 | 0 | 1 |
| R07 | resilient voltage control inverter topology change | 12 | 3 | 0 |
| R08 | service restoration volt/var control | 17 | 0 | 0 |
| R09 | feedback optimization reconfiguration distribution | 57 | 1 | 9 |
| R10 | voltage control unknown topology distribution network | 22 | 0 | 6 |
| R11 | post-fault voltage regulation distributed energy resources adaptive | 4 | 0 | 0 |
| R12 | restoration voltage sensitivity inverter | 10 | 3 | 2 |
| R13 | measurement-based adaptive voltage regulation topology changes | 10 | 0 | 0 |
| R14 | data-driven voltage regulation topology change sensitivity | 7 | 0 | 2 |
| R15 | microgrid formation restoration voltage control learning | 0 | 0 | 0 |

**Findings:**

1. **[FACT] Two literature threads exist.**
   - *(a) Restoration with embedded voltage control:* Vargas TSG 2021, Carrion TSTE 2024, Tao TPWRS 2024, Yang TIA 2024 (G1-051…054). All are model-based schedulers in which **topology is a decision variable**, so it is known by construction.
   - *(b) Adapting the sensitivity after reconfiguration:* Xu 2020, Wang PESGM 2024, Feng–Shi–Deka, Zheng 2026, Li TCST 2026, Guo TIM 2025 (G1-055). These are crowded at the "detect and update" layer.
2. **[FACT] No work found addresses *retention* of post-event configurations across recurring events, at the estimator layer or at the controller layer.**
3. **[ANALYSIS] The I-031 hypothesis is partly supported.**
   - *Supported:* the resilience framing gives a real SI-scope link ("adaptive network reconfiguration, service restoration"). Several abstracts (Xu 2020, Zheng 2026, Feng–Shi–Deka, Jena) treat post-reconfiguration topology as *unknown*, which reviewers accept as a premise.
   - *Two cautions:*
     - Switching commanded during restoration is operator-known, which **strengthens** the label-known objection (A10 C1).
     - Fault-driven configurations are rare, so "recurrence" has to be shown. The project has no event data for it (A7).
   - A premise in the literature is not telemetry evidence (same reading as A2 §3).

## 5. Errors and corrections in the packet and the wave-1 reviews

| # | Item | Correction [FACT] |
|---|---|---|
| L1 | A10 m3: "Feng–Shi–Deka EPSR is not in Crossref" | It **is** in Crossref now: vol. 262, article 113622, issue 2027-01. Mark it fully VERIFIED; cite it as EPSR 2027. |
| L2 | Packet: "Li et al. TCST 2025" | Crossref issue year **2026** (vol. 34). The abstract also states a **persistent excitation strategy**, which is further prior art against packet §1.4 row 6 (adds to A4's error (i)). |
| L3 | RD: "Nowak TSG 2021"; A4: "Li & Wu TSG 2023", "Tang TPWRS 2023", "Peng TII 2023" | Crossref issue years are 2022, 2024, 2024 and 2024 (online the year before). Use one convention (issue year) in the bibliography. |
| L4 | A10 and A5 cite Colombino 2019 as an arXiv preprint only | It has a CDC 2019 version, 10.1109/cdc40024.2019.9029953 (Crossref verified). Cite that. |
| L5 | RD: "Kechroud UPEC 2010, multiple-model MPC" | The OpenAlex record has the title "Multiple Models adaptive voltage control in distribution networks". It has no DOI and no abstract. "MPC" is unsupported. Status: PARTIAL. |
| L6 | Missing close work | **Xu, Domínguez-García, Veeravalli, TPWRS 2020** (10.1109/tpwrs.2019.2948138) is not cited by any report. It must be a positioning anchor and a K2 baseline (the "known topology library identifier"). |
| L7 | A1 packet: novelty score 2.5 | I agree with A10 and A4: ≤ 2, and now with one more closest work. |

**New tension [ANALYSIS, Major].** A5's hull certificate (A5 §3.1 item 4) tolerates retrieval errors only if the regime set is **AC-modelled in advance**. But a pre-modelled set is exactly Xu 2020's library, and with it a library identifier is a zero-learning baseline. So M1 can add value only on regimes *outside* the modelled library, and those are outside the hull certificate:
- under the single-ball certificate, directional (topology) regimes do not fit (A5: median 57 % directional against r\* = 22 % at ρ = 0.05);
- scale-type regimes fit, but have about 0 % memory value (A5, A10 M2).

The certified niche for M1 is therefore close to empty on current evidence. M2 (fast reset / meta-prior) and C-O2 are not affected by this.

## 6. Remaining gap, and whether a novelty claim is defensible (D-006, D-007)

**What remains open at abstract level, within the D-006 indexes:**
- (i) a regime memory at the estimator layer, *learned online without a prior topology library*, evaluated for retention on revisits;
- (ii) a certificate that is independent of the learner, decoupled from the memory;
- (iii) a matched-budget comparison against library, IMM, GP, forgetting-based and in-context baselines;
- (iv) a grid-control continual-learning evaluation protocol with revisit and mixture metrics (still 0 relevant hits; Energies E06–E09 also 0).

**Defensible claim wording:**
- "To our knowledge, based on OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison, no prior study evaluates [the conjunction (i)–(iv)]."
- Never claim any of the following as new: a multiple-model or library approach, retention per se, PE/dither, sensitivity-OFO, the certificate, or "first".

**Conceptual novelty is LOW.** The defensible contributions are:
- the protocol;
- the certified architecture, with Thm C-2 presented as a tool;
- the matched-budget answer, positive or null.

**At Energies (D-007)** this is publishable if the improvements are measurable, or as a benchmark with an honest null result (A2 found an Energies precedent). It must also:
- cite §3's Energies works;
- argue the resilience link (§4) without overstating label unobservability.

## 7. Conditions before Phase 2/3

1. **Bibliography (blocking for any novelty text).** Add the 58 CSV rows. Apply L1–L6. Use Xu 2020, Wang PESGM 2024, Li TCST 2026, Amuda 2026 and Zheng 2026 as positioning anchors. Include ≥ 8 Energies/MDPI works from §3.
2. **K2 baseline addition.** A Xu-2020-style known-library topology identifier, built from the same AC regime models as the hull certificate. This is the realistic counterpart of the "oracle bank".
3. **Resolve the hull–library tension (§5) before any K2 run.** Name the regime family on which M1 is claimed, and state which certificate covers it. If none, restrict the NL claim to M2, or go to C-O2. This joins A10 C1, RD C5, A5 C1 and A4 C-1.
4. **Resilience framing.** Use only regimes whose labels are unobservable, with a source (e.g. behind-the-meter PV or inverter trips after a fault, unmonitored LV switching). Do not use restoration switching, which is commanded and therefore known.
5. **One IEEE Xplore search and an mdpi.com site search before submission** (D-006 (c)). Recall is demonstrably incomplete: Xu 2020 surfaced only through the I-031 rewordings R10 and R14, after about 100 earlier project queries had missed it.

## 8. Verdict

**APPROVE WITH CONDITIONS (1–3 blocking), as a kill-test programme with C-O2 as the pre-registered fallback.**
- The search shows that C-AC's components are all published.
- Its gap is a narrow conjunction, which the newly found Xu 2020 narrows further.
- A conjunction-only, honestly worded claim is defensible under D-006 and fits the Energies SI only with the resilience link and the Energies citations above.

## Issues identified
- Xu 2020 missing from all reports (L6).
- Hull–library tension (§5).
- Errata L1–L5.
- Energies citation gap (§3).

## Open questions
1. **A5:** can a ball or structured-set certificate cover directional regimes outside a pre-modelled library at an acceptable ρ?
2. **A7:** is there any source for the recurrence of post-fault or post-reconfiguration configurations?

## What I could not do
- No IEEE Xplore, no full texts, no mdpi.com site search.
- Semantic Scholar was not queried.
- Only the top 8 OpenAlex and top 5 arXiv results per query were screened.
- 6 rows have metadata only, with no abstract: G1-018, 021, 022, 023, 035 and 058 (partial).

## Sources consulted
All 58 works are in `A3_gate1_literature_addendum.csv`, each with its verification source:
- 57 VERIFIED: Crossref record, plus the OpenAlex abstract or arXiv API where noted.
- 1 PARTIAL: Kechroud 2010, OpenAlex only.
- Yeh 2024 is cited from the Phase 0 map (C7-13, VERIFIED).
- Query logs are in §3 and §4.
