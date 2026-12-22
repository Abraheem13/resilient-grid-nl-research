# Phase 4 brief — Implementation (opened 2026-12-22 after Gate 3, D-019)

Binding, in this order: `AGENT_REPORTS/phase3/gate3/FR_gate3_decision.md`; `gate3/FR_ruling_clipping.md`; `A1_preregistration_v2.md` (v2.3 when written); `A6_method_specification.md` §2–§7; `A8_software_architecture_and_runplan.md` §2, §4, §6, §7.

## Hard limits before the freeze (FR §3 item 7)
- NOT allowed: any tuning run; any learning arm (N0–N3, B9, B10) on a tuning or evaluation draw; any cost, violation or comparison output from a learning arm; any change of an arm's specification after the timing checkpoint.
- Allowed: code, unit tests, AC validation, golden hashes, analysis scripts tested on synthetic data and A5's no-learning pickles, schedule generation, timing on draw 2000 that prints timing only.
- The runner must enforce this: without `prereg/SHA256SUMS` it refuses draws other than 2000 and writes no outcome field.

## Engineering rules
- Python per `uv.lock`; CPU only; 1 BLAS thread; `OPENBLAS_CORETYPE=Haswell` set before numpy is imported. Must run in the Linux container and in WSL2.
- Every module has tests that check behaviour against an independent reference (pandapower, hand-computed cases, A5's or A7's raw outputs), not only that it runs.
- Nothing derived from SimBench (profiles, matrices) is committed (ODbL); it is rebuilt at run time from the pinned wheel.
- A specification that is ambiguous or wrong goes to the issue list in your report. Do not settle it silently in code.
- No git by agents. The orchestrator reviews, runs the tests and commits. Nothing goes to `main` unreviewed.

## Ownership
| Directory | Owner |
|---|---|
| `pyproject.toml`, `uv.lock`, `src/cvvbench/{_env,plants,grid,data,control,runner}`, `scripts/`, their tests | A8 |
| `src/cvvbench/estimators`, `protocol/budget.py`, `configs/methods`, their tests | A6 |
| `src/cvvbench/protocol/{metrics,stats}`, outcome-code mapping, audit, their tests | A5 (after the D-018 re-run) |
| `prereg/` | A1 |
