#!/usr/bin/env bash
# Checks after the confirmatory run, on the 33-bus feeder and on VALIDATION weeks only. Nothing here changes the confirmatory result.
#   bash scripts/commloss_extra.sh            start it again after an interruption: what is finished is kept
# 1. measure: fixed rules with wrong voltage readings and late commands (exploratory)
# 2. restarts: twice as many starting points for the proposed rule and the strongest baseline (plan section 9)
# 3. nocap: the slope limit removed for every fitted rule (plan section 9); such a rule is never a claimed method
# Settings (environment): DEVICE (cuda), JOBS (3 parts at a time), SETS ("measure restarts nocap"), TASKS, TAG (full), STEPS (600), RESTARTS (6),
#           FREE (rules fitted without the slope limit)
cd "$(dirname "$0")/.." || exit 1
DEV=${DEVICE:-cuda}; J=${JOBS:-3}; TAG=${TAG:-full}; STEPS=${STEPS:-600}; RS=${RESTARTS:-6}
FREE=${FREE:-aware_sharp switch_setpoint affdz_local switch_local aware setpoint_droop hold_timeout droop_shared droop_local affine_local
  aware_noage aware_nodrift aware_nocommand aware_noanchor aware_sharp_nodrift aware_sharp_noanchor}
export PYTHONPATH=src PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1
set -o pipefail
PY=""
for p in .venv/bin/python ../.venv/bin/python ../*/.venv/bin/python; do
  if [ -x "$p" ] && "$p" -c "import sys, torch; sys.exit('$DEV' == 'cuda' and not torch.cuda.is_available())" 2>/dev/null; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "STOP: no Python with PyTorch found for device $DEV"; exit 1; }
run() { echo "== $(date '+%d %b %H:%M') $*"; "$PY" "$@" || { echo "STOP: failed at: $*"; exit 1; }; }
part() {   # set, task, PV scale
  case $1 in
    measure) run scripts/commloss_extra.py --task "$2" --pv "$3" --tag "$TAG" --device "$DEV" $EXTRA ;;
    restarts) A=(--tag "${TAG}_r$((2 * RS))" --task "$2" --pv "$3" --add --device "$DEV" --methods switch_setpoint aware_sharp)
      run scripts/commloss_run.py train "${A[@]}" --steps "$STEPS" --restarts "$((2 * RS))" --pool 100
      run scripts/commloss_run.py rollout "${A[@]}" --no-stress $EXTRA ;;
    nocap) A=(--tag "${TAG}_nocap" --task "$2" --pv "$3" --add --device "$DEV" --cap 1000 --methods $FREE)
      run scripts/commloss_run.py train "${A[@]}" --steps "$STEPS" --restarts "$RS" --pool 100
      run scripts/commloss_run.py rollout "${A[@]}" --no-stress $EXTRA ;;
  esac
  echo "== PART FINISHED"
}
bad=0
for set in ${SETS:-measure restarts nocap}; do
  pids=(); names=()
  for task in ${TASKS:-pcc0 loss pccreq}; do
    for pv in 1 1.5; do
      while [ "$(jobs -rp | wc -l)" -ge "$J" ]; do sleep 1; done
      (part "$set" "$task" "$pv" 2>&1 | sed -u "s/^/[$set $task $pv] /") & pids+=($!); names+=("$set $task $pv")
    done
  done
  for i in "${!pids[@]}"; do wait "${pids[$i]}" || { echo "STOP: part ${names[$i]} failed"; bad=1; }; done
done
for t in meter05 meter10 late "r$((2 * RS))" nocap; do
  [ -d "results/commloss/${TAG}_$t" ] && { "$PY" scripts/commloss_export.py "${TAG}_$t" val || bad=1; }
done
"$PY" scripts/commloss_export.py "$TAG" val || bad=1
[ "$bad" = 0 ] || { echo "== NOT COMPLETE: see the STOP lines above, then start this script again"; exit 1; }
echo "== EXTRA CHECKS DONE"
