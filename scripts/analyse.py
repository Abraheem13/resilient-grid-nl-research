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
     the analysis reads the rows of ANALYSED_ROLES only (the safety pair and the secondaries share keys with core
     runs; they are in the tables, not in A.Data); the decisions come from escalation_decision / audit_decision,
     the functions scripts/launch.py uses, and must equal the launcher's launch/decisions.json if present;
     -> codes.json, abstract.json / abstract.txt;
  5. arms.csv (loader.arms_table) -> Tab. S-ALL (Analysis.s_all_full) -> s_all.json. The descriptive outputs
     (A5 §16.5: safety pair, S2, S3, S-T by tuning.st_scores, D4 per role, KR-5 over tuning and S-T runs) are passed
     as Analysis(descriptive=) and land in codes.json "descriptive" / "KR5", outside every family;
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
  <results>/audits/audits.json    audit part (a) only, format cvvbench.audits/2: test_no_label_leak on the frozen
                                  tree; (b) and (d) are computed by the Analysis (A5)
  <results>/launch/               scripts/launch.py: decisions.json (escalation, audit), launch.log
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import sys

VERSION = "cvvbench-analyse-v1"
FEEDERS = ("case33bw", "mvrural_x2")


def _sha(p) -> str:
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _json(obj, path):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, default=_enc), encoding="utf-8", newline="\n")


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


def check_freeze() -> dict:
    """The freeze lock shared with scripts/launch.py: prereg/SHA256SUMS valid, the code tree equal to the frozen
    one (manifest.check_code), the code constants equal thresholds.yaml, thresholds and run matrix listed."""
    from cvvbench.protocol import analysis as A
    from cvvbench.runner import manifest
    if not (manifest.PREREG / "SHA256SUMS").exists() or not manifest.frozen():
        raise AnalysisRefused("not frozen: prereg/SHA256SUMS is missing; the analysis runs only after the freeze")
    manifest.check_code()
    bad = A.check_constants()
    if bad:
        raise AnalysisRefused(f"code constants differ from thresholds.yaml: {bad}")
    for f in ("thresholds.yaml", "run_matrix.yaml"):
        if not (manifest.PREREG / f).exists():
            raise AnalysisRefused(f"prereg/{f} is missing")
    listed = {n for _, n in manifest._sums()}
    for f in ("prereg/thresholds.yaml", "prereg/run_matrix.yaml"):
        if f not in listed:
            raise AnalysisRefused(f"{f} is not listed in prereg/SHA256SUMS")
    return dict(code_tree_sha256=manifest.frozen_code_sha(), sha256sums=_sha(manifest.PREREG / "SHA256SUMS"),
                thresholds=_sha(manifest.PREREG / "thresholds.yaml"), run_matrix=_sha(manifest.PREREG / "run_matrix.yaml"))


def lock(out: pathlib.Path) -> dict:
    """Step 1. Raises AnalysisRefused (or CodeChangedError) before anything is read from the results."""
    out = pathlib.Path(out)
    if out.exists() and any(out.iterdir()):
        raise AnalysisRefused(f"{out} exists and is not empty: every analysis writes a new folder")
    return check_freeze()


def check_record_shas(results: pathlib.Path, shas: dict, refuse=None) -> str:
    """A10 R-2: {file name: sha256} of the tuning records present against launch/decisions.json "records" (written by
    scripts/launch.py when it writes a record). A difference, or a record without a recorded hash while the launcher
    log exists, is refused. Returns 'launcher hash' or 'no launcher log' (then only the re-derivation verifies)."""
    refuse = refuse or AnalysisRefused
    p = results / DECISIONS
    if not p.exists():
        return "no launcher log"
    rec = json.loads(p.read_text()).get("records") or {}
    for name, sha in sorted(shas.items()):
        if name not in rec:
            raise refuse(f"tuning record {name}: no sha256 in {DECISIONS} (not written by the launcher); delete it so "
                         "that the launcher's tuning_record stage derives it again from the tuning folders")
        if rec[name] != sha:
            raise refuse(f"tuning record {name}: sha256 {sha} differs from {rec[name]} recorded by the launcher "
                         f"({DECISIONS}); the record was changed after it was written")
    return "launcher hash"


def rederive_records(results: pathlib.Path, recs: dict, esc_path: pathlib.Path | None) -> dict:
    """A10 R-2: each record re-derived from the tuning folders by the frozen rule (tuning.evaluate, and
    tuning.escalation_record for the escalation file) must equal the file. A record whose tuning/<feeder> folder is
    missing is refused (A10 P2-2); only a synthetic session reads 'no tuning folder' (not re-derived). Returns {name: 'equal' | 'no tuning folder'}; a difference is refused."""
    from cvvbench.runner import tuning
    out, off = {}, str(results / "offline")

    def missing(name, folder):
        if not SYNTHETIC_SESSION:
            raise AnalysisRefused(f"tuning record {name}: {results / 'tuning' / folder} is missing, so the record cannot "
                                  "be derived again (A10 P2-2)")
        return "no tuning folder"
    for f in FEEDERS:
        if not (results / "tuning" / f).exists():
            out[f"{f}.json"] = missing(f"{f}.json", f); continue
        if not tuning.same_record(recs[f], tuning.evaluate(f, results / "tuning", off, read_only=True)):
            raise AnalysisRefused(f"tuning record {f}.json differs from tuning.evaluate on {results / 'tuning'}")
        out[f"{f}.json"] = "equal"
    if esc_path is not None and esc_path.exists():
        if not (results / "tuning" / "mvrural_x2").exists():
            out[esc_path.name] = missing(esc_path.name, "mvrural_x2")
        elif not tuning.same_record(json.loads(esc_path.read_text()), tuning.escalation_record(
                "mvrural_x2", results / "tuning", off, results / "tuning_record" / "mvrural_x2.json", read_only=True)):
            raise AnalysisRefused(f"{esc_path.name} differs from tuning.escalation_record on the tuning folders")
        else:
            out[esc_path.name] = "equal"
    return out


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
    esc = results / "tuning_record" / "mvrural_x2_escalation.json"
    names = {f"{f}.json": s for f, s in sha.items()}
    if esc.exists():
        names[esc.name] = _sha(esc)
    check_record_shas(results, names)                       # A10 R-2 (re-derivation: rederive_records, in run)
    return recs, sha


ST_ROLES = ("secondary_T_ref", "secondary_T")          # S-T (TP cells, 90 days): J_tune, not run tables
ANALYSED_ROLES = ("core", "b1_1547", "escalation")   # the rows A.Data sees (O-19a); audit rows go to audit_data
DESCRIPTIVE_ROLES = ("safety_pair", "secondary_2", "secondary_3")   # A5 descriptive= (FR §9.8 item 2)
DECISIONS = pathlib.Path("launch") / "decisions.json"   # written by scripts/launch.py; compared here
SYNTHETIC_SESSION = False   # True only in the dry-run tests (set on the loaded module in a temporary frozen copy). In
#                             production it cannot be changed without changing the frozen code tree (check_code).


def analysed(back: dict):
    """A.Data of the rows the analysis reads. A.Data keys runs by (metric cell, arm id, draw, seed) only, and the
    safety pair (33-ii B2 / N3, projection off) and the secondaries (S2 a_d 0.20, S3 no dither) share those keys with
    core runs: passed through, they would replace core runs. They stay in the tables on disk (completeness)."""
    from cvvbench.protocol import analysis as A
    keep = [r for r in back["runs"] if r.get("cell_role") in ANALYSED_ROLES]
    ids = {r["run_id"] for r in keep}
    return A.Data(keep, [w for w in back["windows"] if w["run_id"] in ids], [d for d in back["days"] if d["run_id"] in ids])


def escalation_decision(an, checkpoint: dict) -> dict:
    """A5's point-form rule (Analysis.escalation) and the checkpoint: the ONE function that decides the escalations,
    for this script and for scripts/launch.py."""
    trig = sorted(c for c, e in an.escalation.items() if e["triggered"])
    runnable = [c for c in trig if c not in checkpoint["escalation_not_run"]]
    return dict(triggered=trig, runnable=runnable, not_run=sorted(set(trig) - set(runnable)))


def audit_decision(res: dict, esc: dict) -> dict:
    """The audited cells (F2 contrasts with c.audit, A5) without the escalations 'triggered, not run', and their
    comparators (selected on the tuning draws): the ONE function that decides the audit, here and in the launcher."""
    from cvvbench.protocol import analysis as A
    audited = sorted({A.MATRIX_CELL[c.cell] for c, _ in res["F2"] if getattr(c, "audit", False)})
    cells = [c for c in audited if c not in set(esc["not_run"])]
    return dict(audited=audited, cells=cells, comparators={c: res["comparator"][c] for c in cells})


NO_ESTIMATE = ("B1", "B_nc")      # no estimate: no probe file, no D1-D3 (A5 §19.2)


class Probes:
    """Re-iterable, lazy list of A5's probe entries {"run": run row, "probe": loader.read_probe(...) or None}: each
    pass reads the files again, so the probes of all runs are never held in memory at once."""

    def __init__(self, root, pairs):
        self.root, self.pairs = root, pairs

    def __len__(self):
        return len(self.pairs)

    def __iter__(self):
        from cvvbench.runner import loader
        cols = ("feeder", "cell", "arm", "variant", "draw", "seed", "run_id", "cell_role")
        for r, spec in self.pairs:
            yield dict(run={k: r.get(k) for k in cols}, probe=loader.read_probe(self.root, spec))


class Session:
    """Steps 2-4 on one results folder, shared by run() and scripts/launch.py (the launcher's decisions are made by
    the same code on the same rows; it writes the tables to a scratch folder and prints only the decision)."""

    def __init__(self, results, out):
        import yaml
        from cvvbench.protocol import analysis as A
        from cvvbench.runner import manifest, matrix
        self.results, self.out = pathlib.Path(results), pathlib.Path(out)
        self.recs, self.rsha = tuning_records(self.results)
        self.rm = yaml.safe_load((manifest.PREREG / "run_matrix.yaml").read_text())
        rows, self.info = matrix.core_rows(self.rm, self.recs)          # frozen generator: launcher and analysis
        self.st_rows = [r for r in rows if r.get("cell_role") in ST_ROLES]   # S-T: scored by tuning.st_scores
        self.rows = [r for r in rows if r.get("cell_role") not in ST_ROLES]
        self.offline_dir = str(self.results / "offline")
        self.audits = self.results / "audits" / "audits.json"
        self.cfg = A.load_config()
        self.audit_data = None
        self.arm_status = self.info["arm_status"]
        self.esc_sha = None
        self.descriptive = None                                         # A5 §16.5: set by run() before the codes
        self.probes = None                                              # A5 §19.2 D1-D3: set by run() (Probes)
        self._spec_of = {}                                              # run_id -> RunSpec of every loaded row

    def hp_table(self) -> dict:
        from cvvbench.runner import tuning
        return {f: tuning.frozen_hp(self.recs[f]) for f in FEEDERS}

    def load(self, rows_, sub):                                         # 3: loader -> tables on disk -> read back
        from cvvbench.runner import loader, matrix
        hp_table = self.hp_table()
        specs = [matrix.to_runspec(r, hp_table, self.offline_dir) for r in rows_]
        from cvvbench.runner import manifest as MF
        self._spec_of.update({MF.run_id(s_.canonical()): s_ for s_ in specs})
        T_ = loader.load_tables(self.results / "runs", rows_, specs, require_complete=False)
        loader.write_tables(T_, self.out / sub)
        comp = T_["completeness"]
        bad = {s_: n for s_, n in comp["by_status"].items() if s_ in ("missing", "stale", "incomplete", "no_reference")}
        if bad:
            return T_, None, f"runs {bad} must be run or re-run, never analysed ({sub}/completeness.json)"
        nf = [r for r in comp["runs"] if r["status"] != "OK" and not r.get("final")]
        if nf:
            return T_, None, f"{len(nf)} failed runs without their retry (final: false)"
        return T_, loader.read_tables(self.out / sub), None

    def analysis(self, back):                                           # 4: G2 file, entropy, B: frozen (A5)
        from cvvbench.protocol import analysis as A
        return A.Analysis(analysed(back), self.cfg, A.tuning_from_record(self.recs),
                          audits=self.audits if self.audits.exists() else None,
                          b1_1547_status=self.info["b1_1547"], arm_status=self.arm_status,
                          audit_data=self.audit_data,                   # both always passed: nothing skipped
                          descriptive=self.descriptive, probes=self.probes)

    def probe_inputs(self, *backs) -> "Probes":
        """A5 §19.2: one entry per run (not per metric cell) of an arm with an estimate, from the run tables given."""
        seen, rows = set(), []
        for b in backs:
            for r in b["runs"]:
                if r["run_id"] not in seen and r["arm"] not in NO_ESTIMATE:
                    seen.add(r["run_id"]); rows.append(r)
        return Probes(self.results / "runs", [(r, self._spec_of[r["run_id"]]) for r in rows])

    def descriptive_input(self, T: dict, back: dict) -> tuple[dict | None, str | None]:
        """A5 §16.2 / §16.5: the run-table rows of DESCRIPTIVE_ROLES, D4 per role (core and safety pair, 33-ii),
        S-T (tuning.st_scores) and the tuning / S-T runs for the KR-5 scan. Descriptive only: never in a code."""
        from cvvbench.runner import loader, tuning
        keep = [r for r in back["runs"] if r.get("cell_role") in DESCRIPTIVE_ROLES]
        ids = {r["run_id"] for r in keep}
        d4 = {role: {k[3]: v for k, v in T["d4_role"].items() if k[0] == role and k[2] == "33-ii"}
              for role in ("core", "safety_pair")}
        st = None
        if self.st_rows:
            try:
                st = tuning.st_scores({f: self.recs[f] for f in FEEDERS}, self.results / "runs", self.offline_dir,
                                      self.results / "tuning")
            except loader.IncompleteRunsError as e:
                return None, f"S-T: {e}"
        kr5 = []                                                        # tuning trials and S-T runs: their manifests
        from cvvbench.data import seeds
        roots = [self.results / "tuning"] + ([self.results / "runs" / f / seeds.TP_CELL[f] for f in FEEDERS]
                                             if self.st_rows else [])    # S-T runs lie in the TP cells
        for root in roots:
            for mp in sorted(root.rglob("manifest.json")) if root.exists() else []:
                man = json.loads(mp.read_text()); sp = man.get("spec") or {}
                role = sp.get("cell_role")
                kr5.append(dict(role=role, cell_role=role, feeder=sp.get("feeder"), cell=sp.get("cell"), arm=sp.get("arm"),
                                draw=sp.get("draw"), seed=sp.get("seed"), status=man.get("status"),
                                run_id=man.get("run_id"), projection=sp.get("projection"), n_osc=man.get("n_osc"),
                                n_osc_ticks=man.get("n_osc_ticks"), n_br=man.get("n_br")))
        trials = [dict(feeder=f, arm=a, hp_key=f"trial{t['trial']}", n_osc=t.get("n_osc"))   # FR §9.10 item 1
                  for f in FEEDERS for a, v in (self.recs[f].get("arms") or {}).items()   # B0 too: 1 trial
                  for t in v.get("trials") or []]
        return dict(runs=keep, windows=[w for w in back["windows"] if w["run_id"] in ids],
                    days=[d for d in back["days"] if d["run_id"] in ids], d4=d4, st=st, kr5_other=kr5,
                    osc_excerpts=self.osc_excerpts(), tuning_trials=trials), None

    def osc_excerpts(self) -> dict:
        """{run_id: [excerpt or None per n_osc event]} of every evaluation run folder with an excerpt
        (A8_wave2_report.md §21.1; A5 audit_osc_event) of an arm with an estimate (B1 and B_nc have no X~ and are
        not audited). Runs without one are absent (A5: 'not audited')."""
        from cvvbench.runner import osc_record
        out, root = {}, self.results / "runs"
        for d in sorted({p.parent for p in root.rglob("osc_event_*.npz")}) if root.exists() else []:
            mp = d / "manifest.json"
            if not mp.exists():
                continue
            man = json.loads(mp.read_text())
            if man.get("n_osc") and (man.get("spec") or {}).get("arm") not in ("B1", "B_nc"):   # no estimate: not audited
                out[man["run_id"]] = osc_record.read_excerpts(d, man["n_osc"])
        return out

    def merge_mv_escalation(self) -> str | None:
        """§A6.3: F's untuned arms tuned on TP-2 first; None, or the reason the record cannot be used."""
        from cvvbench.runner import matrix, tuning
        p = self.results / "tuning_record" / "mvrural_x2_escalation.json"
        if not p.exists():
            return (f"MV-mix escalation triggered; its tuning record {p.name} is missing "
                    "(tuning.escalation_record)")
        self.recs = dict(self.recs, mvrural_x2=tuning.merge_escalation_record(
            self.recs["mvrural_x2"], json.loads(p.read_text()), self.rsha["mvrural_x2"]))
        self.esc_sha = _sha(p)
        self.arm_status = matrix.arm_status(self.recs)
        return None

    def escalation_rows(self, esc: dict):
        from cvvbench.runner import matrix
        return matrix.escalation_rows(esc["triggered"], self.rm, self.recs)

    def audit_rows(self, aud: dict) -> list:
        from cvvbench.runner import matrix
        return matrix.audit_rows(aud["comparators"], self.rm) if aud["cells"] else []


def check_launcher(results: pathlib.Path, esc: dict | None = None, aud: dict | None = None) -> str | None:
    """The launcher's recorded decisions (launch/decisions.json), if any, must equal the analysis' own."""
    p = results / DECISIONS
    if not p.exists():
        return None
    rec = json.loads(p.read_text())
    for k, mine in (("escalation", esc), ("audit", aud)):
        if mine is not None and k in rec and rec[k] != json.loads(json.dumps(mine)):
            return f"the launcher's {k} decision {rec[k]} differs from the analysis' {mine}"
    return None


def check_folders(results: pathlib.Path) -> None:
    """A10 R-2 residue: after a real freeze the record must be verifiable both ways, so launch/decisions.json (the
    launcher's hashes) and tuning/ (the re-derivation) must exist. Synthetic dry runs (SYNTHETIC_SESSION) are exempt."""
    if SYNTHETIC_SESSION:
        return
    for need in (results / DECISIONS, results / "tuning"):
        if not need.exists():
            raise AnalysisRefused(f"{need} is missing: the tuning record cannot be verified (A10 R-2); analyse the "
                                  "launcher's results folder")


def run(results, out) -> dict:
    results, out = pathlib.Path(results).resolve(), pathlib.Path(out).resolve()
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
                man["outputs"][p.relative_to(out).as_posix()] = _sha(p)
        _json(man, out / "manifest.json")
        return man

    try:
        check_folders(results)                                          # A10 R-2 residue (after the lock)
        S = Session(results, out)                                       # 2
        man["inputs"]["tuning_record"] = S.rsha
        esc_p = results / "tuning_record" / "mvrural_x2_escalation.json"
        man["inputs"]["tuning_record_check"] = dict(                     # A10 R-2
            hash=check_record_shas(results, {**{f"{f}.json": s for f, s in S.rsha.items()},
                                             **({esc_p.name: _sha(esc_p)} if esc_p.exists() else {})}),
            rederived=rederive_records(results, S.recs, esc_p))
        rows, info, rm = S.rows, S.info, S.rm
        planned = [r for r in rm["runs"] if r.get("cell_role") == "core"]
        man["checkpoint"] = info["checkpoint"]; man["b1_1547"] = info["b1_1547"]; man["arm_status"] = info["arm_status"]
        man["inputs"]["audits"] = _sha(S.audits) if S.audits.exists() else None
        man["analysed_roles"] = list(ANALYSED_ROLES)

        T, back, why = S.load(rows, "tables")
        if why:
            return finish("incomplete: " + why)
        an = S.analysis(back)
        esc = escalation_decision(an, info["checkpoint"])               # A5's point-form rule
        trig = esc["triggered"]
        man["escalation_triggered"] = trig
        if trig:                                                        # the rule, never an argument, adds rows
            if "MV-mix" in esc["runnable"]:
                why = S.merge_mv_escalation()
                if why:
                    return finish("incomplete: " + why)
                man["inputs"]["tuning_record_escalation"] = {"mvrural_x2": S.esc_sha}
                man["arm_status"] = S.arm_status
            er, est = S.escalation_rows(esc)
            man["escalation_rows"] = est
            planned += [r for c in esc["runnable"] for r in matrix.escalation(c, dict(seeds=rm["ladder"]["seeds"],
                        mv_months=rm["ladder"]["mv_months"])) if r["cell_role"] == "escalation"]
            rows = rows + er
            T, back, why = S.load(rows, "tables")
            if why:
                return finish(f"incomplete: escalation {est}: " + why)
            an = S.analysis(back)
            again = escalation_decision(an, info["checkpoint"])["triggered"]
            if again != trig:
                raise RuntimeError(f"escalation rule changed between passes: {trig} -> {again}")
        man["escalation"] = {c: e["status"] for c, e in an.escalation.items()}
        desc, why = S.descriptive_input(T, back)                        # A5 §16.5: outside every family
        if why:
            return finish("incomplete: " + why)
        S.descriptive = desc
        S.probes = S.probe_inputs(back)                                 # D1-D3, diagnostic only (A5 §19.2)
        an = S.analysis(back)
        res = an.run()
        aud = audit_decision(res, esc)
        man["audit_cells"] = aud["audited"]
        why = check_launcher(results, esc, aud)
        if why:
            return finish("incomplete: " + why)
        if aud["cells"]:                                                # 5: audit seeds (branch audit), frozen generator
            _, aback, why = S.load(S.audit_rows(aud), "tables/audit")
            if why:
                return finish(f"incomplete: audit of {aud['cells']}: " + why)
            S.audit_data = A.Data(aback["runs"], aback["windows"], aback["days"])
            S.probes = S.probe_inputs(back, aback)
            an = S.analysis(back)                                       # part (c) computed from tables/audit/ (A5)
            res = an.run()
        man["inputs"]["analysis"] = an.inputs                           # G2 path + sha256, entropy, B, audits
        hp_table = S.hp_table()
        recs = S.recs
        offline_dir = S.offline_dir
        ran = {(r["feeder"], r["cell"], r["arm"], r.get("variant") or "") for r in rows}
        dropped = [r for r in planned if (r["feeder"], r["cell"], r["arm"], r.get("variant") or "") not in ran]
        codes = {k: res[k] for k in res if k != "abstract"}
        _json(codes, out / "codes.json")
        if isinstance(res.get("diagnostics"), dict):                    # A5 §19.2: D1-D3 CSV (diagnostic only)
            (out / "tables").mkdir(parents=True, exist_ok=True)
            A.write_diagnostics_csv(res["diagnostics"], out / "tables" / "diagnostics.csv")
        _json(res["abstract"], out / "abstract.json")
        if isinstance(res["abstract"], dict) and isinstance(res["abstract"].get("text"), str):
            (out / "abstract.txt").write_text(res["abstract"]["text"] + "\n", encoding="utf-8", newline="\n")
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
