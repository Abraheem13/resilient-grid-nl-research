# A5: protocol code, issue list and outcome rules (2026-12-23)

**Author:** A5. **Scope:** `src/cvvbench/protocol/{metrics,stats,outcomes}.py` and `tests/test_protocol_{metrics,stats,outcomes}.py`. **Prompt:** `_prompts/2026-12-23_outcome_rules.md` §A5. **Data:** hand-computed cases, synthetic data and A5's G2 pickles only. No learning arm was run, and no tuning or evaluation draw was used.

**Status (updated after wave 3 and D-023, §6–§7).** The defaults are now the rules FR ruled in D-023 (`outcomes.RULES = RULED`). `LITERAL` (v2.5 text) and `A5_PROPOSAL` (my §3 proposal) are kept only to reproduce the rate tables. Sections 1–5 are the original report of this morning; where D-023 differs from them, §7 governs.

Nothing in this report is settled silently in code.

---

## 1. Fixes O-4, O-5, O-6

### O-4: F2 now contains the VM non-inferiority tests, and there is no normal fallback

- **Bootstrap distribution kept.** `stats.Interval` carries the bootstrap distribution in `boot`, set by `intervals()` for `hier_boot` and `two_stage`.
- **`p_tost`.** Bootstrap procedures take percentile p-values from that distribution. The draw-level t uses Student t. A bootstrap interval with no distribution raises `ValueError`; it no longer falls back to a normal approximation.
- **New `stats.p_ni`** (VM non-inferiority p).
  - It is defined so that p ≤ 0.05 exactly when the two-sided 95 % upper limit is ≤ +1 VM (P-3, reading (a)).
  - It is computed as 2 × the one-sided p, capped at 1.
  - Test: `test_ni_p_value_matches_two_sided_ci`.
- **`outcomes.vm_noninferiority`** returns `p` as the maximum over procedures. Its code is "NI", "harm" or "not shown".
- **`apply_family(..., "F2", ni_tests=[...])`** runs Holm over all TOSTs and all VM non-inferiority tests together:
  - a failed T becomes "inconclusive";
  - a failed NI becomes "not shown".
  - Test: `test_holm_f2_includes_vm_noninferiority_tests`. Three TOSTs pass Holm. Three NI tests that pass alone (p = 0.046) do not pass Holm.
- **F1** uses the same p-values with no fallback.
- Test: `test_bootstrap_p_value_has_no_normal_fallback`.

### O-5: "N-V (marginal)" now applies to every N-V cell

- `null_reason` has a shared `_nv()` step.
- comm-ii (bootstrap upper 0.465, t upper 0.542) is now coded **"N-I + N-V (marginal)"**.
- MV-rural (ii) is still "N-I + N-V".
- I corrected my report: `phase3/A5_G2_value_gate_and_CERT.md` §14.12, row 14.

### O-6: the f31 c35 cluster rule

I recomputed both rules today from `scratchpad/a5p3/resK2_ii_iii_rb0.25_ab0.15_box.pkl` with `an4.cell(arm='lib_ML')`, B = 2,000, rng 0:

| Cluster key | Clusters | Mean | Bootstrap 95 % CI | t-interval |
|---|---|---|---|---|
| day (`an4.cell`, A1 v2.4, orchestrator) | 6 | 0.077 | **[0.050, 0.114]** | [0.027, 0.126] |
| (day, start minute) (A5 §14.11 / `an5.py`; the A7 `gate3/percfg.py` rule behind v2.3's [0.032, 0.123]) | 24 | 0.077 | [0.038, 0.127] | [0.028, 0.125] |

- **[0.038, 0.127] came from the (day, start minute) rule.** I used it to match the old RERUN-4 reference.
- **The day rule is the primary value.** It is the rule of every other single-configuration unit (T5, ring 288, ring 221) and of A1 v2.4.
- I corrected §14.11 (Erratum 2), the RERUN-4 row and the §14.12 row.
- **The code (N-V) does not change.**
- With 6 clusters the percentile bootstrap is probably too narrow. The t-interval should be quoted beside it.
- `stats.G2_CLUSTER_RULE` records the rule (issue P-13).

---

## 2. Issue list P-1 to P-14

Each entry gives the clause, the readings, my recommendation and whom each reading favours. "Code now" means what the code does until FR rules. "Favours the null" means it makes the predicted outcome (T in a non-eligible cell, the study-level null) easier to obtain.

### P-1. v(t) and VM need voltages at every bus
- **Clause:** A1 §A9 defines v(t) = Σ over all buses of max(0, |V_i − 1| − 0.05), and VM(t) from it.
- **Problem:** the runner trace (`run_one.TRACE_KEYS`) holds DER-bus voltages only (`v_true`).
- **Readings:**
  - (a) all buses, as written;
  - (b) DER buses only, which is what the trace allows.
- **Code now:** `metrics.violation_from_trace` raises `SpecGapError` rather than substitute (b). It now accepts the two runner keys of §4.
- **Recommendation:** (a), with the runner storing two per-tick fields (§4).
- **Whom it favours:**
  - (b) misses violations at non-DER buses, often the feeder ends. It shrinks VM for every arm and shrinks ΔVM towards 0.
  - So (b) favours VM non-inferiority, H1(b) and the null.
  - (a) is neutral.

### P-2. v_ref in the cost c(t)
- **Clause:** A1 §A9 writes c(t) = ½ Σ_DER (V_i − 1)² + ½ρ‖q‖².
- **Conflict:** the controller objective, the runner and all G2 ceilings use the feeder's v_ref (`prereg/thresholds.yaml`: case33bw 1.0, mvrural_x2 1.025).
- **Readings:**
  - (a) 1.0, as written;
  - (b) the feeder v_ref.
- **Code now:** `tick_cost(v_ref=1.0)` by default; the caller can pass v_ref.
- **Recommendation:** (b). Amend §A9 to "(V_i(t) − v_ref)², v_ref per feeder in thresholds.yaml".
  - The endpoint then measures what the controller optimises.
  - The MV ceilings (0.365 %, 0.025 %) were computed this way, so (a) would make them non-comparable with K2.
  - case33bw is unaffected.
- **Whom it favours:** on MV, (a) adds a near-constant term to every arm and to J_nc. That shrinks every % J_nc difference towards 0, which favours T and the null. (b) is neutral.

### P-3. The "upper 95 % CI" in the VM non-inferiority test
- **Clause:** A1 §A10.2 item 1: "the upper 95 % CI of ΔVM ≤ +1".
- **Readings:**
  - (a) the upper limit of the two-sided 95 % CI (one-sided 97.5 %);
  - (b) one-sided 95 %, the upper limit of the 90 % CI, the same level as the TOST.
- **Code now:** (a). `p_ni` matches it.
- **Recommendation:** (a). It is the literal text and the stricter choice for a safety endpoint.
- **Whom it favours:** (b) makes non-inferiority easier, which favours the NL arms, H1(b) and the null. (a) works against the null.

### P-4. The MV-mix background
- **Clause:** §A9 P4 and §A10.2 item 1(a): "J_exc in … MV-mix background".
- **Readings:**
  - (a) every tick outside [t, t + W);
  - (b) outside the visit [t, end);
  - (c) outside [t, max(end, t + W)).
- **Code now:** (c), `metrics.background_mask`.
- **Recommendation:** (c). The background should hold neither a transient nor a visit to a different configuration.
- **Whom it favours:** (a) keeps the post-W part of (ii)/(iii) visits in the background. That is where a topology-aware arm can gain, so (a) favours the NL arms. (c) is neutral.

### P-5. Bootstrap entropy is not frozen
- **Clause:** §A8 "every random stream from ROOT". The analysis bootstrap has no declared stream.
- **Code now:** `stats.STATS_ENTROPY = 20261223` (placeholder). `analysis_rng(tag)` derives one generator per contrast tag.
- **Recommendation:** freeze `STATS_ENTROPY` in `thresholds.yaml` with ROOT at the freeze, with tags (cell, contrast, endpoint). Report any CI limit within 1 Monte-Carlo SE of a threshold as such.
- **Whom it favours:** with no freeze, the seed could be shopped, in either direction. Freezing is neutral.

### P-6. A K0-active cell with the mean below the floor but the upper CI at or above it
- **Clause:** §A4.5 has no code for this case. The KR-2 overlay (§A11) makes the cell predicted-null on the mean.
- **When it happens:** in no cell at the frozen controller. It happens in 33-ii at ρ̄ 0.15 (0.281 [0.006, 0.800]).
- **Readings:**
  - (a) N-V;
  - (b) a separate code.
- **Code now:** (b) "KR-2 (mean below floor; value not excluded)".
- **Recommendation:** (b), with the wording "predicted null by KR-2; value not excluded".
- **Whom it favours:** (a) claims "no value to gain" where the CI does not show it, which favours the null. (b) is neutral.

### P-7. Win thresholds use the point estimate
- **Clause:** §A10.2 item 2 lists "reduction ≥ 15 % … and ≥ 0.5 % J_nc" separately from "95 % CI excluding 0".
- **Readings:**
  - (a) the thresholds on the point estimate, plus a CI excluding 0;
  - (b) the thresholds on the CI limit.
- **Code now:** (a).
- **Recommendation:** (a), as written.
- **Whom it favours:**
  - F1 is empty, so there is no confirmatory effect.
  - Through item 9, (a) raises "exceeds prediction" more often than (b), which works against the null.
  - (b) would favour the null.

### P-8. 33-i whole-run J_exc has one "window" per (draw, seed)
- **Clause:** §A9 P4 (whole run) and §A10.4 (two-stage bootstrap, draws as strata).
- **Problem:** with one unit per run, the two-stage bootstrap reduces to seeds within 3 draws and ignores day-to-day variation.
- **Readings:**
  - (a) as is;
  - (b) the estimate stays the whole-run ratio, but the CI resamples days (§A4.5: "per day for (i)") within draws, then seeds, and recomputes the ratio in each resample.
- **Code now:** (a), with the issue noted. (b) is not implemented until FR rules.
- **Recommendation:** (b).
- **Whom it favours:** (a) gives a CI that is too narrow. That makes T easier where the true difference is small, which favours the null, and it also makes L easier. (b) is neutral.

### P-9. Does "lose" need procedure agreement?
- **Clause:** item 7: "Inconclusive: none of the above, or the two 5-draw procedures disagree".
- **Readings:**
  - (a) every code, including L, needs both procedures;
  - (b) L if either procedure shows harm.
- **Code now:** (a). The per-procedure codes are reported, and the flag "procedures disagree" is set.
- **Recommendation:** (a), as written, with the per-procedure codes printed in the cell row.
- **Whom it favours:** (a) yields fewer L, which favours the NL arms. (b) works against the NL arms and gives more L instead of the predicted T, so it works against the null.

### P-10. "N3 beats every arm of R"
- **Clause:** item 9 and §A6.2 reduced-arm rule.
- **Problem:** neither defines "beats".
- **Readings:**
  - (a) point estimate below every arm of R;
  - (b) every procedure's 95 % CI of (N3 − arm) below 0, for every arm of R.
- **Code now:** under 'point', a caller flag; under 'ci', `Contrast.vs_R`.
- **Recommendation:** (b) for the item-9 claim. Point (a) for the escalation re-run (§3, O-1).
- **Whom it favours:** see O-1.

### P-11. Which runs define the comparator excess in the TOST margin?
- **Clause:** item 3: margin = max(Δ_K2/2 × "the comparator's excess cost", 0.25).
- **Readings:**
  - (a) the excess on the evaluation runs;
  - (b) the excess on the tuning draws, where the comparator is chosen (item 5), frozen before evaluation.
- **Code now:** (a), the value the caller passes.
- **Recommendation:** (b). A margin should be fixed before the data it judges.
- **Whom it favours:** in practice nobody. The absolute 0.25 binds unless the excess is > 3.33 % J_nc, and no G2 ceiling comes near that. In principle, (a) lets a noisy evaluation excess widen the margin, which favours T and the null.

### P-12. Holm p-values
- **Clause:** §A10.3 (pending, I-062): Holm per family. The p-value is not defined.
- **Code now:**
  - bootstrap procedures: a percentile p from their own distribution;
  - draw t: Student t;
  - the test's p is the maximum over procedures (both must pass);
  - no normal fallback (O-4).
- **Readings:**
  - (a) maximum over procedures;
  - (b) the primary procedure (hierarchical bootstrap) only.
- **Recommendation:** (a). It matches "both procedures must agree".
- **Whom it favours:** (a) yields fewer T after Holm, which works against the null. (b) favours the null.

### P-13. G2 cluster unit for single-configuration units (new, O-6)
- **Clause:** §A4.5: "cluster bootstrap". The key is not named for single-configuration units.
- **Readings:**
  - (a) day;
  - (b) (day, start minute).
- **Code now:** documented in `stats.G2_CLUSTER_RULE`. (a) is primary and (b) a sensitivity row.
- **Recommendation:** (a), quoted with the t-interval.
- **Whom it favours:** the two rules give similar t upper limits (0.126 / 0.125). (b)'s bootstrap upper is higher (0.127 vs 0.114). Both are far below the floor, so neither changes a code.

### P-14. De-energised buses in VM/VI (new, from writing §4)
- **Clause:** "all buses".
- **Problem:** a bus that is de-energised during a restoration or switching step has |V| = 0 or NaN and would count as a 0.95 p.u. violation.
- **Readings:**
  - (a) every bus;
  - (b) energised buses only.
- **Recommendation:** (b). Count the energised buses per tick in the run summary.
- **Status:** I have not checked whether any declared MV-rural configuration de-energises a bus. A8 should confirm.
- **Whom it favours:** (a) adds the same violation to every arm. ΔVM is roughly unaffected, but absolute VM is wrong. Neutral for the tests, wrong for the reported levels.

---

## 3. O-1, O-2, O-3: rate check and recommended rule text

**Rates.** Script: `scratchpad/a5p4/rule_rates.py` → `rule_rates.txt`. It is the orchestrator's design: 5 draws × 10 seeds, SDs 0.01 % J_nc, 300 repetitions, B = 300, rng 1. These are the rates the tests pin.

| Synthetic case | Literal rules | Recommended rules |
|---|---|---|
| true Δ 0, gap 0 | exceeds prediction 0.52, T 0.42, L 0.03 | **T 0.98**, exceeds prediction 0.02 |
| true Δ 0, gap 0.19 | T 0.94, L 0.03, inconclusive 0.03 | T 1.00 |
| true Δ +0.03 (inside ±0.25), gap 0.19 | **L 1.00** | T 1.00 (flagged) |
| true Δ +0.30 (outside the margin) | L 1.00 | L 1.00 |
| true ΔVM 0, VM SD 1.5 | **L 0.61**, inconclusive 0.22, T 0.17 | inconclusive 0.79, T 0.21, L 0 |
| true ΔVM +3, VM SD 0.5 (harm) | L 1.00 | L 1.00 |

**Tests** in `tests/test_protocol_outcomes.py`:
- `test_o1_item9_point_trigger_false_alarms`
- `test_o2_worse_but_inside_margin`
- `test_o3_noisy_vm_not_a_loss_under_harm_rule`
- `test_o2_flag_text_and_rule_switch_validation`

They assert both rule sets: literal 0.40–0.65 / ≥ 0.95 L / 0.40–0.80 L; recommended ≤ 0.05 / ≥ 0.95 T / ≤ 0.05 L. When FR rules, the ruled values become `RULES`, and the literal-side assertions stay as documentation of the rejected reading.

### O-1 (item 9 triggers). Recommended text for A1 §A10.2 item 9
> "Item 9 is triggered if (i) N3 meets the item-2 win pattern under every pre-registered procedure; or (ii) N3's gain exceeds the comparator-to-U1 gap, i.e. under every procedure the 95 % CI of (N3 − U1) on the cell's primary endpoint lies below 0; or (iii) N3 beats every arm of R, i.e. under every procedure, for every arm of R, the 95 % CI of (N3 − arm) lies below 0. A point estimate beyond the gap or below every arm of R without such a CI is printed in the cell row as 'point estimate only, not significant'; it does not change the outcome code. The reduced-arm escalation (§A6.2) is run on the point-estimate form of (iii)."

- **Code:** `item9_trigger='ci'`.
  - It uses `Contrast.vs_u1` (paired arm − U1 intervals) when given.
  - Otherwise it uses Δ + gap with the gap held fixed (approximate; the runner should provide vs_u1).
  - It uses `Contrast.vs_R` for trigger (iii). The point-only flag is kept.
- **Whom it favours:** it makes "exceeds prediction" rarer, so it **favours the null**. Under the literal rule, 52 % of noise-only cases contradict the prediction, so the literal rule is unusable where the gap is about 0 (33-i, MV).
- **Two safeguards that work against the null:**
  - the point-only flag is printed;
  - the escalation (a check, not a claim) keeps the point trigger.
- **Cost of the second safeguard:** about 15.7 CPU-h per escalation with C ≈ 140/149 of 150. FR should confirm it can be funded. If not, the escalation also needs the CI, and that should be stated.

### O-2 (significantly worse, inside the margin). Recommended text for item 6 and item 3
> "Lose: the 95 % CI of (a) excludes 0 against N3 **and** equivalence within the margin is not shown (TOST with the power rule), or VM harm is shown (item 1). If the 95 % CI excludes 0 against N3 while the 90 % CI lies inside ±margin and the power rule holds, the code is **T**, always reported as 'statistically worse, practically equivalent (Δ = x [95 % CI])', and every summary of ties (Results, abstract slot) states how many T were of this kind."

- **Code:** `worse_inside_margin='T_flag'`. The flag text is fixed.
- **Whom it favours:** it changes L into T, so it **favours the null and the NL arms**. Under the literal rule, a true +0.03 % gives L in 100 % of cases, which is a failed prediction for T.
- **The risk:** in 33-ii and 33-iii the margin 0.25 % exceeds the whole ceiling (0.187 %, 0.077 %; item 3 "structural"). A flagged T there can hide an N3 that is worse than the comparator by more than the entire value at stake.
- **My condition:** in those two cells, a flagged T is reported next to the G2 ceiling. If its Δ point estimate is above half the ceiling, the sentence says "N3 was worse than the comparator by [x], [y] % of the value at stake".
- The margin was declared as the size that matters, so T is correct. The condition stops the flag being buried.

### O-3 (VM non-inferiority not shown). Recommended text for item 1 and item 6
> "VM non-inferiority holds if, under every procedure, the upper limit of the 95 % CI of ΔVM (arm − B0) is ≤ +1 VM per event/revisit and the test passes Holm in F2. VM harm is shown if, under every procedure, the lower limit is > +1; the contrast is then 'lose'. Otherwise non-inferiority is 'not shown': the contrast is 'inconclusive' (never T or W), and H1(b) is not claimed for that arm and cell. A lower limit > 0 is flagged 'statistically more violation-minutes than B0'."

- **Code:** `vm_fail='harm_shown'`. VM "not shown" gives inconclusive, never T. The "> 0" flag is implemented in both rule sets.
- **Whom it favours:**
  - It removes L for noise (61 % → 0 %), which **favours the NL arms**.
  - It does **not** make T easier: T still needs VM non-inferiority shown. In that case T is 0.17 under the literal rules and 0.21 under the recommended ones; the difference comes from O-2's switch (chance cost L becomes T), not from O-3. O-3 is therefore neutral to the null for T.
  - It does work in the null's favour on safety: a true +1.5 VM at low power becomes "inconclusive", not L. The H1(b) "not claimed" clause and the > 0 flag are the counterweights.

---

## 4. For A8: what the runner must store for VM and VI

Store two per-tick fields in the day trace. Do not store all-bus voltages.

| Key | dtype, shape | Definition |
|---|---|---|
| `vm_flag` | bool, (n_ticks,) | `dev.max() > 0` |
| `v_int` (was `v_viol` here; renamed in wave 3 to the runner's key) | float64, (n_ticks,), p.u. | `dev.sum()` |

where `dev_i = max(0, abs(vm_pu_i − 1.0) − 0.05)` over **every energised bus of the feeder model**:
- slack/substation and non-DER buses are included;
- buses with NaN or 0 `vm_pu` are excluded (P-14).

Requirements:
- **Same power flow as c(t).** Use the AC-truth power-flow solution of that tick, after the applied q = q_c + d. It is the same solve that gives `v_true` for c(t).
- **Centre and band are fixed.** The centre is 1.0 and the band 0.05 on every feeder; P-2 concerns the cost only. "> 0" is strict, so 0.95 and 1.05 exactly are not violations.
- **Consistency is checked.** `metrics.violation_from_trace` checks `vm_flag == (v_int > 0)`, `v_int ≥ 0` and equal lengths, and raises `SpecGapError` otherwise.
- **Timing mode:** not written for draw ≥ 2000 (existing rule).
- **Energised-bus count:** report the count per run in the run summary (P-14). Please confirm whether any declared configuration de-energises a bus.

---

## 5. Files changed (A5-owned only; no git)

- `src/cvvbench/protocol/stats.py`:
  - `Interval.boot`;
  - `p_tost` without the fallback;
  - `p_ni`;
  - `G2_CLUSTER_RULE`.
- `src/cvvbench/protocol/outcomes.py`:
  - `RULES` / `LITERAL` / `RECOMMENDED`;
  - O-5;
  - O-1 to O-3 switches;
  - F2 with NI tests;
  - VM flag.
- `src/cvvbench/protocol/metrics.py`: the runner keys `vm_flag` / `v_int`.
- `tests/test_protocol_{metrics,outcomes}.py`: 8 new tests; the Holm tests now carry bootstrap distributions.
- `AGENT_REPORTS/phase3/A5_G2_value_gate_and_CERT.md`: §14.11 Erratum 2, the RERUN-4 row, §14.12 rows 3 and 14.
