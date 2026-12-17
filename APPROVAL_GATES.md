# APPROVAL GATES

| Gate | Phase | Status | Decision record |
|---|---|---|---|
| Gate 0 | Special Issue & reference paper analysis | PENDING | — |
| Gate 1 | Research direction | NOT STARTED | — |
| Gate 2 | Title | NOT STARTED | — |
| Gate 3 | Methodology | NOT STARTED | — |
| Gate 4 | Implementation | NOT STARTED | — |
| Gate 5 | Experimental results | NOT STARTED | — |
| QA | Independent QA | NOT STARTED | — |
| Final Researcher | Final approval | NOT STARTED | — |
| HOD | Final human approval | PENDING HOD APPROVAL | Never simulated; recorded only from the actual HOD decision |

## Gate 0 reviewer verdicts
| Reviewer | Verdict | Review file | Key points |
|---|---|---|---|
| A6 | PASS WITH ERRATA | AGENT_REPORTS/phase0/gate0/A6_gate0_review.md | Accepts A1's two corrections (CMS C^(ℓ) definition; Newton–Schulz factor). RD stability condition incomplete (eigenvalue α − 2η‖k‖²). Plain CMS cannot "recall" recurring configurations without keyed retrieval. Orchestrator check: one GD step of size 1/8 on ‖OᵀO − I‖² equals the cubic Newton–Schulz step (numerically confirmed). |
| A5 | PASS WITH ERRATA | AGENT_REPORTS/phase0/gate0/A5_gate0_review.md | Correct stability condition for Eq. 71-type update is η‖k‖² ≤ (1+α)/2 (double shrinkage along k); orchestrator numerically confirmed eigenvalue −1.3 at α=0.5, η‖k‖²=0.9. A4's RLS-equivalence claim overstated ("approximately emulated by"); RLS baseline stays mandatory. A4's "stable for any learned weights" needs parameter-independent certificate (check C3-12). A5 accepted three errata to own report. |
| A8 | PASS WITH ERRATA | AGENT_REPORTS/phase0/gate0/A8_gate0_review.md | A7/A8 ANDES discrepancy explained by control interval (6.4 ms/step at 0.1 s, 2.1 ms at 0.01 s on Kundur, idle CPU). New blocker: AndesEnv on IEEE-39 crashes even with zero action. A4's O1 must be rated conditionally feasible (timings were on cases without GFM/VSG). Accepts errata (CleanRL via raw.githubusercontent.com; A7 seed rule ≥10 headline / ≥5 ablation). |
| A10 (Independent Reviewer) | PASS WITH ERRATA | AGENT_REPORTS/phase0/A10_critical_review.md | 0 critical, 9 major, 5 minor. Independently re-checked 17 references (all genuine), 6 of A5's equation claims (all stand), A6's copied-baseline claim (confirmed against Titans arXiv), Energies JCR Q3 (confirmed). Preconditions for Phase 1: (1) verify IEEE TSG JCR quartile and author/AI policies; (2) IEEE Xplore novelty search; (3) full-text reading of closest competitors (C4-17, N4-03). Also: arXiv long version's continual-learning/long-context/ablation results not yet inspected; A4's O5 lacks identifiability analysis and a testable NL-specific contribution vs multi-forgetting-factor RLS / regime lookup. |
| A9 | PASS WITH ERRATA | AGENT_REPORTS/phase0/A9_review.md | Term/ID clashes ("frequency", "level", cluster/direction labels; NL symbols vs power-system symbols); project glossary and notation proposed for adoption from Phase 1. Fact differences resolved to primary sources (equation-error counts, simulator timings, HIL share overstated in I-009/A4). IEEE TSG: Xplore record shows hybrid OA, publication charge 2800 (currency not shown), IF 10.1 (year not shown); author guidelines, page limits, review model unverified (PES/IEEE author sites 403). Scope leans to distribution networks/microgrids. |
| A7 | PASS WITH ERRATA | AGENT_REPORTS/phase0/gate0/A7_gate0_review.md | I-011 resolved: ANDES 2.0.0 has 3 GFM (droop, VSM, dVOC) + 2 VSG models; none used in the 97 bundled cases; all five initialise when added to Kundur, IEEE-14 and IEEE-39 (with matched voltage set-point) — A1's failure was a case-building error. New risk: default VSM (REGF2) has an unstable ~77 Hz mode hidden by the default step (exposed at 1 ms): GFM work needs validated parameters and fine steps (~10× compute). O5/O2 feasible; O1 only after a validated GFM case exists. |
| A4 | PASS WITH ERRATA | AGENT_REPORTS/phase0/gate0/A4_gate0_review.md | Accepted all 13 criticisms; errata E-A4-1..11. Phase 1 kill criteria proposed: K0 excitation/identifiability of exploration-free learning on realistic load profiles; K2 matched-budget ablation of NL-specific mechanisms (keyed slow-level regime memory; meta-learned slow-to-fast priors) vs RLS/NLMS-bank and oracle regime bank (upper bound); K3 weight-independent Lyapunov certificate (pending C3-12 full text). O1 downgraded to conditionally feasible. HIL share figure is a regex count, not evidence. Corrected indicative scores: O5+O2 3.75, O1+O2 3.20. |
