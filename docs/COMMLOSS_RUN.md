# How to run the intermittent-communication study

All commands from the repository root, on branch `commloss-fallback`. Linux or WSL2 shown; on Windows replace
`.venv/bin/python` by `.venv\Scripts\python`.

## 1. Set up (once)

```bash
git fetch origin && git checkout commloss-fallback
bash scripts/workstation.sh setup          # only if the environment does not exist yet (Python 3.13, pinned packages)
uv pip install torch                       # PyTorch is used by this study only; it is not in the lock file
.venv/bin/python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

`uv sync` removes packages that are not in the lock file. If you run it again later, install PyTorch again.

## 2. Check the code (about 10 minutes on CPU)

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_commloss_plant.py tests/test_commloss_scenarios.py \
  tests/test_commloss_policies.py tests/test_commloss_train.py tests/test_commloss_implicit.py \
  tests/test_commloss_certificate.py tests/test_commloss_analysis.py tests/test_commloss_lock.py \
  tests/test_commloss_run_script.py tests/test_knobs_reach_estimators.py
```

Expected: all pass. If one fails, stop and send the output.

## 3. Development run (training and validation weeks only)

```bash
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py certificate
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py train   --tag full --device cuda --steps 600 --restarts 6 --pool 100
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py static  --tag full --device cuda
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py rollout --tag full --device cuda
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py report  --tag full
```

- The first `train` builds the table of central solutions for each PV scale (a few minutes on a GPU, about 15
  minutes per scale on a CPU); it is cached in `results/commloss_cache/`.
- If `--device cuda` fails or is slower than expected (the matrices are small), drop the flag: everything runs on
  CPU. First GPU check (2026-12-31, user's PC): `hold`, `switch_local` and `aware` in the quick check agree with a CPU run to all printed digits.
- Output: `results/commloss/full/report_val.md` (tables with paired 95 % intervals) and the `.npz` files behind it.
- A second noise realisation: add `--noise-seed 1 --tag full_s1` to all five commands.

### All tasks in one go, safe against a power cut

```bash
bash scripts/commloss_full.sh              # tag full, all three tasks, both PV scales
```

Start the same command again after an interruption. Finished methods are kept (`--add`), at most one method is lost. It
also adds methods that a run with older code did not have: it recomputes `hold`, compares it with the stored values, and
stops if they differ. Results made with other training settings are never mixed in. The script starts with a quick check of
every step (minutes), which also times the training on the GPU and on the processor and takes the better one, then runs the
six parts (three tasks, two PV scales) side by side. `JOBS=1` in front of the command runs them one after the other. Parameter files made before the change of the time scale of 2026-12-31 (D-036) cannot be loaded; delete nothing,
use a new tag or let `train` write them again.

## 4. Confirmatory run (test weeks, once)

Only after the plan `prereg/commloss_plan.md` is final, its slots are filled and `prereg/commloss_analysis.json` holds every
decision. `lock --check` lists what is still open and writes nothing:

```bash
CHECK=1 bash scripts/commloss_confirm.sh
```

The next command locks the study, runs every step once on the test weeks (six parts side by side) and writes the reports:

```bash
bash scripts/commloss_confirm.sh
```

It prints `== LOCK <hash>` at the start; record this hash in DECISION_LOG.md. After a crash or a power cut start the same
command again: finished steps are skipped, a step that was cut off is repeated with the same seeds, and
`prereg/commloss_confirm_log.jsonl` keeps every attempt. It refuses after any change to a locked file or package version.
The policies evaluated are the ones trained in step 3: nothing is trained or selected on test weeks. Whatever
`report_test.md` shows is the result that is reported.

## 5. What each step does

| Step | Reads | Writes |
|---|---|---|
| `certificate` | feeder model | `results/commloss_certificate.json` (slope caps for every method) |
| `train` | training weeks; validation weeks for choosing the restart | `results/commloss/<tag>/pv*/policies/*.pt`, `train.json` |
| `static` | validation weeks (test with `--confirm`) | `static_<split>.npz`: cost by command age, every method |
| `rollout` | validation weeks (test with `--confirm`) | `rollout_main_<split>.npz`, `rollout_stress_<split>.npz` |
| `report` | the `.npz` files | `report_<split>.md`, `report_<split>.json` |

## After the confirmatory run: one file for the figures and tables

Only after `== CONFIRMATORY RUN DONE`:

```
git pull origin commloss-fallback
for p in .venv/bin/python ../.venv/bin/python ../*/.venv/bin/python; do $p -c "import torch" 2>/dev/null && PY=$p && break; done; echo "using: $PY"
PYTHONPATH=src $PY scripts/commloss_export.py full test
```

This writes `results/commloss/full/paper_test.json` (means, intervals, fitted parameters; about 0.3 MB). `scripts/commloss_figures.py`
draws the figures and tables from it on any machine with matplotlib.

## Extra checks (validation weeks only, after the confirmatory run)

They change nothing in the confirmatory result and are reported as exploratory or, where plan section 9 lists them, as its
descriptive sensitivity runs. On the workstation, with the trained rules of tag `full` in place:

```
bash scripts/commloss_extra.sh            # wrong voltage readings, late commands, 12 restarts, no slope limit
bash scripts/commloss_extra_publish.sh    # after == EXTRA CHECKS DONE: sends the summaries to branch extra-results
```

An interrupted run is continued by the same command. `scripts/commloss_extra.py` first repeats one stored validation run and stops
if it is not reproduced.
