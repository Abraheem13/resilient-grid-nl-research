# A10 recheck before the freeze: commit 769fa58, plan v2.10

**Reviewer:** A10, independent critical reviewer, writing as a strict external Energies reviewer.
**Date:** 2026-12-24.
**Subject:** my frozen copy `/tmp/claude-0/s/127954732872/scratchpad/recheck/A10`, imported with `PYTHONPATH=<copy>/src`.
**Method:** I checked the code, not the table. I read `prereg/preregistration.md` v2.10 (§A1, §A6.3, §A10, §A13, §A14, §A17) and `prereg/thresholds.yaml`. In the code I read `protocol/{analysis,outcomes,stats,tables}.py`, `runner/{matrix,tuning,manifest,run_one}.py`, `data/seeds.py`, `control/droop.py` and `configs/methods/arms.yaml`.
**Rules kept:** synthetic data only. I ran no simulator, no learner and no tuning or evaluation draw, used no git, and created no `prereg/SHA256SUMS`. I did not read A7's report.
**Probes:** all in `/tmp/claude-0/s/127954732872/scratchpad/a10rc/`.
- `fill.py` runs the abstract fill rules on awkward outcomes. Its logs are `allinc.log`, `lostcell.log`, `droopwins.log`, `compfail.log`, `comphalf.log`, `dropfail.log` and `constdiff.log`.
- `rate.py` re-tests B-2. Its logs are `rate_*.log`.
- `fix_chk.py` probes F-1 to F-4. Its log is `fix_chk.log`.
- `dbg33i.py` is a check on one probe.

The tests in the copy also pass: `test_protocol_outcomes.py` 37, `test_a10_fix.py` 20, and 10 named lock, tuning and abstract tests.

Two items are known and in progress, and I do not count them below: mult-adds per tick (I-090), and a constant non-zero difference labelled "identical in every run". The second shows again in `constdiff.log`.

---

## 1. My earlier findings, checked in the code

| # | Finding | Status | Evidence (code, probe) |
|---|---|---|---|
| B-1 | Analysis layer missing | **Mostly closed; the input binding is not closed** | Present: the tuning driver (`runner/tuning.py`: Sobol map, screen, `j_tune`, `select`, `evaluate`, record), `matrix.to_runspec`, the loader (`runner/loader.load_tables/read_tables`) and the driver `analysis.Analysis.run`. The driver covers F2, F3, F4, F5 and E against the enumerated rosters (12/4/20/35/5). `load_config` refuses any other roster. `tuning_from_record` ranks C⁻. Still open: the driver's inputs are not bound by the freeze (new N-1), and the T-row rate printing is missing (N-4). |
| B-2 | MV-mix whole-run CI resampled seeds only | **Closed, re-tested** | `procedures.MV-mix_background = [block7, block28, draw_t_df2]`, and every procedure is required. My re-test at the margin (Δ = +0.25 % J_nc, 400 synthetic worlds, B 999, draw SD of the paired difference 0 / 0.05 / 0.10) gave false-T rates of **0.013 / 0.053 / 0.050** for the background and 0.065 / 0.058 for (ii) at SD 0.05 / 0.10. The old path gave 0.38–0.45. This agrees with A5's Tab. S-RATES within 1 SE (`rate_*.log`). |
| B-3 | Comparator could be N3 | **Closed** | `outcomes.NEVER_REFERENCE`. `load_config` refuses a C⁻ that holds any of these arms. `select_comparator` asserts the rule. The test `test_n3_ranked_first...` passes. |
| F-1 | Ceiling key mismatch | **Closed** | `stats.check_ceiling` refuses the keys `boot_lo`/`boot_hi` and a ceiling given as a mean only (`fix_chk.log`). |
| F-2 | Missing VM or ceiling gave a T | **Closed** | `outcomes.validate` raises when `vm` is None or [], when `ceiling` is None, and when the procedure lists do not match (`fix_chk.log`). |
| F-3 | Tuning-draw gap used in item 9 | **Closed** | `_item9` and the win check use `vs_u1` on evaluation data. `vs_u1` is mandatory, and a missing procedure raises. |
| F-4 | Procedure chosen from n_draws | **Closed** | `_check_draws` requires the expected draw ids, and a missing draw raises. Procedures come from `thresholds.yaml` per cell. |
| F-5 | B1 ranges and B7/B8 reuse | **Closed** (minor residue N-9) | `arms.yaml` B1: 5 ranges, 64 trials, absolute-centre map. `matrix.REUSES_B8`. `n_trials` refuses B7. |
| F-6 | Lock opened on the mere existence of SHA256SUMS | **Closed in the runner; one bypass in the analysis** | `manifest.frozen()` verifies every file hash. `check_code()` covers the code-tree hash (src, configs, scripts, uv.lock). `run_one`, `seeds.root` and `stats.frozen_entropy` call it. Bypass: `Analysis(entropy=…)` accepts any integer (N-1). |
| F-7 | Rosters undefined | **Closed** | `families.*` and `holm_sizes` exist, and the driver checks both. |
| M-1 | "Pre-registered" opening | **Closed on paper** | FR's long-form wording ("pre-registered after the value gate had been computed") is in place. The residue is new item N-11. |
| M-2 | OFO-vs-droop near-tautological | **Closed in code and on paper** | `ofo_droop_wording` allows "outperformed" only if every cost contrast is W and no VM or VI contrast is L. The mandatory caveat names the own objective and the information asymmetry. The untuned −44 to −56 % values are disclosed as known. |
| M-3 | Readability | **Closed on paper** | §A13 item 3: plain words in the main text, codes in the Supplement. |
| M-4 | "Conditional" only in Methods | **Closed in code** | `Analysis.contrast` adds both labels to every MV-mix row (checked in every probe log). |
| minor | BCa | **Closed on paper** | `bca: reported_never_changes_a_code`. `stats.bca_ci` exists but nothing calls it, so it is not reported anywhere yet (N-10). |
| minor | Constants duplicated | **Closed** | `analysis.check_constants() == []`, under test. |
| minor | Draw-t balance | **Closed** | `stats.py` l. 252 raises on unbalanced seeds that the recorded failures do not explain. |

**Summary:** 15 of my 17 findings are closed, judged from the code. B-1 is mostly closed (the statistical chain exists; its inputs are not bound). F-6 is closed for the runner, with one bypass in the analysis.

---

## 2. New findings

### Must be fixed before the freeze

**N-1 (High). The freeze does not bind the analysis inputs.**
- Seven inputs of `Analysis` are free call arguments:
  - `ceilings` (G2 mean, lo and hi per metric cell)
  - `other_weightings`
  - `audits`
  - `escalated`
  - `extras` (Tab. S-ALL)
  - `B`
  - `entropy`
- No frozen entry point reads them from frozen files.
- A script written after the freeze has two possible fates:
  - inside `scripts/`, it changes the code-tree hash, so `frozen_entropy()` refuses to run and the script becomes an amendment;
  - outside `scripts/`, it is never hashed, and it could pass any ceiling, any weighting or any bootstrap entropy.
- An explicit `entropy=` bypasses `frozen_entropy()` entirely, which allows bootstrap seed shopping at the boundary.
- What would go wrong: a hostile reviewer, or the team, cannot show that the ceilings, the weighting and the entropy behind a code were fixed in advance.
- **Fix:** freeze a `scripts/analyse.py`. It reads:
  - the G2 re-run result files, which are already in the §A17 C package;
  - the tuning record, by hash;
  - the run tables;
  - the audit results.

  After `manifest.frozen()`, `Analysis` should refuse any `entropy` other than the frozen value and any `B` other than the one in `thresholds.yaml`.

**N-2 (High). The droop sentence prints a fabricated number when droop fails.**
- When every B1 run fails (`dropfail.log`), the abstract reads "the nominal-model controller changed cost **+0.00 %**; violation-minutes fell in none."
- The cause: `stats.void_interval` has estimate 0.0, and `droop_clause` uses the estimate whatever the slot's code is.
- Partly failed slots (coded "inconclusive (run failures)") also enter [x1]–[x2] with no rule.
- Fill rule 8 has no failure case, so this is a choice that would be made after the results.
- **Fix:** add a ruled case. For example:
  - a slot under the failure rule never enters [x1]–[x2], [v] or [r];
  - if no slot is left, the sentence reads "the droop comparison failed (run failures)";
  - `droop_clause` raises on a void interval.

**N-3 (Medium). An "inconclusive (run failures)" slot can still enter [d] as "unexpectedly better".**
- In `comphalf.log`, the comparator B2 lost one of its 5 draws. That is 20 % of its runs, so the failure rule applies and the slot is coded inconclusive.
- Item 9 was then computed on the 4 surviving draws (draw-t df 3) and fired in CI form.
- As a result, the abstract counts the slot in [d] ("1 were unexpectedly better (0.79 %; …)").
- The failure rule voids a T, but not a "better". That asymmetry is unruled, so either reading would be chosen after the results.
- **Fix:** add one sentence to fill rule 4, either way. My preference: a failure-rule slot never enters [d]; its point estimate still triggers the audit and the escalation.

**N-4 (Medium). Fill rule 12 is not coded, and its quantity is undefined.**
- The rule: "each T row in a 3-draw cell prints the cell's measured draw SD and the simulated false-T rate at the nearest simulated SD".
- Nothing in the code reads `statistics.simulated_rates`.
- "Measured draw SD" is not defined. It could be the SD of the per-draw paired difference, of which arm pair, or on which estimator. That choice could be made after the T rows are seen.
- **Fix:** define it as the SD of the per-draw paired estimates of the row's own contrast, with nearest-SD ties going up. Code it in `Analysis.contrast`.

**N-5 (Low). The code differs from the ruled abstract text.**
- (a) When all 6 VM tests are non-inferior, the code writes "Violation-minutes were non-inferior." Fill rule 5 says "…non-inferior in all 6.", and the 169-word count assumes that form (`droopwins.log`, `dropfail.log`).
- (b) With d = 1, the code writes "1 were unexpectedly better". The template has no singular form, and nothing may be added.
- **Fix:** align the code to rule 5, and rule "was" for d = 1.

**N-8 (Low, plan text). §A17 E and §A17 F item 1 are stale on the curve centre.**
- The code already implements the absolute 0.95–1.05 p.u. centre on both feeders: `droop.d_c_interval(1.025) = (−0.075, 0.025)`, and the `arms.yaml` map says so too.
- The plan still says the code gives 0.975–1.05 "until A6's correction lands".
- **Fix:** update the plan text and the B1 screen counts before hashing.

**N-12 (Medium, ruling). The long-form template's confirmatory and droop sentences are unruled (§A17 F item 2).**
- The long-form template is used in Results and in the cover letter.
- An unruled sentence there is a wording choice that would be made after the results.
- **Fix:** FR rules on both sentences before the freeze.

### Can be disclosed (or ruled cheaply)

**N-6 (Medium). The abstract can contradict itself.**
- A W (a significant gain under every procedure) is classed in [b].
- With 5 inconclusive slots plus that W, the code writes "inconclusive in all 6 comparisons; 1 were unexpectedly better (0.62 %; …)" (`allinc.log`, 33-i).
- A reader sees "inconclusive in all 6" next to a significant gain.
- **Fix, if wanted:** a one-line ruling: "in all 6" is not used when d > 0, so it would read "inconclusive in 6 of 6". Otherwise disclose it in Results.

**N-7 (Low). Failures are written as plain "inconclusive" in the abstract.**
- When the comparator itself fails (`compfail.log`: B2 lost all 33-iii runs), N3's slot is "inconclusive (run failures: 50)", with no fall-back comparator.
- When a whole cell is lost (`lostcell.log`), the abstract says "inconclusive in 3".
- Both are rule-consistent (D-027 §4). Results must say whose runs failed.

**N-9 (Low).** `budget.TUNED_DIMS` lists B7: 2, while `thresholds.yaml tuning.tuned_dims` omits B7 because B7 reuses B8. Make one say what the other says, or note why they differ.

**N-10 (Low).** `stats.bca_ci` is never called, so the "reported" BCa interval appears in no table. Wire it in, or drop "reported".

**N-11 (Medium, hostile reading). The pre-registration cannot be checked from outside.**
- "Pre-registered" rests on SHA-256 values recorded in an internal DECISION_LOG.
- The public time stamp (§A17 C-6) is optional.
- An Energies reviewer cannot verify an internal hash.
- **Recommendation:** deposit the SHA256SUMS on OSF or Zenodo at the freeze. This is outbound and needs the user's go-ahead. Otherwise write "pre-specified (hash-recorded)".

**Information, not a finding.**
- The escalation trigger uses the point estimate ("N3 below every arm of C⁻"). Under a true null with 6 exchangeable arms, it fires with probability ≈ 1/7 per slot.
- In my synthetic null worlds it fired in 33-i in most scenarios.
- It is funded outside the cap, and its worst case (84.5 CPU-h) is in the KR-6 projection. Expect escalations; they are not a sign of a gain.

---

## 3. Hostile reviewer reading

**Can any choice still be made after the results?** Yes, in five places, all listed in §2 as must-fix:
1. the analysis inputs and the entropy (N-1);
2. droop failures in the droop sentence (N-2);
3. failure-rule slots in [d] (N-3);
4. the "measured draw SD" (N-4);
5. the long-form template sentences (N-12).

Everything else is fixed by rule before the learner runs and is enforced in the code:
- comparator selection from tuning draws;
- procedures per cell;
- rosters and Holm sizes;
- the failure rule;
- the escalation comparator;
- the ladder at the checkpoint, from timing only;
- the code lock.

**Abstract fill rules on awkward outcomes** (synthetic, `fill.py`):

| Outcome | Filled text (code) | Verdict |
|---|---|---|
| All inconclusive | "…was inconclusive in all 6 comparisons; 1 were unexpectedly better (0.62 %; exploratory; not audited). Violation-minutes were non-inferior in 1 of 6, inconclusive in 5." | Honest counts, but self-contradictory wording (N-6) and grammar (N-5b) |
| One cell lost (MV-mix N3 all failed) | "…non-inferior … in 3 of 6 comparisons, inconclusive in 3." | Rule-consistent; the failure is visible only in the tables (N-7) |
| Droop better than our controller (B1 becomes C, all L) | "…worse in all 6 comparisons (0.99–1.02 %). Violation-minutes were non-inferior. … the nominal-model controller changed cost +1.00–+1.01 %" | Works, and the loss is not hidden. VM wording differs from rule 5 (N-5a). The "%" next to droop is ambiguous (% of the no-control cost; it could be read as relative), so disclose it |
| Comparator that fails (C = B2, all 33-iii runs lost) | "…non-inferior in 5 of 6, inconclusive in 1." | Conservative and rule-consistent (N-7) |
| Comparator that partly fails, plus a true gain | slot inconclusive (run failures: 10), **and** counted in [d] "unexpectedly better (0.79 %)" | Unruled asymmetry (N-3) |
| Droop arm fails everywhere | "changed cost **+0.00 %**; violation-minutes fell in none" | **Fabricated number** (N-2) |

**Is the droop baseline now fair?** Yes, by the standards an Energies reviewer would apply. Reasons:
- B1 has 5 tuned dimensions and 64 trials, the same trial count as N3.
- Its ranges contain, and go beyond, the transcribed IEEE 1547 Category B ranges.
- Its curve centre is absolute at 0.95–1.05 p.u. on both feeders, and the code now does this.
- The stability screen covers every dead-band pattern.
- Rejected candidates are replaced up to 4× the trial count.
- It is tuned on the same J_tune objective (cost plus the VM penalty).
- It keeps the full ±Q_max box, against 0.9 Q_max for OFO, which is conservative for OFO.
- It is a member of C⁻, so if it is best it becomes N3's comparator, as `droopwins.log` shows.

The remaining asymmetries cannot be removed, and they are disclosed: OFO's own objective, and local versus six-voltage information. A standard-compliant B1-1547 row is planned, but it is the first item dropped if C > 250 CPU-h (the drop is disclosed). A reviewer will want that row, so protect it if the checkpoint allows.

**Is everything known in advance disclosed?** Yes, apart from the open items:
- the untuned droop values (−44 to −56 %);
- the G2 timing (pre-specified, not pre-registered);
- T5 post hoc;
- the 33-ii weighting;
- the shared profile year;
- event-dense tuning;
- about 6 informative MV events;
- the escalation asymmetry;
- the 0.060 false-T rate;
- the compute-cap raise.

The open items are N-11 (internal registration) and the B1-1547 drop rule, which must be stated wherever the row is missing.

## 4. Desk-reject risk: about 25 % (range 20–30 %; was 30 %)

- **Scope fit.** The Special Issue is AI-enabled, and the headline is a null for adaptive estimation. The fit rests on the safety evidence (stability-certified with learning, VM non-inferior) and on the OFO-vs-droop result. The editor must accept a negative AI result.
- **Margin larger than the value at stake in label cells.** This is disclosed and worded as "non-inferiority at 0.25 % of the no-control cost". It is honest, but it invites "why test at all?".
- **Narrow testbed.** Only `case33bw` and MV-rural ×2 are used. IEEE-123 is supplementary.
- **Internal pre-registration** (N-11).
- **Density of the apparatus.** It is improved (M-3), but still heavy for Energies.
- **Mitigation:** FR's advised pre-submission enquiry to the guest editors (C-6, needs the user's go-ahead).

## 5. Verdict

**FREEZE AFTER LISTED FIXES:** N-1, N-2, N-3, N-4, N-5, N-8 and the FR ruling N-12.
- None needs a design change. Together they are about 1–2 days of A5/A8 code and one FR ruling.
- N-6, N-7, N-9, N-10 and N-11 can be disclosed or fixed cheaply.

**Count per severity (new):** High 2 (N-1, N-2); Medium 5 (N-3, N-4, N-6, N-11, N-12); Low 5 (N-5, N-7, N-8, N-9, N-10).

**Top three:**
1. N-1: the analysis inputs (ceilings, weightings, entropy, B) are not bound by the freeze.
2. N-2: the droop sentence prints "+0.00 %" when droop fails.
3. N-3: a run-failure slot can be counted as "unexpectedly better".

**Progress estimate:** about 85 % of the way to the freeze; about 50 % of the whole study (runs, analysis, manuscript).
