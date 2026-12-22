# Gate 3 — methodology approval (Phase 3). Independent reviews.
Object: AGENT_REPORTS/phase3/A1_preregistration_v2.md (v2.2), with its sources: A5_G2_value_gate_and_CERT.md, A7_G1_regime_gate.md, A7_G_screen.md, A6_method_specification.md, A8_software_architecture_and_runplan.md, A3_ofo_robustness_positioning.md, both FR ruling files; decisions D-009..D-017; issues I-035..I-043.
Work independently: do not read another reviewer's Gate 3 file. Do not edit any file but your own. No git. No learning arm may be run.
Verdict: APPROVE / APPROVE WITH CONDITIONS / REJECT, with each condition numbered, its severity, the exact edit wanted, and whether it blocks the freeze. Say what you checked by calculation and what only by reading. ≤ 2 pages.

Everyone answers:
 1. Can the document be frozen as written? What could still be changed after seeing results?
 2. B-1 (K0 hull reading) was ruled after FR had seen interim certificate values. Is the ruling right on its merits?
 3. B-8: MV-mix TOST probably underpowered. Accept "possibly inconclusive", or raise event count?
 4. B-2/B-3: ratify or refuse each [PROPOSED] item within your area.

Specific:
- A5 → AGENT_REPORTS/phase3/gate3/A5_review.md: K2 statistics text, tie margin, MDE table, certificate wording; confirm A3's reading of Picallo 2022 (contraction assumed for the TRUE sensitivity) from the paper; ratify A8's wolfe2.py as implemented (pilot_code/a8p3_v2/wolfe2.py).
- A7 → gate3/A7_review.md: cells, schedules, MV-mix event process, K0 use, 15-cell table against your raw outputs. 33-iii's K0 unit is one configuration (f31 c35, 0.35 % in G2 v1): is N-V justified for that unit, given that only the family value (0.065 %) is quoted at the frozen controller?
- A6 → gate3/A6_review.md: are all arms still implementable as specified with the 613/874-vertex sets, Wolfe projection and (0.25, 0.15)? Fair tuning and matched budget? Does projection plus the larger ρ handicap learners in a way the paper must state?
- A10 → gate3/A10_review.md: full adversarial review. Is a study with an empty confirmatory-win family worth running and publishable in this Special Issue, or do the G2 ceilings already answer the question without the core matrix? Is 0.5 % J_nc justified, or chosen to give a null? Is every forking path disclosed (T5, ρ, DER rule, transformer-loop fallback, per-window mean vs ratio of sums)? Recompute at least three headline numbers from raw files.
Reply <150 words: verdict, blocking conditions.
