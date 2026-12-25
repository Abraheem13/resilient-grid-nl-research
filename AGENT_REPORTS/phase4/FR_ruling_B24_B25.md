# FR ruling: B-24 (new abstract) and B-25 (droop ranges outside IEEE 1547) — D-028
- **Date:** 2026-12-23. Prompt read at 14:08 UTC; ruling written at 14:12 UTC.
- **Status:** HOD status PENDING HOD APPROVAL. No git. I edited no other file.
- **Values seen:**
  - only the no-learning G2 values already in the D-024 abstract: 0.18–0.35 %, CIs, the t-limit 0.58, 0.52 % and 0.37 %;
  - A3_1547_ranges.md.
  - No learner outcome exists or was seen. Ruled blind.
- **Supersedes:** the abstract in FR_ruling_outcome_rules.md §9 (D-024). All other parts of D-024 stand.

## 1. B-24 — ruled abstract template
Template (amended by §5, §6, §8, §9 and §9.4), with every clause present. Its count is **199 words by `wc -w`** (200 with the failed-audit form): a placeholder counts as 1 word, and so does the number that replaces it.

> We benchmark adaptive sensitivity estimators feeding one fixed online-feedback-optimisation Volt/VAR controller, stability-certified on a sampled operating envelope, in PV-rich feeders. None of 15 feeder–regime cells passed both gates for adaptive estimation: identifiability and pre-specified value. Where topology changes were identifiable (33-bus), perfect sensitivity knowledge is worth on average 0.18–0.35 % of the no-control cost by weighting (95 % CIs within 0.03–0.48; t-interval 0.58, marginal; controller-dependent), mostly in one post-hoc configuration (0.52 %, exploratory); where value is larger (post-fault MV feeder, 0.37 %), changes are unidentifiable. Versus the best tuned non-oracle alternative (adaptive, droop included), our nested-learning estimator was non-inferior at 0.25 % of the no-control cost in [a] of 6 comparisons ([k] statistically worse), inconclusive in [b] ([f] with run failures), worse in [c] ([x] %; [c'] via violation-minutes), infeasible in [e]; [d] were unexpectedly better ([y] %; exploratory, audited). Violation-minutes: non-inferior in [m1] of [n_m], inconclusive in [m2], higher in [m3]. Where perfect knowledge is worth under 0.25 %, any estimator between baseline and oracle passes; the null rests on the value gate. Versus tuned local-voltage droop (not designed for this cost), the nominal-model controller changed cost [x1]–[x2] %; violation-minutes fell in [v] of [n_d], rose in [r].

### 1.1 Fill rules (amended by §5, §6, §8 and §9; where they conflict, the later section wins). Nothing may be added, so nothing is invented after the results.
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


## 5. Amendment: closing the D-028 gaps (D-028 §5; prompt 2026-12-23_FR_D028_gaps.md, read at 14:14 UTC, ruled at 14:15 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none new. No learner outcome exists.
- **Effect:** the abstract in §1 is replaced in place. Where this section conflicts with §1.1, this section wins.

### 5.1 "Unexpectedly better" is plan item 9, and nothing else
- **The §1.1 item 3 definition is withdrawn** (the 90 % CI beyond +0.25 %). One label has one definition, so the plan wins.
- **When a comparison counts in [d]:** item 9 is triggered by its **CI form**, under every procedure, through any of:
  - (i) the item-2 win pattern;
  - (ii) the 90 % CI of N3 − U1 lies below 0;
  - (iii) the 90 % CI of N3 − arm lies below 0 for every arm of C⁻.
- **What does not count:** a point estimate alone ("point estimate only, not significant"). It does not enter [d]. It still drives the audit and the escalation, as the plan says.
- **[y]:** the point estimate of N3's gain over the cell's F2 comparator C, in % of the no-control cost. If [d] > 1, give it as a range.
- **Audit wording:**
  - "audited" means the audit (a)–(d) passed;
  - if any audited comparison failed, write "exploratory; audit failed in [f]";
  - "triggered, not run" escalations are written "exploratory; not audited".
- The wording is "unexpectedly better", the plan's "unexpected finding". It is never called "confirmatory" or "win".
- **Favours:** the null. A single plan definition is stricter than an ad hoc one.

### 5.2 Counting comparisons, not cells
- **The unit is the F2 test.** There are 6 cost comparisons: 33-i, 33-ii, 33-iii, and MV-mix background, (ii) and (iii). There are also 6 violation-minute (VM) tests on the same slots.
- **[n] is therefore fixed at 6 now**, and the abstract says "6 comparisons". The roster is frozen (§A10.3), so there is nothing left to choose.
- There is no rule turning MV-mix's three outcomes into one. Every test is reported.
- **Cost classes are a partition, so [a] + [b] + [c] = 6:**
  - **[a] = T:** the TOST and the slot's VM non-inferiority both pass after Holm.
  - **[c] = loss (L):** under the D-023 O-3 harm criterion.
  - **[b] = everything else.** This includes "VM NI passed unadjusted, not after Holm" and run-failure cases (D-027 §4).
  - **[k] ⊆ [a]:** the O-2 flag.
- **[d] is an overlay, not a class.** A comparison that is T (or inconclusive) and also triggers item 9 is counted in its class **and** in [d]. The abstract therefore puts [d] in a separate clause ("[d] were unexpectedly better"). A loss cannot also trigger item 9.
- **Escalated cell:** the code comes from the F comparator, in the same F2 slot (plan §A6.3). The counts do not change.
- **VM classes are a partition, so [m1] + [m2] + [m3] = 6:**
  - **[m1]:** non-inferiority holds, upper 95 % limit ≤ +1 under every procedure, and it passes Holm in F2.
  - **[m3]:** harm, lower limit > +1 under every procedure.
  - **[m2]:** everything else.
  - The flag "statistically more violation-minutes than B0" goes in the tables only.
- **Favours:** neither side. It removes a free choice in both directions.

### 5.3 Gate sentence
- **New sentence:** "None of 15 feeder–regime cells passed both gates for adaptive estimation: identifiability and a pre-specified value gate."
- It is now about the cells, not about an estimator that was run.
- **Favours:** neither side; it is an accuracy fix.

### 5.4 Tuning-run failures (A8 question 1)
- **Learning or baseline arm:** a trial that ends in SOLVER_FAIL or CRASH after its one retry is **infeasible** (J_tune = +∞).
  - It counts toward the arm's parity count and is **not replaced**. Replacing it would make the number of evaluated trials depend on outcomes, whereas the §4.3 screen is applied before the run.
  - Each failure is logged.
  - The per-arm count is reported in Tab. S-ALL. If ≥ 10 % of an arm's trials fail, the arm is marked "tuning failures: k".
  - D-022's all-trials-infeasible rule still applies.
- **Reference arm, i.e. any arm that J_tune normalises against:** a failure **stops the tuning** of every arm that depends on it.
  - A code fix goes through the D-027 §5 bug-fix amendment procedure. The affected tuning is then rerun in full, with the same seeds.
  - There is no partial reuse.
- **Favours:** neither side. It is symmetric across arms; a fragile arm pays for its own failures.

### 5.5 J_tune family (i) mask (A8 question 2)
- **Confirmed.** Family (i) uses the ticks outside [t, max(end, t + W)) of every entry, the same mask as the MV-mix background endpoint. Tuning then targets what is evaluated.
- **A8 test:** a unit test asserts that both masks come from one function and are equal on a fixture with overlapping entries.
- **Favours:** neither side.

### 5.6 Word counts by `wc -w`
- All clauses present: 196.
- Every comparison non-inferior, with [d] = 0, VM "non-inferior in all 6": 172.
- The banned-word grep is rerun on the amended text: no hit.


## 6. Amendment: droop sentence, violation-minutes-only loss, false-T rate, gate wording (D-028 §6; prompt 2026-12-24_B0_score_day_table.md, read 2026-12-24 12:57 UTC, ruled at 12:59 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** A5_protocol_report.md §10 simulated rates (synthetic data only). No learner, B1 or B0 evaluation outcome.
- **Abstract:** replaced in place in §1.

### 6.1 Droop sentence: a range over the six F4 slots, nothing chosen
- **Slots.** The droop sentence reports the **six F4 B0−B1 slots**: 33-i, 33-ii, 33-iii, and MV-mix background, (ii) and (iii). That makes four cells and six endpoints, all frozen in the F4 roster (D-027 §3).
- **Cost, [x1]–[x2]:** the minimum and maximum of the six signed point estimates of B0 − B1. Each is on its slot's own endpoint, in % of the no-control cost. The range is printed as is, with no slot picked out. A negative value means the controller cost less than droop.
- **Violation-minutes:**
  - **[v]** = the number of the six slots where the B0 − B1 VM reduction is significant after Holm in F4 (95 % CI upper limit < 0 under every procedure);
  - **[r]** = the same count for a significant increase;
  - write "fell in none" if v = 0, and delete ", rose in [r]" if r = 0.
  - This avoids a pooled number: the VM units differ by slot (per event, per revisit, per day), and droop's VM is ≈ 0 in 33-ii.
- **Other metrics.** VI and the per-slot values with CIs go in Results and Tab. S-ALL only.
- **Superseded:** the §1.1 item 4 "[±x] / [±v]" fill rule.
- **Favours:** neither side. A range hides no unfavourable slot.

### 6.2 A loss through violation-minutes alone
- **[c]** counts every slot coded L, whatever triggers it.
- **[c'] ⊆ [c]** counts the slots coded L through VM harm alone, i.e. cost harm not shown. These slots also enter [m3].
- **[x]** is the range of the cost point estimates over the cost-harm losses only ([c] − [c']). A VM-only slot's cost value never enters [x].
- **Wording:**
  - c' = 0: delete "; [c'] via violation-minutes";
  - c' = c: write "worse in [c] (via violation-minutes)".
- **Favours:** neither side. It stops a VM-only loss from showing as a small or negative cost "loss".

### 6.3 False-T rate of 0.060 in the 3-draw windows: accepted and disclosed
- **The rate.**
  - At draw SD 0.10 the simulated false-T rate is 0.060 (Monte-Carlo SE 0.011). That is within 1 SE of the nominal 0.05.
  - The 5-draw windows and the 3-draw whole runs show 0.052.
  - The procedure is not changed. Changing it now would be a choice made with the simulated rates known, and no learner outcome bears on it.
- **Disclosure, which is the counterweight to a slightly null-favouring T:**
  - Methods/Supplement prints the full A5 §10 rate table: false T, false L, false NI, and the true-null T/inconclusive split for each cell type and draw SD.
  - Each T row in a 3-draw cell prints the cell's measured draw SD, plus the simulated false-T rate at the nearest simulated SD.
  - The 0.55–0.56 inconclusive rate under a true null at SD 0.10 is stated beside the inconclusive count.
- **Favours:** the null, slightly, since a false T supports the null. Disclosure is the counterweight.

### 6.4 Gate sentence everywhere
- **One wording for the paper.** §5.3 applies to the §A1 principal-finding sentence (D-019 headline), to the long-form template and to the Conclusions.
- **Long form:** "none of 15 feeder–regime cells passed both gates for adaptive sensitivity estimation: the identifiability gate and the pre-specified value-of-information gate (rule fixed before the values were computed)."
- "Did adaptive sensitivity estimation pass" is withdrawn wherever it appears.
- **Favours:** neither side; it is an accuracy fix.

### 6.5 Word counts by `wc -w`
- All clauses present: 199.
- Every comparison non-inferior, with [d] = [c] = 0, VM "non-inferior in all 6", r = 0: 169.
- Banned-word grep: no hit.

## 7. Tab. S-ALL readings (D-028 §7; A5_protocol_report.md §11 "Readings to confirm"; prompt read 2026-12-24 13:06 UTC, ruled at 13:06 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none. The table is descriptive only, and no code depends on this section.

1. **CI procedures: confirmed.**
   - Per-window and per-run secondary metrics use each cell's own primary procedures:
     - 5-draw cells: hier_boot + draw_t;
     - 3-draw cells: two_stage + draw_t.
   - Per-day metrics of whole-run cells use the cell's block set: 7- and 28-day blocks + draw_t.
   - A "best" mark needs every procedure (plan item 3a).
   - Exact budget metrics (S, U, mult-adds) are ranked exactly, with no CI. The CPU median keeps the 10 % joint-best rule.
2. **Draws without data: confirmed, with additions.**
   - A draw is dropped per column, and every cell prints "n of N draws".
   - Paired CIs use only the draws common to both arms.
   - A column is marked only if every non-reference arm has the same draw set and n ≥ 3. Otherwise the column is printed with no mark, with the note "unmarked: unequal or < 3 draws".
3. **Unmarked columns: confirmed.**
   - p99 wall time, T_ε censored fraction, box-change minutes (n_box) and D4 are reported but never marked.
   - The p99 wall time has a direction, but there is one timing measurement per arm and no CI, so it stays unmarked.
4. **Favours:** neither side. These are descriptive rules, fixed before any outcome.


## 8. A10 recheck: missing rules (D-028 §8; prompt 2026-12-24_A10_recheck_fixes.md; evidence A10_recheck.md §2; ruled 2026-12-24 20:08 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** A10's synthetic-world logs only (dropfail, comphalf, allinc, compfail, lostcell). No learner, B0 or B1 evaluation outcome.
- **Abstract:** replaced in place in §1. It is 200 words by `wc -w` with every clause, and 167 with all clauses non-inferior and no failures. The banned-word grep finds nothing.
- **Abstract changes:**
  - "([f] failed runs)" is added after [b];
  - droop is shown as "fell in [v] of [n_d]";
  - "local voltage only;" is folded into "local-voltage droop" (the caveat is kept);
  - "post-hoc" is hyphenated.
- **Ranges:** every range placeholder ([x], [y], [x1]–[x2]) is written as one token with an en dash and no spaces.
- **Failure-rule slot:** "Failure-rule slot" below means a slot coded "inconclusive (run failures)" under D-027 §4 (≥ 10 % of runs failed, in either arm of the contrast).

### 8.1 N-2: failed slots never give a number (A5 first)
- **Droop clause:**
  - A failure-rule B0 − B1 slot never enters [x1], [x2], [v] or [r].
  - **[n_d]** = the number of the six slots left; [x1]–[x2] is the range over those slots only.
  - If n_d = 0, the whole clause after "cost)," reads: "the droop comparison failed (run failures)."
- **Learner clause:** a failure-rule slot never enters [x] or [y].
- **Code:**
  - `droop_clause` and `abstract_counts` **raise** on a void interval;
  - a void interval must never be formatted as a number. "+0.00 %" for a failed slot is a defect, not a value.
- **Favours:** neither side.

### 8.2 N-3: a failure-rule slot never enters [d]
- **Ruling.** The slot stays in [b] and is counted in [f]. Its point estimate still triggers the audit and the escalation, as the plan says. The CI-form item-9 result on the surviving draws is printed in Results as "item 9 on k of N draws; slot under the failure rule; not counted".
- **Why.** The failure rule voids a T, so it must also void a "better". An asymmetric rule would let partial data count only in the favourable direction.
- **Favours:** the null, the stricter direction. The audit and escalation still run, so a real gain is not lost.

### 8.3 N-4: "measured draw SD"
- **Definition.**
  - Take the row's own contrast (N3 − comparator, on the row's own endpoint), compute its paired estimate in each draw (per-window mean, % of the no-control cost), and take the sample SD over the draws used (n − 1 denominator).
  - This is the same quantity and scale as A5's simulated draw SD.
- **Rate printed.** The simulated false-T rate at the nearest simulated SD in {0, 0.02, 0.05, 0.10}, ties going up. Above 0.10, print "outside the simulated range".
- **Scope.** Printed on **every T row**, in 5-draw cells as well as 3-draw cells, since A5 simulated both. This extends §6.3.
- **Code.** Implemented in `Analysis.contrast`, reading `statistics.simulated_rates`.
- **Favours:** neither side (disclosure only).

### 8.4 N-5: grammar follows the rules
- **(a) VM, all non-inferior:** the sentence reads "Violation-minutes were non-inferior in all 6." This is the §5.6 form, and it replaces the §1.1 item 3 "were non-inferior." The code follows it.
- **(b) Singular forms:**
  - "1 was unexpectedly better" when d = 1;
  - the same for [c'] = 1 ("1 via violation-minutes", no verb change needed).
- **Favours:** neither side.

### 8.5 N-6: "in all 6" is not used when d > 0
- **Ruling.** When [d] > 0, every count is written "[n] of 6", never "all 6". For example: "inconclusive in 6 of 6; 1 was unexpectedly better".
- No separate W class is created:
  - the cost classes stay a partition of non-inferiority outcomes;
  - [d] is the item-9 overlay (§5.2);
  - a gain beyond the margin fails the TOST by construction, so it is "inconclusive" for non-inferiority.
- **Results.** Results states this in one sentence beside the cell: "inconclusive for non-inferiority because the gain lies beyond the margin".
- **Favours:** neither side; it removes an apparent contradiction.

### 8.6 N-7: run failures named in the abstract
- **[f] ⊆ [b]** = the number of failure-rule slots. They are written "inconclusive in [b] ([f] failed runs)". The parenthesis is deleted if f = 0.
- **Results** names whose runs failed:
  - N3, the comparator, or both;
  - "cell lost" when a whole cell failed;
  - and that there is no fall-back comparator.
- The VM slots follow the same rule: a failure-rule VM slot goes into [m2], and Results names it.
- **Favours:** the null/honesty side. A failure is not allowed to read as an inconclusive measurement.

### 8.7 N-12: long-form template, confirmatory and droop sentences (ruled text)
**Confirmatory sentences** (replace the long form's sentence from "In the confirmatory tests" to "[mechanism ablation result]"):

> "In the confirmatory tests (12 pre-specified tests, Holm-adjusted), across [N] closed-loop years, versus the best tuned non-oracle method, adaptive estimators and droop included, our nested-learning estimator was non-inferior at 0.25 % of the no-control cost in [a] of 6 comparisons ([k] statistically worse, within the margin), inconclusive in [b] ([f] through run failures), worse in [c] ([x] % of the no-control cost; [c'] through violation-minutes alone), and without a feasible configuration in tuning in [e]. Violation-minutes were non-inferior in [m1] of [n_m], inconclusive in [m2] and higher in [m3]. Outside the confirmatory tests, [d] [was/were] unexpectedly better than predicted ([y] % of the no-control cost, unadjusted 90 % CI [l–u]; exploratory; audit [passed / failed / not run]). In the mechanism ablation (4 pre-specified tests, Holm-adjusted, not confirmatory), [g] of 4 differences were significant."

- **Fill rules:** the same as the abstract (§5, §6, §8.1–§8.6). Zero-count clauses are deleted, and "of 6" applies when d > 0.
- **[g]:** the number of F3 tests whose p < 0.05 after Holm.

**Droop sentences** (replace the long form's sentence from "Versus tuned local droop" to "against the nominal model."):

> "Versus tuned local-voltage droop (a piecewise-linear Volt/VAR curve that uses only local voltage and is not designed to minimise this cost; its tuning ranges include and extend beyond the IEEE 1547-2018 Category B ranges as transcribed), the nominal-model controller changed cost by [x1]–[x2] % of the no-control cost over [n_d] of 6 comparisons, with significantly fewer violation-minutes in [v] and more in [r] after Holm; [B1-1547 clause]. A topology-aware identifier changed cost by [±z] % against the nominal model in the 33-bus recurring-switching cell (95 % CI [l–u]; [significant / not significant] after Holm)."

- **B1-1547 clause:** exactly one of:
  - "the best droop within the standard's ranges was the same configuration";
  - "the best droop within the standard's ranges gave [x1']–[x2'] % (descriptive)";
  - "no tuning trial lay within the standard's ranges";
  - "the best droop within the standard's ranges was not run (wall time)".
- **Failures:** if n_d = 0, the first sentence ends at "cost)," and continues "the droop comparison failed (run failures)".
- **[±z]:** the F4 B6 − B0 point estimate in 33-ii.
- **Favours:** neither side. Everything is a placeholder, with no adjectives chosen afterwards.

### 8.8 N-11: "pre-registered" versus "pre-specified (hash-recorded)"
Both wordings are prepared now. **Default, used unless a public time stamp exists before the first evaluation run:**
- "pre-specified (hash-recorded)" everywhere.
- Long-form opening: "We report a gated benchmark, with the learner evaluation pre-specified and hash-recorded after the value gate had been computed, …".
- Methods adds: "the hashes are recorded internally and were not publicly time-stamped."

**With a public deposit** (SHA256SUMS on OSF or Zenodo at the freeze, before any evaluation run):
- "pre-registered (public time stamp [DOI], after the value gate was computed)".

**Not decided here.** The deposit is an outbound publication, which needs the **user's own go-ahead**. FR does not authorise it; the coordinator must ask the user. Whichever wording is chosen, the "after the value gate had been computed" qualifier stays.

**Favours:** honesty. The weaker word is the default.

### 8.9 Ladder: B1-1547 is protected outside the cap
- **Change to §2.3.** B1-1547 is no longer the first item dropped when C > 250. It moves **outside the cap**, funded like the audit seeds:
  - it runs after the core, the escalations and the audits;
  - it is included in the KR-6 wall-time projection.
- **If the projection fails**, it is the first item not run, written "not run (wall time)" (§8.7).
- **Why.** Neither alternative is acceptable:
  - dropping it first hides the in-standard comparison a reviewer will ask for;
  - protecting it inside the cap would let a descriptive row push a D-025 ladder step (MV months or seeds) onto the confirmatory analysis.
- **Cost.**
  - Its runs exist only if B1's winner lies outside the ranges.
  - B1 has no OFO, so its runs are cheap. A8 costs them at the checkpoint.
- **D-025:** the ladder order is otherwise unchanged.
- **Favours:** the baseline (droop) and the reviewer, against our method. The confirmatory analysis is not touched.

### 8.10 A7 N-1: "statistically worse" needs every procedure (ruled 20:09 UTC; A7_recheck.md §2 read)
- **Ruling.** The flag counted in the abstract's [k], and in the long form's "statistically worse, within the margin", needs **every procedure**. The fix is A7's: `c.worse = code == "T" and all(p == "T*" for p in raw)`. This follows D-027 item 1: every claim needs every procedure, and "unexpectedly better" already does.
- **Why.** In A7's known-truth null worlds (arm × draw SD 0.02), the single-procedure flag fires on 12 % of comparisons, and 16 of 30 studies print k ≥ 1. With every procedure required, the rate is 2.8 %, close to the nominal one-sided 2.5 %. A flag that is wrong in most null worlds is not conservative; it is miscalibrated.
- **Direction.** This lowers k, so it **favours our method**. The counterweights:
  1. **Table row.** Every T row prints how many procedures show the flag: "worse under [j] of [J] procedures".
  2. **Long form, beside [k]:** "([k] statistically worse, within the margin, under every procedure; [k'] under at least one)". Here [k'] ⊇ [k] is the single-procedure count. The abstract keeps [k] only, for the word limit, and Results repeats [k'].
  3. **Methods** states the change, its date (before the freeze) and its direction ("lowers the count of flagged deficits"). It also states A7's 12 % against 2.8 % null rates.
  4. **A5** reruns the rate table with the new flag, and adds the flag rate under both rules.
- **Correction.** The flag's CI level is the plan's: **95 %** CI excludes 0 against N3, with the 90 % CI inside the margin (§A10.2 O-2). My §1.1 item 3 and §5.2 "90 % CI excludes 0" was a mistranscription. A1 corrects plan l. 584.

### 8.11 A7 N-2: B1-1547 evaluation rows
- **Rows.** Generated by a frozen `matrix.b1_1547_rows(record)`, and only if `winner_inside_1547` is False:
  - the B1 rows of **every core cell**: 33-i, 33-ii, 33-iii and MV-mix, all endpoints;
  - the same draws, seeds and MV months as B1, so they are paired;
  - none in escalated cells.
- **Cost.** 3.6 CPU-h, **charged to C**. A7 shows C at ≈ 204–213, within 250.
- **This refines §8.9.** B1-1547 goes outside the cap only if C would otherwise exceed 250, and then it runs last under KR-6. It is never dropped while KR-6 holds.
- **Analysis.**
  - It is a descriptive column in Tab. S-ALL.
  - The droop paragraph gives B0 − B1-1547 with 95 % CIs, outside every Holm family, labelled descriptive.
  - Its value fills the §8.7 B1-1547 clause.
- **Favours:** the baseline and the reviewer.

### 8.12 A7 N-4: comparator ranking asymmetry
- **The rule is unchanged.** The comparator is chosen on the tuning draws (§A10.2 item 5). A tuned arm's score is the best of 32–64 trials on the same draws, so it is optimistic, while B0 has a single run. This can select a comparator that is weaker on fresh draws, which **slightly favours N3**.
- **Counterweights:**
  1. Beside each F2 row, print the evaluation-draw rank of every C⁻ arm (descriptive).
  2. If the best C⁻ arm on the evaluation draws is not the frozen comparator, print beside the F2 row N3's contrast against that arm (point estimate and 95 % CI, every procedure), labelled "comparator chosen on evaluation draws; descriptive, not the pre-specified test". The code is still taken from the frozen comparator.
  3. Methods (§A13 item 9) discloses the asymmetry and its direction.
- **Favours:** the counterweights favour the null; the unchanged rule slightly favours N3. On balance, the comparison is the strongest honest one.


## 9. Infeasible arms and A5 §13.6 confirmations (D-028 §9; prompt 2026-12-24_analyse_gaps.md, read 20:50 UTC; ruled 2026-12-24 20:52 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none new. No learner, B0 or B1 evaluation outcome exists.
- **Abstract:** replaced in place in §1.
  - All clauses, including the new [e]: **200 words** by `wc -w`.
  - Banned-word grep: no hit.
- **Changes:**
  - "infeasible in [e]" added;
  - "([f] with run failures)", which reads correctly for every f;
  - "Violation-minutes: non-inferior in [m1] of [n_m]";
  - "non-oracle alternative (adaptive, droop included)";
  - "; the null rests";
  - "95 % CIs 0.03–0.48".
- **The mandatory sentence** keeps its content: "any estimator between baseline and oracle passes; the null rests on the value gate".

### 9.1 N3 itself has no feasible configuration (D-022 extended)
**Which slots.** D-022 §1.4 applies per feeder: every trial infeasible (KR-5 event, ESTIMATOR_FAIL, or a §5.4 run failure). N3's F2 slots on that feeder are then affected: 33-bus means 33-i, 33-ii and 33-iii; MV-rural means the three MV-mix slots.

**F2 and Holm:**
- the slots are **kept**, with **p = 1** for both the cost and the VM test;
- the family size stays 12, as pre-specified, so the Holm steps of the other tests do not change;
- the code is **"no feasible configuration" (NF)**, a class of its own: not T, not L, not inconclusive;
- the study-level intersection–union statement is not made;
- item 9 and the escalation cannot fire on an NF slot.

**Abstract:**
- cost partition: [a] + [b] + [c] + **[e]** = 6, where [e] = the NF slots, written "infeasible in [e]" (deleted if e = 0);
- violation-minutes: counted over **[n_m] = 6 − e** slots, written "of [n_m]";
- [x], [y] and [d] never include an NF slot.

**Results** states: "our nested-learning estimator had no feasible configuration on [feeder] in tuning ([reason counts])". This is **reported as a failure of the method**, never as a null or a tie.

**Favours: the null (against N3).** A tuning failure of our method is shown in the abstract and is not hidden in "inconclusive".

### 9.2 A baseline has no feasible configuration (F3–F5)
**Holm.** The slot is **kept**, with **p = 1**. The family size is unchanged, and the slot is printed "no feasible configuration".

**F4 droop slots:**
- an NF B1 slot is treated like a failure-rule slot (§8.1): it never enters [x1], [x2], [v] or [r], and [n_d] counts only the slots with data;
- if n_d = 0, the clause reads "the droop comparison failed (no feasible droop configuration)".

**F3:** the long form writes "[g] of 4 differences were significant ([e3] not run: no feasible configuration)".

**F5:** the arm's VM NI slot is printed "no feasible configuration".

**Comparator.** An NF arm is already excluded from the comparator choice (D-022). B0 is untuned and is always available.

**Favours:** neither side. It is pre-specified and keeps the families fixed.

### 9.3 A5 §13.6 confirmations
1. **N1-c, MV-mix escalation: confirmed.** The escalation runs if **any** of the three MV-mix slots meets the point form. This is the stricter direction: more checks against N3. **Favours the null.**
2. **§8-a, singular form: replaced.**
   - The abstract wording is now "([f] with run failures)", which needs no singular, and [f] counts comparisons, not runs.
   - The long form keeps "([f] through run failures)".
   - **Favours:** neither side.
3. **§8-b: confirmed.** With v = 0 the clause reads "fell in none of [n_d]". **Favours:** neither side.
4. **§8-c: confirmed.**
   - "[n] of 6", or "of [n_m]" for VM, is used for every count when d > 0, including the VM sentence.
   - "all 6" or "all [n_m]" is used only when d = 0 and one class covers every slot.
   - **Favours:** neither side.
5. **§8-d: wording changed to match §8.7.** If every B1-1547 slot falls under the failure rule, the long-form clause reads "the best droop within the standard's ranges failed (run failures)". **Favours:** neither side.
6. **§8-e: confirmed, and made per feeder.**
   - With mixed statuses, the long-form clause is given per feeder, for example: "on the 33-bus feeder the best droop within the standard's ranges was the same configuration; on the MV feeder it gave [x1']–[x2'] % (descriptive)".
   - [x1']–[x2'] covers only the slots with B1-1547 rows.
   - **Favours:** neither side.
7. **N10-a: confirmed.** BCa is reported for window cells only. For the day-level block bootstrap of 33-i and the MV-mix background it is not defined (no jackknife), and Methods says so. A1 writes "BCa reported for window cells". **Favours:** neither side.
8. **[f_a] for failed audits: confirmed.**
   - The abstract form is "([y] %; exploratory; [f_a] failed audit)". It replaces "audited" when f_a > 0, and §5.1's "audit failed in [f]" is withdrawn.
   - That form is 2 words longer, and it is the only fill that can pass 200 words. In that case the §1.1 item 5 cut ("on average" deleted) applies.
   - The first Results sentence must therefore always carry the D-019 marginal-average wording. That is now mandatory, not conditional.
   - **Favours:** the null. A failed audit is printed in the abstract.

### 9.4 Word cuts revisited (coordinator's objection; ruled 20:53 UTC)
**Agreed:**
- **"within" returns:** "95 % CIs within 0.03–0.48". This is the envelope of the weighting CIs, not one interval.
- **"on average" is never cut.** The §1.1 item 5 fallback cut and the §9.3 item 8 fallback are **deleted**. The D-019 marginal-average wording in Results stays mandatory regardless.
- **"in PV-rich feeders"** replaces "in PV-rich distribution networks". The title and keyword slot 10 still carry "PV-rich distribution networks" (KR-1), so nothing is lost.

**Not agreed: "non-inferior at a 0.25 % margin".**
- The plan fixes the label for all prose, **the abstract named**: §A10.2 item 3 margin wording; item 10 (1); the banned/required list. The label is "non-inferiority at 0.25 % of the no-control cost".
- A reader who skims the abstract must see the basis at the claim itself. "A 0.25 % margin" invites reading it as 0.25 % of the controlled cost or of the gap.
- **Replacements used instead:**
  - "(post-fault MV feeder, 0.37 %)" for "(MV feeder after faults, 0.37 %)". The same meaning, −1 word, and the KR-1 grep is clean.
  - Failed-audit form "([y] %; exploratory; [f_a] audit-failed)": +1 word instead of +2.

**Count, checked by `wc -w`:**
- all clauses: 199;
- with the failed-audit form: 200;
- banned-word grep: no hit.
- No fallback cut exists any more: every fill fits within 200.

**Favours:** neither side. The label is kept, which is the stricter reading of the plan.

### 9.5 The long form carries [e] (A1 question; ruled 20:57 UTC)
- **Agreed.** The §8.7 confirmatory paragraph is edited in place. It now reads "…, worse in [c] (…), and without a feasible configuration in tuning in [e]", and the violation-minutes are counted "of [n_m]".
- **The §9.1 rules apply unchanged:**
  - [a] + [b] + [c] + [e] = 6, and n_m = 6 − e;
  - the [e] clause is deleted if e = 0;
  - "of 6" or "of [n_m]" is used when d > 0.
- **Favours:** the null. Our method's tuning failure is shown in the long form as well.

### 9.6 Three rare fills (A5 §14.6; ruled 2026-12-25 10:12 UTC)
1. **Droop clause, no slot left for both reasons: confirmed.** It reads "the droop comparison failed (run failures; no feasible droop configuration)". It replaces the whole clause after "cost),", so it is shorter than the full clause. **Favours:** neither side.
2. **Audit status of the [d] gains:** exactly one of the following forms is printed (counts by `wc -w`):

   | Case | Printed form | Words (abstract, all clauses) |
   |---|---|---|
   | all passed | "exploratory, audited" | 199 |
   | none ran (audit not run, e.g. "triggered, not run") | "exploratory, not audited" | 200 |
   | all failed | "exploratory; [f_a] audit-failed" | 200 |
   | any mixture of passed, failed and not run | "exploratory; [p_a]/[d] audit-passed" | 200 |

   - [p_a]/[d] is a single token.
   - A mixture therefore always shows that not every gain passed, and an audit that never ran cannot go unmentioned.
   - Results gives the split by gain: passed, failed, not run, with the reason.
   - **Favours:** the null. A gain that did not pass an audit is never printed as "audited".
3. **No violation-minute slot left** (N3 infeasible on both feeders, n_m = 0): **confirmed.** The sentence reads "Violation-minutes: not tested (no feasible configuration)." The cost clause then reads "infeasible in all 6" by §9.1. **Favours:** the null, as in §9.1.

### 9.7 Audit parts (b) and (d) as computed (A5 §15.4; ruled 2026-12-25 11:39 UTC)
1. **15-a, part (d): changed. The stricter tolerance applies.**
   - **The tolerance.** h = the **smaller** of two 95 % CI half-widths:
     - (i) the plan's "U1's 95 % CI half-width", read as A5 does, from the CI of B_nc − U1 on the cell's primary endpoint;
     - (ii) the half-width of the **paired** 95 % CI of N3 − U1.
   - **Each procedure.** Both half-widths are computed under every procedure, and the smallest value over all of them is used.
   - **The test.** Part (d) **fails** if the point estimate of N3 − U1 is < −h. The point estimate is the plan's audit form, which A5 reads correctly.
   - **Why.**
     - Interval (i) also carries the window-to-window spread of the whole control benefit, which cancels in a paired contrast. Used alone, it would almost never fail (d), even when N3 clearly beats the oracle bank. Catching that case is the purpose of (d): it signals a leak or a bug.
     - Taking the minimum keeps the plan's words as an upper bound on the tolerance and adds the paired one.
   - **Timing.** This change is made before any outcome exists. Methods discloses it with its date and direction.
   - **Favours: the null (against our method).** Part (d) gets stricter, so an unexpected gain passes the audit less easily.
2. **15-b: confirmed.**
   - A missing arms table gives "not run".
   - A table that is present but has empty S or U for a C⁻ arm with an estimator gives **"failed"** ("flags not reportable", with the arm named).
   - **Favours:** the null. Missing data cannot pass an audit.
3. **15-c: confirmed.** Part (b) flags the cell's whole comparator set (C⁻, or F⁻ when escalated), not only the selected comparator, because trigger (iii) is a claim against all of C⁻. **Favours:** the null, the stricter reading.
4. **15-d:** this is for A6. FR has no objection to a tolerance of 1e-9, provided budget.table and the audit use the same one. **Favours:** neither side.

### 9.8 S-T ranking and descriptive outputs (prompt 2026-12-25_last_gaps.md; ruled 2026-12-25 11:51 UTC)
1. **S-T top-j (§A7 item 11): the proposal is confirmed.**
   - **Ranking.** Trials are ranked by J_tune, ascending. Ties go to the lower trial number, which is the Sobol order and does not depend on outcomes.
   - **Which trials.** Only trials with a finite J_tune are ranked. If there are fewer than j = 4 such trials, the table has fewer rows and prints "[k] finite of [T] trials".
   - **Use.** S-T is reported only. It never changes a winner, a comparator or a code.
   - **Favours:** neither side.
2. **Descriptive outputs: confirmed.** The safety pair (projected against unprojected B2 and N3 in 33-ii, draws 0–2), S2 and S3 (plan §A6.3), and S-T are:
   - descriptive only;
   - outside every Holm family;
   - never part of a code, and never in the abstract.

   **One reservation.** Any certificate breach or sustained oscillation in a *projected* arm is still a KR-5 event under its own rule. It is reported in Results and in the H1(a) text whatever this section says.

   **Favours:** neither side.

### 9.9 S-T score and S3 probe cost (descriptive outputs only; ruled 2026-12-25 16:43 UTC)
1. **S-T score: confirmed** (A8_wave2_report.md §20.3, O-20a).
   - The 90-day S-T episode has one draw. It is scored by that draw's J_tune term, (1/3)(m_ii + m_iii + m_i) + w_v · VM / 90, with the same equal family weights and w_v as D-022.
   - A final failure, i.e. a failure after the one retry (§5.4), scores **+∞**. Such a trial **ranks last in the S-T ranking and is shown as failed** (corrected 2026-12-25 16:44 UTC). The §9.8 selection on the tuning draws happens before any S-T run exists, so leaving the trial out would hide the instability that S-T is meant to show. This matches A5's tested code (`secondary_t`).
   - The table caption states that the score rests on one draw and has no CI.
   - **Favours:** neither side.
2. **S3 probe cost: the split is dropped.**
   - Only the total probe cost is reported: dithered with the 0.90 box against undithered with the full box, on the same draws.
   - The split into headroom and excitation cannot be identified from these runs (A5 §16.6, 16-b), so it is withdrawn. There is no new run.
   - Methods says: "the probe cost combines the headroom and excitation effects; the runs do not identify the split".
   - The plan text promising the split is corrected by A1.
   - **Favours:** neither side. No unidentified number is printed.

### 9.10 Sustained-oscillation detector (A6_tuning_schedules.md §10; oscillation.py; ruled 2026-12-25 16:50 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:**
  - A6's synthetic-loop counts;
  - the draw-2000 count (n_osc = 0 in 14 non-learning year-runs, highest R²max 0.677).
  - No learner outcome, and no cost or voltage field.

#### 1. The definition is adopted unchanged
- **Rule.** W = 30 increments of the dither-free set-point. An oscillation tick needs all three of:
  - E ≥ W·m·(10⁻⁴ Q̄)²;
  - r̂ ≥ 0.97;
  - R²max ≥ 0.7 over periods of 2–6 ticks.
- **Events** are maximal runs of such ticks. A non-finite fit gives r̂ = 0.
- **Why it can be adopted:**
  - the thresholds were fixed on synthetic loops only, before any draw-2000 trace was read;
  - every unstable synthetic loop is caught;
  - the sweep shows that no setting removes ringing without losing much of the unstable signal.
- **Name in the paper:** "sustained coherent set-point oscillation observed". It covers instability and ringing within about 20 % of the gain limit. It is **never** called "instability" or "certificate breach".
- **Methods must disclose:**
  - the ringing coverage (|λ| ≳ 0.8);
  - the blind spot: a loss of stability at an angle below π/3 is a slow divergence to the box, not detected by n_osc;
  - the thresholds were fixed before any draw-2000 trace was read.
- **P6 is split into two columns:**
  - **n_br:** ticks with X̃ ∉ 𝓗 after projection;
  - **n_osc:** events, plus n_osc_ticks.
  - The plan's "non-contraction ≥ 30 ticks" is operationalised by n_osc. A1 corrects P6.
- **Tuning (plan item 6, "trials with a KR-5 event are infeasible").** n_osc > 0 in a tuning trial makes it infeasible, **for every arm alike**, droop included. An operator would not deploy a setting that rings near its limit.
  - Effect: some high-gain configurations are removed from every arm's space.
  - **Favours:** neither side (symmetric). Disclosed with the per-arm count of such trials.
- **Favours (definition):** the null / safety-cautious side. The detector flags more than true instability, so it errs against any arm, ours included.

#### 2. What n_osc > 0 in a projected arm means: the proposal, with a stricter H1(a)
- **Always reported and audited.** Every event in a projected arm (N3, B2, the other certified arms) is printed with:
  - arm, cell, draw and event ticks;
  - its R²max and r̂.
- **The audit**, for each event:
  - (i) the estimated spectral radius of the linearised closed-loop increment map, from the logged estimate X̃ and the frozen step at the event ticks;
  - (ii) a 120-tick re-fit of r̂ on the logged q_c.
- **Ringing, not instability.** An event with n_br = 0 does **not by itself** contradict the certificate: a contraction with |λ| < 1 can ring.
- **KR-5 fires if:**
  - n_br > 0; **or**
  - the audit finds a spectral radius ≥ 1 (unstable), **or** an r̂ re-fit ≥ 1.
  - In that case KR-5 applies as pre-registered.
  - An event whose audit finds both values < 1 is "ringing near the gain limit, certificate not contradicted".
- **H1(a) keeps the plan's wording: "no run shows a certificate breach or sustained oscillation".** Therefore:
  - **H1(a) holds** only if n_br = 0 **and** n_osc = 0 in every projected run.
  - **If n_br = 0 and n_osc > 0, H1(a) is "not shown".** It is written with both counts: "no certificate breach (n_br = 0); sustained coherent set-point oscillation observed in [n] runs ([t] ticks); audit: [ringing / unstable] ([counts])".
  - H1(a) is never "holds" while an event stands.
- **Favours:**
  - the proposal that an event does not by itself contradict the certificate **favours our method**;
  - the counterweights favour the null: H1(a) stays strict, every event is audited, and KR-5 fires on an audited instability.
- **Abstract.** The abstract says "stability-certified on a sampled operating envelope". It is unaffected unless KR-5 fires. If KR-5 fires, FR rules on the abstract before the next step.

### 9.11 A5 §17.5 confirmations (ruled 2026-12-25 17:02 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none. The confirmations are of rules only.

1. **17-a: confirmed.** Three categories are printed, each with its count when non-zero, in the order ringing, unstable, not audited.
   - A "not audited" event is never read as ringing.
   - With such an event, H1(a) stays "not shown". Results says that the certificate status of that event is unknown.
   - **Favours:** the null.
2. **17-b: confirmed.** The increment map is computed without the box. Masking would make a box-held unstable loop look stable. This is stricter. **Favours:** the null (against our method).
3. **17-d: confirmed.**
   - A certificate breach (CERT_BREACH) in a tuning or S-T run fires KR-5 wherever it occurs.
   - H1(a) counts evaluation runs only. Tuning trials made infeasible by n_osc are disclosed by count per arm (§9.10).
   - **Favours:** neither side.
4. **17-e and the excerpt limit: confirmed.**
   - The 120-tick re-fit uses the 120 ticks of q_c that end at the last event tick inside the excerpt.
   - An excerpt covers at most 120 ticks after the event starts. For a longer event the printed audit says "first 120 ticks audited".
   - **17-f** (per-tick maximum of the spectral radius as a lower bound on joint growth; (ii) measures the realised growth) is accepted and disclosed in Methods.
   - **Favours:** neither side.
5. **Coverage condition for "holds": confirmed.**
   - H1(a) "holds" needs an n_osc value in **every** projected evaluation run with status OK.
   - Runs that failed are named by number in the H1(a) sentence.
   - A missing n_osc value in an OK run means "not shown".
   - **Favours:** the null. Missing data cannot support a safety claim.

### 9.12 Diagnostics D1–D3 (A7_confirmation.md §3, D-1; ruled 2026-12-25 17:06 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none.

1. **The proposal is confirmed.**
   - **D1** (estimator probe E_{e,j}, for both X̂ᴸ and X̃, with the per-arm compression ratio) and **D2** (BWT_X, FWT_X) are kept as planned.
   - Their inputs are stored per run: X̂ᴸ and X̃ at the end of every visit, a few kB.
   - **D3** is reduced to λ_min and λ_max per hour. The IV error and the dither signature are dropped.
   - The §A9 table marks D3's dropped columns "not produced (inputs not stored; decided before the freeze)", so there is no undisclosed deviation. The identifiability evidence rests on G1, which is unchanged.
   - D1–D3 are diagnostic only: never in a code, a Holm family, the abstract or the conclusions, and never given a "best" mark.
   - **Favours:** neither side.
2. **Wording for D1 and D2 in the text, so that they cannot read as a claim:**
   - **How they are described:**
     - D1: "estimate error at visit ends against each regime's model (diagnostic, descriptive)";
     - D2: "change in estimate error between first and later visits (diagnostic, descriptive)".
   - **What is reported:** every arm is reported together, with no ranking language, and the compression ratio is printed beside them.
   - **Mandatory sentence** wherever D1 or D2 are quoted: "These diagnostics describe estimate accuracy only; they were not tested, and the closed-loop value of any accuracy difference is bounded by the value gate and the F2 results."
   - **Banned as claims for D1 and D2:** "remembers", "retains", "forgets", "memory of regimes", "continual learning works" or "mitigates forgetting", and any causal link to cost or violation-minutes. Neutral variable names such as BWT/FWT are allowed.
   - **Favours:** the null. It blocks a selective "memory" claim for our nested-learning estimator from untested diagnostics.
3. **Definitions (A5 §19.4; A8 §22.2; ruled 2026-12-25 17:25 UTC). All three confirmed.**
   - **19-a, yes.** BWT_X/FWT_X use the estimate on the tick before entry e starts, not the one at the end of visit e−1. That is the estimate the controller enters regime j with.
     - Methods sentence: "the entering estimate is taken on the tick before each visit starts, after any intervening base-configuration ticks".
   - **19-b, yes.** The AC truth of regime j is the sensitivity at the mean operating point of configuration j, one matrix per regime, built as X0.
     - Methods sentence: "accuracy is measured against one mean-operating-point sensitivity per configuration, not the time-varying true sensitivity".
   - **O-22a, yes.** The instrument matrix is S_zz of the shared F_IV front-end. Arms without F_IV (B2, B3) print "not applicable", not a value.
   - **Favours:** neither side (diagnostic definitions).

### 9.13 Plan–code agreement at the freeze (prereg §A17 F item 9; ruled 2026-12-25 17:28 UTC)
- **Status:** HOD status PENDING HOD APPROVAL.
- **Values seen:** none.

1. **n_br: accepted.**
   - P6 is redefined as "run with a certificate breach: yes or no" (0 or 1 per run). A breach aborts the run, so the tick count is dropped.
   - A breach fires KR-5 as before.
   - **Favours:** neither side.
2. **S-T run with n_osc > 0: changed.** Such a run **ranks last** in the S-T ranking. Its J and its n_osc are printed beside it, marked "oscillation".
   - **Why:** S-T compares its ranking with the tuning ranking, where the same event makes a trial infeasible (§9.10). Ranking it by J would apply a different rule to the two sides and hide what S-T is meant to show (§9.9 correction). Printing J keeps the information.
   - **Favours:** neither side (descriptive).
3. **Excerpts for the first 20 events only: accepted.**
   - Later events read "not audited", and H1(a) stays "not shown".
   - Event counts stay complete, and the number of events without an excerpt is printed.
   - **Favours:** the null.
4. **D3 "not applicable" for B0, B2, B3, U1 and U2 (arms without F_IV): accepted.** **Favours:** neither side.
