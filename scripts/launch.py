"""The only way to start the production runs (O-18c; prompt 2026-12-25_launcher_run_ids, A8).

    python scripts/launch.py <results> --workers N        start, or continue after a stop or a reboot
    python scripts/launch.py <results> --status           runs done, failed and left per stage, estimated time
    python scripts/launch.py <results> --plan             stages and run counts; runs nothing (allowed before the freeze)

Stages, in this order (the frozen generators only; rows in matrix.run_order):
  1. offline_rec          REC recording per feeder (draw 1000, 36 days) and its pooled Gamma_0 (runner.offline)
  2. tuning               TP-1 / TP-2 trials per feeder (tuning.run_trials; per-trial offline states)
  3. tuning_record        tuning.evaluate -> tuning_record/<feeder>.json (written once, never rewritten)
  4. core                 matrix.core_rows: core, B1-1547 (unless the checkpoint put it last) and the safety pair;
                          the frozen offline states first (<offline>/<feeder>/<arm>/frozen)
  5. escalation_decision  scripts/analyse.py escalation_decision (A5's point-form rule) on the core tables
  6. escalation_tuning    MV-mix only: F's untuned arms on TP-2, tuning_record/mvrural_x2_escalation.json
  7. escalation           matrix.escalation_rows of the decided cells
  8. audit_decision       scripts/analyse.py audit_decision on the core + escalation tables
  9. audit                matrix.audit_rows (seed branch `audit`)
 10. secondaries          the matrix's secondary rows (present only if the checkpoint kept them)
 11. b1_1547_last         B1-1547 rows, only if the checkpoint wrote "outside the cap, runs last (KR-6)"

Rules: refuses without a valid freeze (analyse.check_freeze, the analysis' own lock); one launcher per results
folder (launch/LOCK); finished runs are never repeated and a failed run is retried once, then final (runner.pool);
a run whose offline state or Gamma_0 differs from the file it used reads 'stale' and stops the launcher (O-18a);
one BLAS thread per worker (cvvbench._env pins, checked); free disk and memory checked before the start. The
decisions are written to launch/decisions.json and printed; the scratch tables they are computed from are deleted.
Nothing here prints a cost, a violation, a failure code or any other outcome of an arm: --status counts runs only.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import pathlib
import shutil
import sys
import tempfile

VERSION = "cvvbench-launch-v1"
FEEDERS = ("case33bw", "mvrural_x2")
STAGES = ("offline_rec", "tuning", "tuning_record", "core", "escalation_decision", "escalation_tuning", "escalation",
          "audit_decision", "audit", "secondaries", "b1_1547_last")
SECONDARY_ROLES = ("secondary_T_ref", "secondary_T", "secondary_2", "secondary_3")
CORE_ROLES = ("core", "b1_1547", "safety_pair")
B1_LAST = "outside the cap, runs last (KR-6)"
PEAK_MB = 1550.0            # measured peak RSS per worker (WSL2_SETUP §1); the checkpoint re-measures it
HEADROOM = 1.25
RESERVE_MB = 1024.0         # left to the system
MB_FULL = 0.33              # MB per simulated day, full trace (run_one.full_trace: seed 0 of evaluation draws);
#                             measured on draw 2000, B0 / B6, both feeders: 0.307-0.325 (report §20.1)
MB_COMPACT = 0.025          # compact trace (run_one.COMPACT_KEYS): measured 0.012 with v_int = 0 (withheld before the
#                             freeze); 1440 float64 of v_int at most add 0.0115 -> upper bound 0.024
ROOT = pathlib.Path(__file__).resolve().parents[1]


class LaunchRefused(RuntimeError):
    """A check failed before or between stages: nothing (more) is started."""


def _analyse():
    sp = importlib.util.spec_from_file_location("cvvbench_analyse", ROOT / "scripts" / "analyse.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


AN = _analyse()


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


class Paths:
    def __init__(self, results):
        r = pathlib.Path(results).absolute()
        self.results, self.runs, self.tuning, self.offline = r, r / "runs", r / "tuning", r / "offline"
        self.records, self.launch = r / "tuning_record", r / "launch"
        self.decisions, self.log, self.lock = self.launch / "decisions.json", self.launch / "launch.log", self.launch / "LOCK"

    def record(self, f):
        return self.records / f"{f}.json"

    @property
    def esc_record(self):
        return self.records / "mvrural_x2_escalation.json"


def log(P: Paths, msg: str) -> None:
    line = f"{_now()}  {msg}"
    print(line, flush=True)
    P.launch.mkdir(parents=True, exist_ok=True)
    with open(P.log, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")


# ----------------------------------------------------------------------------------------------- executors
# Module-level so that the chain test can replace the simulator parts (never the bookkeeping).

def record_feeder(feeder: str, out: pathlib.Path) -> None:
    from cvvbench.data import seeds
    from cvvbench.runner import offline
    offline.record(feeder, seeds.TUNING_DRAW_MIN, out)


def run_tuning(feeder: str, P: Paths, workers: int, extra_arms=()) -> None:
    from cvvbench.runner import tuning
    tuning.run_trials(feeder, P.tuning, P.offline, workers, extra_arms=extra_arms)


def evaluate_feeder(feeder: str, P: Paths) -> dict:
    from cvvbench.runner import tuning
    return tuning.evaluate(feeder, P.tuning, P.offline)


def escalation_record(P: Paths) -> dict:
    from cvvbench.runner import tuning
    return tuning.escalation_record("mvrural_x2", P.tuning, P.offline, P.record("mvrural_x2"))


def make_states(feeder: str, P: Paths, tab: dict) -> None:
    """Frozen offline states (tuning.prepare_offline keeps a state whose hp hash is unchanged)."""
    from cvvbench.runner import tuning
    tuning.prepare_offline(feeder, P.offline, {feeder: tab}, arms=sorted(tab))


def run_specs(specs: list, root: pathlib.Path, workers: int) -> list:
    """runner.pool: skip finished runs, claim, one retry, final. workers = 1 runs in this process (same code)."""
    from cvvbench.runner import pool
    if workers == 1:
        return [pool._work(s, root, 6 * 3600) for s in specs]
    return pool.run_matrix(specs, root, workers=workers)


# ------------------------------------------------------------------------------------------------- checks

def _pid_alive(pid: int) -> bool:
    from cvvbench import _env
    return _env.pid_alive(pid)                       # Windows: OpenProcess, never os.kill (it would terminate)


def check_postfreeze(P: Paths) -> dict:
    """A10 W-1: no run stage starts unless <results>/../postfreeze_check.json (make_golden.py --post-freeze-check)
    passed for this platform tag and this code tree. No switch skips it; --status and --plan do not need it."""
    from cvvbench.runner import golden
    try:
        return golden.verify_result(golden.result_path(P.results))
    except golden.PostFreezeCheckError as e:
        raise LaunchRefused(str(e))


def take_lock(P: Paths) -> int:
    """One launcher per results folder. A lock of a dead process (stop, reboot) is taken over, and the run-level
    LOCK files it left are removed (else pool would skip those runs for 6 h). Returns the number removed."""
    P.launch.mkdir(parents=True, exist_ok=True)
    if P.lock.exists():
        try:
            pid = int(P.lock.read_text().split()[0])
        except (ValueError, IndexError):
            pid = -1
        if pid > 0 and pid != os.getpid() and _pid_alive(pid):
            raise LaunchRefused(f"another launcher (pid {pid}) is running on {P.results}")
        P.lock.unlink()
    fd = os.open(P.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, f"{os.getpid()} {_now()}".encode()); os.close(fd)
    n = 0
    for base in (P.runs, P.tuning):
        if base.exists():
            for lk in base.rglob("LOCK"):
                lk.unlink(missing_ok=True); n += 1
    return n


def check_env(workers: int) -> None:
    from cvvbench import _env
    _env.check(strict=True)                                  # one BLAS / OpenMP / numba thread, Haswell kernels
    for k, v in _env.PINS.items():
        if os.environ.get(k) != v:
            raise LaunchRefused(f"{k} is {os.environ.get(k)!r}, the workers need {v}")
    if workers < 1 or workers > (os.cpu_count() or 1):
        raise LaunchRefused(f"--workers {workers}: between 1 and the {os.cpu_count()} logical CPUs")


def _mem_available_mb() -> float | None:
    from cvvbench import _env
    return _env.mem_available_mb()


def trace_mb(draw: int, seed: int, days: int) -> float:
    """Disk of one run's trace files (the frozen full / compact rule of run_one)."""
    from cvvbench.data import seeds
    full = seeds.draw_class(int(draw)) == "evaluation" and int(seed) == 0        # = run_one.full_trace
    return int(days) * (MB_FULL if full else MB_COMPACT)


def check_resources(P: Paths, workers: int, left_mb: float) -> dict:
    """Free disk for the trace files left (trace_mb) x 1.25, and memory for the workers."""
    P.results.mkdir(parents=True, exist_ok=True)
    free_gb = shutil.disk_usage(P.results).free / 1e9
    need_gb = left_mb * HEADROOM / 1e3
    mem = _mem_available_mb()
    need_mb = workers * PEAK_MB * HEADROOM + RESERVE_MB
    rec = dict(free_disk_gb=round(free_gb, 1), need_disk_gb=round(need_gb, 1), mem_available_mb=mem,
               need_mem_mb=round(need_mb))
    if free_gb < need_gb:
        raise LaunchRefused(f"free disk {free_gb:.1f} GB < {need_gb:.1f} GB needed for the trace files left")
    if mem is not None and mem < need_mb:
        raise LaunchRefused(f"available memory {mem:.0f} MB < {need_mb:.0f} MB for {workers} workers; use fewer")
    return rec


# -------------------------------------------------------------------------------------------- the stages

def _rm(P: Paths) -> dict:
    import yaml
    from cvvbench.runner import manifest
    return yaml.safe_load((manifest.PREREG / "run_matrix.yaml").read_text())


def _records(P: Paths) -> dict:
    check_records(P)
    return {f: json.loads(P.record(f).read_text()) for f in FEEDERS if P.record(f).exists()}


def _record_paths(P: Paths) -> list:
    return [P.record(f) for f in FEEDERS] + [P.esc_record]


def write_record(P: Paths, rec: dict, path: pathlib.Path) -> None:
    """A10 R-2: the full sha256 of the record's bytes goes into launch/decisions.json ("records") BEFORE the file
    is written, so a stop between the two leaves no record without its hash (the stage re-derives it)."""
    from cvvbench.runner import tuning
    d = _decisions(P); d.setdefault("records", {})[path.name] = tuning.record_sha(rec); d.setdefault("version", VERSION)
    from cvvbench.runner import checkpoint
    P.launch.mkdir(parents=True, exist_ok=True)
    checkpoint.write_json_atomic(P.decisions, d)
    path.parent.mkdir(parents=True, exist_ok=True)
    tuning.write_record(rec, path)
    if AN._sha(path) != d["records"][path.name]:
        raise LaunchRefused(f"{path.name}: written bytes differ from the recorded sha256")


def check_records(P: Paths) -> None:
    """A10 R-2: every tuning record present must have the sha256 the launcher recorded when it wrote it."""
    AN.check_record_shas(P.results, {p.name: AN._sha(p) for p in _record_paths(P) if p.exists()}, refuse=LaunchRefused)


def _decisions(P: Paths) -> dict:
    return json.loads(P.decisions.read_text()) if P.decisions.exists() else {}


def _write_decision(P: Paths, key: str, value: dict) -> None:
    from cvvbench.runner import checkpoint
    d = _decisions(P); d[key] = value; d.setdefault("version", VERSION)
    checkpoint.write_json_atomic(P.decisions, d)


def _session(P: Paths, scratch):
    return AN.Session(P.results, scratch)


NOT_RUN_YET = "not run yet"


def _b1_pending(S) -> None:
    """O-19b: with B1-1547 'outside the cap, runs last', the decisions are made before its rows have run. The
    session's B1-1547 status 'rows' then reads 'not run yet' (the Analysis reports the status and needs no runs);
    the escalation rule does not read B1-1547. scripts/analyse.py keeps 'rows' and requires the runs."""
    if S.info["checkpoint"]["b1_1547"] == B1_LAST:
        S.info = dict(S.info, b1_1547={f: (NOT_RUN_YET if v == "rows" else v) for f, v in S.info["b1_1547"].items()})


def _recs_for(P: Paths, S) -> None:
    """The MV-mix escalation record merged into the session, if the decision ran MV-mix."""
    esc = _decisions(P).get("escalation") or {}
    if "MV-mix" in esc.get("runnable", []):
        why = S.merge_mv_escalation()
        if why:
            raise LaunchRefused(why)


def stage_rows(P: Paths, stage: str) -> list | None:
    """Evaluation rows of a run stage, or None while the decision it depends on is not made / records missing."""
    from cvvbench.runner import matrix
    recs = _records(P)
    if len(recs) < len(FEEDERS):
        return None
    rm = _rm(P)
    rows, info = matrix.core_rows(rm, recs)
    last = info["checkpoint"]["b1_1547"] == B1_LAST
    dec = _decisions(P)
    if stage == "core":
        return matrix.run_order([r for r in rows if r["cell_role"] in CORE_ROLES and not (last and r["cell_role"] == "b1_1547")])
    if stage == "b1_1547_last":
        return [r for r in rows if r["cell_role"] == "b1_1547"] if last else []
    if stage == "secondaries":                                   # S-T: fewer top-k rows if fewer finite trials
        from cvvbench.runner import tuning
        sec, _, _ = tuning.evaluation_rows([r for r in rows if r["cell_role"] in SECONDARY_ROLES], recs, P.tuning)
        return matrix.run_order(sec)
    if stage == "escalation":
        if "escalation" not in dec:
            return None
        if "MV-mix" in dec["escalation"]["runnable"] and not P.esc_record.exists():
            return None
        S = AN.Session(P.results, P.launch / "_unused")          # rows only: nothing is loaded or written
        _recs_for(P, S)
        return matrix.run_order(S.escalation_rows(dec["escalation"])[0])
    if stage == "audit":
        if "audit" not in dec:
            return None
        return matrix.run_order(matrix.audit_rows(dec["audit"]["comparators"], rm) if dec["audit"]["cells"] else [])
    raise KeyError(stage)


def hp_table(P: Paths) -> dict:
    from cvvbench.runner import tuning
    recs = _records(P)
    esc = _decisions(P).get("escalation") or {}
    if "MV-mix" in esc.get("runnable", []) and P.esc_record.exists():
        check_records(P)
        sha = AN._sha(P.record("mvrural_x2"))
        recs["mvrural_x2"] = tuning.merge_escalation_record(recs["mvrural_x2"], json.loads(P.esc_record.read_text()), sha)
    return {f: tuning.frozen_hp(recs[f]) for f in FEEDERS}


def _specs(P: Paths, rows: list) -> tuple[list, list]:
    """(specs, []). S-T trial rows take their hp from the top-j table (tuning.st_table, FR §9.8)."""
    from cvvbench.runner import tuning
    tab = hp_table(P)
    st = None
    if any(r.get("cell_role") == tuning.ST_ROLE for r in rows):
        st, _ = tuning.st_table(_records(P), P.tuning)
    return [tuning.runspec(r, tab, st, str(P.offline)) for r in rows], []


def count(P: Paths, specs: list) -> dict:
    """done / failed (final) / stale / left, and the simulated days and CPU estimate of what is left. Reads the
    manifests' status field only to sort runs into these counts; nothing per arm leaves this function."""
    from cvvbench.runner import loader, matrix
    c = dict(total=len(specs), done=0, failed=0, stale=0, left=0, left_days=0, left_mb=0.0, left_cpu_s=0.0)
    rate, left = {}, []
    for s in specs:
        st, man, _ = loader.read_run(P.runs, s, need_trace=False)
        if st == "OK":
            c["done"] += 1
            if man and man.get("cpu_loop_s_per_day") is not None:
                rate.setdefault((s.feeder, s.arm), []).append(float(man["cpu_loop_s_per_day"]))
        elif st == "stale":
            c["stale"] += 1
        elif man is not None and man.get("final"):
            c["failed"] += 1
        else:
            c["left"] += 1; c["left_days"] += int(s.days); c["left_mb"] += trace_mb(s.draw, s.seed, s.days)
            left.append(s)
    for s in left:
        r = rate.get((s.feeder, s.arm))
        per_day = sum(r) / len(r) if r else matrix.PRIOR_COST[s.feeder]["day"].get(s.arm, 1.0)
        c["left_cpu_s"] += per_day * int(s.days) + matrix.PRIOR_COST[s.feeder]["setup"]
    return c


def _check_stale(P: Paths, stage: str, c: dict) -> None:
    if c["stale"]:
        raise LaunchRefused(f"{stage}: {c['stale']} finished runs read 'stale' (their offline state or Gamma_0 differs "
                            "from the file now in offline/, or the spec changed): restore the files; the launcher "
                            "never re-runs or mixes such runs (O-18a)")


def ensure_states(P: Paths, specs: list) -> None:
    """Frozen offline states for every offline arm of the specs (same hp as the run: spec.hp)."""
    from cvvbench.runner import offline
    need = {}
    for s in specs:
        if s.offline_state is not None and s.arm in offline.OFFLINE_ARMS:
            key = pathlib.PurePosixPath(s.offline_state).name
            need.setdefault(s.feeder, {}).setdefault(s.arm, {})[key] = dict(s.hp)
    for f, tab in sorted(need.items()):
        make_states(f, P, tab)


def run_stage(P: Paths, stage: str, workers: int) -> None:
    rows = stage_rows(P, stage)
    if rows is None:
        raise LaunchRefused(f"{stage}: its decision or tuning record is missing")
    specs, _ = _specs(P, rows)
    c = count(P, specs); _check_stale(P, stage, c)
    log(P, f"{stage}: {c['total']} runs, {c['done']} done, {c['failed']} failed (final), {c['left']} to run")
    if c["left"]:
        ensure_states(P, specs)
        run_specs(specs, P.runs, workers)
        c = count(P, specs); _check_stale(P, stage, c)
        if c["left"]:
            raise LaunchRefused(f"{stage}: {c['left']} runs still not finished (locked by another process?)")
    log(P, f"{stage}: complete ({c['done']} done, {c['failed']} failed after their retry)")


def stage_offline_rec(P: Paths, workers: int) -> None:
    from cvvbench.runner import offline
    todo = []
    for f in FEEDERS:
        rec = P.offline / f / offline.REC_NAME
        try:
            offline._read(rec); offline._read(offline.gamma0_path(rec))
        except (offline.OfflineStateError, OSError, ValueError):
            todo.append(f)
    log(P, f"offline_rec: {len(FEEDERS) - len(todo)} of {len(FEEDERS)} recordings present")
    for f in todo:                                     # 36 days each; the two feeders one after the other
        record_feeder(f, P.offline / f / offline.REC_NAME)
        log(P, f"offline_rec: {f} recorded")


def stage_tuning(P: Paths, workers: int) -> None:
    for f in FEEDERS:
        if P.record(f).exists():
            log(P, f"tuning: {f} has its record; trials not re-run"); continue
        run_tuning(f, P, workers)
        log(P, f"tuning: {f} trials finished")


def stage_tuning_record(P: Paths, workers: int) -> None:
    from cvvbench.runner import tuning
    for f in FEEDERS:
        if P.record(f).exists():
            continue
        P.records.mkdir(parents=True, exist_ok=True)
        write_record(P, evaluate_feeder(f, P), P.record(f))
        log(P, f"tuning_record: {f} written (sha256 {AN._sha(P.record(f))}; recorded in decisions.json)")


def stage_escalation_decision(P: Paths, workers: int) -> None:
    if "escalation" in _decisions(P):
        log(P, f"escalation_decision: recorded: {_fmt_esc(_decisions(P)['escalation'])}"); return
    rows = stage_rows(P, "core")
    P.launch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=P.launch, prefix="_scratch_") as tmp:
        S = _session(P, tmp); _b1_pending(S)
        _, back, why = S.load(rows, "tables")
        if why:
            raise LaunchRefused("escalation_decision: " + why)
        esc = AN.escalation_decision(S.analysis(back), S.info["checkpoint"])
    _write_decision(P, "escalation", esc)
    log(P, f"escalation_decision: {_fmt_esc(esc)}")


def _fmt_esc(esc: dict) -> str:
    return (f"triggered {esc['triggered'] or 'none'}; run {esc['runnable'] or 'none'}; "
            f"triggered, not run (checkpoint) {esc['not_run'] or 'none'}")


def stage_escalation_tuning(P: Paths, workers: int) -> None:
    from cvvbench.runner import tuning
    esc = _decisions(P)["escalation"]
    if "MV-mix" not in esc["runnable"]:
        log(P, "escalation_tuning: not needed (MV-mix not escalated)"); return
    if P.esc_record.exists():
        log(P, "escalation_tuning: record present"); return
    run_tuning("mvrural_x2", P, workers, extra_arms=tuning.mv_escalation_arms())
    write_record(P, escalation_record(P), P.esc_record)
    log(P, f"escalation_tuning: {P.esc_record.name} written (sha256 {AN._sha(P.esc_record)}; recorded in decisions.json)")


def stage_audit_decision(P: Paths, workers: int) -> None:
    if "audit" in _decisions(P):
        log(P, f"audit_decision: recorded: cells {_decisions(P)['audit']['cells'] or 'none'}"); return
    esc = _decisions(P)["escalation"]
    rows = stage_rows(P, "core") + (stage_rows(P, "escalation") if esc["triggered"] else [])
    P.launch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=P.launch, prefix="_scratch_") as tmp:
        S = _session(P, tmp); _b1_pending(S)
        _recs_for(P, S)
        _, back, why = S.load(rows, "tables")
        if why:
            raise LaunchRefused("audit_decision: " + why)
        aud = AN.audit_decision(S.analysis(back).run(), esc)
    _write_decision(P, "audit", aud)
    log(P, f"audit_decision: cells {aud['cells'] or 'none'}")


DO = dict(offline_rec=stage_offline_rec, tuning=stage_tuning, tuning_record=stage_tuning_record,
          escalation_decision=stage_escalation_decision, escalation_tuning=stage_escalation_tuning,
          audit_decision=stage_audit_decision)


def launch(results, workers: int) -> int:
    P = Paths(results)
    AN.check_freeze()                                      # the analysis' own lock: frozen prereg and code tree
    check_env(workers)
    pf = check_postfreeze(P)                               # A10 W-1: a passing post-freeze golden check of this host
    removed = take_lock(P)
    from cvvbench import _env
    awake = _env.keep_awake()                              # Windows: no sleep while the launcher runs (own request)
    try:
        log(P, f"launch {VERSION}, {workers} workers, pid {os.getpid()}" + ("; sleep held off" if awake else "")
               + (f"; {removed} run locks of a stopped launcher removed" if removed else ""))
        log(P, f"post-freeze golden check passed on {pf['platform']}: reference {pf['reference']} sha256 "
               f"{pf['reference_sha256']}, code tree {pf['code_tree_sha256']}")
        st = status(P, workers, quiet=True)
        mb = st["left_mb"]
        if any(not P.record(f).exists() for f in FEEDERS):          # before the records: the whole matrix
            rm = _rm(P)
            mb = sum(trace_mb(r["draw"], r["seed"], r.get("days") or 366) for r in rm["runs"] + rm.get("tuning_runs", []))
        log(P, "resources: " + json.dumps(check_resources(P, workers, mb)))
        for stage in STAGES:
            check_records(P)                                        # A10 R-2: before every stage
            (DO[stage] if stage in DO else (lambda P_, w, s=stage: run_stage(P_, s, w)))(P, workers)
        log(P, "all stages complete; next: python scripts/analyse.py " + str(P.results) + " --out <new folder>")
        return 0
    except KeyboardInterrupt:
        log(P, "stopped; run the same command again to continue")
        return 130
    finally:
        P.lock.unlink(missing_ok=True)


# ------------------------------------------------------------------------------------------ status, plan

def status(P: Paths, workers: int = 1, quiet: bool = False) -> dict:
    """Counts per stage and the estimated wall time; never a cost or an outcome of an arm."""
    out = dict(stages={}, left_days=0, left_mb=0.0, left_cpu_h=0.0)
    from cvvbench.runner import offline
    n = sum((P.offline / f / (offline.REC_NAME + ".json")).exists() for f in FEEDERS)
    out["stages"]["offline_rec"] = f"{n} of {len(FEEDERS)} recordings"
    for f in FEEDERS:
        k = sum(1 for _ in (P.tuning / f).rglob("manifest.json")) if (P.tuning / f).exists() else 0
        out["stages"][f"tuning {f}"] = ("record written" if P.record(f).exists() else f"{k} trial runs with a manifest")
    dec = _decisions(P)
    for stage in ("core", "escalation", "audit", "secondaries", "b1_1547_last"):
        rows = stage_rows(P, stage)
        if rows is None:
            out["stages"][stage] = "waiting (tuning record or decision)"; continue
        specs, _ = _specs(P, rows)
        c = count(P, specs)
        out["left_days"] += c["left_days"]; out["left_mb"] += c["left_mb"]; out["left_cpu_h"] += c["left_cpu_s"] / 3600.0
        out["stages"][stage] = (f"{c['done']} done, {c['failed']} failed, {c['left']} left of {c['total']}"
                                + (f", {c['stale']} STALE" if c["stale"] else ""))
    if "escalation" in dec:
        out["stages"]["escalation_decision"] = _fmt_esc(dec["escalation"])
    if "audit" in dec:
        out["stages"]["audit_decision"] = f"cells {dec['audit']['cells'] or 'none'}"
    out["eta_h"] = round(out["left_cpu_h"] / max(workers, 1), 1)
    if not quiet:
        for k, v in out["stages"].items():
            print(f"{k:22s} {v}")
        print(f"{'estimated time':22s} {out['eta_h']} h with {workers} workers (known stages only)")
    return out


def plan(results=None) -> dict:
    """Stages and run counts from the run matrix; runs nothing; allowed before the freeze (draft matrix if prereg/
    run_matrix.yaml is not there). Counts after a decision are upper bounds."""
    from cvvbench.runner import manifest, matrix, offline, tuning
    p = manifest.PREREG / "run_matrix.yaml"
    if p.exists():
        import yaml
        rm, src = yaml.safe_load(p.read_text()), str(p)
    else:
        rm, src = matrix.generate(None, draft=True), "draft (prereg/run_matrix.yaml missing)"
    runs = rm["runs"]
    lad = dict(seeds=rm["ladder"]["seeds"], mv_months=rm["ladder"]["mv_months"])
    ck = matrix.check_checkpoint(rm.get("checkpoint"))
    b1 = [r for r in runs if r.get("cell_role") == "core" and r["arm"] == "B1"]
    esc = {c: [r for r in matrix.escalation(c, lad) if r["cell_role"] == "escalation"] for c in matrix.ESCALATION_ORDER}
    out = dict(matrix=src, stages=[
        ("offline_rec", f"{len(FEEDERS)} recordings x {offline.REC_DAYS} days"),
        ("tuning", ", ".join(f"{f} {len(matrix.tuning(f))} runs" for f in FEEDERS) + " (B1 screen may cut trials)"),
        ("tuning_record", f"{len(FEEDERS)} files"),
        ("core", f"{sum(r.get('cell_role') in ('core', 'safety_pair') for r in runs)} runs + B1-1547 at most "
                 f"{len(b1)} (if a winner lies outside the 1547 ranges; {ck['b1_1547']})"),
        ("escalation_decision", "A5 point-form rule"),
        ("escalation_tuning", f"at most {sum(1 for r in matrix.escalation('MV-mix', lad) if r['cell_role'] == 'escalation_tuning')}"
                              " runs (MV-mix only; arms " + ", ".join(tuning.mv_escalation_arms()) + ")"),
        ("escalation", "at most " + ", ".join(f"{c} {len(v)}" for c, v in esc.items() if c not in ck["escalation_not_run"])
                       + (f"; not run by the checkpoint: {ck['escalation_not_run']}" if ck["escalation_not_run"] else "")),
        ("audit_decision", "audited F2 contrasts (A5)"),
        ("audit", "at most " + str(len(matrix.audit_rows({c: "B2" for c in ("33-i", "33-ii", "33-iii", "MV-mix")}, rm)))),
        ("secondaries", f"{sum(r.get('cell_role') in SECONDARY_ROLES for r in runs)} runs"),
        ("b1_1547_last", "the B1-1547 rows" if ck["b1_1547"] == B1_LAST else "not used"),
    ])
    for k, v in out["stages"]:
        print(f"{k:22s} {v}")
    print(f"{'matrix':22s} {src}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="?", help="results folder (layout: scripts/analyse.py)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--status", action="store_true", help="counts per stage and the estimated time; runs nothing")
    g.add_argument("--plan", action="store_true", help="stages and run counts; runs nothing; allowed before the freeze")
    ap.add_argument("--workers", type=int, default=None, help="worker processes (one BLAS thread each)")
    a = ap.parse_args(argv)
    try:
        if a.plan:
            plan(a.results); return 0
        if a.results is None:
            ap.error("results folder required")
        if a.status:
            status(Paths(a.results), a.workers or 1); return 0
        if a.workers is None:
            ap.error("--workers N is required to start or continue")
        return launch(a.results, a.workers)
    except (LaunchRefused, AN.AnalysisRefused) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
