# WSL2 workstation setup (production host, D-014)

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

Set `processors` from the administrator's answer. Leave at least 8 to 12 GB for Windows on a shared machine; the
peak need per run is well below 1 GB (I-056). This file affects every WSL user of the same Windows account.

Then `wsl --shutdown` and reopen Ubuntu.

## 2. System packages and uv (Ubuntu shell)

```bash
sudo apt-get update && sudo apt-get install -y git curl build-essential
curl -LsSf https://astral.sh/uv/0.11.32/install.sh | sh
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

## 7. Timing checkpoint (only when the orchestrator asks; D-019, D-021)

```bash
nice -n 0 uv run --frozen python scripts/run_timing.py --out ~/timing_ckpt --repeats 3 --days 7 \
    --arms B_nc B0 B1 B2 B3 B4 B5 B6 B7 B8 U1 U2
cat ~/timing_ckpt/projection_decision.json
```

Learning arms (B9, B10, N0-N3) are added with `--include-learning` and A6's hp file (`--hp-json`), only after the
orchestrator's go-ahead. The script applies the D-021 revert rule itself: any wolfe3 cap hit re-times every arm with
wolfe2 v2 and writes `"method": "wolfe2"`.

## 8. Run matrix (after the freeze)

```bash
uv run --frozen python scripts/make_run_matrix.py --decision ~/timing_ckpt/projection_decision.json \
    --out prereg/run_matrix.yaml --seeds 10 --mv-months 12
```

## 9. Optional: self-hosted CI runner (**untested**)

Not needed for this project. On a shared machine, install it only with the administrator's permission: it lets the
repository's workflows run commands on that computer.

GitHub repository, Settings, Actions, Runners, New self-hosted runner (Linux x64): follow the shown commands inside
WSL2, add the label `wsl2`, and put `CVVBENCH_DATA=/home/<user>/cvvbench-data` in the runner's `.env` file. The
`workstation` job in `.github/workflows/tests.yml` then runs on manual dispatch.
