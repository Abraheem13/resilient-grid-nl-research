# A1 — final fill of A1_preregistration_v2.md (becomes v2.2)
Fill SLOT-A5-3..9 from A5 report §8.3–§12, except the MV-rural K2-condition re-run (§11) if it is not yet in the report; leave that one marked. Apply D-017. Required content:
- F1 is EMPTY: 0 of 15 cells eligible. The study is confirmatory for the null (TOST, VM non-inferiority, F3/F4 contrasts), not for a learning win. Say so in the abstract template.
- Disclose that the frozen controller (ρ̄ 0.25) LOWERS the value ceilings, with the ρ̄ 0.15 sensitivity beside it (33-ii family 0.282; T5 0.767; 33-iii 0.031), so a reader can see that the null does not hinge on the choice of ρ. T5 at ρ̄ 0.15 exceeds the floor: report it.
- State that ceilings come from one identifier design, untuned, and are therefore not bounds for every possible learner; the bound is the gap to the oracle.
- Check the MDE (A5 §10.4) against the §A10.2 tie margin in every cell; say where TOST could be underpowered.
- Projection: wolfe2 setting (abst 1e-6·‖X₀‖ at run time; tight solver for certificate quantities), A5 conditions (a) and (b).
- Budget: A8 §7.6 central 135.9 / conservative 167.1, with the deterministic ladder.
- Order of work: Gate 3 → implementation → 7-day timing checkpoint → freeze (SHA-256) → tuning → evaluation. The checkpoint may print timing only.
No git. Reply <150 words: open slots, any inconsistency found, readiness.

# A8 — MV-rural timing
D-017 freezes the MV-rural ×2 vertex set (a5p3/VMV_mvr_x2.npy, 874 vertices) and the controller (0.25, 0.15). Re-time MV-mix and TP-2 classes (B0, B2, B6, U2; 7 days) with wolfe2 and give the final core budget, central and conservative. Add A5's conditions: gap test and KKT cold restart kept for exterior points; output formed as Σ w_s v_s with w ≥ 0 and |Σw − 1| ≤ 1e-12 asserted. Timing only. Update §7.6. No git. Reply <100 words.
