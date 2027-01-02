#!/usr/bin/env bash
# Put the results of scripts/commloss_extra.sh (validation weeks, exploratory) on a branch of their own at GitHub.
#   bash scripts/commloss_extra_publish.sh    needs a GitHub login: gh auth login -h github.com -p https -w
# Copies summaries and the lists of fitting costs only: no profile data, no trained files. Can be started again.
cd "$(dirname "$0")/.." || exit 1
OUT=exploratory/commloss_extra; BRANCH=${BRANCH:-extra-results}; TAG=${TAG:-full}
stop() { echo "STOP: $*"; exit 1; }
mkdir -p "$OUT" || exit 1
n=0
for t in "$TAG" "${TAG}"_{meter05,meter10,late,r12,nocap}; do
  d=results/commloss/$t
  [ -s "$d/paper_val.json" ] || { echo "not there yet: $t"; continue; }
  cp "$d/paper_val.json" "$OUT/$t.json" || stop "copy failed"; n=$((n + 1))
  for task in loss pcc0 pccreq; do for pv in 1 1.5; do
    f=$d/$([ "$task" = loss ] || echo "$task/")pv$pv/train.json
    [ -s "$f" ] && { cp "$f" "$OUT/${t}_${task}_pv${pv}_train.json" || stop "copy failed"; }
  done; done
done
[ "$n" -gt 1 ] || stop "no results of the extra checks found"
# The repository is public: refuse anything that looks like a personal path, an address or a key.
if grep -lEi '/mnt/c/|[a-z]:\\\\?users|/home/[a-z]|[a-z0-9._-]+@[a-z0-9-]+\.[a-z]{2,}|gh[pousr]_[a-z0-9]{20}' "$OUT"/*; then
  stop "the file(s) above hold something personal; nothing was sent"
fi
git add "$OUT" || exit 1
if ! git diff --cached --quiet; then
  git -c user.name=Abraheem13 -c user.email=Abraheem13@users.noreply.github.com commit -q \
    -m "Extra checks on validation weeks: results from the workstation" || stop "commit failed"
fi
git -c credential.helper= -c credential.helper='!gh auth git-credential' push -q origin "HEAD:refs/heads/$BRANCH" || stop "push failed; is the GitHub login done?"
echo "== SENT to branch $BRANCH: $(git rev-parse --short HEAD), $n result sets"
