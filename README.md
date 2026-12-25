# Adaptive sensitivity learning for stability-certified Volt/VAR control

Code, pre-registration and records of a gated benchmark. It asks when adaptive estimation of the voltage sensitivity
(dV/dQ) improves an online feedback optimisation (OFO) Volt/VAR controller in PV-rich distribution feeders. Every
estimator feeds the same projected controller with the same stability certificate, so that only the estimate differs.

**Status (2026-12-25): the plan is a draft and is not frozen. No tuning or evaluation run has been made, and there are no
results.** The start script and the analysis refuse to run until the plan is frozen.

## Run it on a workstation

Requirements: Linux or Windows with WSL2 (Ubuntu 24.04), about 20 GB of memory for WSL2 and 100 GB of free disk space.
The computation uses the CPU; no GPU is needed. All steps go through one script:

```bash
bash scripts/workstation.sh setup      # environment and frozen input files
bash scripts/workstation.sh check      # inputs, golden hashes, core tests
bash scripts/workstation.sh timing     # timing checkpoint (timing only, no outcomes)
bash scripts/workstation.sh run        # production runs, only after the freeze
bash scripts/workstation.sh status     # progress
bash scripts/workstation.sh analyse    # the frozen analysis
```

The file `VMV_mvr_x2.npy` is derived from SimBench (ODbL) and is not in the repository; `setup` looks for it in the Windows
Downloads folder and checks its SHA-256. Details and manual steps: [docs/WSL2_SETUP.md](docs/WSL2_SETUP.md).

## Contents

| Path | Content |
|---|---|
| `prereg/` | Pre-registration (draft), thresholds read by the code |
| `src/cvvbench/` | Feeders, data, estimators, controller, runner, analysis |
| `scripts/` | Workstation script, launcher, timing, freeze, analysis |
| `configs/` | Feeder, method and analysis configuration |
| `tests/` | Test suite, golden hashes |
| `docs/` | Workstation guide, run tables |
| `AGENT_REPORTS/`, `*_LOG.md`, `*_TRACKER.md` | Reports, decisions, issues and provenance of the AI-assisted workflow |

## Tests

```bash
uv sync --frozen
uv run --frozen pytest -m "not slow" -q
```

Load and PV profiles and the MV-rural network come from SimBench (https://simbench.de, Open Database License), installed as a
Python package; no SimBench data arrays are stored here. Result summaries in `AGENT_REPORTS/` were computed from them.

Simulated feeders only; "SIL" means software in the loop. No licence has been chosen yet, so all rights are reserved for now.
