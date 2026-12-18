# A9 — Frozen figure/table set and manuscript skeleton plan (Phase 3, wave 2)

| Field | Value |
|---|---|
| Agent | A9, Visualisation and Manuscript Scientist |
| Date | 2026-12-18 |
| Task | FR1-4 (shared figure/table set), FR1-9 (measurable-improvement metrics in figures and abstract), FR1-10 (MDPI compliance in the skeleton), FR1-11 (notation freeze). Prompt: `AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md`, section A9. |
| Status | **COMPLETE, with placeholders.** A5's G2 report (`A5_G2_value_gate_and_CERT.md`) did not exist when I finished, so every G2 number (ceilings, Δ_K2, absolute floor) is a slot marked **"pending A5"**. The K2 thresholds I quote are FR Gate 1 §3.2 X8 values, not A5's. A6 (method budgets) and A8 (run matrix, result schema) are being written in parallel; their slots are marked **"pending A6"** and **"pending A8"**. |
| Scratch | `/tmp/claude-0/s/127954732872/scratchpad/a9p3/` (`ifa.txt`: Energies IFA re-fetched today; `abs_null.txt`, `abs_pos.txt`: abstract templates; word counts by script) |

**Tags.** [FACT] sourced (source named). [MEASURED] produced in this session. [ANALYSIS] my reasoning. [PROPOSAL] for A1's pre-registration draft; A5/A7 ratify, FR freezes.

**Basis.** Direction C-O2R (D-009). Working title FR-A (D-011). G1 per A7: family (i) FAIL on both feeders; (ii) PASS on `case33bw`, FAIL on MV-rural; (iii) marginal PASS on `case33bw`, FAIL on MV-rural; no label-latency source (I-033). **This plan assumes KR-1 is triggered**, as A7 recommends. That means FR-A, no resilience wording in the title, abstract or claims, and family (iii) kept only as an optional `case33bw` cell. §6.3 lists the text changes if the FR rules otherwise.

---

## 0. Bottom line

- **10 main figures, 7 main tables, 5 supplementary items.** Each is frozen by ID, purpose, data source, axes and scales, comparators, reference lines and display order. Each states which pre-registered hypothesis it serves and what a null result looks like in it (§3, §4). The set is the same whether K2 comes out positive or null (FR2-10). Only the captions' result sentences differ.
- **Primary figure: Fig. 6**, a forest plot of paired, Holm-corrected 95 % CIs against the best non-oracle Tier-1 baseline, per cell. It carries the TOST band ±Δ_K2/2 and, for each cell, the outcome that was **predicted before the runs**. **Primary table: Tab. 7**, the outcome table (predicted vs observed, per cell × hypothesis).
- **Article skeleton** (§5): main text ≈ 7,950 words. About 10,500 words without references and about 11,750 with them, which sits between the Energies median (10,400) and Q3 (14,900) that A9 measured at Gate 1. 45–60 references. GenAI disclosure in Methods §2.8 and in Acknowledgments, the DAS, Abbreviations and Appendix A (symbols) are all in the skeleton.
- **Abstract templates** (§6): one null variant and one positive variant, each 200–201 words as written. Every result sentence carries a number and a comparator. No numbers are invented.
- **Notation freeze** (§7): 45 symbol rows, plus 6 new collisions/ambiguities. The **critical one is N-1: "X₀" names two different objects** (the AC nominal used as the norm reference, and possibly a LinDistFlow controller model). A6 and FR must rule.
- **Blockers:** none for Gate 3 planning. Open items: FR's ruling on I-033 (cell 33-iii), A5's G2 numbers, the selection rule for the "best non-oracle baseline" (§3.3, must be pre-registered), and whether unprojected learner arms are in the core matrix (needed for Fig. 8; A8 to size).

---

## 1. Inputs read

- `docs/PHASE0_BRIEF.md`, `PHASE1_BRIEF.md`, `PHASE3_BRIEF.md`.
- FR Gate 1 decision, in full. FR Gate 2 decision, in full. DECISION_LOG D-007…D-011.
- My own Gate 1 review (§2: Energies norms, the earlier figure set, TV1–TV14) and the Phase 0 glossary (`phase0/A9_review.md` §5).
- Phase 3: `A7_G1_regime_gate.md` (full) and `A3_bibliography_and_protocol.md` §3.3–§4 (GEM mapping, Energies works, anchor table).
- `_inputs/special_issue_page.txt` (scope, topics, keywords).
- AI_PROVENANCE_LOG.md (disclosure facts).
- **Energies Instructions for Authors, re-fetched 2026-12-18** (HTTP 200, UA `research-client/1.0`) [FACT, `ifa.txt`]. Verbatim rules used below:
  - abstract "about 200 words maximum", structured without headings, "Include any relevant preregistration numbers";
  - Methods: "Give the name and version of any software used … Include any pre-registration codes … disclose in this section details of how GenAI has been used";
  - back matter order: "Supplementary Materials, Author Contributions, Funding, Data Availability Statement, Acknowledgments, Conflicts of Interest, References";
  - the prescribed GenAI Acknowledgments sentence (§5.3);
  - figures "preferably no less than 600 dpi" in PNG/JPEG/TIFF, RGB colour; "English text and the correct mathematical symbols"; "A comma should be added in numbers of five or more digits"; every special character explained in the caption;
  - keywords: "Three to ten". **This closes FR2-8's "not re-verified" note.**

---

## 2. Pre-registered hypotheses and cells that the figures serve [PROPOSAL for A1]

A1 owns the pre-registration text. To keep the mapping robust if A1 renumbers, the IDs below are keyed to FR anchors.

### 2.1 Cells (feeder × family), with status after G1

| Cell | Feeder | Family | G1 (A7) | Status for K2 | Note |
|---|---|---|---|---|---|
| 33-i | `case33bw`, PV 1.05× peak load | (i) recurring load/PV | FAIL (scale-type) | predicted-null | |
| 33-ii | `case33bw` | (ii) declared tie-switch topologies TP1–TP5 | PASS 5/5 | KR-4 predicted-null for M1 vs library | the library and IMM are the realistic rivals |
| 33-iii | `case33bw` | (iii) post-fault restoration, 28 configurations; label unobservable to the local controller; latency swept | marginal PASS | **optional, pending FR (I-033)** | the only NL-positive-possible cell (M2, FR X3) |
| MV-i, MV-ii, MV-iii | SimBench MV-rural, PV ×s (**s ∈ {2, 3}: one value to be frozen**, A1/A8) | (i), (ii), (iii) | FAIL | predicted-null | dither signature 10–20× below σ_n (A7 §4.2) |

Cell IDs use "33-"/"MV-" prefixes so that no new "C" ID is created (TV3).

**Event tag (A3 open question 2).** In 33-iii and MV-iii, every event is tagged first-occurrence (FWT-type) or repeat (BWT-type). Fig. 6 and Tab. 6 show the two as sub-rows, because M1 can only help on repeats.

### 2.2 Hypotheses

| ID | FR anchor | Statement (operational) | Predicted outcome (source) |
|---|---|---|---|
| H-G1 | FR1-5 | Directional residual exceeds the pooled IV error, inside a hull certified at ρ̄ ≤ 0.1 | Already measured in Phase 3 (A7). Re-run by the Phase 4 code; reported as a gate result. |
| H-K0 | FR1-4 K0 | The IV estimator error scales as σ_n/(a_d √N); below the residual only in the cells A7 lists | as A7 §4.1 |
| H-CLID | §6.1-5 | Without dither, the estimator identifies the controller slope −1/k_q, not the plant | confirmed in principle (FR §2.3b). Shown as an instance of Forssell–Ljung 1999. |
| H-G2 | FR1-6, KR-2 | Value-of-memory ceiling (true-X OFO vs best no-learning physics/library baseline) ≥ Δ_K2 and ≥ the absolute floor | **pending A5** |
| H-K2a | KR-4 | M1 (keyed slow memory) vs the best non-oracle Tier-1 baseline on library-modelled regimes (33-ii; all (i) cells) | tie or lose (predicted null) |
| H-K2b | X3, KR-3 | M2 (scheduled-reset meta-prior) reduces post-event excess cost and violation-minutes in 33-iii | written prediction **tie** (aligned to A1 H5). Positive odds ≤ 1/3 (A6 judgement, FR §1.3). |
| H-K2c | KR-2 | Every MV cell and every (i) cell | tie (predicted null) |
| H-ABL | X9, KR-3 | M0 / +M1 / +M2 / +M1+M2. A mechanism is credited only if its ablation CI excludes 0. | none credited. M2 possible only in 33-iii. |
| H-SAFE | KR-5, FR1-9 | Projected learners: 0 certificate breaches. Violation-minutes, projected vs unprojected learners. | 0 breaches. VM(projected) ≤ VM(unprojected) in directional cells; tie in (i) cells [HYPOTHESIS]. |
| H-LAB | X4, §6.2 | Labelled bank with communications ≈ oracle. Degradation grows with label latency L. | descriptive sweep; this is the comparator for any post-event claim |
| (descr.) | FR1-9 | Compute per step and floats per method | descriptive |

### 2.3 Reconciliation with A1's pre-registration draft

A1's draft `A1_preregistration_draft.md` appeared while I was finishing. I read §A2, §A6, §A9 and §A11; I did not edit it.

**Adopt A1's IDs as master.** My working IDs map as follows:

| My ID | A1 ID |
|---|---|
| H-SAFE (breaches) | H1 / outcome row C11 |
| H-G2 | H2 / C13 |
| H-K2c, (i) cells | H3 / C1–C2 |
| H-K2a | H4 / C3–C4 |
| H-K2b | H5 / C5–C6 |
| H-K2c, MV cells | H6 / C9 |
| H-CLID | H7 / C12 |
| H-LAB | C7–C8 |
| H-ABL | C2, C4, C6 (N1/N2 vs N0) |

- H-G1 and H-K0 are A1's K0 gate (§A10.1), not hypotheses.
- **Arms:** main-8 = B0, B1, B2, B4, B5, B6, B10, N3. References: U1, U2, B7. Supplementary: B3, B8, B9, N0–N2.
- **Symbols adopted from A1:** J_exc, VM_W, n_br, 𝓗. These replace my J-excess wording, VM-per-event and 𝒳_c (§7.3).

**Points of agreement:**
- "best" baseline chosen on the tuning draws (A1 §A10.2 = my §3.3);
- MV-rural ×2 as the single scaling (A1 §A3; my issue 6 is closed if FR agrees);
- estimator probe E_{e,j} kept as a diagnostic.

**Differences to resolve:**
1. A1 names its outcome rows **C1–C13**. That re-creates the "C" overload (TV3: candidates, conditions, C_ℓ). Rename them **OC-1…OC-13**. Fig. 6 rows are OC rows grouped by feeder × family (my 33-i … MV-iii).
2. A1 H1 has no projected-vs-unprojected VM contrast. My H-SAFE VM part is an *additional* descriptive contrast that needs unprojected arms (issue 4).
3. A1 counts 17 non-oracle arms against X7's "≤ 12". This does not change the main-8 display.

---

## 3. Frozen figure set

### 3.1 Rules common to all figures [PROPOSAL; frozen with the pre-registration]

1. **Frozen:** ID, purpose, data source, axes and scales, comparators, reference lines (Δ_K2, TOST band, floor, IV-error lines), the cells and methods shown, method order, the colour and marker per method, and the rule for choosing the representative event.
2. **Not frozen:** axis limits, panel layout, and caption prose apart from the definitions.
3. Any change after the SHA-256 freeze goes in a deviation log in the Supplementary.
4. **Generation.** Every figure is produced by one script under `figures/` (Phase 4, A8 layout), from the archived result files only. The script hash and the input-file hashes are written into the figure metadata.
5. **Format** [FACT, IFA]: PNG or TIFF at ≥ 600 dpi, RGB, English only, a true minus sign (−), thousands commas for numbers of ≥ 5 digits, and every symbol explained in the caption. Acronyms are defined again at their first use in a figure or table.
6. **Colour and encoding** [checked with the dataviz validator, `validate_palette.js`, light surface]:
   - Method identity is carried by **position and row labels** (forest plots, dot plots), never by colour alone.
   - Where lines overlap (Fig. 4, Fig. 7, Fig. 9), at most **3 highlighted series** take categorical slots 1–3 (#257de0 blue, #f47230 orange, #00b894 aqua). Those three pass every all-pairs CVD and normal-vision check.
   - Reference bounds (oracle bank, true X, labelled bank) are **neutral grey**, with dashed or dotted line styles.
   - Every series also gets a distinct marker or line style, because the paper will be read in print and greyscale.
   - An 8-slot palette passes the adjacent-pair checks only (worst CVD ΔE 11.8). Four of its slots are below 3:1 contrast on white, so direct labels are mandatory wherever more than 3 colours appear.
   - No dual axes.
   - Log scales are declared in the axis label.
7. **Main-text methods (≤ 8, FR X7), fixed order:**
   1. Nominal X₀ OFO;
   2. tuned IEEE-1547-type droop;
   3. IV-RLS with dither;
   4. MFF-RLS (M0 twin);
   5. Xu-2020-type library identifier;
   6. IMM over the AC bank;
   7. meta-features + adaptive last layer (M2 twin);
   8. NL design point (M1 + M2).

   Shown as reference lines, not counted among the 8: the oracle-regime bank, true X, and the labelled bank with communications.

   All the other Tier-1 methods go to the Supplementary (Tab. S3): Amuda-style RLS, sparse GP (M1 twin), labelled bank with delayed labels, and the NL ablation arms. **Exception:** if the best non-oracle Tier-1 baseline of a cell is not among the 8, it is added to that cell's rows.

### 3.2 Figure list

| Fig. | Title (working) | Purpose | Data source | Axes / encoding | Serves | How a null looks |
|---|---|---|---|---|---|---|
| 1 | Test feeders and regime families | Context: PV buses, tie switches, one restoration example, MV-rural inset | Declared configuration (A7 §3.1, §3.3): PV at buses 8/13/17/24/29/32, 0.65 MW each; 6 tie switches; the 33-iii example "fault 31→32, tie 17–32" | Schematic. Colour codes: DER bus, tie switch, faulted line. | context | n/a |
| 2 | Architecture and protocol timeline | One fixed loop: estimator → projection onto the certified hull → projected OFO step. A timeline of visits and events with the W = 2 h windows, and where J_rev, J_mix, T_ε, VM and J_post are measured. | Method spec (pending A6); metrics (Tab. 4) | Block diagram plus a time axis (h) | context | n/a |
| 3 | Regime audit (G1) | Shows where any estimator *could* see a regime change | `gate.json`-type output, re-run in Phase 4 | Strip plot: x = family, faceted by feeder; y = directional residual e_k (relative ‖X₀‖₂, log); horizontal lines = pooled IV error at σ_n ∈ {5·10⁻⁴, 2·10⁻³, 5·10⁻³} at the declared budget; marker filled if inside the hull at ρ̄ ≤ 0.1 | H-G1 | All points below the σ_n = 2·10⁻³ line (MV-rural, all (i) cells). Shown, not hidden. |
| 4 | Identifiability (K0) and closed-loop identification | (a) IV error vs data window; (b) the −1/k_q demonstration | IV runs (Phase 4 rerun of `ivsim`) | (a) log–log: x = window N (min), y = ‖X̂ − X̄‖₂/‖X₀‖₂; lines for a_d ∈ {0.10, 0.20}; panels per σ_n; dashed lines at the p90/max residual per family; a reference slope of −1/2. (b) x = droop slope k_q, y = estimated slope at a_d = 0, with the −1/k_q curve. | H-K0, H-CLID | (a) error curves stay above the residual lines over the whole budget. (b) points sit on −1/k_q: the expected, known result. |
| 5 | Value-of-memory ceilings (G2) | Shows where memory **can** pay, before any learner runs | **pending A5** (G2 outputs, Phase 4 rerun) | Dot plot per cell (rows): excess cost over true-X OFO (% of no-control cost; mean dot, p90 whisker) for nominal X₀, library identifier, IMM, labelled bank with communications; a second panel with violation-minutes per event; vertical lines at Δ_K2 and the absolute floor | H-G2, KR-2 | Ceiling below the floor, so the cell is hatched "predicted-null (KR-2)" and its K2 row in Fig. 6 is greyed |
| 6 | **Main benchmark (primary)** | K2 result, per cell | Episode-level results (pending A8 schema); paired hierarchical bootstrap | Forest plot. Rows = cell (33-iii split first/repeat) × method (main 8). x = paired difference vs the best non-oracle Tier-1 baseline in excess cost over the oracle-regime bank (% relative), with a Holm-adjusted 95 % CI. Shaded TOST band ±Δ_K2/2; dashed line at −Δ_K2. An open marker at the **predicted** outcome category; a filled marker at the observed estimate. Side panel: the same for violation-minutes per event. | H-K2a/b/c | CIs inside the TOST band ("tie" only if TOST passes) or crossing 0 ("inconclusive"). The legend names all four outcomes: win / tie / lose / inconclusive. |
| 7 | Representative post-event transient | Shows *how* the transient and the violations play out | Tick-level trace of one pre-selected episode | Stacked panels on one time axis (−0.5 h to W = 2 h after the event): (a) voltage envelope at the DER buses, limits shaded; (b) ‖X̂_t − X_t‖₂/‖X₀‖₂; (c) cumulative excess cost. Lines: oracle bank (grey), best Tier-1 (slot 1), NL design point (slot 2), nominal X₀ (slot 3). | H-K2b, H-SAFE | The lines overlap. The caption gives the cell's paired statistic, so one trace is never read as the result. |
| 8 | Safety during adaptation | "Measurable improvement" in safety (SI) | Episode-level VM, VI and breach counts | Dot plot: rows = learner; x = violation-minutes per event (log1p), projected vs unprojected pair joined by a line; breach count printed per row; droop and nominal as references | H-SAFE, KR-5 | The pairs coincide, so the projection costs and buys nothing in VM. Breaches = 0 is printed even if it is the expected value. **Unprojected arms need A8 budget (§8, issue 4).** |
| 9 | Mechanism ablation | Credits M1 or M2 only if their CIs exclude 0 | NL ablation arms (4 arms, pending A6) | Interaction plot per cell: x = {M0, +M1, +M2, +M1+M2}; y = primary metric minus M0, with paired 95 % CI; sparse GP and the M2 twin as grey reference markers | H-ABL | Flat lines with every CI covering 0: no mechanism is credited |
| 10 | Compute vs performance | Computational efficiency (SI). Shows the matched budget held. | Per-step timing and float counts (A8 logging) | x = µs per step (log); y = excess cost over the oracle (cell-pooled median); marker area = state floats; shaded ±5 % budget band around the NL design point's floats | descriptive (FR1-9) | n/a. Methods sit at similar cost with no performance separation. |

**Representative-event rule for Fig. 7 (result-blind)** [PROPOSAL]:
- If 33-iii is kept: the configuration with the largest directional residual (fault 31→32 restored via tie 17–32; e_k = 0.636, A7 §4.3), at its first occurrence in schedule draw 1, seed 1. If that configuration does not occur in draw 1, use the earliest draw in which it does.
- If 33-iii is dropped: the configuration in 33-ii with the largest residual (from A7 `gate.json`), at its first entry.
- The rule depends only on regime properties known before any run.

### 3.3 Definition the figures depend on: "best non-oracle Tier-1 baseline" [PROPOSAL, must be pre-registered]

- If the comparator is chosen as the best method **on the test results**, it is a maximum over about 10 methods. That biases K2 towards a null and the CIs towards being too narrow.
- **Rule:**
  - per cell, choose the best non-oracle Tier-1 method on the **tuning** schedule draws, which are disjoint from the test draws (the same draws as the matched tuning budget);
  - freeze that choice;
  - report the test-set rank as well.
- A6 and A1 must adopt this rule or an alternative before the freeze.

### 3.4 Supplementary figures

| ID | Content | Serves |
|---|---|---|
| Fig. S1 | Estimator-layer retention: heatmap of E_{e,j} = ‖X̂(end of visit e) − X_j‖₂/‖X₀‖₂ for 33-ii, with estimator BWT and FWT summarised (A3 §3.3) | secondary. **I recommend that estimator BWT/FWT stay diagnostic, not frozen as K2 metrics** (answers A3 open question 1). |
| Fig. S2 | Label-latency sweep: post-event excess cost and VM vs latency L for the labelled bank, with the communication-free methods as horizontal references | H-LAB |
| Fig. S3 | AC-solver validation: max \|ΔV\| vs pandapower per feeder × topology, against the 1e-8 line | FR1-8 |

---

## 4. Frozen table set

| Tab. | Title (working) | Columns | Data source | Serves | Null |
|---|---|---|---|---|---|
| 1 | Positioning against the closest work | Work; S, E, L, T, C, R, P (A3 §3.5 legend); role in our study | A3 anchor table (14 rows, abstract-level, D-006 caveat in the caption) | context. The novelty sentence template in §5.2 rests on column P. | n/a |
| 2 | Test feeders and PV declaration (FR2-1, FR2-2) | Feeder × scaling; peak load; installed PV by sgen type; scaled types named; peak PV / peak load; IBR share of local generation energy with wind as IBR and as non-IBR; % steps PV > load; % steps with reverse flow; annual PV / load; DER buses; inverter S, Q_max | FR Gate 2 §4.2 (MV-rural); A7 §3.1 (`case33bw`); A7/A8 reproduce | FR2-1 | n/a |
| 3 | Regime families and recurrence | Cell; n configurations; vertices; visits/yr; median dwell; median gap; label observability **to whom, with source** (P1–P5, A7 §4.5); data budget (2 h / 7 d); G1 result; ρ̄_need; cell status | A7 §3.3, §4.3, §4.5 | H-G1 | Status "predicted-null" stated in the table |
| 4 | Metrics | Symbol; name; definition; window; unit; lower/higher better; primary/secondary; GEM analogue | A1 (frozen text); A3 §3.3 mapping | all | n/a |
| 5 | Evaluated methods and matched budget | Method; tier; role (twin of); state floats; updates per tick; offline configurations; tuning trials; ±5 % check vs the NL design point; data used | **pending A6** (case33bw budget numbers) | FR1-4 budget rule | A row outside ±5 % is flagged, not dropped |
| 6 | Main results | Cell (first/repeat sub-rows) × main-8 methods + references; excess cost over oracle (mean, p90); VM per event; VI; J_post; T_ε; J_rev; paired difference vs best baseline [Holm 95 % CI]; TOST result | Phase 4 results | H-K2a/b/c, H-SAFE | Ties and losses appear in the same table as any win |
| 7 | **Pre-registered outcome table** | Cell × hypothesis: predicted (win/tie/lose, written before the runs, with the SHA-256 of the pre-registration) / observed / verdict / KR rule triggered | Pre-registration + Tab. 6 | all; KR-2/3/4 | This table *is* the null-result statement |

**Supplementary tables:**
- Tab. S1: hyper-parameter ranges and tuned values (A6).
- Tab. S2: software and versions (pandapower 3.5.6, SimBench 1.6.3, numpy 2.4.6, scipy 1.18.1, cvxpy 1.9.4, …, as recorded by A7; A8 pins the final list).
- Tab. S3: all Tier-1 methods × all cells.
- Tab. S4: Prop. CERT vertex-pair test per family (ρ̄_need, dropped configurations).
- Tab. S5: deviations from the pre-registration (empty if none).

**SI "measurable improvements" → where it is measured** (for the cover letter; FR2-9):

| SI wording | Our measure | Where |
|---|---|---|
| stability | certificate breaches; sustained oscillations (KR-5) | Fig. 8, Tab. 6 |
| operational security | violation-minutes and violation integral during adaptation and in W | Fig. 6 side panel, Fig. 8, Tab. 6 |
| resilience | post-event J_post and VM vs labelled bank with communications (**only if KR-1 passes**; otherwise reported as "post-fault restoration cell" without resilience wording) | Fig. 7, Tab. 6 |
| computational efficiency | µs per step, floats, updates | Fig. 10, Tab. 5 |
| energy management performance | excess cost over oracle | Fig. 6, Tab. 6 |

---

## 5. Manuscript skeleton (Energies Article)

### 5.1 Structure and word budget

**Norms** [FACT, A9 Gate 1 §2.1, n = 12 comparable Energies articles, relevance-ranked]:
- median 23.5 pages;
- 10,400 words including references (Q1–Q3 7,300–14,900), ≈ 9,200 excluding them;
- 11 figures;
- 5.5 tables;
- 30.5 references.

| § | Section (Energies order) | Content | Words | Fig./Tab. |
|---|---|---|---|---|
| — | Title | FR-A (D-011); FR-A-R only if G1 passes for (iii) by 2027-02-12 | — | — |
| — | Abstract | §6 template | 200 | — |
| — | Keywords | FR Gate 2 §6, 9 items + slot 10: "resilience of power systems" if KR-1 passes, otherwise "PV-rich distribution networks" | — | — |
| 1 | Introduction | 1.1 PV-rich feeders and sensitivity drift; OFO and the need for sensitivities. 1.2 Adaptive and memory-based estimation (RLS, PE, library, IMM, GP, meta-learning; NL cited as the *source of a design point*, never new theory). 1.3 Gap via the §6.1-1 template + Tab. 1. 1.4 Hypotheses (IFA: "specific hypotheses being tested") and **one** primary contribution (the protocol and benchmark), with supporting items (ceilings; the certificate as an applied tool). 1.5 Organisation. | 1,200 | Tab. 1 |
| 2 | Materials and Methods | | 3,000 | |
| 2.1 | Feeders, PV declaration, AC truth and validation | | 350 | Tab. 2, Fig. 1 |
| 2.2 | Regime families, generators, label observability (to whom, with source), event schedules (synthetic, declared; latency swept) | | 450 | Tab. 3 |
| 2.3 | Certified projected OFO; Prop. CERT as an applied tool (wording from A5's FR1-3 reading, **pending A5**); proof sketch in App. B | | 400 | Fig. 2 |
| 2.4 | Evaluated estimators (Tier-1) and the NL design point (M1, M2; τ_ℓ, C_ℓ, η_ℓ; joint implicit update) | | 650 | Tab. 5 |
| 2.5 | Evaluation protocol and metrics (GEM adaptation, A3 §3.3) | | 400 | Tab. 4 |
| 2.6 | Pre-registration (ID/DOI), cells, predicted outcomes, matched budget, seeds (≥ 10, CRN), schedule draws (≥ 3), statistics (paired hierarchical bootstrap, Holm, TOST ±Δ_K2/2), choice of best baseline (§3.3) | | 450 | — |
| 2.7 | Software, versions, determinism, compute, code availability | | 150 | Tab. S2 |
| 2.8 | Use of generative AI (IFA Methods rule; §5.3) | | 150 | — |
| 3 | Results | | 2,500 | |
| 3.1 | Regime audit and identifiability | | 450 | Fig. 3, Fig. 4 |
| 3.2 | Value-of-memory ceilings | | 350 | Fig. 5 |
| 3.3 | Benchmark results and outcome table | | 700 | Fig. 6, Tab. 6, Tab. 7 |
| 3.4 | Post-event transient and safety during adaptation | | 500 | Fig. 7, Fig. 8 |
| 3.5 | Mechanism ablation | | 300 | Fig. 9 |
| 3.6 | Computational cost | | 200 | Fig. 10 |
| 4 | Discussion | When memory can and cannot pay (regime distance vs estimator error; scale-type insensitivity; library sufficiency); predicted vs observed; operator implications; **limitations**: SIL quasi-static only, synthetic plant regimes and events, label premise read at abstract level, single-tie restoration, two feeders, no IEEE Xplore search (D-006) | 1,000 | — |
| 5 | Conclusions | | 250 | — |
| — | Back matter | Supplementary Materials (Fig. S1–S3, Tab. S1–S5, code archive); Author Contributions (CRediT); Funding; **DAS**; **Acknowledgments with the GenAI sentence**; Conflicts of Interest; **Abbreviations** | 600 | — |
| — | Appendix A | Nomenclature (§7 symbols table) | 150 + table | — |
| — | Appendix B | Prop. CERT statement, vertex-pair test, proof sketch (A5) | 350 | Tab. S4 |
| — | References | 45–60 (≥ 8 Energies/MDPI: 14 available, 10 without the KR-1-dependent ones, A3 §3.4) | ≈ 1,250 | — |

**Totals** [ANALYSIS; arithmetic checked]:
- Main body (§1–§5): 1,200 + 3,000 + 2,500 + 1,000 + 250 = **7,950** words.
- Plus abstract 200, figure and table captions ≈ 550 (10 × 55), table text ≈ 700, back matter 600, appendices 500 = **≈ 10,500 without references**.
- With ≈ 1,250 words of references: **≈ 11,750**.
- That is above the sample median (10,400) and well inside Q3 (14,900). The excess is justified by 45–60 references and the outcome tables.
- 10 figures (sample median 11) and 7 tables (Q3 8.5).

**What changes with the outcome (FR2-10).** The structure is identical whether K2 is positive or null. Only these change:
- the result sentences in the abstract (§6);
- §3.3 prose;
- §4's first subsection ("why memory paid in cell X" vs "why it could not");
- the conclusion sentence.

No figure or table is added or dropped.

### 5.2 Fixed text slots

- **Novelty sentence** (Introduction 1.3; FR §6.1-1, verbatim template): "To our knowledge, based on OpenAlex, Crossref, arXiv and Semantic Scholar searches (no IEEE Xplore) and abstract-level comparison, no prior study evaluates revisit, post-event transient and safety-during-adaptation metrics under a matched-budget rule for certified adaptive Volt/VAR control." Update it after the FR1-2 Xplore and mdpi.com searches, which need the user's go-ahead.
- **Certificate scope** (FR2-3): "Stability is certified over the declared regime set; voltage-limit violations are measured and reported, not guaranteed."
- **NL wording** (X9): "an NL-derived design point (keyed slow memory and scheduled-reset meta-prior), motivated by [Behrouz et al. 2025]". Never "nested learning applied for the first time".
- **GEM wording**: A3 §3.3 citation sentence, with the task-aware caveat.

### 5.3 MDPI compliance text (drafts with placeholders) [FACT for the rules, IFA 2026-12-18]

- **Methods §2.8 (GenAI):** "Generative AI ({TOOL}, {VERSION}; Anthropic) was used under the authors' direction for literature search and verification, mathematical checks, pilot simulations, code drafting, analysis scripts and manuscript drafting. All prompts and agent outputs are logged ({ARCHIVE_DOI}, file AI_PROVENANCE_LOG and prompts folder). Pre-registration, final analysis decisions and all claims were reviewed and approved by the authors." The scope is to be confirmed by the user (**FR1-12b, still open**).
- **Acknowledgments (prescribed sentence):** "During the preparation of this manuscript/study, the author(s) used {TOOL, VERSION} for the purposes of {literature search and verification, simulation code, data analysis and drafting of text}. The authors have reviewed and edited the output and take full responsibility for the content of this publication."
- **Data Availability Statement** (MDPI type "Data derived from public domain resources" combined with "publicly accessible repository"): "The code, regime and event generators, pre-registration and raw results are openly available in {REPOSITORY} at {DOI} under the {BSD-3/MIT} licence. The data were derived from public resources: SimBench {version} profiles (ODbL; fetched at runtime and not redistributed, {URL}), Open Power System Data ({dataset}, CC-BY 4.0, {DOI/URL}) and the pandapower `case33bw` network ({version})."
- **Pre-registration code.** The IFA asks for pre-registration codes in the abstract and Methods. A SHA-256 hash in DECISION_LOG is not a public code. **I recommend depositing the frozen pre-registration with a DOI (e.g. Zenodo or OSF) before any K2 run, by 2027-02-26.** This is an outbound action and needs the user's go-ahead.
- **Abbreviations** (draft list, 30): AC, CI, CRN, DAS, DER, DMS, FWT, BWT, GEM, GP, IBR, IFA, IMM, IV, KR, LDF (LinDistFlow), MFF-RLS, MV, NL, ODbL, OFO, OPSD, PE, PV, RLS, SI, SIL, TOST, VI, VM. The final list is generated from the text by script at drafting.
- **Graphical abstract** (optional in Energies; it must not repeat a body figure): plan a schematic of "estimators → certified projection → OFO" plus a three-cell outcome strip. Make it last.

---

## 6. Abstract templates (≤ about 200 words; placeholders only)

Rules:
- FR2-5: the first two sentences define recurring operating regimes and declare the real/synthetic split and that the study is SIL quasi-static.
- FR2-3: certificate scope.
- FR1-9: every improvement sentence carries a number and a comparator.
- §6.2 forbidden terms: scanned by script, 0 hits.
- Acronyms are defined at first use.
- **Word counts** [MEASURED, `a9p3/` script]: null variant **201**, positive variant **200** as written. They reach 204–205 when the longest placeholder fillers are inserted. If the final text exceeds about 200 words, the compute sentence moves to Results first.

### 6.1 Null variant (KR-3 null; the predicted outcome)

> Recurring operating regimes—repeated load/photovoltaic (PV) conditions and switchable topologies—change the voltage sensitivities that online feedback optimization (OFO) Volt/VAR control relies on. We study them in quasi-static software-in-the-loop simulation with measured exogenous load and PV profiles (SimBench, Open Power System Data) and synthetic, declared plant regimes and event schedules. In a pre-registered benchmark ({PREREG_ID}), {N_M} sensitivity estimators (recursive least squares, library and multiple-model identifiers, Gaussian-process and meta-learned memories, and a keyed-memory design point) feed one projected OFO controller whose stability is certified over the declared regime set; voltage-limit violations are measured, not guaranteed. Estimators share a matched budget of state, updates and tuning trials ({N_S} seeds, {N_D} schedule draws, two PV-rich feeders with peak PV {R_PV1}× and {R_PV2}× peak load). Value-of-memory ceilings were {CEIL_MEAN}% (p90 {CEIL_P90}%) of the no-control cost, against a {DELTA_K2}% threshold. No estimator differed from the best non-oracle baseline ({BASELINE}) by more than ±{TOST_MARGIN}% in excess cost over the oracle-regime bank in {N_TIE}/{N_CELL} cells (Holm-corrected equivalence tests). Violation-minutes per event were {VM_CERT} with projection versus {VM_UNPROJ} without; {N_BREACH} certificate breaches occurred in {N_RUNS} runs. Per-step compute was {T_MIN}–{T_MAX} µs. Memory cannot pay where regime distance stays below estimator error or a pre-modelled library already identifies the regime.

### 6.2 Positive variant (KR-3 passes in a pre-registered cell)

The first four sentences and the ceiling sentence are identical to §6.1. The rest reads:

> In cell {CELL}, the {METHOD} reduced excess post-event cost over the oracle-regime bank by {X}% (95% CI {L}–{U}%) and violation-minutes by {VM_RED} per event versus the best non-oracle baseline ({BASELINE}); {N_TIE}/{N_CELL} other cells were ties or losses. {N_BREACH} certificate breaches occurred in {N_RUNS} runs. Per-step compute was {T_MIN}–{T_MAX} µs. Memory pays only where regime distance exceeds estimator error and no pre-modelled library identifies the regime.

### 6.3 Conditional edits

| Condition | Edit |
|---|---|
| Mixed (some cells "lose", none "win") | Null variant; replace "No estimator differed … by more than" with "{N_LOSE} cells favoured {BASELINE} by {Y}% (CI); {N_TIE} were equivalent". |
| The Fig. 8 unprojected arms are not run | Drop "with projection versus {VM_UNPROJ} without". Report VM per event against the nominal X₀ OFO instead. |
| G1 passes for (iii) and FR picks FR-A-R (FR2-6) | Add: "The study does not perform reconfiguration; the certificate covers only declared post-fault topologies." Move the compute sentence to Results to stay at about 200 words. |
| The final sentence's mechanism is not what A5's ceilings and Fig. 3 show | Rewrite the sentence from the observed explanation. Never keep the template wording against the data. |
| The pre-registration DOI is not obtained | {PREREG_ID} = "SHA-256 in the archived repository". The IFA prefers a registration code. |

---

## 7. Notation freeze (FR1-11) and symbols table

### 7.1 Applied from A9 TV2–TV14 and the Phase 0 glossary
- Δ_K2: K2 threshold.
- a_d: dither amplitude (fraction of Q_max).
- w(t): exogenous disturbance.
- N_b: bank size.
- s_v: variation scale.
- One reference norm: spectral, relative to ‖X₀‖₂ of the AC nominal.
- "Regime label observable/unobservable (to whom, with source)".
- τ_ℓ (update period), C_ℓ (chunk length), η_ℓ (step size), β_ℓ (retention factor). Never "frequency" or "learning rate" for these.
- "Learning level ℓ", never bare "level".
- "In the estimator", not "estimator layer" (TV10). The A3 GEM table's "estimator-layer probe" becomes "estimator probe".
- OFO, never FO.
- Volt/VAR.
- SIL, never HIL.
- "Stability-certified", never "safe".
- "PV-rich".
- Errata ERR-nn.
- Review IDs namespaced (A5-C2, …).

### 7.2 New collisions found in Phase 3 material [ANALYSIS]

| # | Issue | Where | Fix (proposal) | Severity |
|---|---|---|---|---|
| N-1 | **"X₀" names two objects.** PHASE3_BRIEF: "LinDistFlow only as the nominal model X₀ source". FR X2 and A7: X₀ = **AC** sensitivity at the base topology, annual-mean snapshot (‖X₀‖₂ = 0.1064 / 0.0179). If the "Nominal X₀ OFO" baseline uses LinDistFlow, the controller's model and the norm reference differ. | brief vs FR X2 vs A7 §3.2 | X₀ := AC nominal (norm reference and the nominal used for projection centring); X_LDF := LinDistFlow model, if any arm uses it. **A6 and FR must state which one the nominal baseline uses.** | **Major** |
| N-2 | "T1–T5" names A5's tie-switch topologies **and** the planned tables | A5 Gate 1, A7 §3.3; A9 Gate 1 §2 | Topologies → **TP1–TP5**; tables → "Tab. n" | Minor |
| N-3 | ρ (A5's 10-MVA per-unit) vs ρ̄ = ρ/‖X₀‖₂² (A7); "ρ = 0.06" (FR X1) vs "ρ̄ = 0.058 (ρ ≈ 0.066)" (A7) | FR X1, A7 §3.2 | Report only **ρ̄** in the manuscript; give the conversion once in App. B | Major (numbers otherwise look inconsistent) |
| N-4 | "k" for droop gain (FR §2.3b, "−1/k") collides with the glossary ban on k | FR, A7 | **k_q** (droop slope, MVAr per p.u.) | Minor |
| N-5 | "Violation-minutes" has no symbol; "V_min" would collide with the minimum voltage | all | Abbreviations **VM** (min per event) and **VI** (violation integral, p.u.·min). Text symbols, not italic variables. | Minor |
| N-6 | "Post-event transient cost" has no symbol; "estimator-layer" in A3 (TV10) | FR1-9, A3 §3.3 | **J_post** (excess cost over the oracle in W after an event); "estimator probe" | Minor |

### 7.3 Symbols table (Appendix A; frozen with the pre-registration)

| Symbol | Meaning | Unit |
|---|---|---|
| t, Δt_c | base tick; control interval (60 s) | –, s |
| V, Q, P | voltage magnitude; reactive, active power at the DER buses | p.u., MVAr, MW |
| Q_max | inverter reactive capability (0.44 S) | MVAr |
| q_t | reactive set-point vector | MVAr |
| N_DER | number of DER buses (6) | – |
| X_t | true sensitivity ∂\|V\|/∂Q at the DER buses (AC) | p.u./MVAr |
| X₀ | AC nominal sensitivity (base topology, annual-mean snapshot); norm reference (N-1) | p.u./MVAr |
| X_LDF | LinDistFlow sensitivity (only if used; N-1) | p.u./MVAr |
| X̂_t | estimate at tick t | p.u./MVAr |
| X_j | AC-truth sensitivity of regime j | p.u./MVAr |
| ‖·‖₂ | spectral norm; every distance and error is ‖·‖₂/‖X₀‖₂ | – |
| 𝓗 | certified set: convex hull of the declared regimes' X_j (A1 symbol) | – |
| ρ, ρ̄ | regularisation/certificate parameter; ρ̄ = ρ/‖X₀‖₂² (N-3) | –, – |
| ρ̄_need | smallest ρ̄ passing the vertex-pair test | – |
| r̄* | tight single-ball radius √(ρ̄ + σ̄_min(X₀)²/2) | – |
| d_k, e_k, c* | distance to the reference; directional residual; scale factor | –, –, – |
| e_pool | pooled multi-visit IV error at the declared budget | – |
| σ_n | voltage measurement noise standard deviation | p.u. |
| a_d | dither amplitude (fraction of Q_max) | – |
| w(t) | exogenous disturbance (load/PV) | MW |
| k_q | droop slope (N-4) | MVAr/p.u. |
| N_b | regime-bank size | – |
| s_v | variation scale | – |
| ℓ, K | learning level index; number of learning levels | – |
| τ_ℓ, C_ℓ, η_ℓ, β_ℓ | update period; chunk length; step size; retention factor | s, ticks, –, – |
| θ^ℓ | memory state of learning level ℓ | – |
| κ, ν | key, value (keyed memory M1) | – |
| M0, M1, M2 | multi-forgetting base; keyed slow memory; scheduled-reset meta-prior (named in words in the text) | – |
| W | post-event window (2 h) | h |
| L | label latency (swept) | min |
| J_rev | excess cost over the oracle-regime bank in W after a regime re-entry | % of no-control cost |
| J_mix | excess cost on held-out mixture regimes | % |
| J_ss | steady-state cost, last 50 % of each visit | % |
| J_post | excess cost over the oracle in W after an event (N-6) | % |
| J_exc | excess cost over the oracle-regime bank, whole run (A1 P4) | % of no-control cost |
| T_ε | time to come within 10 % of the oracle closed-loop cost | min |
| VM_W, VI | violation-minutes in W after each event or entry (A1 P1); violation integral (N-5) | min, p.u.·min |
| n_br | certificate breaches / sustained oscillations (A1 P6; KR-5) | count |
| E_{e,j} | estimator probe: error of X̂ at the end of visit e against regime j | – |
| BWT_X, FWT_X | estimator backward/forward transfer (A3 §3.3; secondary) | – |
| Δ_K2 | K2 relative threshold (FR X8: 15 %; **A5 ratification pending**) | % |
| floor | absolute floor (FR X8: ≥ 0.5 % of no-control cost and ≥ 1 VM per event or revisit; **pending A5**) | %, min |
| ±Δ_K2/2 | TOST equivalence margin | % |
| N_s, N_d | seeds (≥ 10, CRN); schedule draws (≥ 3) | – |
| α | family-wise level, Holm (0.05) | – |

**IDs:** cells 33-i … MV-iii; hypotheses H-xx (§2.2); figures and tables Fig. n / Tab. n / Fig. Sn / Tab. Sn; topologies TP1–TP5; gates G1/G2; kill rules KR-n; conditions FR1-n/FR2-n.

---

## 8. Issues identified

1. **N-1 (Major).** The meaning of X₀ is ambiguous (AC nominal vs LinDistFlow), and it affects the nominal baseline and every normalised number. A6 and FR must rule before the freeze.
2. **The selection rule for the best non-oracle baseline is not pre-registered** (§3.3). If it is chosen on test results, K2 is biased and the CIs are too narrow. A1 and A6 must adopt a rule.
3. **Cell 33-iii is pending FR (I-033).** Under KR-1, the manuscript may describe it in Methods and Results only as a "post-fault restoration cell", with no resilience claim and no mention in the abstract.
4. **Fig. 8 needs unprojected learner arms.** FR §7 names "certified vs uncertified learners" as the safety evidence, but FR1-7 does not list unprojected arms. A8 must size them inside the 150 CPU-h budget, or Fig. 8 falls back to the comparison against the nominal X₀ OFO and droop (§6.3).
5. **The pre-registration needs a public code** (IFA wording). A DOI deposit is an outbound action and needs the user's go-ahead.
6. **The MV-rural PV scaling (×2 or ×3) must be frozen** to one main value. Both are currently carried (A7).
7. **N-3.** ρ and ρ̄ are mixed across FR, A5 and A7. The manuscript must use ρ̄ only.

## Open questions
1. **FR:** N-1; the 33-iii cell status (I-033); the main-8 method list (§3.1 item 7).
2. **A1/A6:** adopt §2 (cells, hypotheses) and §3.3 (best-baseline rule) into the pre-registration draft.
3. **A5:** fill Fig. 5, the Δ_K2 and floor values, and the Prop. CERT wording for §2.3 and App. B.
4. **A8:** map the result schema to the fields that Figs. 3–10 need (episode-level: cell, method, arm, seed, draw, event_id, event tag, VM, VI, J_post, J_rev, T_ε, excess cost, breach flag, µs/step, floats; tick-level for the Fig. 7 episode only).
5. **User:** the GenAI disclosure scope (FR1-12b); the go-ahead for a pre-registration DOI.

## What I could not do
- **Use A5's G2 numbers.** The file did not exist when I finished; every G2 slot says "pending A5".
- **Use A6 budgets or A8 schema numbers.** They are written in parallel.
- **Render any figure.** No result data exists yet (no K2 runs before the freeze). The specifications are in §3–§4.
- **Re-measure the Energies length norms.** I used my Gate 1 sample (n = 12, relevance-ranked).
- **Read MDPI's separate ethics/AI-policy page.** Only the IFA text was read.

## Sources consulted
| Source | Status |
|---|---|
| Energies Instructions for Authors, https://www.mdpi.com/journal/energies/instructions, fetched 2026-12-18 (HTTP 200) | **VERIFIED** (publisher page, read; quotes in §1, §5.3) |
| `_inputs/special_issue_page.txt` | Project input, read |
| FR Gate 1/2 decisions; DECISION_LOG D-007–D-011; A7 G1 report; A3 Phase 3 report §3.3–§4; my Gate 1 review; Phase 0 glossary; AI_PROVENANCE_LOG | Project files, read |
| Dataviz palette validator (bundled skill script) | Run on the 8-slot palette, light surface: all hard checks pass, 4 contrast WARNs (§3.1 item 6) |
| Literature | None newly cited. Every reference named is as verified by FR, A3 or A7 (not re-checked by me). |
