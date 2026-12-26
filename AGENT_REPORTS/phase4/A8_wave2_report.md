# A8 — Phase 4 wave 2: integration (I-054…I-058, IR-1…IR-3, D-020, D-021)

| Field | Value |
|---|---|
| Author | A8 (software engineering and reproducibility) |
| Written | 2026-12-22 / 23 (system clock UTC) |
| Prompts | `_prompts/2026-12-22_phase4_wave2.md` (A8 section); coordinator messages: D-020 items 1–5, 7, 9, 11; D-021 (wolfe3); D-022 (tuning schedules, §9); I-064 (all-bus violation, §9) |
| Read | ISSUE_TRACKER I-053…I-058; `phase4/A6_wave1_report.md` §4; `gate3/A7_addendum_year_length.md`; `phase4/FR_spec_rulings_D020.md`; A5 §14.9(c); A1 v2.3 §A6.2, §A6.3, §A7, §A8; `phase4/A6_tuning_schedules.md`, `phase4/FR_ruling_tuning_schedules.md` (D-022); `protocol/metrics.py`; A5 code `certC2.py`, `certC3.py`, `mvr_cert2.py`, `sim2.py`, `run_g2b.py`; A7 `fam12.py`, `fam3.py` |
| Blinding | No learning arm was built on feeder data or run. Closed loops ran only for B_nc, B0, B1, U2 and a synthetic stub, on the timing draw 2000. No cost, voltage, violation or box-change count was printed or read. |
| Git | None. Nothing SimBench-derived was written into the repository. |

## 1. Summary

All seven wave-2 items are built and tested. D-020 items 1–5, 7, 9 and 11, D-021, D-022 (REC recording, TP-1/TP-2, S-T, J_mix visits, Sobol and OE keys) and I-064 are implemented. Each ruling has one named switch whose default is the ruling. The final fast suite gives **279 passed, 0 failed** (§4).

**One wave-1 bug of mine, found and fixed (W2-1, flag for A5/orchestrator).**
- In wave 1 `configs/feeders/case33bw.yaml` stated `scale: 0.1` for `VC612.npy`.
- The file actually stores X/‖X₀‖ (A5 `certC2.verts`), so the scale must be ‖X₀‖ = 0.106362.
- The 612 non-X₀ vertices of the `case33bw` hull were therefore 6 % too small, which means the run-time hull was not the certified hull.
- The scale is now `x0_norm`, and a test pins it against an exact AC point: vertex 14 equals X(base, nominal load, PV 0, q 0) to < 1e-8.
- Golden hashes are regenerated.
- What it touched: only timing and hashes, since no outcome exists. Wave-1 U2 `case33bw` timing was measured on the shrunken hull, and the checkpoint re-times it. MV-rural was correct.

## 2. Items

| # | Item | Done | Where |
|---|---|---|---|
| 1 | 366-day year everywhere; golden regenerated (I-053, I-058) | `YEAR_DAYS = 366`, `MIN_YEAR = 527,040`; counts scale by days/366; MV-mix has 198 non-switch days. Golden set: 5 → 10 cases (adds a switch day, the 33-iii reconnect day for B1 and B_nc, 33-i, MV day 1) | `data/schedules.py`, `runner/run_one.py`, `scripts/make_golden.py`, `tests/golden/timing_draw2000.json` |
| 2 | Clear the daily trace buffers (I-056) + memory test | One-day buffer, cleared after each `trace_day_XXX.npz`. Test: buffers are empty after every day, and peak traced memory is 5.3 MB for both 1 and 3 days | `run_one.py`, `test_wave2.py::test_day_buffers_cleared_after_each_day` |
| 3 | `common.Library` for both feeders, passed as `ctx.bank` (IR-3) | `grid/library.py` fills A6's container: θ_j = [X_j, R_j] (m × 2m), cfg id, features (mean p/S, mean v−1), true (load, PV) multipliers, base_cfg 0. **110 / 97** entries, asserted. `case33bw` vs A7 G1 pickles: 110 entries, max rel. error **1.50e-11**; MV: 97 entries, 5.6e-13. Built once per worker (MV 1.6 CPU-s). Given only to arms with a library or an offline phase. U1 gets the per-tick true multipliers by the same function | `grid/library.py`, `configs/feeders/*_library.yaml` (time indices only), `runner/world.library` |
| 4 | IR-1 (B3 excitation), IR-2 (offline init), I-055 refusal | B3: ξ at the dither's position (D-020 item 9). Offline arms: recording → offline state → validated load (D-020 items 7, 11). Details in §3 | `run_one.py`, `runner/offline.py` |
| 5 | `scripts/build_inputs.py` (I-054) | Rebuilds both A5 vertex sets with A5's recipes on the package plant, checks the SHA-256 and reports the Hausdorff distance: **9.8e-10 ×‖X₀‖** (`case33bw`) and **1.2e-11** (MV), tolerance 1e-8. `--install` copies transferred files after a SHA check. The runner still accepts only the frozen bytes | `data/rebuild.py`, `scripts/build_inputs.py` |
| 6 | `runner/matrix.py` + run-matrix generator (A1 §A6.2) | Core = **2,210 runs** (33-ii 900, 33-iii 650, 33-i 300, MV-mix 300, safety pair 60); with secondaries T, 2, 3: 2,740, plus 2,316 tuning runs (§9). Ladder switches: seeds 10/8/5, MV 12/6 months (`episode_days` scales the counts), secondaries 2 and 3, escalation. hp and offline-state paths are resolved at run time. A D-021 decision file covering every arm is required. Unprojected mode `projection="none"` is limited to `cell_role="safety_pair"` | `runner/matrix.py`, `scripts/make_run_matrix.py` |
| 7 | CI + `docs/WSL2_SETUP.md` | `.github/workflows/tests.yml` has two jobs. The hosted job has no frozen inputs: tests that need them are reported as skipped, with the reason (opt-in hook). The self-hosted `wsl2` job runs the full suite + build check. The doc has copy-paste blocks; the WSL, transfer and runner steps are marked untested | `.github/workflows/tests.yml`, `tests/conftest.py`, `docs/WSL2_SETUP.md` |

`prereg/` is A1's, so I did not write `prereg/run_matrix.yaml`. A draft (projection `PENDING_CHECKPOINT`) is at `/tmp/claude-0/s/127954732872/scratchpad/a8p4/run_matrix_draft.yaml`. The command for the real file is in WSL2_SETUP §8.

## 3. D-020 / D-021 switches (one per ruling; default = ruling)

| Ruling | Switch (default) | Behaviour | Test |
|---|---|---|---|
| D-020-1 D4 cadence | `RunSpec.d4_every = 60`, `d4_window_every = 15` | D4 at minute 0 of every hour, plus onset, onset+15, … < onset + W in each W-window, in every arm. D4 keeps its own wolfe2 projector | `test_d4_hourly_plus_window_cadence` (exact tick set) |
| D-020-2 reconnect | `reconnect_rule = "g2"`, `reconnect_minutes = 5`; `RECONNECT_FEEDERS = {case33bw}` | Port of A5 `sim2.py` l. 72–82, with island = `run_g2b.py` l. 9. At the event minute, q_c (OFO) or the droop state of DERs cut off by the fault is reset to 0. For 5 min those DERs have p = q = d = 0. Q_max comes from PV availability, as in A5. Applies to every arm. MV: not modelled | `test_restored_ders_match_a5_g2_island_rule` (28/28 vs A5's tree), `test_reconnect_rule_every_arm[B0, B1]`, `test_reconnect_not_modelled_on_mv` |
| D-020-3 year end | `CellSpec.event_end_rule = "redraw"` (`"truncate"` kept) | Onsets whose span passes the episode end are redrawn; an unknown value raises | `test_event_end_rule_switch` |
| D-020-4 PV clip | `pv_clip_upper = 1.1` (None = no upper clip) | [0, 1.1 × rating] on both feeders | `test_pv_clip_switch[case33bw, MV]` |
| D-020-5 box change | `BOX_CHANGE_WITHHELD_BEFORE_FREEZE = True` | Before the freeze it is not counted at all, so the checkpoint stores 0. After the freeze it goes to the manifest. My wave-1 test print is now an assertion on the flag path | `test_box_change_not_counted_before_freeze`; `test_runner.py` |
| D-020-7 recording | `runner/offline.record_nominal_day`, `make_offline_state(…, timing_only)` | B0 day, base topology. Evaluation draws are refused. Before the freeze an offline state can be made only from a timing-draw recording, and only on explicit request | `test_record_nominal_day_b0_timing_draw`, `test_make_offline_state_refused_before_freeze` |
| D-020-9 B3 | `excitation_cap = "uniform_scale"` | Box (1 − a_d) Q_max. q = q_c + ξ, with ξ from the arm's previous step; no dither; ξ is not fed into q_c. If any \|ξ_i\| > a_d Q_max,i, ξ is scaled uniformly, and `xi_scaled_ticks` goes to the manifest after the freeze. a_x > a_d is refused | `test_excitation_at_dither_position` (synthetic stub, not A6's B3) |
| D-020-11 refusal | `RunSpec.offline_state` + `offline.check_offline_state` | B4, B9, B10, N0–N3 are refused before anything is built unless the state's SHA, recording SHA, hp hash, arm, feeder and draw class all match. A timing recording is accepted on draw 2000 only. The manifest records both hashes | `test_offline_arm_refused_without_state[7 arms]`, `test_offline_state_mismatches_refused[7 arms]`, `test_offline_state_accepted_and_recorded_in_manifest` (B4, days = 0, no tick) |
| D-021 wolfe3 | `projection.DEFAULT_METHOD = "wolfe3"`; `WOLFE3_RATIFIED_SETS` = the two frozen file SHAs; `scripts/run_timing.decide` | wolfe3 runs only on the frozen sets (any other set raises). Cap hits are counted in every run (`cap_hits` = first warm pass at its cap, via a transparent wrapper, so the frozen files are byte-identical; `nonconverged` = A5's count). **run_timing.py reverts automatically:** any hit in any arm re-times every arm with wolfe2 and writes `projection_decision.json`; `matrix.generate` requires that file | `test_wolfe3_only_on_ratified_vertex_sets`, `test_cap_hit_counter_sees_capped_first_pass`, `test_timing_revert_rule_is_automatic`, `test_default_projection_is_wolfe3_on_frozen_sets`, `test_matrix_needs_full_checkpoint_decision` |

## 4. Tests (actual output, container, nice 10, 1 process)

```
$ uv run --frozen pytest -m "not slow" -q -s      # excerpt
case33bw: 238 checks, max|dV| 5.83e-11 p.u. ...   mvrural_x2 subset: 64 checks, max|dV| 1.35e-12
case33bw: X0 vs A7 rel 1.49e-13; |V| = 613; ||V[0] - X0||/||X0|| = 0.00e+00
mvrural_x2: X0 vs A7 rel 2.26e-14; |V| = 874; ||V[0] - X0||/||X0|| = 0.00e+00
case33bw: |V|=613 exterior tight vs NNLS 6.0e-09 ||X0||, KKT 6.9e-16; counters {... 'cap_hits': 0}
B0 case33bw 1 d: 0.199 CPU-s/day ... MV-mix 1 d: B0 0.272, U2/15 0.672 CPU-s/day; |V| 874
cut 4: MV sens 0.65 ms (default) vs 1.71 ms (A7 dense)
library vs A7 G1: 110 entries, max rel err 1.50e-11
I-056: peak traced memory 1 d 5.3 MB, 3 d 5.3 MB
I-054 rebuild case33bw: Hausdorff 9.81e-10 x ||X0|| (tol 1e-08)
207 passed, 1 deselected in 105.85s   (mid-wave run; final: 279 passed, below)
```

That run came before one fix: cut-3's comparison had become wolfe3 vs wolfe3 once wolfe3 was the default, so the test was vacuous. Re-run after the fix:
`cut 3: U2 1 d wolfe3 vs wolfe2: max |dq_c|/Q_max 7.9e-15; proj CPU 1.531 vs 2.075 s` — 1 passed.

`scripts/build_inputs.py --out …`:
```
case33bw   VC612.npy        |V|  612  Hausdorff 9.81e-10 x ||X0||  OK (frozen bytes present; rebuild within tolerance)
mvrural_x2 VMV_mvr_x2.npy   |V|  874  Hausdorff 1.25e-11 x ||X0||  OK (frozen bytes present; rebuild within tolerance)
```

**Golden hashes (366 d, D-020, D-021, scale fix):**

| Case | Hash | Note |
|---|---|---|
| 33-ii/B0 | 6fb01f5925e244e9 | unchanged from wave 1 |
| 33-ii/U2 | 9a016ef5ab6dafc6 | was 96440a90; changed by wolfe3 and the scale fix |
| 33-iii/B0 | c75680fda03fb682 | new schedule, reconnect |
| MV-mix/B0 | d586bc1efb4d38a0 | unchanged |
| MV-mix/U2 | f65fd579b9fcc21f | wolfe3 |
| 33-ii/B0/day3 | 4c8dee29368492ce | new case |
| 33-iii/B1 | 2a5a21b7ae0f8a66 | new case |
| 33-iii/B_nc | 7ddc4b63ceaf961b | new case |
| 33-i/U2 | 748340deeba177b4 | new case |
| MV-mix/B0/day1 | 9ac89dc340050a1a | new case |

On non-event day 0, B0 is unchanged: D4 and the year length do not touch the trajectory. `first_day` cases start from q_c = 0 on that day, so they are test trajectories, not slices of a year run.

**Final fast suite, after D-022 and I-064:**
```
cut 3: U2 1 d wolfe3 vs wolfe2: max |dq_c|/Q_max 7.9e-15; proj CPU 1.760 vs 2.321 s
library vs A7 G1: 110 entries, max rel err 1.50e-11
I-056: peak traced memory 1 d 27.5 MB, 3 d 27.5 MB
I-054 rebuild case33bw: Hausdorff 9.81e-10 x ||X0|| (tol 1e-08)
279 passed, 1 deselected in 144.60s
```
- The I-056 peak rose from 5.3 to 27.5 MB because of the one-off regime and centroid build (33-i). It is still flat in run length, which is what the test checks.
- After that run I made one more edit (the runner calls A6's `B3.scale_to_box`) and re-ran the B3 and offline tests: 18 passed.
- New golden case `case33bw/33-i/B0/day6` (first mixture-visit day): `1f72e1be6d2b7eee`.

The hosted-CI simulation (`CVVBENCH_NO_FALLBACK=1 CVVBENCH_ALLOW_MISSING_FROZEN=1`) result is in §8.

## 5. Deviations

- **DV-6 (fix of my DV-less wave-1 error):** VC612 scale is `x0_norm`, not 0.1 (W2-1, §1).
- **DV-7:** the offline recording uses `topology_override="base"`, because A6 §3.5 asks for base-topology data and MV has no base-only cell. Its F_IV uses Γ₀ = I, because a recording shared by all arms cannot depend on an arm's `hp['gamma0']`.
- **DV-8:** the D4 projector stays wolfe2 v2 (diagnostic; hourly, so its cost is negligible). Arm projections use wolfe3.
- **DV-9:** the cap-hit rule triggers on first-pass cap hits **or** A5's `nonconverged`. This is stricter than A5's table, which counted `nfail`. The only cost of a false trigger is the budgeted wolfe2.
- **DV-10:** `xi_scaled_ticks` (B3) and `box_change_minutes` go to the manifest only after the freeze.
- **DV-11:** `RunSpec` gained `episode_days`, `topology_override`, `offline_state` and `projection="none"`, and `run()` gained `first_day`. `run_id` changes because the spec has new fields.

## 6. Open issues (to the issue list; nothing settled silently)

| ID | To | Issue |
|---|---|---|
| W2-1 | A5, orchestrator | VC612 scale bug (fixed). A5 please confirm that their certificate scripts used ×‖X₀‖ (`sim2.py` does). Should wave-1 `case33bw` U2 timings be annotated as measured on a 6 %-shrunk hull? |
| RL-1 | A6, A1 | MV library "97 entries" is read as one entry per configuration at the annual mean. The `case33bw` rule (10 snapshots + X₀ + 3 operating points per configuration) would give 299 on MV. Please confirm. |
| RL-2 | FR, A6 | "Hold-outs excluded" is read as: no G2-HO configuration hold-out (G2-HO is not a cell) and no A5 envelope hold-out samples. `exclude: []` in `*_library.yaml` is the switch. If the 7-of-28 hold-out was meant, its seed lives in `prereg/thresholds.yaml`, which does not exist yet. |
| RL-3 | A6 | U1 multipliers are defined as (Σ load / annual peak of aggregate profile load, Σ PV / annual peak of aggregate PV), taken at the tick including OU and reconnect. The library uses the same function at the entry's snapshot. |
| RL-4 | — | Closed by D-022: 36 REC days (§9). `record_nominal_day` remains for tests only. |
| RL-5 | A6 | IR-2 says `hp['gamma0']` comes "from the same day". The shared recording uses Γ₀ = I (DV-7), so A6 must derive gamma0 inside `offline_init` if it is wanted. |
| RL-6 | FR, A5 | Reconnect, ported verbatim: q_c of a disconnected DER keeps evolving in the OFO recursion during the 5 min, and Q_max is taken from PV availability. FR's text does not say otherwise. |
| RL-7 | A5 | Cap-hit definition (DV-9). |
| RL-8 | orchestrator | The hosted CI job cannot run runner tests without the frozen bytes. The self-hosted `wsl2` job is the real gate. |

## 7. Not done / could not do

- **No learning-arm timing and no `offline_init` timing** (ask first). FR flags `offline_init` as the main budget risk, and it is still unmeasured. `run_timing.py` supports it (`--include-learning`, recording + timing-only state per arm).
- No B3 closed loop: the hook is tested on a synthetic stub. A6's B3 a_x calibration rule is pending (D-020 item 7).
- WSL2, file transfer and the self-hosted runner were not tested (no access).
- The recording and the TP episodes were not run on draws 1000–1003: they are refused before the freeze, by design.

## 8. Hosted-CI simulation

```
$ CVVBENCH_NO_FALLBACK=1 CVVBENCH_ALLOW_MISSING_FROZEN=1 uv run --frozen pytest -m "not slow" -q
SKIPPED [1] tests/test_wave2.py:408: frozen input absent (VC612.npy not found in [] (set CVVBENCH_DATA))
155 passed, 52 skipped, 1 deselected in 205.24s
```
Without the frozen bytes, 52 tests are skipped, each with its reason; a SHA mismatch would still fail. Hosted CI is therefore a partial gate (RL-8).

## 9. D-022 (tuning schedules) and I-064 (all-bus violation)

| Item | Implementation | Test (`tests/test_d022.py`, `test_wave2.py`) |
|---|---|---|
| REC recording cell | `seeds.CELL_ID["REC"] = 21`. `schedules.cell_spec("REC", feeder)` gives base topology all year, and the runner refuses REC without `topology_override="base"`. `offline.record(feeder, draw)`: B0, seed 0, 36 days at 10r + U{0..9} from `schedule_rng(feeder, "REC", draw)`, with streams keyed by REC. Draw 1000 = production (tuning class, refused before the freeze); draw 2000 = timing only. `load_recording` returns 36 `Recorded` with each day's S_φz, S_zz and the pooled Γ̂₀ (A6 `pooled_gamma0`). `make_offline_state` passes Γ̂₀ as `hp["gamma0"]` and uses the OE seed | REC refused before the freeze; REC and TP-1 stream keys differ; 36-day rule; 2-day timing recording (shapes); pooled Γ̂₀ = (ΣS_φz)(ΣS_zz)⁺ on synthetic days |
| TP-1 / TP-2 episodes | `CELLS["TP-1"/"TP-2"]`, draws 1000–1002, 30 days. Placement s_k = 112k + U{0..111} (the first integer of the stream). Fixed counts: 15 / 14 switch days (3 / 2 per configuration). 28 events (every admissible (iii) configuration exactly once) / 32 (the first 32 of a permutation of 87), on non-switch days, with overlap and end redraw. Profiles at day s + d; OU, noise and dither keyed by the episode day | Counts, placement windows, disjoint switch and event days, each configuration once, spacing ≥ 2 h (seed root monkeypatched: schedule shape only, no arm); TP runs refused before the freeze |
| S-T episode | `cell_spec(TP-n, draw=1003)`: 90 days, events at 12 per year (3), switching scaled, uniform configurations, start day U{0..276} (RL-10) | 90 d, 3 events |
| 33-i mixture visits | `schedules._mixture_visits`, A6 §2 with the 100-redraw stop. Visits and the no-visit log are in `Schedule.visits` / `.log`. Entries `kind="mix_visit"` carry `mask_end` = t₀ + 360 for A5's masks; they are excluded from D4 windows and reconnect. `_day_exo` rescales the load and PV shapes over the visit, before OU and the clip. Centroids: `grid/regimes.py` rebuilds A7's k-means by Lloyd iterations from A7's 8 representatives (sklearn is not a dependency) | 52 blocks; ranges; same for every seed; exact rescaling (visit-mean load = target); vs A7: **label agreement 0.9958, max centroid difference 3.7e-3** (RL-11) |
| Sobol and OE keys | `seeds.sobol_seed` / `sobol_points` (spawn key (F, TP-n, 0, 300 + arm), scrambled Sobol `random_base2`). `seeds.oe_rng` (F, TP-n, 1000, 0, 200 + arm); 2000 = timing. Mapping to hp values is A6's | Deterministic, arm- and feeder-specific, shapes 64×8 / 32×4 |
| Matrix | `matrix.tuning(feeder)`: **2,316 tuning runs** (TP-1: 3 × (9×32 + 4×64) = 1,632; TP-2: 3 × (5×32 + 64) = 672; references B_nc and U1, 12). Secondary **S-T**: 13×4 + 6×4 = 76 runs + 4 references, placed before S2. `to_runspec` resolves `hp_key` (trial i / top j) and the offline state per trial. Draft with T, 2, 3: 2,740 runs + 2,316 tuning | counts; hp and offline-state resolution |
| A6 interface (A6-T4) | Runner: after loading an offline state it sets `offline_sig` and calls `est.require_offline(sig)` before tick 0. A state file without `offline_sig` is refused by A6's guard. The run keeps its own arm-internal RNG (RL-12). B3: the runner calls `B3.scale_to_box` at the application tick | runner refusal without a signature; 7 offline arms refused without a state |
| **I-064** | Two scalars per tick, **after the freeze only**: `vm_flag` (any bus outside 0.95–1.05) and `v_int` = Σ_bus max(0, \|V\| − 1\| − 0.05) over all buses (`full_V`), with the band from `protocol.metrics.BAND`. Trace keys are `vm_flag` and `v_int`, the argument names of `metrics.run_metrics`. I could not find the agreement id `a6b3abe9bbcca8584` in the repository or in git, so A5 please confirm (RL-13). No all-bus voltages are stored (`_debug_vbus` is a test hook) | pre-freeze trace empty; post-freeze (monkeypatched, B_nc, draw 2000) equal to `metrics.tick_violation` on all 33 buses, asserted, not printed |

**Further readings (to the issue list):**

| ID | To | Issue |
|---|---|---|
| RL-9 | A6 | Recorded κ uses a fresh F_IV per day started at the pooled Γ̂₀ (two passes). A6 §1.6 does not say which Γ applies inside a recorded day. |
| RL-10 | A6, FR | S-T placement for a 90-day episode is unspecified (the s_k rule is for 30 days). I used start day = U{0..276} as the first integer of the stream, switching scaled from 24 days per configuration per year (6 days), and uniform (iii) configurations. |
| RL-11 | A6, FR | Centroids rebuilt by Lloyd iterations agree with A7's sklearn labels on 99.58 % of hours, with a maximum centroid difference of 0.0037 in multiplier units: sklearn stops at tol = 1e-4, before a Lloyd fixed point. Declare "A8 rebuild" as the frozen definition, or commit the 16 centroid numbers (SimBench-derived statistics; ODbL question for the orchestrator). |
| RL-12 | A6 | An offline state's `_rng*` keys are not loaded into a run, so each (cell, draw, seed) keeps its own arm stream (CRN). |
| RL-13 | A5 | Trace key names `vm_flag` and `v_int` (see I-064 above). |
| RL-14 | A6 | TP event configurations: the permutation is drawn **after** all onsets and assigned in time order. A6 §1.3 gives the stream order (s, switching, events) but not the position of the permutation draw. |

## 11. Follow-ups after the wave-2 commit: I-070 (equal start) and D-023 (A8 items)

Prompts: `_prompts/2026-12-23_A8_equal_start.md`, `_prompts/2026-12-23_D023_apply.md` (A8 section); ruling `phase4/FR_ruling_outcome_rules.md` (D-023). `src/cvvbench/protocol/` was not touched.

### 11.1 I-070: every F_IV arm starts at the pooled Γ̂₀

| Item | Implementation |
|---|---|
| 1. Same Γ̂₀ for every `uses_fiv` arm | `offline.write_gamma0(rec)` writes `<rec>_gamma0.{npz,json}` once per recording. `record()` and `record_nominal_day()` call it. The runner reads the file and passes `hp["gamma0"]` to every arm with `uses_fiv`: B4–B10 and N0–N3. Offline arms take the same bytes: `make_offline_state` and `write_gamma0` share pass 1 (`offline._pass1`). `matrix.to_runspec` gives every F_IV row of a feeder one path, `<offline_dir>/<feeder>/rec_gamma0`, in tuning, S-T and evaluation alike. `run_timing.py` does the same on draw 2000. |
| 2. Fail closed | `offline.check_gamma0` runs before anything is built. It refuses: no file; a feeder mismatch; Γ̂₀ bytes that do not match their hash; a recording that is missing or has changed (SHA-256); a timing recording on any draw other than 2000; a non-timing recording on draw 2000; on tuning and evaluation draws, anything but the REC recording (cell "REC", draw 1000); an offline state from another recording; `hp["gamma0"]` set by hand; a Γ̂₀ file given to an arm without F_IV. |
| 3. Manifest and check | Every manifest has `gamma0_sha256` and `gamma0_recording_sha256` (None for arms without F_IV). `matrix.check_equal_start(manifests)` asserts, per (feeder, cell, draw), that every F_IV arm has a hash, that all hashes are the same, and that arms without F_IV have none. |
| 4. Tests | `tests/test_equal_start.py`, 19 tests: refusal for B5–B8; the mismatch list above; through a spy subclass, B5–B8 receive the file's bytes and their F_IV starts at Γ̂₀ (not I); the offline-arm Γ̂₀ hash equals the file's; the summary check passes and catches a differing or missing hash; B_nc, B0, B1, U2, B2, B3 and U1 run unchanged; the matrix gives one path per feeder. Golden hashes for B0, B1, B_nc and U2 are unchanged (`test_golden` passes). |

**Conflict with the prompt, flagged:** the prompt and A6 RL-5 list **U1** among the arms that start at Γ = I. In A6's code U1 has `uses_fiv = False` and no F_IV: it is the oracle-regime bank and never runs a regression. So there is nothing to initialise. I followed the code. U1 is not refused, and passing it a Γ̂₀ is an error. If FR or A6 want U1 to have an F_IV, that is an A6 change (RL-17).

**RL-1 (were the MV timings in `budget_v4` made with the 97-entry bank?) Yes for MV; no for `case33bw`.**
- The script that actually ran is `scratchpad/a8p3/urban_timing.py`. A copy is now at `AGENT_REPORTS/phase4/pilot_code/a8w2/urban_timing_asrun.py`.
  - Line 61: MV V = the 874-row VMV.
  - Line 102: `'B6': lambda: IMM(V[1::9])`. `V[1::9]` of 874 rows has **97** entries, one per configuration. They are hull vertices, not the library's 'mean' entries, but the cost depends only on N_b.
- `case33bw`: V has 613 rows, so `V[1::9]` has **68** entries, not 110.
- The committed `phase3/pilot_code/a8p3_v2/urban_timing.py` is an older version, with no MV branch (line 89). It is not the script that ran.
- The records (`mvr7d.jsonl`) carry `n_vert` = 874 but no bank size.
- `budget_v4.classes` costs B5, B7, B8 and U1 as B0 plus projection, i.e. with no bank-scoring cost at all. Only B6 was timed with a bank.
- The measured estimator part of B6 is 0.06–0.15 CPU-s/day, so the `case33bw` shortfall (×110/68 on that part) is about 0.04–0.09 s/day per bank arm. The checkpoint re-times it.

### 11.2 D-023, A8 items

| Item | Implementation | Test (`tests/test_d023.py`, 13 tests) |
|---|---|---|
| P-14 energised buses | `ACPlant` now holds `bus_ids` and `ebus`: the in-service pandapower buses connected to the slack, mapped to the internal index. It also holds `n_energised` and `vm_energised`. The runner's `vm_flag`/`v_int` use `vm_energised`. **Defect fixed:** before this, `v_int` summed over pandapower's internal ppc, which on MV-rural holds auxiliary buses for open line switches (101 / 100 / 95 internal vs 97 real buses), so the count depended on the configuration. No outcome existed yet (the fields are withheld before the freeze). Manifest field `energised_buses` = {min, max, declared, de_energising_configs}. `configs.de_energising(feeder)` lists declared configurations that leave a bus unsupplied: **none on either feeder** (34 / 97 configurations; 33 / 97 buses always energised). | Every configuration energised; aux buses excluded; the detector finds a probe island; manifest count; **energised voltages vs pandapower `res_bus` (Newton-Raphson), < 1e-8 on 5 configurations** |
| RL-6 applied q | The runner passes `Obs.q_c = Hidden("q_c")`: any use raises `HiddenFieldError`. Estimators see `q` = applied q (0 while disconnected), and φ uses it. q_c keeps evolving in the OFO recursion during the disconnection, as in the ruled text. Docstring updated in `estimators/base.py` (my file). No A6 arm reads `obs.q_c` (grep). | B0 spy through a reconnect event: `obs.q` equals the trace's applied q at every tick, is 0 on the cut-off DERs for 5 min, q_c is non-zero during the window, φ = Δ(applied q), and `obs.q_c` raises |
| RL-11 centroid hash | `configs/feeders/case33bw_regimes.yaml` holds `centroid_sha256` = `dab5f007…b082` and `labels_sha256` = `273e26ee…fa1c`, plus the disclosure. The values are not committed. `regimes.check_frozen()` runs whenever the 33-i visits are generated, so a run fails closed on a different rebuild. `build_inputs.py` regenerates the centroids and checks the hash. | Hash stable; declared hash matches; a wrong hash raises. `build_inputs`: `33-i regime centroids SHA-256 dab5f0076e4a... OK (matches the declared hash)`, exit 0 |
| Escalation | `matrix.escalation("MV-mix")` first lists TP-2 tuning rows (`escalation_tuning`, draws 1000–1002, frozen trial counts) for `MV_UNTUNED` = B3, B7, B8, B9, B10, N0, N1, N2, then the evaluation rows. `ESCALATION_CEILING_CPU_H = 70`, `ESCALATION_ORDER`. `escalation_plan(triggered, cost)` applies the fixed order within the ceiling, outside the cap. `cost_cpu_h` and `escalation_costs` use `PRIOR_COST`: container priors from `budget_v4` (median, all reductions) and A6 §3.1 `offline_init`. | Order and ceiling; MV tuning first, and the right arm set |

**Escalation cost per cell (container priors, 10 seeds; the checkpoint replaces them):**

| Cell | Runs | of which TP-2 tuning | CPU-h | of which tuning |
|---|---|---|---|---|
| 33-iii | 300 | 0 | 20.3 | 0 |
| 33-i | 240 | 0 | 13.3 | 0 |
| MV-mix | 1,296 | 1,056 | 43.9 | 24.7 |
| **All three** | | | **77.5** | |

**Flag:** the worst case (all three) exceeds the 70 CPU-h ceiling on these priors. Under the fixed order, MV-mix would be "triggered, not run". The same code gives a core of 92.2 and tuning of 35.8 CPU-h. These are with every symmetric reduction applied, so they are not comparable with FR's 140 / 149.

**New readings:**

| ID | To | Issue |
|---|---|---|
| RL-15 | FR | Escalation beyond the ceiling: I used strict priority. The first triggered cell that does not fit stops the list, and a cheaper later cell is not run ahead of it. "Skip and continue" is the alternative. |
| RL-16 | A5 | Bus count = pandapower buses (`res_bus`): 33 / 97. On MV, 2 pairs are fused by closed bus-bus switches (95 electrical nodes), so each fused node counts twice in v(t). Please confirm that A5's G2 ceilings used the same 97. |
| RL-17 | A6, FR | U1 has no F_IV (see 11.1). |

**Tests run (only those touched, plus the runner tests, 3 parallel parts, nice 10):**
```
test_wave2 + test_d022:                                     56 passed in 32.45s
test_runner + test_golden + test_equal_start + test_d023:   53 passed in 67.97s
test_ac_solver + test_data + test_speedups + test_projection + test_estimator_contract:  38 passed, 1 deselected in 46.14s
```

## 12. I-073: timing of the classical library arms, rebuilt C, ladder; D-024 matrix changes

Prompt: `_prompts/2026-12-23_close_open_points.md` (A8). Only B0, B2, B5, B6, B7, B8 and U1 were run, all on timing draw 2000; the output is timing only. No learning arm was run.

### 12.1 Timing (`scripts/run_timing.py`, 7 d × 3 repeats, wolfe3, production libraries 110 / 97)
- First the timing recording (36 REC days, B0) and Γ̂₀ were made on draw 2000 for each feeder. B5–B8 ran with that Γ̂₀ (I-070).
- Raw output: `phase4/pilot_code/a8w2/timing.json`.
- Projection health: 0 cap hits and 0 non-converged in every run, so the decision stays wolfe3.
- The script now also records the median CPU parts per day and the 1-min load average around each run.

| Feeder / arm | median CPU-s/day | max/min | est | proj | D4 | budget_v4 prior (cuts 1–4) |
|---|---|---|---|---|---|---|
| case33bw B0 | 0.218 | 1.01 | 0.034 | 0.001 | 0.048 | 0.136 |
| case33bw B2 | 0.552 | 1.02 | 0.077 | 0.274 | 0.051 | 0.509 |
| case33bw B5 | **0.817** | 1.02 | 0.143 | 0.464 | 0.051 | 0.241 |
| case33bw B6 | **1.335** | 1.01 | 0.242 | 0.880 | 0.049 | 0.665 |
| case33bw B7 | **0.871** | 1.00 | 0.144 | 0.522 | 0.049 | 0.241 |
| case33bw B8 | **0.917** | 1.15 | 0.152 | 0.549 | 0.051 | 0.241 |
| case33bw U1 | **0.542** | 1.14 | 0.073 | 0.257 | 0.052 | 0.241 |
| MV B0 | 0.266 | 1.23 | 0.035 | 0.001 | 0.052 | 0.328 |
| MV B2 | 0.612 | 1.04 | 0.085 | 0.265 | 0.055 | 0.735 |
| MV B5 | **0.766** | 1.05 | 0.148 | 0.352 | 0.056 | 0.484 |
| MV B6 | **0.911** | 1.02 | 0.256 | 0.373 | 0.058 | 0.674 |
| MV B7 | **0.818** | 1.23 | 0.161 | 0.376 | 0.058 | 0.484 |
| MV B8 | **0.786** | 1.20 | 0.154 | 0.364 | 0.057 | 0.484 |
| MV U1 | **0.435** | 1.11 | 0.071 | 0.101 | 0.058 | 0.484 |

**Spread and load.**
- The host has 4 cores. The 1-min load average was 1.5–4.5 during the timing, because another agent was running tests. I used one process at nice 10 and ran nothing else of my own.
- The max/min of the 3 repeats is 1.00–1.15 on `case33bw` and 1.02–1.23 on MV. The MV runs fell in the period of higher load (3.0–4.5).
- These are container figures. The checkpoint re-times them on the production host.

**Why the library arms cost more than budgeted.**
- `budget_v4` costed B5, B7, B8 and U1 as B0. B0's output is the constant X₀, a hull vertex, so its projection is nearly free.
- A library output c·X_j is not a vertex, so every tick pays the projection: 0.26–0.55 s/day on `case33bw`. Every tick also pays the bank scoring: est +0.04–0.21 s/day.
- B6 is also dearer than its 68-entry prior (0.665 → 1.335 on `case33bw`). Its projection is 0.88 s/day, the level of the pilot's wolfe2 rather than its wolfe3 (0.42). The 110 production entries project less cheaply than the 68 pilot vertices.
- Library cost per arm-day on `case33bw`: +0.25 (U1) to +0.63 (B8) s/day. An alternative attribution, relative to B0 on both bases, gives +0.22 to +0.59.

### 12.2 C rebuilt (`phase4/pilot_code/a8w2/cost_rebuild.py`; run counts from `runner/matrix.py`; CPU-h)

| Part | central | conservative |
|---|---|---|
| Evaluation runs (33-ii 900, 33-iii 650, 33-i 300, MV-mix 300; 366 d), loop at the v4 basis | 106.6 | 112.6 |
| Safety pair (60 runs, unprojected) | 2.7 | 3.2 |
| Tuning TP-1/TP-2 at 32 trials (incl. B_nc/U1 references) | 11.7 | 12.5 |
| 64-trial parity for N0–N3 (loop + set-up + D4) | 3.8 | 4.2 |
| Offline initialisation (per state: every tuning trial once, plus the evaluation states) | 8.2 | 9.2 |
| Step 0 recording (36 B0 days per feeder) and Γ̂₀ | 0.0 | 0.0 |
| D4, **measured** (0.048–0.058 s/day on every arm-day) | 11.9 | 11.9 |
| Set-up per run (cached build) | 1.3 | 1.3 |
| **Library cost, measured (B5–B8, U1)** | **36.5** | **36.5** |
| **C** | **179.6** | **188.4** |
| C without the library line (v4 basis + measured D4) | 143.1 | 151.9 |

**Flag:** the orchestrator's upper bound was +5.6 CPU-h. The measured library cost is **+36.5 CPU-h**, so **C is about 180 / 188, not 146 / 155**. It comes almost entirely from projecting non-vertex outputs every tick. Of the 36.5, 34.8 is in evaluation and 1.7 in tuning. The alternative attribution changes it by about ±3 CPU-h.

**Why my earlier 92.2 + 35.8 differed from FR's 140 / 149:**
1. My `PRIOR_COST` included cut 5 (seed-batched plant solve, −19.7 on the v4 core), which FR's basis does not use.
2. It had no D4 cost. FR added about 7; measured, it is 11.9.
3. It had no library cost.
4. Its tuning figure counted `offline_init` once per tuning **row** (3 draws) instead of once per trial state. That is a bug, now fixed in `matrix.cost_cpu_h`: tuning 35.8 → 19.8 on the old table.

FR's 140 / 149 = 116.8 / 123.6 (v4, cuts 1–4, which includes TP) + safety 4.0 / 4.5 + parity 3 / 3.5 + D4 about 7 + offline 8 / 9 + ≤ 0.9. My v4-basis rebuild gives 143.1 / 151.9. The +3 comes from measured D4 (+4.9), partly offset by a smaller safety pair (2.7 vs 4.0).

### 12.3 What the D-019 ladder does at C ≈ 180 / 188
Steps are taken in order, stopping at the first that gives C ≤ 150:
- (i) Drop secondaries 2–3: they are not in C, so no change.
- (ii) U2 every 15 ticks on MV-mix: already applied.
- (iii) MV-mix 6 months: **169.7 / 178.5**, still > 150.
- (iv) **Seeds 10 → 8 in every core cell, for every arm: 140.6 / 148.1 ≤ 150. The ladder stops here.**

So, on these container priors, the ladder would cut seeds to 8 everywhere. This is the step D-019 wanted to avoid, because it costs power on the harm-side and VM contrasts.

Options outside the ladder, for FR, not applied:
- (a) Adopt cut 5. It was measured as exact in phase 3, at −19.7 on the v4 basis, and would bring C to about 160 / 168 before the ladder, so (iii) and (iv) would still be needed.
- (b) Make the projection of library outputs cheaper. This is a code change: B5/B7/B8 outputs are c·X_j; a warm start or a cached active set per entry are exact-preserving candidates and would need A5's test.
- (c) Re-time on the production host first. The container is shared, though the spread here is small.

I did not change the ladder or any arm.

### 12.4 D-024 matrix changes (FR §9)
- **Ceiling 80 CPU-h:** `ESCALATION_CEILING_CPU_H = 80.0`.
- **RL-15:** `escalation_plan` keeps the fixed order. A cell that does not fit is "triggered, not run", and the next cell is still considered. Tests: 50/40/25 runs 33-iii and MV-mix and skips 33-i; 90/20 skips 33-iii and runs 33-i; an unknown cell raises.
- **No-F_IV arms declared:** I added `fixed.no_fiv_arms: [B_nc, B0, B1, B2, B3, U1, U2]` through A6's generator (`configs/methods/_generate.py`, one entry in FIXED) and regenerated `configs/methods/arms.yaml`. The only diff is the new key, and A6's `test_methods_config_equals_code` passes. These are A6-owned files, edited at the coordinator's request. The new test `test_declared_no_fiv_arms_match_code` pins the list to `uses_fiv` over set F, and it is disjoint from, and complements, the F_IV set.
- **Escalation costs on the new table** (central; the checkpoint replaces them):

| Cell | CPU-h |
|---|---|
| 33-iii | 24.8 |
| 33-i | 20.4 |
| MV-mix (incl. 15.2 for TP-2 tuning) | 39.3 |
| **All three** | **84.5** |

  All three exceed 80. Under RL-15, 33-iii and 33-i run (45.2 CPU-h) and MV-mix (39.3 > the remaining 34.8) is "triggered, not run". The §11 figures (20.3 / 13.3 / 43.9) are superseded.

**Portability (orchestrator's run, recorded here):** with AVX-512 disabled in NumPy, all 11 golden hashes and the centroid hash are unchanged on this container.

**Tests (touched plus runner, 2 parallel parts):**
```
test_wave2 + test_d022:                                                        56 passed in 39.54s
test_runner + test_equal_start + test_d023 + test_methods_config_equals_code:  44 passed in 75.00s
```

## 13. D-025 (cap 250 CPU-h + 72 h) and I-075 (post-freeze seed key)

Prompt: `_prompts/2026-12-23_A1_v27_A8_cap.md` (A8); ruling `phase4/FR_ruling_compute_cap.md`. No learning arm was run, and the deferred speed-ups (a) and (b) were not implemented.

### 13.1 I-075 (critical): post-freeze ROOT read the wrong key. Fixed.
- `seeds.root` now reads `th["seeds"]["root_entropy"]`. It refuses a null value, or the pre-freeze timing entropy, once `SHA256SUMS` exists.
- New `tests/test_post_freeze.py` exercises the whole post-freeze path on a **temporary copy** of `src/`, `configs/`, `scripts/` and `prereg/`.
  - The copy has a dummy `SHA256SUMS` and dummy `root_entropy` and `analysis_entropy`, and is imported in a subprocess, so every `__file__`-relative prereg path points at the copy.
  - Checked: `manifest.frozen()` is True, and a tampered file is detected. `seeds.root` gives the dummy ROOT on evaluation and tuning draws, and `ROOT_TIMING` on draw 2000. `metrics.v_ref_for` gives 1.0 / 1.025, equal to the feeder configs. `stats.frozen_entropy` gives the dummy value. Schedules, the OE key and Sobol all work.
  - A zero-day B0 run on evaluation draw 0 returns status OK, frozen, not timing-only. It has no tick, so no outcome.
  - The repository's `prereg/` has no `SHA256SUMS` before or after (asserted).
- A second test covers the null and timing-entropy refusals.

### 13.2 Matrix (D-025)
- `CAP_CPU_H = 250`, `WALL_CAP_H = 72`. The escalation ceiling is removed.
- `escalation_plan(triggered, cost, wall_available_h, workers)`: all triggered escalations run if their wall time (CPU-h / workers) fits the KR-6 time left after C. Only otherwise does the RL-15 order apply (a misfit is "triggered, not run", and the next cell is still considered).
- `escalation(cell, n_seeds, mv_days)` follows ladder step 2 (MV-mix 6 months).
- **Defect of mine, now fixed.** My first D-025 edit deleted `to_runspec`, `fiv_arms` and `check_equal_start` from `matrix.py`. That version is in your WIP commit e587d51. I restored them verbatim from 8016564, and the I-070 tests pass again.

### 13.3 Checkpoint record (`runner/costing.py`, `scripts/run_timing.py`)
- After timing, `run_timing.py` writes `checkpoint.json`, timing fields only. It holds:
  - C (central, conservative) by part, with each arm labelled "measured" or "prior";
  - peak RSS per worker (`ru_maxrss` of the timing process, which holds both feeders);
  - the worker count, min(cores − 1, (RAM − 4 GB) / (peak × 1.25));
  - wall(C) = C / workers + the longest run, and wall(C + all escalations);
  - the D-025 ladder step (the first with C ≤ 250 and wall ≤ 72 h; step 5 = KR-6 redirect);
  - with `--kr6-wall-h`, the worst-case escalation plan.
- The default arm set is every arm of F except the learning arms, which are added only with `--include-learning`.
- Tests: `tests/test_costing.py` (5) covers the cost of hand-built rows, workers by RAM and by cores, the ladder order including the 72-h binding case and step 5, and the container-timing record, which contains no outcome key.
- **Container figures** (draw 2000 timing of §12 and priors; 8 cores and 32 GB assumed):
  - 7 workers, limited by cores; RAM would allow 14.
  - C = 179.1 / 187.8 CPU-h, about 26 / 27 h.
  - With all escalations (84.5 / 91.2): about 38 / 40 h.
  - **Ladder step 1** (no cut).
  - The worst-case escalation plan runs all three.
- Smoke run of the script (B0, B6, U2; 1 day × 1; exit 0, 1 min 48 s): **peak RSS 1,548 MB per worker**. 1-day CPU figures are not representative (U2 day 0 is 2.78 s/day), so it is not a C estimate.
- **RL-19:** wall time assumes ideal run-level packing. Contention between parallel workers (memory bandwidth) is not modelled, because the checkpoint measures CPU time. If it matters, a one-hour run with all workers at the checkpoint would show it.

### 13.4 docs/WSL2_SETUP.md §7
- Steps in order: `build_inputs` (frozen inputs and centroid hash), the fast tests, timing of the no-learning arms (this also makes the timing REC recording and Γ̂₀ on draw 2000), the learning arms only after the go-ahead, and reading the result.
- Expected durations: about 2 + 3 + 15 min (30 with the D-021 revert), plus about 45 min (90 with the revert) for the learning arms.

**Tests (touched plus runner, 2 parallel parts):**
```
test_wave2 + test_d022:                                                                      56 passed in 48.89s
test_runner + test_d023 + test_costing + test_post_freeze + test_data + test_equal_start + test_golden:  69 passed in 110.42s
```

## 14. A10 / A7 findings fix and D-027 (A8 part): run side from runs to tables

**Header.** A8, 2026-12-23. Prompts: `_prompts/2026-12-23_A10_findings_fix.md` (A8), `_prompts/2026-12-23_A7_findings_fix.md`
(A8), `_prompts/2026-12-23_D027_apply.md` (A8); FR ruling `phase4/FR_ruling_A10_findings.md` §4, §5, §9. Synthetic run
folders only; no arm ran on a tuning or evaluation draw; no SHA256SUMS in the repository's prereg/ (asserted); no git.

### 14.1 What was done
| Item | Where | What |
|---|---|---|
| Loader interface (first, for A5) | `docs/RUN_TABLES.md` | `runs.csv` (one row per run x metric cell), `windows.csv` (one row per window), `completeness.json`; references U1 / B_nc of the same group, else the core group; pairing assertion |
| Loader | `runner/loader.py` | `read_run`, `load_tables`, `write_tables`, `schedule_of` (exact run_one rebuild); metrics only via A5's `run_metrics`, `cost_from_trace`, `revisit_latency` |
| Failed runs (D-027 §4) | `runner/pool.py` | `run_with_retry`: one retry from scratch, `attempt1.json` kept; second failure = `final: true`, `attempts: 2`, never retried or imputed; crash = `CRASH:<type>`; refusals (FreezeError, PermissionError, OfflineStateError, ValueError) raise and are not recorded as failures. The loader gives such a run rows with empty metrics and counts it per (feeder, cell, arm) |
| Run folders | `runner/pool.py` | **Bug found and fixed:** `run_dir` was `<cell>/d/s/<arm>`, so B8 L30/Linf, every tuning trial, REC of both feeders and the safety pair shared one folder (`_done` would then skip or overwrite). Now `<feeder>/<cell>/d/s/<arm>/<run_id[:16]>` |
| Tuning driver | `runner/tuning.py` | `hp_from_unit` (arms.yaml `sampling`, file order; B1 via A6's `droop.hp_from_unit`), `trial_hps`, `hp_table_tuning`, `prepare_offline` (per trial, resumable by hp hash), `run_trials` (pool, resumable), `draw_terms` / `j_tune` (A6 §1.4), `select` (lowest, tie to lowest index, not-converged ≥ 3T/4, `no_feasible_configuration`), `evaluate`, `frozen_hp` (B7 and B8 both L reuse B8), `write_record` (atomic) |
| F-6 lock | `runner/manifest.py`, `run_one.py`, `data/seeds.py`, `protocol/stats.py` | `@code_tree` entry in SHA256SUMS; `check_code()`; `run_one` refuses a mismatch on non-timing draws; `seeds.root()` and `stats.frozen_entropy()` go through `manifest.frozen()` + `check_code()` (the two-line `stats.py` edit is in A5's file, at the prompt's request) |
| m-3 | `data/seeds.py` | `listed` / `check_listed`: evaluation ids per cell with seeds 0..9 or audit 10000+0..4; TP draws 1000-1002 + S-T 1003 seed 0; REC 1000/0; timing 2000. `run_one` calls it after the freeze |
| Freeze script | `scripts/freeze.py` | dry run by default; `--write` refuses unless every placeholder is filled, `status: frozen`, `run_matrix.yaml` present, non-draft, with a valid ladder; a second freeze needs `--amend n --reason` (old file kept as `SHA256SUMS.amendment<n-1>`); help text = D-027 §5 amendment steps |
| A7 F-1 | `runner/matrix.py` | `n_trials` reads `arms.yaml` (B1 = 64); B7 has no tuning rows anywhere (also removed from the MV escalation tuning, where it was tuned in error) |
| A7 F-2 / D-027 §9 | `runner/matrix.py`, `costing.py` | `escalation(cell, ladder)` with no default; `recorded_ladder()` reads `prereg/run_matrix.yaml` |
| WSL2 guide | `docs/WSL2_SETUP.md` | "well below 1 GB" replaced by the measured 1.55 GB per worker (about 8 workers in 20 GB) |
| Manifest | `run_one.py` | adds `ofo = {rho, v_ref}` (cost parameters for the loader; not an outcome). The DroopParams line was not touched |

Cost effect (container priors): C central 179.6 → 180.3 CPU-h, conservative 188.4 → 189.1 (B1 at 64 trials). Escalations
84.5 → 83.8 (B7 no longer tuned on TP-2).

### 14.2 Tests (actual output, nice 10)
```
tests/test_a10_fix.py                                                    14 passed in 12.86s
tests/test_runner.py test_d023.py test_costing.py test_post_freeze.py    30 passed in 115.32s
tests/test_data.py test_equal_start.py test_golden.py test_d022.py       51 passed (after the count update below)
tests/test_wave2.py                                                      44 passed in 49.60s
```
- Independent references: per-tick cost and per-window excess by explicit loops; day windows of J_tune by a tick loop; hp map by closed form.
- The freeze test runs the script on a temporary copy. It covers: dry run, refusal of a draft, write, lock, a code change being refused, and the amendment path.
- Updated tests:
  - `test_d022` tuning count: 3·(8·32 + 5·64) and 3·(4·32 + 2·64);
  - `test_d023` escalation calls take a ladder, and B7 is not tuned;
  - `test_post_freeze`: the temp SHA256SUMS lists `@code_tree`, and the null-entropy test patches `manifest.PREREG`.

### 14.3 Deviations
- `ValueError` raised in a run is treated as a refusal, not as a run failure (fail loud). A genuine numerical ValueError stops the pool instead of being retried.
- The freeze script verifies the entropies but does not generate them. The orchestrator writes them into the copy of `thresholds.yaml` to be frozen.

### 14.4 Open issues (nothing settled silently)
1. **J_tune family (i):** "minutes outside switch and event intervals". I used each entry's [t, max(end, t + W)), the same as the MV-mix background mask. A6 or A1 to confirm.
2. **Tuning failures other than KR-5 / ESTIMATOR_FAIL** (SOLVER_FAIL, CRASH) stop `evaluate` with an error. They do not make the trial infeasible. A ruling is needed.
3. **`run_metrics` warns "Mean of empty slice"** for 33-ii-T5 when there is no T5 window (VM_W = NaN). A5 should decide whether it is NaN or an error.
4. **Order of the Sobol dimensions** = order of `ranges` in arms.yaml. A6 to confirm this is the declared order.
5. **Comparator selection code (B-3, D-027 §2)** is A5's. The tables give the per-window tuning data it needs only through `tuning.evaluate` `draws` terms, which hold family means per draw.

### 14.5 Not done
- No real tuning or evaluation run (blinding). `prepare_offline` and `run_trials` are exercised only up to the refusal path.
- I have not checked that `thresholds.yaml` holds the D-027 keys (A1 is writing them).

## 15. Droop screen, D-028 gaps, A1 v2.9 (A8 parts)

**Header.** A8, 2026-12-24. Prompts:
- `_prompts/2026-12-23_droop_screen.md`;
- `_prompts/2026-12-23_FR_D028_gaps.md`;
- `_prompts/2026-12-23_A1_v29.md` (A8 sections).

Rulings: `FR_ruling_B24_B25.md` §2.3, §4, §5.4, §5.5.

Constraints held: synthetic folders only, no SHA256SUMS in prereg/, no git in the repository.

### 15.1 Changes
| Item | Where | What |
|---|---|---|
| Screen before every B1 trial | `runner/tuning.py` `screen_b1`, `SCREENS`, `screened_trials` | `droop.admissible_adaptive` over W.V, at Q = 0.44 S, with every dead-band pattern. Same path for every screened arm |
| Rejection rule (§4.3) | same; `seeds.sobol_points(extend=4)` | A rejected point is skipped and the next Sobol point is taken, until T admissible, with at most 4T drawn. A shortfall is recorded. Every rejection is logged (index, ok, c). Results are cached by hp hash |
| Trial failures (§5.4) | `tuning._trial_failure`, `TuningStopped` | SOLVER_FAIL or CRASH after the retry makes the trial infeasible. It counts and is not replaced. A failure before the retry is an error. 10 % or more failures give the flag "tuning failures: k". A failed B_nc or U1 stops the feeder's tuning |
| Family (i) mask (§5.5) | `tuning.day_windows` | Uses `metrics.background_mask`. A test checks that it is one function, with equal masks on overlapping entries |
| B1-1547 (§2.3) | `tuning.select_1547`, `in_1547` | Chosen from the same admissible trials (w_s ≥ 0.02, γ_r ≥ 0.785, inclusive). Recorded beside the winner, with `winner_inside_1547`. If none qualify: "no compliant trial among n" |
| B1 map | `tuning.hp_from_unit(arm, u, feeder)` | Follows A6's new `droop.hp_from_unit(u, v_ref=)`. The feeder is required for B1 |
| freeze.py (D-028 A8 item 2) | `scripts/freeze.py` `git_state` | Refuses modified, staged, untracked or ignored files under src/, configs/, scripts/, prereg/ and the lock files. Bytecode and its own SHA256SUMS are exempt. Writes `# commit <id>` |
| Screen cost (§4.2) | `costing.screen_cost` | 33 CPU-s per candidate × 64 per feeder = 1.17 CPU-h, charged to C. C is now 181.5 (central) and 190.2 (conservative) |
| test_d022 | `tests/test_d022.py` | Expects 64 trials for B1 |

### 15.2 Review of A6's two checkpoint lines in run_one.py
- **Save:** `droop=dP.state_dict()`. **Load:** `dP.load_state_dict(s.get("droop") or {})`.
- Both are correct:
  - L is saved as `droop/L`.
  - An empty dict for the other arms flattens to nothing and loads as a no-op.
  - `dP` is built before the resume.
- New test: B1 with finite T_v on the timing draw (3 days, killed after day 2, resumed) gives a bit-identical traj hash.

### 15.3 Tests (nice 10)
```
tests/test_a10_fix.py                                                       20 passed in 64.54s
tests/test_runner.py test_d023.py test_costing.py test_post_freeze.py       30 passed in 142.08s
tests/test_data.py test_equal_start.py test_golden.py test_d022.py test_droop_d026.py   62 passed, 1 failed
tests/test_wave2.py                                                         44 passed in 77.17s
```
- **The one failure is A6's** `test_droop_d026.py::test_screen_on_wider_box_scalar_jury` (point (0.0, 0.01, 0.05, 300, 0.2)).
  - It uses only `control/droop.py`, which is A6's file; I did not edit it.
  - A6 must look at it before the screen counts are trusted.
- The freeze test now uses git only inside its temporary copy.

### 15.4 Open
1. A6's failing scalar-jury test (above).
2. The B1-1547 bounds are coded in `tuning.B1_1547`. A key in thresholds.yaml would be better (A1).

## 16. B0 score, day table, end-to-end test, arm table (prompts 2026-12-24 B0_score_day_table items 1-8, zero_variance A8)
Synthetic data and the timing draw only. No learner on tuning or evaluation draws. No git. Nothing was written to prereg/.

### Items
1. **B0 on the tuning draws.**
   - `matrix.tuning` adds one run per tuning draw for every untuned arm of a comparator set: seed 0, 30 days, no hp, no trials (`untuned_scored` = arms of C- with 0 trials in arms.yaml and not a reference; today that is B0 only).
   - Covered in `tuning.evaluate` and costing: +6 runs, +0.02 CPU-h; C central stays 181.5 CPU-h.
   - Test: every arm of every C- in thresholds.yaml has a score.
2. **Tuning record.**
   - `scores[arm]` and `arms[arm].selection.terms` = {m_i, m_ii, m_iii, VM}, the winner's means over the 3 draws; B0 also has `arms.B0.terms`.
   - An arm with no feasible configuration gets `status: no_feasible_configuration` and null terms.
   - Tested through A5's `analysis.tuning_from_record`.
3. **Day table.** `days.csv` with `analysis.DAY_COLS` for 33-i and MV-mix:background, built from `metrics.run_metrics`.
   - `check_tables` asserts that days run 0..n-1 and that Σ kept = n_ticks − n_masked.
   - RUN_TABLES.md has Table 3.
4. and 8. **End-to-end test** (`tests/test_e2e_tables.py`). Path: synthetic folders → `load_tables` → CSV on disk → `read_tables` → `Analysis.run()` (F2 to F5, E, abstract) → `arms.csv` → the complete Tab. S-ALL (every cell, every metric).
   - Variant 1: distinct VM per arm.
   - Variant 2 (realistic case): B0 and every certified arm at 0 VM. It passes with A5's se = 0 fix and shows "identical in every run".
   - One draw per window cell is long enough for a repeat window (33-iii draw 2: 99 days; MV-mix draw 1: 121 days).
5. **`hp_from_unit` cache.** arms.yaml is read once (`matrix.arms_decl`, lru_cache).
6. **Wall time per tick.** `scripts/run_timing.py` writes `wall_tick_median_s`, `wall_tick_p99_s` and `wall_tick_n` per arm and feeder into timing.json.
   - The hook is `run_one._tick_wall` (perf_counter around each tick). It raises PermissionError on any draw other than 2000, so production runs have no per-tick timer.
7. **arms.csv.** Built by `loader.arms_table`, with `extras_from_arms` producing A5's extras. RUN_TABLES.md Table 4 gives the source of each column.
   - D4: a 4th trace column records whether Π_𝓗 was active at that D4 tick.
   - `offline.make_offline_state` now records `cpu_s`, outside the state hash.

### Also
- **Post-freeze `seeds.root()`** went from 52.9 ms to 3.2 ms per call. `manifest.frozen` and the thresholds file are cached by (path, mtime, size).
- **Streaming loader.** `load_tables` now makes 2 passes and keeps one trace at a time.

### Tests (nice 10, 5 parallel parts; actual output)
- test_e2e_tables: 7 passed, 1 xpassed (before the marker was removed). The zero-VM test then passed alone: 1 passed.
- test_a10_fix + test_d022 + test_costing + test_d023: 50 passed.
- test_runner + test_post_freeze + test_wave2: 56 passed.
- test_data + test_equal_start + test_golden: 39 passed.
- test_protocol_analysis (A5): 14 passed.

### Open issues
- **O-16a.** mult-adds are not declared: `Budget.flops_per_tick` defaults to 0 for every arm. A6 must declare them. Until then the column stays empty, and `s_all_full` raises "no value" (tested). The e2e fills them synthetically only.
- **O-16b (A5).** `stats.BlockRatio` raises for a whole-run cell shorter than 28 days (n_blocks = 0). Real runs (183 and 366 days) are not affected, but there is no guard.
- **O-16c.** B1 and B_nc have no `Estimator`, so S and U are empty for them. Is S/U "not applicable" for them, or does A6 declare 0 or a droop state?
- **O-16d.** D4 projection-active share: I read it as "Π_𝓗 changed the estimate", counted only at D4 ticks. Should it be counted over all ticks? A1 to confirm.
- **O-16e.** A6's `test_droop_d026::test_screen_on_wider_box_scalar_jury` was failing earlier and has not been rerun here (A6's code).

## 17. A10 recheck N-1 (scripts/analyse.py), A7 N-2 (B1-1547 rows), A7 m-c, I-090 test fix
Synthetic data and a TEMPORARY frozen copy only. No git. The repository's prereg/ was not written (asserted).

### Items
- **`scripts/analyse.py`** is the only entry point after the freeze. Its only arguments are `results` and `--out`; a test asserts this, so no option can change a number. Steps:
  1. Lock: SHA256SUMS, code tree, `check_constants`; thresholds and run_matrix must be listed; the output folder must be new.
  2. Tuning records: sha256 logged.
  3. Frozen hp, then the core rows and the B1-1547 rows.
  4. Loader, tables on disk, read back, Analysis. G2 file, entropy, B and audits come from A5's frozen binding.
  5. A5's point-form escalation rule. If it triggers, `matrix.escalation` rows are added and the analysis runs a second pass; the decision must not change between passes.
  6. Codes and abstract.
  7. arms.csv and Tab. S-ALL.
  8. `manifest.json` with every input and output hash.
  - Missing, stale or incomplete runs give `incomplete: ...` and no codes.
- **Dry run** (`tests/test_b1_1547_analyse.py`): temporary copy, dummy entropies, B = 199 in both the thresholds and the code constant, 2 seeds, A5's real `g2_inputs.yaml`. Result: `complete`. An audit hook on `open` shows that no file outside the hashed tree and the results folder was read.
- **B1-1547:**
  - Rows come from `matrix.b1_1547_rows(records)`: every core cell, paired with B1, none in escalated cells, only if `winner_inside_1547` is False.
  - hp comes from `frozen_hp["B1_1547"]`; loader variant `1547` maps to arm `B1_1547`.
  - Cost is charged to C: 3.63 CPU-h, 160 runs. C is now 185.1 central and 193.9 conservative.
  - `costing.ladder` applies FR §8.11: outside the cap and last only if C > 250, then "not run (wall time)" if the wall projection fails. `matrix.run_order` handles the ordering.
- **m-c:** `matrix.check_mv_6_months` matches thresholds (days 0-182, 6 faults, 12 days per config). It is called by `generate(mv_months=6)` and fails on any drift (tested).
- **I-090:** I applied A6's exact assertions in `test_e2e_tables.py` and removed the synthetic fill.
- **Tuning record:** it now carries `cpu_h` per arm, so the analysis never re-plans tuning.

### Tests (nice 10, parallel)
- b1_1547_analyse: 8 passed.
- e2e_tables: 8 passed.
- a10_fix + d022 + costing + d023: 50 passed.
- runner + post_freeze + wave2: 56 passed.
- data + equal_start + golden + protocol_analysis: 62 passed.

### Open issues
- **O-17a.** The escalation-triggered path is not covered by the dry run: `matrix.escalation` needs seeds in {10, 8, 5}, while the dry run uses 2.
- **O-17b.** Closed: `analysis.VARIANT_ARM` (A5) already maps `"1547"` to `"_1547"`, the same as `loader.VARIANT_SUFFIX`.
- **O-17c.** A production launcher must use the results layout above (docs/RUN_TABLES.md).

## 18. Analyse gaps (prompt 2026-12-24_analyse_gaps, A8 items 1-7)
Synthetic data and TEMPORARY frozen copies only. No git. The repository's prereg/ was not written.

### 18.1 Interfaces for A5 (agreed formats; A5 builds items 1 and 5 on these)
`scripts/analyse.py` always passes the following to `Analysis(...)`. It no longer checks the signature, and there is no `audit_note`. A5's committed Analysis takes both.
- **`arm_status`** = `{feeder: {arm: "no feasible configuration"}}`, from `matrix.arm_status(records)`.
  - Base arm names. B7 and B8 (both latencies) follow B8.
  - Such an arm has **no rows** in runs, windows or days, in any cell of that feeder.
  - arms.csv has one row per (feeder, cell, arm id) with `status` = the text and only `tuning_cpu_h` filled; every other row has `status` "OK".
- **`audit_data`** = `Data(runs, windows, days)` read from `tables/audit/{runs,windows,days}.csv`, or None if no cell is audited. These tables have the same columns as the main tables (docs/RUN_TABLES.md, Tables 1-3).
  - Rows: `matrix.audit_rows({matrix cell: comparator}, run_matrix)`, `cell_role` "audit".
  - Arms: N3, the cell's F2 comparator (the F comparator in an escalated cell), U1 and B_nc. U1 and B_nc are the loader's cost references.
  - Same draws and episode (MV months) as the core, `seed` = 10000 + 0..4 (SeedSequence branch `audit`).
  - Part (c) = N3 − comparator on these seeds, per metric cell, same endpoint and procedure as the core; it is never typed in.
- **Audit cells**: the matrix cells of the F2 contrasts with `c.audit` (A5's point-form trigger), minus cells whose escalation is "triggered, not run" ("exploratory; not audited"). The audit rows load after the escalation pass, and then the analysis runs again.
- **`audits/audits.json`** (item 7: the script's folder name holds, so A5's `audit/audits.json` must change). It keeps only what code cannot compute: part (a), `test_no_label_leak` on the frozen tree. Part (b) (budget flags from arms.csv S/U) and part (d) (U1 CI half-width from the evaluation data) can be computed by A5. Proposed format `cvvbench.audits/2`: `{metric cell: {a_no_label_leak: bool}}`.

### 18.2 Items
1. **Infeasible arm.**
   - `matrix.core_rows(run_matrix, records)` is the one generator for the launcher and the analysis. It drops the rows of every arm with no feasible configuration and adds the B1-1547 rows.
   - `to_runspec` raises `NoFeasibleConfiguration` instead of the old TypeError.
   - The status reaches the manifest, Analysis (`arm_status`) and arms.csv.
2. **No silent default.** `to_runspec` raises `MissingHyperparameters` for any missing entry except B_nc, B0, U1 and U2. This includes B9 on mvrural_x2 before the escalation tuning (tested).
3. **MV-mix escalation tuning.**
   - Scores go in a second file, `tuning_record/mvrural_x2_escalation.json`, written by `tuning.escalation_record`. It re-runs `evaluate` with the 7 extra arms, requires the core arms to be unchanged, and stores only the extra arms, their frozen hp (B7 follows B8) and the core record's sha256.
   - `merge_escalation_record` refuses a file made from another core record, another feeder, or one that redefines a core arm.
   - analyse.py ends "incomplete: MV-mix escalation triggered; its tuning record … is missing" when the file is absent.
4. **"Triggered, not run".** `run_matrix.yaml` has a `checkpoint` key, `{escalation_not_run: [...], b1_1547: ...}`, validated by `matrix.check_checkpoint` and written by `generate(..., escalation_not_run=)`. Those cells get no rows and read "triggered, not run".
5. **Audit rows:** as in 18.1, with the loader path into `tables/audit/`. The run order is now core → B1-1547 → safety pair → escalation tuning → escalation → audit → secondaries (plan §A6.3).
6. **Dry runs** (`tests/test_analyse_dry_runs.py`): real run matrix at the smallest ladder (5 seeds, MV-mix 6 months), only days cut.
   - A: 33-i escalated and run; MV-mix escalated with the extra tuning; 33-iii triggered but not run; audit of 33-i and MV-mix.
   - B: B5 infeasible on case33bw.
   - C: the escalation tuning record is missing.
   - Results: see 18.3.
7. **Folder name:** `audits/audits.json` (the script's).

### 18.3 What the dry runs found, and the result
- **Two real bugs, fixed:**
  1. `loader._core_group` never matched. Real matrix rows carry no `a_d` (None), while the key used 0.10, so every safety-pair run read `no_reference`. The a_d key is now normalised; unit test added.
  2. B8 in 33-ii had variant `L30`, so its arm id was `B8_30min`, but the thresholds rosters name it `B8`. A cell with one latency now gives variant "" (arm id `B8`); 33-iii keeps `B8_30min` / `B8_inf`. Run ids are unchanged, because variant is not a RunSpec field.
- **B7 "no entry"** (A5's run of the older dry run): this was the synthetic record in `test_b1_1547_analyse.py`, which had no B8. `frozen_hp` gives B7 its entry when B8 exists. The test record now lists every tuned arm; the check was not loosened.
- **Result:** `tests/test_analyse_dry_runs.py` 3 passed (13 min, nice 10).
  - A `complete`: escalation 33-i and MV-mix "escalated (F- comparator)", 33-iii "triggered, not run"; audit tables for the audited cells passed to Analysis; no file read outside the hashed tree and the results folder.
  - B `complete`, with B5 status "no feasible configuration" and no case33bw B5 rows.
  - C ends "incomplete: MV-mix escalation triggered; its tuning record … is missing".
- **Other tests:** gaps + b1_1547 + a10 + d022 + costing + d023: 65 passed. runner + post_freeze + wave2 + equal_start + e2e + mult_adds_a6: 113 passed.

### 18.4 Open issues
- **O-18a (portability).** `RunSpec.canonical()` holds the ABSOLUTE `offline_state` and `gamma0` paths. Moving or copying a results folder therefore changes every offline arm's run id, and the analysis reads them as `missing`; the dry run hit this. Proposed fix before the freeze: paths relative to the offline root, or the offline state's sha256 instead. This changes all run ids, so it is the orchestrator's decision.
- **O-18b.** Parts (b) and (d) of the audit are A5's (§14.1); the file keeps (a).
- **O-18c.** The launcher for production runs must call `matrix.core_rows`, `escalation_rows` and `audit_rows` in `run_order` (not written; no launcher exists yet).

## 19. Launcher, portable run ids, analysed roles (prompt 2026-12-25_launcher_run_ids, A8 items 1-4)

### 19.1 Portable run ids (O-18a, orchestrator's decision)
- `RunSpec.offline_root` (new field, left out of `canonical()`): with a root, `offline_state` and `gamma0` are POSIX
  paths relative to it (`case33bw/N3/frozen`, `case33bw/rec_gamma0`); absolute or `..` paths are refused.
  `matrix.to_runspec` sets the root to `<results>/offline`. `RunSpec.offline_path(k)` resolves on this machine.
- Specs without a root (tests, timing, golden) give the same canonical dict as before: **no stored id changed**,
  `tests/golden/timing_draw2000.json` untouched, no trajectory hash changed.
- With a root, the recording is `<root>/<feeder>/rec.npz` (`offline.recording_file`); the absolute
  `recording_file` in the meta is only a note. A copied folder can be resumed, not only analysed.
- Content binding: `offline.stale_reason(spec, manifest)` compares `offline_state_sha256` (SHA-256 of the state's
  `.npz`) and `gamma0_sha256` (hash of the Γ₀ array) with the files now in `offline/`; `loader.read_run` reads an
  OK run with a difference or a missing file as `stale`. The analysis then stops (`incomplete: runs {'stale': n}`),
  and the launcher refuses before and after each run stage. Hashes are cached per (path, size, mtime).

### 19.2 `scripts/launch.py` (O-18c)
- Stages: offline_rec, tuning, tuning_record, core (core + B1-1547 + safety pair; frozen offline states first),
  escalation_decision, escalation_tuning (MV-mix), escalation, audit_decision, audit, secondaries, b1_1547_last
  (only if the checkpoint wrote "outside the cap, runs last").
- Lock: `analyse.check_freeze()` (the lock of analyse.py without the output-folder check). Rows only from
  `matrix.core_rows`, `escalation_rows`, `audit_rows`, in `run_order`.
- Decisions: `analyse.escalation_decision(an, checkpoint)` and `analyse.audit_decision(res, esc)` on an
  `analyse.Session`, the same objects `analyse.run` now uses. The tables go to a scratch folder that is deleted;
  `launch/decisions.json` keeps the decision; analyse.py compares it with its own (`incomplete` if they differ).
- Resume: `launch/LOCK` (pid); a dead launcher's lock is taken over and its run-level LOCK files are removed (else
  pool skips them for 6 h). pool skips OK and final runs, retries a failure once. Records are never rewritten.
- `--workers N`; pins checked (`_env.check(strict=True)`), N <= logical CPUs; disk (days left x MB/day x 1.25,
  measured, else 0.5 MB/day) and memory (N x 1.55 GB x 1.25 + 1 GB) checked before the start.
- `--status`: per stage done / failed / left of total, the decisions, the estimated hours (CPU-s per day of the
  finished runs, else the priors, / workers). No arm name, cost, failure code or outcome is printed (tested by regex).
- `--plan`: stages and run counts (upper bounds after a decision); runs nothing; allowed before the freeze.
- docs/WSL2_SETUP.md §9: start in tmux, status, continue after a reboot, analyse, copy back.

### 19.3 A bug found on the way (fixed in analyse.py; A5 to confirm)
`A.Data` keys runs by (metric cell, arm id, draw, seed) only. The safety pair (33-ii B2/N3, projection off, draws
0-2) and the secondaries S2/S3 have the same keys as core runs, so `analyse.run` passed them in and they replaced
core runs of 33-ii B2 and N3 (and of 33-iii / 33-ii under S2 / S3) in every earlier dry run. Synthetic data hid it.
Fix: `analyse.ANALYSED_ROLES = (core, b1_1547, escalation)`; the other roles stay in the tables (completeness) but
not in `A.Data`. Nothing analyses the safety pair or S2/S3 yet (O-19a).

### 19.4 Tests
`tests/test_launch.py`: the chain on a temporary frozen copy (dry-run ladder; synthetic simulator parts, real
bookkeeping): plan; launch stopped at run 40 (exit 130, lock released); a dead launcher's lock and a run LOCK left
behind; status; continue (no finished run repeated); decisions (33-i, MV-mix run; 33-iii triggered, not run);
analyse `complete`; the folder copied to another path gives identical codes.json; one offline state changed ->
`incomplete: runs {'stale': ...}` and the launcher exits 3. Results: test_launch 8 passed (chain 25 min);
analyse dry runs 3 passed; runner / wave2 / equal_start / a10_fix 94; b1_1547 / e2e / analyse_gaps / golden 34;
e2e / post_freeze / analyse_gaps 17. No stored run id or golden hash changed. Fast parts: refused without the freeze, plan before the
freeze, run id independent of the root, `stale_reason`, resource refusals. Test helpers now write the offline files
and hashes a real run records (`test_e2e_tables.fake_offline`); `test_equal_start` checks the relative Γ₀ path.

### 19.5 Open issues
- **O-19a (A5 / orchestrator).** No analysis reads the safety pair (projection off) or S2/S3. They are run and
  tabulated only. Who analyses them, and from which table?
- **O-19b.** With "outside the cap, runs last", the escalation and audit decisions are made without the B1-1547
  rows, which are not yet run. The rule does not read B1-1547, but whether `Analysis` accepts `b1_1547_status`
  "rows" with no B1_1547 runs is untested.
- **O-19c (closed §20.3).** S-T rows (`hp_key` top1-top4) have no hyper-parameter table: nothing builds the top-j trials from the
  tuning record (ties, infinite J, fewer than 4 finite trials are not specified). The launcher logs them as blocked
  and does not run them. A rule is needed if S-T stays in the matrix.
- **O-19d (closed §20.1: compact traces, about 87 GB worst case).** Disk: the production matrix (10 seeds, 12 months) is 808 860
  evaluation days + 75 420 tuning days (+ escalations, audit). A trace day is about 0.43 MB compressed (7 arrays of
  1440 x 6 floats; not measured: draw 2000 writes no trace before the freeze), so about 0.4-0.55 TB with headroom.
  The launcher refuses to start below that; the WSL2 virtual disk (ext4.vhdx) must have the room.

## 20. Compact traces, O-19b, S-T top-j (prompt 2026-12-25_last_gaps, A8 items 1-3; FR D-028 §9.8)

### 20.1 Compact traces (O-19d)
- `run_one.day_arrays` writes `cost` = `metrics.tick_cost(v_true, q, rho, v_ref_for(feeder))` per tick (float64;
  the rho the manifest records) into every day file. Frozen rule `run_one.full_trace`: the full trace for seed 0 of
  every cell, evaluation draw and arm; all other runs keep `COMPACT_KEYS` = cost, vm_flag, v_int, box_change,
  config, d4. Choice to confirm: tuning runs (seed 0 on draws 1000-1003) are compact, because they are not figures.
- `loader.trace_cost` reads `cost` (or computes it for old files); on a full trace it checks the two are equal
  bitwise (else ValueError). `tuning._cost` uses it. The trajectory hash is untouched (same digest code path).
- Measured on draw 2000 (non-learning B0 and B6, 2 days, both feeders; v_int withheld before the freeze, zeros
  used): full 0.307-0.325 MB/day, compact 0.012 MB/day. `MB_FULL = 0.33`, `MB_COMPACT = 0.025` (upper bound: v_int
  non-zero adds at most 1440 float64). The launcher now sizes the disk per run by the rule (`trace_mb`).
- Production worst case (10 seeds, 12 months): core 44.9 GB, tuning 1.9, all three escalations 16.6, full audit
  2.9, B1-1547 3.3; **total 69.5 GB, 86.9 GB with the 1.25 headroom** (target < 100 GB met).

### 20.2 O-19b
`launch._b1_pending`: with "outside the cap, runs last", the decision sessions read B1-1547 status "rows" as
"not run yet". The Analysis does not need runs for that status and the escalation rule does not read B1-1547.
analyse.py keeps "rows" and requires the runs. Test `test_b1_1547_last_decisions_then_required`: decisions made;
analyse `incomplete: runs {'missing': n_B1-1547}`; with the rows `complete`.

### 20.3 S-T top-j (FR §9.8)
- `tuning.top_j`: J_tune ascending, ties to the lower trial number, finite only, fewer rows if fewer trials,
  note "k finite of T trials". `tuning.st_table` reads the trial hp from `tuning_plan` (the B1 screen cache).
- `tuning.evaluation_rows` (launcher and analysis, one rule) drops top-k rows beyond the finite trials;
  `tuning.runspec` takes S-T hp from that table. The ranking itself is A5's `st_rank` (§20.3b).
- Two bugs found and fixed: `secondary_T_ref` had no run-order rank (`run_order` raised), and the launcher's
  secondaries stage left the S-T reference rows out. Also, S-T rows (cells TP-1/TP-2) cannot go through
  `load_tables` (they have no metric cells): analyse.py now keeps them out of the tables (`ST_ROLES`). It scores them
  with `tuning.st_scores` and passes them to the Analysis as `descriptive["st"]`; descriptive, never in a code.
- **O-20a.** S-T has one draw, so its score is one draw's J_tune term, `tuning.j_one`: (1/3)(m_ii + m_iii + m_i)
  + w_v VM / 90. FR §9.8 sets the ranking only. Please confirm the score.

### 20.3b A5 §16.5 interface (descriptive=), D4 per role
- `analyse.Session.descriptive_input` → `Analysis(descriptive=...)`, set before the codes are computed (never in
  the launcher's decision sessions):
  - `runs` / `windows` / `days`: the rows of `DESCRIPTIVE_ROLES` = safety_pair, secondary_2, secondary_3;
  - `d4`: {core, safety_pair: {arm id: D4 columns}} for 33-ii, from the new `tables["d4_role"]`;
  - `st`: `tuning.st_scores`, already in A5's format {"tune": {trial: J_tune}, "st": {"top<k>": J}};
  - `kr5_other`: every tuning trial (plus the MV escalation's) and every S-T run that has a manifest, with
    status and projection; n_osc / n_br stay empty until the oscillation count exists (not started, as asked).
- `tuning.top_j` now calls A5's `analysis.st_rank`, so the launcher and the analysis use one rule.
- `loader`: D4 is accumulated per (role, feeder, cell, arm id). `tables["d4"]` (arms.csv) leaves out the safety
  pair and S2/S3, so the D4 collision of §16.5 is gone; `tables["d4_role"]` holds every role.
- The analysis reads the B1 screen cache read-only (`tuning_plan(..., read_only=True)`); it never writes into the
  results folder.

### 20.4 Tests
New: tests/test_compact_trace.py (5: old / full / compact tables and tuning terms bitwise equal by pickle bytes and
CSV bytes; the rule; an inconsistent full trace refused; a real post-freeze run whose compact cost equals the
full trace's and whose trajectory hash does not depend on the format); in test_launch.py: O-19b, top_j (via
st_rank), S-T rows. Results: test_launch chain 3 passed (20 min), O-19b 1 passed, analyse dry runs 3 passed,
test_b1_1547_analyse 8 passed (no file outside the tree and results opened), regression groups 127 + 73 + 109
passed; golden hashes unchanged. Test folders deleted after each run.
Changed: test_wave2 (the timing-draw run now writes compact files), test_e2e_tables `_write(fmt=)`.

## 21. Sustained oscillation per run: n_osc, n_osc_ticks, n_br, event excerpts (prompts 2026-12-25_oscillation and _oscillation_apply, A8; FR D-028 §9.10)

### 21.1 Event excerpt format v1 [FIXED here first; A5 builds the audit on it]
**File:** `<run folder>/osc_event_<k>.npz` (k = 001 … , the event number in tick order, 1-based). At most 20 per run (events 1–20). Written atomically. Read with `loader.read_osc_excerpts(run_dir, n_osc)`, which returns a list of length n_osc, with `None` for an event without an excerpt.

**Range:** ticks s − 120 … s + 120 (241 ticks), where s is the first oscillation tick of the event. The range is cut at the first and last tick of the run (`cut_before`, `cut_after` in `meta`). T is the number of ticks held. Index i = 0 … T − 1.

| Key | Shape | Content |
|---|---|---|
| `t` | (T,) int64 | absolute run tick (day · 1440 + minute) |
| `q_c` | (T, m) | the detector input q − d (the dither-free set-point; 0 for a disconnected DER and for B_nc) |
| `q`, `d` | (T, m) | applied set-point and dither (or B3's excitation) |
| `qmax` | (T, m) | Q_max at the tick |
| `box` | (T, m) | the set-point box (1 − a_d)·Q_max (B1 and B_nc: a_d = 0, so Q_max) |
| `at_box` | (T, m) bool | \|q_c\| ≥ box (and box > 0): the component is held at the box |
| `config` | (T,) | plant configuration index |
| `Xc` | (T, m, m) | the estimate X̃ the step used (after projection; the unprojected safety pair: the raw estimate). Absent for B1 and B_nc |
| `Xh` | (T, m, m) | the arm's output before projection. Absent for B1 and B_nc |
| `X` | (T, m, m) | true sensitivity at the tick (that configuration's `sens_q` at the solved voltage). Diagnostic only |
| `E`, `r_hat`, `R2max` | (T,) | window statistics of `oscillation.trace_stats` on the excerpt's q_c (r_gate = 0.97). NaN where the 30-increment window is not inside the excerpt; R2max NaN where not computed |
| `flag` | (T,) bool | oscillation tick by A6's rule (False where the window is not inside the excerpt) |
| `meta` | JSON string | see below |

**`meta`:**
- `version`: `"cvvbench-osc-excerpt-v1"`; `run_id`, `spec` (canonical), `k` (event number).
- `t_start` (= s), `t_first`, `t_last` (absolute ticks), `cut_before`, `cut_after`, `half` (= 120).
- `event`: `t0` (index of s), `t1` (index of the last flagged tick of the event inside the excerpt), `ends_inside` (False: the event goes on past the excerpt), `i_rmax` (index of the largest r_hat in t0 … t1), `r_hat` and `R2max` (largest over t0 … t1), `ticks_in_excerpt`.
- `step`: `kind` = `"ofo"` with `alpha`, `rho`, `v_ref`, `a_d` (the frozen step); or `"droop"` (B1) with the droop parameters; or `"none"` (B_nc). `alpha` and `rho` are also top-level keys in the reader's dict.
- `detector`: W, R2_MIN, R_HAT_MIN, EPS; `consistent`: `flag[t0]` holds (always expected; False marks a defect, never silently dropped).

**What the reader gives A5:** a dict with all arrays above, `alpha`, `rho`, `event` (as in `meta`), and `meta`. This matches `analysis.audit_osc_event` (keys `q_c`, `Xc`, `X`, `alpha`, `rho`, `event.t0`, `event.t1`, `R2max`, `r_hat`). Xc and X are given at **every** tick of the excerpt, not only at the start tick and at the tick of largest r̂ (m = 6 on both feeders, so about 0.2 MB per excerpt before compression). The prompt's two ticks are `event.t0` and `event.i_rmax`.

**Manifest keys:**
- `n_osc` (events), `n_osc_ticks`, `n_br`;
- `osc` = {`excerpts_stored`, `excerpts_not_stored`, `max_excerpts` = 20, `half` = 120, `start_mismatch`, detector constants}.
- Learning arm before the freeze (draw 2000): none of these. `osc` = {`withheld`: reason}, and no excerpt is written. The detector still runs, for timing realism, and nothing from it is stored or printed.

### 21.2 Implementation
- **`runner/osc_record.py` (new):** `OscRecorder` wraps A6's `OscDetector` (unchanged).
  - `tick()` feeds q − d and Q_max each tick. `end_block()` runs at every day end, so the detector block is the day. `finish()` covers the partial day of an aborted run.
  - Event starts come from the same `block_flags` on the detector's carry plus the day. The manifest's `start_mismatch` checks that the number of starts equals the detector's increment (0 in every test).
  - Checkpoint: the detector state, the last 120 ticks and the open excerpts. A resumed run therefore gives the same counts and byte-identical excerpts.
- **`run_one`:**
  - The recorder is read-only. It is called after the step, and `traj_sha256` is unchanged.
  - An event never aborts the run.
  - `n_br` = 1 if the run aborted with CERT_BREACH, else 0, for every arm with an estimate and a projector or a constant estimate. It is `None` for B1, B_nc and the unprojected pair.
  - Learning arm before the freeze: the detector runs (for timing), but nothing is stored or returned.
  - A checkpoint without detector state (older code) is refused with a clear message.
- **`loader`:** `RUN_COLS` gains `n_br`, `n_osc` and `n_osc_ticks`, taken from the manifest and carried on failed runs too; they are blank where absent. Helpers: `OSC_COLS` and `osc_excerpts`.
- **`tuning`:**
  - n_osc > 0 in any draw sets J_tune = +inf (`SUSTAINED_OSC`), for every arm including B0 and B1.
  - These trials are counted in `n_infeasible_osc` and given per trial as `n_osc`. They are kept out of `n_infeasible` and out of the failure flag.
- **`scripts/analyse.py`:** `kr5_other` gains `n_osc_ticks`. `descriptive` gains `osc_excerpts` ({run_id: [excerpt or None]}, arms with an estimate) and `tuning_trials` ({feeder, arm, hp_key, n_osc}, every arm). These match A5's `kr5_events(excerpts=…)` and `tuning_osc_removed`.
- **Cost (one thread, shared container):**
  - the recorder adds about 1 µs/tick to A6's detector (detector 3.3–3.6 µs, together 4.3–4.6 µs);
  - at A6's 808,860 days that is about 1.5 CPU-h in total, against A6's 0.8 for the detector alone;
  - **this is small against the 250 CPU-h cap (D-025); re-timed on the workstation.**

### 21.3 Tests (`tests/test_osc_runner.py`, 8 passed)
- **Golden hashes:** unchanged (2 keys here; `test_golden.py` all keys in the regression).
- **Synthetic unstable loop:** B1 with d_s = 0.01 and γ_r = 1 for 3 days.
  - The run is OK and is not aborted.
  - (n_osc, n_osc_ticks) equal A6's per-window `reference_flags` on the returned trace.
  - The excerpt start ticks equal the reference starts. The excerpt q_c equals the trajectory.
  - One excerpt crosses midnight, and 20 are stored with the rest counted.
- **Resume:** stop after day 1, then resume. The hash, counts, `osc` block and every excerpt file are identical.
- **Window over midnight:** three alternating episodes, two across midnight, through the recorder. The counts equal the one-pass reference, with 3 events.
- **Projected arm:** B0 with a 20-fold OFO step.
  - The excerpt has Xc = vertex 0, the true X, α and ρ of the run, and box = 0.9 Q_max.
  - A5's `audit_osc_event` reads it and returns "unstable".
- **Withheld:** with B1 declared a learning arm, nothing is stored or returned.
- **Tuning:** an n_osc trial gets +inf, `n_infeasible_osc` = 1, `n_infeasible` = 0 and no flag. The untuned B0 becomes `no_feasible_configuration`.
- **runs.csv:** the columns are present, carried on a CERT_BREACH run, and blank where absent.

### 21.4 Issues
- **O-21a (to FR/A5):** `n_br` is 0 or 1, because a breach aborts the run (existing rule). A full per-tick count would need the run to continue after a breach, which is a rule change. I did not make it.
- **O-21b (to A5):** the `projection` column is the spec default (`wolfe3`) for B1, B_nc, U1 and the rest. A5's `_is_projected_arm` must not rely on it alone, or B1 n_osc events would be read as projected-arm KR-5 events. I give B1 and B_nc excerpts without X̃, and `osc_excerpts` leaves them out.
- **O-21c (to FR):**
  - S-T (`st_scores`) still scores an S-T run with n_osc > 0 by its J; only tuning trials are made infeasible. The change is one line in `st_scores`, if FR wants it.
  - Also: a reference run (U1) with n_osc > 0 does not stop the tuning. B_nc cannot oscillate.
- **O-21d (to FR):** I kept trials removed by n_osc out of the "tuning failures: k" flag (≥ 10 %), because FR says "separate from the other reasons". If they should count in the flag, it is one line.
- **O-21e (budget):** about 1.5 CPU-h, see §21.2.

## 22. Estimator probe for D1 to D3 (prompt 2026-12-25_estimator_probe, A8; A7 D-1)

### 22.1 Probe file format v1 [FIXED here first; A5 builds D1 to D3 on it]
**File:** `<run folder>/probe.npz`, one per run of an arm **with an estimate** (B1 and B_nc have none and write no file). It is written atomically at the end of the run (OK or aborted). It is not written for a learning arm before the freeze. Read with `loader.read_probe(root, spec)` (or `probe.read_probe(run_dir)`), which returns a dict, or `None` when there is no file ("not stored", never 0).

**Probe points (rows, K in total).** Ticks come from the frozen schedule of the cell (`schedules.generate`, `sched.entries`, sorted by t; the entry index is the visit number). Roles:

| Role code | Name | Tick |
|---|---|---|
| 0 | `start` | first tick of the run |
| 1 | `visit_end` | `end − 1` of entry j (the last tick of the visit, window or event) |
| 2 | `pre_next` | `t_{j+1} − 1`, the tick before entry j + 1 starts (entry j is the one before it; for the first entry, `t_0 − 1` with entry −1) |
| 3 | `end` | last tick of the run |

- Rows lie inside the run (first tick ≤ tick ≤ last tick). Ticks that fall outside are dropped.
- One row per (tick, role, entry), so one tick can give several rows. Rows are in tick order, then role order.
- The estimate is read **after** the arm's step and the projection at that tick: it is the X̃ that the OFO step of that tick uses.

| Key | Shape | Content |
|---|---|---|
| `t`, `day`, `minute` | (K,) int64 | run tick, its day (t // 1440) and minute of day |
| `role` | (K,) int8 | 0–3 as above |
| `entry` | (K,) int64 | index into `sched.entries` (−1 for `start`, `end` and the `pre_next` before the first entry) |
| `entry_cfg` | (K,) int64 | the configuration (regime) of that entry (−1 if none) |
| `entry_family`, `entry_kind` | (K,) str | `"i"`/`"ii"`/`"iii"` and `"switch"`/`"event"`/`"visit"` of the entry (`""` if none) |
| `config` | (K,) int64 | plant configuration in force at the tick |
| `X_raw` | (K, m, m) | the arm's output X̂ (before projection) |
| `X_proj` | (K, m, m) | the estimate used, X̃ = Π(X̂). It equals X_raw for constant arms and for the unprojected safety pair |
| `proj_active` | (K,) bool | X_proj ≠ X_raw |
| `h_t` | (H,) int64 | ticks with t % 60 == 0 (hourly, F_IV arms only) |
| `lam_min`, `lam_max` | (H,) | smallest and largest eigenvalue of the F_IV instrument matrix S_zz (n = 2m, `eigvalsh`) after the step at that tick |
| `meta` | JSON string | `version` `"cvvbench-probe-v1"`, `run_id`, `spec`, `status`, `complete` (status OK), `roles`, `instrument` (`"S_zz"` or `null`), `n_rows`, `n_hours` |

- Arms without F_IV (B0, B2, B3, U1, U2): no `h_t`, `lam_*` keys, and `meta.instrument` is `null`.
- The true X of each regime is not stored. A5 takes it from the frozen feeder code (prompt A5 item 1).

### 22.2 Implementation and tests
- **`runner/probe.py` (new):** `probe_points` (from `sched.entries`), `ProbeRecorder` (tick, state_dict, write) and `read_probe`.
  - In `run_one`, it is called after the projection on every tick of an arm with an estimate.
  - Withheld like n_osc: a learning arm before the freeze stores nothing.
  - Kept in the checkpoint. The manifest has `probe` = {stored, rows, hours}. `loader.read_probe(root, spec)` reads it.
- **Instrument matrix:** I took S_zz of the shared F_IV front-end (`est.fiv.Szz`, n = 2m), which is the excitation Gram of the instruments. B2 and B3 do not use F_IV, so they have no hourly values. **O-22a (to FR/A5):** if "the instrument matrix" means Γ or S_φz instead, it is a one-line change.
- **Size and cost:**
  - year runs on draw 2000 schedules: 26 (33-iii) to 362 (MV-mix) rows, plus 8,784 hourly values;
  - at most 0.46 MB per run before compression; total worst case about 3 GB over all runs;
  - CPU about 0.4 ms per simulated day, well below 1 % of a run.
- **Tests (`tests/test_probe.py`, 4 passed):**
  - probe ticks by hand;
  - rows equal the schedule rule, with entry cfg and kind;
  - B0 X̃ = vertex 0; B1 writes no file;
  - resume gives an identical file;
  - hourly λ from a stand-in F_IV on U2 at t % 60 = 0, λ_min ≤ λ_max;
  - withheld for a learning arm.

## 23. Tuning-record hashes (A10 R-2; A10_confirmation.md §2)
- **`scripts/launch.py`:**
  - `write_record` stores the full sha256 of the record bytes in `launch/decisions.json` → `records` **before** writing the file. A stop between the two leaves no record without its hash.
  - `check_records` runs before every stage, in `_records` and in `hp_table`. It refuses a record whose sha differs, and a record with no recorded sha (one not written by the launcher).
  - The log line now carries the full sha.
- **`scripts/analyse.py`:**
  - `check_record_shas` makes the same check against `launch/decisions.json`.
  - `rederive_records` re-runs `tuning.evaluate(read_only=True)` (and `tuning.escalation_record`) on `results/tuning` and refuses any difference.
  - Both results go into `manifest.json` → `inputs.tuning_record_check`.
  - Residue closed (§25): after a real freeze, a results folder without `launch/decisions.json` or `tuning/` is refused (`check_folders`). The synthetic dry runs set `SYNTHETIC_SESSION = True` on the loaded module; they keep "no launcher log" and "no tuning folder" in the manifest.
- **`tuning`:** `record_sha`, `same_record`; `evaluate` and `escalation_record` take `read_only`.
- **Re-derivation time (not measured on real data):** 2,514 tuning runs (1,737 + 777) × about 26 ms to read 30 compact day files (measured), plus the J terms. That is about 2–5 min for both feeders, plus the escalation evaluation when MV-mix escalates.
- **Test:** `test_launch.py::test_edited_tuning_record_refused`.
  - An edited comparator term is refused by the launcher and by analyse.py.
  - A record written outside the launcher is refused.
  - The re-derivation gives "equal" for the same record and refuses an edited one.
  - The B1LAST child test now writes its records through `LA.write_record`.

## 24. Review of `scripts/workstation.sh` and `configs/timing_hp.json` (coordinator's; not edited)
- **W-1 (fix):** `analyse.py` reads the timing from `<results>/timing/timing.json`, which feeds the arms.csv timing columns and `inputs.timing`. `workstation.sh` writes the timing to `$CVV_HOME/timing`, outside `$RESULTS`, so the analysis finds none and those columns stay blank.
  - Fix: `TIMING="$RESULTS/timing"`, or copy `timing.json` there in `cmd_analyse`.
- **W-2 (note):** `cmd_check` does not run the new `tests/test_osc_runner.py` and `tests/test_probe.py`. They take about 1 min together; add them if the check should cover the oscillation count and the probe.
- I found nothing else wrong. `run_timing.py` accepts every flag used (`--hp-json`, `--include-learning`, `--cores`), and `checkpoint.json["workers"]["workers"]` exists. `timing_hp.json` is valid JSON for N0–N3.

## 25. D1–D3 wired into analyse.py (A5 §19.2); R-2 residue closed
- **`scripts/analyse.py`:**
  - `Session.probe_inputs(*backs)` builds A5's `probes`. That is one entry per run (deduplicated by run_id, not per metric cell) for every arm except B1 and B_nc, from the analysed tables and the audit tables. The entry is `run` (the run-table columns A5 names) plus `probe` = `loader.read_probe(root, spec)` or None.
  - `Probes` is lazy and re-iterable: each pass reads the files again, so the probes of all runs are never held in memory at once.
  - `probes=` goes to every `A.Analysis`; `probe_truth` stays None.
  - `codes.json["diagnostics"]` is A5's output, and `tables/diagnostics.csv` is written by `A.write_diagnostics_csv`. Both are hashed in the manifest outputs.
- **Strict folders:** `check_folders` runs after the lock and before anything is read. Outside a synthetic session it requires `launch/decisions.json` and `tuning/`.
  - `SYNTHETIC_SESSION` is a module constant. Production cannot change it without changing the frozen code tree, which `check_code` refuses.
- **Tests:**
  - `test_analyse_dry_runs.py::test_A`: `codes.json` diagnostics list every run once, all "not stored" (the synthetic folders hold no probe), with no B1 or B_nc. `diagnostics.csv` exists with "not stored" and an empty value, and it is in the outputs.
  - `test_launch.py::test_real_freeze_needs_launch_and_tuning_folders`: refused without `launch/`, refused without `tuning/`, passes with both, and exempt when synthetic.
  - The dry-run, B1-1547 and launcher children set `SYNTHETIC_SESSION = True`.

- **Result:** `test_analyse_dry_runs.py` with the diagnostics assertion: 3 passed (13 min 50 s).

## 26. Native Windows fallback (prompt 2026-12-26_native_windows, A8; plan §A6.3 and Compute)
**Status (coordinator, 2026-12-26):**
- On the production PC, Smart App Control (Code Integrity, Enterprise signing level) blocks the unsigned `.venv\Scripts\python.exe` that uv creates.
- So native Windows also needs the administrator. Nothing is built around that block (ruling). WSL2 stays the preferred path.
- Items 1 to 4 are finished and documented, and the work stops here.

### 26.1 Item 1: timing and launcher on Windows
- **`cvvbench._env` helpers** (ctypes, no new package). Linux keeps the /proc and `resource` paths unchanged.
  - `ram_total_mb`, `mem_available_mb`: GlobalMemoryStatusEx.
  - `peak_rss_mb`: K32GetProcessMemoryInfo, PeakWorkingSetSize.
  - `loadavg_1min`: None on Windows; recorded as NaN.
  - `pid_alive`: OpenProcess plus GetExitCodeProcess. `os.kill(pid, 0)` would terminate the process on Windows.
  - `keep_awake`: SetThreadExecutionState for this process only; no setting is changed.
- **`_env.check`** reports a problem on Windows when Python's UTF-8 mode is off (`PYTHONUTF8=1`).
- **Callers:** `scripts/run_timing.py` and `scripts/launch.py` use these helpers. The launcher and the timing ask for no sleep while they run.

### 26.2 Item 2: text, paths, renames
- **UTF-8 and "\n" on every write whose bytes are hashed or compared.** Files:
  - `checkpoint` (sidecar and JSON), `loader` (CSV with `encoding="utf-8"`, and `completeness.json`), `matrix`
  - `freeze.py`, `analyse.py`, `build_inputs.py`, `run_timing.py`, `make_golden.py`, `launch.log`
  - Reads rely on `PYTHONUTF8=1`, which `workstation.ps1` sets and `_env.check` requires.
- **POSIX keys:**
  - `manifest.code_tree_sha` hashes the `as_posix()` names. The coordinator fixed my edit of it (a comment had cut off the content hash) and added a case-stable sort and a test. My other one-line edits were checked: none has the same mistake.
  - `analyse.py` output keys use `as_posix()`.
  - Run ids already exclude `offline_root`, and `offline_state`/`gamma0` must be relative POSIX paths (O-18a), so run ids are platform-free.
- **Atomic renames:** `checkpoint.replace`/`unlink` retry a Windows PermissionError for about 6 s (a reader such as `--status`, or an antivirus scan). Linux does one plain call.
  - Used in checkpoint, osc_record, probe, offline and the pool's retry.
- **Long paths:**
  - The longest run file is 126 characters with `C:\Users\<user>` (19), e.g. `...\runs\mvrural_x2\escalated_cell\d2000\s1234\B10\<16 hex>\.ckpt_00000000.sha256.tmp`.
  - The longest site-packages file is 100 characters below `.venv\Lib\site-packages\`.
  - `setup` refuses a repository path over 80 characters, a `CVV_HOME` over 100, and OneDrive. That keeps every path under 260 without the registry switch.
- **Workers and Ctrl-C:**
  - The pool already uses "spawn"; both scripts have the `__main__` guard.
  - Ctrl-C in a foreground timing reaches the console group, and `launch.py` handles KeyboardInterrupt.
  - The hidden `run` is ended by `workstation.ps1 stop` (`taskkill /T /F` on the launcher pid in `launch/LOCK`). Recovery is the existing path: a dead launcher's lock is taken over and its run LOCK files are removed.
- **Line ends:** `setup` and `check` refuse files with CR in src, configs, scripts, prereg and tests, and in pyproject.toml and uv.lock. A CRLF copy would change the code-tree hash and be refused after the freeze.

### 26.3 Item 3: `scripts/workstation.ps1`
- **Basics:**
  - Windows PowerShell 5.1, ASCII only, called with `powershell -NoProfile -ExecutionPolicy Bypass -File`. The bypass is per process; the PC's policy is not changed.
  - No registry, PATH or system change. uv runs with `--no-registry --no-bin` and `UV_NO_MODIFY_PATH`, and only uv-managed Python is used.
  - uv 0.11.32 is a portable zip in `%USERPROFILE%\cvvbench\uv`, checked by SHA-256 `acfde570...0b984`. That is GitHub's published `.sha256`, re-hashed here.
- **Commands:** setup, check, timing, run, status, stop and analyse.
  - Physical cores come from Win32_Processor.
  - Input 2 goes through `build_inputs.py --restore`.
  - `run` is a hidden `Start-Process` with a stdout/stderr log in `%USERPROFILE%\cvvbench`. It runs the post-freeze golden check first, and refuses before the freeze (same order as the .sh).
- **Tested here:** parse with no errors under pwsh 7.4 (Linux). Smoke tests of help, setup on a non-Windows host (refused), status and run without setup (refused), stop with nothing running, and `Check-LineEnds` on the repository.
- **Coordinator's Windows run:** setup and the inputs work, both rebuilds are within tolerance, and restore gives the exact SHA-256.

### 26.4 Item 4: per-platform golden hashes and the tolerance test
- **`cvvbench/runner/golden.py`:** `platform_tag()` gives `linux-x86_64` or `windows-x86_64`. `golden_path` picks `tests/golden/<platform>/timing_draw2000.json` if present, else the Linux file.
  - `test_golden`: a platform without its own file must match the Linux bits, or the key is skipped with the reason.
  - `make_golden.py --write` on Windows writes the per-platform file only after the tolerance check passed there.
- **Tolerance data:** `tests/golden/tolerance_draw2000.json` (17.6 kB, Linux), with the 11 golden episodes plus U1/B_nc references of the four day-0 cells:
  - per-day aggregates of the per-minute cost (sum, abs, sq, t-weighted sum, min, max);
  - per-day abs sums of q, q_c, d, p, v_true and v;
  - exact config and box_change counts;
  - every `metrics.run_metrics` output of the day-0 episodes.
- **Comparison:** floats <= 1e-9 relative (scale max(|ref|, mean |x|)); ints, flags and labels exact. No per-minute array is stored.
- **Ruling (b):** `tests/golden/violation_limits.json` holds `tick_violation`, the runner's own per-tick expression (its presence in run_one is asserted) and `tick_cost`. Inputs are a synthetic array at 0.95 and 1.05 with offsets 0, ±1e-12, ±1e-9 and ±1e-6, for both feeders' v_ref.
- **Ruling (c):** `make_golden.py --post-freeze-check [--out]` refuses before the freeze. It needs `tests/golden/tolerance_postfreeze_draw2000.json`, which `--tolerance --write` makes on Linux after the freeze. It requires vm_flag and v_int in every episode. `workstation.ps1 run` calls it first.
- **Tests:** `tests/test_golden_tolerance.py`, 7 tests: reference shape, tolerance, the comparison catches a 1e-8 change and an exact-count change, the withheld fields, the platform file choice, limits, and refusal before the freeze.
- **Linux result:** golden 11/11, tolerance 7/7.
- **Windows result (coordinator, first run):** golden 8 of 11 equal. The largest relative difference of the summed traces is 4.3e-16.

### 26.5 Issues
- **W-3 (ruled):** before the freeze, vm_flag and v_int are not computed (I-064, guard kept). The tolerance reference lists them as `withheld`; see 26.4 (b) and (c).
- **W-4 (ruled, code unchanged):** a bus voltage exactly at 0.95 or 1.05 p.u. counts as a violation: `|v-1| - 0.05` = 4.4e-17 > 0, so v_int is about 4e-17.
  - Supplement sentence (S1): "v(t) is computed in double precision without a tolerance; a value within 1e-16 p.u. of a limit may be counted."
  - Slack set points checked: |V_slack| = 1.0 (case33bw, 34 configurations) and 1.025 (mvrural_x2, 97 configurations). No ext_grid or gen set point sits at 0.95 or 1.05, and no no-load bus voltage equals a limit exactly.
- **W-5:** many windowed metrics are NaN on a 1-day episode (no complete window on day 0: 33-ii J_exc_W, MV-mix:ii and :iii). The tolerance test compares those NaNs exactly. Windowed values are covered only by J_exc / J_post cells and by the per-day cost aggregates.
- **W-6:** `scripts/workstation.sh` (coordinator's): `test_golden_tolerance.py` in `check` and `--post-freeze-check` before `run`. The coordinator is adding both.
- **W-8 (with A10, coordinator):** on Windows, 4 values exceed 1e-9 relative. They are probably the MV-mix U2 background metrics, which are differences of two nearly equal costs (day_num 1.5e-9). The scale of `_cmp` for such metrics is the reference value itself. Whether a cost scale applies is A10's question; the rule is unchanged.
- **W-9 (fixed by the coordinator):** in PowerShell 5.1, `Check-LineEnds` ignored `-Include` together with `-LiteralPath`, read binary files and stopped every setup. My pwsh 7 test did not show it.
- **W-7 (risk):** an update after the freeze that changes src, configs or scripts makes every run refused (F-6). WINDOWS_SETUP.md §3 says so.

### 26.6 Not testable here
- **Native Windows is blocked on the PC by Smart App Control**, so the following can only be tested on GitHub's windows-latest runner or after an administrator decision.
- **Windows PowerShell 5.1** (as opposed to pwsh 7): `Start-Process -RedirectStandardOutput` with `-WindowStyle Hidden`, `Compress-Archive`, and `ExitCode` after `HasExited`.
- **On Windows:** the ctypes calls, and `checkpoint.replace` under a real sharing violation.
- **Process lifetime:** a hidden run surviving a closed window; `stop`/`taskkill /T` ending the workers; a takeover after a forced stop.
- **Policies and proxy:** AppLocker or WDAC beyond Smart App Control; the uv download through a corporate proxy.
- **The `windows-x86_64` golden file:** to be made on the runner. Whether another Windows CPU gives the same bits is untested; only the tolerance test is platform-independent.

## 27. Corrections after A10's Windows review (prompt 2026-12-26_windows_fixes, A8; A10_windows_review.md)
### 27.1 Tolerance rule for cost differences (A10 §2, items 1 to 5)
- **`cvvbench/runner/golden.py` constants:**
  - `COST_DIFF_ENDPOINTS = ("J_exc", "J_exc_W", "J_post")`
  - `PP_KEYS = ("primary", "ratio_of_sums", "x_window")` with `PP_TOL = 1e-9` percentage points (absolute)
  - `day_num` with `DAY_NUM_TOL = 1e-11 x` that day's reference `day_den`
- **How the rule is applied:** the keys are enumerated, never judged. `_cmp_metrics` applies the rule only to metric records whose `endpoint` is one of the three. Every other field stays at 1e-9 relative, including all episode cost aggregates; ints, flags and labels stay exact; NaN must equal NaN. `compare()` is used by the test and by the post-freeze check, so the same rule holds in both.
- **Tests:** `test_golden_tolerance.py::test_cost_difference_rule_a10`:
  - The four Windows values pass, and the plain relative rule would have failed them (2.3e-9).
  - primary + 2e-9 pp fails on primary, ratio_of_sums and x_window.
  - day_num + 2e-11 x day_den fails.
  - A 1e-8 relative change of the MV-mix U2 episode cost still fails.
  - A VM metric (VM_W, synthetic) changed by 2e-9 relative fails, although it is 2e-12 absolute.
- **Linux:** golden and tolerance pass; see 27.3.

### 27.2 W-1: the launcher needs a passing post-freeze check
- **New functions in `golden.py`:**
  - `result_path(results)` gives `<results>/../postfreeze_check.json`, the same place in both workstation scripts. `workstation.ps1` already writes `%USERPROFILE%\cvvbench\postfreeze_check.json` next to `results`.
  - `postfreeze_result(R, got, reference_sha256)` builds the record: passed, platform tag, `code_tree_sha()`, reference name and SHA-256, differences.
  - `write_result` is atomic.
  - `run_postfreeze_check(out)` refuses before the freeze or without the reference.
  - `verify_result(path)` checks the record.
- **`make_golden.py --post-freeze-check`:** takes `--results <dir>` (result next to it) or `--out <file>`.
- **`scripts/launch.py`:** `check_postfreeze(P)` runs in `launch()` after the freeze and environment checks, before the lock and before any stage.
  - It refuses when the record is missing, unreadable, from another version, not passed, from another platform or from another code tree, when it has no reference SHA-256, or when the reference in `tests/golden` changed since the check.
  - The launch log records the platform, the reference SHA-256 and the code tree.
  - `--status` and `--plan` do not need it. No environment variable or option skips it, and tmux use is unaffected.
- **Tests:**
  - `test_launch.py::test_launcher_needs_a_passing_post_freeze_check` covers missing, failed (made through `postfreeze_result` with a 1e-8 cost change), other platform, other code tree, no reference SHA, and passing.
  - The chain builds the file through `postfreeze_result`/`write_result` for both results folders, using a synthetic post-freeze reference compared with itself. It also asserts that the log line is present.
  - The dry-run tests do not start the launcher and are unchanged.

### 27.3 Test results
- **Regression group B** (`test_launch`, `test_wave2`, `test_e2e_tables`, `test_analyse_gaps`; code before W-1): **71 passed**, 1 deselected (slow), 20 min.
- **After the fixes:**
  - `test_golden_tolerance.py` (9 tests) plus the new launcher test, `test_refused_without_freeze` and `test_plan_before_freeze`: **11 passed**.
  - Re-run of `test_launch.py` with the gate (chain included): **13 passed**, 1 deselected, 16 min.
  - golden, tolerance, env, runner, osc and probe: **46 passed**.

## 10. Sources

A1 v2.3 §A6.2, §A6.3, §A7, §A8; A5 report §3.3, §14.9(c) and code `certC2.py`, `certC3.py`, `mvr_cert2.py`, `sim2.py` (l. 72–82), `run_g2b.py` (l. 9); A6 wave-1 report §4 (IR-1…IR-3), A6 spec §2.3, §3.5, §6.2; A7 G1 `fam12.py`, `fam3.py` and pickles; `gate3/A7_addendum_year_length.md`; FR D-020, D-022 (`FR_ruling_tuning_schedules.md`), D-023 (`FR_ruling_outcome_rules.md` §3 P-14, §4, RL-6, RL-11); I-070 prompt; `phase3/pilot_code/a8p3_v2/budget_v4.py`; `A6_tuning_schedules.md` §1–§4, §6; `protocol/metrics.py` (`tick_violation`, `run_metrics`); ISSUE_TRACKER I-064; coordinator messages on D-021, D-022 and I-064.
- Prompts and ruling of §14: `_prompts/2026-12-23_A10_findings_fix.md`, `_prompts/2026-12-23_A7_findings_fix.md`, `_prompts/2026-12-23_D027_apply.md`; `phase4/FR_ruling_A10_findings.md`; `phase4/A10_prefreeze_review.md`; `phase4/A7_prefreeze_review.md`; `phase4/A6_tuning_schedules.md` §1.4.
