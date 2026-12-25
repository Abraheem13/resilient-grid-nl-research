"""The only entry point of the analysis after the freeze (A10 recheck N-1, prompt 2026-12-24_A10_recheck_fixes, A8).

    python scripts/analyse.py <results> --out <new folder>

There is no other argument and no option that changes a number: the procedures, B, the entropy, the rosters, the
comparator sets and the draw ids come from the frozen prereg/thresholds.yaml (protocol.analysis.load_config); the run
rows from the frozen prereg/run_matrix.yaml and the frozen generators (matrix.b1_1547_rows, matrix.escalation by A5's
point-form rule); the G2 ceilings and weightings from configs/analysis/g2_inputs.yaml (inside the code tree, bound by
Analysis after the freeze); everything else from the results folder. Steps:

  1. lock: prereg/SHA256SUMS valid and the code tree equal to the frozen one (manifest.check_code); the code
     constants equal thresholds.yaml (analysis.check_constants); the output folder is new;
  2. tuning record per feeder (sha256 logged) -> matrix.core_rows (the frozen generator the launcher also uses: the
     run matrix without the arms that have no feasible configuration, plus the B1-1547 rows) -> RunSpecs;
  3. loader (runs, windows, days, completeness; twice-failed runs kept as failures, any run that is missing, stale
     or incomplete stops the analysis) -> tables on disk -> read back: the analysis sees only the tables on disk;
  4. analysis; A5's point-form rule decides the escalations: their rows (matrix.escalation_rows; MV-mix with the
     escalation tuning record) join a second pass, except cells the checkpoint recorded as 'triggered, not run';
     the audited cells' audit rows (matrix.audit_rows, seed branch `audit`) are loaded into tables/audit/;
     -> codes.json, abstract.json / abstract.txt;
  5. arms.csv (loader.arms_table) -> Tab. S-ALL (Analysis.s_all_full) -> s_all.json;
  6. manifest.json: sha256 of every input and output, code tree, package pins, versions, status.

A step that cannot be completed is written as status "incomplete: <reason>" in manifest.json with exit code 2; what
was finished stays on disk. No value is ever filled in.

Results folder layout (docs/RUN_TABLES.md, "Results folder"):
  <results>/runs/                 evaluation run folders (runner.pool.run_dir layout)
  <results>/tuning/               tuning run folders (same layout; read at tuning time, not here: the record holds
                                  the winners, terms and tuning CPU-h)
  <results>/offline/              offline states <feeder>/<arm>/... and the REC Gamma_0 (runner.offline)
  <results>/tuning_record/<feeder>.json   runner.tuning.write_record, one per feeder (TP-1 case33bw, TP-2 mvrural_x2)
  <results>/timing/timing.json    the timing checkpoint (scripts/run_timing.py); wall time per tick
  <results>/tuning_record/mvrural_x2_escalation.json   the MV-mix escalation's tuning (tuning.escalation_record)
  <results>/audits/audits.json    audit parts the code cannot compute (a: test_no_label_leak on the frozen tree)
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import inspect
import json
import pathlib
import sys

VERSION = "cvvbench-analyse-v1"
FEEDERS = ("case33bw", "mvrural_x2")


def _sha(p) -> str:
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _json(obj, path):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, default=_enc))


def _enc(x):
    import dataclasses
    import numpy as np
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return dataclasses.asdict(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (set, tuple)):
        return list(x)
    return str(x)


class AnalysisRefused(RuntimeError):
    """The lock or an input check failed: nothing is analysed."""


def der_count(feeder: str) -> int:
    from cvvbench.grid import feeders                  # declaration only (configs/feeders, hashed): no network build
    d = feeders.load_decl(feeder)
    return len(d["der_buses"] if "der_buses" in d else d["pv"]["buses"])


def lock(out: pathlib.Path) -> dict:
    """Step 1. Raises AnalysisRefused (or CodeChangedError) before anything is read from the results."""
    from cvvbench.protocol import analysis as A
    from cvvbench.runner import manifest
    if not (manifest.PREREG / "SHA256SUMS").exists() or not manifest.frozen():
        raise AnalysisRefused("not frozen: prereg/SHA256SUMS is missing; the analysis runs only after the freeze")
    manifest.check_code()
    bad = A.check_constants()
    if bad:
        raise AnalysisRefused(f"code constants differ from thresholds.yaml: {bad}")
    if out.exists() and any(out.iterdir()):
        raise AnalysisRefused(f"{out} exists and is not empty: every analysis writes a new folder")
    for f in ("thresholds.yaml", "run_matrix.yaml"):
        if not (manifest.PREREG / f).exists():
            raise AnalysisRefused(f"prereg/{f} is missing")
    listed = {n for _, n in manifest._sums()}
    for f in ("prereg/thresholds.yaml", "prereg/run_matrix.yaml"):
        if f not in listed:
            raise AnalysisRefused(f"{f} is not listed in prereg/SHA256SUMS")
    return dict(code_tree_sha256=manifest.frozen_code_sha(), sha256sums=_sha(manifest.PREREG / "SHA256SUMS"),
                thresholds=_sha(manifest.PREREG / "thresholds.yaml"), run_matrix=_sha(manifest.PREREG / "run_matrix.yaml"))


def tuning_records(results: pathlib.Path) -> tuple[dict, dict]:
    from cvvbench.runner import tuning
    recs, sha = {}, {}
    for f in FEEDERS:
        p = results / "tuning_record" / f"{f}.json"
        if not p.exists():
            raise AnalysisRefused(f"tuning record {p} is missing")
        rec = json.loads(p.read_text())
        if rec.get("version") != tuning.RECORD_VERSION:
            raise AnalysisRefused(f"{p.name}: record version {rec.get('version')!r}, expected {tuning.RECORD_VERSION}")
        if rec.get("feeder", f) != f:
            raise AnalysisRefused(f"{p.name}: record of feeder {rec.get('feeder')}")
        recs[f], sha[f] = rec, _sha(p)
    return recs, sha


def run(results, out) -> dict:
    results, out = pathlib.Path(results).resolve(), pathlib.Path(out).resolve()
    import yaml
    from cvvbench import _env
    from cvvbench.protocol import analysis as A
    from cvvbench.runner import loader, manifest, matrix, tuning

    man = dict(version=VERSION, started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               results=str(results), inputs={}, outputs={}, status="running")
    man["lock"] = lock(out)                                            # 1
    out.mkdir(parents=True, exist_ok=True)
    man["env"] = _env.env_record()["pins"]
    man["code_tree_sha256_now"] = manifest.code_tree_sha()
    man["versions"] = dict(tables=loader.TABLES_VERSION, tuning_record=tuning.RECORD_VERSION, matrix=matrix.VERSION)

    def finish(status):
        man["status"] = status
        man["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        for p in sorted(out.rglob("*")):
            if p.is_file() and p.name != "manifest.json":
                man["outputs"][str(p.relative_to(out))] = _sha(p)
        _json(man, out / "manifest.json")
        return man

    try:
        recs, rsha = tuning_records(results)                           # 2
        man["inputs"]["tuning_record"] = rsha
        rm = yaml.safe_load((manifest.PREREG / "run_matrix.yaml").read_text())
        rows, info = matrix.core_rows(rm, recs)                         # frozen generator: launcher and analysis
        planned = [r for r in rm["runs"] if r.get("cell_role") == "core"]
        man["checkpoint"] = info["checkpoint"]; man["b1_1547"] = info["b1_1547"]; man["arm_status"] = info["arm_status"]
        offline_dir = str(results / "offline")
        audits = results / "audits" / "audits.json"
        man["inputs"]["audits"] = _sha(audits) if audits.exists() else None
        cfg = A.load_config()
        params = set(inspect.signature(A.Analysis).parameters)
        state = dict(recs=recs, audit_data=None)

        def load(rows_, sub):                                          # 3: loader -> tables on disk -> read back
            hp_table = {f: tuning.frozen_hp(state["recs"][f]) for f in FEEDERS}
            specs = [matrix.to_runspec(r, hp_table, offline_dir) for r in rows_]
            T_ = loader.load_tables(results / "runs", rows_, specs, require_complete=False)
            loader.write_tables(T_, out / sub)
            comp = T_["completeness"]
            bad = {s_: n for s_, n in comp["by_status"].items() if s_ in ("missing", "stale", "incomplete", "no_reference")}
            if bad:
                return T_, None, f"runs {bad} must be run or re-run, never analysed ({sub}/completeness.json)"
            nf = [r for r in comp["runs"] if r["status"] != "OK" and not r.get("final")]
            if nf:
                return T_, None, f"{len(nf)} failed runs without their retry (final: false)"
            return T_, loader.read_tables(out / sub), None

        def analysis(back):                                             # 4: G2 file, entropy, B: frozen (A5)
            kw = dict(audits=audits if audits.exists() else None, b1_1547_status=man["b1_1547"])
            if "arm_status" in params:
                kw["arm_status"] = man["arm_status"]
            if "audit_data" in params and state["audit_data"] is not None:
                kw["audit_data"] = state["audit_data"]
            return A.Analysis(A.Data(back["runs"], back["windows"], back["days"]), cfg,
                              A.tuning_from_record(state["recs"]), **kw)

        T, back, why = load(rows, "tables")
        if why:
            return finish("incomplete: " + why)
        an = analysis(back)
        trig = sorted(c for c, e in an.escalation.items() if e["triggered"])          # A5's point-form rule
        man["escalation_triggered"] = trig
        if trig:                                                        # the rule, never an argument, adds rows
            runnable = [c for c in trig if c not in info["checkpoint"]["escalation_not_run"]]
            if "MV-mix" in runnable:                                    # §A6.3: F's untuned arms tuned on TP-2 first
                p = results / "tuning_record" / "mvrural_x2_escalation.json"
                if not p.exists():
                    return finish(f"incomplete: MV-mix escalation triggered; its tuning record {p.name} is missing "
                                  "(tuning.escalation_record)")
                state["recs"] = dict(recs, mvrural_x2=tuning.merge_escalation_record(
                    recs["mvrural_x2"], json.loads(p.read_text()), rsha["mvrural_x2"]))
                man["inputs"]["tuning_record_escalation"] = {"mvrural_x2": _sha(p)}
                man["arm_status"] = matrix.arm_status(state["recs"])
            er, est = matrix.escalation_rows(trig, rm, state["recs"])
            man["escalation_rows"] = est
            planned += [r for c in runnable for r in matrix.escalation(c, dict(seeds=rm["ladder"]["seeds"],
                        mv_months=rm["ladder"]["mv_months"])) if r["cell_role"] == "escalation"]
            rows = rows + er
            T, back, why = load(rows, "tables")
            if why:
                return finish(f"incomplete: escalation {est}: " + why)
            an = analysis(back)
            again = sorted(c for c, e in an.escalation.items() if e["triggered"])
            if again != trig:
                raise RuntimeError(f"escalation rule changed between passes: {trig} -> {again}")
        man["escalation"] = {c: e["status"] for c, e in an.escalation.items()}
        res = an.run()
        audited = sorted({A.MATRIX_CELL[c.cell] for c, _ in res["F2"] if getattr(c, "audit", False)})
        not_run = set(info["checkpoint"]["escalation_not_run"]) & set(trig)
        man["audit_cells"] = audited
        aud = [c for c in audited if c not in not_run]                  # 'triggered, not run': not audited
        if aud:                                                         # 5: audit seeds (branch audit), frozen generator
            ar = matrix.audit_rows({c: res["comparator"][c] for c in aud}, rm)
            _, aback, why = load(ar, "tables/audit")
            if why:
                return finish(f"incomplete: audit of {aud}: " + why)
            state["audit_data"] = A.Data(aback["runs"], aback["windows"], aback["days"])
            if "audit_data" not in params:
                man["audit_note"] = "audit tables written (tables/audit/); Analysis has no audit_data input yet (A5)"
            else:
                an = analysis(back)
                res = an.run()
        man["inputs"]["analysis"] = an.inputs                           # G2 path + sha256, entropy, B, audits
        hp_table = {f: tuning.frozen_hp(state["recs"][f]) for f in FEEDERS}
        recs = state["recs"]
        ran = {(r["feeder"], r["cell"], r["arm"], r.get("variant") or "") for r in rows}
        dropped = [r for r in planned if (r["feeder"], r["cell"], r["arm"], r.get("variant") or "") not in ran]
        codes = {k: res[k] for k in res if k != "abstract"}
        _json(codes, out / "codes.json")
        _json(res["abstract"], out / "abstract.json")
        if isinstance(res["abstract"], dict) and isinstance(res["abstract"].get("text"), str):
            (out / "abstract.txt").write_text(res["abstract"]["text"] + "\n")
        timing_p = results / "timing" / "timing.json"                   # 5
        timing = json.loads(timing_p.read_text()) if timing_p.exists() else None
        man["inputs"]["timing"] = _sha(timing_p) if timing_p.exists() else None
        if any("cpu_h" not in recs[f] for f in FEEDERS):
            return finish("incomplete: a tuning record has no 'cpu_h' (written by tuning.evaluate from 2026-12-24)")
        rows_a = loader.arms_table(T, m={f: der_count(f) for f in FEEDERS}, frozen_hp=hp_table, timing=timing,
                                   tuning_h={f: recs[f]["cpu_h"] for f in FEEDERS},
                                   offline_h={f: loader.offline_cpu_h(f, offline_dir) for f in FEEDERS},
                                   arm_status=man["arm_status"], dropped_rows=dropped)
        loader.write_arms(rows_a, out / "tables")
        ra = loader.read_arms(out / "tables")
        try:
            sall = an.s_all_full(loader.extras_from_arms(ra))
        except ValueError as e:
            return finish(f"incomplete: Tab. S-ALL: {e}")
        _json(sall, out / "s_all.json")
        return finish("complete")
    except AnalysisRefused as e:
        return finish(f"refused: {e}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", help="results folder (layout above)")
    ap.add_argument("--out", required=True, help="a new, empty output folder")
    a = ap.parse_args(argv)
    try:
        man = run(a.results, a.out)
    except AnalysisRefused as e:                                        # lock failed: nothing written
        print(f"REFUSED: {e}", file=sys.stderr)
        return 3
    print(f"{man['status']}  ->  {pathlib.Path(a.out) / 'manifest.json'}")
    return 0 if man["status"] == "complete" else 2


if __name__ == "__main__":
    sys.exit(main())
