# A7 Gate 1 review: experimental feasibility of C-AC

| Field | Value |
|---|---|
| Reviewer | A7, Experimental Research Scientist |
| Date | 2026-12-18 |
| Reviewed | `A1_gate1_packet.md` (recommends primary C-AC, backup C-O2) |
| Status | **COMPLETE.** New pilot measurements are tagged [MEASURED]. Scripts are listed in §7. |

## 1. Scope

**What I read:**
- `PHASE0_BRIEF`, `PHASE1_BRIEF`, `GATE1_INSTRUCTIONS`;
- the A1 packet in full;
- A5 §1, §5 (Thm C-2, B1–B4) and A5's `acvar.py`;
- A8 §2 (the I-024 text);
- I-020…I-027;
- my own Phase 0 Gate 0 review §2.1(e) and the Phase 0 scripts `gfm_test3.py` / `gfm_test3b.py`.

**What I re-checked by computation**, all in pandapower 3.5.6, SimBench 1.6.3, ANDES 2.0.0 and OpenDSSDirect 0.9.4:
- A5's 8.8 % loading drift. Reproduced exactly: 8.8 %.
- The packet's pre-check 5 (regime window) on `case33bw` and SimBench MV-rural / LV-rural1.
- Feeder availability and power-flow cost.
- Dither ripple.
- The I-024 claim.

## 2. Assessment from the experimental side

**Regime-window audit (preliminary run of packet §4.1 step 2) [MEASURED].**
- The sensitivity X is the AC finite-difference dV/dQ at 6 DER buses.
- Distances are ‖X_a − X_b‖₂ / ‖X_ref‖₂.
- The packet's window is: above the IV error (8–16 %), and inside one certified ball (r < 22 % at ρ = 0.05; r < 31 % at ρ = 0.1).

| Feeder | Regimes | Distance between regimes | Inside one ball? | Larger than the IV error? |
|---|---|---|---|---|
| `case33bw` (V_min 0.913 at full load) | Continuous: load ×0.3–1.0; PV 0.3–1.0 MW per inverter at load ×0.3 (V_max up to 1.130); V_ext 1.05 | 3.0–14.3 % from the half-load reference. Pairwise max 22.8 %. Max 15.3 % from LinDistFlow X₀. | Yes (≤ 15.3 %) | **Only 3 of 8 regimes** (8.8 %, 10.8 %, 14.3 %) |
| `case33bw` | Topology: Baran–Wu loss-optimal configuration (V_min 0.938) | 91 % from the base topology. 10.4 % from its *own* LinDistFlow X₀. | **No.** A keyed ball per topology is needed (I-026). | Yes |
| SimBench MV-rural (`-sw`, 6 open ring switches) | Continuous: peak-load hour vs. maximum-reverse-flow hour with PV (lv_RES + PV_MV) ×1–4 | **1.3–2.5 %** | Yes | **No** |
| SimBench MV-rural | Topology: 12 radial swaps (close a ring switch, open one loop line) | 0–0.1 % in 8 swaps; 1.2–1.4 % in 2; 22.9 %, 30.1 % and 71.2 % in 3 | Only if keyed | Only 3 of 12 |
| SimBench LV-rural1 | PV ×1–6 | **1.8–3.8 %** | Yes | **No** |

**Reading [ANALYSIS].**
- On the realistic SimBench feeders, load and PV regimes move X by ≤ 3.8 %. That is below the estimator error, so a keyed memory has nothing to remember. **K2 would be null by construction** there, confirming my Phase 1 I-a with matrix X and stress.
- Only topology changes create a large signal, and those need keyed balls.
- MV switch states are usually operator-known (telemetry) [HYPOTHESIS, not verified]. A topology-indexed oracle bank is then a *realistic* baseline. This is the same objection that sank C-B (commitment label).
- A window exists only on the heavily loaded `case33bw`, and only for 3 continuous regimes.
- **Consequence:** the packet's pre-stated NL niche, "continuous/mixture regimes where banks must quantise" (§4.1), is almost empty on realistic feeders.
  - The direction can survive only if the memory target is something that *does* recur with a large amplitude.
  - My measurements show that the exogenous disturbance a(t) (load/PV daily regimes, §3.1 of my report) does.
  - Candidate memory targets are therefore a(t), a feedforward term, or the per-regime optimum q* used as a warm start. Another option is unmonitored LV topology. Both are [HYPOTHESIS]. A5 must confirm that a projected feedforward leaves Thm C-2 weight-independent.

**Feasibility items [MEASURED unless tagged]:**
- **Feeders.**
  - IEEE-123 is **not** in `pandapower.networks` 3.5.6 (list checked).
  - It **is** available as OpenDSS scripts in `dss-extensions/electricdss-tst` (EPRI/DSS-Extensions BSD-3-style licence, read). These include `IEEE123Regulators.DSS` and `IEEE123Switches.dss`. It solves in 0.39 ms with 132 buses.
  - It is unbalanced, so A5's balanced LinDistFlow theorems would need a 3-phase extension [ANALYSIS]. It is optional as a third feeder.
- **Voltage stress (I-b).** These are the PV scalings that must be declared:
  - MV-rural: PV ×2 puts 4 buses above 1.05 p.u.; ×3 puts 19 above; ×4 puts 32 above (V_max 1.078).
  - LV-rural1: ×4 puts 10 buses above 1.05 p.u.
  - No bus exceeds 1.10 p.u.
- **Power-flow model.** LinDistFlow error against AC is 6.6–15.3 % (A5). That is the same size as the regime distances, so **the plant truth must be AC**. LinDistFlow may serve only as X₀ or as the controller model.
  - pandapower Newton–Raphson: 18.5 ms/PF on `case33bw`; 27–28 ms/PF on SimBench.
  - lightsim2grid backend: no gain (19.5 ms).
  - Warm start: 7.5 ms.
  - A numpy backward/forward sweep I wrote takes **108 µs/PF** (7 iterations), with max |ΔV| = 7.8e-12 p.u. against pandapower.
- **Compute [ANALYSIS on these timings].**
  - One simulated year at Δt_c = 1 min is about 1 min of power flow per run. An AC-truth X checkpoint every 15 min adds about 0.5 min.
  - 12 methods × 10 seeds × 2 feeders × 3 regime sets = 720 runs, about 25–40 CPU-h. **That fits in the container** (about 6–10 h wall on 4 cores). Learner overhead is not yet measured.
  - Multi-year OPSD runs (×5) go to the workstation CPU. The GPU is irrelevant.
  - With pandapower NR as the truth, the same plan is about 170× costlier in power-flow time.
- **Dither.** On `case33bw` (10 MVA base, q̄ = 0.264 MVAr):
  - ±10 % q̄ gives |ΔV| of 0.06 % (p50) and 0.35 % (max) at the DER buses, and step-to-step changes ≤ 0.69 %.
  - ±20 % q̄ gives at most 0.69 %.
  - This is small against the ±5 % band. Interaction with regulator or OLTC deadbands is untested.
- **Data.**
  - Real: exogenous load and PV (SimBench 2016; OPSD households for returns after ≥ 90 d).
  - Synthetic and to be declared: all plant regimes, the PV scaling, sub-15-min variability, the profile-to-node mapping, and the regime schedule.

**Novelty and scope.** No objection within the D-006 limits. The setting is in TSG scope. It is more than incremental only if K2 is positive on a non-cherry-picked feeder, or if the O2 protocol stands on its own.

## 3. Errors in the packet, and errata to my own reports

**Packet:**
- **P1 (§4.1 pre-stated expectation; §0 item 6).** The "continuous-regime niche" and the "8–13 % window" are derived from `case33bw` at V_min 0.913 only. On SimBench the continuous-regime X variation is 1.3–3.8 %, so the window is empty (table above). The packet should say that the window is feeder-dependent and probably empty on realistic feeders.
- **P2 (§1.4 row 7).** "IEEE-123 not checked" is answered above. "CPU only, 8–9 min per 17.6k PF" implies pandapower at about 29 ms/PF; a validated sweep solver is needed for the run matrix.
- **P3 (§5 item 4).** I agree it is not a contradiction. The new data settle *which* figure applies: 8.8 % holds for a heavily loaded feeder only, and 1–4 % holds on SimBench.

**My errata:**
- **E-A7-P1-1 (I-027/D1), accepted.** My §0.1 and I-022 say "3–6 of the 6 return after ≥90 days".
  - It should read: "3–6 in 8 of 10 series; **0** in SimBench LV-rural1 and MV-rural (one year of data; maximum gaps 43 and 80 d)".
  - Seasonal-return tests therefore need OPSD households or multi-year TSO series.
- **E-A7-P1-2 (self-found).** My §0.3 and §4 say "20–32 % of returns come after ≥7 days". From my own share table it should be **12–32 %** (SimBench 0.12–0.32; households 0.20–0.32; TSO 0.23–0.31).
- **E-A7-P0-3 (I-024), accepted and independently verified [MEASURED].**
  - On Kundur with the stock trip disabled, `Alter` +1.0 p.u. on `PQ.Ppf` gives max |f − 60| = **0.000 mHz** with the default PQ conversion (p2z = 1). With constant-power loads (p2p = q2q = 1, p2z = q2z = 0) it gives **218.6 mHz**.
  - Scope of the erratum:
    - `gfm_test3.py`'s load step was a no-op. Its output was not quoted in any report (grep of `AGENT_REPORTS/phase0`).
    - In `gfm_test3b.py`, the `Alter` was built but never added (dead code with a misleading comment). The numbers in my Gate 0 review §2.1(e) come from the stock **generator trip**, as that review states.
    - The 9.0 s vs 0.7 s timing came from an undisturbed fixed-step run and stands.
  - However, the gentrip nadir and RoCoF numbers are uninformative about inertia: the unit was at Pmax, and mf = 0.15 corresponds to H = 0.075 s (A8 §2). **Cite them only as smoke tests.**
  - Rule from now on: constant-power loads, plus an assertion in every script that the disturbance changes frequency.

## 4. Conditions before Phase 2/3

1. **Run pre-check 5 on the final feeders before any K2 run.**
   - Use AC truth, the exact pre-registered regime set, and the same norm for X-distance and estimator error.
   - **Kill or redirect rule:** if fewer than 2 regimes per feeder exceed the IV error while fitting their (keyed) ball, then either re-target the memory (a(t), feedforward or q* warm start; A5 to certify), or justify unmonitored topology, or go to C-O2.
2. **Testbeds:** `case33bw` (stress case) **and** SimBench MV-rural with a declared PV scaling of ×2–3. Report both; no feeder selection after seeing results. IEEE-123 (OpenDSS) is optional.
3. **Plant truth:** an AC radial sweep solver, validated to ≤ 1e-8 p.u. against pandapower on every feeder and topology used. This needs transformer and ring-switch handling for SimBench.
4. **Seeds:** ≥ 10, with common random numbers across methods (paired). A seed randomises the dither sequence, sub-15-min noise, measurement noise, the regime-schedule draw (resampled from the measured dwell/gap statistics) and the learner initialisation.
5. **Pre-registered metrics:**
   - voltage violations: time share outside 0.95–1.05 and the violation integral;
   - violations within W after a regime switch;
   - Q usage in MVArh, with the dither share separated;
   - estimator error ‖X̂ − X‖₂/‖X‖₂ against AC checkpoints;
   - J_rev, J_mix and the optimality gap to an oracle-X controller;
   - revisit adaptation time T_ε;
   - forgetting (cost on a regime's revisit minus cost at the end of its previous visit).
6. **Thresholds (A7 position on A1 gap i):**
   - δ = 15 % relative J_rev reduction with a paired 95 % CI excluding 0: **ratify**.
   - W = 2 h: **ratify** for daily regimes.
   - ε = 10 % *estimator* error: **amend**. It sits below the IV floor (8–16 % at 24 h), so define T_ε on closed-loop cost (within 10 % of the oracle) instead.
   - Dither ±10 % q̄ as default and ±20 % as a sensitivity case.
7. **A7 open items:** bootstrap CIs on the recurrence statistics before any is quoted, and errata E-A7-P1-1/2 propagated to I-022.

## 5. Verdict

**APPROVE WITH CONDITIONS (§4).**
- C-AC is feasible and cheap: CPU, container, about 25–40 CPU-h with a sweep solver.
- My preliminary audit shows that its stated NL niche is nearly empty on realistic feeders. C-O2 containment and the redirect rule in condition 1 are therefore essential, not optional.

## Issues identified
1. **New (Major, C-AC):** on SimBench, load and PV regimes move X by ≤ 3.8 %, below the IV error. Large X changes come only from topology, which is likely operator-known. The regime window is empty except on the stressed `case33bw`. This extends I-026.
2. Power-flow cost: the plan needs a validated fast AC solver (§4 item 3).
3. Errata E-A7-P1-1, E-A7-P1-2 and E-A7-P0-3 (§3).

## Open questions
1. A5: does a projected, learner-supplied feedforward or warm start keep Thm C-2 weight-independent?
2. RD/A4: is "unmonitored LV topology" a defensible setting for TSG, with a source for switch-telemetry coverage?
3. User/FR: may the OPSD 1-min household data be downloaded for real sub-15-min variability?

## What I could not do
- The audit is preliminary:
  - one ρ value and 6 DER buses chosen by PV size;
  - spectral norms against A5's IV errors, which come from a LinDistFlow pilot (the norms are not identical);
  - no IV estimator run on the AC plant;
  - no learner overhead measured.
- No telemetry source was checked for MV/LV switch observability.
- The `case33bw` single-swap reconfigurations other than Baran–Wu were picked automatically and include unrealistic ones (V_min 0.745–0.835). They are not used in the conclusions.

## Sources consulted
| Source | Status |
|---|---|
| pandapower 3.5.6 (`case33bw`, network list), SimBench 1.6.3, ANDES 2.0.0 `kundur_full.xlsx`, OpenDSSDirect.py 0.9.4 | Software run in this container. Licences as in my Phase 0 and Phase 1 reports. |
| `github.com/dss-extensions/electricdss-tst` (IEEE 123-bus scripts, `License.txt`) | Read locally from the Phase 0 clone; licence text read |
| A5, A8 and A1 reports; ISSUE_TRACKER | Project files |

## 7. Reproduction (scratchpad, throwaway)

All scripts are in `/tmp/claude-0/s/127954732872/scratchpad/a7g1/`. Logs and JSON are alongside them. Python is `a7/venv_grid`.

| Script | Purpose |
|---|---|
| `window33.py` | `case33bw` regime audit |
| `sb_mv.py` | MV-rural PV scaling and topology swaps |
| `sb_stress.py` | LV/MV stress and timing |
| `timing.py` | Power-flow timings |
| `bfs.py` | Sweep solver and validation |
| `i024.py` | I-024 check |
