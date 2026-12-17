# A8 — Gate 0 review (Software Engineering and Reproducibility Lead)

| Field | Value |
|---|---|
| Reviewer | AGENT 8 |
| Date | 2026-12-17 |
| Verdict | **PASS WITH ERRATA** |

Labels: **[MEASURED]** = run by me in this container. Runs were made on 2026-12-17 on an idle CPU (load average 0.16). Scripts are in `/tmp/claude-0/s/127954732872/scratchpad/a8/scripts/`, mainly `andesenv_dt.py`. **[ANALYSIS]** = my reasoning.

## 1. Scope reviewed

- **Read:** A1 §2 (items 6, 11–15, 19, 20) and §4; A7 (complete); A4 (§2, the O1–O7 "Experimental validation" rows, §5 scoring); my own A8 report.
- **Primary checks re-run myself:**
  1. `andes.rl.AndesEnv` (ANDES 2.0.0) step cost on Kundur and IEEE-39 at control intervals dt = 0.1 s and dt = 0.01 s.
  2. The source of `andes/rl/env.py`.
  3. A fetch of upstream CleanRL `ppo.py` from `raw.githubusercontent.com`.

## 2. Responses to criticisms of my report

| # | Criticism (source) | Response | Corrected statement / evidence |
|---|---|---|---|
| R1 | A7 and A8 disagree on whether ANDES-in-the-loop RL is feasible (A1 §2 item 11) | **Accept A1's reconciliation, and add measurements.** The difference comes from the control interval and the integration step. My 7–17 s per simulated minute was continuous TDS at a fixed 10 ms integration step. A7's 6 ms/step is `AndesEnv` at a 0.1 s control interval with the ANDES default integration step of 1/30 s. | **Erratum to A8 §6.1** [MEASURED, idle, `AndesEnv`, Kundur `kundur_full`, tf = 20 s]: at dt = 0.1 s the cost is **6.4 ms/step**, i.e. 3.9 s wall per simulated minute. At dt = 0.01 s it is **2.1 ms/step**, i.e. 12.6 s wall per simulated minute, and the result is the same whether the integration step is 1/30 s or a fixed 10 ms. So "interactive-stepping overhead not measured" is now measured. Stepping at a 10 ms control interval costs about 1.7× continuous TDS (12.6 vs 7.4 s per simulated minute). **Corrected conclusion:** 10⁶ RL steps cost about 1.8 CPU-h of env time at dt = 0.1 s, and about 0.6 CPU-h at dt = 0.01 s (but that covers only 2.8 h of simulated time). On-policy RL with ANDES in the loop is **feasible on CPU for Kundur-size systems**. My original sentence "too slow as the inner environment of on-policy RL" holds only for budgets of ≥10⁶ steps on larger cases at 10 ms with many seeds. |
| R2 | (new, found during this review) Is `AndesEnv` generalisable beyond Kundur? | **New issue, not raised by others.** [MEASURED] `AndesEnv` on `ieee39/ieee39_full.xlsx` with a zero action (`SynGen.paux` = 0) **terminates as a crash**: reward = −100 (the crash penalty), `success` False. It crashes at t = 0.2 s when dt = 0.1 s and at t = 12 s when dt = 0.01 s, and also with `tds_config={"criteria": 0}`. Continuous 60 s TDS of the same case succeeds (A8 §6.1). | Segmented stepping on IEEE-39 is **not yet working**, and the cause has not been diagnosed. Every compute budget that assumes ANDES IEEE-39 RL (A7 E2, A4 O1) rests on an unverified environment. This is a Phase 1 blocker to resolve before any IEEE-39 RL design (owner: A8/A7). |
| R3 | IEEE-14 is slower than IEEE-39 and this is unexplained (A1 item 12) | **Accept that it is unexplained.** | Not profiled. In Phase 1 I will profile Newton iterations per step and the model set (exciters/PSS) before using IEEE-14 timings for budgets. |
| R4 | Licences: A8 marked them UNVERIFIED (A1 item 15) | **Accept A7's verification.** | ANDES is GPL-3.0-or-later and grid2op is MPL-2.0 (A7 §1.1, from LICENSE files and PyPI). A8 Open Q4 is closed. |
| R5 | Seed count (A1 item 14) | **Accept.** | Replace A8 §8.3 "≥ 5–10 seeds" with A7's rule: **≥ 10 seeds for headline results, ≥ 5 for ablations.** |
| R6 | Torch pin (A1 item 19) | **No change.** | 2.10.0+cu128 remains primary and 2.15.0+cu132 the alternative. The choice is decided by the user's `nvidia-smi` output (§4). |
| R7 | Free disk (A1 item 20) | **Accept.** | This was housekeeping. The caches have since been cleared. I deleted my `v312`, `vjax`, `vpin` and download directories and will delete the remaining venvs after this review. |
| R8 | (self-found) A8 §5.2 said upstream CleanRL could not be fetched | **Erratum.** The 403 came from the `github.com` web host, which A7 reports as blocked. `raw.githubusercontent.com` works. | [MEASURED] `https://raw.githubusercontent.com/vwxyzjn/cleanrl/master/cleanrl/ppo.py` returned HTTP 200 (312 lines, `import gymnasium as gym`). **Corrected:** upstream CleanRL single-file scripts are reachable and gymnasium-based. They were not run. Only the PyPI 0.4.8 sdist is obsolete. |
| R9 | CMS per-tick cost; owner RD/A8 (A1 item 6) | **Accept ownership.** | Phase 1 will measure the worst-case per-tick latency (all levels updating at once), mean and p99, single thread, and compare it with the control interval. This follows A5 E25, not App. C. |

## 3. Assessment of other reports (software/compute claims)

### A7 — Experimental Feasibility. Sound and well-sourced. Errata needed:

1. **E2 budget (§6, row E2)** assumes "ANDES IEEE-39 with GFM/VSG units" at about 60 steps/s. Neither part of this has been demonstrated:
   - `AndesEnv` crashes on `ieee39_full` (R2).
   - No bundled case contains REGF/REGCV models, and a naive insertion failed initialisation (A1 item 13).
   - **E2 should be labelled an extrapolation from Kundur without GFM.**
2. **"PPO 62 steps/s on AndesEnv"** was measured under load ≈ 4.1. My idle figures are `AndesEnv` 6.4 ms/step and SB3 PPO overhead about 0.5 ms/step (CartPole: 1,990 steps/s), which suggest roughly 140 steps/s idle [ANALYSIS, not measured with PPO]. **A7's CPU-h figures are therefore conservative (upper bounds),** which A7 already states.
3. **§1.1 ANDES row:** "20 s TDS takes 0.9–1.6 s" uses the 1/30 s default step. At a fixed 10 ms the cost is about 2.4–2.6 s per 20 s (A8 §6.1). The integration step should be stated next to every timing.
4. **E4 (10 TFLOP/s effective on the RTX 5080)** is labelled an assumption, which is correct. It is conservative [ANALYSIS]. My CPU check is consistent with A7's 44 CPU-h per run: the MLP benchmark gives 6 × 1.3×10⁵ params × 1,024 samples × 235 steps/s ≈ 1.9×10¹¹ FLOP/s. No change needed.
5. **§11 "api.github.com blocked"** is consistent with my evidence. Correct.

### A4 — Research Opportunities. Errata needed (feasibility claims):

1. **O1 "Experimental validation" row (line 73)** cites "ANDES 2.0 `REGF2`/`REGCV1` models on Kundur and IEEE-39 … (7–8 s wall per simulated minute; A8 §6.1)". **This is a misattribution.** My timings were for stock cases **without** any GFM/VSG model. No GFM model has yet been run successfully in ANDES (A1 item 13), and IEEE-39 RL stepping currently crashes (R2). Corrected wording: "GFM/VSG case authoring and validation in ANDES is an unproven Phase 1 prerequisite. Timings for stock Kundur/IEEE-39 without GFM are 7–8 s per simulated minute at 10 ms."
2. **§5 Feasibility scoring (line 362)** says "O1: ANDES feasible." It should read "**conditionally** feasible", pending (a) a working GFM case and (b) working IEEE-39 segmented stepping. The O1 feasibility score should carry this risk.
3. **The O4 row** ("ANDES/reduced-order models with scheduled inertia; CPU-feasible") is plausible. ANDES 2.0.0 has an `Alter` timed parameter-change model (`andes/models/timer.py`), but I have **not** tested whether it can change machine inertia mid-simulation. This should be marked untested.
4. **The O5 row** (pandapower ~25 ms, OpenDSS 0.06–0.42 ms per solve) is correctly sourced. There is no issue.

## 4. Missing critical information for Phase 0

- **Not missing, but blocking Gate 1 feasibility scoring:** the user's workstation details (OS, driver via `nvidia-smi`, CPU cores, RAM). These determine the torch pin, the Windows/Linux install path, and whether E2/E3 are feasible. The question is already listed in A1 §5 P1-5.
- **Recommend adding to Phase 1 entry criteria** (these are not Phase 0 gaps):
  1. A working ANDES GFM/VSG case with a reproduced reference response.
  2. `AndesEnv` (or a custom wrapper) stepping IEEE-39 for the full horizon without crashing.

  Both are needed before O1 can be ranked on feasibility.

## 5. Verdict: **PASS WITH ERRATA**

Reasons:
- The Phase 0 software/compute picture is complete and evidence-based. The stack installs on Py 3.12/3.13, sm_120 support is verified at wheel level, blocked hosts are identified, and CPU budgets are measured.
- The errata (R1, R2, R8; A4 O1 attribution and feasibility; A7 E2 labelling) change the **confidence attached to O1/ANDES-IEEE-39 feasibility**. They do not change any Phase 0 conclusion in a way that would mislead Phase 1, provided they are logged.
- None of the problems is critical enough for FAIL.
