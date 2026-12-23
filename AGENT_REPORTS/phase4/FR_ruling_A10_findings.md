# FR — Ruling on A10's and A7's pre-freeze findings

| Field | Value |
|---|---|
| Author | Final Researcher (FR) |
| Written | 2026-12-23, 13:57–14:00 UTC (system clock) |
| Read | `phase4/A10_prefreeze_review.md` (all); `phase4/A7_prefreeze_review.md` (B-1, B-2, F-1 to F-3, M-1 to M-3); `_prompts/2026-12-23_A10_findings_fix.md`; `_prompts/2026-12-23_A7_findings_fix.md`; `prereg/preregistration.md` §A11, §A12 |
| Blinding | No learner has run on tuning or evaluation draws. I saw only synthetic coverage and false-tie rates: A10's `synth*.log`, A7's `twostage_cov.log`, and the orchestrator's tables. |
| HOD status | **PENDING HOD APPROVAL** |

Items 1–6 answer A10's findings (prompt `…A10_findings_fix.md`). Items 7–10 answer A7's (prompt `…A7_findings_fix.md`). Item 8 is folded into §1.

## 1. Procedures in the 3-draw cells (A10 B-2, A7 B-2)

### 1.1 Decision

The orchestrator's two proposals are accepted together, with amendments. **Every code (T, W, L, NI, harm) requires every procedure listed for its cell.** The procedure set is fixed per cell in `thresholds.yaml` and is never chosen from `n_draws` (A10 F-4).

**Resampling unit for seeds, in every bootstrap of every cell:** **the run**. There is **one seed resample vector per draw, shared by all windows, blocks and both arms** (A7 B-2 (a)), and seeds are never resampled per window.

| Cell / endpoint | Procedures (all required) |
|---|---|
| 33-ii, 33-iii (5 draws) | Hierarchical bootstrap (draws, then one seed vector per draw); draw-level t, df 4 |
| 33-i, whole-run J_exc (masked) | Block bootstraps with 7-day and 28-day blocks (same blocks and one seed vector per draw); **draw-level t, df 2** |
| MV-mix (ii) and (iii) windows | Two-stage bootstrap (windows within draws, then **one seed vector per draw**); **draw-level t, df 2** |
| MV-mix background (whole run) | Block bootstraps with 7-day and 28-day blocks, background mask §A9 P4 (c) (A7 B-2 (b)); **draw-level t, df 2**. The seeds-only path is removed. |

**Other rules that go with the table:**
- **VM non-inferiority** uses the cell's procedure set. The draw-t limit is the two-sided 95 % limit (t₀.₉₇₅,₂ = 4.30). Harm shown also needs every procedure.
- **VM unit for whole-run endpoints:** +1 VM per simulated day of kept ticks (33-i, MV-mix background). This matches the family-(i) day unit of J_tune.
- **Draw-level estimate:** computed per draw with the cell's own estimator, and t formed on the paired draw values. The pooled point estimate is printed. A balance check is asserted.
- **Every 3-draw row prints** "3 schedule draws; draw-level t, df 2" (A10 M-4).

**Evidence (orchestrator, 600 repeats):**

| Condition | Current code | A7's fix alone | Both fixes |
|---|---|---|---|
| Seed SD 0.1, draw SD 0.05 | 0.60 | 0.77 | **0.97** |

Neither fix alone is enough. **Whom it favours:** against the null. The false-tie rate of 34–42 % falls to about 5 %.

### 1.2 Challenge to the proposal for 33-i

**(a) The two procedures target different estimands.**
- The blocks treat the weeks of the single 2016 year as sampled.
- The draw-t treats schedules and noise as random at that fixed year, since every draw shares the profile.
- A code needs both. Methods sentence: "33-i inference is conditional on the 2016 profile year under the draw-level interval and treats weeks as resampled under the block intervals; a code needs both."

**(b) Power at df 2 is poor and variable.**
- At a draw SD of 0.10 the expected 90 % half-width is about 0.15, so "inconclusive" is likely. Coverage is still exact.

**(c) Five draws in 33-i** (df 4) were **rejected.**
- It would expand the design, which D-025 ruled out.
- Both 3-draw cells are N-I cells, whose null rests on G1, not on the TOST.
- So the power loss falls on a test that does not carry the claim. The realised-margin rule turns weakness into "inconclusive", never into T.

**(d) More procedures make every code harder.** Harm that is not shown leaves the result "inconclusive", never T (O-3).

## 2. Comparator and reference sets (A10 B-3, A7 B-1; item 7)

**One definition serves both purposes:** C⁻ is the set of label-free, non-oracle, non-NL arms of the cell's set.
- **33-ii (F):** C⁻ = {B0, B1, B2, B3, B4, B5, B6, B9, B10}.
- **33-iii, 33-i, MV-mix (R):** C⁻ = **R⁻ = R \ {B_nc, U1, U2} = {B0, B1, B2, B4, B5, B6}.** This confirms A7's set.

**The rules:**
- **The comparator** is the best arm of C⁻ on the cell's tuning windows.
- **The reference set** of item 9(iii) and of the escalation trigger is **C⁻**. "N3 beats every arm of R" is read as "every arm of R⁻".
- **N0–N3, B7, B8, U1, U2 and B_nc are never in C⁻.** B7/B8 stay reference rows.
- **Code:** `statistics.comparator_set` and `statistics.item9_reference_set` go in `thresholds.yaml`; `vs_R` is built from that key; an assertion and a unit test are added.

**B0, B1, B9 and B10 count.** B0 is the no-learning baseline; B1 is the strongest local alternative; B9 and B10 are N3's classical twins. Each makes the comparator stronger.

**Whom it favours.** Against the learners. It also removes the N3 − N3 ≡ 0 contrast, and lets the escalation actually fire. With U1 in the set it practically never could.

## 3. Rosters and Holm sizes (A10 B-1, F-7)

Each roster is the smallest that answers the stated hypotheses. The rosters are enumerated in `thresholds.yaml`; `apply_family` refuses any other roster, and Holm for F3 and F4 is implemented. "C" is the cell's comparator (§2; in an escalated cell, §9).

**F2: confirmatory.** 12 tests, one Holm family.

| Cell | Tests |
|---|---|
| 33-i | TOST N3 vs C on J_exc; VM NI N3 vs B0 (per day) |
| 33-ii | TOST N3 vs C on J_exc in W; VM NI N3 vs B0 (per revisit) |
| 33-iii | TOST N3 vs C on J_post; VM NI N3 vs B0 (per event) |
| MV-mix | TOST N3 vs C on background J_exc, on (ii) J_exc in W and on (iii) J_post; VM NI N3 vs B0 on each of the three |

- OC-1 and H3 are narrowed from "every learner" to N3. Other learners appear in F5 and Tab. S-ALL.

**F3: mechanism, 33-ii.** Holm size 4, on J_exc in W:
- N1 − N0;
- N3 − N2;
- N2 − N0;
- N3 − N1.

The credit rule is unchanged.

**F4: classical value of information.** Holm size 14.
- B6 − B0 and B7 − B0 in 33-ii, on J_exc in W: 2 tests.
- B0 − B1 in 33-i, 33-ii, 33-iii and **MV-mix**, on the cell's primary cost endpoint, **VM and VI**: 12 tests.
- MV-mix is added because the droop result is to be stated for both feeders. Adding it now, blind, makes each test harder.

**Addendum (D-027 apply, 2026-12-23 14:02 UTC): F4 in MV-mix, and the per-day VM margin.**

**F4 in MV-mix.** **All three MV-mix endpoints are tested:** background J_exc, (ii) J_exc in W and (iii) J_post. Each is tested on cost, VM and VI, so MV-mix contributes 9 tests. **F4 = 2 + 9 (33-i, 33-ii, 33-iii) + 9 (MV-mix) = 20 tests, one Holm family.**
- **Reason:** choosing one endpoint now would be a choice of which part of the MV year speaks for the droop result. Testing all three matches F2's MV-mix roster.
- **Wording:** "certified OFO outperformed tuned droop" may be written for MV-mix only if all three cost contrasts are W and no VM or VI contrast is significantly worse. Otherwise each family is worded separately.
- **Whom it favours:** against OFO's engineering claim (more tests, more conditions).

**The +1 VM per simulated day margin, 33-i and MV-mix background.**

The levels below are A5's G2 v1 levels (A5 report, lines 30, 447, 458). The rule itself was fixed without any learner data.

- **33-i:**
  - Without control there are about 102 VM per day; B0 brings this to about 0.
  - +1 VM per day is therefore about 1 % of the uncontrolled violation level.
  - Per minute it is 12 times **stricter** than the event-cell margin of +1 VM per 2-h window (1/1,440 against 1/120).
  - A learner that adds even one violation-minute a day on average, which B0 does not have, fails it.
- **MV-mix background:**
  - B0 keeps about 50 VM per day (×2 (i)). That level is Q-capacity-limited and **identical across estimators** (ΔVM ≤ 1 in every window, mean 0.00).
  - +1 VM per day is therefore about 2 % of B0's level, a tight relative margin. Because ΔVM varies so little across estimators, the test is still powered.
- **Why one absolute unit, not a percentage of B0:** a relative margin would be undefined in 33-i, where B0 has about 0 VM. The day is also the family-(i) window unit of J_tune.
- **Whom it favours:** neutral to slightly against the learners. In 33-i it is stricter per minute than the event margin.

**F5: VM non-inferiority of every other certified arm vs B0** (H1(b)). Pre-registered and Holm-adjusted, not called confirmatory. Holm size 35:
- 33-ii: B2–B10 and N0–N2, 12 tests;
- 33-iii: B2, B4, B5, B6, B7, B8(30), B8(∞), 7 tests;
- 33-i: B2, B4, B5, B6, 4 tests;
- MV-mix: B2, B4, B5, B6 × 3 window types, 12 tests.

**E: exploratory, unadjusted:**
- OC-3 T5: TOST N3 vs C, and VM NI;
- the half-ceiling TOSTs in 33-ii and 33-iii;
- OC-4 / KR-4: N1 vs B5 in 33-ii.

**Not tested:** OC-7, OC-10, OC-12, OC-13 and Tab. S-ALL.

**Whom it favours.** Neutral: the rosters are fixed now. F4 (+MV) and F5 add tests that can contradict the claims.

## 4. Exceeds-prediction gap, procedure, failed runs (A10 F-3, F-4)

- **Evaluation data for the gap.** `vs_u1` (the evaluation 90 % CI of N3 − U1) is **mandatory**, and a missing value raises an error. The tuning gap is used only for the TOST margin (P-11).
- **Fixed procedures.** Procedures are fixed per cell (§1). A missing draw raises an error, and the analysis never switches procedure.
- **A run that fails twice:**
  - it is recorded as a failure of that arm and never imputed;
  - that (draw, seed) is dropped from every contrast involving the arm, so pairing is kept, and the count is printed;
  - a CERT_BREACH is a KR-5 event, and that arm's VM NI in the cell reads "not shown (certificate breach)";
  - if ≥ 10 % of an arm's runs in a cell fail, or a whole draw is lost, the arm's codes there read **"inconclusive (run failures: k)"**;
  - if the arm is the comparator, every contrast of the cell reads the same.
- **Whom it favours.** Neutral. A failing learner cannot become T.

## 5. Freeze enforcement and post-freeze bug fixes (A10 F-6)

**Enforcement.**
- `SHA256SUMS` lists `code_tree_sha()`, analysis code and `uv.lock` included.
- `seeds.root()` calls `manifest.frozen()`.
- `run_one` refuses a non-timing draw when the code-tree hash does not match.
- Only the draw ids listed in `thresholds.yaml`, plus the audit branch, can run (A7 m-3).

**A bug fix is an amendment (§A14), made in this order:**
1. **Stop** all non-timing runs.
2. **Demonstrate the bug** with a failing test written before the fix, on synthetic or timing-draw data only. **No outcome field is read to decide whether, or how, to fix it.**
3. **Review:** A8 and A5 review the fix and FR approves it. It is logged as amendment n with the old and new SHA-256, the reason and the diff hash, and a new `SHA256SUMS` is issued.
4. **Re-run:** every affected run is re-run, all arms of the affected cells, so CRN pairing is kept. A contrast never mixes pre-fix and post-fix runs.
5. **If outcomes had been viewed,** the amendment is labelled "post-results", and both versions are reported.
6. **Disclose** it in Methods and Tab. S5.

**Whom it favours.** Neutral.

## 6. Wording and the droop result (A10 M-1, M-2)

**Long-form template opening:** "We report a gated benchmark, with the learner evaluation pre-registered after the value gate had been computed, …".

**Certified OFO vs droop (F4, B0 − B1).**
- **Co-primary endpoints:** cost, VM and VI.
- **"Certified OFO outperformed tuned droop"** may be written only if the cost contrast is W **and** neither VM nor VI is significantly worse for OFO after Holm. Otherwise the wording names the trade-off.
- **If VM and VI are both 0 in a cell,** that is stated, and the claim there rests on cost alone, said so explicitly.
- **Droop tuning** stays under D-026 item 6: 5 dimensions, 64 trials (A7 F-1: the matrix must give B1 64 trials, with a test), and the IEEE 1547 range check.

**Mandatory caveat:**
> "The cost c(t) is the OFO controller's own objective; droop does not optimise it, so the cost contrast favours OFO by construction, and violation-minutes and the violation integral are the objective-neutral measures. OFO also uses all six DER voltages and an AC sensitivity model, whereas droop uses only its local voltage; the contrast is between architectures with different information, not between estimators. The untuned-droop values (−44 to −56 %) were known before the freeze and are not the result; the reported figure is the tuned droop's."

**Whom it favours.** Against OFO's engineering claim.

## 7. Reference set of item 9(iii) and the escalation (A7 B-1)

**Confirmed: R⁻ = {B0, B1, B2, B4, B5, B6},** which is identical to the comparator set C⁻ in the R-cells (§2). In 33-ii the reference set is that cell's C⁻.

- **Plan text,** §A6.3 reduced-arm rule and §A10.2 item 9 (iii): replace "every arm of R" with "every arm of the cell's comparator set C⁻ (§A10.2 item 5; R⁻ = {B0, B1, B2, B4, B5, B6} in R-cells)".
- **Whom it favours.** Against the null: the check can now fire.

## 8. Bootstrap resampling (A7 B-2)

Ruled in §1:
- one seed resample vector per draw, shared by all windows, blocks and arms;
- **plus** the draw-level t in every 3-draw cell;
- 7-day and 28-day blocks for the MV-mix background.

D-024 item 3's scheme name ("two-stage windows then seeds") is amended to "windows within draws, then one seed vector per draw".

## 9. Comparator in an escalated cell (A7 F-2)

**A7's proposal is accepted.** In an escalated cell:
- the comparator is **re-selected from that cell's F⁻** = {B0–B6, B9, B10} by the tuning-draw rule (§A10.2 item 5);
- **the code is taken from the F comparator**, in the same F2 slot;
- the R-comparator contrast is printed beside it.

**Further conditions:**
- The F arms added to the cell are tuned by the frozen TP rule on tuning draws (D-023 §4), so selection stays deterministic and blind.
- The escalation **inherits the ladder record** (seeds and MV months) from `prereg/run_matrix.yaml`, with no defaults. That keeps it paired with the core runs.
- **MV-mix 6 months** means **days 0–182 of the profile year** (A7 F-3), recorded in §A6.3 and `thresholds.yaml`.

**Whom it favours.** Against N3: the comparator comes from a superset, so it is at least as strong on tuning.

## 10. Methods sentence on the asymmetry (A7 M-1)

> "The reduced-arm escalation and the item-9 audit are triggered only by apparent gains of the NL design point; they can add comparators or checks against it but never remove them. This asymmetry protects against false positives and, in a study whose predicted result is a null, favours that prediction; it is stated here so that readers can weigh it."

**M-2 and M-3** are kept as A7 wrote them:
- M-2: the event density in tuning, beside the S-T and profile-overlap text;
- M-3: about 6 informative MV events in total, stated with the MV-mix rows.

**Whom it favours.** Neutral: these are disclosures.

*FR — PENDING HOD APPROVAL.*
