# A7 Gate 0 review (Experimental Research Scientist)

**Date:** 2026-12-17

**Verdict: PASS WITH ERRATA** (§5)

**Evidence labels:** [MEASURED] = I ran it in this session. [FACT] = checked at the source. [ANALYSIS] = my reasoning.

## 1. Scope

**Reports read**
- A1 (`A1_theme_mapping.md`): §2 items 11–20, §3 table, §4 items L/N/O/P.
- A4 (`A4_research_opportunities.md`): O1, O2, O5, §4.2–4.4, §5, issues A4-3 and A4-4.
- `ISSUE_TRACKER.md` I-011 to I-013.
- `GATE0_INSTRUCTIONS.md`.

**Re-checked myself**
- The scratch venv `/tmp/claude-0/s/127954732872/scratchpad/a7/venv_grid` still existed (ANDES 2.0.0, Python 3.13.18), so I did not need to recreate it.
- ANDES source at commit 9341e62 (2026-12-08), from a git clone.

**Scripts written for this review:** `/tmp/claude-0/s/127954732872/scratchpad/a7/scripts/` → `scan_andes_cases.py`, `gfm_test.py`, `gfm_test2.py`, `gfm_test3.py`, `gfm_test3b.py`. The eigenvalue and fixed-step checks were run inline.

## 2. Responses to criticisms of my report (A7_experimental_feasibility.md)

### 2.1 I-011 / A1 §2 item 13: grid-forming (GFM) readiness in ANDES 2.0.0

**Resolution: partly accept, partly reject.** Evidence follows.

**(a) Models exist. [FACT + MEASURED]**
- Source files exist for `andes/models/renewable/regf1.py`, `regf2.py`, `regf3.py`, `regcv1.py` and `regcv2.py`.
- Docstrings:
  - REGF1: droop
  - REGF2: VSM
  - REGF3: dVOC
  - REGCV1/REGCV2: "Voltage-controlled VSC with VSG control"
- Release notes:
  - REGF1–3 were added under "v1.7.7 (2022-08-02)".
  - `REGCVSG`, later renamed REGCV1, was added under "v1.3.8 (2021-06-02)".

**(b) No bundled case uses them. A1 is correct. [MEASURED]**
- I scanned all 97 bundled `.xlsx`/`.json` cases. Zero contain a REGF or REGCV sheet.
- The renewable cases present are all grid-following: REGCA1/REGCP1 + REECA1/REECB1 + REPCA1, PVD1, ESD1.
- `kundur_vsc` contains `VSCShunt`, not a GFM unit.
- No test file covers REGF or REGCV. `tests/models/renewable/` holds only REECA1, REECB1 and REGCP1 tests.
- The only documentation hit is a listing in the tutorial `14-inspecting-models.ipynb`.

**(c) "Insertion fails at initialisation" is NOT a general result. I reject that part. [MEASURED]**

Method: add a new PV static generator plus a GFM model linked through `gen=` before `setup()`.

| Case | Models tested | Result |
|---|---|---|
| Kundur (bus 7) | REGF1, REGF2, REGF3, REGCV1, REGCV2 | All five initialise: max \|g\| = 3.9e-08. 10 s TDS completes. |
| IEEE-14 (bus 4) | All five | All initialise: max \|g\| = 6.5e-12. TDS completes. |
| IEEE-39 (bus 16), PV v0 = 1.0 | REGCV1/2 | Initialise |
| IEEE-39 (bus 16), PV v0 = 1.0 | REGF1–3 | "Initialization FAILED". The residual is in `PIqlim_y` (0.424), meaning the reactive power needed to hold 1.0 p.u. hits the Qmax = 1 p.u. limit. |
| IEEE-39 (bus 16), PV v0 = 1.047 (base-case bus voltage) | REGF1–3 | All initialise: max \|g\| = 3.1e-09 |

A1's failure replaced an existing machine while its TGOV1 stayed connected. That is a case-authoring error, not a model defect.

**(d) New risk found: REGF2 defaults are not usable as-is. [MEASURED]**
- Eigenanalysis (`ss.EIG`) of Kundur + REGF2 with default parameters gives a pair of eigenvalues at **+6.47 ± j485 s⁻¹**, an unstable mode at about 77 Hz. Every other variant (none, REGF1, REGF3, REGCV1, REGCV2) has max Re ≤ 0.
- The default TDS step (1/30 s, variable) **hides** this mode: over 0–3 s the bus-7 voltage stays in 0.976–1.005 p.u.
- A fixed 1 ms step shows it: over 0–3 s the voltage swings 0.715–1.272 p.u.
- Kundur's stock line-trip event may also be present in both runs. Both runs used the same case.
- Conclusion: a GFM study needs a validated parameter set and a small fixed time step. RMS results taken at the default step are not trustworthy for REGF2.

**(e) The dynamic response works, but parameter meaning is unverified. [MEASURED, smoke only]**
- Disturbance: Kundur gentrip (the stock Toggle is a line trip at 1 s).
- Adding 100 MW of GFM changes the centre-of-inertia frequency nadir from 58.87 Hz to 59.04–59.07 Hz. This is confounded by redispatch.
- For REGF2, raising `mf` from 0.15 to 1.5 barely moved the nadir (59.055 → 59.067 Hz). RoCoF moved the wrong way (−0.584 → −0.608 Hz/s).
- So the units and semantics of `mf`/`dd` must be confirmed from source and equations before any inertia-adaptation design.
- Wall time per 15 s run was 0.5–10.6 s. REGF1 was slowest, and the host was shared with other jobs.

**Corrected statement (erratum E-A7-1 to my report §0 item 2 and §2.1)**
> ANDES 2.0.0 contains GFM models REGF1 (droop), REGF2 (VSM), REGF3 (dVOC) and VSG models REGCV1/2, but **no bundled case or unit test uses them**. They can be added to Kundur, IEEE-14 and IEEE-39 and initialise if the host PV voltage set-point respects the Q limits. Default REGF2 parameters give an unstable about-77 Hz mode that the default time step hides. GFM studies therefore require hand-authored cases, parameter validation against a published reference response, and fixed time steps of 1 ms or less. That raises per-episode cost by about 10× (measured 9.0 s versus 0.7 s wall for 3 s).

### 2.2 Other criticisms of my report

| # | Criticism | Response |
|---|---|---|
| A1 §2-11 | The ANDES-in-the-loop RL timing (6 ms/step) depends on the control interval and on a case with no GFM | **Accept.** |
| A1 §2-12, §4-O | The E2 budget is extrapolated | **Accept.** See erratum E-A7-2 below. |
| A1 §2-17, §4-N | The 18/100 HIL figure is indicative only | **Accept.** It is a regex count of "HIL/real-time/test-bed" wording, not of verified HIL evidence. |
| A1 §4-L; A4-3, A4-4 | Missing classical multi-rate baselines | **Accept.** See erratum E-A7-3 below. |
| A1 §2-19, §2-20 | Torch pin; disk space | No contradiction. Free disk is now 35 GB (A1 measured), not 59 GB. |

**Erratum E-A7-2 (E2 budget).** With a ≤1 ms fixed step, a GFM episode costs about 3 s wall per simulated second on Kundur. E2 should be re-costed as **episodes × simulated seconds**, not agent steps. Examples:
- 10 seeds × 6 methods × 2,000 episodes × 10 s ≈ 1.2M simulated seconds, roughly **1,000 CPU-h**. This is not feasible in the container.
- On the workstation it needs a reduced-order training model (A8 §6.2) plus ANDES validation, or far fewer episodes.

**Erratum E-A7-3 (mandatory baselines, my report §3.2).** Add to the mandatory baseline list:
- multi-forgetting-factor RLS / Kalman banks;
- a certified regime-controller bank with switching;
- a configuration-indexed lookup;
- single-rate online learning with replay.

## 3. Assessment of A4's validation plans

### O5: multi-rate continual Volt/VAR. FEASIBLE, recommended as the lowest-risk plan

Strengths:
- Quasi-static (QS) evidence is accepted for this problem class.
- OpenDSS solves are ≤0.42 ms.

Issues [ANALYSIS]:
1. **Reconfiguration.** `case33bw` in pandapower has 37 lines: 32 in service and 5 out of service, which are the tie lines. It has **0 switch elements** [MEASURED]. Reconfiguration must be done by toggling lines. IEEE-123 in OpenDSS has `IEEE123Switches.dss` [FACT]. Unbalanced studies need OpenDSS.
2. **Compute.** pandapower at about 25 ms per power flow (PF):
   - 5 years of 15-min steps ≈ 175k PF per run.
   - × 10 seeds × about 9 methods ≈ 16M PF ≈ **110 CPU-h**.

   OpenDSS needs about 2 CPU-h for the same PF count, plus learner overhead. Train with OpenDSS or linearised DistFlow and validate with pandapower. A pandapower OPF oracle at about 0.2–0.3 s per step costs about 2–3 h per simulated year: feasible.
3. **Data.** OPSD profiles are **country/TSO aggregates**, not feeder data. Disaggregation or scaling must be stated. On the plus side, 2015–2020 gives five seasonal cycles with natural revisits. ENTSO-E terms remain unchecked.
4. **Learning without exploration is the main technical risk.** Identifying dV/dQ sensitivities from passive measurements in closed loop can be ill-conditioned when the policy is fixed or slowly varying. Phase 1 needs a pilot that checks identifiability: condition number or estimation error versus excitation.
5. **Seeds.** For a largely deterministic learner, define what the 10 seeds randomise: profile sampling, noise, initialisation.
6. **Baseline code.** Two baselines have no verified open code. C7-13 (convex body chasing + robust MPC) and TPA (N4-13) need in-house reimplementation. Budget for that, or drop them with a stated reason.

### O1: GFM adaptive inertia/damping. FEASIBLE ONLY WITH A PHASE-1 ENGINEERING PREREQUISITE; high cost

Issues:
1. **No validated GFM case exists, and REGF2 defaults are unstable** (§2.1 d). Step 0 is to author Kundur and IEEE-39 GFM cases and reproduce a published reference response.
2. **Model parameter semantics are unclear** (`mf` effect, §2.1 e).
3. **Simulation cost.** With 1 ms steps, ANDES is about 3 s wall per simulated second. "Seasonal" learning periods cannot be simulated continuously in RMS; regimes must be sequences of short event episodes [ANALYSIS]. A4's "7–8 s per simulated minute" (from A8) holds only at coarse steps that §2.1 d shows can mask instability.
4. **"Small-signal eigen-analysis for the certified set" is not yet trustworthy.** ANDES `EIG` runs with every GFM model, but it flags REGF2 as unstable. Each certified set therefore needs cross-checking against fine-step TDS.

### O2: CL evaluation protocol. FEASIBLE AND CHEAP as an evaluation backbone

1. Its cost is the cost of its instantiations: O5 is cheap and O1 is expensive.
2. Pre-specify these metrics in the Phase 1 protocol, before any runs:
   - revision latency, defined as steps to return within x% of the regime-specific oracle;
   - recall after a gap;
   - backward transfer (BWT);
   - violations during adaptation.
3. As a stand-alone TSG paper its fit remains unverified (A4 notes the same).

## 4. Missing critical information for Phase 0

None of it is critical enough to fail the gate. Carry these into Phase 1:
1. A GFM-case authoring and validation task, if O1 survives Gate 1.
2. An identifiability pilot for O5.
3. User inputs already listed: HIL access, workstation CPU, data hosts.

## 5. Verdict: **PASS WITH ERRATA**

The Phase 0 experimental picture is correct enough to start Phase 1 once errata E-A7-1 to E-A7-3 are recorded.

- **I-011 is resolved.** GFM models exist and can be inserted and initialised. No bundled case uses them, and REGF2 defaults are unstable.
- **The ranking evidence supports A4's view.** O5 + O2 are experimentally feasible at low risk. O1 is feasible only after GFM-case validation and at about 10× the previously estimated compute.
