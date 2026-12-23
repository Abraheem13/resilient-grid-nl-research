# FR — Ruling on the outcome rules (I-062, I-068) and the open readings (P-1…P-14, RL-2/6/10/11, I-066)

| Field | Value |
|---|---|
| Author | Final Researcher (FR) |
| Written | 2026-12-23, 09:16–09:19 UTC (system clock) |
| Read | `_prompts/2026-12-23_wave3.md` (FR); `_prompts/2026-12-23_outcome_rules.md`; `phase4/A5_protocol_report.md` (all); `phase4/A8_wave2_report.md` §6, §9; A1 v2.x §A6.3, §A8.4, §A10.2, §A10.3; I-060…I-069 |
| Blinding | No learning arm has run on feeder data, and I saw no outcome. The only rates I saw came from synthetic runs: the orchestrator's and A5's `rule_rates.txt`. |
| HOD status | **PENDING HOD APPROVAL** |

## 0. Principle used to test every change

**The null's rule.** "Tie" (T) is a claim and needs a CI: TOST at one-sided α = 0.05. A claim that **contradicts** the null must face the same standard, and no stricter one.

**When a change is accepted.** A change that makes the predicted null easier to report is accepted only if both of the following hold:
- (i) it corrects a demonstrable mislabel on synthetic data whose truth is known;
- (ii) it carries a counterweight, either a flag or a stricter rule elsewhere, that works against the null.

**Where this changes the proposals.** Under this principle I tighten two places:
- O-1: the trigger level is one-sided 5 %, not 95 % two-sided.
- O-2: in cells where the margin is larger than the value at stake, the word "tie" is not used.

## 1. O-1, O-2, O-3

| Id | Decision | Reason | Whom it favours |
|---|---|---|---|
| **O-1** | **Amended.** A claim needs a CI, while the audit and the escalation are still triggered by the point estimate. For triggers (ii) and (iii) the CI level is **one-sided 5 % (the 90 % CI), the TOST's level**, not the 95 % two-sided level A5 proposed. | With a point trigger and a gap of 0, the literal rule labels 52 % of pure-noise cases "exceeds prediction". That rule is unusable in 33-i and MV-mix. A 95 % two-sided trigger would make contradicting the null harder (α 0.025 per side) than confirming it (α 0.05 per side). At the TOST level the two are symmetric. Keeping the escalation and the audit on the point estimate keeps the checks sensitive. | The CI requirement favours the null. Two things work against the null: the equal α, and the point-form escalation and audit. On balance it is close to neutral. |
| **O-2** | **Accepted with A5's condition, strengthened.** "Significantly worse but inside the margin" is coded **T**, with a fixed flag. In any cell where the margin (0.25 % J_nc) is at least the G2 ceiling **under any reported weighting**, the verbal label is not "tie" (§2 text). | The margin was declared before any data as the size that matters, and the literal rule calls a +0.03 % difference "lose" 100 % of the time. In 33-ii (ceiling 0.187 %) and 33-iii (0.077 %), however, the margin is larger than the **whole** value of perfect knowledge. A T there cannot tell "N3 matched the comparator" apart from "N3 lost all the value at stake". So "tie" is **not** an honest word there unless it is qualified. | Turning L into T favours the null and the NL arms. Three counterweights work against the null: the flag, the count of flagged T in every summary, and the share of the value at stake, which is printed always, not only above half. |
| **O-3** | **Accepted as A5 wrote it.** | L requires harm to be shown (95 % lower limit > +1 VM). If non-inferiority is not shown, the result is "inconclusive", never T or W. Under the intersection–union rule (F2), an "inconclusive" defeats the study-level null exactly as an L does, so O-3 does **not** make the null easier to confirm. It only stops noise from being reported as harm (61 % → 0 %). | It favours the NL arms (fewer false L). It is neutral for the null. The safety risk, an under-powered true harm, is covered: H1(b) is not claimed, and the "> 0" flag is printed. |

**Item 2 (O-3 and Holm, I-068). A5's text governs, and the code must change.**
- The VM non-inferiority test and the TOST are both in F2.
- A contrast is **T only if its TOST and its VM non-inferiority test both pass after Holm**.
- If VM non-inferiority passes unadjusted but fails after Holm, the contrast is **"inconclusive"**, flagged "VM non-inferiority passed unadjusted, not after Holm".
- **Reason:** T is a joint claim, and F2 is the confirmatory family. Keeping T with no flag would claim a safety result that the family-wise rule does not support.
- **Whom it favours:** fewer T, so it works against the null.
- **For W and E contrasts:** VM non-inferiority is judged in the contrast's own family (F1, which is empty; E is unadjusted).

## 2. Exact replacement text for A1

**§A10.2 item 1, last two sentences, replaced:**
> "**Criterion:** VM non-inferiority holds if, under every procedure, the upper limit of the two-sided 95 % CI of ΔVM (arm − B0) is ≤ +1 VM per event/revisit **and** the test passes Holm in F2. VM harm is shown if, under every procedure, the lower limit is > +1. Otherwise non-inferiority is 'not shown'. A lower limit > 0 is flagged 'statistically more violation-minutes than B0'. A VM reduction of ≥ 1 is required for 'win' only in cells whose VM ceiling is ≥ 1."

**§A10.2 item 3, append:**
> "The comparator's excess in the relative arm is its per-window-mean excess on the **tuning draws** (item 5), frozen before evaluation (P-11). **Margin larger than the value at stake:** in any cell where 0.25 % J_nc ≥ the cell's G2 ceiling under any reported weighting (§A4.5; I-066), every T is printed as 'T: within ±0.25 % J_nc, a margin larger than the entire value of perfect sensitivity knowledge in this cell ([ceiling] %)', together with Δ and its 95 % CI, both also as a percentage of the ceiling. The words 'tie', 'matched' or 'performed as well as' are not used for such a cell."

**§A10.2 item 6, replaced:**
> "**Lose:** under every procedure, the 95 % CI of (a) excludes 0 against N3 **and** equivalence within the margin is not shown (TOST with the §A10.4 power rule); or VM harm is shown (item 1). If the 95 % CI excludes 0 against N3 while the 90 % CI lies inside ±margin and the power rule holds, the code is **T**, printed 'statistically worse, practically equivalent (Δ = x [95 % CI])'. Every summary of ties (Results, abstract slot) states how many T were of this kind."

**§A10.2 item 7, replaced:**
> "**Inconclusive:** none of the above; or VM non-inferiority not shown (item 1), including 'passed unadjusted, not after Holm' (flagged); or the procedures disagree (§A8.4). Each code requires every procedure; per-procedure codes are printed in the cell row (P-9). Inconclusive is never reported as a tie."

**§A10.2 item 9, first sentence, replaced:**
> "Item 9 is triggered if (i) N3 meets the item-2 win pattern under every procedure; or (ii) under every procedure the **90 % CI** of (N3 − U1) on the cell's primary endpoint lies below 0; or (iii) under every procedure, for every arm of R, the **90 % CI** of (N3 − arm) lies below 0. Each trigger is then reported as an unexpected finding, with its G2 ceiling and the comparator's gap to U1 beside it, and audited. A point estimate beyond the gap, or below every arm of R, that has no such CI is printed in the cell row as 'point estimate only, not significant'. That flag is attached only when the CI trigger is false (I-068), and it does not change the code. **The audit (a)–(d) and the reduced-arm escalation (§A6.3) are run on the point-estimate form of (ii) or (iii).**"

**§A10.3 Multiplicity F2, append:**
> "Holm p-values: a bootstrap procedure uses the percentile p from its own resample distribution; the draw-level procedure uses Student t; a test's p is the maximum over its procedures; there is no normal approximation (P-12). Bootstrap resamples are drawn from `STATS_ENTROPY`, frozen in `thresholds.yaml` with ROOT, using one stream per (cell, contrast, endpoint) tag, with B fixed there. A CI limit within 1 Monte-Carlo SE of a threshold is reported as such (P-5)."

**§A8.4, 33-i (P-8), insert:**
> "In 33-i the estimate is the whole-run ratio. Its CI resamples **non-overlapping 7-day blocks** within each draw: the 52 blocks of §A6 J_mix, with days 364–365 joined to block 51. The same block indices are used for every seed and for both arms of a contrast. Seeds are then resampled within the draw, draws are strata, and the ratio is recomputed in every resample."

**§A9, cost, and §A4.5 (P-2, P-6, P-13, P-14):**
- Cost: "c(t) = ½ Σ_DER (V_i(t) − v_ref)² + ½ρ‖q‖², with v_ref per feeder from `thresholds.yaml`."
- Violations: "VM/VI are taken over every **energised** bus. The energised-bus count is reported per run."
- New §A4.5 code: "**KR-2 (mean below floor; value not excluded)**: K0-active, mean < floor ≤ upper CI."
- Clustering: "Single-configuration G2 units are clustered by day; the t-interval is quoted beside it, and (day, start minute) is a sensitivity row."

## 3. P-1 to P-14

| P | Decision | Whom it favours |
|---|---|---|
| 1 | (a) All buses: two per-tick scalars, `vm_flag` and `v_int` (A8 key; A5 aligns, RL-13). | Neutral. (b) would have favoured the null. |
| 2 | (b) The feeder's v_ref. It is what the controller optimises and what the MV ceilings used. | Neutral. (a) shrinks every % J_nc difference on MV, which favours the null. |
| 3 | (a) The two-sided 95 % upper limit. | Works against the null (stricter safety test). |
| 4 | (c) Background excludes [t, max(end, t + W)). | Neutral. |
| 5 | `STATS_ENTROPY` and B are frozen with ROOT. | Neutral; it prevents seed shopping in either direction. |
| 6 | (b) A separate KR-2 code. | Works against the null (no "no value" claim without a CI). |
| 7 | (a) As written. | Works against the null via item 9. |
| **8** | **(b), amended: 7-day blocks**, not single days. Days are serially dependent (profile and estimator memory), so single-day resampling would also be too narrow. The blocks are paired across arms and seeds. | Neutral. It fixes a CI that was too narrow, which had made both T and L too easy. |
| 9 | (a) Every code needs every procedure. | Favours the NL arms (fewer L). It is the literal text. |
| 10 | (b) For the claim, at the 90 % level (O-1); (a), the point estimate, for the escalation and the audit. | See O-1. |
| **11** | **(b) Margin from the tuning draws**, fixed before the data it judges. The absolute 0.25 binds unless the excess is > 3.33 % J_nc. | Neutral in practice. (a) would let noise widen the margin, which favours the null. |
| 12 | (a) Maximum over procedures. | Works against the null. |
| 13 | (a) Day clusters, with the t-interval beside them. | Neutral; no code changes. |
| 14 | (b) Energised buses only, with the count reported. A8 lists any declared configuration that de-energises a bus. | Neutral for the tests; it corrects the levels. |

## 4. Escalation funding (item 4)

**Problem.** At C = 140 / 149 there is no room under 150 for the protected 15–18 CPU-h reserve. Under O-1 the escalation stays on the point estimate, so under noise alone it fires in roughly 1/|R| of R-cells.

**Ruling: funded, and moved outside the cap.** Escalations are funded from the workstation reserve, in the same way as D-016's unused 70 CPU-h ceiling (no cell was admitted).
- **Ceiling:** 70 CPU-h.
- **Order:** the order is fixed now, if the triggered escalations exceed the ceiling: 33-iii (K0-active), then 33-i, then MV-mix. A triggered escalation beyond the ceiling is reported as "escalation triggered, not run", and its point estimate stands as "point estimate only".
- **MV-mix gap.** F's extra arms (B3, B7, B8, B9, B10, N0–N2) have no TP-2 tuning. An MV-mix escalation therefore first runs TP-2 for those arms, by the frozen TP-2 rule, on tuning draws only.
- **Costing.** A8 re-costs each cell's escalation, including that tuning, at the checkpoint. The worst case (all three) enters the KR-6 wall-time projection.
- **What moves to headroom.** The protected reserve inside the cap is deleted. Its hours go to S-T and the secondaries under the first-misfit rule.

**A1 §A6.3 "Escalation priority", replace the last sentence with:**
> "Escalations are funded outside the 150 CPU-h cap from the workstation reserve (ceiling 70 CPU-h; order 33-iii, 33-i, MV-mix). An MV-mix escalation first tunes F's untuned arms on TP-2 by the frozen rule. Triggered escalations beyond the ceiling are reported as 'triggered, not run'."

**Whom it favours.** It works against the null: the checks are always funded, and planned cells are never cut.

## 5. A8 readings

| RL | Decision | Whom it favours |
|---|---|---|
| RL-2 | **Accepted.** `exclude: []`: there is no G2-HO hold-out (reported only; D-022 item 7), and A5's envelope hold-out samples are not library entries. | Neutral. |
| RL-6 | **Accepted, the verbatim port.** It matches the ceilings, under D-020 item 2's principle. **Added requirement:** estimators observe the **applied** q (0 for a disconnected DER), never q_c. A8 adds a test. A1 §A4.3, D-020 item 2 text, insert after "reset to 0": "and continues to evolve in the OFO recursion during the disconnection, within the D-018 box with Q_max from PV availability, as in A5's G2; the applied q and the dither are 0 and the estimators observe the applied q". | Neutral: the same wind-up applies to every OFO arm. The observation rule prevents a corrupted regression that would hit the learners. |
| RL-10 | **Accepted.** S-T starts on day U{0..276}, switching is 6 days per configuration, there are 3 events, and configurations are uniform. | Neutral; reported only. |
| RL-11 | **Accepted. "A8 rebuild" is the frozen definition** (Lloyd iterations to a fixed point from A7's 8 representatives). Its 16 numbers enter the freeze manifest **by hash**; `build_inputs.py` regenerates them and checks the hash, which avoids committing SimBench-derived values. The 99.58 % label agreement with A7's G1 classes is disclosed. It cannot change K0 for 33-i (ratio 0.27). | Neutral. |

## 6. I-066 (33-ii weighting): disclosure alone is not enough

**The problem.** The weighting that gives the headline's 0.19 % cannot be shown to predate the values. The pooled-windows weighting gives 0.349 %, 1.9× larger.

**Ruling.** I apply the D-019 item 1 rule: when a choice is made with the values known, the result must not rest on the reading that favours the null.
- The 15-cell table reports all three weightings (0.187 / 0.349 / 0.181).
- Eligibility is coded under all three. It is N-V (marginal) under each, so no code changes.
- The headline slot becomes a range: "worth on average **0.18–0.35 %** of the no-control cost, depending on how windows are weighted (I-066)", each figure with its CI. The ρ̄-dependence statement (I-060) stays.
- The O-2 label rule uses "any reported weighting".

**K2 is unaffected.** The 33-ii evaluation design is balanced (24 switch days per configuration per draw), so its per-window mean already weights configurations equally.

**Whom it favours.** It works against the null.

## 7. Budget

No ruling here adds core CPU. Analysis-side costs (block bootstrap, Holm) are negligible. The escalation moves outside the cap (item 4). C stays at about 140 / 149 CPU-h.

## 8. Addendum (2026-12-23, 09:21 UTC): G-1 to G-3, and what the TOST proves

This section supersedes §6's "N-V (marginal) under each" and the parts of §2 named below. It is still blind: no learner value exists.

| Gap | Decision | Whom it favours |
|---|---|---|
| **G-1** | **The text is corrected.** Every weighting is coded by the unchanged rule. At the frozen controller, pooled 0.349 [0.057, 0.482] with t upper 0.480 is **plain N-V**. At (0.15, 0.10), pooled 0.495 [0.042, 0.697] gets the **KR-2 code** ("predicted null by KR-2; value not excluded"). One-seed 0.187 is N-V (marginal). The third weighting is coded by the same rule. **Where weightings disagree, the cell row shows every code, and the headline and abstract use the weakest null claim** (order: KR-2 < N-V (marginal) < N-V). At the frozen controller that is N-V (marginal), as the headline already says. | It works against the null (the weakest claim is reported). The correction itself is neutral. |
| **G-2** | **A percentage is printed only if the ceiling's lower 95 % CI is > 0.** Otherwise the line reads "no positive value demonstrated in this cell (G2 ceiling x % [CI])". On the current values, 33-ii and 33-iii get percentages; 33-i (−0.006) and MV-mix (ii) (0.025 [−0.002, 0.061]) get the sentence. | Neutral. It prevents a meaningless or exploding ratio. |
| **G-3** | **The proposal is accepted, and extended.** In label cells the flagged T reads "**statistically worse, within ±0.25 % J_nc, a margin larger than the entire value of perfect sensitivity knowledge in this cell ([c] %)**". In G-2 cells it reads "**statistically worse, within ±0.25 % J_nc, in a cell with no positive value demonstrated**". "Practically equivalent" survives only where the margin is below the ceiling (at present MV-mix (iii)). | It works against the null (the banned word cannot return). |

**What the TOST proves in label cells.**

In those cells, the upper side of the TOST is structural. Any estimator that performs between B0 and U1 passes it. Passing therefore shows **only that the learner did not cost more than 0.25 % J_nc against the comparator**: a non-inferiority result. It says almost nothing about whether the learner learned.

Rulings:
- (1) **The order of the claim.** In label cells, the confirmatory null rests **first on the pre-registered G2 ceiling**, which is the value at stake, with its codes and CIs. It rests **second on the F2 test**, which Results and the abstract call "non-inferiority at 0.25 % J_nc", never "equivalence" or "tie". The F2 code letter and Holm are unchanged.
- (2) **One sentence in the abstract and Results, mandatory:** "In cells where the entire value of perfect sensitivity knowledge is below the 0.25 % J_nc margin, any estimator performing between the no-learning baseline and the oracle passes the equivalence test; there the null rests on the pre-registered value gate, and the test shows only that learning cost no more than 0.25 % J_nc."
- (3) **A reported discriminating test (family E, unadjusted, never confirmatory).**
  - It is a TOST at margin = ½ × the G2 ceiling, for every label cell whose ceiling has a lower CI > 0, run only where the §A10.4 power rule holds.
  - Otherwise it is printed as "not powered".
  - At the current SEs this is powered in 33-ii (half-ceiling 0.094 against the required ≈ 0.054) and not powered in 33-iii (0.038 against ≈ 0.086).
  - The constant is fixed now: "half-ceiling, ceiling at the frozen controller, primary weighting".
  - It adds no runs.

**Whom it favours.** (1) to (3) all work against the null. They limit what a T can be said to prove, and they add the one test that can tell a learner apart from B0.

*FR — PENDING HOD APPROVAL.*
