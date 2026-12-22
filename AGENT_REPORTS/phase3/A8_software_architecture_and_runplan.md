# A8 — Software architecture and run plan (Phase 3, wave 2)

| Field | Value |
|---|---|
| Agent | A8, Software Engineering and Reproducibility Scientist |
| Date | 2026-12-18 (v1); **2026-12-22 (v2: urban timing, rulings applied)** |
| Task | v1: P3-T05; FR1-8 (A8-S1…S6, A7-c3/c4), prompt `AGENT_REPORTS/_prompts/2026-12-18_phase3_wave2.md`. v2: prompt `AGENT_REPORTS/_prompts/2026-12-22_FR_B6_and_A8_timing.md` (A8), plus D-016 (FR addendum, B-6) |
| Status | **v2 COMPLETE, with one BLOCKER (I-A8-6).** Under the frozen exact Wolfe projection, any estimate inside the hull is very expensive to project. On `case33bw`, IMM (B6) then costs 310 CPU-s per simulated day, about 940× the 0.33 s/day v1 assumed for its cost class. As frozen, the core is not 124.9 CPU-h. Fixes and costs are in §7.5. Urban-ii timing is in §7.4 (timing only). |
| v3 (2026-12-22, I-042) | **Blocker resolved in closed loop**, with conditions (§7.6). Prompt `AGENT_REPORTS/_prompts/2026-12-22_A8_projection_fix.md`. Core re-costed: **135.9 CPU-h (central) / 167.1 (conservative N3)** against the 150 cap. MV-rural is not re-timed because its hull is not declared final. |
| v4 (2026-12-22, D-017/D-018) | MV-rural re-timed on the frozen 874-vertex set; A5's conditions (a), (b) implemented and tested; final budget §7.6 (e). **Ratified code, median timing: 150.3 CPU-h central / 170.8 conservative** (maxima 177.1 / 207.1 are host noise). **With four exact speed-ups applied to every arm: 116.8 / 123.6** (worst-case maxima 143.6 / 159.9 → 144.3 after the ladder). Gate 3 review: `gate3/A8_review.md`. |
| Rulings applied in v2 | FR R4 (arm sets, 124.9 CPU-h core), R5 (draws, MV-mix), R7 (spawn-safe, resumable runner), D-014 (WSL2), D-015 (33-ii-T5 exploratory; urban-ii entry on ring 288), D-016 (urban-ii conditional, outside the cap, 70 CPU-h ceiling). Sections superseded by them are marked **[SUPERSEDED v2]**. |
| Blindness (v2) | I read `FR_phase3_interim_rulings.md`, `FR_blind_rulings_I039_I040.md` (incl. the addendum), `A1_preregistration_v2.md` §A5–§A6 only, `A7_G_screen.md`, and A5's `code/wolfe.py`. I opened **no** other A5 output (neither the scratchpad nor the report). My urban scripts compute and print **no** control cost, ceiling, violation count or arm comparison. |
| Pilot folder | `/tmp/claude-0/s/127954732872/scratchpad/a8p3/` (scratchpad only; no repo code, no git) |

**Tags.** [MEASURED] = output of my scripts in this session. [ANALYSIS] = my reasoning or arithmetic on measured inputs. [PROPOSED] = a design choice to freeze at Gate 3. [FACT] = taken from the named report or file.

---

## 0. Bottom line

### 0.1 v2 (2026-12-22)
1. **Urban timing, 7-day closed loop [MEASURED, CPU time, one process; `timing_urban_summary.txt`].**
   - Setup: SimBench `1-MV-urban--0-sw`, PV ×6.791, DER rule (a), 150 buses, 12 configurations with daily switching, A5's exact Wolfe projection onto a 217-vertex proxy hull.
   - CPU-s per simulated day: B0 0.64, B2 0.74, U2 every tick 8.47, U2 every 15 ticks 0.80, **B6 (IMM) 8.61**. B6's cost is almost all projection.
2. **Urban-ii under D-016** (5 draws × 10 seeds × 11 arms, 6 months, TP-3 at 32 trials; tuning included):
   - **72.4 CPU-h**, above the 70 CPU-h ceiling;
   - after step 1 (U2 every 15 ticks): **53.0 CPU-h**, which fits;
   - after step 2 (3 draws): 36.5 CPU-h.
   - Under the conservative case (N3 projects like IMM): 97.5 → 78.2 → **54.0**, so it fits only after step 2.
   - For the original task 1 matrix (3 or 5 draws × 10 seeds × 11 arms, U2 every tick): 48.1 / 72.4 CPU-h at 6 months, 83.7 / 131.7 CPU-h at 12 months.
3. **BLOCKER I-A8-6 (exact Wolfe on hull-interior estimates) [MEASURED].**
   - Wolfe's stopping test is relative to ‖x‖, and ‖x‖ goes to 0 for a point inside the hull. Wolfe then builds up to 37 atoms (6×6 + 1).
   - On `case33bw` (613 vertices), IMM estimates are convex mixtures of bank members, so they sit inside the hull. They cost **215 ms per tick, i.e. 310.7 CPU-s per simulated day, or about 31 CPU-h per one-year run**.
   - At that cost, the R4 `case33bw` cells re-cost to about 4,460 CPU-h.
   - Separately, A5's `wolfe.py` **crashed** (IndexError, empty active set) on 1 of 30 interior test points.
   - **Fix tested [MEASURED]:** certify membership from the arm's own convex weights over vertices of 𝒱, with the same KKT tolerance. B6 then costs 0.14 (`case33bw`) / 0.74 (urban) CPU-s per day.
   - Even with that fix, the R4 core re-costs to **≈ 151 CPU-h**, not 124.9. This is because exact Wolfe on 613 vertices costs more than v1's FISTA proxy on 98 vertices (B2 0.66 vs 0.49 s/day, U2 2.12 vs 0.44). MV-rural is not re-timed, because its hull is not frozen.
   - **A5 and FR must rule before the freeze (§7.5).**
4. **Rulings applied:**
   - R4 table and secondaries (§7.3);
   - spawn-safe, resumable runner with per-run checkpoints (§2.1);
   - exact Wolfe only, with FISTA removed (§2);
   - `analysis_family` field, with 33-ii-T5 marked exploratory (§6);
   - WSL2 primary and native Windows fallback (§4, §8);
   - urban-ii as a conditional cell funded outside the cap (§7.4).

### 0.2 v1 (2026-12-18), kept for the record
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
  control/         projection.py (exact Wolfe min-norm point, A5 code/wolfe.py ported unchanged in logic + KKT test; NO FISTA; v2)
                   membership.py (convex-weight membership certificate, only if A5/FR adopt it, §7.5)   ofo.py   droop.py (B1)
  protocol/        metrics.py (VM_W, VI_W, J_post, excess cost, T_eps, J_rev, J_mix, J_ss, estimator BWT/FWT; A1 §A9)
                   budget.py (matched-budget accounting, +/-5 % check vs N3)   stats.py (paired hierarchical bootstrap, Holm, TOST)
  runner/          seeds.py (SeedSequence tree, §4)   run_one.py   matrix.py (expands prereg/run_matrix.yaml)   manifest.py
                   pool.py (spawn-safe process pool, §2.1)   checkpoint.py (per-run state snapshots, §2.1)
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
    Xc   = proj(Xhat)    # exact Wolfe for EVERY arm at every tick (A1 v2 §A5; no arm skips it by declaration) [v2]
    q_cmd = ofo.step(meas.v, q_cmd, Xc)           # fixed, learner-independent projected OFO (A6 spec)
    log.tick(...)                                 # §6
```

- **Label-leak guard:** `test_no_label_leak.py` runs every label-free arm with the label and truth fields replaced by sentinels. It asserts that the trajectory is bit-identical. This enforces A1 §A7 item 4 mechanically.
### 2.1 Runner: spawn-safe, resumable, per-run checkpoints (FR R7, D-014) [PROPOSED v2]
- **Spawn-safe.** Every module runs under start method `spawn`: no lambdas, closures or module-level state computed in `__main__`. A worker receives only `(run_spec_path, env_pins)` and rebuilds everything from config files. Every entry point sits under `if __name__ == "__main__":`. `_env.py` sets the thread and BLAS pins in the parent's `os.environ` before numpy is imported, because spawn re-imports numpy before any initializer runs (FR R7 evidence). The pool is `concurrent.futures.ProcessPoolExecutor(mp_context=get_context("spawn"))` on every platform, so Linux and Windows run the same code path.
- **Resumable at run level.** `matrix.py` skips any run whose `manifest.json` has `status = OK` and whose `run_id` matches the current config hash. Runs are claimed atomically by creating a lock file (`O_EXCL`); a stale lock older than 2× the run's expected CPU time is reclaimed.
- **Per-run checkpoints.** Every 30 simulated days (43,200 ticks), `checkpoint.py` writes the following to `ckpt_<tick>.npz` with a SHA-256 sidecar:
  - plant voltage warm start;
  - the commanded q;
  - estimator state (all arrays declared in `budget()`);
  - the projection's active set **and its weights (S, w)** [v3: with the warm-started tolerance the projection is path-dependent, so bit-identical resume needs both];
  - metric accumulators;
  - tick index.
  The files are written to a temporary name and then renamed atomically. Exogenous, noise and dither streams are regenerated from the seed tree, so no RNG state is stored. A restarted run resumes from the last valid checkpoint.
  - `test_checkpoint.py` asserts that a run interrupted at a checkpoint and resumed is **bit-identical** (strict trajectory hash) to an uninterrupted run.
  - Checkpoints are deleted once the run is `OK`.
- **Storage hygiene (R7):** results and checkpoints go in a local, non-synced directory inside the WSL2 ext4 filesystem (not `/mnt/c`), excluded from real-time scanning. Power and sleep settings are fixed by the user.
- **CI:** the smoke matrix runs with `spawn` on Linux (catches regressions without a Windows runner) and includes one kill-and-resume test.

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

**Platforms (D-014, FR R7) [v2].**
- **Primary: WSL2 (Ubuntu) on the user's Windows workstation, with the same `uv.lock` as the container.** The container golden hashes must then reproduce (Linux wheels, `OPENBLAS_CORETYPE = Haswell`).
- **Fallback: native Windows CPython 3.13**, with the same pins and per-platform golden hashes in `tests/golden/<platform>/`. Cross-platform acceptance is the ≤ 1e-9 relative tolerance test on every pre-registered metric, recorded in `env.json`. Bit-identity across operating systems is not required.
- The WSL2 installation commands are given to the user at the start of Phase 5, and the user runs them (D-014).
- [MEASURED v2] A repeated 7-day urban B2 run gave the identical strict hash (`2138945bb32d1b89`).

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
| L0 | `manifest.json` | `run_id` (sha256 of the canonical config); prereg SHA-256; git commit; lock hash; `env.json` hash; feeder; cell; family; arm id; method-config hash and frozen hyper-parameters (from tuning); seed tuple; a_d; σ_n; L; λ_ev; D_r; horizon; Δt; host; CPU and wall time; **`analysis_family` ∈ {F1-confirmatory, exploratory, predicted-null, reference}** and **`cell_role` ∈ {core, conditional (urban-ii), secondary, supplementary}** [v2, D-015/D-016]; status (`OK` / `CERT_BREACH` / `SOLVER_FAIL` / `OSCILLATION`); strict trajectory hash | ~2 kB |
| L1 | `summary.json` | Every pre-registered per-run metric (A1 §A9): VM_W, VI_W, J_post, J_ss, J_rev, J_mix, estimator E_rev / BWT / FWT, compute per step (median and p99 wall per tick), budget counters (persistent floats, flops per tick, update calls, offline configurations), saturation fraction, projection-active fraction | ~5 kB |
| L2 | `windows.parquet` + `hourly.parquet` (zstd) | One row per event or regime entry e: t_e, true regime, first/repeat tag, **sub-cell tag (e.g. `33-ii-T5`, `urban-ii-ring288`) with its own `analysis_family`**, label-available time, per-window cost, VM, VI, T_ε inputs. Hourly aggregates (8,760 rows): mean cost, max\|V−1\|, violation integral, ‖X_c − X_true‖/‖X₀‖ (from 15-min truth checkpoints), projection distance | < 1 MB |
| L3 | `trace.parquet` | Per-tick V at DER buses, q_cmd, q applied, dither, c(t), v(t). **Only for trace runs** (seed 0, draw 0, every arm and cell), for A9's time-series figures | ~15 MB |

**Exploratory flag (D-015) [v2].** `aggregate.py` reads `analysis_family` from `prereg/run_matrix.yaml`, never from results.
- Holm correction is applied **only** across F1-confirmatory contrasts.
- Every table and figure row from an exploratory unit (33-ii-T5, OC-3) is labelled "exploratory".
- `test_aggregate.py` fails if an exploratory unit enters the Holm family or a confirmatory table.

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

### 7.1 Representative episode [MEASURED, `episode_timing.py`, `timing_summary.txt`] — **[SUPERSEDED v2 for projection cost: FISTA proxy; see §7.4–§7.5]**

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

### 7.2 Core matrix given G1 [PROPOSED; `budget3.py` → `budget3_setupfix.txt`; conservative version with 20 s setup in `budget3.txt`] — **[SUPERSEDED v2 by FR R4/R5, §7.3]**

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

### 7.3 Ruled core matrix (FR R4/R5, D-015) [FACT: FR R4.2 table; adopted]

| Cell | Arms | Draws × seeds | Episode | CPU-h (FR, v1 cost classes) | `analysis_family` |
|---|---|---|---|---|---|
| 33-ii | F (18), B8 at L = 30 min; N0–N2 ablation here only | 5 × 10 | 1 yr | 47.1 | predicted-null (family mean below the floor); **sub-cell 33-ii-T5 = exploratory (OC-3, D-015)** |
| 33-iii | R + B7 + B8 at L ∈ {30 min, ∞} (13) | 5 × 10 | 1 yr | 24.9 | predicted-null |
| 33-i | R (10) | 3 × 10 | 1 yr | 12.6 | predicted-null |
| MV-mix (merged MV-rural ×2 year) | R, U2 every 15 ticks | 3 × 10 | 1 yr | 24.0 | predicted-null |
| TP-1 / TP-2 tuning | 13 + 6 arms × 32 scrambled-Sobol trials × 3 tuning draws (ids ≥ 1000) × 30 d | — | 30 d | 9.6 + 6.6 | — |
| V | AC validation, golden hashes | — | — | 0.1 | — |
| **Core** | | | | **124.9** | |

- Family (iv) (old C4) is deleted.
- **Escalation** (predicted-null cell rerun with F if N3 beats all of R, ≈ 15.7 CPU-h) comes before every secondary.
- **Secondaries, in order while ≤ 150:**
  1. unprojected B2 and N3 in 33-ii, draws 0–2 (+4.1);
  2. a_d = 0.20 in 33-iii, R, 3 draws (+12.6);
  3. no-dither probe (B0, B5, B6, U1, U2) in 33-ii (+5.3) → 146.9.
- **Re-budget ladder (core overrun only):**
  1. drop the secondaries;
  2. U2/15 on MV-mix (already applied);
  3. tuning 32 → 16 trials;
  4. MV-mix shortened to 6 months.
- **Inference:** 5-draw cells use the hierarchical bootstrap plus a draw-level t check; 3-draw cells use the stratified bootstrap, conditional on the drawn schedules (R5).
- **The 124.9 figure rests on v1's FISTA-proxy cost classes. §7.5 shows it does not hold under the frozen exact Wolfe projection.**

### 7.4 Urban timing and the conditional urban-ii cell (D-016) [MEASURED timing only; `urban_timing.py`, `budget_urban.py`, `timing_urban_summary.txt`]

**Method.** Same closed loop as §7.1, with these changes:
- SimBench `1-MV-urban--0-sw`, s = 6.791, DER rule (a): buses 119, 120, 121, 125, 132, 134 (A7 G-screen); 150 buses.
- 12 configurations (base + 11 (ii) branch exchanges), switched daily 06:00–24:00.
- **A5's `wolfe.py` imported unchanged**, onto a 217-vertex hull that I built in A5's layout (configurations × load {0.2, 0.6, 1.0} × PV {0, rated} × common-mode q {−, 0, +}, plus X₀). This is a proxy; urban's frozen 𝒱 does not exist yet.
- 7 days; one process; 1 BLAS thread; Haswell kernel; **CPU time**, because the container was shared with A5 (load ≈ 5).
- Solver check: max |ΔV| = 5.0·10⁻¹⁴ p.u. against pandapower on all 12 configurations.
- **No control cost, ceiling or arm comparison was computed.**

| Arm (class) | CPU-s per simulated day | Per tick | Note |
|---|---|---|---|
| B0 (also B_nc/B1 without the projection; B5, B7, U1 assumed equal) | 0.641 | 0.45 ms | projection of a vertex: active set 1 |
| B2 IV-RLS (B4 assumed equal) | 0.743 (repeat 0.754) | 0.52 ms | |
| **B6 IMM** | **8.606** | 5.98 ms | **Wolfe 7.84 s/day: the estimate is inside the hull, active set median 17** |
| B6 with the membership certificate (§7.5) | 0.736 | | |
| U2 every tick | 8.465 | 5.88 ms | Jacobian 4.8 ms per call (150 buses) |
| U2 every 15 ticks | 0.801 | | |
| N3 | central: B2 + 0.30 = 1.05 [ANALYSIS]; conservative: = B6 | | not implemented yet |
| Setup per run | 9.5–11.2 s | | includes building the vertex set |

**Urban-ii cost (tuning TP-3 included; 182-day episode) [ANALYSIS on the measured rates]:**

| Design | Central (N3 = B2 + 0.3) | Conservative (N3 = B6) | With B6 membership certificate (N3 central / conservative) |
|---|---|---|---|
| **D-016: 5 draws × 10 seeds × 11 arms (R + B7), 6 months, 32 trials, U2 every tick** | **72.4 (> 70)** | 97.5 (> 70) | 46.2 / 71.3 |
| D-016 step 1: U2 every 15 ticks | **53.0 (≤ 70)** | 78.2 (> 70) | 26.8 / 52.0 |
| D-016 step 2: + 3 draws | 36.5 | **54.0 (≤ 70)** | 18.3 / 35.8 |
| Task 1 reference: 3 / 5 draws, 6 months, U2 every tick | 48.1 / 72.4 | 65.6 / 97.5 | 29.9 / 46.2 |
| Task 1 reference: 3 / 5 draws, 12 months | 83.7 / 131.7 | 112.7 / 176.0 | 53.5 / 85.5 |

- TP-3 (6 arms B1, B2, B4, B5, B6, N3 × 32 trials × 3 tuning draws × 30 d) costs 11.7 CPU-h in the central case, 17.7 conservative and 5.4 with the certificate.
- **Reading [ANALYSIS]:** under D-016's own order, urban-ii fits the 70 CPU-h ceiling after **step 1** (central) or after **step 2** (conservative). It is "not run" in neither case.
- These are container CPU-s with a proxy hull. A5's frozen urban 𝒱 may be larger, and Wolfe cost grows with |𝒱| (§7.5). **Re-time urban once 𝒱 is frozen.** Only the arithmetic changes, not D-016's rule.
- Urban-ii runs only if admitted, outside the 150 cap, with `cell_role = conditional`.

### 7.5 BLOCKER I-A8-6: exact Wolfe cost on hull-interior estimates [MEASURED; `b6.jsonl`, `winterior.jsonl`]

> **v3 update: resolved for feasibility; see §7.6.** The fix (warm start from (S, w), absolute stop at 1e-6·‖X₀‖, active set never emptied) gives IMM 0.85–1.14 CPU-s/day in closed loop, against 335. Trajectories agree with the exact projection to ≤ 1.1·10⁻⁶. The core re-costs to 135.9 CPU-h (central) / 167.1 (conservative). The text below is the v2 diagnosis.

| Case | Vertices | Cost |
|---|---|---|
| Exterior points, cold (s = 0.05–0.5 ‖X₀‖) | 217 / 613 | 0.1–0.6 / 0.4–1.9 ms |
| Interior points (convex combinations of 2, 10 or 40 vertices), cold | 217 / 613 | median 5–6 / 17–57 ms; max 87 / 159 ms |
| **`case33bw` B6 IMM in closed loop (warm start + KKT check)** | 613 | **215 ms per tick = 310.7 CPU-s/day ≈ 31 CPU-h per one-year run**; active set 37 = dim + 1 |
| `case33bw` B6 with the membership certificate | 613 | 0.136 CPU-s/day |
| `case33bw` B2 / U2 / B0 | 613 | 0.658 / 2.115 / 0.180 CPU-s/day (v1 FISTA classes: 0.492 / 0.44 / 0.232) |

- **Cause [ANALYSIS].** In `wolfe.py` the stopping test is relative to ‖x‖. For a point inside conv(𝒱), x goes to 0, so the test is never met early, and Wolfe adds atoms up to dimension + 1 (37) with a least-squares solve each step. The warm-start KKT check then often forces a cold restart. Exterior points are cheap.
- **Robustness defect [MEASURED].** A5's `wolfe.py` raised `IndexError` (the active set was emptied by the line search) on 1 of 30 interior urban test points.
- A patched copy, `a8p3/wpatch/wolfe.py`, does three things:
  - it adds an absolute floor ‖x‖ ≤ 1e-12·σ;
  - it never empties the active set;
  - it skips the KKT restart at x ≈ 0.
- The patch had 0 failures and gave identical outputs on all other cases. It cuts the `case33bw` k = 2 interior cost from 36 to 4.7 ms, but **does not** fix the 37-atom cases (k = 10: 55 ms).
- **I did not edit A5's file.**
- **Consequence for the core [ANALYSIS; `budget_urban.txt`]:**
  - Re-costing the three `case33bw` cells and TP-1 with the measured Wolfe classes gives **≈ 4,460 CPU-h** with plain Wolfe on B6. That is infeasible.
  - With the membership certificate for B6 it gives **120.2 CPU-h** (FR's figure for the same items: 94.2). The core then becomes **≈ 150.9 CPU-h**, assuming MV-mix and TP-2 are unchanged (not re-timed: the MV-rural 𝒱 is SLOT-A5-7).
  - That is just above the cap **before** secondaries, so ladder step 3 (tuning 32 → 16) would apply.
  - A learner whose estimates settle **inside** the hull (N3, B9, B10, or B2 late in a visit) would hit the same cost. The central N3 figure assumes it does not.
- **Options for A5 / FR (rule before the freeze) [PROPOSED]:**
  1. **Membership certificate before Wolfe:** if the arm emits explicit convex weights over 𝒱 (B5, B6, B7, B8, U1) and they pass Σw = 1, w ≥ −1e-15 and ‖Σw·v − X̂‖ ≤ 1e-12, then Π_𝓗(X̂) = X̂ exactly.
     - This is a computed certificate, not a declaration, so it is consistent with A1 v2 §A5 "no arm skips it by declaration".
     - `test_projection.py` would assert that it agrees with Wolfe to ≤ 1e-12.
  2. **An interior fast path for all arms:** an LP or warm-started membership test with an absolute tolerance, then Wolfe only for points outside. This is needed if learners converge inside 𝓗.
  3. A5 fixes the empty-active-set crash and adds an absolute tolerance in `wolfe.py`, and reruns its KKT unit test **on interior points too**. The current 150-point test uses exterior points.
- **Until then:** the v2 matrix numbers are conditional on option 1 (or an equivalent). The re-budget checkpoint (1 seed × 7 days, every arm, frozen 𝒱) is mandatory before the freeze.

### 7.6 v3: projection fix (I-042) reviewed, implemented and confirmed in closed loop [MEASURED; `wpatch/wolfe2.py`, `test_wolfe2.json`, `fix7d.jsonl`, `cmp_traj.py`, `budget_fix.txt`]

**(a) Review of the orchestrator's argument and `pilot_code/orch/wtest.py`.**
- **Diagnosis: correct.** In A5's code the warm start keeps S but not w, and the stopping test is relative to ‖x‖. Both are confirmed by the closed-loop numbers below.
- **"The returned matrix is in 𝓗 whatever the tolerance": correct, with one condition.** The output must be formed as Σ w_k V_k with w ≥ 0 and Σw = 1. A5's code and `wtest.py` return x + y, which equals Σ w V_k only up to rounding of Σw. My version returns w·V[S] directly.
- The tolerance then affects only accuracy, at most abst, by the projection inequality ‖p − Π‖² ≤ ‖p − X̂‖² − ‖Π − X̂‖².
- **Four defects in `wtest.py`, fixed in my copy:**
  1. The tolerance is in raw units. That is about X₀-normalised on A5's 10-MVA set (‖X₀‖ = 1.06), but 60× looser on a feeder in p.u./MVAr (urban ‖X₀‖ = 0.0159). Mine uses abst = 1e-6·‖X₀‖₂.
  2. The ratio test can divide 0/0 (w = a = 0) and give NaN weights.
  3. Hitting `itmax` is silent. Mine counts it, retries cold and keeps the in-hull point.
  4. Path dependence (see the checkpoint bullet in §2.1).
- **Two consequences to freeze (A5/A1):**
  1. A1 v2 §A5's KKT unit test (≤ 1e-8) holds only for points farther than abst from 𝓗. Points within abst are tested by ‖Π̂ − X̂‖ ≤ abst.
  2. Certificate computations (δ_out, ρ̄_need) must use the **tight** solver (abst = 0), not the run-time setting.

**(b) Unit tests** (`test_wolfe2.json`; A5's frozen 613-vertex `case33bw` set and my 217-vertex urban proxy):
- **Interior** (convex combinations of 2, 10 or 40 vertices; 180 points): returned point within ≤ 1.0·10⁻⁶ ‖X₀‖ of X̂; weights valid; 0 failures. Cold: 1.3–16 ms median.
- **Boundary:** every vertex returns itself (distance 0). Re-projecting 90 projected points moves them ≤ 1.0·10⁻⁶.
- **Exterior** (90 points at s = 0.01–0.5 ‖X₀‖):
  - tight mode agrees with A5's exact Wolfe to ≤ 2.1·10⁻¹⁶;
  - KKT certificate ≤ 5.6·10⁻¹⁴;
  - CLARABEL differs by up to 9.5·10⁻⁵, but that is CLARABEL's own inaccuracy at these scales (it warned).
- **The A5 crash case is reproduced** (urban, interior k = 2, case 0). It is fixed: distance 9.8·10⁻⁷, 0 failures.

**(c) Closed loop, `case33bw`, 7 days, A5's frozen 613-vertex set, the fix applied to every arm with no library-arm path** (CPU-s per simulated day; one process, 1 BLAS thread, shared host):

| Arm | A5 original | Fix, abst 1e-12 | **Fix, abst 1e-6** | Trajectory agreement, fix 1e-6 vs exact |
|---|---|---|---|---|
| B0 | 0.251 | 0.200 | **0.204** | identical (0.0) |
| B2 IV-RLS | 0.940 | 0.438 | **0.425** | ≤ 1.8·10⁻¹⁵ Q_max; X̃ ≤ 3.8·10⁻¹⁵ ‖X₀‖ (vs A5 original) |
| B6 IMM (interior) | **335.2** (1 d) | 3.153 | **0.845** (7 d); 1.143 (1 d) | vs fix-1e-12 (7 d): ≤ 1.1·10⁻⁶ Q_max, X̃ ≤ 1.0·10⁻⁶ ‖X₀‖; vs A5 original (1 d): ≤ 7.9·10⁻⁷ Q_max, 1.1·10⁻⁶ ‖X₀‖ |
| U2 | 1.707 | 1.074 | **1.474** | ≤ 4.2·10⁻¹⁵ Q_max; X̃ ≤ 5.9·10⁻¹⁴ ‖X₀‖ |

- **Projection failures: 0 in all runs.** B6 is about 300–400× faster than A5's original.
- Differences stay at the tolerance over 10,080 ticks; they do not accumulate (the OFO contracts).
- Run-to-run CPU time varies by about ±30 % on the shared host (U2 1.07 vs 1.47). The budget uses the maximum measured value.

**(d) Core re-cost against the 150 CPU-h cap** (`budget_fix.py` → `budget_fix.txt`):
- **MV-rural is not included.** `a5p3/VMV_mvr_x2.npy` exists, but A1 v2 still lists SLOT-A5-7 (the MV-rural vertex set and certificate) as open, and no decision record freezes it. I asked nobody, and I did not open A5's report. MV-mix (24.0) and TP-2 (6.6) are therefore carried from FR R4, which used v1 FISTA-proxy classes. **Re-time them once SLOT-A5-7 closes.**

| | 33-ii | 33-iii | 33-i | MV-mix (carried) | TP-1 | TP-2 (carried) | V | **Core** |
|---|---|---|---|---|---|---|---|---|
| FR R4 (v1 classes) | 47.1 | 24.9 | 12.6 | 24.0 | 9.6 | 6.6 | 0.1 | 124.9 |
| **Central** (N3/B9/B10/N0–N2 = B2 + 0.30 s/day) | 50.2 | 30.2 | 16.0 | 24.0 | 8.8 | 6.6 | 0.1 | **135.9 ≤ 150** |
| Conservative (those arms project like IMM: B6 + 0.30) | 72.1 | 33.8 | 18.2 | 24.0 | 12.3 | 6.6 | 0.1 | **167.1 > 150** |

- **Central case:**
  - secondary 1 (unprojected B2 + N3) fits: **139.6**;
  - secondary 2 (a_d = 0.20) would take it to 155.6, over the cap; so would the probe run.
  - The escalation reserve is 14.1 CPU-h.
- **Conservative case:** ladder steps 3–4 apply, because this is a core overrun (R4):
  - tuning 32 → 16 trials gives about 157.6;
  - MV-mix at 6 months gives **about 145.6 ≤ 150**, with no secondaries [ANALYSIS].
- **Decision point:** which case holds is known only once A6's arms are implemented. Check it at the 7-day re-budget checkpoint (every arm, frozen 𝒱, `case33bw` + MV-rural) before the freeze.

**(e) v4 (2026-12-22): MV-rural re-timed on the frozen 874-vertex set, A5's conditions added, final core budget** [MEASURED timing only; prompt `AGENT_REPORTS/_prompts/2026-12-22_phase3_close.md` (A8); evidence in `/tmp/claude-0/s/127954732872/scratchpad/a8p3/`: `mvr7d.jsonl`, `c33_repeat.jsonl`, `mvr_repeat.jsonl`, `paired_v1v2.jsonl`, `w3.jsonl`, `w3b.jsonl`, `test_conditions.json`, `speedups.json`, `budget_final.txt`, `budget_v4.py` → `budget_v4.txt`]

*(e1) What was run.*
- MV-rural ×2: D-017 vertex set `a5p3/VMV_mvr_x2.npy` (874 vertices, stored in units of ‖X₀‖₂; vertex 0 equals my X₀ to 5·10⁻¹⁷ ‖X₀‖ after rescaling). V_ref 1.025, (ρ̄, ᾱ) = (0.25, 0.15). Arms B0, B2, B6, U2, U2 every 15 ticks; 7 days; seed 0.
- `case33bw` B0, B2, B6 and U2 were re-run with the same code. In total 36 timing-only 7-day runs, 1 process, 1 BLAS thread, CPU time. No control quantity was computed or printed.
- **A5's two conditions are now in `wpatch/wolfe2.py` (v2, SHA-256 `47963a60…c29a102a`):**
  - (a) for exterior points (‖x‖ > abst), the gap/KKT test is kept, with a cold restart if the gap exceeds 1e-11·‖x‖·‖X₀‖;
  - (b) the output is formed as Σ_s w_s v_s with `assert w ≥ 0 and |Σw − 1| ≤ 1e-12`.
- **Tests on the frozen 874-vertex set** (`test_conditions.json`):
  - interior points: within ≤ 1.0·10⁻⁶ ‖X₀‖;
  - exterior points: agree with tight mode to ≤ 7.5·10⁻¹⁵, KKT ≤ 2.6·10⁻¹⁵;
  - 0 weight violations, 0 non-convergences;
  - a corrupted weight vector raises the assertion as required.
  - The v3 suite on the 613-vertex and urban sets gives unchanged results.
- **Closed-loop counts:** 0 projection failures in every abst = 1e-6 run. Condition (a) fired 4 times, all resolved, all in MV-rural U2 every tick (which is not a core arm).
- **Pilot-code mismatch.** `AGENT_REPORTS/phase3/pilot_code/a8p3_v2/wolfe2.py` (SHA-256 `e8885d09…67c45ce`) is the **pre-ratification** v1 without (a) and (b). This matches I-052. The v2 file must replace it as the cited implementation (I-A8-11).

*(e2) MV-rural per-day cost* (CPU-s per simulated day; median of n runs, all with an identical trajectory hash):

| Arm | n | median | min–max | proj share | Note |
|---|---|---|---|---|---|
| B0 | 1 | 0.484 | — | 32 % | sens 0.18 s/day is the per-15-tick truth log |
| B2 | 2 | 0.801 | 0.781–0.821 | 46 % | |
| B6 | 3 | 0.800 | 0.793–0.835 | 44 % | active set 14 median |
| U2 every tick | 1 | 4.145 | — | 26 % | sens 68 %; not a core arm |
| **U2 every 15 ticks (MV-mix)** | 3 | **0.705** | 0.624–0.756 | 52 % | |

- Setup is 20.0 CPU-s per run (build 12.4 s).
- **Tight mode is not usable in closed loop** (abst 1e-12, MV B6): 18.5 s/day, 10,075 cold restarts and 9 non-convergences. This confirms D-017: tight mode is for offline certificate quantities only.

*(e3) Host noise: how much of 135.9 → 159.9 is real?*
- All runs of a given arm reproduce the **same trajectory hash**. Their CPU-time spread is therefore pure shared-host variability.
- On `case33bw` it is large:

| Arm | n | min–max | max/min |
|---|---|---|---|
| B0 | 4 | 0.204–0.333 | 1.63 |
| B2 | 6 | 0.425–0.780 | 1.84 |
| B6 | 12 | 0.845–1.473 | 1.74 |
| U2 | 6 | 1.092–1.474 | 1.35 |

- **A5's conditions cost nothing measurable.** A paired, alternating test (v1 vs v2, 3 runs each, `case33bw` B6, identical hash) gives medians 1.062 vs 1.111 s/day. The difference is well inside the noise. `case33bw` had 0 restarts.
- **Decomposition of the +24.0 CPU-h** (v3 135.9 → `budget_final.txt` 159.9, both using maxima):
  - **real:** MV-mix measured 20.6 vs 24.0 carried (−3.4); TP-2 6.6 vs 6.6 (0); conditions (a)/(b) ≈ 0;
  - **noise:** +27.4 on the `case33bw` cells (33-ii +14.3, 33-iii +7.2, 33-i +3.9, TP-1 +2.1), from bit-identical work.
  - The real change is therefore slightly **downwards**.
- **This does not make 135.9 correct.**
  - v3 sat on the low tail: its single 7-day B0 and B2 runs are the minima of today's pool.
  - A maximum keeps rising as runs are added: with the full pool it is 177.1, not 159.9.
  - **The median is the honest central statistic: 150.3**, at the cap.

*(e4) Final core budget, ratified code (wolfe2 v2), no speed-ups* (CPU-h, cap 150; `budget_v4.txt`):

| Timing statistic | N3 model | 33-ii | 33-iii | 33-i | MV-mix | TP-1 | TP-2 | V | **Core** | After ladder 3 / 4 |
|---|---|---|---|---|---|---|---|---|---|---|
| min | central | 46.6 | 26.6 | 13.9 | 20.4 | 8.6 | 6.6 | 0.1 | 122.8 | — |
| **median** | **central** | 60.4 | 33.9 | 17.9 | 20.9 | 10.4 | 6.7 | 0.1 | **150.3** | 141.8 / — |
| **median** | **conservative** | 74.8 | 36.3 | 19.4 | 20.9 | 12.7 | 6.7 | 0.1 | **170.8** | 161.1 / **151.5 > 150** |
| max | central | 72.5 | 42.3 | 22.1 | 21.3 | 11.9 | 6.7 | 0.1 | 177.1 | 167.7 / **157.9 > 150** |
| max | conservative | 93.6 | 45.8 | 24.2 | 21.4 | 15.3 | 6.7 | 0.1 | 207.1 | 196.2 / **186.3 > 150** |

- "central" means N3, B9, B10 and N0–N2 cost B2 + 0.30 s/day; "conservative" means max(B2, B6) + 0.30. MV-mix uses U2 every 15 ticks (ladder step 2, already applied).
- **On the ratified code as is, the ladder is exhausted in 3 of the 4 non-minimum cases.** A1 §A6.3 step 4 would then hand the decision to FR.
- Ladder step 3 (tuning 32 → 16) is also the step that I-050 says disadvantages the learning arms.

*(e5) Cost cuts that apply to every arm that has the cost, so no comparator is weakened alone* (median timing; cumulative; numerical effect measured against wolfe2):

| # | Change | Applies to | Numerical effect | Saving, central (cons.) | Status |
|---|---|---|---|---|---|
| 1 | Build the feeder, configurations, plants and 𝒱 **once per worker** and keep them in memory (or a pickle: load 0.58 s `case33bw`, 2.50 s MV, vs 8.6 / 20.0 s per run) | every run | none (same objects) | **−11.2** | measured; runner change only |
| 2 | **Skip the projection for B0**: X₀ is vertex 0, so Π(X₀) = X₀ exactly. Bank outputs ĉ·X_j are continuous (R-A8-6), so nothing else can be cached | B0 | none | −1.9 | measured component |
| 3 | **wolfe3**: affine minimiser by the bordered Gram/KKT solve with a residual check and the SVD fallback of wolfe2; row norms computed only when needed (`wpatch/wolfe3.py`, SHA-256 `7f498a10…cd224c6dc`) | every projected arm | trajectories vs wolfe2 ≤ 4.8·10⁻¹² Q_max, X̃ ≤ 1.3·10⁻¹¹ ‖X₀‖; unit suite: tight vs A5 ≤ 2.4·10⁻¹⁴, KKT ≤ 7.3·10⁻¹⁵, interior ≤ 1.0·10⁻⁶; 0 failures | **−18.4 (−32.1)** | measured paired: projection CPU B6 −52 %, B2 −32 %, U2 −6 % (`case33bw`); MV B6 −36 %, B2 −18 %, U2/15 −17 %. **Needs A5 ratification** |
| 4 | Exact sensitivity with broadcast diagonal products in place of dense `np.diag` products (same algebra) | U2 (and the truth log) | ≤ 3.3·10⁻¹⁴ relative | −2.1 | measured: 0.187 → 0.124 ms (`case33bw`), 2.49 → 1.00 ms (MV) |
| 5 | **Vectorise the 10 seeds of a (cell, draw, arm)** in lock-step: one fixed-point solve with a 10-column right-hand side | every arm | ≤ 1.6·10⁻¹⁶ p.u.; changes bits, so golden hashes must be generated in this mode | −19.7 (−19.3), plant part only | plant solve measured 4.6× (`case33bw`) and 2.3× (MV) faster. The estimator and OFO batching are not measured and not counted. The projection stays per seed. Larger runner change |
| — | A first wolfe3 attempt with an SVD condition check gave **no** saving (`w3.jsonl`), so the gain is not generic | — | — | 0 | reported as a null |

- Not counted, and not recommended without a ruling:
  - U2 every 15 ticks on `case33bw` (it changes an upper-bound arm);
  - seeds 10 → 5 (I-049). That would save 56.1 CPU-h on ratified code, or 44.7 with cuts 1–4, but it lowers power for every contrast, which is a statistics ruling and not mine.

*(e6) Recommended final budget: cuts 1–4 (exact or ≤ 5·10⁻¹² Q_max), applied to every arm before the 7-day checkpoint* [ANALYSIS]:

| Timing / N3 | Core | + S1 | + S2 | + S3 | Escalation reserve | Ladder |
|---|---|---|---|---|---|---|
| **median / central** | **116.8** | 120.8 | 134.7 | 142.1 | 15.4 | not needed |
| **median / conservative** | **123.6** | 128.1 | 142.4 | 149.8 | 17.7 | not needed |
| max / central | 143.6 | 148.5 | 166.5 ✗ | — | 18.5 | not needed; S2 does not fit |
| max / conservative | 159.9 | ✗ | — | — | 24.2 | step 3 → 153.2; step 4 → **144.3** |

- Cells at median/central: 33-ii 48.7, 33-iii 26.8, 33-i 13.9, MV-mix 17.4, TP-1 6.3, TP-2 3.6, V 0.1.
- With cut 5 as well: median/central 97.2, max/conservative 140.5 (no ladder).
- **Final numbers to cite:**
  - **central 116.8 CPU-h; conservative 123.6** (median timing, cuts 1–4);
  - host-noise envelope up to 143.6 / 159.9 (maxima);
  - every case fits ≤ 150 by ladder step 4 at the latest.
  - Without the cuts: 150.3 / 170.8.
- **Statistic for the checkpoint (I-A8-12).**
  - A1 §A6.3 step 1 ("at the measured maxima", 1 run per arm) is noise-driven at max/min up to 1.84.
  - I propose: 3 repeated timing runs per arm class on the production host (WSL2 workstation, otherwise idle, D-014); budget on the median; report the maximum.
  - The container numbers above are a prior only.
- **D-018** (set-point box (1 − a_d)·Q_max, re-projected each tick) was not in these runs. It is an elementwise clip, and I estimate its cost as negligible [ANALYSIS].

**Status of I-042:** resolved for feasibility in closed loop. A5 ratified it with conditions (a) and (b), which are implemented and tested in v4 (e1). The cited file must be wolfe2 v2, not the archived v1 (I-A8-11). If cut 3 is adopted, A5 must ratify wolfe3.

## 8. What runs where [PROPOSED; v2 updated]

| Machine | Runs | Why |
|---|---|---|
| Container (4 vCPU, 15 GB, ~1.8 effective cores) | Development; unit tests; full AC validation; golden-hash generation; smoke matrix (every arm × every cell, 1 seed × 1 draw × 7 days ≈ 1 CPU-h [ANALYSIS]); re-budget checkpoint; aggregation and figures | Usage limits and session time make 72 h of wall time (the ≈ 125–151 CPU-h core at 1.8×) impractical. v2: the container is shared with A5, so all v2 timings are CPU time from one process |
| User's workstation, **under WSL2 (D-014)**; native Windows as the fallback (RTX 5080 not needed) | Validation re-run; golden-hash check; tuning TP-1/TP-2 (and TP-3 if urban-ii is admitted); core matrix; secondaries; urban-ii (conditional, outside the cap, ≤ 70 CPU-h) | Wall time ≈ (core + urban-ii) / (0.9 × P) h. For example, (151 + 53) / (0.9 × 8) ≈ 28 h at P = 8 [ANALYSIS]. The core count is still unknown (U5). Resumable runner (§2.1), so the matrix can run in sessions. |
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

- **I-A8-6 (v2, BLOCKER, measured).** Exact Wolfe on hull-interior estimates costs 5–215 ms per tick, and `case33bw` IMM costs about 31 CPU-h per one-year run. As frozen, the core matrix is infeasible. Fix options are in §7.5 and need A5/FR rulings.
- **I-A8-6/7 status (v3):** feasibility resolved by the fix (§7.6). B6 runs at 0.85–1.14 CPU-s/day, with 0 failures and agreement with the exact projection to ≤ 1.1·10⁻⁶. A5's ratification is pending.
- **I-A8-10 (v3).** The core re-costs to 135.9 CPU-h (central) or 167.1 (conservative). MV-rural is not re-timed (SLOT-A5-7 open).
- **I-A8-11 (v4, freeze).** The archived `pilot_code/a8p3_v2/wolfe2.py` is pre-ratification (no (a)/(b)); the implementation to cite is `a8p3/wpatch/wolfe2.py` v2 (SHA-256 47963a600a3c9cab1f600f6be83947307066979205bf58d5e2975189c29a102a). It matches I-052 (C2).
- **I-A8-12 (v4, budget statistic).** Bit-identical runs vary by 1.35–1.84× in CPU time on the shared host. A ladder driven by single-run maxima decides on noise. Use the median of 3 runs on the production host (§7.6 e6).
- **I-A8-13 (v4, budget).** On the ratified code the core is 150.3 / 170.8 CPU-h (median) and the ladder is exhausted in 3 of 4 cases. Exact cuts 1–4 (§7.6 e5) bring it to 116.8 / 123.6 without touching any arm's design. This bears on I-045 and I-050.
- **I-A8-7 (v2, measured).** A5's `wolfe.py` crashed (IndexError, empty active set) on 1 of 30 interior points. Its KKT unit test covers exterior points only.
- **I-A8-8 (v2, analysis).** Even with the B6 membership certificate, exact Wolfe on 613 vertices raises the `case33bw` cost classes (B2 +34 %, U2 ×4.8 vs the v1 proxy). The core then re-costs to about 151 CPU-h (MV-mix not re-timed), so the ruled 124.9 needs re-confirmation at the re-budget checkpoint.
- **I-A8-9 (v2).** The urban hull used here is my 217-vertex proxy. Urban-ii costs scale with A5's frozen |𝒱|, so they must be re-timed once it exists.

## Open questions
1. **FR:**
   - Is a merged MV-rural predicted-null cell (C5) acceptable?
   - Is the reduced set R, with the escalation rule, acceptable for predicted-null cells?
   - Is C1 kept (KR-1 ruling)?
2. **FR/A1:** does the order S1 (a_d = 0.20) before S2 (no-dither probe) stand?
3. **A6:** please supply:
   - the projection algorithm and its cost: is my Frobenius-FISTA proxy representative, or is a spectral-norm or vertex-pair projection needed? **[v2: answered — exact Wolfe is frozen (A1 v2 §A5); its cost is in §7.4–§7.5]**
   - the closed-form flop and state counts for `budget()`;
   - whether B10/N2 meta-training needs a neural network.
4. **User (OQ-4/U5, still open):**
   - workstation CPU model and physical core count;
   - whether the core matrix can run there unattended for about 1 day.
5. **User:** confirm BSD-3-Clause (or MIT) for the code release.

6. **A5/FR (v2):** adopt the membership certificate (option 1) and/or an interior fast path (option 2) for Π_𝓗, and fix `wolfe.py` (I-A8-6/7)?
7. **FR (v2):** if the re-timed core is about 151 CPU-h, is ladder step 3 (tuning 32 → 16) the accepted response, as R4 states?

## What I could not do
- **v4:** I did not time B9, B10 or N0–N3 (still not implemented), and I did not run the timing on the WSL2 workstation. MV-rural B0 and U2 every tick have 1 run each. Seed batching was measured for the plant solve only. D-018 boxes are not in the timing runs.
- Use A5's G2 output: the file did not exist. No Δ_K2, floor or ceiling enters this report.
- Time A6's actual arms (not yet specified). I timed IV-RLS, IMM, a sparse-GP cost proxy and true-X only.
- Run IEEE-123 or OpenDSS this wave (stretch case; Gate-1 numbers reused).
- Measure workstation throughput, or confirm that the Haswell pin reproduces the container hash on a different CPU.
- Validate the full MV-rural configuration set (15 of 97 checked; the rest is an extrapolation of 2.7 min).

- **v2:**
  - I did not time B9, B10 or N0–N3 (not implemented); N3 is bounded by a central and a conservative case.
  - I did not re-time MV-rural under Wolfe (𝒱 not frozen, SLOT-A5-7).
  - I did not time against A5's frozen urban 𝒱 (none exists) or its `case33bw` 613-vertex file (A5 output; not opened under the blindness instruction). I used my own set in the same layout.
  - One 7-day plain-Wolfe `case33bw` B6 run was stopped after 12 CPU-min; its rate comes from a 1-day run.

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
- **v2 evidence** (same folder):
  - `urban_timing.py` (timing-only closed loop, imports A5 `code/wolfe.py` unchanged, A7 `gscreen/gslib.py` and `fam12_urban_a.pkl`);
  - `urban7d.jsonl`, `b6.jsonl`;
  - `wolfe_bench.py`, `wolfe_interior.py` → `winterior.jsonl`, plus `wpatch/wolfe.py` (patched copy, evidence only);
  - `budget_urban.py` → `budget_urban.txt`;
  - `timing_urban_summary.txt`.
- **v2 rulings read:** `FR_phase3_interim_rulings.md` (R4, R5, R7), `FR_blind_rulings_I039_I040.md` (incl. the B-6 addendum), `DECISION_LOG.md` D-014–D-016, `A1_preregistration_v2.md` §A5–§A6, `A7_G_screen.md`.
- **v4 evidence** (same folder): `wpatch/wolfe2.py` (v2, A5 conditions), `wpatch/wolfe2_v1.py` (pre-ratification copy), `wpatch/wolfe3.py` (speed variant); `test_conditions.py` → `test_conditions.json`, `test_conditions_w3.json`; `test_wolfe2_v2.json`, `test_wolfe3.json`; `urban_timing.py` (now with the `mvrural` branch and `W2FILE`); `mvr7d.jsonl`, `c33_repeat.jsonl`, `mvr_repeat.jsonl`, `paired_v1v2.jsonl`, `w3.jsonl`, `w3b.jsonl`; `speedups.py` → `speedups.json`; `budget_final.py` → `budget_final.txt`, `budget_final_min.txt`; `budget_v4.py` → `budget_v4.txt`; `prof_b6.out` (profile). [FACT] D-017, D-018, `gate3/FR_ruling_clipping.md`, `ISSUE_TRACKER.md` I-044…I-052 (titles only), `A1_preregistration_v2.md` v2.2.
