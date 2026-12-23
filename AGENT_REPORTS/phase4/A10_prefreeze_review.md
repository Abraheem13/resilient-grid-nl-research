# A10 — Independent pre-freeze review of the plan v2.7 and the claim-deciding code

| Field | Value |
|---|---|
| Reviewer | A10 (adversarial; no deference to earlier rulings) |
| Date | 2026-12-23 |
| Objects | `prereg/preregistration.md`, `prereg/thresholds.yaml` (v2.7); `src/cvvbench/{protocol,runner,data/seeds.py,control}/` (skipped: `runner/costing.py`, `run_timing.py`, WSL2 guide) |
| Rules | No learning arm run; no `prereg/SHA256SUMS`; no git; no code or plan edited |
| Status | COMPLETE |


## 0. Verdict

**Not freeze-ready.** The statistics module is close to the plan, and every rate I tested at the boundary is nominal in the 5-draw cells. Three things block the freeze:

1. **The analysis layer that turns runs into claims does not exist yet.** This covers the tuning winner, the comparator, the F2 roster, and Holm for F3 and F4. The plan's freeze package lists it (§A17 C).
2. **The MV-mix whole-run confidence interval resamples only seeds.**
3. **The comparator rule does not exclude N3 itself.**

The disclosures (I-066, I-071, I-072, D-025) are plain enough.

**Evidence.** Scripts and logs: `/tmp/claude-0/s/127954732872/scratchpad/a10p4/` (`synth1–5.py`, `synth3.log`, `synth4.log`, `synth5.log`). I used the repository venv with `PYTHONPATH=src` and no byte-code writes. Only synthetic arrays were used: no simulator, no learner, no tuning or evaluation draw.

## 1. Findings, ranked

### BLOCKS FREEZE

| # | File:line | Finding | Proposed fix |
|---|---|---|---|
| B-1 | plan §A17 C (line ≈ 588) vs `src/cvvbench/` | The package is said to include "the analysis scripts". These are missing:<br>• the tuning driver (Sobol point → hyper-parameter mapping, J_tune, winner choice);<br>• `to_runspec` (named in `runner/matrix.py:5`, not defined);<br>• comparator selection (A6_tuning_schedules §74);<br>• the step from run outputs to `Paired` objects, `Contrast`s and families.<br>`outcomes.apply_family` implements only F1 and F2: F3 and F4 raise `ValueError` (`outcomes.py:343-362`; `synth1.py` test 5). The plan says F3 and F4 are Holm-adjusted (lines 465-466). Code written after the freeze would decide which contrasts enter F2, and therefore every Holm threshold. | Write and hash the driver before the freeze, **or** enumerate the F2/F3/F4 rosters (cell × contrast × endpoint × arm) in `thresholds.yaml` and have `apply_family` refuse any other roster. Implement F3/F4 Holm. Either way, write the analysis code against synthetic runs before the freeze and hash it. |
| B-2 | `stats.py:129-139`, `:222-232`; plan line 370; P4 (MV-mix background is a whole-run endpoint) | A whole-run endpoint has `n_windows = 1`, so the two-stage bootstrap resamples **only seeds**. In synthetic tests at the true boundary (Δ = +0.25), the false-"T" rate is **0.067** with no draw effect, **0.45** with a between-draw SD of 0.05 and **0.38** with 0.10 (`synth4.log`). Even for the MV (ii) windows, draws-as-strata gives 0.34 to 0.47 false-T when a draw effect of 0.05–0.10 exists (`synth3.log`). The 5-draw paths are nominal (0.047, 0.043). | MV-mix background: use the 33-i 7-day block bootstrap (already coded) within draws. All MV-mix codes: also require the draw-level t-interval (df 2) or report "conditional on the three drawn schedules" **inside the printed label**, not only in Methods. Fix this before the freeze, without outcome data. |
| B-3 | plan line 440; A6_tuning_schedules line 74 | The comparator is "the best non-oracle arm of the cell's arm set". Set R and set F contain N3 (and N0–N2 in 33-ii). If N3 ranks first on the tuning windows, the contrast is N3 − N3 ≡ 0, and TOST prints T. If N1 ranks first, the "benchmark" contrast is in fact an ablation. | Text: "the comparator is chosen among the label-free non-NL arms B1–B6, B9, B10 of the cell's set; N0–N3 are never comparators". Add a code assertion. |

### FIX BEFORE FREEZE

| # | File:line | Finding | Fix |
|---|---|---|---|
| F-1 | `outcomes.py:384`, `:237`, `:245` vs `stats.py:385` | Key mismatch. `g2_ceiling` returns `boot_lo` and `boot_hi`; `outcomes` reads `lo` and `hi`. Passing A5's ceiling dict straight in does two things:<br>• the family-E half-ceiling test silently prints "not applicable (no positive value demonstrated)" where the true result is "pass" (`synth5.log`);<br>• `decide` raises `KeyError`.<br>This silently disables the one discriminating test in the label cells. | Use one key set, and make the code refuse a ceiling dict without its CI. |
| F-2 | `outcomes.py:127`, `:156-157`, `:149-150` | `vm=None` gives "ok", so a T is declared **without** a VM test, and F2 loses that test (`synth1.py` test 1). `ceiling=None` prints "T" and `claim_name` returns "equivalence" (test 2), the exact word the plan bans in label cells. | Every cell has VM NI and a ceiling (plan item 1, item 3), so make both mandatory. |
| F-3 | `outcomes.py:176`, `:194-207` | Win pattern (i) and the item-9 (ii) fallback use the **tuning-draw** comparator gap. The plan (line ≈ 452) asks for the 90 % CI of (N3 − U1) **on evaluation data**. In a test, the same evaluation data gave "exceeds prediction" at a tuning gap of 0.01 and "T" at 0.30 (`synth2.py`). | Make `vs_u1` (evaluation) mandatory. Keep the tuning gap only for the TOST margin, as P-11 requires. |
| F-4 | `stats.py:225` | The procedure is chosen from `n_draws` (≥ 5 → hierarchical bootstrap plus draw-t, otherwise two-stage). A 33-ii cell with a missing draw switches inference silently (`synth5.log`: 4 draws → `two_stage`). | Fix the procedure per cell. Raise an error on a missing draw (the plan re-runs failed runs once). |
| F-5 | `configs/methods/arms.yaml` (no `B1` entry); `runner/run_one.py:226`; `protocol/budget.py:21`; `matrix.py:84` | B1 droop is "tuned" (3 dims, 32 trials), but its ranges and scales are not declared anywhere the code reads. `DroopParams` only validates 0 ≤ d_db < d_s ≤ 0.10 and 0 < γ_r ≤ 1. `thresholds.yaml` `tuned_dims` omits B1, B7 and B8. B7 is not in `TUNED`, and A6's rule "B7 and B8(∞) reuse B8's configuration" is not coded. This matters most for FR item 6. | Declare B1's ranges (lin or log) in `arms.yaml`, generated from code like the other arms. Code the B7/B8 reuse. Align `thresholds.yaml`. |
| F-6 | `data/seeds.py:43`, `protocol/stats.py:57` | Tuning, evaluation and frozen entropy unlock on the **existence** of `SHA256SUMS`, not its validity. `manifest.frozen()` checks only the files listed, and the test manifest lists only the two prereg files. Code changed after the freeze is recorded (`code_tree_sha256` in every run manifest) but never refused. | List `code_tree_sha()` in `SHA256SUMS`. Have `run_one` refuse a mismatch on non-timing draws. Have `seeds.root()` call `manifest.frozen()`. |
| F-7 | plan line 499 (OC-1), line 506 (OC-8), line 464 | "Every learner vs B0 and vs best Tier-1" and "per tagged family window" do not fix how many tests F2 holds. | Enumerate the roster (see B-1). |

### MANUSCRIPT

| # | Where | Finding | Fix |
|---|---|---|---|
| M-1 | plan line 541 | The long-form template opens "We report a pre-registered, gated benchmark". The ruled abstract correctly drops this, and I-072 says G2 is not a pre-registered test. | Use "a gated benchmark whose learner evaluation was pre-registered after the value gate was computed". |
| M-2 | OC-11 / F4; plan line 556 | Cover-letter emphasis on OFO vs droop has three problems:<br>• the cost c(t) is the OFO's own objective;<br>• droop is local, while OFO uses all six DER voltages and a model;<br>• the +44–46 % figures come from **untuned** droop and were known before the freeze.<br>A hostile reviewer will call this near-tautological and not new. | See §3 (FR item 6). |
| M-3 | §A4.5, §A10.2 | Readability: N-V / N-V (marginal) / KR-2 / label cell / G-2 cell / family E. | Main text: one table, plain words, codes in the Supplement. |
| M-4 | plan line 370 | "Conditional on the drawn schedules" appears only in Methods. | Put it in every MV-mix row (B-2). |

### MINOR

- `stats.bca_ci` is a "sensitivity check" with no rule for disagreement. State "reported, never changes a code".
- Constants are duplicated between code and YAML (`stats.py:37-48`, `matrix.py:92`, `:126`). No test asserts they are equal. Add one.
- The `intervals` draw-t estimate is the mean of draw means, while the bootstrap uses the per-window mean. They are equal only for balanced draws (33-iii event counts). Assert balance or state it.

## 2. Answers to the six questions

1. **Plan against code.** See B-1, B-2 (the plan does not give a CI for a whole-run MV endpoint, and the code falls back to seeds), F-1 to F-7. Implemented as written: the TOST/power rule, the per-procedure codes, the D-023 O-1/O-2 handling, Holm F2 with the VM link, label cells, the mandatory sentence (code form "0.25 % of the no-control cost"), audit (a)–(d), the escalation plan, the ladder switches, and the seed tree.

2. **Fairness.**
   - Trials are equal per dimension: N3 gets 64 for 8 dims, B6 gets 32 for 4. This is fair per dimension, but N3 gets more absolute search, which A1's limitation text already admits.
   - Start values: F_IV arms start from the 36-day Γ̂₀; B2 and B3 are exempt by design (declared).
   - The droop is the most exposed arm: undeclared ranges (F-5), only 3 dims, judged on the OFO's own cost.
   - B7 runs untuned unless the reuse rule is coded. That biases OC-7 (value of a prompt label) and the B7 reference line.
   - I found no information leak in the code I read. I did not audit `run_one` line by line.

3. **Inference.** Yes, a path can print a claim the data would not support. MV-mix gives false T at 34–47 % under modest draw effects, and 6.7 % even without them, for the whole-run endpoint (B-2). There are silent "T without VM" and "equivalence" paths (F-2), a silently skipped discriminating test (F-1), and a degenerate N3-vs-N3 comparator (B-3). The 5-draw cells hold their level (0.047 / 0.043 at the boundary).

4. **Post-hoc freedom.** These could still change after the freeze without leaving a trace:
   - the analysis driver and the family rosters (B-1);
   - the droop ranges (F-5);
   - which comparator set is meant (B-3);
   - which ceiling dict is passed (F-1);
   - whether `vm` or `vs_u1` is supplied (F-2, F-3);
   - running on changed code: recorded per run, but not refused (F-6).

5. **Disclosure.**
   - I-066: plain (headline range, the "cannot be shown" sentence).
   - I-071: plain (mandatory sentence, label rule).
   - I-072: plain in Methods, but not in the long-form template (M-1).
   - D-025: plain (the Methods sentence at plan line 303).

6. **Publishability.** It is publishable in Energies as a gated benchmark, if the gate, the certified-vs-uncertified safety pair and the classical contrasts lead. In my judgement the most likely causes of rejection are, in order:
   1. the guest editor reads "AI-enabled" and sees no AI benefit;
   2. "pre-registered" claims made after the value gate was known (M-1);
   3. a confirmatory test whose margin exceeds the value at stake, with the null resting on gates the authors computed themselves;
   4. one synthetic-PV 33-bus feeder plus one MV feeder, quasi-static SIL;
   5. the density of the statistical apparatus.
   FR's figure of about 30 % desk-reject risk is plausible.

## 3. Comments on FR's open points

1. **33-i block length.** Require a claim under both 7-day and 28-day blocks (13 blocks per draw is enough for a percentile CI of a ratio). The rule is fixed and only ever makes T harder, so it is neutral and cannot be tuned. Note that the code fixes 7 days at `stats.py:47` and must be changed.
2. **J_ss.** No objection.
3. No comment.
4. Use "0.25 % of the no-control cost" everywhere (code and abstract). "J_nc" is unreadable in an abstract.
5. **Removing "restoration".** Confirm it (KR-1).
6. **Strength of the comparison.**
   - (a) The full table is acceptable as **descriptive** only, if three conditions hold: every arm × metric declared now; the best value marked per column, with oracles marked separately; no test and no ranking language beyond the pre-registered ones.
   - (b) The present droop plan is **not** strong enough to carry a leading place. Its ranges are undeclared (F-5), it is local where OFO uses a model and all DER voltages, and it is scored on the OFO's own objective. If it is to lead:
     - declare the ranges;
     - tune with the same trial rule;
     - report VM and VI as co-primary for that contrast;
     - state the information asymmetry and that the untuned −44 to −56 % was known;
     - never quote the untuned figure as the result.

## 4. Not checked

- `runner/costing.py`, `run_timing.py` and the WSL2 guide (excluded by the prompt).
- The estimator internals (`estimators/*`), schedules generation and A7's design questions.
- `run_one.py` beyond the arm, dither and freeze gates.
- The test suite: I did not run it.
- Plan lines A3–A7 beyond spot checks.
- The 33-i block-bootstrap coverage: FR's and A5's simulations exist, and I did not repeat them.
