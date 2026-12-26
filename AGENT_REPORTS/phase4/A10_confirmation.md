# A10 confirmation before the freeze, part 1 (commit ddf6dd0)

**Copy checked:** `/tmp/claude-0/s/127954732872/scratchpad/recheck/conf_A10`. Synthetic data only, one process at a time, no git, no SHA256SUMS.
**Probes:** in `/tmp/claude-0/s/127954732872/scratchpad/a10cf/`: `fill.py` with `dropfail.log`, `comphalf.log` and `allinc.log`; `fix_chk.log`; and `f4chk.py`.
**Not covered:** part 2, the FR §9.10 code.

## 1. My findings, checked in the code and the plan
| # | Status | Evidence |
|---|---|---|
| N-1 inputs bound | **Closed** | `Analysis._bind`: after the freeze, the G2 inputs come only from `configs/analysis/g2_inputs.yaml`; any other `entropy` or `B` raises `FrozenInputError`; audits are read from a file only; escalated cells are never an argument. Residue: R-2. |
| N-2 droop "+0.00 %" | **Closed** | `dropfail.log`: "the droop comparison failed (run failures)." |
| N-3 failure slot in [d] | **Closed** | `comphalf.log`: d = 0, f = 1. |
| N-4 draw SD | **Closed** | `Analysis.draw_sd` matches FR §8.3: per-draw paired estimate, ddof 1, nearest SD with ties going up, and "outside the simulated range" above 0.10. |
| N-5, N-6 wording | **Closed** | `allinc.log`: "inconclusive in 6 of 6 comparisons; 1 was unexpectedly better"; "non-inferior in all 6". |
| N-7 failures named | **Closed in the abstract** ("(1 with run failures)") | Label residue: R-1. |
| N-8 stale curve-centre text | **Closed** | The plan no longer carries the stale 0.975 text. |
| N-9 B7 dimensions | **Closed** | Disclosed in `thresholds.yaml` l. 348. |
| N-10 BCa | **Closed** | `Analysis.bca` is wired for window cells (FR §9.3 item 7). |
| N-11 wording | **Closed in the rule** (§A13 rule 13) | Residue: R-3. |
| N-12 long form | **Closed** | FR §8.7 text is in the plan at l. 604. |
| B-1 analysis layer | **Closed** | `scripts/analyse.py` with `launch.py`, `Analysis.run`; F-1 to F-4 re-probed (`fix_chk.log`). |
| F-6 lock | **Closed** | `analyse.check_freeze`; the `entropy` bypass is removed. |

## 2. Lock and launcher
I found only one way to select on something other than the frozen rule.
- **R-2 (Low, fix):** C⁻ is ranked from the m_i, m_ii and m_iii terms in `tuning_record/<feeder>.json`.
- `launch.py` logs the record's sha256 (16 hex characters, l. 401). `analyse.py` only re-logs it (l. 133, 308): it never compares it with the launch log, and it never re-derives the terms.
- Editing the terms would therefore change the comparator without changing any run id.
- **Fix:** `analyse.py` should refuse a record whose sha differs from the one in the launch log, or re-run `tuning.evaluate` on the tuning folders.

Escalation and audit decisions come from the same point-form function on the core tables. I found no other free choice.

## 3. FR §8 and §9: does anything favour our method without disclosure?
No. Only two rulings favour N3, and both carry counterweights in the code and in Methods:
- **§8.10**, [k] needs every procedure: `worse_j` and `worse_any` and [k'] are coded (`outcomes.py` l. 327–330, 644).
- **§8.12**, ranking on tuning draws.

§9.1–§9.10 favour the null or neither side. §9.10's tuning rule applies to every arm alike, and the per-arm count is disclosed.

**R-1 (Low, fix).** Under D-027 §4, a failed comparator voids every contrast of its cell, which is the ruled rule. The labels then print "**run failures: 0**": in `f4chk.py`, B0 − B1 and the F5 VM NI rows of B4–B8 in 33-iii. The droop clause drops that slot with "run failures".
- FR §8.6 requires naming whose runs failed.
- **Fix:** the label should read "(run failures: comparator B2, 10)".
- Note: the FR §8 header ("either arm of the contrast") is narrower than D-027 §4. Pick one sentence.

**R-3 (Low, plan text).** The §A1 rows l. 17 and l. 20 (the quoted primary-contribution sentence) still say "pre-registered". Rule 13's default is "pre-specified (hash-recorded)". Align them, or mark l. 20 "subject to rule 13".

## 4. Tracker
- **May close:** I-078, I-079, I-080, I-081, I-082, I-093.
- **I-083:** what I checked holds (B1 64 trials, ladder inheritance, 183 days, listed draws). Closing it is A7's call.

## Verdict
**Freeze after R-1, R-2 and R-3.** Each is less than an hour of work, and none changes a rule. Part 2 (FR §9.10) is still pending.

---

# Part 2 (diff ddf6dd0..ab0bd07; FR §9.10–§9.13; plan v2.16)

**Checked on:** the repository at HEAD ab0bd07; `git diff HEAD -- src` is empty. Synthetic rows only.
**Probes:** in `/tmp/claude-0/s/127954732872/scratchpad/a10p2/`: `h1a.py` with `h1a.log`, and `f4chk.py` with `f4chk.log`.

## R-1 to R-3
- **R-1: closed.** Voided labels now name whose runs failed, e.g. "inconclusive (run failures: comparator B2, 10)" for B0 − B1 and for the F5 rows (`f4chk.log`). Note only: the FR §8 header still says "either arm of the contrast", while D-027 §4 (the rule the code follows) voids the whole cell.
- **R-2: closed one way only.**
  - The hash binding is complete: `launch.write_record` writes the sha before the file, and `check_records` runs before every stage; `analyse.check_record_shas` checks the same hashes.
  - The re-derivation is not complete. `analyse.check_folders` requires only that `<results>/tuning` exists. `rederive_records` then returns **"no tuning folder"** for a feeder whose `tuning/<feeder>` is missing, and the analysis goes on.
  - A record and `decisions.json` are both plain files, so they can be changed together. For such a feeder nothing then binds the C⁻ ranking terms.
  - **Must fix (P2-2):** outside `SYNTHETIC_SESSION`, refuse "no tuning folder" for every record present, the escalation record included.
- **R-3: closed.** Plan l. 17 and l. 20 now read "pre-specified (hash-recorded)".

## H1(a)
- **Missing count:** "holds" is impossible. An OK projected run without `n_osc` gives "not shown".
- **Standing event:** "holds" is impossible. Any `n_osc` event, including a "ringing" or "not audited" one, gives "not shown". So does a CERT_BREACH or `n_br` > 0.
- **Failed run:** **"holds" is possible with the failure unnamed (P2-1, must fix).**
  - Mechanism: `run_one` writes `n_osc` for aborted runs too, but `kr5_events` names failed runs only when they have **no** count (`failed_nocount`).
  - `h1a.log`: with one SOLVER_FAIL or ESTIMATOR_FAIL run carrying `n_osc` = 0, the output is "H1(a) holds: … in 3 projected runs." The 4th run is neither named nor counted.
  - This breaks FR §9.11 item 5 ("Runs that failed are named by number in the H1(a) sentence"). A projected run that fails, for example in the solver, is exactly what a safety reader asks about.
  - **Fix:** name every failed projected evaluation run, with or without a count, in both texts.

## Oscillation and S-T rules: is any arm treated differently?
- **Oscillation: no.**
  - `OscRecorder` runs for every arm. It uses the droop step for B1, kind "none" for B_nc, and the OFO step otherwise.
  - In tuning, `n_osc` > 0 makes a trial infeasible for every arm, B1 and B0 included (`tuning._score_trial`).
  - Excerpts and audits are restricted to estimator arms, which matches the KR-5 scope (projected arms).
- **S-T: no.** A run with `n_osc` > 0 ranks last for every arm (FR §9.13 item 2), and a failed run also ranks last.

## D1 to D3
- **D1 to D3 reach no code, the abstract or a claim.**
  - `out["diagnostics"]` is computed last in `Analysis.run`, after every code, the abstract, KR-5 and H1(a), and nothing reads it.
  - `analyse.py` only writes it to `tables/diagnostics.csv`.
  - The status string and the wording rules are FR §9.12's.
- **Note:** `analyse.py` puts the diagnostics into `codes.json` because it writes every key except "abstract". They should be excluded from that file so that the name does not mislead. Fixing this is optional.

## A8's last work (`check_folders`, `Probes`)
- **`Probes`:** it is lazy and re-reads the files on every pass. A missing probe file reads "not stored". A row without a spec raises `KeyError`, so it can never pass silently. Its `NO_ESTIMATE` equals `analysis.NO_ESTIMATOR`. No error found.
- **`check_folders`:** it carries the P2-2 gap above.
- **`SYNTHETIC_SESSION`:** it is a module constant inside the hashed tree. Changing it at runtime is a deliberate bypass, like any monkeypatch. Note only.

**freeze after P2-1 (name every failed projected run in H1(a)) and P2-2 (refuse "no tuning folder" outside synthetic sessions)**

## Closing check (commit fb1aeec)
- **P2-1: closed.** I re-ran `h1a.py` (`a10p2/h1a_fixed.log`). A failed run that carries a count is now named: "1 failed projected run counted only up to the failure (core 33-ii N3 d0 s3 (SOLVER_FAIL))", and the same for ESTIMATOR_FAIL. A failed run without a count is still named. A CERT_BREACH run gives "not shown" and fires KR-5, with the run named.
- **P2-2: closed.** Outside a synthetic session, `rederive_records` now raises `AnalysisRefused` for any record whose `tuning/<feeder>` folder is missing. This includes the escalation record.

**freeze**
