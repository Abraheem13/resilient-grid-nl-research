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

---

## 6. Wave 3 (`_prompts/2026-12-23_wave3.md`, A5 items 1–5)

| Item | Done | Where / evidence |
|---|---|---|
| 1. "not significant" flag on a significant gain | Fixed. The point-only flags are attached only when the corresponding CI trigger is false. | `outcomes._item9`; `test_ci_rule_no_not_significant_flag_on_a_significant_gain` |
| 2. Trace key | `metrics.TRACE_VINT_KEY = "v_int"` (the runner's key, `run_one.TRACE_KEYS`); `v_viol` is gone from code and report. | `test_violation_from_runner_shaped_npz` writes a `trace_day_000.npz` the way `run_one` does (same per-tick lines, `np.savez_compressed`), reads it back and runs `run_metrics` |
| 3. 33-i masks and J_mix | `metrics.mix_mask` removes [t, `mask_end`) of every `mix_visit` entry (A8's `Schedule` entries; `mask_end` = t0 + 360). `run_metrics("33-i")` gives the masked J_exc, `J_ss`, `J_mix` (per-window mean over the visits' [t0, t0 + W) windows), its ratio of sums, VM/VI over the kept ticks and per visit window. A block without a visit masks nothing (D-022 item 2). | Hand case `test_33i_masks_and_j_mix_hand_computed` (J_exc 25, J_mix 175 = mean of 225 and 125, J_ss 2, 720 masked ticks); `test_33i_no_visit_block_masks_nothing`; `test_33i_masks_from_a8_schedule` on A8's real 33-i schedule (timing draw 2000, the only draw allowed before the freeze): one entry per drawn visit, 240-tick visits, 360-tick masks |
| 4a. W2-1 | **Confirmed.** `VC612.npy` stores X/‖X₀‖ (`certC2.py`: `verts(...)/n0`). The certificate scripts work in these normalised units against ρ̄, ᾱ (`certCC.py` line 5 stacks `VC612` with X₀/‖X₀‖). The G2 simulator multiplies by ‖X₀‖ (`sim2.py` line 15: `VH = vstack([VC612, X0/N0]) * N0`). So my certificate and every G2 value used the correct hull. A8's wave-1 scale 0.1 was A8's runner only. | Code reading of the three scratchpad files |
| 4b. RL-7 cap-hit definition | **Accepted.** A8 counts a cap hit when the warm first pass (itmax 500) ends unconverged, or when the cold retry also fails (`nonconverged`). This is stricter than my ratification test, which counted only the latter. A false trigger costs only the budgeted wolfe2. Measured today with A8's counter on the frozen wolfe3 (SHA 7f498a10…) and the two frozen sets: **0 first-pass cap hits, 0 nonconverged, 0 restarts in 3,000 calls each** (drifting warm-started, exterior at three scales, interior). So the stricter rule is not expected to trigger. | `scratchpad/a5p4/w3_firstpass.py` → `w3_firstpass.json` |
| 5. Holm link | Prepared, then set to the ruled default after D-023 (§7). | `outcomes._link_vm` |

New issue for A8 (code reading, not my file): `data/seeds.root()` reads `th["root_entropy"]`, but `prereg/thresholds.yaml` holds the key under `seeds:` (`seeds.root_entropy`). After the freeze this raises `KeyError`. This is a one-line fix in A8's file.

**33-i J_ss (P-15, new).** S4 is "mean c over the last 50 % of each visit"; 33-i has no topology visits.
- I read (a): the run is one visit of the base configuration, so J_ss is the mean c over the last 50 % of the run, masked ticks excluded (`metrics.steady_state_run`).
- Reading (b) would be per day.
- Whom it favours: neither. It is a secondary endpoint with a 5 % relative margin. FR or A1 to confirm.

## 7. D-023 applied (`_prompts/2026-12-23_D023_apply.md`, A5 items 1–4, and FR §8)

### 7.1 Rules now in code (`outcomes.RULES = RULED`)

| Ruling | Code | Test |
|---|---|---|
| O-1: triggers (ii), (iii) at the 90 % CI (one-sided 5 %), every procedure | `item9_trigger="ci90"`. The audit (`Contrast.audit`) and the reduced-arm escalation (`Contrast.escalation`) are set on the point form of (ii)/(iii). The escalation flag follows D-025: the escalation runs outside the cap with no CPU ceiling, and the RL-15 order (33-iii, 33-i, MV-mix) applies only if the KR-6 projection fails. The earlier 70 CPU-h text is removed. The point-only flag is attached only when the CI trigger is false. | `test_item9_at_90_percent_and_point_audit`: a contrast that triggers at 90 % but not at 95 %; point-only audit; point-only escalation; CI escalation |
| O-2: T with flag; qualified label; flagged-T count | `worse_inside_margin="T_flag"`; `Contrast.worse`; `outcome_label()`; `summarise_ties()` ("k of n T were 'statistically worse'"; the count in label cells) | `test_labels_d023` |
| O-3 | `vm_fail="harm_shown"`: L only if the lower 95 % limit > +1 VM under every procedure; otherwise "inconclusive", and never T | `test_vm_noninferiority_not_shown_vs_harm` |
| Item 2: T needs both F2 tests after Holm | `vm_holm_link="inconclusive"`. `apply_family("F2")` builds each contrast's own VM test (key = cell, contrast) unless one is passed in. A T whose VM test passed unadjusted but failed Holm becomes "inconclusive", flagged "VM non-inferiority passed unadjusted, not after Holm". | `test_vm_holm_link_ruled`, `test_holm_f2_includes_vm_noninferiority_tests` |
| P-2 | `metrics.tick_cost(..., v_ref)` and `cost_from_trace(..., v_ref)` have **no default**. `metrics.v_ref_for(feeder)` reads `thresholds.yaml` `controller.v_ref`, and an unknown feeder raises. | `test_tick_cost_hand` |
| P-5 | `stats.frozen_entropy()`: the placeholder before the freeze; after it, `statistics.analysis_entropy` from `thresholds.yaml`, and a null value raises. `analysis_rng(tag)` uses it, one stream per (cell, contrast, endpoint) tag. | — |
| P-6, P-13 | Unchanged. They were already as ruled. | existing tests |
| P-8 | `stats.BlockRatio`, `block_bootstrap`, `block_intervals` (procedure "block7"). The 52 blocks of 7 days come from `block_of_day`, with days 364–365 in block 51. Within each draw the same block indices are used for every seed and both arms, then the seeds are resampled; draws are strata, and the ratio is recomputed per run. | `test_block_assignment_and_sums`, `test_block_ratio_hand_and_pairing`, `test_block_ci_coverage_under_day_correlation` |
| P-11 | `Contrast.excess_from` must be `"tuning"`; anything else raises. | in `test_labels_d023` |
| P-12 | Unchanged (maximum over procedures, own resample distribution, no normal approximation). | existing tests |
| §8 G-1 | `weakest_null(codes)` (KR-2 < N-V (marginal) < N-V). The pooled 33-ii values code as FR says: 0.349 [0.057, 0.482], t upper 0.480 → N-V; 0.495 [0.042, 0.697] → KR-2. | `test_weakest_null` |
| §8 G-2, G-3, labels | A **label cell** is one where 0.25 % ≥ the ceiling under any reported weighting (`Contrast.ceiling`, `other_weightings`). There, "tie" and "practically equivalent" are never printed, and `claim_name()` returns "non-inferiority at 0.25 % J_nc". Percentages of the ceiling are printed only if the ceiling's lower 95 % CI is > 0; otherwise the label carries "no positive value demonstrated in this cell (G2 ceiling x % [CI])". `MANDATORY_SENTENCE` holds §8 (2) as amended by D-024 item 1(a): "passes the test at ±0.25 % of the no-control cost" and "pre-specified value gate (rule fixed before the values were computed)". I also wrote "0.25 % of the no-control cost" instead of "J_nc" at its other two places, following item 1(a)'s abstract rule; A1 should confirm. Bootstrap B is 10,000 for MV-mix and 33-i (D-024 item 3; `stats.B_3DRAW`, `B_33I`). Test: `test_d024_d025_texts`. | `test_labels_d023` (33-ii, 33-iii, 33-i, MV (ii), MV (iii), a cell that is a label cell only under another weighting) |
| §8 (3) family-E half-ceiling TOST | `e_half_ceiling(cell, cost, ceiling)`: margin ½ × ceiling (frozen controller, primary weighting). It returns "not applicable" where the ceiling's lower CI ≤ 0 and "not powered" where the §A10.4 rule fails under any procedure; otherwise "pass" or "not shown". | `test_e_half_ceiling_and_fr_power_figures` |

**One wording I composed (FR or A1 to confirm).** §8 gives the "statistically worse" text for G-2 cells, but not the text for an unflagged T in a G-2 cell. I print "T: within ±0.25 % J_nc, a margin larger than the entire value of perfect sensitivity knowledge in this cell; Δ = …; no positive value demonstrated in this cell (G2 ceiling x % [CI])".

### 7.2 Check of FR's two power figures (§8 (3))

The SEs are from A1 §A10.4: 33-ii 0.018 (a proxy) and 33-iii 0.030.

| Cell | ½ ceiling | Required, bootstrap (2.93·SE) | Required, draw t (3.67·SE) | Binding (both must pass) | Verdict |
|---|---|---|---|---|---|
| 33-ii | 0.0935 | 0.053 | **0.066** | 0.066 | powered |
| 33-iii | 0.0385 | 0.088 | **0.110** | 0.110 | not powered |

- **FR's figures are the normal (bootstrap) values only.** FR quotes ≈ 0.054 and ≈ 0.086. The binding figure is the t one, because §A10.4 requires both procedures. The verdicts do not change.
- **The 33-ii verdict rests on the proxy SE.** A1 also notes that the t column is optimistic because s_u was not measured. At analysis the realised rule decides.
- **MV-mix (ii).** My §14.3 value is 0.025 [−0.001, 0.058], as the coordinator says. FR §8's [−0.002, 0.061] is stale. The G-2 classification does not change: the lower limit is ≤ 0 either way.

### 7.3 Rate table under the ruled rules

Script: `scratchpad/a5p4/rule_rates_d023.py` → `rule_rates_d023.txt`. Design: the orchestrator's, 5 draws × 10 seeds, R = 400, B = 400. "Real SE" rows use draw SD 0.035 and seed SD 0.04, which gives SE ≈ 0.017 (A1's 33-ii proxy is 0.018).

| Case | Literal v2.5 | A5 proposal (95 %) | **D-023 ruled (90 %)** |
|---|---|---|---|
| true 0, gap 0 | exceeds prediction 0.50, T 0.43 | T 0.98, EP 0.02 | **T 0.94, EP 0.06** |
| true 0, gap 0.19 | T 0.93, L 0.03 | T 1.00 | T 1.00 |
| true −0.05 beyond a zero gap (orchestrator SDs) | EP 1.00 | EP 1.00 | **EP 1.00** (detected) |
| true −0.05 beyond a zero gap, real SE | EP 1.00 | EP 0.66 | **EP 0.80** |
| true −0.03 beyond a zero gap, real SE | EP 0.97 | EP 0.32 | **EP 0.49** |
| true 0, gap 0, real SE | EP 0.50 | EP 0.03 | EP 0.06 |
| true +0.03, gap 0.19 | L 0.995 | T 1.00 | T 1.00 (flagged) |
| true +0.30 | L 1.00 | L 1.00 | L 1.00 |
| VM true 0, SD 1.5 | L 0.61 | inconclusive 0.82, T 0.18 | inconclusive 0.82, T 0.18 |
| VM true +3, SD 0.5 | L 1.00 | L 1.00 | L 1.00 |

What the table shows:
- **False-alarm rate at the 90 % level: 6 %.** That is the one-sided 5 % level with two procedures, symmetric with the TOST.
- **Detection of a true gain of 0.05 % beyond a zero gap:** 100 % at the orchestrator's SDs and 80 % at a realistic SE. The 95 % level would give 66 %. For a gain of 0.03 % detection is 49 %.
- **Pinned by tests:** `test_ruled_rates_o1_detection_and_false_alarm` (≤ 0.07 false alarm; ≥ 0.95 detection at the orchestrator's SDs). The literal and A5-proposal rows are pinned by the earlier tests.

### 7.4 Coverage of the 33-i block interval under day-to-day correlation

Scripts: `scratchpad/a5p4/block_cov.py`, `block_cov2.py` → `block_cov.txt`, `block_cov2.txt`. Setup: R = 300, B = 300, 3 draws × 10 seeds, AR(1) day effects shared by the seeds of a draw, seed noise SD 0.3, truth 0. Nominal coverage is 0.95.

| ρ (day to day) | 7-day blocks (ruled) | 14-day | 28-day | single days |
|---|---|---|---|---|
| 0 | 0.943 | — | — | 0.950 |
| 0.5 | 0.91 | 0.92 | 0.93 | 0.73 |
| 0.8 | **0.82** | 0.88 | 0.92 | 0.45 |

- **7-day blocks are a large improvement on days**, and are near nominal up to ρ ≈ 0.5.
- **At ρ = 0.8 they under-cover (0.82).** An interval that is too narrow makes both T and L easier.
- **Issue D23-1 for FR:** keep 7 (ruled), or set the block length from the measured lag-7 autocorrelation of the per-day 33-i difference before the freeze? A 28-day block gives 0.92 at ρ = 0.8, but only 13 blocks.
- **Why I cannot settle it:** the 33-i day correlation of a learner contrast is unknown, because no learner has run. I did not change the ruled constant.
- **Whom it favours:** under-coverage favours the null (easier T).

### 7.5 Tests
63 tests pass (`.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_protocol_*.py`, 79 s), including `test_d024_d025_texts`.

## 8. RL-16: which buses my G2 violation counts used (`_prompts/2026-12-23_close_open_points.md`, A5)

**Answer.** My G2 VM and VI on the SimBench feeders were taken over **every node of my AC solver vector**: the non-slack nodes of pandapower's internal ppc for each configuration (`gs5_sim.py` line 52, `Vm = |Vn|`). That is the same defect A8 found.

| Feeder | Real pandapower buses | My solver nodes | Auxiliary (open-line-end) nodes | Fused pairs counted once |
|---|---|---|---|---|
| MV-rural ×2 | 97 | 100 (95 configurations), 101 (base), 95 (one) | 5 / 6 / 0 | 2 |
| urban | 144 | 149 / 150 | 10 / 11 | 5 |
| comm | 107 | 110 / 111 | 6 / 7 | 3 |

Source: `scratchpad/a5p4/rl16_map.py`, `rl16_map_gs5.py` → `rl16_ridx_*.pkl`. Every configuration of my bank was rebuilt, and Y and the node order were asserted equal to the bank. No bus is unsupplied in any configuration. `case33bw` is unaffected: 32 non-slack buses, the tie switches are lines, and there are no auxiliary nodes.

**Re-run.** I re-ran the three D-018 box runs unchanged: MV-rural 2,304 windows, urban 360, comm 264. They now also record VM/VI over the real buses (A8's definition: fused pairs twice, slack at |V_s|).
- **Regression:** the new pickles reproduce J and the old VM flags exactly (max |ΔJ| 0, 0 flag mismatches).
- **Files:** `scratchpad/a5p3/resK2_*_box_rl16.pkl`; analysis `scratchpad/a5p4/rl16_an.py` → `rl16_mvr_x2.txt`, `rl16_gs5.txt`.

| Cell | ΔVM ceiling (mean, max per window): old → real buses | VM per window B0 / droop: old → real | Window × arm VM counts that differ | VI per window B0 / droop: old → real |
|---|---|---|---|---|
| MV-rural ×2 (ii) | 0, 0 → **0, 0** | 0.095 / 5.583 → 0.095 / 5.577 | 3 of 1,848 (droop, by 1) | 0.00010 / 0.0197 → 0.00010 / 0.0159 |
| MV-rural ×2 (iii) | 0, 0 → **0, 0** | 3.736 / 5.743 → 3.736 / 5.743 | 0 of 23,496 | 0.2926 / 0.4478 → 0.2925 / 0.4474 |
| urban (ii) | 0 → **0** | 0 / 0 → 0 / 0 | 0 of 3,960 | 0 → 0 |
| comm (ii) | 0 → **0** | 0 / 1.773 → 0 / 1.773 over all (ii) windows; the reported cell (family, first seed): 2.786 → 2.786 | 0 of 2,904 | 0 / 0.0037 → 0 / 0.0028 |

**Conclusion.**
- **ΔVM = 0 holds on the real buses in every cell.** No reported VM value changes at the precision printed in §14, prereg H1 or RERUN-15 (MV (ii) droop 5.58, (iii) 3.74 / 5.74, comm 0.00 / 2.79).
- **Only droop's VI on MV (ii) and comm falls**, by 20–23 %, because auxiliary nodes duplicated violating line ends. VI was not reported in §14.
- **Nothing to correct in A1.** The real-bus pickles are available if A1 wants VI.
- My scratch simulators keep the old counters for reproducibility, and add `VMr`/`VIr` when `RIDX` is set (backups in `code/bak_pre_rl16/`).

## 9. D-026 applied (`_prompts/2026-12-23_D026_apply.md`, A5; `FR_ruling_B23.md` §1, §3, §4, §6.1)

| Item | Done | Test |
|---|---|---|
| 1. 33-i: block7 and block28 | `BlockRatio` now holds **day-level** sums (366 columns). `blocked(L)` aggregates them into blocks: 7 days gives 52 blocks and 28 days gives 13; days 364–365 join the last block of each. `block_intervals()` returns both Intervals, in the order block7, block28. Each code needs both (P-9, via `decide`). The Holm p is the maximum over both (P-12, via `apply_family`). Both CIs are printed in every label (`_delta` prints each procedure's CI). `BlockRatio.autocorr()` gives the descriptive lag-1/7/28 autocorrelations (D-026 §1 (2)); it is never used to choose. The bootstrap is vectorised (B = 10,000 by default). | `test_block_assignment_and_sums`, `test_block_ratio_hand_and_pairing`, `test_block_ci_coverage_under_day_correlation`, `test_33i_needs_both_block_procedures` |
| 2. Labels | An unflagged T in a G-2 cell now reads "Non-inferiority at 0.25 % of the no-control cost: Δ = x % of the no-control cost, 95 % CI …; no positive value demonstrated in this cell (G2 ceiling y % [CI])", and the code letter stays T. Every printed label, the claim name and the E label use "% of the no-control cost". "J_nc" survives only in comments. | `test_labels_d023` (asserts that no label contains "J_nc", and that the G-2 text contains none of "tie", "equivalent" or "matched") |
| 3. Tab. S-ALL | New `protocol/tables.py`: `best_marks(point, direction, kind, paired, reference)` and `s_all_table(columns)`. They implement the §6.1 rule: 'ci' (best only if the paired 95 % CI excludes 0 against every rival under every procedure, otherwise joint best with the count), 'exact' and 'cpu' (10 % band). References (B_nc, U1, U2, B7, B8) are always "reference". | `tests/test_protocol_tables.py`: 17 identical arms give no "best" under all three kinds; 17 noisy identical arms give "best" in ≤ 5 % of 200 repetitions; unique best; joint best; one wide procedure turns best into joint best; direction; CPU band |
| 4. Rate check | See below. | — |

**33-i rates, truth 0** (`scratchpad/a5p4/rates_33i_d026.py` → `rates_33i_d026.txt`).
- **Design:** R = 300, B = 2,000 per procedure; 3 draws × 10 seeds × 366 days; AR(1) day effects shared by the seeds of a draw. "Scale" is the per-day SD of the paired difference, in % of the no-control cost.
- **Rules:** the ruled outcome rules, comparator excess 0.19 (margin 0.25).

| Scale | ρ | block7 alone: T / L / inconclusive | block28 alone | **both (ruled)** | CI coverage block7 / block28 |
|---|---|---|---|---|---|
| 0.5 | 0 | 1.00 / 0 / 0 | 1.00 / 0 / 0 | **1.00 / 0 / 0** | 0.957 / 0.950 |
| 0.5 | 0.5 | 1.00 / 0 / 0 | 1.00 / 0 / 0 | **1.00 / 0 / 0** | 0.927 / 0.943 |
| 0.5 | 0.8 | 1.00 / 0 / 0 | 1.00 / 0 / 0 | **1.00 / 0 / 0** | 0.840 / 0.917 |
| 1.5 | 0 | 1.00 / 0 / 0 | 1.00 / 0 / 0 | **1.00 / 0 / 0** | 0.957 / 0.950 |
| 1.5 | 0.5 | 0.93 / 0.03 / 0.04 | 0.82 / 0.02 / 0.15 | **0.82 / 0.02 / 0.16** | 0.927 / 0.943 |
| 1.5 | 0.8 | 0.02 / 0.07 / 0.90 | 0.01 / 0.04 / 0.95 | **0.003 / 0.04 / 0.96** | 0.840 / 0.917 |

How to read the table:
- **When truth is 0 and noise is small**, both procedures give T.
- **When day correlation makes the SE large**, the §A10.4 power rule turns T into "inconclusive". Requiring both procedures costs T only where block28 is the wider of the two (0.93 → 0.82 at ρ 0.5).
- **False L stays at the per-side level:** 0.02–0.04 under "both", against 0.07 for block7 alone at ρ 0.8, which is block7's under-coverage.
- **The coverage figures reproduce my earlier ones:** 0.84 / 0.92 at ρ 0.8; the orchestrator got 0.85.
- **This is not a 33-i prediction.** The 33-i SE scale is unmeasured (A1 §A10.4 "unverified").

Tests: 70 pass (`tests/test_protocol_*.py`).

## 10. A10/A7 findings, D-027 and D-028 §5 applied (prompts `2026-12-23_A10_findings_fix.md`, `_A7_findings_fix.md`, `_D027_apply.md`, `_A1_v29.md`, A5 sections)

**Code (A5 files only).** `stats.py`, `outcomes.py`, `metrics.py`, `tables.py` and the new driver `protocol/analysis.py`. New tests are `tests/test_protocol_analysis.py` and `tests/synth_runs.py`, a synthetic generator whose truth is known. **87 protocol tests pass.**

| Finding / rule | Fix |
|---|---|
| A10 F-1 | One ceiling format, `stats.g2_ceiling` → {mean, lo, hi, t_lo, t_hi, …}. `check_ceiling` refuses a ceiling without a CI, and also refuses the old keys `boot_lo`/`boot_hi`. The ceiling now feeds `e_half_ceiling` directly (test: E reads "pass", where before it was skipped). |
| A10 F-2, F-3 | `vm`, `ceiling`, `vs_u1` (evaluation data) and `vs_R` are mandatory, under the same procedure list as cost; a missing one raises. Win pattern (i) and item 9 (ii) use the **evaluation** gap (vs_u1 − Δ). The tuning gap sets only the TOST margin. |
| A10 F-4 / D-027 §1 | `stats.intervals(p, rng, B, procs, expected_draws)`: the procedure list is fixed per cell from `statistics.procedures`. A missing draw raises. The balance check raises unless the imbalance is explained by recorded failed pairs. `draw_t` is added for whole-run ratios (df 2, computed on per-draw estimates). |
| A7 B-2 (a) / D-027 §8 | `two_stage_bootstrap` draws **one seed vector per draw** and shares it across windows (vectorised). Coverage test: ≥ 0.88; the old code gave 0.66. |
| A7 B-2 (b) | MV-mix background uses BlockRatio with block7 + block28 + draw_t. `run_metrics` now returns the day-level sums `day_num`, `day_den`, `day_kept`, `day_VM` and `day_VI`. |
| D-027 §2, §7, §9 | C⁻ and the reference set are read from yaml. `NEVER_REFERENCE` is asserted. Choosing the comparator: the lowest tuning score wins, and ties go to the C⁻ order. In an escalated cell the comparator comes from `escalated_cell` (F⁻). Test: N3 or B7 ranked first in tuning is never chosen. |
| D-027 §3 / A10 B-1 | `apply_family(tests, family, roster)` covers F2–F5 and E. It refuses a missing roster or any key mismatch. Holm is implemented for F3, F4 and F5 (`difference_test`, two-sided, max p over procedures). `ofo_droop_wording` encodes the §3 addendum (MV-mix needs W on all three cost endpoints, and no VM/VI L). The driver reads the A1 rosters: 12 / 4 / 20 / 35 / 5. |
| D-027 §4 | Failed runs: pairs are dropped and the count is printed. CERT_BREACH gives "not shown (certificate breach)". If ≥ 10 % of runs fail, a whole draw is lost, or the comparator fails, the code reads "inconclusive (run failures: k)". A run missing from the tables (not a failure row) raises. |
| A10 item 4 | `analysis.check_constants()` compares every code constant with thresholds.yaml and currently returns []. A test asserts this and shows that a changed margin is detected. |
| A7 m-1, m-2 | `metrics.back_to_back_count` and `background_near_entry_share` are descriptive and appear in `run_metrics` for MV-mix background. |
| D-028 §5.1, §5.2 | `outcomes.abstract_counts(F2 output, audits)` returns [a] [b] [c] [k] [d] [f] [m1]–[m3], [x] and [y], plus the two filled clauses. Tests check that both partitions sum to 6 (enforced) and that [d] overlaps a T. A point-only trigger is not counted in [d]. |

**End-to-end, synthetic** (`test_protocol_analysis.py`, B = 999). Six known-truth cases pass:

| Case | Result |
|---|---|
| No gap | T in all 6 cost slots and NI in all 6 VM slots; the 3-draw rows carry "3 schedule draws; draw-level t, df 2" |
| True gain in 33-ii | "exceeds prediction" plus the audit |
| True harm in 33-iii | L |
| VM harm in MV-mix (ii) | L, and the VM test reads harm |
| One missing draw | an error, if the runs are absent; "inconclusive (run failures: 10)", if they are failure rows |
| N3 ranked first in tuning | never chosen as the comparator |

Tab. S-ALL marks also run end to end.

**Rates at the boundary** (`scratchpad/a5p4/rates_d027.py` → `rates_d027_{w5,w3,r3}.txt`).
- **Design:** R = 400, B = 1,000; ruled rules, with every procedure required. Window noise 0.05, run SD 0.05, VM draw SD = 3 × the cost draw SD.
- **Scenarios:** false T is measured at Δ = +0.25; false L at Δ = 0; false NI at ΔVM = +1.

| Cell type | Draw SD | False T | False L | False NI | True null: T / inconclusive |
|---|---|---|---|---|---|
| 5-draw windows (33-ii, 33-iii) | 0 / 0.02 / 0.05 / 0.10 | 0.025 / 0.030 / 0.043 / 0.052 | 0 | 0.010 / 0.015 / 0.040 / 0.018 | 1.00 / 1.00 / 1.00 / 0.94 (inconclusive 0.06 at 0.10) |
| 3-draw windows (MV-mix (ii), (iii)) | same | 0.007 / 0.037 / 0.050 / 0.060 | 0 | 0 / 0.018 / 0.015 / 0.010 | 1.00 / 1.00 / 0.94 / 0.45 (inconclusive **0.06 at 0.05, 0.55 at 0.10**) |
| 3-draw whole run (33-i, MV-mix background) | same | 0.013 / 0.018 / 0.043 / 0.052 | 0 | 0 / 0.010 / 0.018 / 0.020 | 1.00 / 1.00 / 0.95 / 0.44 (inconclusive **0.05 at 0.05, 0.56 at 0.10**) |

How to read the table:
- **False T** is at or below 0.05 within Monte-Carlo error (SE 0.011). Two values sit at the edge: 0.060 for the 3-draw windows and 0.052 for the 5-draw windows and the 3-draw whole run, both at draw SD 0.10.
- **False NI** is ≤ 0.04.
- **False L at Δ = 0 is 0 by construction.** L needs every 95 % CI above 0 and no tie.
- **Under a true null, the 3-draw cells become "inconclusive" more than half the time at a draw SD of 0.10**, as FR §1.2 (b) expected.

**Issues for FR / A8 / A1 (not settled in code):**
1. **A8: whole-run cells need a day table** `days.csv` (`analysis.DAY_COLS`: run_id, metric_cell, day, num, den, kept, VM, VI). RUN_TABLES v1 has only the run-level `primary`, so the block bootstraps and the per-day VM unit cannot be formed from it. `metrics.run_metrics` already returns the fields.
2. **A8/FR: the comparator interface.** The driver takes `tuning = {matrix cell: {arm: {J, excess}}}`. Which J_tune term ranks C⁻ per cell is not fixed. A6 §74 says "the cell's tuning windows", while the tuning record is per feeder, with m_i, m_ii and m_iii. MV-mix uses one C for all three endpoints.
3. **A1/A8: arm names.** The roster has B8_30min and B8_inf in 33-iii but plain B8 in 33-ii. The driver maps variants L30 and Linf to the suffixes, and a mismatch raises.
4. **FR: [x] for a VM-only loss.** A slot that is L through VM harm has a cost point near 0, which enters the [x] range. Also, in the "outperformed" rule, "VM and VI both 0" is detected only as exact zeros.
5. **My readings:**
   - The [a]/[b]/[c] class is taken from the code before the item-9 relabel ("exceeds prediction"), so that [d] can overlap T, as §5.2 says.
   - When [a] = 0, the first clause present carries "of 6 comparisons".
   - The droop sentence's [±x]/[±v] (4 cells, one number) is not filled.
6. **Holm resolution needs B ≥ 999.** A bootstrap p cannot fall below 1/(B+1). Production uses B = 10,000.

## 11. Analysis interfaces and D-028 §6 (prompt `2026-12-24_B0_score_day_table.md`, A5; `FR_ruling_B24_B25.md` §6.1, §6.2)

**90 protocol tests pass.**

| Item | Done | Test |
|---|---|---|
| 1. Tuning input | `analysis.tuning_from_record({feeder: A8 record})` applies the A6 §1.4 rule with no VM penalty. **Ranking:** m_ii for 33-ii, m_iii for 33-iii, m_i for 33-i, and the equal-weight mean of the three for MV-mix. **TOST excess:** each endpoint's own family mean (`EXCESS_TERM`): background → m_i, (ii) → m_ii, (iii) → m_iii, T5 → m_ii; read by `Analysis.excess(mc, comp)`. **Infeasible arms:** kept with J = +∞ and excluded from the choice; this raises an error only if every arm of C⁻ is infeasible. **Errors:** an arm of C⁻ missing from the record (e.g. B0) raises "no tuning score", and so does a winner without m_i/m_ii/m_iii. **Record layouts accepted:** `selection.terms`, `winner_terms`, or `terms` (for untuned B0). A8 should use one of these. | `test_tuning_from_record_ranks_by_the_cells_own_family` (VM penalty ignored; MV-mix equal weights; infeasible excluded; missing B0 raises) |
| 2. Tab. S-ALL | `Analysis.s_all_full(extras)` and `s_all_column` cover every FR §6.1 metric (`SALL_METRICS`): cost (P3/P4), VM (P1), VI (P2), J_rev (S1), T_ε (S2), its censored fraction, J_mix (S3), J_ss (S4), mult-adds, wall median and p99 (P5), memory S, writes U, tuning CPU-h, offline CPU-h, n_box (D5), and D4 (projection activity, δ_out). Each column carries its direction, a reference block and marks (rule §6.1). A metric without data raises. A metric not defined in a cell prints "not defined in this cell". | `test_s_all_full_every_metric_every_cell` |
| 3. Droop clause (D-028 §6.1) | `outcomes.droop_clause(F4)`. **[x1]–[x2]:** min and max of the six signed B0 − B1 cost points. **[v] / [r]:** VM falls / rises that are significant after Holm F4. If v = 0 the clause reads "fell in none"; if r = 0, ", rose in [r]" is deleted. `abstract_counts(..., f4=...)` fills it, and the driver passes F4. | `test_abstract_vm_only_losses_and_droop_clause` |
| 4. [c′] (D-028 §6.2) | `c_vm` counts L slots where cost harm is not shown under every procedure. **[x]:** uses cost-harm losses only. **Wording:** "(x %; c′ via violation-minutes)"; "(via violation-minutes)" if c′ = c. | same, and `test_abstract_partitions_sum_to_six_and_d_overlaps` |

**Metrics that A8's tables do not carry** (`analysis.NOT_IN_RUN_TABLES`; these must be passed as `extras` per arm, or the column raises):
- mult-adds per tick;
- wall time per tick, median and p99;
- memory S and writes U;
- tuning CPU-h and offline-initialisation CPU-h;
- D4 projection-active fraction and δ_out.

**Readings to confirm (FR):**
- **Descriptive S-ALL CIs for per-window or per-run secondaries** use hier_boot + draw_t in 5-draw cells and two_stage + draw_t in 3-draw cells. Per-day metrics of whole-run cells use the cell's block set.
- **Draws without data** for a secondary metric are dropped for that column; for example, J_rev needs repeat windows.
- **Reported, never marked:** p99 wall time, T_ε censored fraction, n_box and D4, because no direction is given for them.

**§11 addendum: FR_ruling_B24_B25 §7, draw rule for S-ALL.**
- `s_all_column` now prints "n of N draws" for every arm (`column["draws"]`).
- A "ci" column is marked only if every non-reference arm has the same draw set and n ≥ 3. Otherwise it carries no marks and its note reads "unmarked: unequal or < 3 draws".
- Paired CIs use only the draws the two arms share.
- A draw lost to failed runs is dropped the same way.
- Test: `test_s_all_draw_rule_fr_section_7` covers one arm missing a draw, a draw lost to failures, and a cell with only 2 draws. All 91 protocol tests pass.

## 12. Zero variance and empty metrics (prompt `2026-12-24_zero_variance.md`, A5)

**95 protocol tests pass.** The orchestrator's script `scratchpad/orch/zero_se.py` now runs without error in all three cell types.

**1. Zero variance (se = 0).**
- **p-values at the t limit** (`stats.p_tost`, `p_ni`, `p_diff`, and the new `p_one_sided_lower`, which F1 uses and which had the same division):

  | Test | Limit p |
  |---|---|
  | TOST | 0 strictly inside ±margin, else 1 |
  | Non-inferiority | 0 below the margin, else 1 (equality gives 1) |
  | Difference, Δ = 0 | 1 |
  | Difference, constant Δ ≠ 0 | 0 |

- **Is the constant-Δ ≠ 0 limit safe?** It is the exact limit, and it can only occur if the arms differ by the same amount in every (draw, seed) run.
  - With 3 or 5 draws, that is a real, deterministic shift in the simulated runs, so "significant" is correct within the simulation.
  - It says nothing about draws not simulated. The row is printed "identical in every run", so readers see that the CI is degenerate.
- **Bootstrap p-values** need no change. A degenerate bootstrap gives the +1-corrected p: NI 2/(B+1), difference 1.
- **Other divisions checked:**
  - required margin = f·se (gives 0);
  - `tost` and `vm_noninferior` are comparisons only;
  - `autocorr` is already guarded;
  - `best_marks` uses strict inequalities, so identical arms are joint best and none is "best";
  - the `_pct` ceiling division is printed only if lo > 0.
- **"identical in every run"** is printed on NI and difference tests and on Contrasts (cost and VM).
- **Holm resolution.** The floor of 2/(B+1) means a test can pass Holm only if 2m/(B+1) ≤ 0.05. The minimum B is:
  - F2: 479;
  - F3: 159;
  - F4: 799;
  - F5: 1,399.

  `run()` reports `holm_resolution`. Production uses B = 10,000.

**2. Repeat windows.** J_rev, T_ε and the censored fraction read "not defined: no repeat windows in the drawn schedules" when no window of the cell has first = False. If repeats exist but the values are missing, the column still raises.

**3. Tests.**
- `test_zero_violation_minutes_everywhere_through_the_driver`: 0 VM and 0 VI for every arm in every cell, run through F2–F5, E, the abstract (m1 = 6, "fell in none"), the wording ("rests on cost alone") and Tab. S-ALL (all joint best).
- `test_cell_without_repeat_windows_and_missing_repeat_data`.
- `test_ordinary_ties_b7_equals_u1_n3_equals_comparator`.
- `test_arm_with_every_run_failed_and_tuning_ties`.

**4. Other ordinary inputs tried:**

| Input | Before | Now |
|---|---|---|
| B7 (L = 0) identical to U1 in cost | ran | ran; F4 B7 − B0 runs; B7 is in the reference block |
| N3 identical to its comparator | crash on se = 0 | T, flagged "identical"; no audit or escalation (Δ = 0 is not "below") |
| Comparator = B0 (default synthetic case), so N3 − C and N3 − B0 coincide | — | runs |
| An arm whose every run failed in a cell | crash ("no draws") | `void_interval` (CI ±∞, p ≥ 0.5); codes "inconclusive (run failures: 50)"; F3 rows too |
| Equal tuning scores | — | the C⁻ order decides (tested) |
| All-NaN secondary values for one arm | mean-of-empty warning | NaN without the warning |

**Not tried here:**
- a day with every tick masked (kept = 0); it is harmless in the sums, but whole-run runs with zero J_nc would raise by design;
- the loader path, which is A8's `tests/test_e2e_tables.py`.
