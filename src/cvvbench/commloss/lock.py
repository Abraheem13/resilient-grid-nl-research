"""Lock of the intermittent-communication study and the one-time rule for its test weeks (plan sections 5 and 13).

* `problems(...)` lists everything that stands in the way of a lock: open slots, open decisions, missing or unfinished
  training, stored results that touch a test week, uncommitted changes.
* `write(...)` hashes the plan, the design, all code the study runs through, the tests, the feeder files, the package
  versions, the certificate and every trained parameter file, together with the settings of the confirmatory run.
* `check(...)` refuses when any of these differs from the record, or when the run is started with other settings.
* `begin` / `finish` keep a log of every confirmatory step. A finished step cannot be run again under the same lock. A
  step that was started and never finished (power cut, crash) may be started again; every attempt stays in the log.

This is a guard against mistakes and a record for the reader, not a protection against intent: the log is a text file.
No torch import here.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import platform
import re
import subprocess
import time

import numpy as np

LOCK_FILE = "prereg/commloss_lock.json"
LOG_FILE = "prereg/commloss_confirm_log.jsonl"
CERT_FILE = "results/commloss_certificate.json"
PLAN = "prereg/commloss_plan.md"
SETTINGS = "prereg/commloss_analysis.json"
FILES_COMMON = ("docs/COMMLOSS_DESIGN.md", "docs/COMMLOSS_STABILITY.md", "scripts/commloss_run.py",
                "pyproject.toml", "uv.lock", "src/cvvbench/__init__.py")
FILES = (PLAN, SETTINGS, *FILES_COMMON)
GLOBS = ("src/cvvbench/commloss/*.py", "src/cvvbench/grid/*.py", "src/cvvbench/plants/*.py", "src/cvvbench/data/*.py",
         "tests/test_commloss_*.py", "configs/feeders/*")
PACKAGES = ("torch", "numpy", "scipy", "pandapower", "simbench")
RUN_KEYS = ("tag", "feeder", "pv", "methods", "seed", "noise_seed", "eval_seeds", "n_static", "cap", "weeks", "no_stress")


def use(feeder: str) -> None:
    """Point the module to the plan, the decisions, the certificate, the lock and the log of one feeder. The second feeder
    is an extension with its own note and its own lock; the files of the first study stay as they are."""
    global LOCK_FILE, LOG_FILE, CERT_FILE, PLAN, SETTINGS, FILES
    if feeder == "case33bw":
        stem, LOCK_FILE, LOG_FILE = "", "prereg/commloss_lock.json", "prereg/commloss_confirm_log.jsonl"
        PLAN, SETTINGS, CERT_FILE = "prereg/commloss_plan.md", "prereg/commloss_analysis.json", "results/commloss_certificate.json"
    else:
        stem = f"prereg/commloss_{feeder}"
        LOCK_FILE, LOG_FILE, PLAN = f"{stem}_lock.json", f"{stem}_confirm_log.jsonl", f"{stem}_note.md"
        SETTINGS, CERT_FILE = f"{stem}_analysis.json", f"results/commloss_certificate_{feeder}.json"
    FILES = (PLAN, SETTINGS, *(("prereg/commloss_plan.md",) if stem else ()), *FILES_COMMON)


class Refused(SystemExit):
    """Printed as one line and ends the program."""


def sha(path: pathlib.Path) -> str:
    """SHA-256; text files with normalised line ends, so that Windows and Linux agree."""
    b = path.read_bytes()
    if path.suffix not in (".pt", ".npz", ".npy", ".bin"):
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


def total_of(h: dict) -> str:
    return hashlib.sha256(json.dumps(h, sort_keys=True).encode()).hexdigest()


def _rel(root, p) -> str:
    return pathlib.Path(p).relative_to(root).as_posix()


def policy_files(root, run: dict) -> list:
    """Trained parameter files and training summaries of the run, for every task and PV scale (existing or not)."""
    out = []
    for task in run["tasks"]:
        base = pathlib.Path(root) / "results" / "commloss" / run["tag"]
        base = base if task == "loss" else base / task
        for pv in run["pv"]:
            d = base / f"pv{pv:g}"
            out.append(d / "train.json")
            out += [d / "policies" / f"{m}.pt" for m in run["methods"]]
    return out


def tree(root, run: dict) -> dict:
    root = pathlib.Path(root)
    fs = [root / f for f in FILES] + [p for g in GLOBS for p in sorted(root.glob(g)) if p.is_file()]
    fs += [root / CERT_FILE] + policy_files(root, run)
    return {_rel(root, f): sha(f) if f.exists() else "missing" for f in fs}


def versions() -> dict:
    from importlib import metadata
    out = {"python": platform.python_version()}
    for p in PACKAGES:
        try:
            out[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            out[p] = "not installed"
    return out


def _nulls(x, path="") -> list:
    if isinstance(x, dict):
        return [q for k, v in x.items() if not k.startswith("_") for q in _nulls(v, f"{path}{k}.")]
    return [path.rstrip(".")] if x is None else []


def test_weeks_in_results(root, tag: str) -> list:
    """Stored development results of a tag that contain a week of the test split (week % 5 == 4)."""
    bad = []
    for f in sorted((pathlib.Path(root) / "results" / "commloss" / tag).rglob("*.npz")):
        if "_test" in f.name:
            bad.append(_rel(root, f))
            continue
        with np.load(f, allow_pickle=False) as z:
            if "week" in z and (np.asarray(z["week"]) % 5 == 4).any():
                bad.append(_rel(root, f))
    return bad


def git_state(root) -> tuple:
    def g(*a):
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout.strip()
    return g("rev-parse", "HEAD"), [x for x in g("status", "--porcelain").splitlines()
                                    if not x.endswith((LOCK_FILE, LOG_FILE))]


def problems(root, run: dict, settings: dict) -> list:
    """Reasons why the study cannot be locked now (empty list = it can)."""
    root = pathlib.Path(root)
    out = []
    plan = (root / PLAN).read_text(encoding="utf-8")
    slots = sorted(set(re.findall(r"\[SLOT\s+(S-\d+)", plan)), key=lambda s: int(s[2:]))
    if slots:
        out.append("open slots in the plan: " + ", ".join(slots))
    if re.search(r"^\|\s*Status\s*\|.*DRAFT", plan, re.M):
        out.append("the plan still says DRAFT in its status line")
    nul = _nulls({k: v for k, v in settings.items() if k != "smallest_effect"})
    nul += [f"smallest_effect.{q}" for q in _nulls({t: (settings.get("smallest_effect") or {}).get(t)
                                                   for t in run["tasks"]})]
    if nul:
        out.append(f"open decisions in {SETTINGS}: " + ", ".join(nul))
    if settings.get("primary_tasks") and sorted(settings["primary_tasks"]) != sorted(run["tasks"]):
        out.append(f"tasks of the run {sorted(run['tasks'])} differ from primary_tasks {sorted(settings['primary_tasks'])}")
    if settings.get("eval_seeds") and int(settings["eval_seeds"]) != int(run["eval_seeds"]):
        out.append(f"--eval-seeds {run['eval_seeds']} differs from eval_seeds {settings['eval_seeds']} in {SETTINGS}")
    if settings.get("proposed") and settings["proposed"] not in run["methods"]:
        out.append(f"the proposed rule {settings['proposed']} is not among the methods of the run")
    if run.get("cap") is not None or run.get("weeks") or run.get("no_stress"):
        out.append("--cap, --weeks and --no-stress are for development runs only")
    if not (root / CERT_FILE).exists():
        out.append("no certificate file")
    miss = [f for f in policy_files(root, run) if not f.exists()
            and not (f.suffix == ".pt" and f.stem in ("hold", "unity", "default1547"))]
    if miss:
        out.append(f"{len(miss)} trained files missing, for example {_rel(root, miss[0])}")
    bad = test_weeks_in_results(root, run["tag"])
    if bad:
        out.append("stored results contain test weeks: " + ", ".join(bad[:3]))
    head, dirty = git_state(root)
    if dirty:
        out.append(f"{len(dirty)} uncommitted change(s) in the repository, for example {dirty[0].strip()}")
    return out


def read_log(root) -> list:
    f = pathlib.Path(root) / LOG_FILE
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def _append(root, rec: dict) -> None:
    f = pathlib.Path(root) / LOG_FILE
    with f.open("a", encoding="utf-8", newline="\n") as h:
        h.write(json.dumps(rec, sort_keys=True) + "\n")


def write(root, run: dict, amend: str | None = None) -> dict:
    """Write the lock. An existing lock is replaced only as an amendment with a reason; the old record is kept inside
    the new one, and the amendment says whether a confirmatory step had already finished (plan section 14)."""
    root = pathlib.Path(root)
    f = root / LOCK_FILE
    old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    if old is not None and not amend:
        raise Refused("refused: the study is already locked. A change after the lock is an amendment: "
                      "`lock --amend \"reason\"`.")
    files, ver = tree(root, run), versions()
    rec = dict(locked_at=time.strftime("%Y-%m-%d %H:%M:%S"), commit=git_state(root)[0], run=run, versions=ver,
               files=files, total=total_of(dict(files=files, versions=ver, run=run)))
    if old is not None:
        hist = old.pop("history", [])
        rec["amendment"] = amend
        rec["after_results"] = any(e["event"] == "finished" for e in read_log(root))
        rec["changed"] = sorted(k for k in set(files) | set(old["files"]) if files.get(k) != old["files"].get(k))
        rec["history"] = hist + [old]
    f.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec


def check(root, run: dict | None = None, task: str | None = None, part: bool = False) -> dict:
    """The lock record; refuses without a lock, after any change, or with other settings than the locked ones.
    part=True: the run may cover some of the locked PV scales (one process per scale); every step is still logged once."""
    root = pathlib.Path(root)
    f = root / LOCK_FILE
    if not f.exists():
        raise Refused("refused: no lock. Test weeks are read only after `commloss_run.py lock` (plan section 13).")
    rec = json.loads(f.read_text(encoding="utf-8"))
    now = tree(root, rec["run"])
    changed = sorted(k for k in set(now) | set(rec["files"]) if now.get(k) != rec["files"].get(k))
    ver = versions()
    changed += [f"{k} {rec['versions'].get(k)} -> {v}" for k, v in ver.items() if rec["versions"].get(k) != v]
    if changed:
        raise Refused("refused: changed after the lock: " + ", ".join(changed))
    if run is not None:
        diff = [k for k in RUN_KEYS if run.get(k) != rec["run"].get(k)]
        if part and run.get("pv") and set(run["pv"]) <= set(rec["run"]["pv"]):
            diff = [k for k in diff if k != "pv"]
        if diff:
            raise Refused("refused: settings differ from the locked run: " + ", ".join(
                f"{k} = {run.get(k)!r} (locked: {rec['run'].get(k)!r})" for k in diff))
    if task is not None and task not in rec["run"]["tasks"]:
        raise Refused(f"refused: task {task} is not part of the locked run {rec['run']['tasks']}")
    return rec


def finished(root, rec: dict, step: str) -> bool:
    """True when the step has already finished under this lock (a restart after an interruption skips it)."""
    return any(e["event"] == "finished" and e["lock"] == rec["total"] and e["step"] == step for e in read_log(root))


def begin(root, rec: dict, step: str) -> int:
    """Log the start of one confirmatory step. Returns the attempt number; refuses if it has already finished."""
    log = [e for e in read_log(root) if e["lock"] == rec["total"] and e["step"] == step]
    done = [e for e in log if e["event"] == "finished"]
    if done:
        raise Refused(f"refused: {step} was already run on the test weeks ({done[0]['at']}). It is run once.")
    n = 1 + sum(e["event"] == "started" for e in log)
    _append(root, dict(event="started", step=step, attempt=n, at=time.strftime("%Y-%m-%d %H:%M:%S"), lock=rec["total"]))
    return n


def finish(root, rec: dict, step: str, path) -> None:
    _append(root, dict(event="finished", step=step, at=time.strftime("%Y-%m-%d %H:%M:%S"), lock=rec["total"],
                       file=_rel(root, path), sha256=sha(pathlib.Path(path))))


def verify_outputs(root, rec: dict) -> list:
    """Finished confirmatory files that are missing or were changed since they were written."""
    root = pathlib.Path(root)
    return [e["file"] for e in read_log(root) if e["event"] == "finished" and e["lock"] == rec["total"]
            and (not (root / e["file"]).exists() or sha(root / e["file"]) != e["sha256"])]
