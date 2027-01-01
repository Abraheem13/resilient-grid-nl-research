#!/usr/bin/env bash
# Confirmatory run on the test weeks: locks the study once, then runs each step once (plan section 13). Start it again
# after an interruption: finished parts are skipped, a part that was cut off continues. Whatever it shows is the result.
#   bash scripts/commloss_confirm.sh [tag]              default: full
#   CHECK=1 bash scripts/commloss_confirm.sh [tag]      lists what is still open, writes nothing, reads no test week
# Settings (environment): FEEDER (case33bw), DEVICE (cuda), JOBS (parts at a time, 6), OMP_NUM_THREADS.
cd "$(dirname "$0")/.." || exit 1
TAG=${1:-full}; DEV=${DEVICE:-cuda}; J=${JOBS:-6}
FEEDER=${FEEDER:-case33bw}
if [ "$FEEDER" = case33bw ]; then PRE=prereg/commloss; else PRE=prereg/commloss_$FEEDER; fi
export PYTHONPATH=src PRE PYTHONUNBUFFERED=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
set -o pipefail
PY=""
for p in .venv/bin/python ../.venv/bin/python ../*/.venv/bin/python; do
  if [ -x "$p" ] && "$p" -c "import sys, torch; sys.exit('$DEV' == 'cuda' and not torch.cuda.is_available())" 2>/dev/null; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "STOP: no Python with PyTorch found for device $DEV"; exit 1; }
get() { "$PY" -c "import json; v = json.load(open('$PRE'+'_analysis.json'))['$1']; print(*v if isinstance(v, list) else [v or 1])"; }
SEEDS=$(get eval_seeds); TASKS=$(get primary_tasks)
if [ -n "${CHECK:-}" ]; then "$PY" scripts/commloss_run.py lock --check --feeder "$FEEDER" --tag "$TAG" --eval-seeds "$SEEDS"; exit; fi
if [ ! -s "${PRE}_lock.json" ]; then
  "$PY" scripts/commloss_run.py lock --feeder "$FEEDER" --tag "$TAG" --eval-seeds "$SEEDS" || { echo "STOP: not locked, no test week was read"; exit 1; }
fi
echo "== LOCK $("$PY" -c "import json; d = json.load(open('${PRE}_lock.json')); print(d['total'], d['locked_at'], d['commit'])")"

finished() {   # all steps of a part are in the log under this lock: kind (static or rollout), task, PV scale
  "$PY" - "$@" "$SEEDS" <<'PYEOF'
import json, os, pathlib, sys
pre = os.environ["PRE"]
kind, task, pv, seeds = sys.argv[1:]
lock = json.load(open(pre + "_lock.json"))["total"]
log = pathlib.Path(pre + "_confirm_log.jsonl")
rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()] if log.exists() else []
done = {r["step"] for r in rows if r["event"] == "finished" and r["lock"] == lock}
want = ["static"] if kind == "static" else [f"{c}/s{s}" for s in range(int(seeds)) for c in ("main", "stress", "common")]
sys.exit(not all(f"{task}/pv{float(pv):g}/{w}" in done for w in want))
PYEOF
}
part() {   # task, PV scale
  for kind in static rollout; do
    if finished "$kind" "$1" "$2"; then echo "== $kind already finished"; continue; fi
    echo "== $(date '+%d %b %H:%M') $kind"
    "$PY" scripts/commloss_run.py "$kind" --feeder "$FEEDER" --tag "$TAG" --task "$1" --pv "$2" --device "$DEV" --eval-seeds "$SEEDS" --confirm \
      || { echo "STOP: failed at: $kind $1 $2"; exit 1; }
  done
  echo "== PART FINISHED"
}
pids=(); names=(); failed=0
for task in $TASKS; do
  for pv in 1.5 1; do
    while [ "$(jobs -rp | wc -l)" -ge "$J" ]; do sleep 1; done
    (part "$task" "$pv" 2>&1 | sed -u "s/^/[$task $pv] /") & pids+=($!); names+=("$task $pv")
  done
done
for i in "${!pids[@]}"; do wait "${pids[$i]}" || { echo "STOP: part ${names[$i]} failed"; failed=1; }; done
if [ "$failed" = 1 ]; then echo "== NOT COMPLETE: see the STOP lines above, then start this script again"; exit 1; fi
for task in $TASKS; do
  "$PY" scripts/commloss_run.py report --feeder "$FEEDER" --tag "$TAG" --task "$task" --eval-seeds "$SEEDS" --confirm || { echo "STOP: report $task"; exit 1; }
done
"$PY" scripts/commloss_summary.py "$TAG" test | tee "results/commloss/$TAG/summary_test.txt"
echo "== CONFIRMATORY RUN DONE"
