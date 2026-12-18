# A8 — Phase 1 entry condition 3: validated GFM case and IEEE-39 `AndesEnv` diagnosis

- **Agent:** A8, Software Engineering and Reproducibility Lead
- **Date:** 2026-12-18
- **Covers:** Phase 1 entry condition 3 (FR §7): one validated GFM case, the I-014 diagnosis, and the I-018 diagnosis; also a compute estimate for C-B.
- **Status:** **COMPLETE** for I-014 (root cause found, workaround validated) and for I-018 (diagnosed). **PARTIAL** for the GFM case:
  - One case is validated: Kundur plus a 200 MVA REGF1 unit (about 3.6 % of generation).
  - No microgrid-scale or high-share case is validated. At 25 % share, ANDES default GFM parameters give an unstable 0.6–1.2 Hz inter-area mode (§3.4).

Labels: **[MEASURED]** means run by me in this container. **[ANALYSIS]** means my reasoning. **[SOURCE]** means read from a verified record.

## 0. Environment and reproducibility

| Item | Value |
|---|---|
| Python | 3.13.18 in a scratch venv made with `uv venv`. The venv was deleted at the end. |
| Packages | andes 2.0.0, numpy 2.5.5, scipy 1.18.1, sympy 1.14.0, kvxopt 1.3.3.4, pandas 3.1.2, openpyxl 3.1.5, gymnasium 1.4.0 |
| Package check | `andes.rl` needs `gymnasium`, which is not installed by default (`pip install andes[rl]`). |
| Source check | The installed `regf1.py`, `regf2.py`, `routines/tds.py` and `rl/env.py` are byte-identical (`cmp`) to GitHub tag `v2.0.0`, commit `eda5163c`. `calc_h` and `do_switch` are unchanged on `master` as of 2026-12-18. |
| Host | 4 vCPU, 15 GB RAM. Timings are single-process with `OMP_NUM_THREADS=1` and the host idle unless stated. |
| Scripts | `/tmp/claude-0/s/127954732872/scratchpad/a8p1/scripts/` (r1–r8 for I-014, g0–g8 for GFM) |
| Logs and cases | `/tmp/claude-0/s/127954732872/scratchpad/a8p1/out/` (logs `regf1.txt`, `regf2_mf015.txt`, `regf2_mf4.txt`; generated `.xlsx` cases) |
| Rebuild | `uv venv -p python3.13 v && VIRTUAL_ENV=$PWD/v uv pip install andes==2.0.0 gymnasium`, then `v/bin/python scripts/<script>.py` |

## 1. I-014: IEEE-39 `AndesEnv` crash with zero action — root cause found

**Reproduction [MEASURED].** Command: `r1_repro.py ieee39/ieee39_full.xlsx {0.1|0.01}`.
- dt = 0.1 s: the run terminates at t = 0.200 s ("Time step reduced to zero").
- dt = 0.01 s: it terminates at t = 12.000 s.
- Kundur at dt = 0.1 s reaches 20 s.

This matches the Phase 0 finding exactly. Plain segmented `ss.TDS.run()` calls fail in the same way without `AndesEnv` and without any action setter (`r2_segment.py`). So the `paux` action is **not** the cause.

**Root cause [MEASURED, from the `r3`/`r5` debug traces]: floating-point "micro-steps" combined with zero-time-constant PSS states.**

1. Each `AndesEnv.step` sets `TDS.config.tf = dae.t + dt` and resumes the run.
   - With the default fixed step h = 1/30 s, three steps from t = 0.1 end at t = 0.19999999999999998, not 0.2.
   - `TDS.calc_h` clamps the next step to `tf − t` = **2.78e-17 s**.
   - At dt = 0.01 s, the drift reaches 2.1e-13 s near t = 12 s. There the step is clamped to a registered switch time. The stock `Toggle` (GENROU_1 trip at 12 s) is **disabled (u = 0)**, but its switch times 11.9999/12/12.0001 s are still registered.
2. At h ≈ 1e-17 s the implicit-trapezoid Newton step does not converge.
   - The largest correction is 4.7e6, in `F1_x` of **IEEEST** (`Lag2ndOrd` with A1 = A2 = 0, i.e. zero-time-constant states). Their ITM rows scale with h, so the Jacobian entries are about 1e-17.
   - The retry keeps the same clamped h until `deltat < deltatmin`, and the run is then busted.
3. Micro-steps also occur in Kundur (21 per 20 s at dt = 0.1). Kundur has no IEEEST, so they converge harmlessly.
   - Disabling all 10 IEEEST units in IEEE-39 makes stock segmented stepping reach 20 s (`r8_ieeest_off.py`).
   - Disabling the PSS is a diagnostic only, not a fix: it changes the model.
4. Physically nothing happens in the zero-action episode. All `GENROU.omega` values stay at 1.0 for 20 s in both continuous and stepped runs. The crash is purely numerical.

**Workaround (validated) [MEASURED]:** `scripts/andes_snap_patch.py`.
- (a) `TDS.do_switch` is wrapped so that, after each accepted step, `dae.t` snaps to `config.tf` or to the next switch time if it is within 1e-9 s.
- (b) `AndesEnvFixed.step` computes segment ends on a rounded grid, `round((k+1)·dt, 9)`, instead of `dae.t + dt`.
- Results (`r6_validate_fix.py`): IEEE-39 at dt = 0.1 s (h = 1/30) and dt = 0.01 s (h = 10 ms) reach **t = 20 s, truncated, not terminated**, for 2 episodes each including `reset()`. The trajectories equal a continuous TDS run (max |Δf| = 0).
- (a) alone is not enough: segment ends that drift to 11.99999999999997 s overshoot the 12.0 s switch time.
- A no-code alternative also works with stock code: use dyadic grids (h = 1/32 s with dt = 0.125 s, or h = dt = 1/64 s). Both reach 20 s.
- `g_scale = 0` does **not** help.

**Cost after the fix [MEASURED]:** IEEE-39 stepping costs 7.0–7.8 ms/step at dt = 0.1 s (0.07 s wall per simulated second) and 4.2 ms/step at dt = 0.01 s (0.42 s/sim-s).

**Recommendation:** use `AndesEnvFixed` plus the snap patch, or a dyadic grid, for every ANDES RL or segmented run. The bug is upstream and unfixed on `master`. Report it upstream only with user approval (I did not contact anyone).

## 2. GFM model semantics read from source (ANDES 2.0.0) [SOURCE + MEASURED]

- **Source of REGF1/REGF2.** The docstrings say: "Implementation of EPRI Memorandum, D. Ramasubramanian, 'Proposal for suite of generic grid forming (GFM) positive sequence models'". That memo is **UNVERIFIED**: it is not reachable and has no DOI.
- **REGF1 droop.** `dw = w0·wdrp·(PIplim_y − Psen_y)`, with powers on the **100 MVA system base**, not the unit base Sn.
  - The P-limit PI adds a factor: effective droop = wdrp·(1 + KIplim·Tpm) = 0.033 × 1.75.
  - Check [MEASURED]: with KIplim = 0, the steady-state ΔP is 4.3 MW, against 4.28 MW predicted for a 3.3 % droop on 100 MVA. With defaults it is 2.5 MW, against 2.45 MW predicted with the 1.75 factor.
- **REGF2 (VSM).** The integrator `INTw` has T = mf·wdrp. That gives `Pref − Pe = mf·dω/dt + (ω−1)/wdrp` (system base), so **mf = 2H on 100 MVA** [ANALYSIS from source].
  - The default mf = 0.15 means H = 0.075 s, which is negligible. This explains A7's finding that raising mf "barely moved the nadir".
  - A7's unit was also at its Pmax (Sn = 100 MVA, p0 = 100 MW), so its response was saturated.
- **Load steps.** `Alter` on `PQ.Ppf` is a **no-op** under the default `PQ.config.p2z = 1` (constant impedance). The ANDES `PQ` docstring says to set p2p = q2q = 1. All load steps below use constant-power loads. A7's `gfm_test3b.py` "load step" was therefore inactive; its disturbance was the gentrip.

## 3. Validated GFM case: "Kundur + REGF1 @ bus 7"

### 3.1 Case definition

The base system is ANDES bundled `kundur/kundur_full.xlsx` (4 × 900 MVA GENROU, TGOV1, EXDC2, no PSS). The stock `Toggler` is disabled. Loads are constant power in TDS. Builder: `g2_validate.py` (also saved as `out/kundur_regf1_bus7.xlsx` by `g8_bench.py`).

| Parameter | Value | Source |
|---|---|---|
| Location | Bus idx 7 (name "3", 230 kV); new PV `PV_GFM`, p0 = 100 MW, q0 = 0, v0 = 1.0, Q limits ±200 Mvar | Case choice (as in A7) |
| Rating | Sn = 200 MVA (50 % loaded, so there is headroom; Pmax = 1.0 pu = 200 MW) | Case choice |
| rf, xf | 0, 0.2 pu (unit base) | ANDES 2.0.0 REGF1 defaults [SOURCE: tag v2.0.0] |
| wdrp, Qdrp | 0.033, 0.045 | same |
| Tr, Te, Tpm | 0.005, 0.005, 0.025 s | same |
| KPi, KIi / KPv, KIv | 0.5, 20 / 3, 10 | same |
| KPplim, KIplim / KPqlim, KIqlim | 5, 30 / 0.1, 1.5 | same |
| Pmax/Pmin, Qmax/Qmin | ±1.0 pu (unit base) | same |
| dwmax/dwmin, Vdip, fn | ±75, 0.8, 60 Hz | same |
| Disturbance | +100 MW on PQ_0 (bus 7) at t = 1 s; tf = 20 s | Case choice |

The parameter source is the ANDES 2.0.0 model reference, verified as the tagged source file. **No peer-reviewed parameter set was verified.** The upstream EPRI memo is UNVERIFIED.

### 3.2 (a) Small-signal analysis [MEASURED, `ss.EIG` at the pre-event point]

- 65 states, **no eigenvalue with Re > 1e-6**, and 3 zero eigenvalues (angle reference and integrators).
- Least-damped oscillatory mode: −0.142 ± j4.39 (0.70 Hz, ζ = 3.2 %). This is Kundur's inter-area mode and is also present without the GFM.
- Fastest mode: |λ| = 847 s⁻¹ (−41.5 ± j846, 134.7 Hz, ζ = 4.9 %), from the REGF1 inner loops.
- Kundur with REGF2 (Sn = 200, mf = 0.15 or mf = 4) is also stable: max Re = 0, ζmin = 3.2 %.

### 3.3 (b) Step-size consistency, +100 MW load step [MEASURED, `out/regf1.txt`]

COI frequency is inertia-weighted over the GENROUs. RoCoF is the worst value over a 100 ms or 500 ms sliding window in the first 2 s after the event. Settling time is measured to ±10 mHz of the final frequency.

| Step h | Nadir (Hz) | RoCoF100 (Hz/s) | RoCoF500 (Hz/s) | Settling (s) | GFM Pe peak (MW) | V7 min (pu) |
|---|---|---|---|---|---|---|
| 1/30 s (default) | 59.7983 | −0.1393 | −0.1344 | 10.91 | 128.5 | 0.9760 |
| 10 ms | 59.7983 | −0.1387 | −0.1344 | 10.91 | 128.5 | 0.9770 |
| 1 ms | 59.7983 | −0.1385 | −0.1345 | 10.91 | 131.6 | 0.9768 |
| 0.5 ms (reference) | 59.7983 | −0.1384 | −0.1345 | 10.91 | 132.0 | 0.9768 |

- Against the 0.5 ms reference, the nadir differs by < 0.01 mHz at every step. RoCoF100 differs by −0.88 mHz/s (1/30 s), −0.28 (10 ms) and −0.03 (1 ms). Settling time differs by ≤ 1 ms.
- **Not converged at coarse steps:** the GFM's sub-second power peak is 3.5 MW lower at 1/30 s and 10 ms (2.7 % of the step). The 134 Hz inner-loop mode is not resolved there.
- REGF2 gives the same picture (`regf2_mf015.txt`, `regf2_mf4.txt`):
  - nadir difference 0, RoCoF difference ≤ 0.9 mHz/s;
  - mf = 4 raises the 100 ms RoCoF to −0.142 Hz/s (−0.139 at mf = 0.15), with the same nadir.

**Verdict.**
- Frequency metrics (nadir, RoCoF, settling) are step-converged at h = 10 ms.
- Inverter current or power peaks, and anything about inner loops, need h ≤ 1 ms.
- I recommend **h = 10 ms for C-B frequency-control studies, with a 1 ms cross-check per configuration**.

**(c) Wall clock per simulated second [MEASURED, idle, single process, `g8_bench.py`].**

| Run type | 1/30 s | 10 ms | 1 ms | 0.5 ms |
|---|---|---|---|---|
| Continuous TDS (s wall / sim-s) | 0.062 | 0.278 | 2.44 | 5.23 |

| `AndesEnvFixed` stepping | Cost |
|---|---|
| dt = 0.1 s, h = 10 ms | 30 ms/step = 0.300 s/sim-s |
| dt = 0.1 s, h = 1 ms | 272 ms/step = 2.72 s/sim-s |
| dt = 0.02 s, h = 10 ms | 5.9 ms/step = 0.294 s/sim-s |

With the load step and constant-power loads, 10 ms costs 0.36 s/sim-s.

### 3.4 High-share variant: not validated [MEASURED, `g3`/`g4`/`g5`]

I replaced G2 (900 MVA, 700 MW; GENROU_2 + TGOV1 + EXDC2 removed) with a GFM using default parameters, giving about 25 % share.

- **REGF1 and REGF2 (any mf from 0.15 to 8) are small-signal unstable.**
  - With constant-impedance loads: +0.64 ± j3.96 (0.63 Hz).
  - With constant-power loads: +5.7 ± j7.5 (1.19 Hz).
  - The participating states are GENROU 1/4 rotor states and REGF `PIvd_xi`. This is an inter-area/voltage-loop interaction in a system without PSS, not a VSM-inertia issue. mf has no effect.
  - Raising Qdrp moves the mode right to the edge without fixing it: max Re is +0.27 at Qdrp = 0.1 and +0.05 at Qdrp = 0.2. KPv = 6, KIv = 20 gives +0.10.
- REGF3 is unstable at 17 Hz and REGCV1 at 394 Hz.
- **A high-share or microgrid GFM case needs a tuned, sourced parameter set (and probably PSS on the remaining machines).** This is the main open item for C-B. Kundur at 3.6 % GFM share is too weak a GFM presence to evaluate inertia/damping adaptation [ANALYSIS].

## 4. I-018: the REGF2 ~77 Hz mode is a parameter issue that the coarse step hides

**Reproduced [MEASURED].** Kundur + REGF2 with defaults, Sn = 100 MVA, p0 = 100 MW at bus 7 gives an eigenvalue of **+6.465 ± j485.24 (77.23 Hz)**.
- Participation: `udLag_y` 0.41, `uqLag_y` 0.37 (Te output lags), plus `delta`, `Psen`, `INTw` (0.04 each).
- **The eigenvalue is genuine, so this is a parameter (model) problem, not a numerical one.**

What moves the mode (`g6_regf2_diag.py`):

| Change | Rightmost eigenvalue |
|---|---|
| Loading 10–100 % (xf_sys = 0.2) | +6.1 to +6.5 (unchanged) |
| xf·100/Sn = 0.1 (Sn = 200, or xf = 0.1) | stable |
| xf_sys = 0.2 at 100 % loading (Sn = 200, xf = 0.4) | +6.84 |
| mf ≥ 0.5 (T_int = mf·wdrp ≥ 16.5 ms, at least 3× Tr and Te) | stable |
| dd = 0, Tpm | no effect |
| KPv↓, KPi↓, Te↑ | worse |

[ANALYSIS] The default VSM frequency loop is as fast as the inner loops: T_int = 0.15 × 0.033 = 4.95 ms, against Tr = Te = 5 ms. That violates time-scale separation when the coupling reactance on the system base is ≥ 0.2 pu. A 77 Hz mode is also outside the validity range of a phasor (RMS) model, so the instability should be designed out, not studied.

**How the time step hides it [ANALYSIS, exact ITM amplification of λ].**

| Step h | |G| per step | Apparent growth rate | Apparent frequency |
|---|---|---|---|
| 1/30 s | 1.0033 | +0.10 s⁻¹ (true +6.47) | 13.8 Hz |
| 10 ms | — | +0.94 s⁻¹ | 37.6 Hz |
| 1 ms | — | +6.11 s⁻¹ | 75.8 Hz |

Time domain with a +100 MW step [MEASURED, `g7_regf2_tds.py`]:
- mf = 0.15 diverges at **every** step, but later at coarse steps: t = 1.33 s at 1 ms, 2.25 s at 10 ms, 2.58 s at 1/30 s.
- mf = 1.0 is stable at all three steps.
- Without a disturbance and with exact initialisation, the mode is not excited within 3 s at any step.

**Rule:** check every GFM configuration with EIG before any time-domain run. A stable TDS at 1/30 s is not evidence of stability.

## 5. Compute estimate for a C-B study [ANALYSIS on MEASURED unit costs]

**Formula:** wall time = configurations × seeds × episodes × T_ep × c(h) / parallel efficiency.

**Unit cost c(h):** 0.30–0.36 s per simulated second at h = 10 ms, and 2.4–2.7 s at 1 ms. These are single-process, Kundur-size figures. IEEE-39 is about 1.2× and was not measured with a GFM.

**Parallel scaling on this container is poor [MEASURED].** Three concurrent runs each slowed from 0.36 to 0.70 s/sim-s (10 ms) and from 2.3 to 4.8 s/sim-s (1 ms), so effective throughput is about 1.5× one process. The 4 vCPUs probably share physical cores [ANALYSIS].

**Example study.** 8 configurations (NL + multi-forgetting RLS + NLMS/regime bank + oracle bank + tuned fixed gain + 3 K2 ablations) × 10 seeds × 300 episodes × 20 s = 4.8e5 simulated seconds.

| Integration step | Single-process CPU time | Container (≈1.5× throughput) | RTX 5080 workstation |
|---|---|---|---|
| h = 10 ms | 4.8e5 × 0.33 ≈ **44 CPU-h** | **≈ 29 h wall** | ≈ 44 / N_cores h, e.g. ≈ 6 h with 8 effective workers at equal per-core speed |
| h = 1 ms | 4.8e5 × 2.5 ≈ **330 CPU-h** | ≈ 220 h wall (**infeasible**) | ≈ 40 h with 8 workers |

- The GPU does not help ANDES, which is CPU-bound. The learner's own compute is not included, and I did not measure it.
- The workstation CPU core count and speed are unknown. That is an input needed from the user.
- **Recommendation:** run at 10 ms on the workstation's CPU cores, with 1 ms spot checks (about 5 % of episodes). Halve the cost with T_ep = 10 s if the regime events allow it.

## Issues identified
1. **I-014 resolved (cause found, workaround validated).** The cause is a floating-point micro-step at segment or switch boundaries together with the zero-time-constant IEEEST states. The bug is upstream (ANDES 2.0.0 and `master`). Every ANDES RL wrapper must use `andes_snap_patch.py` or dyadic grids.
2. **I-018 diagnosed.** It is a parameter problem: the REGF2 default mf = 0.15 means H = 0.075 s and T_int ≈ Te. The coarse step hides it by cutting the apparent growth rate from 6.5 to 0.1 s⁻¹.
3. **New (Major, fidelity):** `Alter` on `PQ.Ppf` does nothing under default loads (p2z = 1). A7's Phase 0 GFM "load step" was inactive. Every disturbance script must set p2p = q2q = 1, or alter `Req`/`Xeq`.
4. **New (Major, feasibility for C-B):** at 25 % GFM share in Kundur, all ANDES default GFM models are small-signal unstable (inter-area 0.6–1.2 Hz with REGF1/REGF2). The only validated case has 3.6 % share.
5. **New (Minor):** REGF1/REGF2 droop and inertia act on the 100 MVA system base, not on Sn, and REGF1's effective droop is wdrp × 1.75 with defaults. Parameter tables must state the base.
6. **New (Minor):** parallel throughput on the container is about 1.5× with 3–4 processes. Any budget that assumes 4× is optimistic.

## Open questions
1. Which verified source provides a high-share or microgrid GFM parameter set, including VSM H/D and inner loops? Candidates are the WECC REGFM_A1/B1 specifications and NERC GFM guidance, but their hosts are blocked here.
2. Should C-B accept a PSS-equipped Kundur (PSS parameters need a source) or a custom microgrid? A custom microgrid needs sourced line and machine data.
3. What are the workstation's CPU core count and model?

## What I could not do
- No microgrid-scale case. There was no sourced parameter set, and the 25 % share case is unstable with defaults.
- No validation against a published reference response. EPRI and WECC documents are unreachable; `docs.andes.app` is blocked (HTTP 403).
- No peer-reviewed GFM parameter set was verified.
- No GitHub issue search for I-014 (the API returned no result). Nothing was reported upstream.
- I did not profile IEEE-14 (Phase 0 R3), and I did not time IEEE-39 with a GFM.

## Sources consulted
| Source | Status |
|---|---|
| ANDES 2.0.0 source: `models/renewable/regf1.py`, `regf2.py`, `routines/tds.py`, `daeint.py`, `rl/env.py`, `models/static/pq.py`, `routines/eig.py` | **VERIFIED**: installed files are byte-identical to GitHub tag v2.0.0 (commit eda5163c); PyPI andes 2.0.0 is GPL-3.0-or-later, uploaded 2026-03-12 |
| H. Cui, F. Li, K. Tomsovic, "Hybrid Symbolic-Numeric Framework for Power System Modeling and Analysis," IEEE Trans. Power Syst. 36(2):1373–1384, 2021, DOI 10.1109/TPWRS.2020.3017019 (ANDES) | **VERIFIED** via api.crossref.org |
| D. Ramasubramanian (EPRI), "Proposal for suite of generic grid forming (GFM) positive sequence models" (memorandum cited in the REGF docstrings) | **UNVERIFIED** (not reachable, no DOI) |
| Bundled cases `kundur/kundur_full.xlsx` and `ieee39/ieee39_full.xlsx` (ANDES 2.0.0) | Data as shipped in the verified package |
| Phase 0: A8 and A7 gate-0 reviews; ISSUE_TRACKER I-014 and I-018 | Internal |
