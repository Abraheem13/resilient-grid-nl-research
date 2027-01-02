#!/usr/bin/env bash
# After the confirmatory run: put its reports, the lock and the run log on a branch of their own at GitHub.
#   bash scripts/commloss_publish.sh          needs a GitHub login: gh auth login -h github.com -p https -w
# Copies reports only: no profile data, no trained files. Changes no result. Can be started again.
cd "$(dirname "$0")/.." || exit 1
R=results/commloss/full; OUT=confirmatory/commloss; BRANCH=${BRANCH:-confirm-results}
stop() { echo "STOP: $*"; exit 1; }
FILES=("$R/paper_test.json" "$R/summary_test.txt" "$R/report_test.md" "$R/pcc0/report_test.md" "$R/pccreq/report_test.md")
for f in "${FILES[@]}" prereg/commloss_lock.json prereg/commloss_confirm_log.jsonl; do [ -s "$f" ] || stop "missing: $f"; done
mkdir -p "$OUT" || exit 1
cp "$R/paper_test.json" "$R/summary_test.txt" "$OUT/" && cp "$R/report_test.md" "$OUT/report_loss.md" \
  && cp "$R/pcc0/report_test.md" "$OUT/report_pcc0.md" && cp "$R/pccreq/report_test.md" "$OUT/report_pccreq.md" || stop "copy failed"
# The repository is public: refuse anything that looks like a personal path, an address or a key.
if grep -lEi '/mnt/c/|[a-z]:\\\\?users|/home/[a-z]|[a-z0-9._-]+@[a-z0-9-]+\.[a-z]{2,}|gh[pousr]_[a-z0-9]{20}' "$OUT"/* prereg/commloss_lock.json prereg/commloss_confirm_log.jsonl; then
  stop "the file(s) above hold something personal; nothing was sent"
fi
git add "$OUT" prereg/commloss_lock.json prereg/commloss_confirm_log.jsonl || exit 1
if ! git diff --cached --quiet; then
  git -c user.name=Abraheem13 -c user.email=Abraheem13@users.noreply.github.com commit -q \
    -m "Confirmatory run: reports, lock and run log from the workstation" || stop "commit failed"
fi
git -c credential.helper= -c credential.helper='!gh auth git-credential' push -q origin "HEAD:refs/heads/$BRANCH" || stop "push failed; is the GitHub login done?"
echo "== SENT to branch $BRANCH: $(git rev-parse --short HEAD)"; git show --stat --format= HEAD | tail -n 9
