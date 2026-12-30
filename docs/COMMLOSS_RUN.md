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
  tests/test_commloss_certificate.py tests/test_knobs_reach_estimators.py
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
  CPU. The code has been run on CPU only so far.
- Output: `results/commloss/full/report_val.md` (tables with paired 95 % intervals) and the `.npz` files behind it.
- A second noise realisation: add `--noise-seed 1 --tag full_s1` to all five commands.

## 4. Confirmatory run (test weeks, once)

Only after the plan `prereg/commloss_plan.md` is final and its open slots are filled:

```bash
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py lock        # records the hash of plan and code
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py static  --tag full --device cuda --confirm
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py rollout --tag full --device cuda --confirm
PYTHONPATH=src .venv/bin/python scripts/commloss_run.py report  --tag full --confirm
```

`--confirm` refuses to run without a lock, and refuses if the plan or any file of `src/cvvbench/commloss/` changed
after the lock. The policies evaluated are the ones trained in step 3: nothing is trained or selected on test weeks.
Whatever `report_test.md` shows is the result that is reported.

## 5. What each step does

| Step | Reads | Writes |
|---|---|---|
| `certificate` | feeder model | `results/commloss_certificate.json` (slope caps for every method) |
| `train` | training weeks; validation weeks for choosing the restart | `results/commloss/<tag>/pv*/policies/*.pt`, `train.json` |
| `static` | validation weeks (test with `--confirm`) | `static_<split>.npz`: cost by command age, every method |
| `rollout` | validation weeks (test with `--confirm`) | `rollout_main_<split>.npz`, `rollout_stress_<split>.npz` |
| `report` | the `.npz` files | `report_<split>.md`, `report_<split>.json` |
