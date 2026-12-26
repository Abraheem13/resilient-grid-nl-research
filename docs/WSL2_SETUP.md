# WSL2 workstation setup (production host, D-014)

**Short way:** after §1 and the clone, `bash scripts/workstation.sh setup`, `check` and `timing` do §2 to §7 (and `run`,
`status`, `analyse` do §9), with the same commands and without changing `~/.bashrc`. The script keeps its files in
`~/cvvbench` (`data`, `timing`, `results`), detects the physical cores, times the learning arms with `configs/timing_hp.json`
(eta-1 at the top of its range, plan §A6.3) and packs the timing for the return. If
`VMV_mvr_x2.npy` is not on the computer, `setup` calculates it there and restores the frozen bytes from
`configs/feeders/VMV_mvr_x2.low24.bin` (SHA-256 checked), so no file has to be transferred. The sections below are the manual steps.

Copy-paste each block in order. Tested commands are the ones the container runs. Steps that only make sense on the
workstation (WSL itself, the file transfer, the CI runner) could not be tested by A8 and are marked **untested**.

## 1. WSL2 and Ubuntu (Windows PowerShell as administrator; **untested**)

```powershell
wsl --install -d Ubuntu-24.04
wsl --set-default-version 2
```

Optional, in `%UserProfile%\.wslconfig`, so that WSL2 gets the cores and memory (adjust to the machine):

```ini
[wsl2]
processors=8
memory=20GB
```

**The production PC (2026-12-26):** Core Ultra 7 265K (20 cores, no hyper-threading), 64 GB, about 780 GB free:
`processors=20` and `memory=48GB`, which allows 19 workers. Its cores are of two kinds (performance and efficiency), so
the wall time with all workers can be longer than the single-process timing suggests. Keep the Ubuntu window open while
the runs go on, because Windows may stop WSL when no window is open.

Set `processors` from the administrator's answer. Leave at least 8 to 12 GB for Windows on a shared machine. The
measured peak per worker is about 1.55 GB (resident set, `run_timing.py` smoke run on the container; the checkpoint
re-measures it on this host), so plan for roughly 2 GB per worker with the 1.25 headroom: `memory=20GB` supports about
8 workers. Traces are written day by day (I-056), so the peak does not grow with the run length. This file affects
every WSL user of the same Windows account.

Then `wsl --shutdown` and reopen Ubuntu.

## 2. System packages and uv (Ubuntu shell)

```bash
sudo apt-get update && sudo apt-get install -y git curl build-essential
curl -LsSf https://github.com/astral-sh/uv/releases/download/0.11.32/uv-installer.sh | sh
source "$HOME/.local/bin/env"
uv --version            # expect: uv 0.11.32
uv python install 3.13
```

## 3. Repository and environment

Keep the checkout inside the Linux file system (`~/`), not under `/mnt/c` (much slower I/O).

```bash
cd ~ && git clone <repository URL> resilient-grid-nl-research
cd ~/resilient-grid-nl-research
uv sync --frozen
```

## 4. Environment variables (add to `~/.bashrc`)

```bash
cat >> ~/.bashrc <<'EOF'
export OPENBLAS_CORETYPE=Haswell      # must be set before numpy loads (cvvbench._env checks it)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export CVVBENCH_DATA="$HOME/cvvbench-data"   # frozen vertex sets (never committed, ODbL-derived)
export CVVBENCH_NO_FALLBACK=1                # ignore the container scratchpad paths
EOF
source ~/.bashrc && mkdir -p "$CVVBENCH_DATA"
```

## 5. Frozen inputs (I-054)

The runner accepts only the frozen bytes of the two A5 vertex sets. They are not in the repository. The orchestrator
provides both files as downloads; save them in the Windows `Downloads` folder, then install with the SHA-256 check
(**transfer untested**; replace `<windows-user>`):

```bash
cp /mnt/c/Users/<windows-user>/Downloads/VC612.npy /mnt/c/Users/<windows-user>/Downloads/VMV_mvr_x2.npy /tmp/
uv run --frozen python scripts/build_inputs.py --install /tmp/VC612.npy /tmp/VMV_mvr_x2.npy
uv run --frozen python scripts/build_inputs.py --out ~/cvvbench-build-check
```

Expected (container values): `OK` for both files; Hausdorff about 1e-9 (`case33bw`) and 1e-11 (MV-rural) x ||X0||,
tolerance 1e-8. Declared SHA-256: `VC612.npy` dc5fb111b50364fc…, `VMV_mvr_x2.npy` b808ea2dcaf78402…
(full values in `configs/feeders/*.yaml`).

## 6. Checks

```bash
uv run --frozen python -c "import cvvbench, cvvbench._env as e; e.check(strict=True); print(e.env_record()['pins'])"
uv run --frozen pytest -m "not slow" -q                  # about 3-5 min on one core; golden hashes included
uv run --frozen pytest -m slow -q                        # full MV-rural AC validation (several minutes)
```

If `tests/test_golden.py` fails on the workstation and passes in the container, stop: the trajectory hashes are
host-dependent and the orchestrator must decide before any run (A8 §4).

## 7. Timing checkpoint (only when the orchestrator asks; D-019, D-021, D-025)

One sequence, in this order, on the production host. Nothing else should run on the machine. Close other
programs and leave one core free: the worker count below already reserves one. Every output is timing only. The
runner refuses every draw except 2000 before the freeze and writes no cost, voltage, violation or box-change field.

```bash
cd ~/resilient-grid-nl-research
export CKPT=~/ckpt_$(date +%Y%m%d); mkdir -p $CKPT

# 1. Frozen inputs and centroid hash (I-054, D-023 RL-11): must end with exit code 0       (~2 min)
uv run --frozen python scripts/build_inputs.py --out $CKPT/inputs; echo "exit $?"

# 2. Fast tests (single process)                                                          (~3 min)
uv run --frozen pytest -m "not slow" -p no:cacheprovider -q

# 3. Timing of every no-learning arm on draw 2000, 7 d x 3 repeats, both feeders            (~15 min; ~30 min if
#    the D-021 revert re-times with wolfe2). The same command first makes the TIMING RECORDING (36 REC days of B0 per
#    feeder, draw 2000) and its pooled Gamma_0 ($CKPT/timing/rec_<feeder>.npz and rec_<feeder>_gamma0.npz). Every
#    F_IV arm (B4-B10, N0-N3) starts from that Gamma_0 (I-070); B4 also times its offline_init.
#    --ram-gb = the memory WSL2 may use (memory= in .wslconfig, here 20), NOT the 32 GB of the PC;
#    --cores = PHYSICAL cores; --kr6-wall-h = workstation hours available before the KR-6 date (core + escalations).
nice -n 0 uv run --frozen python scripts/run_timing.py --out $CKPT/timing --repeats 3 --days 7 \
    --ram-gb 20 --cores <PHYSICAL_CORES> --kr6-wall-h <HOURS_TO_KR6>

# 4. Learning arms: ONLY after the orchestrator's go-ahead (FR D-025 §5). They need A6's hp file (top of the eta-1
#    range). This adds B9, B10, N0-N3 and their offline_init timing                      (~45 min; ~90 min with revert)
nice -n 0 uv run --frozen python scripts/run_timing.py --out $CKPT/timing_all --repeats 3 --days 7 \
    --include-learning --hp-json <A6_HP_FILE> --ram-gb 20 --cores <PHYSICAL_CORES> --kr6-wall-h <HOURS_TO_KR6>

# 5. Read the result (send the whole folder to the orchestrator; it holds timings only)
cat $CKPT/timing_all/projection_decision.json                        # "wolfe3" or "wolfe2" (D-021 revert rule)
python3 -c "import json; c=json.load(open('$CKPT/timing_all/checkpoint.json')); w=c['workers']; print('workers', w['workers'], 'limited by', w['limited_by'], 'peak RSS MB', round(w['peak_rss_mb'])); [print(m, 'C', round(r['C_cpu_h'],1), 'CPU-h  wall', round(r['wall_h'],1), 'h  C+escalations wall', round(r['wall_with_all_escalations_h'],1), 'h  ladder step', r['ladder']['step'], r['ladder']['action']) for m, r in c['models'].items()]"
```

`checkpoint.json` (`runner/costing.py`) holds:
- C (core + tuning) for the central and conservative models, by part. Measured arms replace the priors, and each arm is labelled "measured" or "prior".
- The peak memory per worker and the worker count: min(cores − 1, (RAM − 4 GB) / (peak × 1.25)).
- wall(C) = C / workers + the longest run, and wall(C + all three escalations).
- The D-025 ladder step: the first step with C ≤ 250 CPU-h and wall ≤ 72 h.
- With `--kr6-wall-h`, the worst-case escalation plan. If all three escalations do not fit, the RL-15 order applies.

Once the learning arms are timed, the two models coincide except for the conservative `offline_init` figures. The
runner resumes at run level, so the 72 h may be split into sessions.

## 8. Run matrix (after the freeze)

```bash
uv run --frozen python scripts/make_run_matrix.py --decision ~/timing_ckpt/projection_decision.json \
    --out prereg/run_matrix.yaml --seeds 10 --mv-months 12
```

## 9. Production run (after the freeze; `scripts/launch.py`)

The launcher is the only way to start production runs. It refuses unless `prereg/SHA256SUMS` is valid and the code
tree equals the frozen one. Run it inside `tmux`, so that closing the terminal does not stop it. Choose `WORKERS`
from `checkpoint.json` (`workers`); the launcher checks memory (about 2 GB per worker) and disk before it starts.
Disk: at most about 90 GB for everything (compact traces; full traces for seed 0 only, docs/RUN_TABLES.md).

```bash
sudo apt-get install -y tmux                          # once
cd ~/resilient-grid-nl-research
export RES=~/cvvbench-results WORKERS=<workers from checkpoint.json>

# What will run (allowed at any time; runs nothing)
uv run --frozen python scripts/launch.py $RES --plan

# Start (in tmux: detach with Ctrl-b d, reattach with `tmux attach -t cvv`)
tmux new -s cvv "cd ~/resilient-grid-nl-research && uv run --frozen python scripts/launch.py $RES --workers $WORKERS; bash"

# Progress, from another shell: runs done / failed / left per stage and the estimated hours. No costs, no outcomes.
uv run --frozen python scripts/launch.py $RES --status
tail -n 20 $RES/launch/launch.log
```

After a reboot, a power cut or Ctrl-C, run the same start command again. Finished runs are kept, interrupted runs
continue from their last 30-day checkpoint, and the locks left by the stopped launcher are removed. A failed run is
retried once; a second failure is final and is never retried. If the launcher stops with `REFUSED: ... stale`, an
offline file was changed after runs used it: stop and tell the orchestrator. Do not delete anything.

When the last stage reports `all stages complete`, run the analysis and copy the results back (**transfer
untested**; the run ids do not depend on the folder, so the copy can be analysed anywhere):

```bash
uv run --frozen python scripts/analyse.py $RES --out ~/cvvbench-analysis-$(date +%Y%m%d)
tar -C ~ -czf /mnt/c/Users/<windows-user>/Downloads/cvvbench-results.tar.gz cvvbench-results
sha256sum /mnt/c/Users/<windows-user>/Downloads/cvvbench-results.tar.gz
```

## 10. Optional: self-hosted CI runner (**untested**)

Not needed for this project. **Do not install it while the repository is public:** a pull request from a stranger's fork
could then run code on the workstation. On a shared machine, install it only with the administrator's permission: it lets the
repository's workflows run commands on that computer.

GitHub repository, Settings, Actions, Runners, New self-hosted runner (Linux x64): follow the shown commands inside
WSL2, add the label `wsl2`, and put `CVVBENCH_DATA=/home/<user>/cvvbench-data` in the runner's `.env` file. The
`workstation` job in `.github/workflows/tests.yml` then runs on manual dispatch.
