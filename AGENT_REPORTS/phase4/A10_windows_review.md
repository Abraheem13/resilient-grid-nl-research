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
