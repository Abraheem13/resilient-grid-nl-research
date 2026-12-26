"""Write prereg/SHA256SUMS: the freeze (A1 §A17 C-1, C-5; A10 F-6; FR D-027 §5). DRY RUN BY DEFAULT.

Without --write nothing is written: the checks run and the manifest that would be written is printed.
The tree frozen is the one of the imported cvvbench package (manifest.ROOT); test it on a TEMPORARY copy only
(PYTHONPATH=<copy>/src python <copy>/scripts/freeze.py ...). Owner A8; only the orchestrator runs it with --write.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys

import yaml

import cvvbench  # noqa: F401  (pins)
from cvvbench.data import seeds
from cvvbench.runner import manifest

# Every thresholds.yaml null that must be filled before the freeze (header of thresholds.yaml); one more null,
# budget.escalation.ceiling_cpu_h, stays null by rule (D-025 §3).
FILLS = ("seeds.root_entropy", "seeds.g2_ho_holdout_seed", "statistics.analysis_entropy",
         "tuning.schedules_document_sha256", "budget.expected_core_cpu_h.checkpoint", "budget.wall_time_h_checkpoint",
         "budget.ladder_step_applied")
REQUIRED_FILES = ("preregistration.md", "thresholds.yaml", "run_matrix.yaml")

AMENDMENT = """\
A post-freeze bug fix is an amendment (FR D-027 §5; plan §A14), in this order:
  1. STOP all non-timing runs.
  2. DEMONSTRATE the bug with a failing test written before the fix, on synthetic or timing-draw data only.
     No outcome field is read to decide whether, or how, to fix it.
  3. REVIEW: A8 and A5 review the fix, FR approves it. Log it as amendment n with the old and new SHA-256
     (code tree and files), the reason and the diff hash; then issue a new SHA256SUMS with
     `freeze.py --write --amend n --reason "..."` (the old manifest is kept as SHA256SUMS.amendment<n-1>).
  4. RE-RUN every affected run, all arms of the affected cells, so CRN pairing is kept. A contrast never mixes
     pre-fix and post-fix runs (the loader refuses runs whose code_tree_sha256 is not the frozen one).
  5. If outcomes had been viewed, label the amendment "post-results" and report both versions.
  6. DISCLOSE it in Methods and Tab. S5.
Until a new SHA256SUMS is issued, run_one refuses every non-timing draw on changed code (manifest.check_code), and
only draw ids listed in thresholds.yaml (plus the audit branch) can run (seeds.check_listed).
"""


def _get(doc, path):
    cur = doc
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return KeyError
        cur = cur[k]
    return cur


def checks(prereg) -> list:
    """Problems that forbid the freeze (empty list = may freeze)."""
    bad = []
    for f in REQUIRED_FILES:
        if not (prereg / f).exists():
            bad.append(f"missing prereg/{f}")
    if (prereg / "thresholds.yaml").exists():
        th = yaml.safe_load((prereg / "thresholds.yaml").read_text())
        if th.get("status") != "frozen":
            bad.append(f"thresholds.yaml status is {th.get('status')!r}, not 'frozen'")
        for p in FILLS:
            v = _get(th, p)
            if v is KeyError:
                bad.append(f"thresholds.yaml has no key {p}")
            elif v is None:
                bad.append(f"thresholds.yaml {p} is null (placeholder)")
        r = _get(th, "seeds.root_entropy")
        if r not in (None, KeyError) and int(r) == seeds.ROOT_TIMING:
            bad.append("seeds.root_entropy equals the timing entropy")
        if r not in (None, KeyError) and r == _get(th, "statistics.analysis_entropy"):
            bad.append("analysis_entropy equals root_entropy")
    if (prereg / "run_matrix.yaml").exists():
        rm = yaml.safe_load((prereg / "run_matrix.yaml").read_text())
        if rm.get("projection") == "PENDING_CHECKPOINT":
            bad.append("run_matrix.yaml is a draft (projection PENDING_CHECKPOINT)")
        try:
            from cvvbench.runner import matrix
            matrix._check_ladder(rm.get("ladder"))
        except ValueError as e:
            bad.append(f"run_matrix.yaml ladder: {e}")
    return bad


GIT_TREES = ("src", "configs", "scripts", "prereg", "pyproject.toml", "uv.lock")


def git_state(root) -> tuple[str | None, list]:
    """(commit id, problems). D-028 A8 item 2: the code-tree hash covers every file under src/, configs/, scripts/
    (untracked and ignored ones too), so the freeze needs a clean checkout: no modified, staged, untracked or
    ignored file there (bytecode excepted, which the hash skips), else another checkout could never match."""
    def git(*a):
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True)
    r = git("rev-parse", "HEAD")
    if r.returncode != 0:
        return None, [f"not a git checkout with a commit ({r.stderr.strip()[:120]})"]
    st = git("status", "--porcelain", "--ignored", "--untracked-files=all", "--", *GIT_TREES)
    if st.returncode != 0:
        return r.stdout.strip(), [f"git status failed: {st.stderr.strip()[:120]}"]
    dirty = [l for l in st.stdout.splitlines() if l.strip() and "__pycache__" not in l and not l.endswith(".pyc")
             and "prereg/SHA256SUMS" not in l and "prereg/.SHA256SUMS" not in l]   # the freeze's own output
    return r.stdout.strip(), [f"git: {l}" for l in dirty]


def sums_text(prereg) -> str:
    files = sorted(p for p in prereg.iterdir() if p.is_file() and not p.name.startswith("SHA256SUMS"))
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  prereg/{p.name}" for p in files]
    lines.append(f"{manifest.code_tree_sha()}  {manifest.CODE_TREE_KEY}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, epilog=AMENDMENT, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="really write prereg/SHA256SUMS (default: dry run)")
    ap.add_argument("--amend", type=int, default=None, help="amendment number n >= 1 (an existing SHA256SUMS is kept)")
    ap.add_argument("--reason", default="", help="amendment reason (required with --amend)")
    a = ap.parse_args(argv)
    prereg = manifest.PREREG; sums = prereg / "SHA256SUMS"
    print(f"tree: {manifest.ROOT}")
    bad = checks(prereg)
    if sums.exists() and a.amend is None:
        bad.append("prereg/SHA256SUMS exists: a new one is an amendment (--amend n --reason ...)")
    if a.amend is not None and (a.amend < 1 or not a.reason.strip()):
        bad.append("--amend needs n >= 1 and a --reason")
    if a.amend is not None and not sums.exists():
        bad.append("--amend given but no SHA256SUMS to amend")
    commit, dirty = git_state(manifest.ROOT)
    bad += dirty
    text = f"# commit {commit}\n" + sums_text(prereg)
    print("SHA256SUMS that would be written:\n" + text, end="")
    if bad:
        print("REFUSED:\n  " + "\n  ".join(bad))
        return 2
    if not a.write:
        print("DRY RUN: nothing written (add --write)")
        return 0
    if a.amend is not None:
        old = prereg / f"SHA256SUMS.amendment{a.amend - 1}"
        if old.exists():
            print(f"REFUSED: {old.name} exists"); return 2
        sums.replace(old)
        text = f"# amendment {a.amend}: {a.reason.strip()}\n" + text
    tmp = prereg / ".SHA256SUMS.tmp"; tmp.write_text(text, encoding="utf-8", newline="\n"); tmp.replace(sums)
    print(f"WROTE {sums}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
