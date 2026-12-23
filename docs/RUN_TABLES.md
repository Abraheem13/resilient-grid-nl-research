# Run tables: the interface from run folders to the statistics (A8 → A5)

Version `cvvbench-tables-v1`. Written by `src/cvvbench/runner/loader.py` (`load_tables`, `write_tables`).
The statistics read these tables and nothing else: they never open a trace file.

## Inputs
- One run folder per run unit of `prereg/run_matrix.yaml`, `<root>/<feeder>/<cell>/d<draw>/s<seed>/<arm>/<run_id[:16]>`
  (`runner/pool.run_dir`), written by `runner/pool.run_matrix` through `run_one.run(spec, run_dir)` after the freeze:
  - `manifest.json`: the spec, status, `traj_sha256`, `code_tree_sha256`, `gamma0_sha256`, `ofo` = {rho, v_ref}, and the rest;
  - `trace_day_DDD.npz`, one per simulated day, each 1,440 ticks.
- The loader rebuilds each run's schedule with `data.schedules` from (cell, draw, episode_days). This is the code path the runner used.
- Costs are computed by A5's `protocol.metrics`:
  - c(t) = `tick_cost(v_true, q, rho, v_ref_for(feeder))`;
  - the metrics come from `run_metrics(metric_cell, entries, c, c_orc, c_nc, vm_flag, v_int, box_change)`.

## References
- c^orc is the U1 run, and J^nc the B_nc run, of the same **group**. A group is (feeder, cell, draw, seed, days, a_d, cell_role).
- If the run's own role has no reference, the "core" group of the same (feeder, cell, draw, seed, days) is used. For example, the safety pair takes its references from the core runs.
- U1 and B_nc carry their own rows: B_nc has x > 0 by construction, and U1 has x = 0.

## Metric cells
One run gives one row per metric cell (`protocol.metrics.ENDPOINTS`):

| Matrix cell | Metric cells |
|---|---|
| 33-i | 33-i |
| 33-ii | 33-ii, 33-ii-T5 |
| 33-iii | 33-iii |
| MV-mix | MV-mix:iii, MV-mix:ii, MV-mix:background |
| TP-1, TP-2 | none (tuning: `runner/tuning.py` computes J_tune from the same traces) |

## Table 1: `runs.csv` (one row per run × metric cell)

| Column | Type | Meaning |
|---|---|---|
| `run_id` | str | `manifest.run_id(spec)` (SHA-256 of the canonical spec) |
| `feeder`, `cell`, `metric_cell`, `endpoint` | str | e.g. `case33bw`, `33-ii`, `33-ii-T5`, `J_exc_W` |
| `analysis_family`, `cell_role` | str | from the matrix row (`core`, `safety_pair`, `secondary_2`, `escalation`, …) |
| `draw`, `seed` | int | evaluation draw id; seed 0–9, or the audit branch 10000 + 0–4 |
| `arm`, `variant` | str | `B8` with `L30` / `Linf`; `B7` with `L0`; otherwise `""` |
| `label_latency` | int or empty | minutes; empty = ∞ |
| `a_d`, `projection`, `days` | float, str, int | as run |
| `status` | str | `OK`, a failure code (`SOLVER_FAIL`, `ESTIMATOR_FAIL`, `CERT_BREACH`, `CRASH:<type>`), or a loader state (`missing`, `stale`, `incomplete`, `no_reference`) |
| `attempts` | int | 1, or 2 after the one retry (FR D-027 §4) |
| `n_ticks` | int | ticks loaded (= 1440 × days if complete) |
| `primary` | float | the metric cell's primary endpoint (% J_nc): per-window mean, or the whole-run/masked J_exc |
| `ratio_of_sums` | float | secondary aggregation (% J_nc) |
| `n_windows`, `n_masked` | int | windows of the endpoint; masked ticks (33-i, MV background) |
| `J_rev`, `T_eps_censored_fraction` | float | repeat-window endpoint and the latency censoring (window cells) |
| `VM_W`, `VI_W` | float | mean violation-minutes / violation integral per window (window cells) |
| `VM_run`, `VI_run` | float | same over the run's kept ticks (whole-run cells) |
| `J_ss_run`, `J_mix`, `J_mix_ratio_of_sums`, `n_mix_visits` | float/int | 33-i only |
| `n_box` | int | box-change minutes (after the freeze only) |
| `energised_min`, `energised_max` | int | energised-bus count of the run (P-14) |
| `traj_sha256`, `code_tree_sha256`, `gamma0_sha256`, `offline_state_sha256` | str | provenance |
| `ref_orc_run_id`, `ref_nc_run_id` | str | the U1 and B_nc runs used |

Empty cell = not defined for that metric cell (NaN in pandas).

**Failed runs (FR D-027 §4).** A run that fails is retried once from scratch (`pool.run_with_retry`). If it fails
again, its manifest has `final: true` and `attempts: 2`. It still has its rows in `runs.csv`, with `status` set and
every metric column empty, and no rows in `windows.csv`: it is never imputed. A5 drops that (draw, seed) from every
contrast involving the arm, prints the count, and applies the 10 % / whole-draw "inconclusive (run failures: k)"
rule. `completeness.json` `failed_runs_by_cell_arm` gives k per (feeder, cell, arm). A run whose U1 or B_nc
reference failed has a row with its own `status` (`OK`) and empty metrics; `ref_*_run_id` names the failed reference.

## Table 2: `windows.csv` (one row per run × metric cell × window)

| Column | Type | Meaning |
|---|---|---|
| `run_id`, `metric_cell` | str | keys into `runs.csv` |
| `w` | int | window index within (run, metric cell), in time order |
| `kind` | str | `switch`, `event`, `mix_visit`, or `run` (one row for a whole-run endpoint) |
| `family`, `label`, `cfg`, `first` | str, str, int, bool | from the schedule entry |
| `t`, `stop`, `visit_end` | int | onset tick, t + W (clipped), end of the visit |
| `x` | float | per-window excess, 100·Σ_W(c − c^orc)/Σ_W c^nc (% J_nc); the `run` row holds `primary` |
| `VM`, `VI` | float | violation-minutes and violation integral in the window (all energised buses) |
| `T_eps`, `T_eps_censored` | float, bool | revisit latency (repeat windows only; empty on first visits) |
| `J_ss` | float | steady-state cost of the visit |

For 33-i, the `mix_visit` rows are the J_mix visits: `x` = x_mix, `VM` and `VI` from the visit.

## Pairing (A5)
- Arms are paired within (feeder, metric_cell, draw, seed) on the same `w`. The same draw has the same schedule, so the window lists agree. The loader asserts this.
- A contrast arm A − arm B is `x_A − x_B` per window.
- The run-level primary is the mean of `x` over windows (window cells), or `primary` (whole-run cells).

## `completeness.json`
- Expected runs: every row of the run matrix given, with `expected=` rows.
- Each expected run is listed with its status: `OK`, `missing` (no folder or no manifest), a failure code (with
  `attempts` and `final`), `incomplete` (trace days missing), `stale` (manifest run_id differs from the matrix row,
  or `code_tree_sha256` differs from the frozen value), or `no_reference` (its group lacks U1 or B_nc).
- `load_tables(..., require_complete=True)`, the default, raises `IncompleteRunsError` unless every expected run is `OK`.
  For the final analysis A5 calls it with `require_complete=False` only to tabulate twice-failed runs (`final: true`);
  `missing`, `stale` and `incomplete` runs must be re-run, never analysed.
