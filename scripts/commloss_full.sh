#!/usr/bin/env bash
# Development run of the intermittent-communication study: three tasks times two PV scales = six parts. Reads training
# and validation weeks only. Start it again after an interruption: what is finished is kept (--add).
#   bash scripts/commloss_full.sh [tag] [evaluation seeds]      default: full 1
# Settings (environment): FEEDER (case33bw), DEVICE (cuda), TASKS, JOBS (parts at a time), TRAIN_DEVICE (measured), OMP_NUM_THREADS.
cd "$(dirname "$0")/.." || exit 1
TAG=${1:-full}; SEEDS=${2:-1}; DEV=${DEVICE:-cuda}
FEEDER=${FEEDER:-case33bw}
export PYTHONPATH=src PYTHONUNBUFFERED=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
set -o pipefail
PY=""
for p in .venv/bin/python ../.venv/bin/python ../*/.venv/bin/python; do
  if [ -x "$p" ] && "$p" -c "import sys, torch; sys.exit('$DEV' == 'cuda' and not torch.cuda.is_available())" 2>/dev/null; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "STOP: no Python with PyTorch found for device $DEV"; exit 1; }
run() { echo "== $(date '+%d %b %H:%M') $*"; "$PY" scripts/commloss_run.py "$@" --feeder "$FEEDER" || { echo "STOP: failed at: $*"; exit 1; }; }
CERT=results/commloss_certificate.json; [ "$FEEDER" = case33bw ] || CERT=results/commloss_certificate_$FEEDER.json
[ -s "$CERT" ] || run certificate

# Quick check of every step, once per code version, so that an error shows in minutes and not after hours. It also times
# the training on both devices: the matrices are small, and one or two processor cores can be as fast as a GPU.
CHK=chk_${FEEDER}_$(cat src/cvvbench/commloss/*.py scripts/commloss_run.py | sha256sum | cut -c1-8)
C=results/commloss/$CHK
if [ ! -s "$C/pccreq/report_val.md" ]; then
  Q=(--task pccreq --pv 1.5 --methods hold switch_setpoint aware)
  T=(--steps 40 --restarts 1 --pool 4)
  run train --tag "$CHK" --device "$DEV" "${Q[@]}" "${T[@]}"
  [ "$DEV" = cpu ] || run train --tag "${CHK}_cpu" --device cpu "${Q[@]}" "${T[@]}"
  run static --tag "$CHK" --device "$DEV" "${Q[@]}" --n-static 50
  run rollout --tag "$CHK" --device "$DEV" "${Q[@]}" --weeks 1
  run report --tag "$CHK" --device "$DEV" "${Q[@]}"
  echo "== quick check passed"
fi
# Six processes train on the processor side by side; a GPU is shared by three. So the processor wins below twice the GPU's time.
TD=${TRAIN_DEVICE:-$("$PY" - "$C" "$DEV" <<'PYEOF'
import json, sys
c, dev = sys.argv[1:]
def sec(d):
    return sum(m["wall_time"] for m in json.load(open(d + "/pccreq/pv1.5/train.json"))["methods"].values() if m["n_params"])
if dev == "cpu":
    print("cpu")
else:
    g, p = sec(c), sec(c + "_cpu")
    print(f"training time of the check: {dev} {g:.0f} s, processor {p:.0f} s", file=sys.stderr)
    print("cpu" if p < 2 * g else dev)
PYEOF
)} || { echo "STOP: could not read the timing in $C"; exit 1; }
[ "$TD" = cpu ] && J=6 || J=3
J=${JOBS:-$J}
echo "== full run starts: training on $TD, $J parts at a time"

part() {   # task, PV scale
  A=(--tag "$TAG" --task "$1" --pv "$2" --add)
  run train "${A[@]}" --device "$TD" --steps 600 --restarts 6 --pool 100
  run static "${A[@]}" --device "$DEV"
  run rollout "${A[@]}" --device "$DEV" --eval-seeds "$SEEDS"
  echo "== PART FINISHED"
}
pids=(); names=(); failed=0
for task in ${TASKS:-pccreq pcc0 loss}; do
  for pv in 1.5 1; do
    while [ "$(jobs -rp | wc -l)" -ge "$J" ]; do sleep 1; done
    (part "$task" "$pv" 2>&1 | sed -u "s/^/[$task $pv] /") & pids+=($!); names+=("$task $pv")
  done
done
for i in "${!pids[@]}"; do wait "${pids[$i]}" || { echo "STOP: part ${names[$i]} failed"; failed=1; }; done
if [ "$failed" = 1 ]; then echo "== NOT COMPLETE: see the STOP lines above, then start this script again"; exit 1; fi
for task in ${TASKS:-pccreq pcc0 loss}; do run report --tag "$TAG" --task "$task" --eval-seeds "$SEEDS"; done
"$PY" scripts/commloss_summary.py "$TAG" | tee "results/commloss/$TAG/summary.txt"
echo "== ALL DONE"
