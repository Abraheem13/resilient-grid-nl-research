# A3 — Gate 0 review (Literature Review and Citation Specialist)

Date: 2026-12-17.
Companion errata file: `gate0/A3_literature_addendum.csv` (same columns as `A3_literature_map.csv`).
Labels: [F] = fact with source, [A] = my analysis.

## 1. Scope reviewed

**Reports read for criticisms of A3 and for the references they cite:**
- A1 §2 (items 8, 9, 10, 21), §3 (F8, F9) and §4 (I, J, K);
- A4 §0, §4, §10 (N4-01–N4-33) and A4-1;
- A10 §3 (V1–V16), the A3 rows of §3, §4 and A10-4;
- RD §12 (R1–R81);
- A2 (both files);
- A9 F13, F14, T8 and the bibliography rows;
- ISSUE_TRACKER I-006, I-010, I-016.

**Primary sources I re-checked myself:**
- **Identifiers:** I extracted every DOI and arXiv ID from the A1, A2, A4, A10 and RD reports with a script, and re-verified each one that is not already in the A3 map against Crossref `/works/<DOI>` or the arXiv API `id_list`. Two exceptions used other sources: Zenodo (DataCite) and MARL2GRID were checked via OpenAlex, and the Diggikar review via a Crossref bibliographic query.
- **Abstracts:** I read the OpenAlex abstracts of C4-17, N4-03, PBPO (TSTE 2025) and the ECM-X 2026 multi-microgrid paper myself.

## 2. Responses to criticisms of A3

| # | Criticism (source) | Decision | Evidence / corrected statement |
|---|---|---|---|
| 1 | G2 "CL for fast frequency control missing" is contradicted by two verified papers (A1 §2 #9, A10, I-010) | **ACCEPT** | [F] My reading of both abstracts: G0-001 (PBPO, IEEE TSTE 2025) uses orthogonal weight modification so multi-area AGC policies avoid catastrophic forgetting; G0-002 (ECM-X 2026) uses freeze-then-fine-tune domain transfer for multi-microgrid LFC "without catastrophic forgetting", with real-time-simulator validation. G2 as written was false. Corrected text in §2.1. |
| 2 | Six close works missed, N4-01–N4-06 (A4-1, I-006) | **ACCEPT** | All six re-verified on Crossref: N4-01 = G0-006, N4-02 = G0-007, N4-03 = G0-005, N4-04 = G0-008, N4-05 = G0-009, N4-06 = G0-010. They were missed because none of my queries combined "monotonic", "passivity", "time-varying inertia" or "provable stability" with frequency/GFM terms, and I ran no author-graph search around C4-17. [A] This confirms A10 §4.1: my absence-based gaps were fragile. |
| 3 | G6 "weakened by C4-17" understates the overlap (A1 K, A10) | **ACCEPT** | [F] The C4-17 abstract describes online neural schedulers that adapt controller parameters, preserve stability certificates across multiple time scales, and use gain-ratio Lyapunov constraints. N4-03 adds a tri-branch "nominal / slow adaptation / fast safety" neural GFM controller with a Lyapunov guarantee. Corrected G6 in §2.1. |
| 4 | Map is fragmented and disjoint from RD and A4 lists (A10-4, A1 #10, A9 F13) | **ACCEPT** | The addendum merges every verified work cited by A1, A2, A4, A10 and RD that was missing from the map: **133 work rows (G0-001–G0-133; 130 unique works)** plus one erratum row. All 134 rows are VERIFIED by me. Duplicate pairs are kept and flagged: G0-017/G0-033, G0-037/G0-065, G0-038/G0-067. RD's two UNVERIFIED entries are now resolved: Tan et al. is A3 C4-09, and Diggikar et al. 2025 is G0-133 (Crossref, DOI 10.1186/s42162-025-00496-7). A4's "not verified" Lyapunov safe-RL item (arXiv 1805.07708) is verified as G0-032, and N4-25 MARL2GRID is verified via OpenAlex as G0-132. |
| 5 | NL is cited as an arXiv preprint, not via its NeurIPS DOI (A10 V16) | **ACCEPT** | Erratum row `E-C1-01`: Crossref `10.52202/085713-1565`, *Advances in Neural Information Processing Systems 38*, 2025. Other ML venue attributions labelled "per OpenAlex" stay provisional. proceedings.iclr.cc and api2.openreview.net are blocked by the proxy. |
| 6 | G1 is an architecture absence, not a scientific gap (A1 I) | **ACCEPT** | G1 is reclassified as a **positioning fact**, not a gap (§2.1). |
| 7 | CSV lacks volume/issue/pages, and the ID schemes collide (N- vs N4-) (A9 T8, F13) | **PARTLY ACCEPT** | The cached Crossref JSON holds volume, issue and pages, so they can be exported into a master `refs.bib` in Phase 1; that was not done here. The addendum uses fresh IDs `G0-nnn` and keeps the original aliases (N4-xx, Rxx, A1-NEW) in `relevance_note`. |
| 8 | N-03 unresolved; no IEEE Xplore search (A1 #21, A10, I-016) | **ACCEPT; still OPEN** | One call to Xplore's internal search endpoint was **refused by this session's permission system**. There is no Xplore API key. The N-03 full text is paywalled. Both stay preconditions for any novelty sentence. |

### 2.1 Corrected gap statements (supersede A3 §9; the original report is unchanged)

| Gap | Corrected statement | Changed because of |
|---|---|---|
| G1 | *Positioning fact, not a gap:* no NL/HOPE/CMS/Titans-style memory has been reported inside closed-loop grid control in OpenAlex, arXiv or partial Semantic Scholar coverage (Xplore not searched). Test-time memory is already used for forecasting (N-01) and surrogates (C5-07). | A1 I |
| G2 | Forgetting-aware or forgetting-avoiding learning **exists** for LFC/AGC: OWM during training (G0-001) and frozen-feature transfer (G0-002). CL also exists for transient-stability assessment (TSA), power-flow GNNs (G0-024) and fault classification (G0-035). **Not found:** deployment-time continual adaptation of a grid controller across *recurring* regime sequences, evaluated with retention/revision metrics and safety-during-adaptation. | G0-001, G0-002, G0-024, G0-035 |
| G3 | Most DRL/MARL grid controllers are trained offline and then frozen. Online-learning controllers do exist: T-02, C7-13, G0-010 (TSG 2026, online FNN-VSG with HIL), G0-020, G0-023, G0-034. G0-019 (TSG 2026) argues that online RL exploration is impractical on real feeders. | A4 |
| G4 | Safety *during adaptation* exists for certified gain scheduling (C4-17), passivity-restoring slow/fast adaptation (G0-005), certified-controller switching (G0-009) and adaptive safe-certified DRL (G0-052, G0-053). **Open:** guarantees while *learned memory parameters* are updated online at several separated rates. | C4-17, A4, RD |
| G5 | Unchanged: plasticity loss (C2-07) in long-running grid controllers was not found. | — |
| G6 | **Largely closed** for certified, learned, multi-time-scale adaptation of GFM gains and inertia (C4-17, G0-005–G0-008). Learned fault ride-through for GFM also exists (G0-049, MARL). **Still open, at abstract level:** retention across recurring regimes, EMT-fidelity current-limiting behaviour of adaptive learned GFM, and multi-rate *learning* (as opposed to scheduling). | A1 K, A4, RD R49 |
| G7 | Multi-rate adaptation inside one control layer with certificates exists: C4-17, G0-005, and the nested multi-time-scale Lyapunov theory in G0-011–G0-013. **Not found:** learning-update periods chosen relative to plant modal time constants, with admissible (period, step size) pairs, spanning primary and secondary layers. | A4 |
| G8 | Test-time adaptation (TTA) for grid *controllers* is rare but not absent in adjacent forms: meta-RL fast adaptation for emergency control (G0-081) and sim-to-real discrepancy adaptation (G0-090). TTT in power remains limited to surrogates and forecasting (C5-07, N-02). | RD |
| G9 | Unchanged. | — |
| G10 | Partly covered: shift across time scales (G0-017), a CL protocol for fault classification (G0-035), a MARL grid benchmark (G0-132) and a robotics CL benchmark (G0-079). **Still not found:** a continual-control protocol for grids with regime revisits and forgetting metrics. | A4, RD |
| G11 | **Strengthened.** Independent critiques: G0-063 (Titans re-implementation), G0-064 (limited fast-weight use), C1-20. Multi-forgetting-factor RLS (G0-028) must be a mandatory baseline (I-013). | RD, A4 |
| G12 | **Withdrawn as a gap.** HIL/real-time evidence is an *evidence bar* in TSG (A7: about 18% of a sampled set of GFM/inertia papers; G0-010 HIL; G0-002 real-time simulation). It is not missing literature. | A7, A4 |

## 3. Independent assessment of other reports (citations and literature)

1. **A1, A4 and RD citations re-verified.**
   - [F] All identifiers they cite resolve to records whose titles match the citing text, wherever that text gives a title. A2 gives DOIs only; for those, the titles in the addendum come from Crossref.
   - [A] The A1 and A4 readings of G0-001 and G0-002 are correct. One precision: G0-001 mitigates forgetting *during training under random disturbances*, and G0-002 is a single source→target transfer. Neither is deployment-time continual learning. A1's narrowed G2 wording is therefore right.
2. **C4-17 overlap is accurately summarised by A1 and A4** (abstract checked by me). I agree I-006 should read "covers the certified multi-time-scale gain-adaptation hinge". What remains is retention, and it is unconfirmed until the full text is read.
3. **RD statuses.** RD marks Tan et al. and Diggikar et al. as UNVERIFIED. Both are now verified (C4-09, G0-133). RD R13's TMA DOI was "V-OA only" there and is now Crossref-verified (G0-038).
4. **A2 venue tables** label their sample DOIs "OpenAlex hit, not Crossref-checked". All 40 are now Crossref-verified (G0-092–G0-131); none failed.
5. **Duplicates across reports** need one master key: N4-13 appears as both the KDD version and the arXiv version, and R11 and R13 each appear as a journal version and an arXiv version. The addendum flags these.

## 4. Missing critical information for Phase 0
- An IEEE Xplore novelty search (I-016) and the full texts of C4-17, N4-03 and N-03. These need the user's library or Xplore access.
- Evidence that grid regimes actually *recur* (A10 §4.3). RD R74 (G0-059, an open frequency database) is a candidate data source. No source quantifies recurrence yet.
- A merged `refs.bib` with volume, issue and pages: A3 CSV + addendum, one key per work.

## 5. Verdict

**PASS WITH ERRATA.**
- The map's entries were all verified, and the addendum closes the coverage split: 130 more unique works are verified, and the NL DOI is corrected.
- However, four of A3's gap signals (G2, G3, G4, G6) were overstated and are corrected above, G1 is reclassified as a positioning fact, and G12 is withdrawn.
- The remaining novelty boundary is narrow: retention and revision across recurring regimes with safety-during-adaptation. It rests on abstract-level reading and has no Xplore search behind it. Phase 1 must treat it as unconfirmed.
