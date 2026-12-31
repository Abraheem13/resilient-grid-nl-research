#!/usr/bin/env bash
# Development run of the intermittent-communication study: all tasks, both PV scales. Reads training and validation
# weeks only. Start it again after an interruption: what is finished is kept (--add).
#   bash scripts/commloss_full.sh [tag] [evaluation seeds]      default: full 1
cd "$(dirname "$0")/.." || exit 1
TAG=${1:-full}; SEEDS=${2:-1}; DEV=${DEVICE:-cuda}
export PYTHONPATH=src PYTHONUNBUFFERED=1
PY=""
for p in .venv/bin/python ../.venv/bin/python; do
  if [ -x "$p" ] && "$p" -c "import sys, torch; sys.exit('$DEV' == 'cuda' and not torch.cuda.is_available())" 2>/dev/null; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "STOP: no Python with PyTorch found for device $DEV"; exit 1; }
run() { echo "== $(date '+%d %b %H:%M') $*"; "$PY" scripts/commloss_run.py "$@" || { echo "STOP: failed at: $*"; exit 1; }; }
[ -s results/commloss_certificate.json ] || run certificate
for task in ${TASKS:-pccreq pcc0 loss}; do
  for pv in 1.5 1; do
    A=(--tag "$TAG" --task "$task" --pv "$pv" --device "$DEV" --add)
    run train "${A[@]}" --steps 600 --restarts 6 --pool 100
    run static "${A[@]}"
    run rollout "${A[@]}" --eval-seeds "$SEEDS"
  done
  run report --tag "$TAG" --task "$task" --eval-seeds "$SEEDS"
  echo "== TASK $task FINISHED"
done
echo "== ALL DONE"
