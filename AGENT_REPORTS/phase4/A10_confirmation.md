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
