# A8 — Software architecture and run plan (Phase 3, wave 2)

| Field | Value |
|---|---|
| Agent | A8, Software Engineering and Reproducibility Scientist |
| Date | 2026-12-18 |
| Task | P3-T05; FR1-8 (A8-S1…S6, A7-c3/c4). Prompt `AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md`, section A8 |
| Status | **COMPLETE**, with two inputs still open: A5 (G2 ceilings, Δ_K2) had not written its report when I finished, and FR has not ruled on KR-1. Neither changes the architecture. Cell C1 is costed as optional (§7). |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a8p3/` (scratchpad only; no repo code, no git) |

**Tags.** [MEASURED] = output of my scripts in this session. [ANALYSIS] = my reasoning or arithmetic on measured inputs. [PROPOSED] = a design choice to freeze at Gate 3. [FACT] = taken from the named report or file.

---

## 0. Bottom line

1. **Episode cost, `case33bw`, IV-RLS with the hull projection every tick, 1 year at 1-min ticks [MEASURED]:**
   - 180 s for the closed loop plus 20 s of setup, so **3.3 CPU-min per one-year method-run**.
   - That is 0.49 s per simulated day. A 1-day run gives 0.48 s/day, so the cost scales linearly.
   - Nominal-X₀ OFO costs 0.23 s/day.
   - MV-rural ×2 costs 1.44 s/day for a projected learner and 3.09 s/day for true-X.
2. **Proposed core matrix: 2,040 one-year method-runs plus 1,710 tuning runs = 130 CPU-h** (139.6 CPU-h if the pilot's setup overhead is kept). That is within the ≤ 150 CPU-h cap (FR X7).
   - If FR drops family (iii) under KR-1, the core falls to **100 CPU-h**.
   - Rule 1: the full 17-arm Tier-1/NL set runs only in the cells where a win is possible (`case33bw` (ii) and (iii)).
   - Rule 2: a pre-registered reduced set of 10 arms runs in the predicted-null cells.
   - Rule 3: the three MV-rural families that failed G1 are merged into **one combined predicted-null year**. Run separately, they would cost 98 CPU-h, about 2× the cap's headroom.
3. **Determinism: one new hazard [MEASURED].** OpenBLAS picks its kernel at run time from the CPU, and the kernel changes results. The same seeded episode gave three different trajectory hashes under the SkylakeX, Haswell and Prescott kernels. The cost J differed at about 1e-14 relative.
   - The container and the workstation will therefore not agree bit-for-bit unless `OPENBLAS_CORETYPE` is pinned. **Pin it to `Haswell` on every machine.**
   - At a fixed kernel the result was the same with 1 or 4 concurrent processes (5/5 runs), and the numba and numpy projections agreed.
4. **AC validation is re-confirmed [MEASURED].** I checked 782 points on `case33bw` (34 configurations × 23 operating points): max |ΔV| = 8.4·10⁻¹¹ p.u. against pandapower NR, in 30 s. An MV-rural subset of 120 checks gave 6.2·10⁻¹².
   - The full validation suite costs minutes, so it can run in CI.
5. **Licence: BSD-3-Clause**, which matches pandapower and SimBench code. SimBench is installed from PyPI at a pinned version (the data ship inside the 381 MB wheel) and is never committed. **OPSD is not needed in the core.**
6. **Where things run:**
   - **Container:** development, tests, AC validation, golden hashes, smoke runs and re-timing.
   - **Workstation CPU cores:** tuning and the core matrix.
   - **GPU:** not needed.
   - The container's 4 vCPUs deliver about 1.8× one process [MEASURED]. The core matrix would take about 72 h of wall time there, so it does not belong on the container.

---

## 1. Inputs
- `docs/PHASE0_BRIEF.md`, `PHASE1_BRIEF.md`, `PHASE3_BRIEF.md`; FR Gate 1 (§3.2 X1–X9, FR1-4, FR1-7, FR1-8, KR-1…KR-6); my Gate-1 review (`phase1/gate1/A8_gate1_review.md`, S1–S6, which this report implements).
- Wave 1:
  - `A7_G1_regime_gate.md` (G1 outcome, solver, regime sets; pilot code `a7p3/g1lib.py`, `ivsim.py`, pickles);
  - `A3_bibliography_and_protocol.md` §3.3 (GEM metric mapping, which drives the result schema).
- Read only, not edited: A1's draft pre-registration (`A1_preregistration_draft.md`) for arm IDs B0–B10, N0–N3 and U1–U2, the A8 slots, the latency sweep and tuning trials; and A9's plan, which exists.
- `A5_G2_value_gate_and_CERT.md` **did not exist** when I finished. Δ_K2, the floors and the G2 ceilings do not enter this report, and I put no numbers in their place.
- **Software [MEASURED, `env_freeze.txt`]:**
  - Python 3.13.18; numpy 2.4.6 (scipy-openblas 0.3.31, DYNAMIC_ARCH); scipy 1.18.1; pandapower 3.5.6; simbench 1.6.3; numba 0.68.1 / llvmlite 0.50.0;
  - cvxpy 1.9.4; OpenDSSDirect.py 0.9.4; pandas 2.3.3; pyarrow 26.0.1; threadpoolctl 3.8.0.
  - Venv: scratchpad `a7/venv_grid`.
- **Host:** 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM.

---

## 2. Phase 4 repository layout [PROPOSED]

The package name `cvvbench` is a placeholder, to be fixed with the title. It must not contain "Safe" or "NL".

```
pyproject.toml  uv.lock            # Python 3.13.x pinned; all deps hash-locked (numba, llvmlite, scipy-openblas included)
LICENSE (BSD-3-Clause)  LICENSE-DATA.md  CITATION.cff  README.md ("reproduce in 3 commands")  .zenodo.json
src/cvvbench/
  _env.py          # imported first by every entry point: sets *_NUM_THREADS=1, OPENBLAS_CORETYPE=Haswell, asserts via threadpoolctl
  plants/          fixed_point_ac.py   # Ybus fixed-point (Z-bus) solver; exact dV/dQ from the polar Jacobian
                   ldf.py              # LinDistFlow, used only as a nominal-X0 source
                   opendss_plant.py    # IEEE-123 stretch only
                   base.py             # Plant protocol: reset(cfg, exo), step(q) -> Meas, truth() -> V_all, sens()
  grid/            feeders.py          # case33bw + declared PV; MV-rural x2; DER buses, Q_max (A7 §3.1)
                   configs.py          # regime sets (i)-(iv): enumeration rules, admissibility (A7 §3.3), hull vertices
  data/            simbench_io.py      # loads from the pinned simbench wheel; derived arrays cached in ~/.cache/cvvbench (never in repo)
                   exo.py              # vectorised exogenous streams (OU load/PV, noise, dither) from the CRN seed tree
                   schedules.py        # schedule draws: regime sequences, switching times, fault events, label latency
  estimators/      base.py             # Estimator protocol + budget declaration (floats, flops/update, offline configs)
                   rls.py (B2 IV-RLS, B3 Amuda-type, B4 MFF-RLS)   banks.py (B5 Xu-type, B6 IMM, B7/B8 labelled, U1 oracle)
                   gp_keyed.py (B9)    meta_last_layer.py (B10)    nl_design.py (N0-N3, per A6)   truth.py (U2)
  control/         projection.py (certified-set projection per A6/Prop. CERT; numba kernel)   ofo.py   droop.py (B1)
  protocol/        metrics.py (VM_W, VI_W, J_post, excess cost, T_eps, J_rev, J_mix, J_ss, estimator BWT/FWT; A1 §A9)
                   budget.py (matched-budget accounting, +/-5 % check vs N3)   stats.py (paired hierarchical bootstrap, Holm, TOST)
  runner/          seeds.py (SeedSequence tree, §4)   run_one.py   matrix.py (expands prereg/run_matrix.yaml)   manifest.py
configs/           feeders/*.yaml  methods/*.yaml (A6 hyper-parameter ranges)  tuning/*.yaml
prereg/            preregistration.md  run_matrix.yaml  thresholds.yaml  SHA256SUMS     # hash recorded in DECISION_LOG (FR1-4)
scripts/           validate_ac.py  tune.py  run_matrix.py  aggregate.py  figures/ (A9 set)  sil/ (plant server + controller client)
tests/             test_ac_solver.py (§3)  test_sensitivity.py  test_determinism.py (golden hashes)  test_crn.py
                   test_projection.py (certificate membership)  test_budget.py  test_metrics.py (hand-computed cases)
                   test_no_label_leak.py  golden/*.json
.github/workflows/ ci.yml (push/PR)  validate.yml (nightly + tag)
results/           .gitignore'd except results/<prereg_sha8>/MANIFEST.json; bulk results go to a Zenodo deposit
```

**Shared interface. One loop runs every arm; only the estimator changes.**
```
for t in ticks:
    meas = plant.step(q_applied)                  # V at DER buses + noise, p_PV, applied q, dither: the same streams for all arms
    Xhat = est.update(obs_view(meas, arm))        # obs_view hides labels and truth unless the arm's declaration allows them (B7/B8/U1/U2)
    Xc   = proj(Xhat)    # identity for arms whose estimate is a convex combination of hull vertices (B5, B6, B7, B8, U1)
    q_cmd = ofo.step(meas.v, q_cmd, Xc)           # fixed, learner-independent projected OFO (A6 spec)
    log.tick(...)                                 # §6
```

- **Label-leak guard:** `test_no_label_leak.py` runs every label-free arm with the label and truth fields replaced by sentinels. It asserts that the trajectory is bit-identical. This enforces A1 §A7 item 4 mechanically.
- **Projection guard (KR-5):** every tick checks that X_c is in the certified set, using the vertex-pair test or the hull weights. A breach stops the run and writes `status = CERT_BREACH`. Such runs are reported, never dropped.

---

## 3. AC-solver validation protocol (FR1-8, A8-S1) [PROPOSED; pilot MEASURED]

| Item | Rule |
|---|---|
| Reference | pandapower NR, `tolerance_mva = 1e-10`, `max_iteration = 50`, pinned pandapower version |
| Coverage | **Every** feeder × configuration in the frozen regime sets: `case33bw` base + 5 (ii) + 28 (iii) = 34; MV-rural ×2 base + 7 + 89 = 97 (the 2 configurations dropped from the hull are still validated). Operating points: peak load without PV, maximum reverse flow, annual mean, 20 seeded random 15-min snapshots, and 2 extreme-Q points (all DERs at +Q_max and at −Q_max). That is 25 points per configuration. |
| Acceptance | max \|ΔV\| ≤ 1e-8 p.u. and max \|Δθ\| ≤ 1e-8 rad at every check. dV/dQ matches pandapower central finite differences (±1e-4 MVAr) to ≤ 1e-3 relative (A7 obtained 1.1e-4). |
| Solver hygiene | The fixed point stops at tol 1e-10 with ≤ 50 iterations. Non-convergence raises; there is no silent fallback. |
| Runtime guard | Every tick computes the power-balance residual ‖S − diag(V)·conj(YV)‖∞ ≤ 1e-8 p.u. One full pandapower re-solve runs every 7 simulated days. Failures abort the run. |
| Where | CI runs the full case33bw suite on every push. The full MV-rural suite runs nightly and on every release tag. The suite also runs once on the workstation before the matrix starts, and its log goes into the results deposit. |
| IEEE-123 (stretch, only if the core finishes by 2027-04-30, KR-6) | The plant is OpenDSS through OpenDSSDirect.py. EPRI's engine (py-dss-interface) is the cross-check, with \|V₁ − V₂\| ≤ 1e-8 p.u. on every configuration × point (Gate 1 measured 1.8e-14). Regulator `controlmode` is pinned. Per-phase dV/dQ is computed by finite differences. Not budgeted in the core. |

**Pilot [MEASURED, `validate_ac.py`]:**

| Feeder | Checks | max \|ΔV\| (p.u.) | Time |
|---|---|---|---|
| `case33bw` | 34 configurations × 23 points = 782 | **8.4·10⁻¹¹** | 30.5 s |
| MV-rural ×2 | 15 of 97 configurations × 8 points = 120 | **6.2·10⁻¹²** | 8.1 s (0.067 s/check) |

The full MV-rural suite, with all 97 configurations at 25 points, would take about 2.7 min [ANALYSIS].

---

## 4. Determinism, seeds and common random numbers (FR1-8, A8-S2; fills A1 §A8.2) [PROPOSED]

**Environment pins.** `_env.py` is imported before numpy in every entry point:
- `OMP_NUM_THREADS = OPENBLAS_NUM_THREADS = MKL_NUM_THREADS = NUMBA_NUM_THREADS = 1`;
- `OPENBLAS_CORETYPE = Haswell`;
- a `threadpoolctl` assertion that fails if any pool has more than 1 thread.

numba runs with `parallel=False` and `fastmath=False`. Its cache sits in the run directory. numba, llvmlite and scipy-openblas versions are hash-pinned in `uv.lock`.

`env.json` is written into every run and records:
- `np.show_config()` and the `threadpoolctl` info (including the runtime OpenBLAS core type);
- the CPU model, OS and Python build;
- the lock-file hash and the git commit;
- the prereg SHA-256.

**Evidence [MEASURED, `episode_timing.py`, case33bw IV-RLS, 1 d, seed 0].** The q-trajectory hash is sha256 of round(q_cmd, 12) every 60 ticks. It is a near-bitwise hash, not a strict one.

| Variation | Hash / cost J | Reading |
|---|---|---|
| 1 process vs 4 concurrent processes (3-d run, 5 runs) | identical `d5ccd4fc…` | process concurrency is harmless |
| numba vs numpy projection kernel | identical `d0ddeef3…` | the kernels are equivalent |
| `OPENBLAS_CORETYPE` default (= SkylakeX) / Haswell / Prescott | `9927f90a…` / `c530afc7…` / `d70da174…`; J = 0.4593472277060516 / …602493 / …603864 | **The BLAS kernel changes results at about 1e-14 relative.** Without a pin, the container and workstation diverge. |
| seed 0 vs seed 1 | different | the seeding is live |

Gate 1 had already shown that the BLAS thread count (1 vs 4) and numba presence change results bitwise (my Gate-1 `det.py`).

**Golden-hash test.**
- `tests/golden/` holds the strict float64-byte hash of a 1-day `case33bw` episode for every arm. It is generated on the container under the pins above.
- CI and the workstation must reproduce it.
- If the workstation CPU cannot run the Haswell kernel (it needs AVX2, which any recent x86 CPU has), or the hashes still differ, the fallback is a tolerance test: every pre-registered metric agrees to ≤ 1e-9 relative. The mismatch is then logged in `env.json`.

**Seed tree.** All seeds come from `numpy.random.SeedSequence(entropy = ROOT, spawn_key = …)`. `ROOT` is a fixed integer frozen in `prereg/thresholds.yaml`.

| Stream | spawn_key | Shared by |
|---|---|---|
| Schedule (regime sequence, switch times, fault events, faulted line, restoration-to-repair dwell, mixture points) | (feeder, cell, draw, 0) | all seeds and arms of a draw |
| Exogenous OU load | (feeder, cell, draw, seed, 1) | all arms (CRN) |
| Exogenous OU PV | (feeder, cell, draw, seed, 2) | all arms (CRN) |
| Measurement noise | (feeder, cell, draw, seed, 3) | all arms (CRN) |
| Dither d(t) | (feeder, cell, draw, seed, 4) | all OFO arms (A1 §A8.3). B3 rescales the same stream to its built-in excitation at matched RMS |
| Learner initialisation / internal randomness | (feeder, cell, draw, seed, 100 + arm_id) | that arm only |
| Tuning | draw ids ≥ 1000 (evaluation draws are 0, 1, 2) | disjoint by construction (A1 §A7 item 5) |

- Each stream is generated **in full, as an array, before the loop**, so no arm's consumption can shift another arm's draws.
- Draw × seed is exactly the two-level hierarchy of the paired hierarchical bootstrap (FR X8).
- `test_crn.py` asserts that every arm in one (cell, draw, seed) triple sees byte-identical exogenous, noise and dither arrays.

---

## 5. Data handling and licences (A8-S4, A8-S5) [PROPOSED]

| Asset | Use | Handling | Licence [verified at Gate 1 unless stated] |
|---|---|---|---|
| SimBench `1-MV-rural--0-sw`, 2016 profiles | Real exogenous load/PV for both feeders; MV-rural grid | Installed from PyPI as `simbench==1.6.3`, hash-pinned. **The data ship inside the 381 MB wheel** [MEASURED]. Derived arrays are cached in `~/.cache/cvvbench/` with a SHA-256 manifest. **Nothing SimBench-derived is committed or put in the code deposit.** | ODbL 1.0 + DbCL; code BSD-3. Figures and results are Produced Works (attribution only). Any published derived database (processed profiles, regime X-matrices saved as files) must go in a **separate ODbL data deposit**. |
| pandapower `case33bw` | Primary feeder | From the pinned package; PV additions declared in `configs/feeders/case33bw.yaml` | BSD-3 |
| OPSD household data | **Not needed in the core** (A1 asked) | If a recurrence-robustness supplement is added: download at run time from data.open-power-system-data.org (version 2020-04-15, the version checked at Gate 1), check SHA-256, cite | CC-BY-4.0 |
| IEEE-123 `.dss` | Stretch only | Fetched with the DSS-Extensions test cases at a pinned version | BSD-3 (EPRI/DSS-Extensions); IEEE PES feeder terms not verified |
| OpenDSSDirect.py / py-dss-interface | Stretch only | Pip dependency, never vendored | BSD-style with NREL clause / MIT |

**Code licence: BSD-3-Clause** (decides U6/OQ-5 with MIT as the alternative):
- it matches pandapower and SimBench code;
- it is compatible with every dependency above;
- its non-endorsement clause protects the authors' institutions;
- ANDES (GPL) has been dropped.

`LICENSE-DATA.md` lists per-asset terms, and `CITATION.cff` plus Zenodo DOIs cover the code and the results deposit (FR1-10, the DAS).

**DAS draft:**
> "Code: [Zenodo DOI], BSD-3-Clause. Simulation results: [Zenodo DOI]. Exogenous profiles and the MV-rural grid are from SimBench (ODbL 1.0; installed via the simbench Python package, version 1.6.3) and are not redistributed. All event schedules, PV placement on case33bw and sub-15-min variability are synthetic and generated by the released code from the pre-registered seeds."

---

## 6. Logging and result schema [PROPOSED]

Path: `results/<prereg_sha8>/<cell>/<draw>/<seed>/<arm>/`. There are three tiers, so that 2,040 one-year runs stay at a few GB [ANALYSIS].

| Tier | File | Content | Size per run |
|---|---|---|---|
| L0 | `manifest.json` | `run_id` (sha256 of the canonical config); prereg SHA-256; git commit; lock hash; `env.json` hash; feeder; cell; family; arm id; method-config hash and frozen hyper-parameters (from tuning); seed tuple; a_d; σ_n; L; λ_ev; D_r; horizon; Δt; host; CPU and wall time; status (`OK` / `CERT_BREACH` / `SOLVER_FAIL` / `OSCILLATION`); strict trajectory hash | ~2 kB |
| L1 | `summary.json` | Every pre-registered per-run metric (A1 §A9): VM_W, VI_W, J_post, J_ss, J_rev, J_mix, estimator E_rev / BWT / FWT, compute per step (median and p99 wall per tick), budget counters (persistent floats, flops per tick, update calls, offline configurations), saturation fraction, projection-active fraction | ~5 kB |
| L2 | `windows.parquet` + `hourly.parquet` (zstd) | One row per event or regime entry e: t_e, true regime, first/repeat tag, label-available time, per-window cost, VM, VI, T_ε inputs. Hourly aggregates (8,760 rows): mean cost, max\|V−1\|, violation integral, ‖X_c − X_true‖/‖X₀‖ (from 15-min truth checkpoints), projection distance | < 1 MB |
| L3 | `trace.parquet` | Per-tick V at DER buses, q_cmd, q applied, dither, c(t), v(t). **Only for trace runs** (seed 0, draw 0, every arm and cell), for A9's time-series figures | ~15 MB |

**Paired quantities are computed in `aggregate.py`, never inside a run:**
- excess cost over U1;
- differences between arms on a CRN triple;
- the bootstrap, Holm correction and TOST.

**Matched-budget accounting.**
- Each estimator declares analytic counts in `budget()`: persistent floats, flops per update as closed-form matrix-operation counts, update periods τ_ℓ, and offline configurations. A6 supplies the formulas.
- A wrapper counts the actual `update()` calls per level at run time.
- `budget.py` multiplies the two and checks ±5 % against N3 (A1 §A7).
- `test_budget.py` checks every declared count on a tiny instance against an operation-counting mock.
- Wall time per step is reported as a metric (FR1-9) but is **not** used for matching, because it depends on the machine.

---

## 7. Episode timing and the core run matrix (A8-S3; fills A1 [PENDING-A8])

### 7.1 Representative episode [MEASURED, `episode_timing.py`, `timing_summary.txt`]

**Setup:**
- AC plant: A7's validated fixed-point solver; 1-min ticks.
- Inputs: real SimBench 2016 profiles from the maximum-reverse-flow day; synthetic OU (load 3 %, PV 10 %); σ_n = 2·10⁻³; a_d = 0.10.
- Estimator: IV-RLS on differences.
- Projection: Frobenius projection onto the hull of the declared vertex set, by FISTA on simplex weights (30 iterations, numba, every tick). This is a cost proxy for A6's projection.
- Controller: projected-gradient OFO.
- True-X is logged every 15 ticks for the error metric.
- Single process, idle host.

| Feeder | Arm (class) | Horizon | Closed loop | Per day | Breakdown (s) |
|---|---|---|---|---|---|
| `case33bw` | B0 nominal (plant) | 365 d | 84.7 s | **0.232 s** | plant 43.4 |
| `case33bw` | **B2 IV-RLS + projection (learner)** | **365 d** | **179.7 s** (+19.7 s setup) | **0.492 s** | plant 42.0; estimator 17.1; projection 79.9; truth log 12.1 |
| `case33bw` | B2 IV-RLS | 3 d | 1.43 s | 0.477 s | linear in horizon |
| `case33bw` | B6 IMM, 38-member bank / B9 sparse-GP proxy, M = 64 | 1 d | — | estimator +0.06 / +0.19 s | numpy projection |
| `case33bw` | U2 true-X every tick | 1 d | 0.44 s | 0.44 s | Jacobian solve 0.18 ms |
| `case33bw` | 16 arms in lockstep | 1 d | 8.5 s | 0.53 s/arm | lockstep gives no gain; use one process per run |
| MV-rural ×2 | B0 / B2 + projection / U2 | 1–3 d | — | 0.31 / **1.44** / 3.09 s | projection 0.88 s/day (275 vertices; 260 are extreme points, so pruning does not help); Jacobian 1.63 ms |

- **Setup** is 20 s per run. Of that, 9.3 s is a per-tick Python list comprehension in my pilot, which takes 0.035 s vectorised [MEASURED]. A realistic setup is therefore about 10.7 s.
- **Container parallelism:** 4 concurrent runs each slowed from 1.51 to 3.3–3.6 s, which is about **1.8× one process** in throughput [MEASURED]. This agrees with Gate 1 (1.5×).

**Cost classes per one-year method-run** [MEASURED, with an allowance marked ANALYSIS], `case33bw` / MV-rural, in CPU-min (setup 10.7 s):

| Class | Arms | `case33bw` | MV-rural |
|---|---|---|---|
| plant | B_nc, B0, B1, B7, B8, U1 | 1.6 | 2.1 |
| bank | B5, B6 (in the hull, so no projection) | 2.2 | 3.9 |
| learner | B2, B3, B4 | 3.2 | 8.9 |
| heavy | B9, B10, N0–N3: learner + 0.30 s/day allowance [ANALYSIS; the GP proxy measured +0.16] | 5.0 | 10.8 |
| true-X | U2 | 2.9 | 19.0 |

### 7.2 Core matrix given G1 [PROPOSED; `budget3.py` → `budget3_setupfix.txt`; conservative version with 20 s setup in `budget3.txt`]

**Fixed settings:**
- Every run is a one-year episode at 1-min ticks.
- 10 seeds × 3 evaluation schedule draws, with CRN.
- a_d = 0.10, σ_n = 2·10⁻³ (A1 §A4.3).
- The arm IDs follow A1 §A6.

**Arm sets:**
- **Full set F (18):** B_nc (no-control reference for the absolute floor), B0–B10, N0–N3, U1, U2. In C1, B8 runs at three latencies, L ∈ {30 min, 2 h, ∞}, so C1 has 20 arms.
- **Reduced set R (10):** B_nc, B0, B1, B2, B4, B5, B6, N3, U1, U2.
  - R holds the best-expected classical rivals (B5/B6), the M0 twin (B4), the K2 test arm (N3) and both upper bounds.
  - In a predicted-null cell, "NL does not beat the best Tier-1 arm in R" is conservative for the null.
  - **Pre-registered escalation:** if N3 beats every arm of R in such a cell, that cell is rerun with F before any claim (item S5 below, +15.7 CPU-h, from the workstation reserve).

| ID | Feeder | Cell | Status after G1 | Arms | Method-runs | CPU-h |
|---|---|---|---|---|---|---|
| C1 | `case33bw` | (iii) post-fault restoration: λ_ev = 12/yr, D_r = 2 h, W = 2 h | **Optional, pending FR's KR-1 ruling** (marginal PASS) | F + 2 B8 latencies = 20 | 600 | 29.7 |
| C2 | `case33bw` | (ii) declared tie-switch topologies T1–T5, switching schedule | Active; M1 vs B5 predicted null (KR-4) | F = 18 (B8 at L = 30 min) | 540 | 28.1 |
| C3 | `case33bw` | (i) recurring load/PV, base topology | Predicted null (G1 FAIL) | R = 10 | 300 | 12.5 |
| C4 | `case33bw` | (iv) continuous/mixture (FR X3); definition pending A1/A6 | Predicted null | R = 10 | 300 | 12.5 |
| C5 | MV-rural ×2 | **One combined year:** (i) as background, (ii) switches and (iii) events on separate, tagged windows | Predicted null (G1 FAIL in all three families) | R = 10 | 300 | 31.8 |
| T1 | `case33bw` | Tuning: 13 tunable arms × 30 trials × 3 disjoint tuning draws × 30 d (event-dense draws), 1 seed | — | — | 1,170 | 9.0 |
| T2 | MV-rural | Tuning: 6 arms × 30 × 3 × 30 d | — | — | 540 | 6.2 |
| V | both | AC validation suite and golden hashes | — | — | — | 0.1 |
| | | **Core total** | | | **2,040 + 1,710 tuning** | **130.0** (139.6 with the pilot's 20 s setup) |
| | | Core without C1 (if FR drops (iii) under KR-1) | | | 1,440 + 1,710 | **100.2** |

**Why C5 is merged [ANALYSIS].** Run as three separate cells with R, MV-rural would cost 3 × 31.8 = 95 CPU-h, and the core would reach about 193 CPU-h [`budget_variants.txt`: 178 CPU-h before tuning].
- G1 shows that no MV-rural family produces a directional change a learner can see within budget (dither 10–20× below noise). The cell's job is to show that the null holds on a second feeder, not to separate the families.
- Load/PV recurrence (i) is present in every year anyway.
- Metrics stay per family because every window is tagged by type: revisit, post-switch and post-event.
- This cuts per-family statistical isolation on MV-rural; FR should accept that explicitly.
- Family (iv) runs on `case33bw` only.

**Secondary items.** These are run in the order below while the core plus secondaries stays ≤ 150 CPU-h; beyond that they move to the workstation reserve as supplementary.

| # | Item | CPU-h | Cumulative |
|---|---|---|---|
| S1 | **a_d = 0.20** secondary for C1, with R (I-G1-2; A1 §A4.3). C1's G1 pass is robust only at 0.20. | 12.5 | 142.5 |
| S2 | No-dither probe-cost run (B0, B5, B6, U1, U2; A1 §A8.3), C1 only | 5.2 | 147.7 |
| S2' | the same for C2 | 5.2 | 152.9 (exceeds) |
| S3 | λ_ev ∈ {4, 24}/yr, C1, R, 10 seeds × 1 draw | 8.3 | — |
| S4 | D_r = 24 h, C1, R, 10 seeds × 1 draw | 4.2 | — |
| S5 | Escalation contingency (one predicted-null cell rerun with F) | 15.7 | — |
| S6 | MV-rural ×3 sensitivity row, R, 10 seeds × 1 draw | 10.6 | — |
| S7 | 5 evaluation draws instead of 3 (A1 §A8.1 recommendation), C1 + C2 only | 38.6 | — |

- **Without C1**, the 50 CPU-h left over cover S2' (5.2), S5 (15.7) and S6 (10.6).
- **Five draws everywhere do not fit.**
- IEEE-123 is not budgeted. Its OpenDSS plant alone costs about 4.3 CPU-min per method-year [ANALYSIS from the Gate-1 0.49 ms/solve]. One reduced-set cell would be about 25–35 CPU-h.

**Re-budget checkpoint (pre-registered, outcome-blind):**
- Once A6's arms are implemented, re-time every arm for 1 seed × 7 days on both feeders and recompute with `budget3.py`.
- If the projected core exceeds 150 CPU-h, apply in order:
  1. drop the secondaries;
  2. on C5 only, refresh true-X every 15 ticks;
  3. cut tuning from 30 to 20 trials;
  4. shorten C5 to 6 months.
- Each step is logged in DECISION_LOG before any evaluation run starts.

---

## 8. What runs where [PROPOSED]

| Machine | Runs | Why |
|---|---|---|
| Container (4 vCPU, 15 GB, ~1.8 effective cores) | Development; unit tests; full AC validation; golden-hash generation; smoke matrix (every arm × every cell, 1 seed × 1 draw × 7 days ≈ 1 CPU-h [ANALYSIS]); re-budget checkpoint; aggregation and figures | Usage limits and session time make 72 h of wall time (the 130 CPU-h core at 1.8×) impractical |
| User's workstation (CPU cores; RTX 5080 not needed) | Validation re-run on that machine; golden-hash check; tuning (T1, T2); core matrix; secondaries | Wall time is about 130 / (0.9 × P) h for P physical cores, e.g. about 18 h at P = 8 and about 9 h at P = 16 [ANALYSIS]. Its core count and speed are still unknown (OQ-4/U5). |
| GitHub Actions CI | ruff, unit tests, case33bw validation, golden-hash smoke on push/PR; MV-rural validation nightly and on tags | About 10 min; the SimBench wheel is cached |
| GPU | Only if A6's M2/B10 meta-training turns out to be a large neural network; at current sizes it is CPU-feasible (Gate 1) | — |

**SIL.** The optional SIL demonstration (controller process + plant server over a socket, with delay, loss and quantisation, paced in real time) reuses the same Plant/Estimator API. It is outside the core budget. It is labelled **SIL, never HIL** (FR1-8). It reports per-step latency and deadline misses.

---

## 9. Hand-offs to the pre-registration (A1 slots)
- **§A8.2:** the seed tree and CRN table in §4, plus the `OPENBLAS_CORETYPE` pin.
- **Run matrix:** C1–C5 + T1–T2 in §7.2, with the escalation rule and the re-budget ladder.
- **AC validation acceptance:** §3.
- **Result tiers and "A8 instrumented counter":** §6.
- **Count conflict (A1 §A6):**
  - 17 Tier-1/NL arms plus B_nc are kept in full only where a win is possible (C1, C2).
  - This resolves X7's "≤ 12" by cell rather than by cutting Tier-1 arms.
  - Main text ≤ 8 is unaffected.
- **MV-rural PV scaling:** ×2 as proposed by A1; ×3 only as S6.

---

## Issues identified
- **I-A8-1 (determinism, new, measured).**
  - The OpenBLAS DYNAMIC_ARCH kernel choice changes trajectories at about 1e-14 relative.
  - Unpinned, the container (SkylakeX) and the workstation would not reproduce each other bit-for-bit.
  - Fix: `OPENBLAS_CORETYPE = Haswell` plus the golden-hash test, with a tolerance fallback (§4).
  - I-008 is extended, not closed.
- **I-A8-2 (budget fit depends on design choices).**
  - The core fits in 150 CPU-h only with:
    - (a) the reduced set R in predicted-null cells;
    - (b) MV-rural merged into one cell;
    - (c) 30-day event-dense tuning episodes.
  - Running the full set in every cell, with the three MV-rural families separate, would cost 310 CPU-h before tuning [ANALYSIS, `budget_variants.txt`].
  - FR must accept (a) and (b) explicitly.
- **I-A8-3 (unmeasured arms).** GP, meta-feature and NL arm costs rest on a +0.30 s/day allowance; only a GP proxy was measured (+0.16). The re-budget checkpoint (§7.2) covers this.
- **I-A8-4 (pilot controller caveat).**
  - On MV-rural, my pilot OFO (reference 1.0 p.u., external-grid voltage 1.025) saturates q at −Q_max for every arm, so the trajectories are identical.
  - Timing is unaffected. A6 must set v_ref/deadband per feeder.
  - Also, in an early pilot version, an unprojected IV-RLS estimate used between projections produced 30 violation-minutes in one MV-rural day. This is anecdotal; it supports projecting before every use.
- **I-A8-5 (secondaries compete).** a_d = 0.20 (S1) and the probe-cost runs (S2/S2') do not all fit in the cap together. FR should rank them; I recommend S1 first.

## Open questions
1. **FR:**
   - Is a merged MV-rural predicted-null cell (C5) acceptable?
   - Is the reduced set R, with the escalation rule, acceptable for predicted-null cells?
   - Is C1 kept (KR-1 ruling)?
2. **FR/A1:** does the order S1 (a_d = 0.20) before S2 (no-dither probe) stand?
3. **A6:** please supply:
   - the projection algorithm and its cost: is my Frobenius-FISTA proxy representative, or is a spectral-norm or vertex-pair projection needed?
   - the closed-form flop and state counts for `budget()`;
   - whether B10/N2 meta-training needs a neural network.
4. **User (OQ-4/U5, still open):**
   - workstation CPU model and physical core count;
   - whether the core matrix can run there unattended for about 1 day.
5. **User:** confirm BSD-3-Clause (or MIT) for the code release.

## What I could not do
- Use A5's G2 output: the file did not exist. No Δ_K2, floor or ceiling enters this report.
- Time A6's actual arms (not yet specified). I timed IV-RLS, IMM, a sparse-GP cost proxy and true-X only.
- Run IEEE-123 or OpenDSS this wave (stretch case; Gate-1 numbers reused).
- Measure workstation throughput, or confirm that the Haswell pin reproduces the container hash on a different CPU.
- Validate the full MV-rural configuration set (15 of 97 checked; the rest is an extrapolation of 2.7 min).

## Sources consulted
- **Project files [FACT]:** as listed in §1, plus `PROJECT_STATE.md` and `ISSUE_TRACKER.md` (I-009, I-033).
- **Software and licences:**
  - versions from `env_freeze.txt` [MEASURED];
  - the SimBench wheel content and licence files inspected in the venv [MEASURED];
  - other licence facts are as verified at Gate 1 (`phase1/gate1/A8_gate1_review.md`) and were not re-fetched this wave.
- **No new literature references** are cited.
- **Evidence files** (all in `/tmp/claude-0/s/127954732872/scratchpad/a8p3/`):
  - `episode_timing.py` (closed-loop pilot; imports A7's `a7p3/g1lib.py`) and `nbproj.py` (numba projection);
  - `year_case33bw_ivrls.json`, `year_case33bw_nominal.json` (one-year runs);
  - `timing_summary.txt` (all measurements);
  - `validate_ac.py` (AC validation pilot);
  - `prune.py`, with `extreme_*.npy` (hull pruning);
  - `sens_sparse.py` (sensitivity micro-benchmark);
  - `budget3.py`, with `budget3.txt` (20 s setup), `budget3_setupfix.txt` (10.7 s setup) and `budget_variants.txt`;
  - `env_freeze.txt`.
