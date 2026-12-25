# AI PROVENANCE LOG

Required for MDPI AI-use disclosure (A2 Gate 1 condition S3; I-003). Every AI-generated artefact used in this project is recorded here: which agent produced it, from what prompt, what output, and what human review/edit followed.

## Disclosure facts
- Tool: Claude Code (Anthropic), run as a cloud session; Claude model family (exact model per session is recorded in the session metadata, not here).
- Use: multi-agent literature search and verification, mathematical checks, pilot simulations, report drafting, code (from Phase 4), manuscript drafting (Phase 6).
- Human oversight: the user (author) directs the work and gives every decision recorded in DECISION_LOG.md as "User". No HOD approval has been given (PENDING HOD APPROVAL).
- Verbatim prompts: prompts for Phase 0 and Phase 1 agents up to 2026-12-18 are held in the Claude Code session transcript (session link in commit trailers), not copied into the repo. From 2026-12-18 on, each new agent prompt is summarised below and its full text kept in `AGENT_REPORTS/_prompts/` when the agent is launched.

## Log
| Date | Agent | Task / prompt summary | Output | Human review / edit |
|---|---|---|---|---|
| 2026-12-16..18 | A1–A10, R&D Director, Final Researcher | Phase 0 analysis and Gate 0 reviews (see AGENT_REPORTS/phase0/) | Reports in AGENT_REPORTS/phase0/ | Orchestrator spot checks (RESEARCH_LOG.md); user decisions D-001..D-006 |
| 2026-12-18 | A5, A7, A4, A8, A1 | Phase 1 pilots and Gate 1 packet | AGENT_REPORTS/phase1/*.md, pilot_code/ | Orchestrator spot checks; user waiver D-006 |
| 2026-12-18 | A10, R&D, A5, A4, A7 (wave 1); A2, A3, A6, A8, A9 (wave 2) | Gate 1 reviews per AGENT_REPORTS/phase1/gate1/GATE1_INSTRUCTIONS.md | AGENT_REPORTS/phase1/gate1/*.md | Orchestrator Crossref checks of new DOIs; user decisions D-007, D-008 |
| 2026-12-18 | Final Researcher | Gate 1 direction decision (full prompt: AGENT_REPORTS/_prompts/2026-12-18_FR_gate1.md) | AGENT_REPORTS/phase1/FR_gate1_decision.md | Orchestrator Crossref check (Xu 2020 author list) |
| 2026-12-18 | A1 | Phase 2 title candidates (full prompt: AGENT_REPORTS/_prompts/2026-12-18_A1_phase2_titles.md) | AGENT_REPORTS/phase2/A1_title_candidates.md | Orchestrator Crossref/OpenAlex check of flagged competitor |
| 2026-12-18 | A2, A4, A9, A10 | Gate 2 title reviews (full prompt: AGENT_REPORTS/_prompts/2026-12-18_gate2_reviews.md) | AGENT_REPORTS/phase2/*_gate2_review.md | Orchestrator recorded verdicts |
| 2026-12-18 | Final Researcher | Gate 2 title decision (full prompt: AGENT_REPORTS/_prompts/2026-12-18_FR_gate2.md) | AGENT_REPORTS/phase2/FR_gate2_decision.md | Orchestrator recorded; user to choose title |
| 2026-12-18 | A7, A5, A3 | Phase 3 wave 1: G1 regime gate; G2 value gate + Prop. CERT reading; bibliography merge (full prompt: AGENT_REPORTS/_prompts/2026-12-18_phase3_wave1.md) | AGENT_REPORTS/phase3/ | Orchestrator recorded |
| 2026-12-18 | A6, A8, A9, A1 | Phase 3 wave 2 in parallel: method spec; software/run plan; figure/table set; pre-registration draft (full prompt: AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md) | AGENT_REPORTS/phase3/ | Orchestrator recorded |
| 2026-12-18 | A10 | Early Gate 3 critical review of the Phase 3 package (full prompt: AGENT_REPORTS/_prompts/2026-12-18_A10_phase3_early_review.md) | AGENT_REPORTS/phase3/A10_phase3_early_review.md | Orchestrator recorded (I-037, I-038) |
| 2026-12-19 | Final Researcher | Phase 3 interim rulings R1–R7 (full prompt: AGENT_REPORTS/_prompts/2026-12-19_FR_phase3_interim_rulings.md) | AGENT_REPORTS/phase3/FR_phase3_interim_rulings.md | Orchestrator recorded (D-013) |
| 2026-12-19 | A1, A3 | Phase 3 wave 3: pre-registration v2; OFO-robustness full readings (full prompt: AGENT_REPORTS/_prompts/2026-12-19_phase3_wave3.md) | AGENT_REPORTS/phase3/ (pending) | Pending |
| 2026-12-22 | A7 | G-screen of three MV feeders (full prompt: AGENT_REPORTS/_prompts/2026-12-22_A7_gscreen.md) | AGENT_REPORTS/phase3/A7_G_screen.md | Orchestrator checked against raw gate logs |
| 2026-12-22 | Final Researcher | Rulings on I-039 (B-1) and I-040 (Q-1..Q-4), blind to A5's pending values (full prompt: AGENT_REPORTS/_prompts/2026-12-22_FR_blind_rulings.md) | AGENT_REPORTS/phase3/FR_blind_rulings_I039_I040.md | Read in full; B-1 not blind (D-015) |
| 2026-12-22 | Final Researcher; A8 | B-6 budget ruling; urban timing and run-plan update (full prompts: AGENT_REPORTS/_prompts/2026-12-22_FR_B6_and_A8_timing.md) | FR_blind_rulings_I039_I040.md addendum; A8_software_architecture_and_runplan.md (pending) | FR part read in full; A8 §7.5 read, cause re-tested independently (I-042) |
| 2026-12-22 | A8 | Projection fix and re-cost (full prompt: AGENT_REPORTS/_prompts/2026-12-22_A8_projection_fix.md) | A8 report §7.6 | Read in full; ratified by A5 §12 |
| 2026-12-22 | A1; A8 | Final slot fill; MV-rural timing (full prompts: AGENT_REPORTS/_prompts/2026-12-22_phase3_close.md) | A1_preregistration_v2.md v2.2; A8 §7.6 (pending) | Pending |
| 2026-12-22 | A5, A6, A7, A10 | Gate 3 independent reviews (full prompt: AGENT_REPORTS/_prompts/2026-12-22_gate3_reviews.md) | gate3/A5, A6, A7, A10_review.md | All read in full; key numbers of A5, A6, A7, A10 re-computed by the orchestrator |
| 2026-12-22 | Final Researcher; A5 | Clipping ruling; G2 re-run (full prompts: _prompts/2026-12-22_FR_clipping.md, _prompts/2026-12-22_A5_rerun_box.md) | gate3/FR_ruling_clipping.md; A5 report §14 (pending) | Ruling read in full; re-run pending |
| 2026-12-22 | A8; Final Researcher | Gate 3 review; Gate 3 decision (full prompt: _prompts/2026-12-22_FR_gate3.md) | gate3/A8_review.md; gate3/FR_gate3_decision.md (pending) | Both read in full |
| 2026-12-22 | A1; A8 | Pre-registration v2.3; Phase 4 core package (full prompts: _prompts/2026-12-22_phase4_wave1.md) | A1_preregistration_v2.md; src/cvvbench; phase4/A8_wave1_report.md (pending) | Pending |
| 2026-12-22 | A6; A7 | Estimators; year-length check (full prompts: _prompts/2026-12-22_phase4_wave1.md) | src/cvvbench/estimators; gate3/A7_addendum_year_length.md (pending) | A1 v2.3 spot-checked by orchestrator; A7 addendum read in full, wording applied by orchestrator; A6 pending |
| 2026-12-22 | A8; A6 | Core package and estimators (code) | src/cvvbench, tests, configs, scripts; phase4/A8_wave1_report.md, A6_wave1_report.md | Tests run by orchestrator; core loop and NL arm read in full; own metamorphic tests added |
| 2026-12-22 | FR; A6; A8 | Specification rulings; tuning schedules; integration (full prompts: _prompts/2026-12-22_phase4_wave2.md) | phase4/ (pending) | Pending |
| 2026-12-23 | A1; A5 | Fill re-run slots and apply D-020 (v2.4); metrics, statistics and outcome codes | A1_preregistration_v2.md; src/cvvbench/protocol (pending) | Pending |
| 2026-12-23 | A5; FR | Protocol code; outcome-rule corrections and ruling (full prompt: _prompts/2026-12-23_outcome_rules.md) | src/cvvbench/protocol; phase4/A5_protocol_report.md, FR_ruling_outcome_rules.md (pending) | Code read in full by orchestrator; synthetic false-label check run |
| 2026-12-23 | A1 | Pre-registration v2.4, then v2.5 corrections (full prompt: _prompts/2026-12-23_A1_v25.md) | phase3/A1_preregistration_v2.md; prereg/ drafts | Constants, hashes and headline values checked by orchestrator |
| 2026-12-23 | FR; A5; A6 | Wave 3: outcome-rule ruling, protocol fixes, spec readings (full prompts: _prompts/2026-12-23_wave3.md) | phase4/FR_ruling_outcome_rules.md; src/cvvbench/protocol; phase4/A6_tuning_schedules.md (pending) | A5 and A8 wave-2 outputs reviewed; defects confirmed by synthetic cases |
| 2026-12-23 | A8 | Equal starting estimate for all F_IV arms (full prompt: _prompts/2026-12-23_A8_equal_start.md) | src/cvvbench/runner (pending) | Defect confirmed by code search |
| 2026-12-23 | FR; A5; A8; A1 | D-023 addendum and application (full prompts: _prompts/2026-12-23_D023_apply.md) | phase4/FR_ruling_outcome_rules.md §8; protocol, runner; pre-registration v2.6 (pending) | Ruling read in full and checked against stored values |
| 2026-12-23 | A1 | Pre-registration v2.6 (full prompt: _prompts/2026-12-23_A1_v26.md) | phase3/A1_preregistration_v2.md; prereg/ drafts (pending) | Timing evidence taken from the commit history |
| 2026-12-23 | A8; FR; A5 | Library-arm timing, last confirmations, violation-count check (full prompts: _prompts/2026-12-23_close_open_points.md) | phase4 reports (pending) | Tests re-run and budget gap estimated by orchestrator |
| 2026-12-23 | FR | Compute cap and ladder at the measured cost (full prompt: _prompts/2026-12-23_FR_budget.md) | phase4/FR_ruling_compute_cap.md (pending) | Library line recomputed by orchestrator |
| 2026-12-23 | A1; A8 | Apply D-024 and D-025 (full prompts: _prompts/2026-12-23_A1_v27_A8_cap.md) | prereg/ drafts v2.7; runner/matrix.py, run_timing.py, WSL2 guide (pending) | Ruling read in full by orchestrator |
| 2026-12-23 | FR; A10; A7 | B-23 and comparison rulings; independent pre-freeze reviews (full prompts: _prompts/2026-12-23_FR_B23_A10_review.md) | phase4/FR_ruling_B23.md; A10_prefreeze_review.md; A7_prefreeze_review.md (pending) | Coverage claim re-simulated by orchestrator |
| 2026-12-23 | A3; A5; A6 | Apply D-026 (full prompts: _prompts/2026-12-23_D026_apply.md) | A3_1547_ranges.md; control/droop.py; protocol/ (pending) | Ruling read in full by orchestrator |
| 2026-12-23 | FR; A8; A5; A6 | Close A10's findings (full prompts: _prompts/2026-12-23_A10_findings_fix.md) | FR_ruling_A10_findings.md; tuning and analysis drivers (pending) | B-2, B-3, F-1, F-2, F-4 reproduced by orchestrator |
| 2026-12-23 | FR; A5; A8 | Close A7's findings (full prompts: _prompts/2026-12-23_A7_findings_fix.md) | same files as for A10's findings (pending) | B-2 re-simulated by orchestrator |
| 2026-12-23 | FR; A1; A5; A8 | Apply D-027 (full prompts: _prompts/2026-12-23_D027_apply.md) | plan v2.8; analysis and tuning drivers (pending) | Ruling read in full; roster sizes recounted by orchestrator |
| 2026-12-23 | FR | Abstract patterns and droop ranges (full prompt: _prompts/2026-12-23_FR_B24_B25.md) | phase4/FR_ruling_B24_B25.md (pending) | - |
| 2026-12-23 | FR; A6; A8 | Droop screen and curve centre (full prompts: _prompts/2026-12-23_droop_screen.md) | FR_ruling_B24_B25.md; control/droop.py; runner/tuning.py (pending) | Screen checked by orchestrator on real vertex sets |
| 2026-12-23 | FR; A8 | Close the gaps in D-028 (full prompts: _prompts/2026-12-23_FR_D028_gaps.md) | FR_ruling_B24_B25.md (amended); runner/tuning.py, scripts/freeze.py (pending) | Gaps found by orchestrator |
| 2026-12-23 | A1; A5; A8 | Apply D-028 (full prompts: _prompts/2026-12-23_A1_v29.md) | plan v2.9; abstract counts; tuning failures (pending) | Abstract recounted by orchestrator |
| 2026-12-24 | A8; A5; A6; FR; A1 | Close the analysis interfaces (full prompts: _prompts/2026-12-24_B0_score_day_table.md) | runner/, protocol/, droop.py, FR ruling, plan (pending) | B0 gap found by orchestrator |
| 2026-12-24 | A5; A8 | Zero variance and empty metrics (full prompt: _prompts/2026-12-24_zero_variance.md) | protocol/, tests (pending) | Reproduced by orchestrator |
| 2026-12-24 | A10; A7 | Recheck before the freeze (full prompt: _prompts/2026-12-24_recheck_A10_A7.md) | phase4/A10_recheck.md, A7_recheck.md (pending) | Independent of each other |
| 2026-12-24 | A6 | Mult-adds per tick (full prompt: _prompts/2026-12-24_A6_mult_adds.md) | estimators/, loader.py (pending) | |
| 2026-12-24 | FR; A5; A8 | Fixes after A10's recheck (full prompts: _prompts/2026-12-24_A10_recheck_fixes.md) | FR_ruling_B24_B25.md §8; protocol/; scripts/analyse.py (pending) | |
| 2026-12-24 | A5; A8 | Gaps in the analysis script (full prompt: _prompts/2026-12-24_analyse_gaps.md) | protocol/, scripts/analyse.py, tests | Diff read and full suite run by orchestrator |
| 2026-12-25 | A8; A5 | Launcher, portable run ids, audit parts (full prompt: _prompts/2026-12-25_launcher_run_ids.md) | scripts/launch.py, runner/, protocol/ | Code read by orchestrator; 493 tests passed at f3864eb |
| 2026-12-25 | A8; A5; FR | Disk use, duplicate keys, descriptive outputs, S-T (full prompt: _prompts/2026-12-25_last_gaps.md) | runner/, protocol/, FR §9.8, §9.9 | One line of §9.9 returned by orchestrator and corrected; 505 tests passed at 90ecc67 |
| 2026-12-25 | A6; FR; A8; A5 | Sustained-oscillation detector and its use (full prompts: _prompts/2026-12-25_oscillation.md, 2026-12-25_oscillation_apply.md) | control/oscillation.py, FR §9.10, runner/, protocol/ (pending) | Computing time measured by orchestrator (79 us per tick); faster version requested and delivered |
| 2026-12-25 | A1 | Plan v2.13 (full prompt: _prompts/2026-12-25_A1_plan_v2_13.md) | prereg/ | Compared with the rulings by orchestrator |
| 2026-12-25 | Orchestrator | Workstation script, timing settings, README | scripts/workstation.sh, configs/timing_hp.json, README.md | Run in fresh clones; WSL2 untested |
