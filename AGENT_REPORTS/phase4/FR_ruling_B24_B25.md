# FR ruling: B-24 (new abstract) and B-25 (droop ranges outside IEEE 1547) — D-028
- **Date:** 2026-12-23. Prompt read at 14:08 UTC; ruling written at 14:12 UTC.
- **Status:** HOD status PENDING HOD APPROVAL. No git. I edited no other file.
- **Values seen:**
  - only the no-learning G2 values already in the D-024 abstract: 0.18–0.35 %, CIs, the t-limit 0.58, 0.52 % and 0.37 %;
  - A3_1547_ranges.md.
  - No learner outcome exists or was seen. Ruled blind.
- **Supersedes:** the abstract in FR_ruling_outcome_rules.md §9 (D-024). All other parts of D-024 stand.

## 1. B-24 — ruled abstract template
Template, with every clause present. Its count is **198 words by `wc -w`**: a placeholder counts as 1 word, and so does the number that replaces it.

> We benchmark adaptive sensitivity estimators feeding one fixed online-feedback-optimisation Volt/VAR controller, stability-certified on a sampled operating envelope, in PV-rich distribution networks. In none of 15 feeder–regime cells did adaptive estimation pass both an identifiability gate and a pre-specified value gate. Where topology changes were identifiable (33-bus), perfect sensitivity knowledge is worth on average 0.18–0.35 % of the no-control cost by weighting (95 % CIs within 0.03–0.48; t-interval limit 0.58, marginal; controller-dependent), mostly in one post hoc configuration (0.52 %, exploratory); where value is larger (MV feeder after faults, 0.37 %), changes are not identifiable. Versus the best tuned non-oracle method, adaptive and droop included, our nested-learning estimator was non-inferior at 0.25 % of the no-control cost in [a] of [n] cells ([k] statistically worse); inconclusive in [b]; worse in [c] ([x] %); better than predicted in [d] ([y] %, exploratory, audited). Violation-minutes were non-inferior in [m1] cells, inconclusive in [m2], higher in [m3]. Where perfect knowledge is worth under 0.25 %, any estimator between baseline and oracle passes, so the null rests on the value gate. Versus tuned local droop (local voltage only; not designed for this cost), the nominal-model controller changed cost [±x] % and violation-minutes [±v]/day.

### 1.1 Fill rules. Nothing may be added, so nothing is invented after the results.
1. **Who and what is compared**
   - **"our nested-learning estimator"** = N3, the only arm tested in F2.
   - "Learners" is withdrawn.
   - **"best tuned non-oracle method, adaptive and droop included"** = C⁻ of the cell: label-free, non-oracle, non-NL. That is {B0, B1, B2, B3, B4, B5, B6, B9, B10} in 33-ii and R⁻ elsewhere (D-027 §2/§7).
   - "Best non-learning estimator" is withdrawn.
2. **Cell counts**
   - **[n]** = the number of cells in which F2 tests N3 (the D-027 §3 roster). A1 writes it into the template **before the freeze**.
   - Each cell gets exactly one cost outcome, so [a] + [b] + [c] + [d] = [n].
3. **One pattern per outcome.** A clause whose count is 0 is deleted, together with its semicolon. If one outcome covers every cell, write "in all [n] cells".
   - **Non-inferior** (outcome T, both F2 tests after Holm, D-023):
     - pattern: "non-inferior at 0.25 % of the no-control cost in [a] of [n] cells";
     - **[k]** = how many of these carry the O-2 flag, i.e. the 90 % CI excludes 0 on the worse side. Write "([k] statistically worse)", or delete it if k = 0.
     - The G-2 wording "no positive value demonstrated" is carried by the value-gate sentence. No further wording is added.
   - **Inconclusive:**
     - pattern: "inconclusive in [b]";
     - use it when neither the non-inferiority result nor the loss criterion holds, including the 3-draw cells. It also covers cells with ≥ 10 % run failures (D-027 §4);
     - the full label, "inconclusive (run failures: k)", goes in the tables, not in the abstract.
   - **Loss** (only under the D-023 O-3 harm criterion):
     - pattern: "worse in [c] ([x] %)";
     - [x] = the point estimate of the excess cost as a % of the no-control cost. If c > 1, give the range "x1–x2".
   - **Exceeds prediction:**
     - pattern: "better than predicted in [d] ([y] %, exploratory, audited)";
     - criterion: the 90 % CI of N3's gain over C⁻ lies entirely beyond +0.25 % of the no-control cost;
     - it is exploratory because F2 is a non-inferiority family only, with no confirmatory test of superiority;
     - "audited" means the D-019 audit (a)–(d) passed. If the audit failed, write "(… %, exploratory; audit failed)" instead.
   - **Violation-minutes:**
     - same classes, applied to the N3 VM test in F2;
     - zero-count clauses are deleted. If all cells are non-inferior, write: "Violation-minutes were non-inferior."
     - Never "0 violation-minutes".
4. **Droop sentence** (F4 B0−B1, D-026 §6, D-027 §6/§10)
   - Fill in the signed point estimates of B0 − B1:
     - [±x] is in % of the no-control cost;
     - [±v] is in violation-minutes per day (a % of B1 is undefined where B1 ≈ 0).
   - The parenthesis is the mandatory own-objective and local-information caveat in abstract form. The full D-027 §10 sentence goes in Results.
   - If an F4 droop test fails Holm, append "(not significant)" (+2 words; the count is still within 200).
5. **Wording**
   - Cells are always given as counts, never as lists, so the count holds.
   - If a fill ever exceeds 200 words, the only allowed cut is "on average" → "", and it applies only if the D-019 marginal-average wording appears in the first Results sentence.
6. **Mandatory parts, all kept:**
   - pre-specified gates;
   - the headline range with its CIs;
   - the 0.58 t-limit, marked marginal;
   - "controller-dependent";
   - the post hoc 0.52 % marked exploratory;
   - the non-identifiable 0.37 %;
   - the value-gate sentence.
7. **Banned-word check** (grep run on the template): no hit for KR-1 words (resilience, reconfiguration, restoration), "tie", "equivalence", "matched", "as well as", "at most", "no learner", "0 violation", "adds nothing" or "learners".
8. **Word counts by `wc -w`:**
   - all clauses: 198;
   - every cell non-inferior, all VM non-inferior: 172.
   - "Classical-information result" from D-024 is dropped. Its content now sits in the comparator phrase, since C⁻ includes droop and classical identifiers.
9. **Favours:**
   - **the null/honesty side.** Superiority can only be printed as exploratory. Losses and inconclusive cells get their own slots.
   - The comparator now includes adaptive arms and droop, which is harder on N3.
   - Counterweight: an audited "better than predicted" result is allowed into the abstract, so a positive result is not hidden.

## 2. B-25 — keep and disclose (no restriction)
1. **Ruling.** Keep the wider ranges:
   - δ_s − δ_db from 0.01;
   - γ_r from 0.05 /min.
   - A larger space can only lower B1's tuning objective, which makes the baseline harder to beat. Restricting it would favour our controller.
   - The admissibility screen still applies over the whole space (A3 §3).
2. **What the paper calls B1:**
   - "**tuned piecewise-linear local Volt/VAR droop**". Methods adds: "IEEE 1547-2018 Category B curve shape; tuning ranges include, and extend beyond, the Category B ranges as transcribed in Gupta et al. (2024) and the SunSpec/Sandia SVP list (steeper slopes, slower response); the standard itself was not consulted" (A3 §5 text).
   - "**IEEE 1547-type droop**" or "standard-compliant droop" may be used only if the tuned winner lies inside the transcribed ranges. A1 checks this when the winner is known and prints it in the table caption.
3. **Pre-specified secondary row, "B1-1547"**, fixed now, before any result:
   - **Selection:** the trial with the lowest J_tune among the **same 64 trials** that satisfy δ_s − δ_db ≥ 0.02 and γ_r ≥ 0.785 /min (and all other transcribed ranges). It is chosen on the tuning draws. There are no new trials.
   - **Use:** test-draw runs only if B1's winner is outside the ranges. Otherwise B1-1547 ≡ B1 and one footnote says so.
   - **Status:** descriptive, in Tab. S-ALL and in the droop paragraph. It belongs to no Holm family, so F4 stays at 20.
   - **Budget:** its test runs are charged to C. If C would exceed the 250 CPU-h cap, this row is dropped **before** any D-025 ladder step and the drop is disclosed.
   - **If no trial falls in the subspace**, write "no compliant trial among 64" and give no row. There is no re-tuning.
4. **Disclose once in Methods:** at a 1-min quasi-static tick, every compliant open-loop response time maps to γ_r ∈ [0.785, 1]. Sub-minute dynamics are not represented (A3 §2).
5. **Favours: droop**, i.e. the baseline, against our method. No counterweight is needed because the direction is conservative. B1-1547 favours neither side: it only makes the comparison against the standard visible.

## 3. Actions
- **A1:** replace the D-024 abstract with §1; write [n] into the template before the freeze; carry this ruling into Plan v2.9 as D-028.
- **A6:** add the B1-1547 selection rule to the B1 tuning schedule. Ranges are unchanged.
- **A3:** no action.

## 4. Addendum: droop stability screen and curve centre (D-028 §4; prompt 2026-12-23_droop_screen.md, read at 14:13 UTC, ruled at 14:13 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** the orchestrator's screen counts only (case33bw: old screen passes 61, new 56, 60 truly stable; MV-rural: 64/64/64). No tuned-B1 or learner outcome was seen.

### 4.1 Item 3: accept `admissible_adaptive`
- **Ruling.** It replaces the old screen for every B1 candidate with finite T_v. For T_v = ∞ the old screen stays; no failure of it was shown there.
- **Why.** The old screen let one truly unstable candidate in 64 through on case33bw (eigenvalue −1.075, reproduced). A certified-controller paper cannot have an uncertified baseline in its comparison.
- **Cost of the new screen.** It also rejects 4 candidates that are in fact stable on case33bw (56 passes against 60 stable).
- **Favours:** slightly our method, because it makes the droop's space smaller. The counterweight is the replacement rule in §4.3, which keeps droop at 64 evaluated trials.

### 4.2 Item 4: check every dead-band pattern in both screens
- **Ruling.** Accepted. It closes a gap in the proof.
- **Cost.** About 1.2 CPU-h, charged to C. That still fits within the 250 CPU-h cap.
- **Favours:** neither side.

### 4.3 Item 5: absolute curve centre, and treatment of rejected candidates
1. **Curve centre.** V_c ∈ [0.95, 1.05] p.u. absolute on both feeders, replacing v_ref ± 0.05.
   - On case33bw (v_ref = 1.0) the range does not change.
   - On MV-rural it removes 1.05–1.075 and adds 0.95–0.975 p.u.
   - This is the transcribed IEEE 1547 V_ref range (A3 §2). A centre above 1.05 p.u. sits outside the normal voltage band and serves no Volt/VAR purpose.
   - This differs from B-25, where slope and response extensions were kept, and the paper must disclose it in one Methods sentence.
   - Every B1 candidate now meets this condition, so it adds nothing to the B1-1547 filter.
   - **Favours:** neither side; the direction is not known.
2. **Rejected candidates: replaced, not lost.** One rule holds for every arm that has an admissibility screen:
   - candidates are drawn in Sobol order, with a fixed seed set before the freeze;
   - a candidate the screen rejects is skipped, and the next point in the sequence is taken;
   - this continues until the arm has its parity count of admissible trials (D-019: 32 for d ≤ 4, 64 for d 5–8);
   - at most 4× the parity count may be drawn (256 for B1). If that cap is reached, the arm runs with fewer trials and the shortfall is disclosed. D-022's all-trials-infeasible rule still applies;
   - every rejection is logged (A8), and the count is reported per arm and feeder in Tab. S-ALL.
   - "The same 64 trials" in §2.3 means these 64 admissible trials.
   - **Favours:** the baseline, because tuning parity is kept. Losing rejected candidates would have given droop fewer trials than D-019 allows.
