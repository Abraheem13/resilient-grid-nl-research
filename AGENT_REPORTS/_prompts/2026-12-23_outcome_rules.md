# Outcome rules: orchestrator review of src/cvvbench/protocol (2026-12-23)
Evidence: AGENT_REPORTS/phase4/pilot_code/orch/outcome_rule_check.py (synthetic, 300 repetitions per case, 5 draws × 10 seeds, SDs 0.01 % J_nc).

| Id | Finding | Evidence |
|---|---|---|
| O-1 | §A10.2 item 9: "gain exceeds the comparator-to-U1 gap" and "beats every arm of R" are point-estimate triggers. With a gap near 0 (33-i, MV) noise alone gives "exceeds prediction". | True difference 0, gap 0: 52 % |
| O-2 | A difference can be significantly worse AND inside the tie margin. The code (and item 6 as written) calls it "lose". | True +0.03 %, margin ±0.25 %: 100 % "L" |
| O-3 | "VM non-inferiority fails" is read as "not shown", so a noisy VM estimate gives "lose". | No true VM difference, noisy VM: 60 % "L" |
| O-4 | F2 contains the VM non-inferiority tests (§A10.3), but `apply_family('F2')` adjusts only the TOSTs. `p_tost` also falls back to a normal approximation when no bootstrap is passed. | Code reading |
| O-5 | N-V (marginal) applies to any N-V cell, but `null_reason` drops "marginal" when K0 is inactive (comm-ii: bootstrap upper 0.465, t upper 0.542). A1's table is right, A5 §14.12 and the code are not. | Code reading |
| O-6 | Unit f31 c35, lib_ML: A1 and the orchestrator get [0.050, 0.114] with `an4.cell` (6 day clusters). A5 §14.11 prints [0.038, 0.127]. | Recomputed |

## A5
1. Fix O-4, O-5 and O-6 (say which rule gave [0.038, 0.127]).
2. Write AGENT_REPORTS/phase4/A5_protocol_report.md with P-1 to P-12 in full. They are not in the module docstrings (only P-1, P-4 and P-5 appear). For each: the clause, the readings, your recommendation, whom it favours.
3. Give your recommended rule text for O-1, O-2 and O-3, and add tests that pin the false-label rates once FR rules (switchable until then).
4. Tell A8 exactly what the runner must store for VM and VI (per tick: the VM flag and v(t) over all buses are enough; do not store all bus voltages).
No git. Reply <120 words.

## FR (after A5's report)
Rule on O-1, O-2, O-3 and P-1 to P-12, with exact text for A1 §A10.2 and §A10.3, before any learner result exists. Orchestrator's view: O-1 the trigger needs its 95 % CI to exclude zero for the claim it makes; O-2 the two statements are reported together ("statistically worse, practically equivalent") and the code is T with a flag, because the margin was declared as the size that matters; O-3 "lose" only if harm is shown (lower limit > +1 VM), otherwise "inconclusive". Say whom each ruling favours: O-2 and O-3 also make our predicted null easier to confirm, so check them with that in mind. Output AGENT_REPORTS/phase4/FR_ruling_outcome_rules.md. No git. Reply <150 words.
