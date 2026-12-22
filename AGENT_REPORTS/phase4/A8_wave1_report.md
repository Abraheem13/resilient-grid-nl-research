# A8 — Phase 4 wave 1: core package

| Field | Value |
|---|---|
| Agent | A8, Software Engineering and Reproducibility Scientist |
| Date | 2026-12-22 |
| Prompt | `AGENT_REPORTS/_prompts/2026-12-22_phase4_wave1.md` (A8); `docs/PHASE4_BRIEF.md` |
| Binding | `phase3/gate3/FR_gate3_decision.md` (D-019), `gate3/FR_ruling_clipping.md` (D-018), A1 v2.2, A6 §2–§7, A8 §2/§4/§6/§7 |
| Hard limits kept | No tuning run; no learning arm run; no cost/violation output from any arm in this wave; no git |
| Environment | `uv 0.11.32`; venv outside the repo (`UV_PROJECT_ENVIRONMENT=/tmp/claude-0/s/127954732872/scratchpad/a8p4/venv`); test runs at `nice 10`, 1 process (A5 shares the CPUs) |

**Status: COMPLETE for wave 1. All 7 steps pass their tests: 60 A8 tests plus the slow MV-rural suite (679 checks, max |dV| 1.5e-11 p.u.) pass.** Full suite including A6's tests: 130 passed (`pytest -m "not slow"`, 130 s); one A6 test failed once while A6 was editing its files and passed on re-run (A6's area). B0 and U2 run end to end on both feeders on the timing draw. No learning arm was run; nothing in this wave produced a cost, voltage, violation or box-change value for any arm on any tuning or evaluation draw (none can run before the freeze).

**How to run.** `export UV_PROJECT_ENVIRONMENT=<venv outside the repo>; uv sync --frozen; uv run --frozen pytest -m "not slow"` (fast suite); `-m slow` for the full MV-rural AC validation; `uv run --frozen python scripts/run_timing.py --out <dir> --arms ...` for the 7-day checkpoint (3 repeats, median and maximum, timing only).

## Step log (appended as each step passed)

### Step 1 — environment pin and lock file: PASS
- `pyproject.toml`: Python 3.13; exact pins = the versions behind every Phase 3 measurement (numpy 2.4.6, scipy 1.18.1, pandas 2.3.3, pandapower 3.5.6, simbench 1.6.3, networkx 3.7, numba 0.68.1, llvmlite 0.50.0, threadpoolctl 3.8.0, PyYAML 6.0.5, pyarrow 26.0.1; dev: pytest 9.2.0). `uv.lock`: 35 packages, hash-locked.
- `src/cvvbench/_env.py` is the first import of the package: forces 1 thread for OMP/OpenBLAS/MKL/numba and `OPENBLAS_CORETYPE=Haswell`; `check()` asserts via threadpoolctl; `env_record()` feeds `env.json`.
- `tests/test_env.py` (4 passed): pins effective; pins hold in a `spawn` worker; importing numpy before cvvbench is detected; every pyproject pin is the version in `uv.lock`.

### Step 2 — AC plant and exact sensitivities: PASS
- `plants/fixed_point_ac.py` (port of A7's `ACFP`; tol 1e-10, raise on non-convergence; runtime power-balance residual; batch solve for cut 5), `plants/nominal.py` (AC annual-mean X₀), `plants/validate.py` (pandapower NR and finite-difference references), `grid/feeders.py`, `grid/configs.py`, `grid/operating.py`, `data/simbench_io.py`, `data/frozen.py` (A5/A7 frozen inputs located by SHA-256 from `$CVVBENCH_DATA`, never committed). Feeder declarations: `configs/feeders/{case33bw,mvrural_x2}.yaml`; configuration index lists `configs/feeders/*_configs.yaml` generated from A7's pickles by `scripts/export_configs.py`.
- `tests/test_ac_solver.py`, actual output (`pytest -s -m "not slow"`, 10 passed, 36.7 s):
```
case33bw: 238 checks, max|dV| 5.83e-11 p.u., max|dth| 1.55e-11 rad, max resid 5.77e-12
mvrural_x2 subset: 64 checks, max|dV| 1.35e-12, max|dth| 4.82e-13, resid 9.34e-12
case33bw cfg 0: dV/dQ vs FD rel 1.79e-09        case33bw cfg 5: 5.71e-10      case33bw cfg 20: 3.71e-09
mvrural_x2 cfg 0: dV/dQ vs FD rel 1.99e-08      mvrural_x2 cfg 40: 2.19e-08
case33bw: X0 vs A7 rel 1.49e-13; |V| = 613; ||V[0] - X0||/||X0|| = 0.00e+00
mvrural_x2: X0 vs A7 rel 2.26e-14; |V| = 874; ||V[0] - X0||/||X0|| = 1.02e-14
```
- Coverage: all 34 `case33bw` configurations × 7 points (peak without PV, maximum reverse flow, annual mean, 2 seeded random snapshots, all DERs at ±0.44 S); MV-rural ×2 base + 7 (ii) + 8 seeded (iii) × 4 points. The full MV-rural suite (97 × 7) is `@pytest.mark.slow` (nightly/release, A8 §3).
- Frozen sets load with the D-017 sizes (613, 874) and vertex 0 = X₀ on both feeders (X₀ is prepended on `case33bw`; A5's MV file already has it first).

### Step 3 — `estimators/base.py` (interface only, for A6): PASS — **ready for A6**
- `src/cvvbench/estimators/base.py`: `Estimator` ABC (`step(obs, priv) -> X̂ᴸ`, `state_dict`/`load_state_dict`, `budget()`, `hyperparameter_space()`, `wants_truth(t)`, `constant_estimate`), `Obs` (label-free tick data, A6 §2.1 signals incl. y, φ, z), `Privileged` + `Access` flags (`LABEL_DELAYED` B7/B8, `ORACLE_REGIME` U1, `TRUTH` U2), `Hidden` sentinel that raises on any use, `Context` (X₀, R₀, frozen vertices, declared bank, S, v_ref, a_d, σ_n), `Budget` (S, U, O, d, flops; MB rule; D-019 item 5 trial rule noted), `privileged_view`, `check_output`. The seven contract rules are in the module docstring (one-tick delay, access, checkpointable state, rng only, budget, fresh finite output, constant-estimate flag).
- `src/cvvbench/estimators/reference_arms.py`: B0 and U2 exactly per A6 §4.1/§4.11 (U2 `refresh` = 1, or 15 in MV-mix), written by A8 so the runner can run end to end; A6 owns the directory and may replace them.
- `tests/test_estimator_contract.py`: 5 passed (sentinel raises on every use; access filtering; B0 constant/label-free; U2 refresh + state round trip; bad outputs rejected).

### Step 4 — control: wolfe2 v2, wolfe3, OFO with the D-018 box, droop: PASS
- `control/wolfe2.py` and `control/wolfe3.py` are **byte-identical** copies of the ratified/proposed files (SHA-256 `47963a60…c29a102a`, `7f498a10…cd224c6dc`; checked by test). `control/projection.py`: `Projector` (warm-started, run-time abst = 1e-6·‖X₀‖, (S, w) + counters in `state_dict` for checkpoints, hash check on construction). **wolfe3 is refused unless A5's ratification is logged** (`RATIFIED = {"wolfe2"}`; `allow_unratified` only for tests/timing), per D-019 C4.
- `control/ofo.py`: frozen step with ρ = ρ̄‖X₀‖², α = ᾱ/‖X₀‖²; D-018 box B(t) = (1 − a_d)Q_max(t); `enter_tick` re-projects q_c onto B(t) before the dither, returns the `box_change` flag; dither = a_d·Q_max(t)·u with u ~ U(−1, 1) from the CRN stream, so q_t never clips. `control/droop.py`: B1 per A6 §4.2 (curve, lag, full box, A6 range check, admissibility screen).
- Tests, actual output (`pytest -s`, 18 passed):
```
case33bw: |V|=613 exterior tight vs NNLS 6.0e-09 ||X0||, KKT 6.1e-16; counters {'calls': 8, 'nonconverged': 0, 'kkt_restarts': 0}
mvrural_x2: |V|=874 exterior tight vs NNLS 5.2e-09 ||X0||, KKT 7.4e-16; counters {'calls': 8, 'nonconverged': 0, 'kkt_restarts': 0}
```
  Plus: vertices return themselves; interior points within abst; run-time vs tight ≤ abst on exterior points; wolfe3 vs wolfe2 ≤ 2·10⁻⁶‖X₀‖ on 30 points; checkpoint/resume of the projector bit-identical; OFO hand-computed step and saturation; D-018 box never clips over 1,000 random draws and the flag is exact; droop breakpoints and hand-computed admissibility. The NNLS reference is independent of Wolfe (its own accuracy ≈ 5·10⁻⁹‖X₀‖ limits that comparison; the KKT certificate is the tight check).

### Step 5 — data: seed tree, streams, schedules (A7 C1/C2/C5): PASS
- `data/seeds.py`: the A1 §A8.2 tree verbatim (schedule (feeder, cell, draw, 0); load 1, PV 2, noise 3, dither 4 per seed; arm-internal 100 + arm), integer ids for feeders/cells/arms frozen in the module, the FR §3 item 6 audit branch as seed ids 10,000 + 0..4, tuning draws ≥ 1000, timing draw 2000. **Pre-freeze refusal is in the seed tree itself:** `root(draw)` raises `FreezeError` for every draw except 2000 while `prereg/SHA256SUMS` is absent; after the freeze ROOT comes from `prereg/thresholds.yaml` (`root_entropy`, A1 generates it).
- `data/exo.py`: 1-min linear interpolation of the 15-min SimBench profiles; load OU (SD 3 %, τ 15 min) per load element, PV OU (SD 10 %, τ 5 min) per PV unit with A5's clip, noise N(0, σ_n²), dither u ~ U(−1, 1), generated per simulated day from day-keyed streams. `seek(day)` replays innovations, so a resumed run needs no stored RNG state.
- `data/schedules.py`: 33-i (base), 33-ii (5 × 24 switch days, 06:00–24:00, first/repeat tags), 33-iii (**A7 C1 as given**: exactly λ_ev = 12, uniform onsets without replacement over 525,600 min, overlap redraw), MV-mix (**A7 C2 as given**: 7 × 24 = 168 switch days, faults only on the 197 non-switch days, 87 admissible configurations), counts scaled with the episode (**A7 C5**).
- `tests/test_data.py`, actual output (8 passed, 1.5 s):
```
load OU: SD 0.0300 (target 0.03), lag-1 corr 0.9354 (target 0.9355)
33-iii onset hours (draw 2000): [0, 0, 0, 1, 1, 3, 4, 9, 14, 16, 18, 22]
```
  Plus: non-timing draws (0, 4, 1000, audit) refused before the freeze; streams keyed by seed and cell; two arms of one triple get byte-identical arrays; day-3 resume via `seek` is byte-identical to continuous generation; interpolation hand case; 33-ii counts/times/tags; 33-iii 12 non-overlapping events in the admissible set; MV-mix no fault on a switch day, the 2 dropped configurations never drawn, 6-month variant gives 6 faults and 7 × 12 switch days.


### Step 6 — runner: checkpoint/resume, pre-freeze refusal, box_change logging: PASS
- `runner/run_one.py`: one loop for every arm (A6 §2.2 order, one-tick delay): D-018 `enter_tick` → plant solve (per-configuration warm start, power-balance guard ≤ 1e-8, `SOLVER_FAIL`) → `Obs` + access-filtered `Privileged` (B7/B8 label at latency L, U1 regime, U2 truth only when `wants_truth`) → estimator (`ESTIMATOR_FAIL` on bad output) → projection (`CERT_BREACH` on a failed weight assertion; cut 2 for constant estimates) → OFO; B1 droop and B_nc paths. Strict trajectory hash = SHA-256 chain per day over (q_c, q). D4 diagnostic every 15 ticks with its own projector.
- **Pre-freeze refusal (two layers):** the seed tree refuses every draw but 2000 without `prereg/SHA256SUMS`, and `run()` refuses before building anything. Before the freeze `manifest.json` holds timing, numerical-health counters (projection calls, non-convergences, KKT restarts), the trajectory hash, `code_tree_sha256`, `analysis_family`/`cell_role` — **no outcome field**; no trace file is written; an in-memory trace of a learning arm is refused. After the freeze: `box_change_minutes` in the manifest and per-day `trace_day_XXX.npz` (q_c, q, d, Q_max, true |V| at the DER buses, box_change flag per tick, configuration, D4) for A5's metrics.
- `runner/checkpoint.py`: every `ckpt_days` (30) days, atomic `ckpt_<tick>.npz` + SHA-256 sidecar holding q_c, warm starts, estimator `state_dict`, projector (S, w) and counters, D4 projector, hash chain, CPU accumulators; exogenous streams are replayed, no RNG state stored; checkpoints deleted when the run is OK. `runner/pool.py`: spawn-only `ProcessPoolExecutor`, run-level resume (manifest OK + run_id), O_EXCL lock files with stale reclaim. `runner/world.py`: per-process cache (cut 1). `runner/manifest.py`: freeze check (every file in SHA256SUMS must match), code-tree hash, run id.
- `tests/test_runner.py` (10 passed) and `tests/test_golden.py` (5 passed), actual output:
```
B0 case33bw 1 d: 0.476 CPU-s/day, setup 12.8 s, hash 6fb01f5925e244e9
U2 1 d: box-change minutes 0 of 1440 (flag logged per tick)
MV-mix 1 d: B0 0.432, U2/15 0.964 CPU-s/day; |V| 874
golden (tests/golden/timing_draw2000.json, 1-day episodes, draw 2000, seed 0):
 case33bw/33-ii/B0 6fb01f5925e244e9   case33bw/33-ii/U2 96440a904469fdc7   case33bw/33-iii/B0 626f78ebf434bc53
 mvrural_x2/MV-mix/B0 d586bc1efb4d38a0   mvrural_x2/MV-mix/U2 4294f15bf07fabe6
```
  Plus: draws 0 and 1001 refused; timing manifest has no outcome key and no trace file; learning-arm trace refused; U2 hash reproducible and seed-sensitive; **kill-and-resume bit-identical for B0 and U2** (3-day run interrupted after day 2, restarted from the checkpoint, same hash as uninterrupted, checkpoints removed); **label-leak guard**: poisoned labels/regimes/truth leave B0's hash unchanged, while U2 (TRUTH) changes, as a control; D-018 invariants on a full day (|q| ≤ Q_max, |q_c| ≤ 0.9 Q_max, q − q_c = d, |d| ≤ 0.1 Q_max); spawn pool equals in-process and skips finished runs; golden hashes reproduced in a fresh process. (The 0 box-change minutes is a January day of a no-learning arm; it is a check of the flag path, not a result.)

### Step 7 — the four adopted speed-ups (D-019 C4, item 9): PASS
- Cut 1: `runner/world.py` builds feeder, configurations, plants, X₀, R₀ and 𝒱 once per process (second access < 10 ms; test). Cut 2: B0 sets `constant_estimate`; the runner checks once that it equals vertex 0 and skips the projection — exact (same hash as B0 projected every tick; 0 vs 1,440 calls/day). Cut 3: wolfe3 selectable but refused until A5's ratification is logged; closed-loop U2 day agrees with wolfe2 to 4.6·10⁻¹⁵ Q_max. Cut 4: broadcast Jacobian is the default `ACPlant.sens`; equals A7's dense form to ≤ 1e-12 relative. Cut 5 (seed batching) is not budgeted; `ACPlant.solve_batch` exists but no runner path uses it (D-019: only if golden-hashed before the checkpoint).
- `tests/test_speedups.py` (4 passed), actual output:
```
cut 2: B0 with projection 0.134 s/day of projection CPU, skipped: 0 calls, same hash
cut 3: U2 1 d wolfe3 vs wolfe2: max |dq_c|/Q_max 4.6e-15; proj CPU 1.003 vs 1.356 s
cut 4: MV sens 0.94 ms (default) vs 2.20 ms (A7 dense)
```

## Deviations from the specification (each deliberate, listed so the reviewer can reverse it)
- **DV-1 (seed keys).** Exogenous, noise and dither streams carry a trailing `day` key after the frozen A1 §A8.2 prefix, so a day can be regenerated without the year (memory: MV-rural has ~100 loads × 525,600 ticks) and resume needs no RNG state. Which stream an arm sees is unchanged; CRN is tested.
- **DV-2 (MV vertex 0).** A5's MV file stores X₀/‖X₀‖ as vertex 0; after rescaling it differs from the run-time X₀ by 1.0·10⁻¹⁴ relative. The loader asserts ≤ 1e-12 and replaces vertex 0 by the run-time X₀ bit for bit, so B0's constant estimate is exactly a vertex (cut 2 exact). On `case33bw` X₀ is prepended (not appended) so that vertex 0 = X₀ on both feeders. The hull changes by ~1e-14 at one vertex; A5 to confirm.
- **DV-3 (PV clip).** PV units are clipped to [0, 1.1 × rating] on both feeders (= S on `case33bw`, A5's G2 rule there). A5's MV G2 code used no upper clip. See OI-3.
- **DV-4 (configuration lists).** The (ii)/(iii) configuration sets are A7's frozen index lists exported to YAML (`scripts/export_configs.py`), not re-enumerated from A7's rules; A7's enumeration code is not ported. They validate against pandapower and match A7's counts (34 / 97).
- **DV-5 (B0/U2 in the estimators directory).** `estimators/reference_arms.py` is A8 code in A6's directory, written so the runner runs end to end; A6's registry already imports it. A6 to adopt or replace.

## Open issues (for the orchestrator / owners; none settled silently in code)
- **OI-1 (A5/A1): post-restoration DER reconnect delay** on `case33bw` (an A5 K2 run condition, "reconnect delay at the event minute") is not specified anywhere I can implement from; not modelled yet. MV-rural: not modelled by declaration (A1 §A3.1).
- **OI-2 (A7/A1): events near the episode end.** A7 C1 does not say what happens when [t, t + max(W, D_r)] runs past the last minute; I redraw such onsets. Confirm or amend.
- **OI-3 (A1/A5): PV OU clipping rule** is not declared in A1 §A4.3 (DV-3). Needs one sentence.
- **OI-4 (A6/A1): 33-i J_mix mixture visits** (A6 §7 profile rescaling) and **tuning-episode schedules** ("30-d event-dense", draws ≥ 1000) are not specified precisely enough to implement; not built. Neither is needed before the freeze.
- **OI-5 (A1): is `box_change` an "outcome field"?** I treat it as one (withheld before the freeze, logged per tick after). If the checkpoint should report box-change minutes for no-learning arms, say so.
- **OI-6 (A1/A5, budget): the D4 diagnostic costs ≈ 0.12 CPU-s per simulated day per OFO arm** (true X plus an exterior-point projection every 15 ticks; measured 0.128 `case33bw` B0, 0.115 MV U2/15). It was not in the §7.6 budget. Over the core that is roughly +20–25 CPU-h. Options: D4 hourly (≈ ¼ of that), or δ_out only on U2 and B0. `RunSpec.d4_every` makes it a one-line choice; the default stays 15 min as A1 states. **Must be decided before the 7-day checkpoint.**
- **OI-7 (orchestrator): `.gitignore`** (not mine) should add `results/`, `*.npz` under results, `tests/golden/*.tmp`, and the external venv path is outside the repo. `prereg/` does not exist yet (A1); the runner treats its absence as "not frozen".
- **OI-8 (timing realism).** 1–2-day smoke timings here (January days) differ from the Phase 3 pilot windows (May); e.g. `case33bw` U2 projection 1.4 s/day here vs 0.76 there. The 7-day checkpoint (median of 3 on WSL2) is the binding measurement; nothing here changes the budget.

## What I could not do / did not do
- I did not run the 7-day timing checkpoint (it belongs on the WSL2 host after implementation of all arms; A5 is using the container CPUs). `scripts/run_timing.py` is ready.
- I did not verify the golden hashes on WSL2 (needs the user's machine).
- No CI workflow file and no `run_matrix.yaml` expansion (`matrix.py`) yet; the pool takes a list of `RunSpec`s. Next wave.
- I did not run any arm of A6's (their unit tests ran as part of the full suite only).

## Files (all new; A8-owned unless noted)
`pyproject.toml`, `uv.lock`; `src/cvvbench/{__init__,_env}.py`; `plants/{base,fixed_point_ac,nominal,validate}.py`; `grid/{feeders,configs,operating}.py`; `data/{simbench_io,frozen,seeds,exo,schedules}.py`; `control/{wolfe2,wolfe3,projection,ofo,droop}.py`; `runner/{world,run_one,checkpoint,pool,manifest}.py`; `estimators/{__init__,base,reference_arms}.py` (in A6's directory, by instruction); `configs/feeders/{case33bw,mvrural_x2}.yaml`, `*_configs.yaml`; `scripts/{export_configs,make_golden,run_timing}.py`; `tests/{conftest,test_env,test_ac_solver,test_estimator_contract,test_projection,test_ofo_droop,test_data,test_runner,test_speedups,test_golden}.py`, `tests/golden/timing_draw2000.json`.

## Sources consulted
`docs/PHASE4_BRIEF.md`; `AGENT_REPORTS/_prompts/2026-12-22_phase4_wave1.md`; `phase3/gate3/FR_gate3_decision.md`, `FR_ruling_clipping.md`, `A7_review.md` (C1, C2, C5 text); `A1_preregistration_v2.md` v2.2 (§A3.1, §A4.3, §A5, §A6.1, §A8.2); `A6_method_specification.md` §2, §4.1–4.3, §4.11; my `A8_software_architecture_and_runplan.md` §2–§7; A7's `a7p3/g1lib.py` (ported), A5's `code/sim2.py` (exogenous rule), A5/A7 frozen files by SHA-256. No external literature.
