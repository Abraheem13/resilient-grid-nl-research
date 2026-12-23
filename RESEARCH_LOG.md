# RESEARCH LOG

## 2026-12-16
- Read the full Special Issue page (www.mdpi.com) and saved it to `_inputs/` (not committed; third-party content).
- Read the full reference paper PDF (35 pages: main text, references, NeurIPS checklist, Appendices A–F).
- Created repository `Abraheem13/resilient-grid-nl-research`, branch `phase-0`.
- Created a dedicated cloud environment with scholarly hosts (arXiv, Crossref, DOI, OpenAlex, Semantic Scholar, publishers). Verified arXiv/Crossref/OpenAlex return HTTP 200; SCImago returns 403.
- Container resources: 4 CPU, 15 GB RAM, no GPU, Python 3.13.
- Phase 0 started; round 1 agents launched (A2, A3, A5, A6, A7, A8, R&D Director).
- R&D Director scan complete: recommends D2 (stability-preserving multi-rate adaptation of grid-forming inertia/damping) as primary, D3 continual-learning protocol as evaluation backbone, D4 theory as feasibility; rejects HOPE-style grid foundation model. These are Phase 1 candidates only, not approved.
- A6 reference-paper analysis complete. Orchestrator spot-check: Table 1 TTT 760M average recomputed = 49.37 (paper reports 47.32), confirming A6's finding; HOPE 760M average recomputed = 52.25 (reported 52.26, rounding).
- A5 equation audit complete: 12 confirmed errors in the reference paper's camera-ready equations (numerical checks in scratchpad). A2 venue search complete (PARTIAL): verifiable JCR-Q1 options are MDPI Smart Cities (SI 4J3T39S3HR, deadline 31 Jul 2027) and AI (SI 7C5OJZLM02); IEEE/Elsevier quartiles need user's JCR access.
- 2026-12-17: A3, A7, A8 stopped by an API usage limit; resumed. Venue decision D-004: IEEE TSG.
- A3 literature map complete: 148 entries / 147 unique works, all verified (119 Crossref, 28 arXiv, 1 OpenAlex). Orchestrator spot-check: 6 entries (4 random + C4-17 + N-01) re-checked on Crossref; all titles match.
- A8 software feasibility complete: torch 2.15 (PyPI, CPU), pandapower, ANDES, PyPSA+HiGHS, gymnasium, SB3, JAX run in the container. sm_120 (RTX 5080) support present in torch wheels from 2.8.0 (Linux).
- A7 experimental feasibility complete. Package caches cleared (disk free 35 GB). Round 2 launched: A1 theme mapping (D4), A4 research opportunities (D6).
- 2026-12-17: Gate 0 wave 1 (A10, A9, A5, A6, A7, A8) stopped by the 5-hour API usage limit before writing reviews; resumed at 17:50 UTC after reset.
- 2026-12-18: Gate 0 PASS (Final Researcher). Phase 0 complete. Phase 1 awaits user inputs U1–U7 for direction selection.
- 2026-12-18: Phase 1 started on branch phase-1 (waiver D-006). Wave 1 launched: A4 hypotheses/novelty, A7 recurrence data, A8 GFM case + IEEE-39 diagnosis, A5 identifiability/stability.
- 2026-12-18: Phase 1 wave 1 complete (A4, A5, A7, A8). A1 assembling Gate 1 packet.

## 2026-12-18 — Gate 1 (research direction)
- Wave 1 reviews (A10, R&D, A5, A4, A7) and wave 2 (A2, A3, A6, A8, A9): all APPROVE WITH CONDITIONS; most "kill-test programme only". A5 and A4 were interrupted by the 5-hour usage limit and resumed after reset.
- User instruction mid-review: target venue back to the Energies SI (D-007); user accepts Scopus Q1 (D-008). Wave-2 reviewers re-focused on SI scope via messages.
- Key evidence: realistic load/PV regimes move dV/dQ 1.0–3.8% (< estimator error 8–31%); topology regimes large but operator-known / pre-modellable; Xu TPWRS 2020 library identifier is the classical analogue of the keyed memory; A7 disturbance-memory redirect recovers ≤ 1.7% of achievable gain.
- Orchestrator checks: Crossref matches for Amuda TPWRS 2026, Gude CCTA 2025, Yeh TSG 2024, Ma TSG 2021, Energies precedent 10.3390/en19235922, 4 A3 addendum rows incl. Xu TPWRS 2020; Xu 2020 author list (Sauer) confirmed and fixed in the addendum.
- AI_PROVENANCE_LOG.md started (MDPI GenAI disclosure).
- Final Researcher: Gate 1 PASS WITH CONDITIONS, direction C-O2R (D-009). Phase 2 may start (outcome-neutral title shortlist).


## 2026-12-18 — Phase 2 (title discovery)
- A1: 12 title candidates (7 base, 5 G1-conditional), AGENT_REPORTS/phase2/A1_title_candidates.md. Top: T1 base, T1-R G1 variant, T3 alternative. No near-duplicate among 340 literature titles (max word overlap 0.29); Energies Volt/VAR titles 9–18 words (median 13.5).
- Orchestrator check of A1-flagged possible competitor 10.1109/eecsi71504.2026.11801480 (Crossref title/venue; OpenAlex abstract read): "Adaptive Volt-VAR Control Using Real-Time Grid Sensitivity Estimation for Grid-Connected PV Inverters", EECSI 2026 — single-PCC incremental ΔV/ΔQ adaptive Volt-VAR in PSCAD vs fixed droop; no certificate, no recurring regimes, no benchmark. Related work / possible baseline family, not a title or contribution conflict. A3 to add to bibliography.
- Gate 2 reviews A4, A10, A9, A2 (all APPROVE WITH CHANGES). Final Researcher: Gate 2 PASS WITH CONDITIONS (D-010); shortlist FR-A / FR-A-R / FR-B / FR-C; PV-Rich chosen after independent SimBench re-run.

## 2026-12-18 — Phase 3 wave 1
- Usage limit stopped A7, A5, A3; resumed after reset. User confirmed working title FR-A (D-011).
- A3: master bibliography 342 rows (341 verified, 1 partial) after merging 340 rows (5 duplicates) + 7 new; all 273 DOIs re-checked via Crossref, 60 arXiv ids via arXiv. GEM read in full; ACC/BWT/FWT mapped to J_rev/J_mix/T_ε/post-event cost. 14 Energies/MDPI works proposed. Picallo 2022 does state a convergence certificate (erratum L8). Forssell–Ljung 1999 abstract unreadable (ScienceDirect refused). Orchestrator check: 3 random master rows match Crossref titles; report scanned for injected instructions (none).
- A7 G1 regime gate: family (iii) marginal PASS on case33bw only, FAIL on MV-rural; family (ii) PASS case33bw / FAIL MV-rural; family (i) FAIL both (predicted). No label-latency source → A7 recommends KR-1 triggered (I-033). Scripts/logs preserved in AGENT_REPORTS/phase3/pilot_code/a7p3/ (pickles not kept; regenerate with scripts).

## 2026-12-22 — Phase 3 wave 3
- Weekly usage limit stopped A5, A1, A3 on 2026-12-19; resumed 2026-12-22. WSL2 approved (D-014).
- A3 (R6): Picallo 2022 (arXiv 2110.00954v5) and Ortmann 2020 (arXiv 1910.03384v5) read in full; publisher versions refused (HTTP 403). Picallo's analysis assumes contraction with the true sensitivity and treats estimate error as an additive term; Ortmann gives no theorem. Positioning texts drafted with [SLOT-A5]. Orchestrator check: Crossref records of the three DOIs match title/venue/year; the content readings were not re-derived.
- A1: pre-registration v2 written; all FR R1–R7 edits applied; only A5 slots 1–5 open. Orchestrator check: win/tie margins, Holm families, arm sets and 124.9 CPU-h match the FR rulings. New I-039 (K0 hull wording).
- A7 G-screen: 1 of 9 cells K0-active (urban-ii, ring 288); comm-ii 0.994. Orchestrator check against raw gate logs: comm-ii 0/7 under rule (a), 1/7 under rule (b) at the decision point; solver agreement ≤ 3.2e-12 p.u.; script timestamps place the fallback edit (10:18) before the gate run (10:25). FR asked to rule on Q-1..Q-4 and B-1 before the affected values exist.
- D-015 adopted. A5 §7–§8: case33bw certificate repaired on a sampled envelope; MV-rural ×2 G2 ceilings (i) 0, (ii) ≈0, (iii) 0.29% (below the 0.5% floor; VM ceiling 0). Orchestrator's first recomputation of the vertex-pair test disagreed (−0.0992) because it normalised already-normalised matrices; corrected, it matches A5 exactly. Correction: B-1 was described as decided before A5's numbers existed; FR had in fact seen interim values.
- A1: pre-registration v2.1 applies D-015 (T5 exploratory, F1 empty unless urban-ii admitted, 0 of 15 cells eligible so far, B-1 blinding disclosure). Orchestrator checked these edits in the text. I-041 opened (budget if urban-ii is admitted).
- D-016 adopted (urban-ii budget rule, made before any urban-ii G2 value). A1 to apply it together with A5's remaining values.
- **urban-ii NOT admitted** (A5 §9, frozen rule): ring-288 mean ceiling −0.002% J_nc [−0.225, 0.173] against the 0.5% floor; the no-learning hull centre already captures the topology effect (B0 is 1.5% worse than the oracle). comm-ii (non-admitting row): 0.12% [−0.06, 0.48]. Orchestrator matched both urban figures to the raw output an3_urban.txt. Eligible cells: 0 of 15 so far; F1 empty unless the 33-ii family re-run changes it.
- A8 run plan v2: urban timing done; blocker I-042 (projection cost). Orchestrator prototype removes the cause on synthetic points; sent to A8 for closed-loop confirmation.
- D-017: frozen controller and vertex sets; 0 of 15 cells eligible; F1 empty. Orchestrator matched the 33-ii family, T5, T1–T4 and 33-iii ceilings to an3_33_rb0.25_ab0.15.txt. I-042 resolved. A8 found four defects in the orchestrator's prototype (units, 0/0 weights, silent iteration cap, checkpointing); all fixed in wolfe2.py.
- A5 complete (§7–§13). MV-rural ×2 K2-condition re-run: (ii) 0.027%, (iii) 0.389% [0.236, 0.567]; orchestrator matched both to an3_mvr_x2.txt. Verdict unchanged (G1 inactive, mean < floor), but I-043 opened: the (iii) null rests on identifiability, not on proven negligible value.
- A1 v2.2: all slots filled, null reasons coded per cell. D-017a corrects the orchestrator's statement on ρ. Gate 3 reviews opened (A5, A6, A7, A10; A8 after its timing).
- 5-hour usage limit stopped A5, A6, A7, A8, A10 at about 11:43 UTC; resumed 18:10 UTC. No Gate 3 file had been written. I-045 opened from A8's unfinished budget output.
- Gate 3, A7: APPROVE WITH CONDITIONS (C1–C3 block the freeze). Orchestrator recomputed C3 from A5's result file.
- Gate 3, A10: APPROVE WITH CONDITIONS (C-1..C-5 block the freeze). 8 headline numbers reproduced by A10. Orchestrator reproduced the C-1 ratio-of-sums value (0.077) and the C-2 t-interval ([−0.209, 0.584]).
- Gate 3, A6: APPROVE WITH CONDITIONS (C1–C4 block the freeze). All arms implementable. I-050 opened (tuning rule leans towards the null).
- Gate 3, A5: APPROVE WITH CONDITIONS (C1, C2, C6). A5 confirmed A3's reading of Picallo 2022 from the source. C1 (clipping) sent to FR before any re-run.
- Gate 3, A8: APPROVE WITH CONDITIONS (C1–C5). All five reviews in: 5 × approve with conditions. FR Gate 3 decision requested before any D-018 re-run value exists.
- **Gate 3 PASS WITH CONDITIONS** (D-019). Phase 4 opened on branch phase-4; no learning arm may be tuned or produce outcomes before the freeze.
- Pre-registration v2.3 written (all accepted Gate 3 edits; 20 re-run slots open). Orchestrator check: rulings and ban list present; A1's note that (0.25, 0.10) is not in A5's grid is resolved, since it is in twoset_grid.log (contraction 0.98852). A6 started on the estimators; A5's D-018 re-run still computing, no value seen.
- I-053 closed: simulated year is 366 days (A7 addendum); wording corrected in v2.3, no result affected.
- Phase 4 wave 1 done: core package (A8) and estimators (A6). Orchestrator review: full fast suite 133 passed; N3 code checked line by line against A6 §5.2–§5.4; own tests: one-slot N1 = N0 and N3 = N2 exactly, causality for 11 arms. Found I-054…I-058, incl. B10 silently constant without offline initialisation.
- D-018 re-run, case33bw (A5): 33-ii 0.187 [0.028, 0.473], T5 0.524, 33-iii 0.064, f31 c35 0.077 (lib_ML) / 0.049 (IMM), 0 clip minutes. Recomputed by the orchestrator from the raw file: equal. No eligibility change on this feeder; MV-rural, urban, commercial pending.
- D-020: FR ruled on 11 open specification points before any learning arm ran on feeder data. New risk I-059: offline initialisation is unbudgeted; A6 times it on synthetic data.
- D-018 re-run complete for every cell at the frozen controller (0.25, 0.15): 33-ii 0.187; 33-iii 0.064; MV-rural (ii) 0.025, (iii) 0.365 [0.228, 0.536] (was 0.389); urban −0.002; comm 0.117; 33-i proxy −0.006; 0 clip minutes everywhere. **No eligibility change: F1 stays empty.** MV-rural (iii), (ii) and comm recomputed by the orchestrator from the raw files. The ρ̄ = 0.15 sensitivity run is still computing. PV clip never binds on the MV feeders. wolfe3 ratified (D-021).
- In the old 33-i proxy the dither clipped at least one inverter in 46 % of arm-minutes, which confirms that I-051 mattered; with the D-018 box there is none.
- 2026-12-23: agents A5, A6, A8 stopped at the 5-hour usage limit on 12-22 (≈ 19:35 UTC) and resumed 08:50 UTC; no file lost. ρ̄ = 0.15 sensitivity complete: 33-ii 0.281 [0.006, 0.800] (I-060), T5 0.765, 33-iii 0.031.
- D-022: tuning schedules approved with changes; the single-day offline recording was rejected as a handicap for every offline-initialised arm and a leak into tuning.
- A5 §14 complete: 0 of 15 cells eligible, F1 empty, no FR trigger. Protocol code delivered (39 tests pass). Orchestrator review found that the outcome rules mislabel results on synthetic data (I-062) and three code mismatches (I-063); the runner lacks all-bus violations (I-064, A5).
- A6 applied D-022 (36 recorded days cycled over the 200 offline days, pooled Γ̂₀, signature over all days). Orchestrator: diff read, 108 passed, 1 skipped (waits for A8's REC cell).
- A1 v2.4 and prereg drafts received. Orchestrator: constants and hashes match the code; headline values recomputed. The orchestrator's first 33-ii check gave 0.349 because it pooled T5's five seeds; the one-seed-per-configuration unit gives 0.187, as reported. Corrections requested (I-065).
- A1 v2.5 received. Orchestrator recomputed all six 33-ii weightings from the raw files; means, intervals and arms agree. Correction: the orchestrator's 0.136 for equal weights was wrong (best arm chosen per configuration); the value is 0.181. The timing of the weighting rule cannot be shown and is disclosed (I-066).
- A5 protocol report (P-1 to P-14) and A8 wave 2 received. Orchestrator: two outcome-code defects confirmed (I-068); A8's 6 % scale bug traced to package timing and hashes only (I-067). Wave 3 dispatched: FR, A5, A6.
- A8 wave 2 reviewed: 233 package tests and 47 protocol tests pass on the orchestrator's run. Orchestrator edits: GitHub Actions made manual-only; WSL2 guide corrected (file transfer by download, memory limit, administrator's permission for a self-hosted runner).
- Slow MV-rural AC validation passes (1 test, 59 s). A6 answered six readings; one exposed an unequal start between classical and learning arms (I-070), confirmed in the runner code. No run is affected: no arm has been evaluated.
- D-023: FR ruled on the outcome rules, P-1 to P-14 and RL-2/6/10/11. Orchestrator checked the ruling against the stored values; three gaps and one framing issue (I-071) returned to FR.
- FR addendum §8 received and checked; one stale interval (MV-mix (ii)) corrected in the A1 prompt. Commit history shows the 0.5 % floor was fixed about five hours before the first G2 values (I-072).
- A8 follow-ups reviewed: equal start enforced (I-070), applied-q rule, energised buses, centroid hash. All 265 fast package tests pass. Portability check: with AVX-512 disabled in NumPy, all 11 golden hashes and the centroid hash are unchanged. A1 v2.6 reviewed; timing paragraph matches the commit history. New budget gap I-073.
- D-024: FR §9 received. Orchestrator: abstract counted (199 words); exempt list corrected to include B2 and B3; A8's escalation code must follow the 'next is still considered' rule.
- I-073 measured by A8: C ≈ 180 / 188 CPU-h against the cap of 150. The orchestrator recomputed the library line (34.7 against 34.8) and withdrew its +5.6 estimate. The learning arms may add up to about 19 more. Cap and ladder sent to FR.
- D-025: compute cap raised once to 250 CPU-h and 72 h, before any learner run and before the learning-arm timing. A1 v2.7 and A8 checkpoint script requested.
- 2026-12-23 09:52 to 13:40 UTC: A1, A5 and A8 stopped by the usage limit; container restarted; no file lost. Work in progress read by the orchestrator (62 protocol tests pass) and saved as a WIP commit. Agents resumed. New issue I-075.
- A5 finished the D-023 to D-025 rules (63 protocol tests pass on the orchestrator's run). A1 v2.7 checked against the rulings. RL-16/I-074 closed. I-076 opened after an independent coverage simulation. The project owner asked for the strongest possible comparison on all metrics; sent to FR as a question of what can be declared before the freeze, with no result promised or selected. Pre-freeze reviews by A10 and A7 started.
- D-026: 33-i needs both block lengths; complete comparison table with a fixed marking rule; the controller-against-droop result may lead, but only against a stronger, properly tuned droop. Work sent to A3, A5 and A6.
- A8 finished D-025 and I-075. The orchestrator compared matrix.py with 8016564: the three functions lost in the WIP commit e587d51 are restored unchanged; 50 tests rerun, all pass. WSL2 guide corrected: the worker count must use the 20 GB given to WSL2, not the 32 GB of the PC (at most 8 workers by memory instead of 14).
- **A10: NOT freeze-ready.** Three blocking findings (I-078 to I-080), all confirmed by the orchestrator; fixes started. A3: droop ranges must widen (δ_s to 0.18, δ_c to ±0.05); the standard itself was not accessible.
- Correction: the overall progress figure given so far (about 74 %) had no written basis and was too high. A10's estimate: about 75 % of the way to the freeze and about 45 % of the whole project. From now on both figures are reported separately.
- A7, independently of A10: NOT freeze-ready (I-079 extended, I-082, I-083). Both blocking findings confirmed by the orchestrator. Seed streams, schedules, windows, masks and power arithmetic check out.
- D-027 answers both reviews. Roster sizes checked by the orchestrator (12, 4, 14, 35); one gap returned to FR (F4 endpoint in MV-mix). A1 v2.8, A5 and A8 to apply; then A10 and A7 recheck.
- D-027 addendum: F4 has 20 tests (all three MV-mix endpoints). The per-day VM levels quoted for the margin (102 without control, about 50 for B0 on the rural feeder) were traced to A5's G2 v1 values; they predate the final controller settings and are used only to explain the margin.
- Plan v2.8 (D-026, D-027). The orchestrator counted the rosters in thresholds.yaml (12, 4, 20, 35, 5; no duplicates; procedures and comparator sets as ruled) and recomputed the df-2 power factor (4.806). Open for FR: abstract (B-24), droop ranges beyond the standard (B-25).
- Stronger droop (A6) checked by the orchestrator on the real vertex sets, stability only: the new screen accepts 56 of 64 candidates on case33bw (60 are stable) and 64 of 64 on MV-rural, and none that is unstable. Curve-centre range on MV-rural found to break the standard; returned (I-084).
