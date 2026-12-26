# Run tables: the interface from run folders to the statistics (A8 → A5)

Version `cvvbench-tables-v1` (+ `days.csv`, 2026-12-24). Written by `src/cvvbench/runner/loader.py` (`load_tables`, `write_tables`).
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
| `n_br` | int | P6 (FR D-028 §9.10): ticks with X̃ outside 𝓗 after projection. A breach aborts the run (`CERT_BREACH`), so this is 0 or 1. Blank for B1, B_nc and the unprojected safety pair |
| `n_osc`, `n_osc_ticks` | int | sustained coherent set-point oscillation events and their ticks (A6 detector `control/oscillation.py`, run time, every arm). Blank where not measured. Excerpts: section "Oscillation excerpts" |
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

## Table 3: `days.csv` (whole-run metric cells only: 33-i, MV-mix:background)
Columns = `protocol.analysis.DAY_COLS`. One row per run × metric cell × simulated day, from `metrics.run_metrics`
(`day_num`, `day_den`, `day_kept`, `day_VM`, `day_VI`); masked ticks (33-i mixture masks, MV-mix entries) count in none.

| Column | Type | Meaning |
|---|---|---|
| `run_id`, `metric_cell` | str | keys into `runs.csv` |
| `day` | int | 0 .. n_ticks/1440 − 1 |
| `num` | float | Σ (c − c^orc) over the day's kept ticks |
| `den` | float | Σ c^nc over the day's kept ticks (the same in every arm of a (draw, seed)) |
| `kept` | int | kept ticks of the day |
| `VM`, `VI` | float | violation-minutes and violation integral over the day's kept ticks |

The whole-run endpoint is 100 Σ num / Σ den (= `primary`). `check_tables` asserts: every OK whole-run row has days
0..n−1, Σ kept = n_ticks − n_masked, and one `run` window row; every OK window-cell row has `n_windows` window rows;
a failed run has no window or day rows. `loader.read_tables(dir)` reads the three files back (pandas types) in the
form `protocol.analysis.Data(runs, windows, days)` takes.

## Tuning record (`runner/tuning.evaluate`, `write_record`; version `cvvbench-tuning-v2`)
One JSON per feeder (TP-1 = case33bw, TP-2 = mvrural_x2).
- `scores[arm]` = {`status`, `J_tune`, `m_i`, `m_ii`, `m_iii`, `VM`}. It covers every tuned arm and every untuned arm of a comparator set (B0: one run per tuning draw, seed 0, 30 days).
  - The m values are the winner's family means (% J_nc over U1, per-window mean in each family). VM is violation-minutes per draw. All four are averaged over the 3 tuning draws.
  - `status` is `OK` or `no_feasible_configuration`. An arm that is not `OK` has null m values; A5 excludes it from the comparator choice (A6 §1.4).
- `arms[arm].selection` holds the same keys, plus:
  - `winner` and `hp`;
  - `not_converged`, `n_infeasible`, `infeasible_codes` and `flag` ("tuning failures: k"). These count run failures only;
  - `n_infeasible_osc`: trials made infeasible (+inf) by n_osc > 0 in a draw (FR D-028 §9.10 item 1, every arm, B0 and B1 included). Per trial: `n_osc` and `infeasible` = `SUSTAINED_OSC`. These trials are not in the failure flag;
  - for B1 only: `selection_1547` and `winner_inside_1547`.
- `arms[arm].selection.terms` = {`m_i`, `m_ii`, `m_iii`, `VM`} (the same winner means; null if not `OK`). The untuned
  B0 also carries `arms["B0"].terms`. This is what A5's `analysis.tuning_from_record` reads.
- `arms[arm].trials` holds the per-trial J_tune and the per-draw terms. `arms[arm].screen` holds the B1 screen log.
- `frozen_hp[arm]` holds the evaluation hyper-parameters. B7 and both B8 latencies take B8's.
- Ranking (A5, A6 §1.4):
  - 33-ii by `m_ii`, 33-iii by `m_iii`, 33-i by `m_i`;
  - MV-mix by (m_i + m_ii + m_iii)/3;
  - no VM term.

## Table 4: `arms.csv` (one row per feeder × run cell × arm id; A5's `extras` for Tab. S-ALL)
Built by `loader.arms_table(...)`, written by `write_arms`, read by `read_arms`; `extras_from_arms(rows)` gives
`{metric: {metric cell: {arm: value}}}` for `Analysis.s_all_full`. An unavailable value stays empty, never filled, so
that A5 raises "no value" for it. Where each column is measured:

| column | source |
|---|---|
| `mult_adds` | `Budget.flops_per_tick`. **Declared by no arm** (default 0 = undeclared), so the column is empty. A6 must declare it per arm (`protocol/budget.py`) |
| `memory_S`, `writes_U` | `Estimator.budget()`: `protocol.budget.formula` with the frozen hp and the feeder knobs; B0 and U2 from their own `budget()`. B1 and B_nc have no estimator: empty |
| `wall_median`, `wall_p99` | timing checkpoint only (`scripts/run_timing.py`, draw 2000, single thread): `wall_tick_median_s`, `wall_tick_p99_s` in timing.json, over every tick of every repeat (`run_one._tick_wall`; refused on any other draw; no per-tick timer in production runs) |
| `tuning_cpu_h` | `loader.tuning_cpu_h`: Σ (cpu_setup_s + cpu_loop_s) over the arm's tuning-run manifests, failed trials included. B7 and both B8 latencies: B8's. References: 0 |
| `offline_cpu_h` | `loader.offline_cpu_h`: Σ `cpu_s` of every offline-state meta of the arm (written by `offline.make_offline_state` from 2026-12-24; older states have none) |
| `D4_projection_active` | traces, `d4` column 4 (1 if Π_𝓗 changed the estimate at that D4 tick), mean over D4 ticks of all runs of the cell. Before the freeze: synthetic data only |
| `D4_delta_out`, `D4_delta_out_max`, `D4_n` | traces, `d4` column 2: ‖X_true − Π_𝓗(X_true)‖₂/‖X₀‖₂, mean and max over D4 ticks; D4_n the tick count |

## Results folder and `scripts/analyse.py` (A10 recheck N-1)
After the freeze the analysis runs only as `python scripts/analyse.py <results> --out <new folder>`. There is no
other option. It checks the lock (SHA256SUMS, code tree, code constants), reads the frozen run matrix, and generates
the B1-1547 rows (`matrix.b1_1547_rows`) and, if A5's point-form rule triggers, the escalation rows (`matrix.escalation`).
It then writes `tables/` (runs, windows, days, arms, completeness), `codes.json`, `abstract.json`, `s_all.json` and
`manifest.json` (sha256 of every input and output; status `complete`, `incomplete: ...` or `refused: ...`). Layout:
- `runs/`: evaluation run folders (`pool.run_dir`);
- `tuning/`: tuning run folders (read at tuning time only);
- `offline/`: offline states and the REC Γ₀;
- `tuning_record/<feeder>.json`: `tuning.write_record` (winners, terms, `cpu_h`, B1-1547 selection);
- `timing/timing.json`: the timing checkpoint;
- `audits/audits.json`: audit part (a) only (format `cvvbench.audits/2`); parts (b) and (d) are computed by the analysis;
- `launch/`: `scripts/launch.py` (`decisions.json` with the escalation and audit decisions, `launch.log`, `LOCK`).

Run ids do not depend on where the folder lies (O-18a): `offline_state` and `gamma0` in the spec are paths relative
to `offline/` (`RunSpec.offline_root` is left out of the id). The content is bound instead: an OK run whose
manifest's `offline_state_sha256` (SHA-256 of the state's `.npz`) or `gamma0_sha256` differs from the file now in
`offline/` reads `stale` (`offline.stale_reason`), and the launcher stops. The analysis reads only the rows of roles
`core`, `b1_1547` and `escalation` (`analyse.ANALYSED_ROLES`); the safety pair and the secondaries are in the tables
but would share keys (metric cell, arm, draw, seed) with core runs in `A.Data`.

## Trace files (O-19d)
`trace_day_XXX.npz`, one per simulated day. Every file holds `cost` (per-tick c(t) = `metrics.tick_cost(v_true, q,
rho, v_ref_for(feeder))`, float64, computed at run time by `run_one.day_arrays`), `vm_flag`, `v_int`, `box_change`,
`config` and `d4`. The full trace (all of `run_one.TRACE_KEYS`) is kept only for seed 0 of every cell, evaluation
draw and arm (`run_one.full_trace`, the figures); all other runs (seeds 1.., audit seeds, tuning draws) keep the
compact file. The loader and the tuning read `cost` (`loader.trace_cost`); on a full trace they check it equals
`cost_from_trace` bitwise. Tables and tuning scores are bitwise identical either way (tests/test_compact_trace.py);
the trajectory hash is over the full trajectory, so golden hashes are unchanged. Measured on draw 2000 (B0, B6, both
feeders): full 0.31-0.33 MB/day, compact 0.012 MB/day (0.024 upper bound with v_int non-zero). Production worst case
(10 seeds, 12 months, all escalations, full audit, B1-1547): about 70 GB, 87 GB with the launcher's 1.25 headroom.

## Oscillation excerpts (FR D-028 §9.10; format A8_wave2_report.md §21.1)
`osc_event_<k>.npz` in the run folder: one per event, for at most 20 events per run. Each holds the ticks from s − 120 to s + 120 around the event start s: q_c, q, d, Q_max, the box, X̃, X̂, the true X, and A6's window statistics. Read them with `loader.osc_excerpts(root, spec, n_osc)` or `osc_record.read_excerpts`. The manifest's `osc` block says how many were not stored. Nothing is stored for a learning arm before the freeze.

## Estimator probe (D1 to D3; format A8_wave2_report.md §22.1)
`probe.npz` in the run folder of every arm with an estimate. It holds the raw and the projected estimate at the start and end of the run, at every visit end and just before the next visit, and, for F_IV arms, the hourly λ_min and λ_max of S_zz. Read it with `loader.read_probe(root, spec)`: `None` means "not stored". Size: at most 0.46 MB per year-run before compression. CPU: about 0.4 ms per simulated day.

## Tuning-record hashes (A10 R-2)
`scripts/launch.py` writes the full sha256 of each tuning record (and of the escalation record) into `launch/decisions.json` under `records`, before it writes the file. The launcher (before every stage) and `analyse.py` both refuse a record whose sha differs, or a record that has no recorded sha. `analyse.py` also re-derives each record from `results/tuning` with `tuning.evaluate(read_only=True)` and refuses a difference (`manifest.json` → `inputs.tuning_record_check`).

## S-T (FR D-028 §9.8)
Rows `secondary_T_ref` (B_nc, U1) and `secondary_T` (hp_key `top<k>`, k = 1..4): the arm's trials ranked by J_tune
ascending, ties to the lower trial number, finite scores only; fewer rows if fewer finite trials
(`tuning.top_j`, `tuning.evaluation_rows`). Scored by `tuning.st_scores` (one draw's J_tune term, 90 days) into
`st_scores.json`; descriptive, never a selection, a code or the abstract; not in the run tables.

## B1-1547 rows (FR B24/B25 §8.11)
Variant `1547`, arm id `B1_1547`, role `b1_1547`. These are the B1 rows of every core cell, with the same draws, seeds
and MV months as B1. They are generated only if `winner_inside_1547` is False, and never in escalated cells. Their hp
is `frozen_hp["B1_1547"]`. They are charged to C. Only if C would otherwise exceed 250 CPU-h do they go outside the
cap, and then they run last; if the KR-6 wall projection then fails, they read "not run (wall time)" (`costing.ladder`).

## Pairing (A5)
- Arms are paired within (feeder, metric_cell, draw, seed) on the same `w`. The same draw has the same schedule, so the window lists agree. The loader asserts this.
- A contrast arm A − arm B is `x_A − x_B` per window.
- The run-level primary is the mean of `x` over windows (window cells), or `primary` (whole-run cells).

## `completeness.json`
- Expected runs: every row of the run matrix given, with `expected=` rows.
- Each expected run is listed with its status: `OK`, `missing` (no folder or no manifest), a failure code (with
  `attempts` and `final`), `incomplete` (trace days missing), `stale` (manifest run_id differs from the matrix row,
  `code_tree_sha256` differs from the frozen value, or the offline state / Γ₀ differs from the file the run used),
  or `no_reference` (its group lacks U1 or B_nc).
- `load_tables(..., require_complete=True)`, the default, raises `IncompleteRunsError` unless every expected run is `OK`.
  For the final analysis A5 calls it with `require_complete=False` only to tabulate twice-failed runs (`final: true`);
  `missing`, `stale` and `incomplete` runs must be re-run, never analysed.
