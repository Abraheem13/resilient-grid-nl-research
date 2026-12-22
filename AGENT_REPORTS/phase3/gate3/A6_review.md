# A6 — Gate 3 review of pre-registration v2.2

| Field | Value |
|---|---|
| Agent | A6, AI/ML Architecture Scientist |
| Date | 2026-12-22 |
| Deliverable | Gate 3 review (`AGENT_REPORTS/_prompts/2026-12-22_gate3_reviews.md`) of `A1_preregistration_v2.md` v2.2 |
| Status | COMPLETE. No learning arm was run. No other reviewer's Gate 3 file was read. |

## 1. Verdict: APPROVE WITH CONDITIONS

Every arm (B0–B10, N0–N3, U1, U2) can still be built exactly as A6 §4–§5 specify, using the 613- and 874-vertex sets, wolfe2 and (ρ̄, ᾱ) = (0.25, 0.15). Nothing in the specification depends on the vertex count or on ρ̄. The matched budget is still reachable on both feeders (§3). Four conditions must be met before the freeze (C1–C4). Four more are text edits that do not block the freeze (C5–C8).

**How each point was checked.**
- **By calculation** (scripts and logs in `pilot_code/a6g3/`; no learner was run; inputs were synthetic estimator outputs and AC truths only):
  - the hull geometry and where estimates land relative to it;
  - wolfe2 cost and post-projection error on both vertex sets;
  - the matched-budget table at the MV-rural library size;
  - the core re-cost with A8's preliminary script.
- **By reading only:** B-1, B-2/B-3 wording, the tuning rules, the B-8 cost.

**Answer to I-045 (cost class).**
- **Finding (measured):** the estimates of N0–N3, B9 and B10 land **outside** 𝓗, so they fall in the exterior class, like B2. They do not settle inside the hull like IMM (B6). In every synthetic model, 100 % of points were exterior:
  - AC truth plus estimation error of 0.002–0.05 ‖X₀‖₂;
  - convex keyed read-outs of 2–48 truths, with or without a fast-level correction.
  - The one exception is a pure convex read-out of 48 MV truths with no correction: 96 % exterior.
  - Reason: all AC truths lie outside 𝓗 (median 0.0045 ‖X₀‖ on `case33bw`, 0.0016 on MV), and 𝓗 is very thin in some directions (smallest singular values of the centred vertex matrix: 1.7·10⁻⁴ and 3·10⁻⁷).
- **Finding (measured):** under wolfe2 the exterior class is **not** automatically cheap. The projection alone costs:
  - 0.21–0.45 CPU-s/day when the estimate moves ≤ 10⁻³ ‖X₀‖ per tick;
  - 0.83–0.88 CPU-s/day when it moves 3·10⁻³ per tick (30 % of its error per tick), on both feeders.
  - Interior bank-type points cost 0.31–0.57 CPU-s/day.
- **Analysis:**
  - **Central** (A8's B2 + 0.30) holds if the fast level's per-tick movement stays below about 10 % of its error, which corresponds to an effective memory of at least about 200 ticks.
  - At the fastest tuned η̃₁ the arms approach the **conservative** figure: my "fast" re-cost gives a core of 191.2 → 170.2 CPU-h after both ladder steps, against 195.1 → 174.8 conservative.
  - So I cannot promise the central case. The 7-day checkpoint must time the NL arms at the **top** of their η̃₁ range, not at mid-range.

## 2. Conditions

| # | Severity | Edit wanted (exact) | Blocks freeze? |
|---|---|---|---|
| C1 | Major | §A6.1 says the arms are specified by "A6 §4–§5, adopted", but §A17 C-3 lifts only Part A into `prereg/`. That leaves the pseudocode, tuning ranges and size knobs changeable after results. **Edit to §A17 C-3:** "The freeze package contains `A6_method_specification.md` §2–§7 (arm pseudocode, tuning ranges, MB rule, J_mix generator) and A8's `wpatch/wolfe2.py`, each with its SHA-256 in DECISION_LOG." | **Yes** |
| C2 | Major | §A7 still reads "recomputed by `budget.py` before the freeze if the library set changes". For MV-rural no library is named at all. **Replace with:** "Library (offline AC set, n_off): `case33bw` = A7's q = 0 set, N_b = 110 (A6 §6.2 table, unchanged). MV-rural ×2 = A7's 97-entry q = 0 bank, N_b = 97: N3 K = 82, k_w = 40 (C₂ = 15); B9 K_GP = 9, C_GP = 23; B10 d_a = 10. 𝒱 (613 / 874) is architectural and is not counted." These knobs come from `budget_mv.log`. N3 n_float is 7,936; IMM 0.966, GP 1.048, B10 1.024, Xu-style 0.954 of it; all lie within ±5 % on n_float. On n_write, Xu-style and B10 are flagged L, as on `case33bw`. | **Yes** |
| C3 | Major | I-045 together with §1: in the conservative and fast cases the ladder runs out (§A6.3 item 4, "FR rules"). **A rule must be written before the freeze.** A6's constraint: any further cut must apply equally to every arm of a cell, for example seeds 10 → 8 in 33-ii and 33-iii, or raising the cap. It may not consist of trial cuts aimed at the NL arms or of dropping a twin (B4, B9, B10). | **Yes** |
| C4 | Major | **Tuning fairness has reversed sign.** My §5 said that equal trials across 8-dimensional NL arms (N1, N3) and 3–4-dimensional classical arms are "conservative for an NL win". In a **confirmatory null** study the same handicap favours the predicted outcome. Ladder step (iii), 32 → 16 trials, makes it worse. **Insert in §A7 item 4:** "For every arm, the best-so-far J_tune against trial index is reported (Tab. S). An arm whose best trial lies in the last quarter of its sequence is flagged 'tuning not converged' in every result row. The tuned dimension count (B2 3, B3 4, B4 4, B5 3, B6 4, B9 4, B10 4, N0 5, N1 8, N2 5, N3 8) is stated next to each TOST result." | **Yes** (text only) |
| C5 | Major | **Projection compresses differences between estimators** (measured): for a random error E, ‖Π(X+E) − Π(X)‖₂/‖E‖₂ has median 0.45–0.49 on `case33bw` and 0.33–0.45 on MV. Every arm is projected, so this is fair between arms, and it is not a handicap against U2. It does shrink any advantage of a learner over B2–B4 in raw estimation error, and together with ρ̄ = 0.25 it makes TOST ties easier. **Insert in §A10.1, after the ρ̄ table:** "Projection onto the thin hull removes roughly half of a random estimation error; differences between estimators are therefore compressed before they reach the controller. This is stated with every tie." **Extend D1** to both X̂ᴸ (raw) and X̃ (projected), with the per-arm ratio. | No (but required in Methods) |
| C6 | Minor | B-8. Cost is proportional to simulated days, not events (`budget_final.py`: cost = c·days). Raising the MV-mix event rate therefore costs about 0 CPU-h. **Edit §A4.3 MV-mix:** λ_ev = 36 per year (108 windows over 3 draws ≥ the 81 needed under the urban proxy). Keep the stated rule that the cell is "inconclusive" when the realised margin exceeds 0.25 %: under the comm proxy (431 windows) it may still be inconclusive. | No (choose before freeze) |
| C7 | Minor | Tuning episodes last 30 days, but M1, B9 and β₂ act on revisit time-scales of weeks. **Add to Limitations:** "The slow-memory hyper-parameters are tuned on 30-day event-dense episodes, shorter than the evaluation year." | No |
| C8 | Minor | B3 replaces the shared dither with its own excitation at matched RMS, so B3 alone breaks common random numbers on the dither stream. **Add to §A8.4:** "B3 contrasts are paired on load, PV and noise streams only." | No |

## 3. A6-specific questions

- **Implementable with 613/874 vertices, wolfe2 and (0.25, 0.15)? Yes.**
  - What was measured:
    - both vertex sets are full-dimensional in their affine hull (36/36);
    - wolfe2 warm start over 1,440 ticks gave 0 cap hits on exterior and interior paths, on both feeders;
    - every return passed the w ≥ 0, |Σw − 1| ≤ 10⁻¹² assertion (A5 condition (b));
    - p99 ≤ 4.3 ms and max 15 ms per tick.
  - ρ̄ and ᾱ enter only the shared OFO step. No arm's update uses them.
  - Specification text that is stale and must not be read as binding:
    - A6 §2.3 and §6.2 still say "110-vertex hull". This is superseded by R-A6-3; C2 fixes the wording.
    - My A6-1 figure, 0.57 %, is superseded by S-20.
- **Is the tuning fair and the budget matched?**
  - The budget is matched on both feeders (C2).
  - Tuning uses equal trials, ranges and data for every arm. This is fair as a rule, but its bias now favours the null (C4).
  - The comparator is chosen on tuning draws among all arms, flagged or not. That is correct.
- **Does projection plus the larger ρ̄ handicap learners in a way the paper must state? Yes, in two ways. Neither is a defect.**
  1. ρ̄ = 0.25 lowers the 33-ii ceilings (already stated in §A10.1).
  2. Projection compresses estimator differences by roughly half (C5).
  - Projection does **not** cost a learner anything relative to U2. Π is non-expansive and U2 is also projected; the measured ratio is ≤ 0.821 in all 360 draws.

## 4. Questions for every reviewer

- **Q1. Can it be frozen as written? No, not until C1–C4 are done.** What could still change after results:
  - the arm specifications and ranges, because they are outside the hashed package (C1);
  - the MV-rural library and the "recompute if changed" clause (C2);
  - the rule that applies after the ladder runs out (C3);
  - every [PROPOSED] item until it is ratified, including the MV-mix event process.
  - The 7-day checkpoint is timing-only and the comparator rule is mechanical. Neither leaves room for choice.
- **Q2. Is B-1 right on its merits? Yes.**
  - K0 asks whether a configuration can be identified in data. That depends on σ_n, a_d and the budget, not on the controller's ρ.
  - The other half of the clause, "fits one certified set", is met under the frozen controller too: all 34 `case33bw` configurations, T1–T5 and the 28 restorations included, are vertices of the certified 𝒱.
  - The ruling was not blind, but it has no outcome consequence: F1 is empty under either reading (D-017).
  - Under the literal reading, only the null codes of 33-ii, 33-iii and urban-ii change, from N-V to N-I. **Suggestion (non-blocking):** add one sentence giving that literal-reading code change as a sensitivity.
- **Q3. B-8.** Raise the event count now, at about 0 CPU cost (C6). Also keep "possibly inconclusive" as a pre-stated outcome, and let the MV-mix null rest on N-I.
- **Q4. Ratify or refuse, within my area.**

| Item | Ruling |
|---|---|
| w_v = 1 % J_nc per VM | Ratify (my proposal) |
| Library vs 𝒱 split (R-A6-3) | Ratify, with C2 |
| Ladder 32 → 16 trials | Ratify only together with C4. It must come after any arm-neutral option |
| "First misfit ends the list" | Ratify |
| Escalation before secondaries | Ratify |
| "Exceeds prediction" rule (§A10.2 item 9) | Ratify |
| Timing draw id 2000 | Ratify, with the condition that NL arms are timed at the top of the η̃₁ range (§1) |
| Symbols S-5, S-6, S-7, S-8, R-A6-7, and the scoping rule | Ratify |
| U2 display, H10, H11, Fig. 7 | Outside my area; no objection |
| B-3 (K2 text) | Outside my area. Comparator item 5 is consistent with A6 §6 |

## Issues identified
- **A6-G3-1 (Major):** the arm specifications are not in the hashed package (C1).
- **A6-G3-2 (Major):** the MV-rural library and its budget knobs are not frozen (C2).
- **A6-G3-3 (Major, I-045):** NL arms are in the exterior class, but wolfe2's exterior cost grows with how fast the estimate moves. The central case is not assured, and a rule for an exhausted ladder is needed (C3).
- **A6-G3-4 (Major):** the tuning-density handicap now favours the pre-registered null (C4).
- **A6-G3-5 (Major):** projection compresses estimator differences by about 50 %. This must be disclosed (C5).

## Open questions
- What is the per-tick movement of N3's fast level at the tuned η̃₁? It is known only after implementation; the 7-day checkpoint must measure it.
- FR: is a seed cut (10 → 8) acceptable as the arm-neutral fifth ladder step?

## What I could not do
- I did not run or time any learning arm (Gate 3 rule). Cost-class statements rest on synthetic estimator paths: AR(1) or random-walk errors and Dirichlet read-outs. These are models, not the arms themselves.
- Timings come from a shared host, 1 simulated day per case, ±30 % noise (A8).
- The "fast" re-cost adds my measured fast-minus-slow projection difference (0.67 / 0.60 s/day) to A8's B2 + 0.30. B2's own projection cost is already inside B2, so the figure is an upper sketch, not a measurement.
- `budget_mv.log` headers say "case33bw": that is a fixed label in my script. The rows are for N_b = 97 and 95.
- MV truths were A5's `envMV_x2` hold-out samples (2,000), assumed to match the 874-vertex set's feeder declaration. The normalisation was checked: median ‖X‖ = 1.000 ‖X₀‖.

## Sources consulted
- `A1_preregistration_v2.md` v2.2 (§A1–§A10.4, §A16–§A17);
- `FR_blind_rulings_I039_I040.md` (B-1);
- `ISSUE_TRACKER.md` I-035…I-045;
- `DECISION_LOG.md` D-015…D-017a;
- `A8_software_architecture_and_runplan.md` §7.5–§7.6;
- `A6_method_specification.md` (own);
- A8 `budget_final.py` / `budget_final.txt` (scratch, preliminary);
- A5 `VC612.npy`, `VMV_mvr_x2.npy`, `envMV_x2.npz`, and `env_gen.py`'s truth construction (copied, not edited).
- Evidence: `pilot_code/a6g3/` (`g3_hull.*`, `g3_step.*`, `budget_mv.*`, `budget_a6.*`).
