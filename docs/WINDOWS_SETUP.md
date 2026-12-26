# Native Windows setup (fallback when WSL2 is not available)

Use this when the production PC cannot get WSL2, for example because installing it needs an administrator. The plan
(Compute) names native Windows CPython 3.13 as the fallback. It is checked against Linux by per-platform golden hashes
and by the tolerance test (`tests/test_golden_tolerance.py`). If WSL2 is available, use `docs/WSL2_SETUP.md` instead.

What it needs and what it does not do:

- No administrator rights, no git, no bash, no tmux, no WSL.
- No change to system settings, the registry, PATH or the PowerShell execution policy. The
  `-ExecutionPolicy Bypass` in the commands below applies to that one PowerShell process only.
- Everything outside the code folder goes in `%USERPROFILE%\cvvbench`:
  - `uv`: the portable uv 0.11.32. The download is checked by SHA-256.
  - `python`: CPython 3.13, installed by uv with no registry entry.
  - `uv-cache`
  - `data`: the two frozen input files.
  - `timing`
  - `results`
  - the `run-*.log` files and the `analysis-*` folders.

All commands are typed in **Windows PowerShell** (the normal blue one, 5.1), not in an administrator window.

## 0. Stop here if Windows blocks Python (Smart App Control / Application Control)

Some managed PCs, including the production PC (2026-12-26), only run programs with an approved signature. `setup`
then stops at the frozen input files with:

```
error: Failed to query Python interpreter at `...\.venv\Scripts\python.exe`
  Caused by: An Application Control policy has blocked this file. (os error 4551)
```

The Code Integrity log confirms it. Run this in PowerShell:
`Get-WinEvent -LogName "Microsoft-Windows-CodeIntegrity/Operational" -MaxEvents 5 | Format-List TimeCreated, Id, Message`.
Events 3033 and 3077 name `.venv\Scripts\python.exe` "did not meet the Enterprise signing level requirements".

**Stop there and ask the administrator.** Do not try to get around the block (another folder, another Python, copied
executables); it is the PC's security policy. Ask the administrator for one of these:

1. **WSL2 with Ubuntu 24.04 (preferred).** Then follow `docs/WSL2_SETUP.md` and `scripts/workstation.sh`.
2. An Application Control exception for the uv-managed Python. That covers `%USERPROFILE%\cvvbench\python\...` and
   the `python.exe` that uv puts into `.venv\Scripts` of the code folder.

Nothing that `setup` wrote needs to be cleaned up before either route. To remove it anyway, delete
`%USERPROFILE%\cvvbench` and the code folder.

## 1. Get the code (no git)

Use a folder with a short path that is not under OneDrive. The script refuses OneDrive and paths over 80 characters,
because Windows limits paths to 260 characters unless an administrator changes that.

```powershell
cd $env:USERPROFILE
curl.exe -L -o repo.zip https://codeload.github.com/<owner>/resilient-grid-nl-research/zip/refs/heads/<branch>
Expand-Archive repo.zip . -Force
cd resilient-grid-nl-research-<branch>
```

The orchestrator gives the `<owner>` and `<branch>`. The archive keeps the repository's bytes exactly: line ends stay
"\n". This matters because the code-tree hash in `prereg/SHA256SUMS` covers them. Do not open and save code files
in an editor on this PC.

## 2. Commands

Each command is the same as the one in `scripts/workstation.sh`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 setup
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 check
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 timing
```

- `setup` (about 5 min, network needed):
  1. Downloads the uv zip and checks its SHA-256.
  2. Installs Python 3.13 and the locked packages (`uv sync --frozen`, into `.venv` in the code folder).
  3. Installs the two frozen inputs:
     - `VC612.npy` is taken from the repository if present.
     - `VMV_mvr_x2.npy` is calculated on this PC and restored to the exact frozen bytes from
       `configs\feeders\VMV_mvr_x2.low24.bin` (`build_inputs.py --restore`, SHA-256 checked).
     - If a file has to be transferred instead, save it in `Downloads` and run `setup` again.
- `check` (about 5 min):
  - Rebuilds and checks the frozen inputs.
  - Runs the core tests and the golden hashes.
  - Runs the tolerance test against the Linux reference values.
  - Do not start a run if a test fails. Send the output instead.
- `timing` (1 to 2 h):
  - The 7-day timing checkpoint on the timing draw 2000.
  - At the end it packs `cvvbench-timing.zip` into `Downloads`. Send that file back.
  - For a short trial first: `$env:CVV_TIMING_ARGS = "--days 1 --repeats 1"`.

After the freeze:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 run
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 status
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 stop
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 analyse
```

- `run`:
  - Refuses before the freeze.
  - Then runs the post-freeze golden check: vm_flag, v_int, cost and metrics of the golden episodes against Linux, about
    1 min. If the check fails, nothing starts.
  - Then starts the launcher as a **hidden process** and writes a log to `%USERPROFILE%\cvvbench\run-<time>.log`.
  - The workers come from the timing checkpoint, or from `$env:WORKERS = <n>`.
  - The launcher asks Windows not to sleep while it runs. This is its own request: no power setting is changed.
- `status`: runs done and left, and the estimated hours. It shows no outcomes.
- `stop`: ends the launcher and its workers. The next `run` continues where it stopped, and finished runs are never
  repeated.
- `analyse`: the frozen analysis. It packs `analysis-<time>.zip` into `Downloads`.

The hidden process keeps running when the PowerShell window is closed, and while the screen is locked (Win+L).
**It stops when the user signs out, at a restart or at a Windows update restart.** After any of these, type `run`
again and it continues where it stopped.

## 3. Updating the code without git

Use this when the orchestrator sends a new branch or commit. The new code replaces the old folder. Everything in
`%USERPROFILE%\cvvbench` stays: uv, Python, the inputs, the timing and the results.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 stop      # only if a run is going
cd $env:USERPROFILE
Rename-Item resilient-grid-nl-research-<branch> resilient-grid-nl-research-old
curl.exe -L -o repo.zip https://codeload.github.com/<owner>/resilient-grid-nl-research/zip/refs/heads/<branch>
Expand-Archive repo.zip . -Force
cd resilient-grid-nl-research-<branch>
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 setup
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\workstation.ps1 check
```

- On a second run, `setup` finds uv, Python and the inputs already there and re-checks them by SHA-256. Only `.venv` is
  rebuilt in the new folder.
- When `check` has passed, delete the old folder: `Remove-Item -Recurse -Force ..\resilient-grid-nl-research-old`.
- **After the freeze**, update only when the orchestrator says so. A run refuses any code whose tree hash differs from
  the one frozen in `prereg/SHA256SUMS` (A10 F-6). An update that changes code would stop production; one that changes
  only `tests/` or `docs/` would not.

## 4. Known limits on Windows

- Per-platform golden hashes:
  - `tests/golden/timing_draw2000.json` holds the Linux reference.
  - A Windows file (`tests/golden/windows-x86_64/`) is made only on Windows, with `scripts/make_golden.py --write`, and
    only after the tolerance check passed there.
  - Until that file exists, a key whose bits differ from Linux is skipped with its reason, and the tolerance test is the
    check.
- The 1-minute load average does not exist on Windows. `timing.json` records it as NaN ("not available").
- Memory is read through the Windows API (GlobalMemoryStatusEx, K32GetProcessMemoryInfo): "peak RSS" is the peak
  working set.
- The Core Ultra 7 265K has 8 performance and 12 efficiency cores. The timing measures one process, so the wall time
  with all workers can be longer than it suggests.
- Antivirus scans can hold a file open for a moment. Atomic renames and deletes of the runner retry for about 6 s on
  Windows (`cvvbench.runner.checkpoint.replace`).
- An Enterprise PC can block programs in the user folder (Smart App Control, AppLocker or WDAC). `setup` then stops
  when `uv.exe` or `python.exe` starts. See section 0: the administrator, WSL2 preferred.
