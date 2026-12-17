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
