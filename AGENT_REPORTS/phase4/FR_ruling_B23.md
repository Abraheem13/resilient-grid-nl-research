# FR — Rulings B-23: 33-i blocks, J_ss, labels, wording, KR-1, strength of the comparison

| Field | Value |
|---|---|
| Author | Final Researcher (FR) |
| Written | 2026-12-23, 13:47–13:48 UTC (system clock) |
| Read | `_prompts/2026-12-23_FR_B23_A10_review.md` (FR); `phase4/A5_protocol_report.md` §6, §7.1–§7.4; A1 v2.7 §A9 (S1–S4, P5), H11; `phase3/A6_method_specification.md` §4.2 (B1) |
| Blinding | No learner has run, and no outcome is known. The only values I saw were synthetic coverage and rate tables, and the G2 droop rows already in A1 (H11). |
| HOD status | **PENDING HOD APPROVAL** |

## 1. Block length in 33-i (D23-1, I-076)

**Decision: the proposal is accepted, with three additions.**

Every 33-i interval is computed with **two block procedures**:
- **"block7"**: 52 blocks; days 364–365 are joined to block 51.
- **"block28"**: 13 blocks of 28 days; days 364–365 are joined to block 12.

Both procedures use the same pairing across arms and seeds, and draws are strata. They count as two procedures under the P-9 rule: **each code (T, W, L, NI) requires both**, otherwise the result is "inconclusive". The Holm p-value is the maximum over both (P-12). Both CIs are printed.

The three additions:
1. **No data-dependent choice of block length.** In particular, the block length is not chosen from a measured lag autocorrelation.
2. **The lag-1, lag-7 and lag-28 autocorrelations** of the per-day paired difference are reported descriptively. They are never used to choose.
3. **Limitations sentence:** "At strong day-to-day correlation (ρ = 0.8) even 28-day blocks under-cover (simulated 0.92 against 0.95), so 33-i intervals may be somewhat narrow."

**The challenge, that 13 blocks per draw is too few.** The challenge is answered as follows.
- There are 39 blocks in total (13 × 3 strata).
- At ρ = 0 the 28-day procedure covered 0.950 (orchestrator) in simulation, so the small block count costs nothing measurable there.
- At ρ = 0.5 it covered 0.932 and 0.93, against 0.938 and 0.91 for 7-day blocks.
- Requiring both procedures works like taking the wider interval. At low ρ that costs a little power; at high ρ it removes most of the under-coverage.
- I prefer this to 28-day blocks alone. The 7-day procedure is the more efficient one when ρ is low, and keeping it guards against a percentile artefact of the 28-day procedure with few blocks.

**Text for A1 §A8.4, 33-i:** replace "non-overlapping 7-day blocks …" with:
> "two block procedures, 7-day (52 blocks) and 28-day (13 blocks), days 364–365 joined to the last block; the same block indices for every seed and both arms; seeds then resampled within the draw; draws as strata; ratio recomputed per resample. Each code requires both procedures (§A10.2 item 7)."

In `thresholds.yaml`, set `bootstrap_33i.block_days: [7, 28]`.

**Whom it favours.** It works against the null: T becomes harder to obtain, as do L and W.

## 2. J_ss in 33-i (P-15)

**Decision: A5's reading (a) is confirmed.** J_ss is the mean c over the last 50 % of the run (days 183–365), with masked ticks excluded.

**Reason.** 33-i is a single visit of the base configuration, and S4 measures cost after learning.

**Whom it favours.** It gives learners the longest time to learn, which leans slightly toward the learners. It is a secondary endpoint.

## 3. Label for an unflagged T in a cell with no positive value demonstrated

**Decision: A5's composed text is replaced.** It said "a margin larger than the entire value …" about a cell whose value is not shown to be positive, which is a confused statement. The text is now:
> "Non-inferiority at 0.25 % of the no-control cost: Δ = x % [95 % CI]; no positive value demonstrated in this cell (G2 ceiling y % [CI])."

The code letter in tables stays T. The words "tie", "equivalent" and "matched" are not used.

**Whom it favours.** Neutral: it is a precise wording.

## 4. One form of the margin wording

**Decision: "0.25 % of the no-control cost"** is used in all prose: the mandatory sentence, the abstract, Results, Discussion and captions. "0.25 % J_nc" appears only in Methods equations and in table headers where J_nc is defined. A5's code (`MANDATORY_SENTENCE`) already follows this rule.

**Whom it favours.** Neutral.

## 5. "restoration" in the §A1 headline

**Decision: confirmed.** The §A1 headline is the source of the abstract sentence, so it uses the KR-1-compliant form ("rural MV feeder after line faults"). Results and Discussion may still say "post-fault restoration cell 33-iii" as a measured negative result (R1-4).

**Whom it favours.** Neutral.

## 6. Strength of the comparison

What can be done before the freeze is to **fix, now, the most complete and the fairest comparison**. What can never be done is to promise or select a result.

### 6.1 (a) One complete table: approved as a pre-specified table, Tab. S-ALL

**Rows.** Every arm of each cell's set. The references (B_nc, U1, U2) and the labelled banks (B7, B8) are kept in a separate block marked "reference". They are never marked best.

**Columns.** Every declared metric:
- P1 to P4 (cost endpoints);
- VM and VI (`vm_flag`, `v_int`);
- S1 J_rev, S2 T_ε (settling, with the censored fraction), S3 J_mix (33-i), S4 J_ss;
- P5 CPS (mult-adds and wall time per tick, median and p99);
- memory S and writes U;
- tuning CPU-h and offline-initialisation CPU-h;
- box-change minutes;
- D4 (projection activity and δ_out).

Each column states its direction (lower is better, etc.).

**The rule for "best", fixed now, for each cell and metric, among the non-reference arms:**
- An arm is marked **best** only if its paired 95 % CI against **each** other non-reference arm excludes 0 in its favour, under every procedure.
- Otherwise every arm whose paired CI against the point-best arm includes 0 is marked **joint best**, with their count.
- Exact budget metrics (S, U, mult-adds) are ranked exactly.
- CPU time uses the production median. Arms within 10 % of the best count as joint best, because that is the measured host spread.

**What the table is, and is not.**
- It is **descriptive**: there is no Holm adjustment and no claim.
- No "best" mark may be quoted in the abstract or the conclusions. Only the pre-specified slots (F2, F4, E) may be quoted.
- With about 17 arms and about 15 metrics, some arm will be best somewhere by chance. That is why a mark needs a CI against every rival.

This table answers the owner's request at full strength without selecting anything. Whichever arm holds a column, the learners included, is marked by the rule.

**Whom it favours.** Neutral. The rule is the same for every arm.

### 6.2 (b) Certified controller against droop (H11, OC-11, family F4)

**Can it have a leading place?** It may be stated as a **separate engineering result**:
- in the abstract's existing classical-information slot;
- as the first result paragraph of Results;
- in the cover letter (FR Gate 3: "lead with … the F4 classical value contrasts").

It is **not** the primary contribution. That remains the gated benchmark and its quantified null.

**Conditions:**
1. The text states that the **G2 droop rows were already known** (untuned droop: −44 to −46 % on `case33bw`, −43 to −56 % on MV-rural) when this placement was decided, and that the reported figure is the **tuned** droop's.
2. The text states that the advantage of OFO over local droop is **expected qualitatively from earlier OFO work** (A3's positioning, e.g. Ortmann et al. 2020). The contribution is its size under certified, budget-matched, tuned conditions.
3. The size is never promised. If tuned droop closes the gap, the paragraph reports that, in the same place.
4. B1 keeps the full ±Q_max box while OFO arms have 0.9 Q_max (D-018). This is disclosed as conservative for OFO.

**Is the present droop tuning plan strong enough for that weight? No.** There are three weaknesses:
- the ranges are "illustrative, not verified against IEEE 1547-2018" (A6 §4.2; D-006);
- only 3 dimensions are tuned (δ_db, δ_s − δ_db, γ_r);
- there is no curve-centre (V_ref) adjustment, which 1547-type Volt/VAR functions allow, and no slow autonomous V_ref adaptation.

A weak droop would inflate the headline engineering result.

**Ruling: B1 is strengthened before the freeze.**
- **Five tuned dimensions:**
  - δ_db ∈ [0, 0.03];
  - δ_s − δ_db ∈ [0.01, 0.08], with δ_s ≤ 0.10;
  - γ_r ∈ [0.05, 1] per minute;
  - **curve centre V_c = v_ref + δ_c, δ_c ∈ [−0.03, +0.03] p.u.**;
  - **autonomous V_ref adaptation time constant T_v ∈ {∞} ∪ [300, 5000] s** (∞ = off, mapped as in R-25), where V_c tracks the low-passed local voltage.
- **64 Sobol trials** (D-019 rule for d = 5). The cost is about 1 CPU-h more across TP-1 and TP-2.
- **Same J_tune, draws and admissibility screen** as now. The screen is applied at every V_c.
- **A3 verification.** A3 checks these ranges against an accessible summary of IEEE 1547-2018 Category B (Volt/VAR points, V_ref range, V_ref adaptation, response time) before the freeze. If a 1547 range is wider than the one declared, the declared range is widened to include it. If no source can be accessed, Methods says "ranges declared; not verified against the standard".

**Text for A6 §4.2 and A1 §A6.1 (B1):** "Tuned dimensions δ_db, δ_s − δ_db, γ_r, δ_c, T_v (ranges above), 64 trials; untuned reference A7's curve."

**Whom it favours.** The droop, so it works against OFO's engineering result. That is the honest direction for a result that is to lead.

**Budget effect of this whole ruling.** About +1 CPU-h (B1 tuning). Every other item is analysis-side or wording. C stays well inside 250 (D-025).

*FR — PENDING HOD APPROVAL.*
