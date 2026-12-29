# A10: review of the changes after the "freeze" verdict (96925d1..00d956e, native Windows fallback)

**Diff read:** `git diff 96925d1..HEAD -- src scripts configs tests` (read-only).
**Tests run:** one process, run by me: `tests/test_golden.py`, `test_golden_tolerance.py`, `test_data.py` and `test_env.py`. Result: **32 passed** (`/tmp/claude-0/s/127954732872/scratchpad/a10p2/win_tests.log`).
**Not done:** no learner run, no SHA256SUMS created.

## 1. Linux stays bit-identical: yes
- **Untouched:** `run_one.py`, the controllers, the estimators, the plant and the metrics.
- **What changed on Linux:** file I/O only, and it behaves as before.
  - `checkpoint.replace` and `unlink` are a plain `os.replace` / `unlink` when `os.name != "nt"`.
  - The explicit `encoding="utf-8", newline="\n"` equals Linux's defaults.
  - `offline`, `pool`, `probe` and `osc_record` only swap to `checkpoint.replace`.
  - `_env` keeps the old `/proc` and `os.kill` paths on Linux.
- **`manifest.code_tree_sha`:**
  - It now hashes the POSIX relative path plus the file bytes, sorted by path parts.
  - The value differs from the old one, but nothing frozen depends on the old value: SHA256SUMS does not exist yet, and run ids and golden hashes do not contain it.
  - The bytes are hashed.
  - The text-file line-end check in `workstation.ps1` protects the hash on Windows. The PC's zip download keeps LF.
- **`rebuild.restore_low24`:**
  - The restore is exact when each rebuilt double lies within 2²³ − 1 ulp of the frozen one (relative ≈ 1.9·10⁻⁹).
  - A sign change or a larger gap gives wrong bytes. `build_inputs --restore` then **refuses** on the SHA-256 and deletes the temporary file.
  - Correct.
- **Strict golden:** test_golden passes on Linux.

## 2. Tolerance rule: CHANGE (accept the principle, with the stricter bound binding)
**Diagnosis: the failure is cancellation, not divergence.**
- U2 − U1 on the MV-mix background is 2.47·10⁻⁶ % of J_nc, i.e. 2.5·10⁻⁸ of J_nc.
- A rounding difference of a few ulps in each cost (≈ 10⁻¹⁶ relative) becomes ≈ 4·10⁻⁹ relative to the difference. The observed 2.3·10⁻⁹ matches that.
- Measured against the cost that enters it, the difference is 5.8·10⁻¹⁵ percentage points (pp). The numerator is about 9·10⁻¹⁷ of the daily reference cost.
- Every episode cost aggregate passes at 10⁻⁹ relative.
- "Relative to itself" is the wrong scale for a difference of two nearly equal costs.

**Ruling:**
1. **Values in % of J_nc that are a difference of two costs: |Δ| ≤ 10⁻⁹ pp** (absolute). This is the stricter version, and it is the binding bound. The orchestrator's J_nc scale alone would allow 10⁻⁷ pp. 10⁻⁹ pp is 8 orders of magnitude below the 0.25 pp margin and 7 below the printed precision (0.01 %).
2. **Their daily numerators: |Δ| ≤ 10⁻¹¹ × that day's reference cost (`day_den`).** This is the same 10⁻⁹ pp.
3. **The keys are enumerated in `golden.py`, not judged:** `primary`, `ratio_of_sums`, `x_window` and `day_num` of every cost endpoint (J_exc, J_exc_W, J_post).
4. **Everything else stays at 10⁻⁹ relative,** including the episode cost aggregates of both arms that enter each difference, so that a real divergence still fails there. Ints, bools and strings stay exact.
5. **The same rule applies to the post-freeze check.**
6. **Plan (Compute) states:**
   - the rule;
   - the four values above;
   - that it was set **after** the Windows failure was seen, before the freeze, with no learner run and no evaluation draw involved;
   - that it is a numerical-reproducibility tolerance, not an outcome rule.
- **Favours:** neither side. The bound is far below every decision quantity.

## 3. Post-freeze golden check
- **Wrappers stop correctly.** `workstation.sh` and `workstation.ps1 run` stop before the launcher if the check fails.
  - `Invoke-Uv` returns only the exit code (the output goes to `Write-Host`).
  - `make_golden --post-freeze-check` refuses before the freeze and when the reference is missing. It also requires vm_flag and v_int in every episode.
- **No leak.** The check uses non-learning arms on the timing draw 2000 only (`golden._run` refuses learning arms). It prints at most 20 differences of those arms.
- **Gap (W-1, Medium, fix before the freeze for the native-Windows route):**
  - `scripts/launch.py` does not check that a passing check exists. A direct `uv run python scripts/launch.py …`, or `CVV_CHECKED=1` in `workstation.sh`, starts production runs unchecked.
  - **Fix:** the launcher refuses its first run stage unless `postfreeze_check.json` reads `passed: true` for this `platform_tag()` and this `code_tree_sha()`.
  - The post-freeze reference sits in `tests/`, outside the code-tree hash. Its sha256 should be written into the result file and the launch log.

## 4. SimBench disclosure: no usable data
- **`VMV_mvr_x2.low24.bin`:** 31 464 × 3 bytes, the low 24 mantissa bits only. Sign, exponent and the leading 28 mantissa bits are absent, so without the rebuild these are noise.
- **`tolerance_draw2000.json`:** a few per-day aggregates (sum, |x|, x², min, max) of cost, |p| and |v_true| on draw 2000. These are not a reconstruction.
- **Plan text to fix (low):** the §A17 C sentence "no SimBench-derived values are committed" should read "only low-24-bit residues of one frozen input and per-day aggregates of timing-draw episodes are committed".

## 5. Verdicts (timing on the PC still open in both cases)
- **WSL2 / Linux route: freeze holds.**
- **Native Windows route: freeze after these items:**
  - the item 2 rule, coded with a test and declared in the plan;
  - W-1, the launcher requiring a passing post-freeze check;
  - the §4 sentence.
- **Separately:** the PC's Application Control policy currently blocks the unsigned `.venv\Scripts\python.exe`, and WSL is not installed. Neither route runs until the administrator acts.

## Confirmation (2026-12-29; read-only; repository working tree)
- **Tolerance rule (`golden.py`): confirmed.**
  - The rule is coded exactly as ruled in §2:
    - `COST_DIFF_ENDPOINTS` = J_exc, J_exc_W, J_post;
    - `PP_KEYS` = primary, ratio_of_sums, x_window, compared in absolute terms at `PP_TOL` = 1e-9 pp;
    - `day_num` is compared element by element against 1e-11 × the reference `day_den`, and the comparison is refused unless both are per-day arrays.
  - Everything else still goes through `_cmp` at 1e-9 relative. That includes the episode cost aggregates of every arm and VM/VI. Ints, flags and labels stay exact.
  - The post-freeze result is built with the same `compare`.
  - `test_cost_difference_rule_a10` checks the boundaries:
    - the four Windows values pass, although they fail the old rule;
    - +2e-9 pp fails in all three PP keys;
    - +2e-11 × `day_den` fails;
    - a 1e-8 change in an episode cost still fails;
    - VM stays on the relative rule.
- **Launcher gate (W-1): confirmed, for Linux above all.**
  - `launch()` calls `check_postfreeze` after `check_freeze` and `check_env`, before the lock and before any stage. No switch skips it; `--status` and `--plan` do not call it.
  - `verify_result` refuses each of these cases:
    - a missing or unreadable result file;
    - the wrong version;
    - `passed` not true;
    - another `platform_tag`;
    - another `code_tree_sha`;
    - a missing reference SHA, or a post-freeze reference changed since the check.
  - It applies equally on `linux-x86_64`, where the check compares against the Linux reference itself.
  - The result paths agree: the launcher reads `<results>/../postfreeze_check.json`, which is `$HOME_DIR/postfreeze_check.json` in both workstation scripts.
  - `test_launcher_needs_a_passing_post_freeze_check` covers missing, failed, other-platform and changed-reference results, and the pass. The coordinator reports `tests/test_launch.py` at 14 passed on 82b7e14; I did not re-run it.
  - The `CVV_CHECKED` shortcut in `workstation.sh` no longer bypasses anything.
- **Plan (Compute, §A17 C): confirmed.** The rule, its numbers and its timing (set after the failure was seen) are declared. So are the launcher gate and my §4 sentence.
  - **Note, not blocking:** the "Production PC" bullet still says "WSL2 is not yet installed". The user now reports Ubuntu installed, so A1 should update that factual line.

**Verdict: freeze, for the WSL2/Linux route (first) and, given that the Windows test runs of this commit pass, also for native Windows (reserve).** On both routes, production starts only after the post-freeze golden check passes on the PC itself. The timing checkpoint on the PC is still open.
