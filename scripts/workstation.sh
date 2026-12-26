#!/usr/bin/env bash
# One entry point for the production workstation (Ubuntu in WSL2). Details: docs/WSL2_SETUP.md.
#
#   bash scripts/workstation.sh setup      install the environment and the two frozen input files
#   bash scripts/workstation.sh check      frozen inputs and golden hashes on this computer            (~5 min)
#   bash scripts/workstation.sh timing     7-day timing checkpoint, all arms, timing draw only         (1-2 h)
#   bash scripts/workstation.sh run        production runs; refuses before the freeze; continues after a stop
#   bash scripts/workstation.sh status     runs done and left, estimated hours; no outcomes
#   bash scripts/workstation.sh analyse    the frozen analysis; refuses before the freeze or if runs are missing
#
# Everything it writes outside the repository lies in $CVV_HOME (default ~/cvvbench). It changes no shell profile.
# Options: WORKERS=<n> (run), CVV_TIMING_ARGS="--days 1 --repeats 1" (a short trial of `timing`).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PATH="$HOME/.local/bin:$PATH"
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
HOME_DIR="${CVV_HOME:-$HOME/cvvbench}"
export CVVBENCH_DATA="$HOME_DIR/data" CVVBENCH_NO_FALLBACK=1
TIMING="$HOME_DIR/timing" RESULTS="$HOME_DIR/results"
UV_VERSION=0.11.32
say()  { printf '\n== %s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
py()   { uv run --frozen python "$@"; }
downloads() { ls -d /mnt/c/Users/*/Downloads 2>/dev/null || true; }

need_setup() { command -v uv >/dev/null && [ -d .venv ] && [ -f "$CVVBENCH_DATA/VMV_mvr_x2.npy" ] || stop "run first: bash scripts/workstation.sh setup"; }

find_input() {   # $1 = file name, $2 = SHA-256: prints the first copy with the right bytes
  local d f
  while IFS= read -r d; do
    for f in "$d/${1%.npy}"*.npy; do
      [ -f "$f" ] && [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$2" ] && { printf '%s\n' "$f"; return 0; }
    done
  done < <(printf '%s\n' "$CVVBENCH_DATA" "$HOME" "$PWD" "$PWD/AGENT_REPORTS/phase3/pilot_code/a5p3_v2"; downloads)
  return 1
}

cmd_setup() {
  [ "$(uname -s)" = Linux ] || stop "run this inside Ubuntu (WSL2), not in PowerShell"
  case "$PWD" in /mnt/*) stop "clone the repository into the Linux home folder (cd ~), not under /mnt";; esac
  command -v curl >/dev/null || stop "curl is missing: sudo apt-get install -y curl"
  if ! command -v uv >/dev/null || [ "$(uv --version | cut -d' ' -f2)" != "$UV_VERSION" ]; then
    say "installing uv $UV_VERSION"; curl -LsSf "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/uv-installer.sh" | sh; hash -r
  fi
  say "Python 3.13 and the pinned packages"; uv python install 3.13; uv sync --frozen
  say "frozen input files"; mkdir -p "$CVVBENCH_DATA"
  local name sha src tmp; tmp="$(mktemp -d)"
  while read -r name sha; do
    if src="$(find_input "$name" "$sha")"; then
      cp "$src" "$tmp/$name"; py scripts/build_inputs.py --install "$tmp/$name" </dev/null
    elif [ -f "configs/feeders/${name%.npy}.low24.bin" ]; then
      say "$name: calculated on this computer (about 1 min)"; py scripts/build_inputs.py --restore "$name" </dev/null \
        || stop "$name could not be restored. Save the file in the Windows Downloads folder and run setup again."
    else
      stop "$name not found with the declared SHA-256. Save it in the Windows Downloads folder and run setup again."
    fi
  done <<LIST
VC612.npy dc5fb111b50364fc25c777462c2e213911d21121a791fb79029dc6029211cde4
VMV_mvr_x2.npy b808ea2dcaf7840243a92c78443b6a7fba62101bbf2ca8c0520a19f8a095f7b3
LIST
  rm -rf "$tmp"
  say "setup complete. Next: bash scripts/workstation.sh check"
}

cmd_check() {
  need_setup
  say "frozen inputs"; py scripts/build_inputs.py --out "$HOME_DIR/check" || stop "the inputs do not match; send this output"
  say "golden hashes and core tests"
  uv run --frozen pytest -q -p no:cacheprovider -m "not slow" tests/test_golden.py tests/test_golden_tolerance.py tests/test_env.py tests/test_data.py \
    tests/test_ac_solver.py tests/test_projection.py tests/test_runner.py tests/test_equal_start.py \
    tests/test_osc_runner.py tests/test_probe.py \
    || stop "a test failed; start no run and send this output"
  say "CHECK PASSED. Next: bash scripts/workstation.sh timing"
}

host_info() {
  echo "commit $(git rev-parse HEAD)  changed files: $(git status --porcelain | wc -l)"
  lscpu | grep -E '^(Model name|CPU\(s\)|Thread|Core|Socket)' || true
  echo "physical cores seen: $(cores)"; grep -E '^(MemTotal|MemAvailable)' /proc/meminfo
  df -h --output=size,avail "$HOME_DIR"
}
cores() { lscpu -p=Core,Socket | grep -v '^#' | sort -u | wc -l; }

cmd_timing() {
  need_setup
  [ -e "$TIMING/checkpoint.json" ] && stop "$TIMING already holds a finished timing; move it away to repeat"
  mkdir -p "$TIMING"; host_info | tee "$TIMING/host.txt"
  say "timing; please use the computer for nothing else until it ends"
  # shellcheck disable=SC2086
  py scripts/run_timing.py --out "$TIMING" --repeats 3 --days 7 --include-learning --hp-json configs/timing_hp.json \
     --cores "$(cores)" ${CVV_TIMING_ARGS:-} 2>&1 | tee "$TIMING/timing.log"
  local z="$HOME_DIR/cvvbench-timing.tar.gz" d
  tar -C "$TIMING" -czf "$z" host.txt timing.log timing.json projection_decision.json checkpoint.json
  for d in $(downloads); do cp "$z" "$d/" 2>/dev/null && z="$d/cvvbench-timing.tar.gz"; done
  say "TIMING COMPLETE. Send this file back: $z"
}

cmd_run() {
  need_setup
  [ -f prereg/SHA256SUMS ] || stop "the plan is not frozen yet; production runs are not allowed"
  local w="${WORKERS:-}"
  [ -n "$w" ] || w="$(py -c "import json;print(json.load(open('$TIMING/checkpoint.json'))['workers']['workers'])")" || stop "no timing result; set WORKERS=<n>"
  if [ -z "${CVV_CHECKED:-}" ]; then      # once per start, in the foreground (not again inside tmux)
    say "post-freeze golden check (vm_flag, v_int, cost, metrics against the reference)"
    py scripts/make_golden.py --post-freeze-check --out "$HOME_DIR/postfreeze_check.json" \
      || stop "the post-freeze golden check failed; start no run and send $HOME_DIR/postfreeze_check.json"
  fi
  if [ -z "${TMUX:-}" ] && command -v tmux >/dev/null; then
    tmux has-session -t cvv 2>/dev/null && stop "already running; watch it with: tmux attach -t cvv"
    tmux new-session -d -s cvv "CVV_CHECKED=1 WORKERS=$w CVV_HOME='$HOME_DIR' bash scripts/workstation.sh run; exec bash"
    say "started with $w workers in the background. Watch: tmux attach -t cvv   (leave with Ctrl-b, then d)"
  else
    py scripts/launch.py "$RESULTS" --workers "$w"
  fi
}
cmd_status()  { need_setup; [ -f prereg/run_matrix.yaml ] || stop "the plan is not frozen yet; there are no production runs"; py scripts/launch.py "$RESULTS" --status; }
cmd_analyse() {
  need_setup
  # analyse.py takes the wall time per tick from <results>/timing/timing.json
  if [ -d "$RESULTS" ] && [ -f "$TIMING/timing.json" ]; then mkdir -p "$RESULTS/timing"; cp "$TIMING/timing.json" "$RESULTS/timing/"; fi
  local name z d
  name="analysis-$(date +%Y%m%d-%H%M)"; z="$HOME_DIR/$name.tar.gz"
  py scripts/analyse.py "$RESULTS" --out "$HOME_DIR/$name" || stop "the analysis stopped; send the output above"
  tar -C "$HOME_DIR" -czf "$z" "$name"
  for d in $(downloads); do cp "$z" "$d/" 2>/dev/null && z="$d/$name.tar.gz"; done
  say "ANALYSIS COMPLETE. Send this file back: $z"
}

case "${1:-}" in
  setup|check|timing|run|status|analyse) "cmd_$1" ;;
  *) sed -n '2,13p' "$0"; exit 2 ;;
esac
