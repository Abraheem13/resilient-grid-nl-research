"""Analysis driver (A10 B-1; FR D-027 §1-§4, §7-§9), owner A5.

    run tables (docs/RUN_TABLES.md: runs, windows; + days, see DAY_COLS)  ->  Paired / BlockRatio per contrast
    ->  Intervals by the cell's FIXED procedure list  ->  Contrasts / NI / difference tests  ->  families F2-F5, E
    (rosters from thresholds.yaml `families`, any other roster refused)  ->  labels  ->  Tab. S-ALL marks.

Everything that decides a code is read from thresholds.yaml (`load_config`): procedures per cell, evaluation draw
ids, comparator set C- and reference set, rosters and Holm sizes, the failed-run rule. Nothing is chosen from the
data's shape: a missing draw raises (A10 F-4), a missing input raises (A10 F-1 to F-3).
Synthetic data only before the freeze (blinding); after the freeze `entropy=None` uses the frozen analysis entropy.
"""
from __future__ import annotations

import pathlib
from collections import defaultdict

import numpy as np
import yaml

from ..runner import manifest
from . import g2_inputs as G2
from . import outcomes as O
from . import stats as S
from . import tables as TB

# ------------------------------------------------------------------------------------------------- configuration
PROC_NAMES = {"hierarchical_bootstrap": ("hier_boot", None), "two_stage_bootstrap": ("two_stage", None),
              "block7": ("block7", None), "block28": ("block28", None),
              "draw_t_df4": ("draw_t", 4), "draw_t_df2": ("draw_t", 2)}
PROC_KEY = {"33-i": "33-i", "33-ii": "33-ii", "33-ii-T5": "33-ii", "33-iii": "33-iii",
            "MV-mix:ii": "MV-mix_windows", "MV-mix:iii": "MV-mix_windows", "MV-mix:background": "MV-mix_background"}
MATRIX_CELL = {"33-i": "33-i", "33-ii": "33-ii", "33-ii-T5": "33-ii", "33-iii": "33-iii",
               "MV-mix:ii": "MV-mix", "MV-mix:iii": "MV-mix", "MV-mix:background": "MV-mix"}
WHOLE_RUN = ("33-i", "MV-mix:background")
# (roster cell, roster endpoint) -> (metric cell, metric)
ENDPOINT = {("33-i", "J_exc"): ("33-i", "cost"), ("33-ii", "J_exc_W"): ("33-ii", "cost"),
            ("33-iii", "J_post"): ("33-iii", "cost"), ("33-ii-T5", "J_exc_W_T5"): ("33-ii-T5", "cost"),
            ("MV-mix", "J_exc_background"): ("MV-mix:background", "cost"), ("MV-mix", "J_exc_W_ii"): ("MV-mix:ii", "cost"),
            ("MV-mix", "J_post_iii"): ("MV-mix:iii", "cost")}
for _c in ("33-i", "33-ii", "33-iii", "33-ii-T5"):
    for _m in ("VM", "VI"):
        ENDPOINT[(_c, _m)] = (_c, _m)
for _w, _mc in (("background", "MV-mix:background"), ("ii", "MV-mix:ii"), ("iii", "MV-mix:iii")):
    for _m in ("VM", "VI"):
        ENDPOINT[("MV-mix", f"{_m}_{_w}")] = (_mc, _m)
TEST = {"tost": "tost", "vm_ni": "vm_ni", "tost_half_ceiling": "half_ceiling"}
VARIANT_ARM = {"L30": "_30min", "Linf": "_inf", "1547": "_1547"}   # = runner.loader.VARIANT_SUFFIX (B8_30min,
B1_1547 = "B1_1547"                                                # B8_inf; B1_1547, FR B24/B25 §8.11)
DESCRIPTIVE_ARMS = (B1_1547,)          # shown in Tab. S-ALL, never marked, outside every family (FR §8.11)
RANK_MC = {"33-i": ("33-i",), "33-ii": ("33-ii",), "33-iii": ("33-iii",),
           "MV-mix": ("MV-mix:background", "MV-mix:ii", "MV-mix:iii")}      # A6 §1.4 ranking terms, on evaluation draws
EVAL_BEST_LABEL = "comparator chosen on evaluation draws; descriptive, not the pre-specified test"   # FR §8.12
R_LABEL = "R-comparator contrast; descriptive, outside every family"                               # D-027 item 9
B1_1547_CLAUSE = {"same": "the best droop within the standard's ranges was the same configuration",
                  "none": "no tuning trial lay within the standard's ranges",
                  "wall": "the best droop within the standard's ranges was not run (wall time)"}   # FR §8.7
DAY_COLS = ("run_id", "metric_cell", "day", "num", "den", "kept", "VM", "VI")   # proposed to A8 (whole-run cells)


def load_config(th: dict | None = None) -> dict:
    """Normalised analysis configuration from thresholds.yaml (or a dict of the same shape, for synthetic tests).
    Raises on anything incomplete or inconsistent (holm sizes, draw-t df, C- membership)."""
    if th is None:
        th = yaml.safe_load((manifest.PREREG / "thresholds.yaml").read_text())
    st, fam, dr = th["statistics"], th["families"], th["draws"]
    procs = {}
    for mc, key in PROC_KEY.items():
        names = st["procedures"][key]
        procs[mc] = [PROC_NAMES[n] for n in names]
        nd = len(dr["evaluation"][MATRIX_CELL[mc]])
        for name, df in procs[mc]:
            if df is not None and df != nd - 1:
                raise ValueError(f"{mc}: {name} df {df} != n_draws - 1 = {nd - 1}")
    cset = {k: list(v) for k, v in st["comparator_set"].items()}
    for k, v in cset.items():
        bad = [a for a in v if a in O.NEVER_REFERENCE]
        if bad:
            raise ValueError(f"comparator_set[{k}] holds {bad} (D-027 §2)")
    ref = st["item9_reference_set"]
    if ref != "same_as_comparator_set":
        raise ValueError(f"item9_reference_set {ref!r}: only 'same_as_comparator_set' is ruled (D-027 §7)")
    rosters = {}
    for f in ("F2", "F3", "F4", "F5", "E"):
        rosters[f] = [_norm_entry(e) for e in fam[f]]
    for f, n in fam["holm_sizes"].items():
        if len(rosters[f]) != n:
            raise ValueError(f"{f}: roster has {len(rosters[f])} entries, holm_sizes says {n}")
    fr = st["failed_runs"]["inconclusive_if"]
    Bs = {int(st[k]["B"]) for k in ("bootstrap_5draw", "bootstrap_3draw", "bootstrap_33i")}
    if len(Bs) != 1:
        raise ValueError(f"bootstrap B differs between procedures {sorted(Bs)} (D-024 item 3: one B)")
    return dict(procedures=procs, draws={k: [int(x) for x in v] for k, v in dr["evaluation"].items()},
                seeds=[int(s) for s in dr["evaluation_seed_ids"]], comparator_set=cset, rosters=rosters,
                fail_share=float(fr["failed_share_of_arm_runs_in_cell_ge"]), fail_whole_draw=bool(fr["or_whole_draw_lost"]),
                three_draw_label=st["three_draw_row_label"], B=Bs.pop(), simulated_rates=st.get("simulated_rates"))


def _norm_entry(e: dict) -> dict:
    mc, metric = ENDPOINT[(e["cell"], e["endpoint"])]
    test = f"diff_{metric}" if e["test"] == "difference" else TEST[e["test"]]
    return dict(cell=mc, arm=e["arm"], vs=e["comparator"], metric=metric, test=test)


def check_constants(th: dict | None = None) -> list:
    """A10 item 4: code constants against thresholds.yaml. Returns the mismatches (empty = all equal)."""
    if th is None:
        th = yaml.safe_load((manifest.PREREG / "thresholds.yaml").read_text())
    st = th["statistics"]; bad = []
    def eq(name, code, yml):
        if not np.isclose(float(code), float(yml)):
            bad.append((name, code, yml))
    eq("FLOOR", S.FLOOR, st["floor_pct_Jnc"]); eq("DELTA_K2", S.DELTA_K2, st["delta_K2"])
    eq("TIE_ABS", S.TIE_ABS, st["tost"]["abs_margin_pct_Jnc"]); eq("ALPHA", S.ALPHA, st["tost"]["alpha_per_side"])
    eq("VM_NI", S.VM_NI, st["vm_noninferiority_upper_ci"]); eq("ci_level", 0.95, st["ci_level"])
    eq("B_MAIN", S.B_MAIN, st["bootstrap_5draw"]["B"]); eq("B_3DRAW", S.B_3DRAW, st["bootstrap_3draw"]["B"])
    eq("B_33I", S.B_33I, st["bootstrap_33i"]["B"]); eq("B_G2", S.B_G2, st["bootstrap_g2"]["B"])
    eq("TRIGGER_CI", S.TRIGGER_CI, st["exceeds_prediction"]["claim_ci_level"])
    eq("E_HALF_CEILING", S.E_HALF_CEILING, st["half_ceiling_tost"]["margin_factor"])
    if list(S.BLOCK_DAYS) != list(st["bootstrap_33i"]["block_days"]):
        bad.append(("BLOCK_DAYS", S.BLOCK_DAYS, st["bootstrap_33i"]["block_days"]))
    if {f"block{L}": L for L in S.BLOCK_DAYS} != S.BLOCK_PROCS:
        bad.append(("BLOCK_PROCS", S.BLOCK_PROCS, S.BLOCK_DAYS))
    for L, n in st["bootstrap_33i"]["blocks"].items():
        eq(f"n_blocks({L})", S.n_blocks(int(L)), n)
    for k, df in (("normal", None), ("t_df4", 4), ("t_df2", 2)):
        iv = S.Interval("x", 0.0, (0, 0), (0, 0), 1.0, df)
        if abs(S.required_margin(iv) - float(st["required_margin_se"][k])) > 0.006:
            bad.append((f"required_margin_se.{k}", round(S.required_margin(iv), 3), st["required_margin_se"][k]))
    ts = st["tab_s_all"]
    if tuple(ts["reference_block"]) != TB.REFERENCE_ARMS:
        bad.append(("REFERENCE_ARMS", TB.REFERENCE_ARMS, ts["reference_block"]))
    eq("CPU_TOL", 100 * TB.CPU_TOL, ts["cpu_time"]["joint_best_within_pct"])
    for k in ("bootstrap_5draw", "bootstrap_3draw", "bootstrap_33i"):
        if "per_window" in str(st[k]).replace("windows_within", ""):
            bad.append((k, "seeds per window", st[k]))
    if st.get("seed_resampling_unit") != "run":
        bad.append(("seed_resampling_unit", "run", st.get("seed_resampling_unit")))
    return bad


# ------------------------------------------------------------------------- tuning input (A6_tuning_schedules §1.4)
FEEDER_CELLS = {"case33bw": ("33-i", "33-ii", "33-iii"), "mvrural_x2": ("MV-mix",)}
RANK_TERMS = {"33-i": ("m_i",), "33-ii": ("m_ii",), "33-iii": ("m_iii",), "MV-mix": ("m_i", "m_ii", "m_iii")}
EXCESS_TERM = {"33-i": "m_i", "33-ii": "m_ii", "33-ii-T5": "m_ii", "33-iii": "m_iii",
               "MV-mix:background": "m_i", "MV-mix:ii": "m_ii", "MV-mix:iii": "m_iii"}
TERM_KEYS = ("m_i", "m_ii", "m_iii")


def _winner_terms(arm: str, a: dict):
    """(status, terms) of one arm of an A8 tuning record. Accepted layouts: a['selection'] with 'status' and the
    winner's means over the 3 draws under a['selection']['terms'] or a['winner_terms'] (m_i, m_ii, m_iii, VM); an
    untuned arm (B0) may give a['terms'] directly with no selection."""
    sel = a.get("selection", {})
    st = sel.get("status", a.get("status", "OK"))
    if st != "OK":
        return st, None
    t = sel.get("terms") or a.get("winner_terms") or a.get("terms")
    if t is None or any(k not in t or t[k] is None for k in TERM_KEYS):
        raise ValueError(f"tuning record: arm {arm} lacks the winner's {TERM_KEYS} (A8 prompt 2026-12-24 item 2)")
    return "OK", {k: float(t[k]) for k in TERM_KEYS}


def tuning_from_record(records: dict) -> dict:
    """{feeder: A8 tuning record} -> the driver's `tuning` input, by the A6 §1.4 rule (no VM penalty):
    rank J = the cell's own family mean on the tuning windows (m_ii 33-ii, m_iii 33-iii, m_i 33-i; the equal-weight
    mean of the three for MV-mix); TOST excess = each ENDPOINT's own family mean (EXCESS_TERM). An arm without a
    feasible configuration is kept with J = +inf and infeasible=True (excluded from the choice, not an error)."""
    out = {}
    for feeder, rec in records.items():
        if feeder not in FEEDER_CELLS:
            raise ValueError(f"unknown tuning feeder {feeder}")
        terms = {a: _winner_terms(a, v) for a, v in rec["arms"].items()}
        for cell in FEEDER_CELLS[feeder]:
            sc = {}
            for a, (st, t) in terms.items():
                if t is None:
                    sc[a] = dict(J=float("inf"), excess={}, infeasible=True, status=st)
                    continue
                J = float(np.mean([t[k] for k in RANK_TERMS[cell]]))
                ex = {mc: t[EXCESS_TERM[mc]] for mc, c in MATRIX_CELL.items() if c == cell}
                sc[a] = dict(J=J, excess=ex, infeasible=False, status="OK", terms=t)
            out[cell] = sc
    return out


# ------------------------------------------------------------------------------------------------- data assembly
def arm_id(row: dict) -> str:
    return str(row["arm"]) + VARIANT_ARM.get(str(row.get("variant") or ""), "")


def _ok(row) -> bool:
    return row["status"] == "OK"


class Data:
    """Index over the run tables (lists of dicts; pandas rows via .to_dict('records'))."""

    def __init__(self, runs: list, windows: list, days: list):
        self.runs = defaultdict(dict)                # (mc, arm) -> {(draw, seed): row}
        for r in runs:                               # A8 §19.3: two runs with one key never replace each other
            k = (int(r["draw"]), int(r["seed"])); slot = self.runs[(r["metric_cell"], arm_id(r))]
            if k in slot:
                o = slot[k]
                raise ValueError(f"Data: two runs with the key {(r['metric_cell'], arm_id(r)) + k}: run ids "
                                 f"{o.get('run_id')} ({o.get('cell_role')}) and {r.get('run_id')} ({r.get('cell_role')}); "
                                 "one role per Data (the safety pair and the secondaries go to `descriptive`)")
            slot[k] = r
        self.win = defaultdict(list)                 # (run_id, mc) -> rows sorted by w
        for w in windows:
            if w["kind"] != "run":
                self.win[(w["run_id"], w["metric_cell"])].append(w)
        for (rid, mc), v in self.win.items():
            v.sort(key=lambda w: int(w["w"]))
            if len({int(w["w"]) for w in v}) != len(v):
                raise ValueError(f"Data: window rows repeated for run {rid}, {mc}")
        self.day = defaultdict(list)
        for d in days:
            self.day[(d["run_id"], d["metric_cell"])].append(d)
        for (rid, mc), v in self.day.items():
            v.sort(key=lambda d: int(d["day"]))
            if len({int(d["day"]) for d in v}) != len(v):
                raise ValueError(f"Data: day rows repeated for run {rid}, {mc}")

    def arms(self, mc):
        return sorted({a for (m, a) in self.runs if m == mc})

    def failures(self, mc, arm, draws, seeds) -> dict:
        """D-027 §4 for one arm in one metric cell: failed (draw, seed) pairs, CERT_BREACH, the 10 % / whole-draw rule."""
        rr = self.runs.get((mc, arm))
        if rr is None:
            raise ValueError(f"{mc}: arm {arm} has no runs")
        exp = [(d, s) for d in draws for s in seeds]
        missing = [k for k in exp if k not in rr]
        if missing:                                  # absent from the tables: an error, never a failure (A10 F-4)
            raise ValueError(f"{mc} {arm}: runs missing from the tables {missing[:5]}{'...' if len(missing) > 5 else ''}"
                             " (a failed run is a row with its failure status, D-027 §4)")
        extra = [k for k in rr if k not in exp]
        if extra:
            raise ValueError(f"{mc} {arm}: runs outside the listed draws/seeds {extra[:5]} (D-027 §5)")
        failed = [k for k in exp if not _ok(rr[k])]
        lost = [d for d in draws if all((d, s) in failed for s in seeds)]
        cert = any(rr[k]["status"] == "CERT_BREACH" for k in failed if k in rr)
        return dict(failed=failed, k=len(failed), whole_draw=lost, cert_breach=cert)


AUDIT_FORMAT = "cvvbench.audits/2"       # A8_wave2_report §18.1: part (a) only
AUDIT_KEYS = ("a_no_label_leak",)        # (b), (c), (d) are computed here, never typed in
AUDIT_COMPUTED = ("b_budget_flags_reported", "c_audit_estimate", "d_not_below_u1_beyond_ci")
AUDIT_NOT_RUN = "not run"
BUDGET_COLS = ("memory_S", "writes_U")   # arms.csv (docs/RUN_TABLES.md Table 4): S and U of protocol.budget
NO_ESTIMATOR = ("B_nc", "B1")            # runner.loader.NO_ESTIMATOR: S and U may be empty by design


def read_audits(path) -> dict:
    """The audit's result file: JSON {"format": "cvvbench.audits/2", "audits": {metric cell: {a_no_label_leak:
    bool}}} (item 9 (a), test_no_label_leak on the frozen tree: the one part code cannot compute). Parts (b), (c),
    (d) are computed by the analysis (`audit_budget`, `audit_estimate`, `audit_u1`); a file that carries any of them,
    or any other key, or format /1, is refused. A cell absent from the file reads 'not run'."""
    import json
    import pathlib
    doc = json.loads(pathlib.Path(path).read_text())
    if doc.get("format") != AUDIT_FORMAT:
        raise ValueError(f"{path}: audit file format {doc.get('format')!r}, expected {AUDIT_FORMAT} (part (a) only)")
    for mc, a in doc["audits"].items():
        if mc not in MATRIX_CELL or not isinstance(a, dict):
            raise ValueError(f"{path}: {mc} is not a metric cell")
        typed = [k for k in a if k in AUDIT_COMPUTED]
        other = [k for k in a if k not in AUDIT_KEYS and k not in AUDIT_COMPUTED]
        if typed:
            raise ValueError(f"{path}: audit of {mc}: {typed} are computed by the analysis, never typed in")
        if other or "a_no_label_leak" not in a or not isinstance(a["a_no_label_leak"], bool):
            raise ValueError(f"{path}: audit of {mc} must be exactly {{a_no_label_leak: bool}}, got {sorted(a)}")
    return doc["audits"]


def _same_ceiling(a: dict, b: dict) -> bool:
    keys = ("mean", "lo", "hi", "t_lo", "t_hi")
    return all(k in a and k in b and float(a[k]) == float(b[k]) for k in keys)


class FrozenInputError(ValueError):
    """After the freeze an analysis input differs from its frozen source (A10 recheck N-1)."""


class Analysis:
    def __init__(self, data: Data, cfg: dict, tuning: dict, ceilings: dict | None = None, *,
                 other_weightings: dict | None = None, entropy: int | None = None, B: int | None = None,
                 audits=None, b1_1547_status: dict | None = None, g2_file=None, arm_status: dict | None = None,
                 audit_data: "Data | None" = None, arm_budget: dict | None = None, descriptive: dict | None = None,
                 probes: list | None = None, probe_truth: dict | None = None):
        """tuning: {matrix cell: {arm: dict(J=<score on the cell's tuning windows>, excess=<per-window-mean excess
        over U1 on the tuning draws, % J_nc>)}}.
        Inputs bound by the freeze (A10 recheck N-1). After the freeze (manifest.frozen()):
          ceilings / other_weightings: read from configs/analysis/g2_inputs.yaml (g2_inputs.load); values passed
            here must equal the file, else FrozenInputError; g2_file must be the default path;
          entropy: None or statistics.analysis_entropy (stats.frozen_entropy); B: None or thresholds.yaml B;
          audits: the audit's result file (path, `read_audits`) or None; a dict is refused;
          arm_budget: {"memory_S": {metric cell: {arm: S}}, "writes_U": {...}} = loader.extras_from_arms(arms.csv
            rows), for audit part (b); other keys are ignored; None: part (b) not run;
          descriptive: O-19a (FR §9.8): {"runs", "windows", "days": run-table rows of the roles safety_pair,
            secondary_2, secondary_3; "d4": {"core" | "safety_pair": {arm: D4 columns}}; "st": S-T values
            (`secondary_t`); "kr5_other": rows of other projected runs (tuning, S-T) for the KR-5 scan;
            "osc_excerpts": {run_id: [A8's excerpt per n_osc event]} (`audit_osc_event`); "tuning_trials": rows
            {feeder, arm, hp_key, n_osc} (`tuning_osc_removed`)}. Descriptive
            only: out["descriptive"]; KR-5 events in out["KR5"] (core, audit and these runs);
          probes: D1-D3 inputs [{"run": run row, "probe": loader.read_probe(...) or None}] -> out["diagnostics"]
            (`diagnostics`; diagnostic only); probe_truth: {feeder: SyntheticTruth} in tests, else the frozen feeder;
          escalated cells: never an argument; they follow from the point-form rule on the core data (`escalation`).
        Before the freeze (synthetic work) ceilings / audits may be passed as dicts; None reads the file."""
        self.d, self.cfg, self.tuning = data, cfg, tuning
        self.arm_status = {f: dict(v) for f, v in (arm_status or {}).items()}    # matrix.arm_status (A8)
        for f in self.arm_status:
            if f not in FEEDER_CELLS:
                raise ValueError(f"arm_status: unknown feeder {f}")
        self.audit_data = audit_data                                             # audit runs (matrix.audit_rows)
        self.descriptive = dict(descriptive) if descriptive is not None else None
        self.probes, self.probe_truth = probes, probe_truth                     # D1-D3 (diagnostic only)
        self.role_data = _role_data(self.descriptive) if self.descriptive else {}  # raises on a duplicate key
        self.arm_budget = None if arm_budget is None else {k: {m: dict(v) for m, v in (arm_budget.get(k) or {}).items()}
                                                            for k in BUDGET_COLS}      # arms.csv S, U (part (b))
        self.frozen = manifest.frozen()
        self.inputs = {}
        self._bind(ceilings, other_weightings, entropy, B, audits, g2_file)
        self.b1_1547_status = dict(b1_1547_status or {})
        self._fail = {}
        self.escalated = set()
        for (mc, a) in list(self.d.runs):
            if MATRIX_CELL[mc] in tuning and a in self.infeasible(MATRIX_CELL[mc]):
                raise ValueError(f"{mc}: arm {a} has '{O.NO_FEASIBLE}' but has evaluation runs (launcher and "
                                 "analysis must use the same rule)")
        self.comparator = {c: self.select_comparator(c) for c in tuning}      # first pass: the cell's own C-
        self.comparator_R = dict(self.comparator)
        self.escalation = self._escalation_rule()                             # §A6.3 point form, from the data
        self.escalated = {c for c, e in self.escalation.items() if e["run"]}
        for c in self.escalated:
            self.comparator[c] = self.select_comparator(c)                    # re-selected from F- (D-027 item 9)

    # ----- A10 recheck N-1: the freeze binds every input
    def _bind(self, ceilings, other, entropy, B, audits, g2_file):
        fz = self.frozen
        if fz and g2_file is not None and pathlib.Path(g2_file).resolve() != G2.PATH:
            raise FrozenInputError(f"after the freeze the G2 inputs come from {G2.PATH} only")
        if ceilings is None or fz:
            fc, fo, fp, fsha = G2.load(g2_file)
            self.inputs["g2"] = dict(path=str(fp), sha256=fsha)
            if ceilings is not None:
                if set(ceilings) != set(fc) or not all(_same_ceiling(ceilings[k], fc[k]) for k in fc):
                    raise FrozenInputError("ceilings differ from configs/analysis/g2_inputs.yaml (A10 recheck N-1)")
            if other is not None and G2.means(other) != G2.means(fo):
                raise FrozenInputError("other weightings differ from configs/analysis/g2_inputs.yaml (A10 recheck N-1)")
            ceilings, other = fc, fo
        else:
            self.inputs["g2"] = dict(path=None, note="passed as an argument (pre-freeze, synthetic)")
        self.ceilings = ceilings
        self.other = G2.means(other)
        if fz:
            fe = S.frozen_entropy()
            if entropy is not None and int(entropy) != fe:
                raise FrozenInputError("entropy differs from statistics.analysis_entropy (A10 recheck N-1)")
            if B is not None and int(B) != self.cfg["B"]:
                raise FrozenInputError(f"B = {B} differs from thresholds.yaml B = {self.cfg['B']} (A10 recheck N-1)")
            if isinstance(audits, dict):
                raise FrozenInputError("audits are read from the audit's result file after the freeze (A10 recheck N-1)")
            entropy = fe
        self.entropy = entropy
        self.B = int(self.cfg["B"] if B is None else B)
        self.inputs.update(entropy="frozen" if fz else ("argument" if entropy is not None else "placeholder"), B=self.B)
        self.audit_file = None
        if isinstance(audits, dict):          # a status is never an input: (c) needs the audit runs (A8 item 5)
            raise FrozenInputError("audits are read from the audit's result file and the audit runs, never given as "
                                   "statuses (A10 recheck N-1)")
        if audits is not None:
            self.audit_file = read_audits(audits)
            self.inputs["audits"] = dict(path=str(audits), sha256=G2.sha256(audits))

    # ----- arms without a feasible configuration (D-022 item 8; tuning.all_trials_infeasible)
    def infeasible(self, cell: str) -> set:
        """Arms of the cell's tuning scores marked infeasible; B7 and B8's variants follow B8 (B7 reuses B8)."""
        nf = {a for a, v in self.tuning.get(cell, {}).items() if v.get("infeasible")}
        for f, st in self.arm_status.items():          # matrix.arm_status: base arm names, every cell of the feeder
            if cell in FEEDER_CELLS[f]:
                nf |= {a for a, v in st.items() if v == O.NO_FEASIBLE}
        if "B8" in nf:
            nf |= {"B7", "B8_30min", "B8_inf"}
        return nf

    def _nf(self, mc: str, *arms) -> list:
        bad = self.infeasible(MATRIX_CELL[mc])
        return [a for a in arms if a in bad]

    # ----- D-027 §2, §9
    def cset(self, cell: str) -> list:
        return self.cfg["comparator_set"]["escalated_cell" if cell in self.escalated else cell]

    def _r_cset(self, cell):
        return self.cfg["comparator_set"][cell]

    def _escalation_rule(self) -> dict:
        """§A6.3 reduced-arm escalation, point form (D-023 O-1): a cell whose C- is not already F- is escalated if
        N3's point estimate is below every arm of its C- (= R-) in any of its F2 cost slots (MV-mix: 3 slots; issue
        list). The F- arms then must be in the tables ('run'); none present = 'triggered, not run'; some = error.
        F- runs in a cell without the trigger are an error: the escalation is never chosen by hand."""
        F = self.cfg["comparator_set"]["escalated_cell"]; out = {}
        slots = defaultdict(list)
        for e in self.cfg["rosters"]["F2"]:
            if e["test"] == "tost":
                slots[MATRIX_CELL[e["cell"]]].append(e["cell"])
        for cell in self.tuning:
            R = self._r_cset(cell)
            if set(R) == set(F) or cell not in slots:
                continue
            nf = self.infeasible(cell)
            if "N3" in nf:
                out[cell] = dict(triggered=False, run=False, slots={}, status=f"not applicable (N3: {O.NO_FEASIBLE})")
                continue
            R = [r for r in R if r not in nf]                    # an infeasible arm counts as not beating N3
            extra = [a for a in F if a not in R and a not in nf and a not in self._r_cset(cell)]
            point = {}
            for mc in slots[cell]:
                est = {}
                for r in R:
                    est[r] = self._pe(mc, "N3", r)
                point[mc] = dict(est=est, below_every=all(np.isfinite(v) and v < 0 for v in est.values()))
            trig = any(v["below_every"] for v in point.values())
            have = [a for a in extra if all((mc, a) in self.d.runs for mc in slots[cell])]
            if not trig and have:
                raise ValueError(f"{cell}: escalation runs {have} in the tables, but the point-form rule did not trigger")
            if trig and have and len(have) != len(extra):
                raise ValueError(f"{cell}: escalation triggered; F- arms {sorted(set(extra) - set(have))} have no runs")
            if trig and have and any(a not in self.tuning[cell] for a in extra):
                raise ValueError(f"{cell}: escalation triggered; F- arms lack tuning scores")
            out[cell] = dict(triggered=trig, run=bool(trig and have), slots=point,
                             status=("escalated (F- comparator)" if trig and have else
                                     "triggered, not run (no escalation runs in the tables)" if trig else "not triggered"))
        return out

    def select_comparator(self, cell: str) -> str:
        """Best arm of C- on the cell's tuning windows (lowest J; ties to the C- order). N3 can never be chosen."""
        cs = self.cset(cell); sc = self.tuning[cell]
        miss = [a for a in cs if a not in sc]
        if miss:
            raise ValueError(f"{cell}: no tuning score for {miss}")
        nf = self.infeasible(cell)
        feas = [a for a in cs if not sc[a].get("infeasible") and a not in nf and np.isfinite(sc[a]["J"])]   # D-022 8
        if not feas:
            raise ValueError(f"{cell}: no arm of C- has a feasible configuration")
        best = min(feas, key=lambda a: (sc[a]["J"], cs.index(a)))
        assert best not in O.NEVER_REFERENCE
        return best

    def excess(self, mc: str, comp: str) -> float:
        """TOST-margin excess of the comparator: the endpoint's own family mean on the tuning draws (P-11)."""
        e = self.tuning[MATRIX_CELL[mc]][comp]["excess"]
        return float(e[mc]) if isinstance(e, dict) else float(e)

    def resolve(self, vs: str, mc: str) -> str:
        return self.comparator[MATRIX_CELL[mc]] if vs == "C" else vs

    # ----- failures
    def fail(self, mc: str, arm: str) -> dict:
        k = (mc, arm)
        if self._nf(mc, arm):                     # no runs by rule; never a run failure
            return dict(failed=[], k=0, whole_draw=[], cert_breach=False, rule=False, no_feasible=True)
        if k not in self._fail:
            cell = MATRIX_CELL[mc]
            f = self.d.failures(mc, arm, self.cfg["draws"][cell], self.cfg["seeds"])
            n = len(self.cfg["draws"][cell]) * len(self.cfg["seeds"])
            f["rule"] = f["k"] / n >= self.cfg["fail_share"] or (self.cfg["fail_whole_draw"] and bool(f["whole_draw"]))
            self._fail[k] = f
        return self._fail[k]

    def _pair_fail(self, mc, a, b):
        fa, fb = self.fail(mc, a), self.fail(mc, b)
        comp = self.comparator.get(MATRIX_CELL[mc])
        rule = fa["rule"] or fb["rule"] or (comp is not None and self.fail(mc, comp)["rule"])
        dropped = set(fa["failed"]) | set(fb["failed"])
        return rule, dropped

    def _fail_who(self, mc, *arms) -> str:
        """A10 R-1: whose runs failed, with their number, for a voided label: the contrast's arms, then the cell's
        comparator (whose failure voids every contrast of the cell, D-027 §4), e.g. "N3, 3; comparator B2, 10"."""
        comp = self.comparator.get(MATRIX_CELL[mc]); parts, seen = [], set()
        for a in list(arms) + [comp]:
            if a is None or a in seen:
                continue
            seen.add(a); k = self.fail(mc, a)["k"]
            if k:
                parts.append(f"{'comparator ' if a == comp else ''}{a}, {k}")
        return "; ".join(parts)

    # ----- paired data
    def paired(self, mc: str, a: str, b: str, metric: str):
        """Paired (window cells) or BlockRatio (whole-run cells) of (a - b) on `metric`, failed pairs dropped."""
        ra, rb = self.d.runs[(mc, a)], self.d.runs[(mc, b)]
        _, dropped = self._pair_fail(mc, a, b)
        keys = [k for k in ra if k in rb and k not in dropped and _ok(ra[k]) and _ok(rb[k])]
        if mc in WHOLE_RUN:
            by = defaultdict(lambda: ([], []))
            for k in sorted(keys):
                da, db = self.d.day[(ra[k]["run_id"], mc)], self.d.day[(rb[k]["run_id"], mc)]
                if len(da) != len(db) or not da:
                    raise ValueError(f"{mc} {a}-{b} {k}: day tables missing or unequal")
                if metric == "cost":
                    D = np.array([x["num"] for x in da]) - np.array([x["num"] for x in db])
                    N = np.array([x["den"] for x in da], float)
                    if not np.allclose(N, [x["den"] for x in db]):
                        raise ValueError(f"{mc} {k}: arms do not share the B_nc denominator")
                else:
                    D = np.array([x[metric] for x in da], float) - np.array([x[metric] for x in db], float)
                    N = np.array([x["kept"] for x in da], float) / 1440.0          # per simulated day of kept ticks
                by[k[0]][0].append(D); by[k[0]][1].append(N)
            return S.BlockRatio({d: (np.array(v[0]), np.array(v[1])) for d, v in by.items()},
                                scale=100.0 if metric == "cost" else 1.0), len(dropped)
        col = {"cost": "x", "VM": "VM", "VI": "VI"}[metric]
        runs = {}
        for k in keys:
            wa, wb = self.d.win[(ra[k]["run_id"], mc)], self.d.win[(rb[k]["run_id"], mc)]
            if [w["w"] for w in wa] != [w["w"] for w in wb] or not wa:
                raise ValueError(f"{mc} {a}-{b} {k}: window lists differ or are empty")
            runs[k] = np.array([w[col] for w in wa], float) - np.array([w[col] for w in wb], float)
        return S.Paired.from_runs(runs), len(dropped)

    def intervals(self, mc: str, a: str, b: str, metric: str) -> list:
        rule, dropped = self._pair_fail(mc, a, b)
        if rule:                                  # too few evaluable draws left: the interval is undefined (D-027 §4)
            ok = {k[0] for k in self.d.runs[(mc, a)] if k in self.d.runs[(mc, b)] and k not in dropped}
            if len(ok) < 2:
                return [S.void_interval(n, df) for n, df in self.cfg["procedures"][mc]]
        p, n_drop = self.paired(mc, a, b, metric)
        exp = self.cfg["draws"][MATRIX_CELL[mc]]
        if rule:                                  # the code is 'inconclusive (run failures)' anyway; describe what is there
            exp = sorted(p.draws)
        procs = [n for n, _ in self.cfg["procedures"][mc]]
        rng = S.analysis_rng(f"{mc}|{a}-vs-{b}|{metric}", self.entropy)
        ivs = S.intervals(p, rng, B=self.B, procs=procs, expected_draws=exp, dropped_pairs=n_drop)
        for iv, (n, df) in zip(ivs, self.cfg["procedures"][mc]):
            if df is not None and not rule and iv.df != df:
                raise ValueError(f"{mc}: {n} df {iv.df} != configured {df}")
        return ivs

    # ----- tests
    def contrast(self, mc: str, arm: str, vs: str, exploratory=False) -> O.Contrast:
        cell = MATRIX_CELL[mc]; comp = self.resolve(vs, mc)
        if comp not in self.cset(cell):
            raise ValueError(f"{mc}: comparator {comp} not in C- (D-027 §2)")
        bad = self._nf(mc, arm, comp)
        if bad:
            return O.no_feasible_contrast(mc, arm, comp, self.cfg["procedures"][mc], exploratory, why=", ".join(bad))
        refs = [r for r in self.cset(cell) if not self._nf(mc, r)]
        rule, dropped = self._pair_fail(mc, arm, comp)
        rule = rule or self._pair_fail(mc, arm, "B0")[0]
        k = len(dropped | set(self.fail(mc, "B0")["failed"]))
        c = O.Contrast(cell=mc, contrast=f"{arm}-vs-{comp}", cost=self.intervals(mc, arm, comp, "cost"),
                       comparator_excess=self.excess(mc, comp),
                       vm=self.intervals(mc, arm, "B0", "VM"), vs_u1=self.intervals(mc, arm, "U1", "cost"),
                       vs_R={r: self.intervals(mc, arm, r, "cost") for r in refs},
                       ceiling=self.ceilings[mc], other_weightings=tuple(self.other.get(mc, ())),
                       vm_ceiling_ge1=float(self.ceilings[mc].get("vm_mean", 0.0)) >= 1.0,
                       exploratory=exploratory, run_failures=k, failure_rule_hit=rule,
                       failure_who=self._fail_who(mc, arm, comp, "B0") if rule else "",
                       draws_total=len(self.cfg["draws"][cell]))
        p = None
        if not any(S.is_void(iv) for iv in c.cost):
            p, _ = self.paired(mc, arm, comp, "cost")
            c.draws_used = len(p.draws)
        O.decide(c)
        gone = self._nf(mc, *self.cset(cell))
        if gone:                                  # thresholds: 'counts as not beating it' (item 9 (iii), escalation)
            c.flags.append(f"C- arms with {O.NO_FEASIBLE}, counted as not beating N3: {', '.join(gone)}")
        c.draw_sd, c.sim_rate = self.draw_sd(mc, p)                     # FR §8.3 (N-4): printed on every T row
        c.bca = self.bca(mc, p, c.cost)                                 # A10 N-10: reported, never changes a code
        if len(self.cfg["draws"][cell]) == 3:
            c.flags.append(self.cfg["three_draw_label"])
            if cell == "MV-mix":
                c.flags.append("conditional on the drawn schedules")
        return c

    def _pe(self, mc, a, b, metric="cost") -> float:
        """Pooled point estimate of (a - b) on the evaluable pairs; NaN when no pair is left (all runs failed)."""
        ra, rb = self.d.runs[(mc, a)], self.d.runs[(mc, b)]
        _, dropped = self._pair_fail(mc, a, b)
        if not any(k in rb and k not in dropped and _ok(ra[k]) and _ok(rb[k]) for k in ra):
            return float("nan")
        return float(self.paired(mc, a, b, metric)[0].estimate())

    # ----- FR §8.3: measured draw SD and the nearest simulated false-T rate
    def draw_sd(self, mc: str, p):
        if p is None or len(p.draws) < 2:
            return float("nan"), dict(text="draw SD not defined (fewer than 2 draws with data)")
        if isinstance(p, S.BlockRatio):
            est = np.array([p.scale * (D.sum(1) / N.sum(1)).mean() for _, (D, N) in sorted(p.draws.items())])
        else:
            est = p.draw_means()
        sd = float(est.std(ddof=1))
        sr = self.cfg.get("simulated_rates")
        if not sr:
            return sd, dict(text=f"measured draw SD {sd:.3f}; no simulated rates configured")
        nd = len(self.cfg["draws"][MATRIX_CELL[mc]])
        key = "five_draw_windows" if nd == 5 else ("three_draw_whole_run" if mc in WHOLE_RUN else "three_draw_windows")
        grid = [float(g) for g in sr["draw_sd"]]
        if sd > max(grid) + 1e-12:
            return sd, dict(key=key, text=f"measured draw SD {sd:.3f}; outside the simulated range")
        dist = [abs(sd - g) for g in grid]; m = min(dist)
        g = max(gr for gr, dd in zip(grid, dist) if dd - m <= 1e-12)          # ties go up
        rate = float(sr["false_T"][key][grid.index(g)])
        return sd, dict(key=key, nearest=g, false_T=rate,
                        text=f"measured draw SD {sd:.3f}; simulated false-T rate {rate:.3f} at draw SD {g:g}")

    def bca(self, mc: str, p, ivs) -> dict:
        """BCa 95 % of every bootstrap cost procedure (stats.bca_ci; reported, never changes a code). Whole-run
        (block) cells: no jackknife is defined for the block bootstrap; reported as not computed (issue list)."""
        out = {}
        if p is None:
            return out
        for iv in ivs:
            if not iv.is_bootstrap or iv.boot is None:
                continue
            if isinstance(p, S.BlockRatio):
                out[iv.procedure] = "not computed (block bootstrap)"
            else:
                jk = "draw" if len(self.cfg["draws"][MATRIX_CELL[mc]]) >= 5 else "window"
                out[iv.procedure] = tuple(float(x) for x in S.bca_ci(p, iv.boot, .95, jackknife=jk))
        return out

    # ----- FR §8.12: evaluation-draw rank of every C- arm (descriptive)
    def eval_rank(self, cell: str) -> list:
        rows = []
        for a in self.cset(cell):
            if a in self.infeasible(cell):
                rows.append(dict(arm=a, score=None, rank=None, note=f"not ranked ({O.NO_FEASIBLE})")); continue
            if any(self.fail(mc, a)["rule"] or self.fail(mc, "U1")["rule"] for mc in RANK_MC[cell]):
                rows.append(dict(arm=a, score=None, rank=None, note="not ranked (run failures)")); continue
            sc = [self._pe(mc, a, "U1") for mc in RANK_MC[cell]]
            rows.append(dict(arm=a, score=float(np.mean(sc)), rank=None, note=""))
        ranked = sorted((r for r in rows if r["score"] is not None),
                        key=lambda r: (r["score"], self.cset(cell).index(r["arm"])))
        for i, r in enumerate(ranked):
            r["rank"] = i + 1
        return sorted(rows, key=lambda r: (r["rank"] is None, r["rank"] or 0))

    def _beside(self, mc: str, cmp: str, label: str) -> dict:
        ivs = self.intervals(mc, "N3", cmp, "cost")
        if any(S.is_void(iv) for iv in ivs):
            return dict(vs=cmp, label=f"N3 − {cmp}: no value (run failures); {label}")
        cis = "; ".join(f"[{iv.ci95[0]:+.3f}, {iv.ci95[1]:+.3f}] ({iv.procedure})" for iv in ivs)
        return dict(vs=cmp, estimate=float(ivs[0].estimate), ci95={iv.procedure: iv.ci95 for iv in ivs},
                    label=f"N3 − {cmp} = {ivs[0].estimate:+.3f} {O.UNIT}, 95 % CI {cis}; {label}")

    # ----- FR §8.11: B1-1547, descriptive, outside every family
    def b1_1547(self, f4_slots: list) -> dict:
        res = {}
        for mc in f4_slots:
            if (mc, B1_1547) not in self.d.runs:
                continue
            rule = self.fail(mc, B1_1547)["rule"] or self.fail(mc, "B0")["rule"]
            r = {}
            for metric in ("cost", "VM"):
                ivs = self.intervals(mc, "B0", B1_1547, metric)
                void = any(S.is_void(iv) for iv in ivs)
                r[metric] = dict(failure_rule_hit=rule, estimate=None if void else float(ivs[0].estimate),
                                 ci95=None if void else {iv.procedure: iv.ci95 for iv in ivs},
                                 label=f"B0 − B1-1547, {metric}: " + ("no value (run failures)" if void else "; ".join(
                                     f"{iv.estimate:+.3f} [{iv.ci95[0]:+.3f}, {iv.ci95[1]:+.3f}] ({iv.procedure})"
                                     for iv in ivs)) + "; descriptive, outside every family")
            res[mc] = r
        st = self.b1_1547_status
        FEED = {"case33bw": ("33-i", "33-ii", "33-iii"), "mvrural_x2": ("MV-mix:background", "MV-mix:ii", "MV-mix:iii")}
        NAME = {"case33bw": "the 33-bus feeder", "mvrural_x2": "the MV feeder"}

        def phrase(fd):                       # FR §8.7, §9.3 (5): "the best droop within the standard's ranges ..."
            rows = {mc: r for mc, r in res.items() if mc in FEED[fd]}
            if rows:
                keep = [r["cost"]["estimate"] for r in rows.values() if not r["cost"]["failure_rule_hit"]
                        and r["cost"]["estimate"] is not None]
                if not keep:
                    return "failed (run failures)"
                v = sorted(round(x, 2) + 0.0 for x in keep)
                return f"gave {v[0]:+.2f} %" if v[0] == v[-1] else f"gave {v[0]:+.2f}–{v[-1]:+.2f} %"
            sv = st.get(fd)
            if sv == "rows":
                raise ValueError(f"B1-1547 on {fd}: status 'rows' but no B1_1547 runs in the tables")
            if sv is None:
                return None
            if sv == "B1-1547 = B1":
                return "was the same configuration"
            if str(sv).startswith("no compliant trial"):
                return "none"
            if sv == "not run (wall time)":
                return "was not run (wall time)"
            return f"status {sv!r}"
        fds = [fd for fd in FEED if fd in st or any(mc in res for mc in FEED[fd])]
        ph = {fd: phrase(fd) for fd in fds}
        ph = {fd: v for fd, v in ph.items() if v is not None}

        def full(v, lead):
            if v == "none":
                return "no tuning trial lay within the standard's ranges"
            return f"{lead} {v}" + (" (descriptive)" if v.startswith("gave") else "")
        if ph and all(v.startswith("gave") for v in ph.values()):     # rows on every feeder: one range (§8.11)
            keep = sorted(round(r["cost"]["estimate"], 2) + 0.0 for r in res.values()
                          if not r["cost"]["failure_rule_hit"] and r["cost"]["estimate"] is not None)
            ph = {"all": f"gave {keep[0]:+.2f} %" if keep[0] == keep[-1] else f"gave {keep[0]:+.2f}–{keep[-1]:+.2f} %"}
        if not ph:
            clause = None
        elif len(set(ph.values())) == 1:
            clause = full(next(iter(ph.values())), "the best droop within the standard's ranges")
        else:                                 # FR §9.3 (6): per feeder
            fs = list(ph)
            clause = (f"on {NAME[fs[0]]} " + full(ph[fs[0]], "the best droop within the standard's ranges") + "; "
                      + "; ".join(f"on {NAME[fd]} " + full(ph[fd], "it") for fd in fs[1:]))
        return dict(slots=res, status=st, clause=clause)

    def ni(self, mc: str, arm: str) -> dict:
        if self._nf(mc, arm):
            return O.no_feasible_test(mc, arm, "B0", "vm_ni", "VM")
        f = self.fail(mc, arm); rule, dropped = self._pair_fail(mc, arm, "B0")
        return O.vm_noninferiority(mc, self.intervals(mc, arm, "B0", "VM"), f"{arm}-vs-B0", arm, "B0",
                                   cert_breach=f["cert_breach"], failure_rule_hit=rule, run_failures=len(dropped),
                                   failure_who=self._fail_who(mc, arm, "B0") if rule else "")

    def diff(self, mc: str, arm: str, vs: str, metric: str) -> dict:
        vs = self.resolve(vs, mc)
        bad = self._nf(mc, arm, vs)
        if bad:
            return O.no_feasible_test(mc, arm, vs, O.METRIC_TESTS[metric], metric, why=", ".join(bad))
        rule, dropped = self._pair_fail(mc, arm, vs)
        return O.difference_test(mc, arm, vs, metric, self.intervals(mc, arm, vs, metric), rule, len(dropped),
                                 failure_who=self._fail_who(mc, arm, vs) if rule else "")

    def half_ceiling(self, mc: str, arm: str, vs: str) -> dict:
        comp = self.resolve(vs, mc)
        bad = self._nf(mc, arm, comp)
        if bad:
            r = O.no_feasible_test(mc, arm, comp, "half_ceiling", "cost", why=", ".join(bad)); r["exploratory"] = True
            return r
        r = O.e_half_ceiling(mc, self.intervals(mc, arm, comp, "cost"), self.ceilings[mc])
        r.update(arm=arm, vs=comp, test="half_ceiling", exploratory=True)
        return r

    def _f2_beside(self, f2) -> dict:
        """Printed beside each F2 row: draw SD and simulated rate (§8.3, T rows), evaluation-draw rank and the contrast
        with the evaluation-draw best arm (§8.12), the R-comparator contrast in an escalated cell (D-027 item 9, A7
        N-3), BCa (N-10), the escalation status."""
        ranks, out = {}, {}
        for c, _ in f2:
            if not isinstance(c, O.Contrast):
                continue
            cell = MATRIX_CELL[c.cell]
            if cell not in ranks:
                ranks[cell] = self.eval_rank(cell)
            b = dict(eval_rank=ranks[cell], draw_sd=c.draw_sd, simulated=c.sim_rate, bca=c.bca,
                     escalation=self.escalation.get(cell, {}).get("status", "not applicable (C- is F-)"))
            if c.no_feasible:
                out[c.cell] = b; continue
            if c.code == "T":
                c.flags.append(c.sim_rate["text"])
            best = next((r["arm"] for r in ranks[cell] if r["rank"] == 1), None)
            if best is not None and best != c.vs:
                b["eval_best"] = self._beside(c.cell, best, EVAL_BEST_LABEL)
                c.flags.append(b["eval_best"]["label"])
            if cell in self.escalated:
                rc = self.contrast(c.cell, c.arm, self.comparator_R[cell], exploratory=True)
                b["r_comparator"] = dict(vs=rc.vs, code=rc.code, label=f"{R_LABEL}: {rc.label}")
                c.flags.append(f"escalated cell: code from the F comparator {c.vs}; {b['r_comparator']['label']}")
            elif self.escalation.get(cell, {}).get("triggered"):
                c.flags.append("reduced-arm escalation triggered, not run: code from the R comparator")
            out[c.cell] = b
        return out

    def audit_estimate(self, mc: str, comp: str):
        """Item 9 (c): N3 - comparator on the audit runs (same endpoint and estimator as the core: mean of the run
        values over the evaluable (draw, seed) pairs). Returns (estimate or None, note)."""
        D = self.audit_data
        if D is None:
            return None, "no audit runs"
        ra, rb = D.runs.get((mc, "N3")), D.runs.get((mc, comp))
        if not ra or not rb:
            return None, "no audit runs"
        keys = sorted(k for k in ra if k in rb)
        ok = [k for k in keys if _ok(ra[k]) and _ok(rb[k])]
        if not ok:
            return None, f"every audit pair failed ({len(keys)})"
        vals = []
        for k in ok:
            if mc in WHOLE_RUN:
                da, db = D.day[(ra[k]["run_id"], mc)], D.day[(rb[k]["run_id"], mc)]
                if not da or len(da) != len(db):
                    raise ValueError(f"audit {mc} {k}: day tables missing or unequal")
                vals.append(100.0 * (sum(x["num"] for x in da) - sum(x["num"] for x in db)) / sum(x["den"] for x in da))
            else:
                wa, wb = D.win[(ra[k]["run_id"], mc)], D.win[(rb[k]["run_id"], mc)]
                if not wa or [w["w"] for w in wa] != [w["w"] for w in wb]:
                    raise ValueError(f"audit {mc} {k}: window lists differ or are empty")
                vals.append(float(np.mean([w["x"] for w in wa]) - np.mean([w["x"] for w in wb])))
        return float(np.mean(vals)), f"{len(ok)} of {len(keys)} audit pairs evaluable"

    def audit_budget(self, mc: str):
        """Item 9 (b), 'the budget flags (L/H) are reported': the flag of every arm of the cell's comparator set
        (C- or F-) against N3 on S (memory_S) and U (writes_U) of arms.csv, +-5 % (`outcomes.budget_flag`, prereg
        §A6 items 7-8). Returns (ok, flags, text). ok None: no arms table (part (b) not run). ok False: a value a
        flag needs is empty, so the flags cannot be reported. An arm with no feasible configuration has no flag;
        B1 / B_nc with empty values read 'no estimator'."""
        if self.arm_budget is None:
            return None, {}, "part (b): no arms table (memory_S, writes_U)"
        col = {k: self.arm_budget[k].get(mc, {}) for k in BUDGET_COLS}
        ref = [col[k].get("N3") for k in BUDGET_COLS]
        if any(v is None or not np.isfinite(v) or v <= 0 for v in ref):
            return False, {}, "part (b): N3 has no memory_S / writes_U, flags not reportable"
        bad = self.infeasible(MATRIX_CELL[mc]); flags, miss = {}, []
        for a in self.cset(MATRIX_CELL[mc]):
            v = [col[k].get(a) for k in BUDGET_COLS]
            if a in bad:
                flags[a] = dict(text=O.NO_FEASIBLE)
            elif any(x is None or not np.isfinite(x) for x in v):
                if a in NO_ESTIMATOR:
                    flags[a] = dict(text="no estimator")
                else:
                    miss.append(a)
            else:
                flags[a] = dict(S=O.budget_flag(v[0], ref[0]), U=O.budget_flag(v[1], ref[1]),
                                S_ratio=float(v[0] / ref[0]), U_ratio=float(v[1] / ref[1]))
        if miss:
            return False, flags, f"part (b): no memory_S / writes_U for {miss}, flags not reportable"
        txt = ", ".join(f"{a} {f['S']}/{f['U']}" if "S" in f else f"{a} {f['text']}" for a, f in flags.items())
        return True, flags, f"budget flags vs N3 (S/U, +-5 %): {txt}"

    def audit_u1(self, mc: str, c: "O.Contrast"):
        """Item 9 (d), as ruled in FR_ruling_B24_B25 §9.7 item 1: (d) fails if the point estimate of N3 - U1 (the
        contrast's vs_u1, evaluation data) is below -h under any procedure of the cell, where h = the SMALLER of
        (i) U1's 95 % CI half-width, read from the CI of (B_nc - U1) on the cell's primary endpoint (U1's cost in %
        J_nc is 100 - (B_nc - U1)), and (ii) the half-width of the paired 95 % CI of N3 - U1, minimum over every
        procedure. Returns (ok, detail, text); ok None when an interval is undefined (failed runs) or B_nc / U1
        have no runs."""
        if not self.d.runs.get((mc, "B_nc")) or not self.d.runs.get((mc, "U1")):
            return None, {}, "part (d): no B_nc or U1 runs"
        u1 = self.intervals(mc, "B_nc", "U1", "cost")
        if any(S.is_void(iv) for iv in u1) or any(S.is_void(iv) for iv in c.vs_u1):
            return None, {}, "part (d): U1's interval or N3 - U1 undefined (run failures)"
        hw = lambda iv: float(0.5 * (iv.ci95[1] - iv.ci95[0]))
        per = {name: dict(n3_minus_u1=float(n3.estimate), u1_half_width=hw(u), paired_half_width=hw(n3))
               for n3, u, (name, _) in zip(c.vs_u1, u1, self.cfg["procedures"][mc])}
        cand = {(n, k): v[k] for n, v in per.items() for k in ("u1_half_width", "paired_half_width")}
        h_at = min(cand, key=cand.get); h = cand[h_at]
        for v in per.values():
            v["ok"] = bool(v["n3_minus_u1"] >= -h)
        ok = all(v["ok"] for v in per.values())
        det = dict(per_procedure=per, h=h, h_from=f"{h_at[1]} ({h_at[0]})")
        txt = "; ".join(f"{n}: N3 - U1 {v['n3_minus_u1']:.3f}, half-widths U1 {v['u1_half_width']:.3f}, "
                        f"paired {v['paired_half_width']:.3f}" for n, v in per.items())
        return ok, det, f"part (d) {'met' if ok else 'not met'} (h = {h:.3f}, {det['h_from']}; {txt})"

    def _audit_status(self, f2) -> dict:
        """{metric cell: 'passed' | 'failed' | 'not run'} for every F2 row whose audit runs (point or CI trigger).
        (a) from the audit file (format /2); (b) from arms.csv (`arm_budget`); (c) from the audit runs; (d) from the
        evaluation data. Any part that cannot be done gives 'not run' with a flag naming it, never 'passed'."""
        st = {}
        self.audit_detail = {}
        for c, _ in f2:
            if not isinstance(c, O.Contrast) or not c.audit or c.no_feasible:
                continue
            est, note = self.audit_estimate(c.cell, c.vs)
            a = (self.audit_file or {}).get(c.cell)
            b_ok, b_flags, b_txt = self.audit_budget(c.cell)
            d_ok, d_det, d_txt = self.audit_u1(c.cell, c)
            det = dict(original=float(c.cost[0].estimate), c_audit_estimate=est, note=note,
                       b_budget_flags=b_flags, b_note=b_txt, d_u1=d_det, d_note=d_txt)
            if b_flags:
                c.flags.append(b_txt)                     # (b): the flags are printed beside the row
            why = ([note] if est is None else []) + (["part (a) not in the audit file"] if a is None else []) + \
                  ([b_txt] if b_ok is None else []) + ([d_txt] if d_ok is None else [])
            if why:
                st[c.cell] = AUDIT_NOT_RUN
                c.flags.append("item 9 audit required, not run: " + "; ".join(why))
            else:
                rep = O.reproduces(c.cost[0].estimate, est)
                v = O.audit(bool(a["a_no_label_leak"]), bool(b_ok), rep, bool(d_ok))
                st[c.cell] = "passed" if v == "exploratory" else "failed"
                det.update(reproduces=bool(rep), verdict=v)
                if v != "exploratory":
                    c.flags.append(f"item 9 audit: {v}")
            det["status"] = st[c.cell]
            self.audit_detail[c.cell] = det
        return st

    def _key(self, e):
        return (e["cell"], e["arm"], self.resolve(e["vs"], e["cell"]), e["test"])

    def run(self) -> dict:
        R = self.cfg["rosters"]; out = {}
        # F2: Contrasts for the TOST rows; their VM NI rows are built by apply_family from c.vm
        f2c = [self.contrast(e["cell"], e["arm"], e["vs"]) for e in R["F2"] if e["test"] == "tost"]
        for e in R["F2"]:
            if e["test"] == "vm_ni" and not any(c.cell == e["cell"] and c.arm == e["arm"] for c in f2c):
                raise ValueError(f"F2 VM NI row {e} has no TOST contrast")
        out["F2"] = O.apply_family(f2c, "F2", [self._key(e) for e in R["F2"]])
        for f in ("F3", "F4"):
            ts = [self.diff(e["cell"], e["arm"], e["vs"], e["metric"]) for e in R[f]]
            out[f] = O.apply_family(ts, f, [self._key(e) for e in R[f]])
        f5 = [self.ni(e["cell"], e["arm"]) for e in R["F5"]]
        out["F5"] = O.apply_family(f5, "F5", [self._key(e) for e in R["F5"]])
        ex = []
        for e in R["E"]:
            if e["test"] == "tost":
                ex.append(self.contrast(e["cell"], e["arm"], e["vs"], exploratory=True))
            elif e["test"] == "vm_ni":
                ex.append(self.ni(e["cell"], e["arm"]))
            elif e["test"] == "half_ceiling":
                ex.append(self.half_ceiling(e["cell"], e["arm"], e["vs"]))
            else:
                ex.append(self.diff(e["cell"], e["arm"], e["vs"], e["metric"]))
        out["E"] = O.apply_family(ex, "E", [self._key(e) for e in R["E"]])
        out["F2_beside"] = self._f2_beside(out["F2"])
        out["audits"] = self._audit_status(out["F2"])
        out["audit_detail"] = self.audit_detail
        out["abstract"] = O.abstract_counts(out["F2"], out["audits"], [t for t, _ in out["F4"]])   # D-028 §5, §6; FR §8
        out["comparator"] = dict(self.comparator)
        out["comparator_R"] = {c: self.comparator_R[c] for c in self.escalated}
        out["escalation"] = self.escalation
        out["b1_1547"] = self.b1_1547([e["cell"] for e in R["F4"] if e["arm"] == "B0" and e["vs"] == "B1"
                                       and e["metric"] == "cost"])
        out["inputs"] = dict(self.inputs)
        # bootstrap p >= 1/(B+1) (NI: 2/(B+1)): Holm over m tests can pass only if 2 m / (B + 1) <= alpha
        need = {f: int(np.ceil(2 * len(R[f]) / S.ALPHA)) - 1 for f in ("F2", "F3", "F4", "F5")}
        out["holm_resolution"] = dict(B=self.B, needed=need, ok=all(self.B >= n for n in need.values()))
        out["wording_ofo_droop"] = {c: O.ofo_droop_wording([t for t, _ in out["F4"]], cells) for c, cells in
                                    (("33-i", ("33-i",)), ("33-ii", ("33-ii",)), ("33-iii", ("33-iii",)),
                                     ("MV-mix", ("MV-mix:background", "MV-mix:ii", "MV-mix:iii")))}
        out["failures"] = {f"{m}|{a}": dict(k=v["k"], rule=v["rule"], cert_breach=v["cert_breach"])
                           for (m, a), v in self._fail.items() if v["k"]}
        # FR §9.8: descriptive outputs (never in a code or the abstract); KR-5 raised visibly wherever it occurs
        dsc = self.descriptive or {}
        out["KR5"] = kr5_events({"core": self.d, "audit": self.audit_data, **self.role_data},
                                other=dsc.get("kr5_other") or (), excerpts=dsc.get("osc_excerpts"))
        out["H1a"] = out["KR5"]["H1a"]
        out["tuning_osc_removed"] = tuning_osc_removed(dsc["tuning_trials"]) if dsc.get("tuning_trials") else "not given"
        out["descriptive"] = (descriptive_outputs(self.d, self.role_data, self.descriptive, self.entropy, self.B)
                              if self.descriptive else "not given")
        out["diagnostics"] = diagnostics(self.probes, self.probe_truth) if self.probes is not None else "not given"
        return out

    # ----- Tab. S-ALL (descriptive; FR_ruling_B23 §6.1)
    def _unit_values(self, mc: str, arm: str, spec) -> dict:
        """{(draw, seed): per-unit values} of one arm for a 'win' or 'run' metric source (OK runs only)."""
        src, col = spec[0], spec[1]
        out = {}
        for k, r in self.d.runs[(mc, arm)].items():
            if not _ok(r):
                continue
            if src == "run":
                v = r.get(col)
                vals = np.array([np.nan if v is None or v == "" else float(v)])
            else:
                ws = [w for w in self.d.win[(r["run_id"], mc)] if spec[2](w)]
                vals = np.array([np.nan if w.get(col) is None else float(w[col]) for w in ws])
            out[k] = vals
        return out

    def _metric_paired(self, mc, a, b, spec):
        if spec[0] == "day":
            return self.paired(mc, a, b, spec[1])
        va, vb = self._unit_values(mc, a, spec), self._unit_values(mc, b, spec)
        _, dropped = self._pair_fail(mc, a, b)
        runs = {k: va[k] - vb[k] for k in va if k in vb and k not in dropped and len(va[k]) and np.all(np.isfinite(va[k] - vb[k]))}
        return S.Paired.from_runs(runs), len(dropped)

    def _metric_intervals(self, mc, a, b, spec):
        p, n_drop = self._metric_paired(mc, a, b, spec)
        if spec[0] == "day":                     # whole-run per-day metrics: the cell's own procedure set
            procs = [n for n, _ in self.cfg["procedures"][mc]]
        else:                                    # per-window or per-run scalars (descriptive): by draw count
            procs = SALL_PROCS[len(self.cfg["draws"][MATRIX_CELL[mc]])]
        rng = S.analysis_rng(f"S-ALL|{mc}|{a}-vs-{b}|{spec[1]}", self.entropy)
        return S.intervals(p, rng, B=self.B, procs=procs, expected_draws=sorted(p.draws), dropped_pairs=n_drop)

    def _point(self, mc, arm, spec):
        if spec[0] == "day":
            rr = [r for r in self.d.runs[(mc, arm)].values() if _ok(r)]
            v = []
            for r in rr:
                dd = self.d.day[(r["run_id"], mc)]
                if spec[1] == "cost":
                    v.append(100 * sum(x["num"] for x in dd) / sum(x["den"] for x in dd))
                else:
                    v.append(sum(x[spec[1]] for x in dd) / (sum(x["kept"] for x in dd) / 1440.0))
            return float(np.mean(v))
        vals = [x for x in self._unit_values(mc, arm, spec).values() if len(x)]
        v = np.concatenate(vals) if vals else np.zeros(0)
        return float(np.mean(v[np.isfinite(v)])) if np.isfinite(v).any() else float("nan")

    def s_all_column(self, mc: str, metric: str, extras: dict | None = None) -> dict:
        col = self._s_all_column(mc, metric, extras)
        for a in DESCRIPTIVE_ARMS:                     # FR §8.11: a descriptive column, never marked
            if a in col.get("marks", {}):
                col["marks"][a] = "descriptive (B1-1547)"
        cell = MATRIX_CELL[mc]
        if cell in self.tuning:                        # rows of arms without a feasible configuration: no value
            want = set(self.cset(cell)) | {x for f in self.cfg["rosters"].values() for e in f if e["cell"] == mc
                                           for x in (e["arm"], e["vs"]) if x != "C"}
            for a in sorted(want & self.infeasible(cell)):
                col.setdefault("point", {})[a] = None
                col.setdefault("marks", {})[a] = O.NO_FEASIBLE
        return col

    def _s_all_column(self, mc: str, metric: str, extras: dict | None = None) -> dict:
        """One column of Tab. S-ALL: {metric, direction, kind, point, marks, note}. Raises if the metric has no data."""
        m = SALL_METRICS[metric]
        arms = self.d.arms(mc)
        nonref = [a for a in arms if a not in TB.REFERENCE_ARMS and a.split("_")[0] not in TB.REFERENCE_ARMS
                  and a not in DESCRIPTIVE_ARMS]          # B1-1547: shown, never marked (FR §8.11)
        ref = tuple(a for a in arms if a not in nonref)
        if m["kind"] in ("exact", "cpu"):
            ex = (extras or {}).get(metric)
            if ex is None:
                raise ValueError(f"Tab. S-ALL {mc}: metric {metric} has no data (not in the run tables; pass it in extras)")
            ex = ex.get(mc, ex.get("*")) if isinstance(ex, dict) and (mc in ex or "*" in ex) else ex
            miss = [a for a in arms if a not in ex]
            if miss:
                raise ValueError(f"Tab. S-ALL {mc}: metric {metric} has no value for {miss}")
            point = {a: float(ex[a]) for a in arms}
            marks = TB.best_marks(point, m["direction"], m["kind"], reference=ref) if m["direction"] != "none" else {}
            return dict(metric=metric, direction=m["direction"], kind=m["kind"], point=point, marks=marks, note=m["note"])
        spec = m["source"](mc)
        if spec is None:
            return dict(metric=metric, direction=m["direction"], kind=m["kind"], point={}, marks={},
                        note="not defined in this cell")
        if m.get("needs_repeat") and not self._has_repeats(mc):        # a property of the drawn schedules
            return dict(metric=metric, direction=m["direction"], kind=m["kind"], point={}, marks={},
                        note=NO_REPEATS)
        point = {a: self._point(mc, a, spec) for a in arms if a != "B_nc" or metric != "cost"}
        if all(not np.isfinite(v) for v in point.values()):
            raise ValueError(f"Tab. S-ALL {mc}: metric {metric} has no data")
        N = len(self.cfg["draws"][MATRIX_CELL[mc]])
        dsets = {a: self._draws_with_data(mc, a, spec) for a in point}
        draws = {a: f"{len(v)} of {N} draws" for a, v in dsets.items()}          # FR §7 item 2: printed per arm
        marks, note = {}, m["note"]
        if m["direction"] != "none":
            same = len({tuple(dsets[a]) for a in nonref}) == 1 and len(dsets[nonref[0]]) >= 3 if nonref else False
            if not same:
                note = note + "; unmarked: unequal or < 3 draws"
            else:                                 # paired CIs on the common draws (here: all arms share them)
                paired = {(a, b): self._metric_intervals(mc, a, b, spec) for i, a in enumerate(nonref) for b in nonref[i + 1:]}
                marks = TB.best_marks({a: point[a] for a in point}, m["direction"], "ci", paired, reference=ref)
        return dict(metric=metric, direction=m["direction"], kind=m["kind"], point=point, marks=marks, note=note,
                    draws=draws)

    def _has_repeats(self, mc) -> bool:
        """Any repeat window (first == False) in any run of the cell: the schedule is shared by all arms of a draw."""
        return any(w.get("first") is False for (rid, m), ws in self.d.win.items() if m == mc for w in ws)

    def _draws_with_data(self, mc, arm, spec) -> list:
        """Draws in which at least one OK run of the arm has finite data for the metric (failed runs drop out)."""
        if spec[0] == "day":
            return sorted({k[0] for k, r in self.d.runs[(mc, arm)].items() if _ok(r) and self.d.day[(r["run_id"], mc)]})
        return sorted({k[0] for k, v in self._unit_values(mc, arm, spec).items() if len(v) and np.all(np.isfinite(v))})

    def s_all_full(self, extras: dict | None = None, cells=None, metrics=None) -> dict:
        """Tab. S-ALL for every cell and metric of FR_ruling_B23 §6.1: {metric cell: {metric: column}}."""
        cells = cells or [c for c in MATRIX_CELL if any(m == c for m, _ in self.d.runs)]
        return {mc: {k: self.s_all_column(mc, k, extras) for k in (metrics or SALL_METRICS)} for mc in cells}

    def s_all(self, mc: str, metric: str = "cost") -> dict:
        return self.s_all_column(mc, metric)["marks"]


NO_REPEATS = "not defined: no repeat windows in the drawn schedules"
SALL_PROCS = {5: ("hier_boot", "draw_t"), 3: ("two_stage", "draw_t")}
_WIN = ("33-ii", "33-ii-T5", "33-iii", "MV-mix:ii", "MV-mix:iii")


def _src_cost(mc):
    return ("day", "cost") if mc in WHOLE_RUN else ("win", "x", lambda w: w["kind"] != "mix_visit")


def _src_viol(col):
    return lambda mc: ("day", col) if mc in WHOLE_RUN else ("win", col, lambda w: w["kind"] != "mix_visit")


SALL_METRICS = {
    # FR_ruling_B23 §6.1 columns; direction 'lower' = lower is better; 'none' = reported, never marked
    "cost": dict(direction="lower", kind="ci", note="P3 J_post (33-iii, MV-mix (iii)) / P4 J_exc, % J_nc", source=_src_cost),
    "VM": dict(direction="lower", kind="ci", note="P1 violation-minutes per window (per day in whole-run cells)",
               source=_src_viol("VM")),
    "VI": dict(direction="lower", kind="ci", note="P2 violation integral per window (per day in whole-run cells)",
               source=_src_viol("VI")),
    "J_rev": dict(direction="lower", kind="ci", note="S1, repeat windows", needs_repeat=True,
                  source=lambda mc: ("win", "x", lambda w: w["kind"] != "mix_visit" and w.get("first") is False) if mc in _WIN else None),
    "T_eps": dict(direction="lower", kind="ci", needs_repeat=True,
                  note="S2 revisit latency (min), censored at min(W, visit end); censored "
                  "fraction in its own column",
                  source=lambda mc: ("win", "T_eps", lambda w: w.get("first") is False) if mc in _WIN else None),
    "T_eps_censored_fraction": dict(direction="none", kind="ci", note="S2 censoring, reported", needs_repeat=True,
                                    source=lambda mc: ("run", "T_eps_censored_fraction") if mc in _WIN else None),
    "J_mix": dict(direction="lower", kind="ci", note="S3, 33-i mixture visits",
                  source=lambda mc: ("run", "J_mix") if mc == "33-i" else None),
    "J_ss": dict(direction="lower", kind="ci", note="S4 steady-state cost",
                 source=lambda mc: ("run", "J_ss_run") if mc == "33-i" else
                 (("win", "J_ss", lambda w: True) if mc in _WIN else None)),
    "mult_adds": dict(direction="lower", kind="exact", note="P5 mult-adds per tick (budget)"),
    "wall_median": dict(direction="lower", kind="cpu", note="P5 wall time per tick, production median, 10 % band"),
    "wall_p99": dict(direction="none", kind="cpu", note="P5 wall time per tick, p99, reported"),
    "memory_S": dict(direction="lower", kind="exact", note="memory S (budget)"),
    "writes_U": dict(direction="lower", kind="exact", note="writes U (budget)"),
    "tuning_cpu_h": dict(direction="lower", kind="cpu", note="tuning CPU-h, 10 % band"),
    "offline_cpu_h": dict(direction="lower", kind="cpu", note="offline-initialisation CPU-h, 10 % band"),
    "n_box": dict(direction="none", kind="ci", note="D5 box-change minutes, reported (withheld before the freeze)",
                  source=lambda mc: ("run", "n_box")),
    "D4_projection_active": dict(direction="none", kind="cpu", note="D4 fraction of ticks with the projection active"),
    "D4_delta_out": dict(direction="none", kind="cpu", note="D4 truth distance delta_out (a property of the truth)"),
}
NOT_IN_RUN_TABLES = ("mult_adds", "wall_median", "wall_p99", "memory_S", "writes_U", "tuning_cpu_h", "offline_cpu_h",
                     "D4_projection_active", "D4_delta_out")


# ======================================================================================================================
# O-19a, FR_ruling_B24_B25 §9.8: descriptive outputs. Safety pair (H1(a), Fig. 8), S2, S3 (plan §A6.3) and S-T
# (§A7 item 11). Outside every Holm family, never in a code or the abstract. One exception (§9.8 item 2): a
# certificate breach or sustained oscillation in a PROJECTED arm is a KR-5 event wherever it occurs; `kr5_events`
# raises it visibly (out["KR5"], a KR5Event warning), not only in a descriptive table.
# ======================================================================================================================
DESCRIPTIVE_ROLES = ("safety_pair", "secondary_2", "secondary_3")      # runner.matrix.core roles (A8 §19.3)
DESC_LABEL = "descriptive; outside every family; never in a code or the abstract (FR §9.8 item 2)"
SAFETY_PAIR = dict(cell="33-ii", metric_cells=("33-ii", "33-ii-T5"), arms=("B2", "N3"), draws=(0, 1, 2))   # §A6.2
S2_SPEC = dict(cell="33-iii", metric_cells=("33-iii",), draws=(0, 1, 2), a_d=0.20)    # §A6.3 (2): box 0.80 Q_max
S3_SPEC = dict(cell="33-ii", metric_cells=("33-ii", "33-ii-T5"), arms=("B0", "B5", "B6", "U1", "U2"),
               draws=(0, 1, 2))                                                      # §A6.3 (3): no dither, full box
ST_TOP = 4                                                                           # D-022 item 4: top 4 trials
ST_CAPTION = "the score rests on one draw and has no CI"          # thresholds.yaml tuning.s_t.caption (FR §9.9 item 1)
ST_FAILED = "failed"                                              # tuning.s_t.final_failure.shown_as: +inf, ranks last
S3_TEXT = ("the probe cost combines the headroom and excitation effects; the runs do not identify the split")
#   ^ thresholds.yaml descriptive_outputs.s3_probe_cost.methods_text (FR §9.9 item 2)
KR5_RUN_COLS = ("n_br", "n_osc", "n_osc_ticks")   # P6 split (FR §9.10 item 1); A8 adds them to runs.csv


class KR5Event(UserWarning):
    """A certificate breach or sustained oscillation in a projected arm (KR-5; FR §9.8 item 2)."""


def _blank(v) -> bool:
    return v is None or v == "" or (isinstance(v, float) and not np.isfinite(v))


def _projected(r) -> bool:
    p = r.get("projection")
    return _blank(p) or str(p) != "none"            # blank = the core default (wolfe3)


def _num0(v) -> float:
    return 0.0 if _blank(v) else float(v)


def _is_projected_arm(r) -> bool:
    """A projected (certified) arm: an estimator-driven OFO arm with projection on (not B1, not B_nc, not 'none')."""
    a = str(r.get("arm"))
    return _projected(r) and a not in NO_ESTIMATOR


# ----- FR §9.10 item 2: audit of each sustained-oscillation event of a projected arm
OSC_REFIT_TICKS = 120                    # r_hat re-fitted on 120 ticks of the logged q_c (FR §9.10 item 2 (ii))
RINGING = "ringing near the gain limit, certificate not contradicted"
UNSTABLE = "unstable"
NOT_AUDITED = "not audited"


def increment_radius(Xc, X, alpha, rho) -> float:
    """Spectral radius of the linearised closed-loop increment map of the OFO step (ofo.step) inside the box:
    q+ = q - alpha (Xc^T (V - V_ref) + rho q), V ~ V0 + X q  =>  dq+ = (I - alpha (Xc^T X + rho I)) dq.
    Xc: (n, m) the logged estimate; X: (n, m) the true sensitivity. The box is not linearised: a component held at
    the box has derivative 0 there, which would hide a loop that is unstable inside it (issue 17-b)."""
    Xc, X = np.asarray(Xc, float), np.asarray(X, float)
    m = Xc.shape[1]
    return float(np.max(np.abs(np.linalg.eigvals(np.eye(m) - alpha * (Xc.T @ X + rho * np.eye(m))))))


def audit_osc_event(ex: dict | None) -> dict:
    """FR §9.10 item 2 audit of one n_osc event of a projected arm, from A8's excerpt v1 (A8_wave2_report §21.1,
    loader.read_osc_excerpts; ticks s - 120 ... s + 120): keys q_c (T, m), Xc (T, m, m) (or (n, m)), X likewise,
    alpha, rho, meta (step.kind, consistent), event = {t0 (index of s), t1 (last flagged tick inside the excerpt),
    ends_inside, R2max, r_hat}. ends_inside False: the printed audit says only the first 120 ticks were audited.
    (i) the largest spectral radius of the increment map over the oscillating ticks [t0 - W, t1];
    (ii) r_hat re-fitted (oscillation.ar2_radius) on the 120 ticks of q_c ending at t1.
    verdict: 'unstable' if either value is >= 1; 'ringing ...' if both are < 1; 'not audited' if there is no
    excerpt, or a part is missing while the other is < 1 (never 'ringing' without both)."""
    from ..control import oscillation as OSC
    if ex is None:
        return dict(verdict=NOT_AUDITED, why="no excerpt", radius=None, r_hat_120=None, text=f"{NOT_AUDITED} [no excerpt]")
    ev = ex.get("event") or {}
    out = dict(R2max=ev.get("R2max"), r_hat=ev.get("r_hat"), t0=ev.get("t0"), t1=ev.get("t1"), radius=None,
               r_hat_120=None, why=[])
    q = np.asarray(ex.get("q_c"), float) if ex.get("q_c") is not None else None
    t0, t1 = ev.get("t0"), ev.get("t1")
    if q is None or t0 is None or t1 is None or not 0 <= int(t0) <= int(t1) < len(q):
        return dict(out, verdict=NOT_AUDITED, why="excerpt without q_c or event ticks",
                    text=f"{NOT_AUDITED} [excerpt without q_c or event ticks]")
    t0, t1 = int(t0), int(t1)
    # (ii) 120-tick re-fit
    if t1 + 1 >= OSC_REFIT_TICKS:
        out["r_hat_120"] = float(OSC.ar2_radius(np.diff(q[t1 + 1 - OSC_REFIT_TICKS:t1 + 1], axis=0)))
    else:
        out["why"].append(f"fewer than {OSC_REFIT_TICKS} ticks of q_c before the event end")
    # (i) spectral radius at the event ticks
    if all(ex.get(k) is not None for k in ("Xc", "X", "alpha", "rho")):
        Xc, X = np.asarray(ex["Xc"], float), np.asarray(ex["X"], float)
        rs = []
        for t in range(max(0, t0 - OSC.W), t1 + 1):
            xc = Xc[t] if Xc.ndim == 3 else Xc
            xt = X[t] if X.ndim == 3 else X
            rs.append(increment_radius(xc, xt, float(ex["alpha"]), float(ex["rho"])))
        if rs:
            out["radius"] = float(max(rs)); out["radius_median"] = float(np.median(rs)); out["radius_ticks"] = len(rs)
        else:
            out["why"].append("no event tick for the increment map")
    else:
        out["why"].append("excerpt without Xc, X, alpha or rho (no increment map)")
    meta = ex.get("meta") or {}
    if isinstance(meta, str):
        import json
        meta = json.loads(meta)
    cons = ev.get("consistent", meta.get("consistent", (meta.get("detector") or {}).get("consistent")))
    if cons is False:                                   # A8 §21.1: flag[t0] does not hold, a defect never dropped
        out["why"].append("excerpt inconsistent (flag[t0] false): defect")
    kind = (meta.get("step") or {}).get("kind")
    if kind not in (None, "ofo"):
        out["why"].append(f"step kind {kind!r}: no OFO increment map")
        out["radius"] = None
    vals = [v for v in (out["radius"], out["r_hat_120"]) if v is not None]
    if any(v >= 1.0 for v in vals):
        v = UNSTABLE
    elif len(vals) == 2 and cons is not False:
        v = RINGING
    else:
        v = NOT_AUDITED
    out["ends_inside"] = ev.get("ends_inside")
    note = ("only the first 120 ticks of the event were audited (it continues past the excerpt)"
            if ev.get("ends_inside") is False else "")
    out["why"] = "; ".join(out["why"])
    out["text"] = v + (f" ({note})" if note else "") + (f" [{out['why']}]" if out["why"] else "")
    return dict(out, verdict=v, note=note)


def kr5_events(datas: dict, other=(), excerpts=None) -> dict:
    """KR-5 and H1(a) over every projected run (FR §9.8 item 2, §9.10 item 2).
    datas: {tag: Data} (core, audit, descriptive roles); other: extra run rows (tuning, S-T) for breaches only.
    Columns read: status (CERT_BREACH), n_br, n_osc, n_osc_ticks. excerpts: {run_id: [excerpt per event]}.
    KR-5 fires if a projected run has a certificate breach (CERT_BREACH or n_br > 0), or an audited n_osc event is
    'unstable'. An unaudited event is shown and never read as ringing."""
    excerpts = excerpts or {}
    seen, runs = set(), []
    for tag, D in datas.items():
        if D is None:
            continue
        for rr in D.runs.values():
            for r in rr.values():
                rid = r.get("run_id") or id(r)
                if rid not in seen:
                    seen.add(rid); runs.append((tag, r, True))
    runs += [(str(r.get("role") or r.get("cell_role") or "other"), r, False) for r in other]
    breaches, osc, n_proj, unmeasured, failed_nocount, failed_counted = [], [], 0, [], [], []
    for tag, r, ev in runs:
        if not _is_projected_arm(r):
            continue
        n_proj += ev
        who = dict(role=r.get("cell_role") or tag, cell=r.get("cell") or MATRIX_CELL.get(r.get("metric_cell")),
                   arm=arm_id(r) if "variant" in r else r.get("arm"), draw=r.get("draw"), seed=r.get("seed"),
                   run_id=r.get("run_id"), evaluation=ev)
        if ev and _blank(r.get("n_osc")):          # every projected evaluation run needs its own count
            (unmeasured if _ok(r) else failed_nocount).append(dict(who, status=r.get("status")))
        elif ev and not _ok(r) and r.get("status") != "CERT_BREACH":       # A10 P2-1: a breach is named below
            failed_counted.append(dict(who, status=r.get("status")))
        if r.get("status") == "CERT_BREACH" or _num0(r.get("n_br")) > 0:
            breaches.append(dict(who, n_br=_num0(r.get("n_br")), status=r.get("status")))
        if ev and _num0(r.get("n_osc")) > 0:
            exs = excerpts.get(r.get("run_id")) or []
            n = int(_num0(r["n_osc"]))
            aud = [audit_osc_event(exs[i] if i < len(exs) else None) for i in range(n)]
            osc.append(dict(who, n_osc=n, n_osc_ticks=int(_num0(r.get("n_osc_ticks"))), audits=aud))
    n_ok = sum(1 for _, r, ev in runs if ev and _is_projected_arm(r) and _ok(r))
    measured = n_ok > 0 and not unmeasured
    verdicts = [a["verdict"] for o in osc for a in o["audits"]]
    cnt = {v: verdicts.count(v) for v in (RINGING, UNSTABLE, NOT_AUDITED) if verdicts.count(v)}
    no_exc = sum(a.get("why") == "no excerpt" for o in osc for a in o["audits"])      # FR §9.13 item 3
    fires = bool(breaches) or UNSTABLE in cnt
    lines = []
    if breaches:
        lines.append(f"certificate breach in {len(breaches)} projected run{'s' if len(breaches) > 1 else ''} ("
                     + "; ".join(f"{b['role']} {b['cell']} {b['arm']} d{b['draw']} s{b['seed']}" for b in breaches) + ")")
    if osc:
        lines.append(f"sustained coherent set-point oscillation in {len(osc)} projected run{'s' if len(osc) > 1 else ''} "
                     f"({sum(o['n_osc'] for o in osc)} events; audit: "
                     + ", ".join(f"{k} {v}" for k, v in cnt.items())
                     + (f"; events without an excerpt: {no_exc}" if no_exc else "") + ")")
    if fires:
        text = ("KR-5 EVENT: " + "; ".join(lines) + ". Stop and audit (KR-5); reported in Results and in the H1(a) "
                "text, never filtered (FR §9.8 item 2, §9.10 item 2); FR rules on the abstract before the next step.")
    elif osc:
        text = ("KR-5 not fired: " + "; ".join(lines) + ". Every event is printed with its audit (FR §9.10 item 2)"
                + ("; an unaudited event cannot be read as ringing." if NOT_AUDITED in cnt else "."))
    else:
        text = "KR-5: no certificate breach and no sustained oscillation in any projected run of the tables analysed."
    if not measured:
        text += (f" Sustained oscillation is not measured in {len(unmeasured)} of {n_ok} projected runs with status OK"
                 " (no n_osc value), so H1(a) cannot hold.")
    if failed_nocount:
        text += " " + _failed_nocount_text(failed_nocount) + "."
    if failed_counted:
        text += " " + _failed_counted_text(failed_counted) + "."
    if fires or osc:
        import warnings
        warnings.warn(KR5Event(text), stacklevel=2)
    h1a = h1a_line(n_proj, breaches, osc, cnt, measured, unmeasured=unmeasured, n_ok=n_ok, failed_nocount=failed_nocount,
                   no_excerpt=no_exc, failed_counted=failed_counted)
    return dict(fires=fires, n=len(breaches) + len(osc), breaches=breaches, oscillation=osc, audit_counts=cnt,
                oscillation_measured=measured, unmeasured=unmeasured, failed_without_count=failed_nocount, failed_with_count=failed_counted, events_without_excerpt=no_exc,
                events=breaches + osc, text=text, H1a=h1a)


def _failed_nocount_text(fl: list) -> str:
    return (f"{len(fl)} failed projected run{'s' if len(fl) > 1 else ''} without an n_osc count (oscillation before "
            "the failure was not measured: " + "; ".join(f"{b['role']} {b['cell']} {b['arm']} d{b['draw']} s{b['seed']} "
                                                         f"({b['status']})" for b in fl) + ")")


def _failed_counted_text(fl: list) -> str:
    """A10 P2-1, FR §9.11 item 5: every failed projected evaluation run is named, also when it carries a count."""
    return (f"{len(fl)} failed projected run{'s' if len(fl) > 1 else ''} counted only up to the failure ("
            + "; ".join(f"{b['role']} {b['cell']} {b['arm']} d{b['draw']} s{b['seed']} ({b['status']})" for b in fl) + ")")


def h1a_line(n_proj: int, breaches: list, osc: list, cnt: dict, measured: bool, *, unmeasured=(), n_ok=None,
             failed_nocount=(), no_excerpt: int = 0, failed_counted=()) -> dict:
    """FR §9.10 item 2: H1(a) 'holds' only if n_br = 0 and n_osc = 0 in every projected evaluation run, with an n_osc
    value in EVERY projected evaluation run with status OK; otherwise 'not shown', with FR's sentence and the counts.
    Never 'holds' while an event stands. Every failed run is named, with their number, in either text."""
    ev_br = [b for b in breaches if b["evaluation"]]
    tail = f"; {_failed_nocount_text(list(failed_nocount))}" if failed_nocount else ""
    tail += f"; {_failed_counted_text(list(failed_counted))}" if failed_counted else ""
    if not ev_br and not osc and measured:
        return dict(status="holds", text=f"H1(a) holds: no certificate breach (n_br = 0) and no sustained coherent "
                                          f"set-point oscillation (n_osc = 0) in {n_ok} projected runs{tail}.")
    br = (f"no certificate breach (n_br = 0)" if not ev_br else
          f"certificate breach in {len(ev_br)} runs (n_br = 1, KR-5)")
    if osc:
        t = sum(o["n_osc_ticks"] for o in osc)
        aud = ", ".join(f"{k} ({v})" for k, v in cnt.items())
        oc = f"sustained coherent set-point oscillation observed in {len(osc)} runs ({t} ticks); audit: {aud}"
        oc += f"; events without an excerpt: {no_excerpt}" if no_excerpt else ""
    elif measured:
        oc = "no sustained coherent set-point oscillation (n_osc = 0)"
    else:
        oc = f"sustained oscillation not measured in {len(unmeasured)} of {n_ok} runs"
    if osc and not measured:
        oc += f"; not measured in {len(unmeasured)} of {n_ok} runs"
    return dict(status="not shown", text=f"H1(a) not shown: {br}; {oc}{tail}.")


def tuning_osc_removed(trials) -> dict:
    """FR §9.10 item 1 disclosure: per feeder and arm, the tuning trials made infeasible by n_osc > 0 (on any of
    their draws). trials: rows {feeder, arm, hp_key (or trial), n_osc}."""
    tot, bad = defaultdict(set), defaultdict(set)
    for r in trials:
        k = (r["feeder"], r["arm"]); t = r.get("hp_key", r.get("trial"))
        tot[k].add(t)
        if _num0(r.get("n_osc")) > 0:
            bad[k].add(t)
    out = defaultdict(dict)
    for (f, a), ts in sorted(tot.items()):
        out[f][a] = dict(removed=len(bad[(f, a)]), of=len(ts), text=f"{len(bad[(f, a)])} of {len(ts)} trials removed (n_osc > 0)")
    return dict(out)


def _role_data(desc: dict) -> dict:
    """descriptive['runs'|'windows'|'days'] (run-table rows of the DESCRIPTIVE_ROLES) -> {role: Data}."""
    role_of, runs = {}, defaultdict(list)
    for r in desc.get("runs") or []:
        ro = r.get("cell_role")
        if ro not in DESCRIPTIVE_ROLES:
            raise ValueError(f"descriptive: run {r.get('run_id')} has role {ro!r}; only {DESCRIPTIVE_ROLES}")
        role_of[r["run_id"]] = ro; runs[ro].append(r)
    win, day = defaultdict(list), defaultdict(list)
    for src, dst in (("windows", win), ("days", day)):
        for w in desc.get(src) or []:
            if w["run_id"] not in role_of:
                raise ValueError(f"descriptive: {src} row of unknown run {w['run_id']}")
            dst[role_of[w["run_id"]]].append(w)
    return {ro: Data(runs[ro], win[ro], day[ro]) for ro in runs}


def _cost_rel(core: Data, D: Data, mc: str, r: dict):
    """Per-window cost relative to no control, 100 sum_W (c - c_nc) / sum_W c_nc = x(arm) - x(B_nc), with B_nc the
    run's own reference: of its role's group if that group has U1 and B_nc, else of the core group (loader rule,
    docs/RUN_TABLES.md 'References'). Independent of which U1 the x values use. None if a run failed."""
    k = (int(r["draw"]), int(r["seed"]))
    own = D.runs.get((mc, "U1"), {}).get(k) is not None and D.runs.get((mc, "B_nc"), {}).get(k) is not None
    src = D if own else core
    b = src.runs.get((mc, "B_nc"), {}).get(k)
    if b is None or not _ok(r) or not _ok(b):
        return None
    if not _blank(r.get("ref_nc_run_id")) and not _blank(b.get("run_id")) and r["ref_nc_run_id"] != b["run_id"]:
        raise ValueError(f"descriptive {mc} {arm_id(r)} {k}: reference B_nc {r['ref_nc_run_id']} is not {b['run_id']}")
    wa, wb = D.win[(r["run_id"], mc)], src.win[(b["run_id"], mc)]
    if not wa or [w["w"] for w in wa] != [w["w"] for w in wb]:
        raise ValueError(f"descriptive {mc} {arm_id(r)} {k}: window lists differ from its B_nc or are empty")
    return np.array([w["x"] for w in wa], float) - np.array([w["x"] for w in wb], float)


def _compare(core, Dt, at, Db, ab, mc, draws, tag, entropy, B) -> dict:
    """Paired (target - base) over the (draw, seed) pairs of the target's runs in `draws`, per window: cost relative
    to no control (% J_nc), VM and VI. S-ALL procedures by draw count; failed pairs dropped and counted."""
    if mc in WHOLE_RUN:
        raise ValueError(f"descriptive comparisons are defined for window cells only, not {mc}")
    diffs = {"cost": {}, "VM": {}, "VI": {}}; lev = defaultdict(list); n = dropped = 0
    for k, rt in sorted(Dt.runs.get((mc, at), {}).items()):
        if k[0] not in draws:
            continue
        n += 1
        rb = Db.runs.get((mc, ab), {}).get(k)
        if rb is None:
            raise ValueError(f"descriptive {tag} {mc}: no base run {ab} at {k}")
        ct, cb = _cost_rel(core, Dt, mc, rt), _cost_rel(core, Db, mc, rb)
        if ct is None or cb is None:
            dropped += 1; continue
        wt, wb = Dt.win[(rt["run_id"], mc)], Db.win[(rb["run_id"], mc)]
        if [w["w"] for w in wt] != [w["w"] for w in wb]:
            raise ValueError(f"descriptive {tag} {mc} {k}: window lists differ")
        diffs["cost"][k] = ct - cb
        for m in ("VM", "VI"):
            diffs[m][k] = np.array([w[m] for w in wt], float) - np.array([w[m] for w in wb], float)
        lev["cost_target"].append(ct); lev["cost_base"].append(cb)
        lev["VM_target"].append(np.array([w["VM"] for w in wt], float)); lev["VM_base"].append(np.array([w["VM"] for w in wb], float))
    out = dict(pairs=n, dropped=dropped, label=DESC_LABEL,
               levels={k: float(np.concatenate(v).mean()) for k, v in lev.items()})
    for m, rr in diffs.items():
        ok = sorted({k[0] for k in rr})
        if len(ok) < 2:
            out[m] = dict(text="undefined (fewer than 2 draws with evaluable runs)"); continue
        procs = SALL_PROCS[len(draws)]
        ivs = S.intervals(S.Paired.from_runs(rr), S.analysis_rng(f"DESC|{tag}|{mc}|{m}", entropy), B=B, procs=procs,
                          expected_draws=ok, dropped_pairs=dropped)
        out[m] = {iv.procedure: dict(estimate=float(iv.estimate), ci95=[float(iv.ci95[0]), float(iv.ci95[1])])
                  for iv in ivs}
    return out


def _status_counts(D, mc, arm, draws) -> dict:
    c = defaultdict(int)
    for k, r in D.runs.get((mc, arm), {}).items():
        if k[0] in draws:
            c[r["status"]] += 1
    return dict(c)


def _run_col(D, mc, arm, draws, col):
    v = [r.get(col) for k, r in D.runs.get((mc, arm), {}).items() if k[0] in draws and _ok(r)]
    v = [float(x) for x in v if not _blank(x)]
    return dict(sum=float(sum(v)), n=len(v)) if v else "not in the run tables"


def safety_pair(core: Data, sp: Data, d4: dict | None, entropy, B) -> dict:
    """H1(a), Fig. 8: unprojected minus projected B2 and N3, 33-ii, draws 0-2, same set-point box (§A6.2)."""
    out = {}
    for arm in SAFETY_PAIR["arms"]:
        for mc in SAFETY_PAIR["metric_cells"]:
            if not sp.runs.get((mc, arm)):
                out[f"{mc}|{arm}"] = dict(text="not run"); continue
            row = _compare(core, sp, arm, core, arm, mc, SAFETY_PAIR["draws"], f"safety|{arm}", entropy, B)
            row["contrast"] = "unprojected - projected"
            row["status"] = dict(projected=_status_counts(core, mc, arm, SAFETY_PAIR["draws"]),
                                 unprojected=_status_counts(sp, mc, arm, SAFETY_PAIR["draws"]))
            row["box_change_minutes"] = dict(projected=_run_col(core, mc, arm, SAFETY_PAIR["draws"], "n_box"),
                                             unprojected=_run_col(sp, mc, arm, SAFETY_PAIR["draws"], "n_box"))
            for col in KR5_RUN_COLS:
                row[col] = dict(projected=_run_col(core, mc, arm, SAFETY_PAIR["draws"], col),
                                unprojected=_run_col(sp, mc, arm, SAFETY_PAIR["draws"], col))
            row["D4"] = {v: ((d4 or {}).get(v) or {}).get(arm, "not given") for v in ("core", "safety_pair")}
            out[f"{mc}|{arm}"] = row
    return out


def secondary_2(core: Data, s2: Data, entropy, B) -> dict:
    """S2 (§A6.3 (2)): a_d = 0.20 (box 0.80 Q_max) minus the core a_d = 0.10 (box 0.90 Q_max), same arm, 33-iii,
    draws 0-2, every arm of the run except B_nc; cost relative to no control, so each a_d keeps its own U1."""
    out = {}
    for mc in S2_SPEC["metric_cells"]:
        for arm in sorted({a for (m, a) in s2.runs if m == mc} - {"B_nc"}):
            bad = [r["a_d"] for r in s2.runs[(mc, arm)].values() if not _blank(r.get("a_d")) and float(r["a_d"]) != S2_SPEC["a_d"]]
            if bad:
                raise ValueError(f"S2 {mc} {arm}: a_d {bad[0]} != {S2_SPEC['a_d']}")
            row = _compare(core, s2, arm, core, arm, mc, S2_SPEC["draws"], f"S2|{arm}", entropy, B)
            row["contrast"] = "a_d 0.20 - a_d 0.10"
            row["note"] = "its cost includes the 20 % headroom (box 0.80 Q_max), stated as such (D-018)"
            out[f"{mc}|{arm}"] = row
    return out


def secondary_3(core: Data, s3: Data, entropy, B) -> dict:
    """S3 (§A6.3 (3)): probe cost = dithered core run (a_d 0.10, box 0.90 Q_max) minus the no-dither run (full box),
    same arm, 33-ii, draws 0-2; total only: S3_TEXT (FR §9.9 item 2, the split is withdrawn)."""
    out = {}
    for mc in S3_SPEC["metric_cells"]:
        for arm in S3_SPEC["arms"]:
            if not s3.runs.get((mc, arm)):
                out[f"{mc}|{arm}"] = dict(text="not run"); continue
            row = _compare(core, core, arm, s3, arm, mc, S3_SPEC["draws"], f"S3|{arm}", entropy, B)
            row["contrast"] = "probe cost: dithered (0.90 box) - no dither (full box)"
            row["split"] = S3_TEXT
            out[f"{mc}|{arm}"] = row
    return out


def st_rank(tune: dict, j: int = ST_TOP) -> list:
    """FR §9.8 item 1: trials ranked by J_tune ascending, finite only, ties to the lower trial number; top j."""
    fin = [(float(v), int(t)) for t, v in tune.items() if not _blank(v) and np.isfinite(float(v))]
    return [t for _, t in sorted(fin)][:j]


def secondary_t(st: dict) -> dict:
    """S-T (D-022 item 4; FR §9.8 item 1): st = {feeder: {arm: {"tune": {trial: J_tune}, "st": {"top<j>": J on the
    90-day S-T episode}, "st_n_osc": {"top<j>": n_osc}}}}. FR §9.13 item 2: a run with n_osc > 0 ranks last, as the
    event makes a tuning trial infeasible; its J and n_osc stay printed. Per arm: the top-j trials, their S-T J,
    Spearman's rank correlation of the two rankings and whether the selected trial stays first. Reported only; it never changes a winner, a comparator or a code."""
    from scipy import stats as sst
    out = {"caption": ST_CAPTION}
    for f, arms in sorted(st.items()):
        for a, v in sorted(arms.items()):
            top = st_rank(v["tune"]); k, T = len(top), len(v["tune"])
            sj = [v["st"].get(f"top{i + 1}") for i in range(k)]
            if any(x is None for x in sj):
                raise ValueError(f"S-T {f} {a}: no S-T value for top{sj.index(None) + 1}")
            sj = [float("inf") if _blank(x) else float(x) for x in sj]      # a final failure scores +inf (§9.9)
            osc = [int((v.get("st_n_osc") or {}).get(f"top{i + 1}") or 0) for i in range(k)]
            key = [float("inf") if n else x for x, n in zip(sj, osc)]      # ranking score (FR §9.13 item 2)
            row = dict(trials=top, J_tune=[float(v["tune"][t]) for t in top], J_st=sj, n_osc=osc, label=DESC_LABEL,
                       shown=[ST_FAILED if not np.isfinite(x) else f"{x:.4g}" + (f" (oscillation, n_osc = {n})" if n else "")
                              for x, n in zip(sj, osc)],
                       failed=[f"top{i + 1}" for i, x in enumerate(sj) if not np.isfinite(x)], caption=ST_CAPTION)
            if k < ST_TOP:
                row["text"] = f"{k} finite of {T} trials"
            r = sst.rankdata(key)                    # infinite score (KR-5 / failure / oscillation) ranks last
            row["spearman"] = float(sst.spearmanr(np.arange(1, k + 1), r).statistic) if k >= 3 and len(set(r)) > 1 else None
            row["selected_stays_first"] = bool(k > 0 and np.isfinite(key[0]) and key[0] == min(key))          # ties: lower tuning rank
            out[f"{f}|{a}"] = row
    return out


def descriptive_outputs(core: Data, rd: dict, desc: dict, entropy, B) -> dict:
    """All O-19a outputs from Analysis(descriptive=...); rd = _role_data(desc). A role not given reads 'not run'."""
    out = dict(label=DESC_LABEL)
    out["safety_pair"] = safety_pair(core, rd["safety_pair"], desc.get("d4"), entropy, B) if "safety_pair" in rd else "not run"
    out["S2"] = secondary_2(core, rd["secondary_2"], entropy, B) if "secondary_2" in rd else "not run"
    out["S3"] = secondary_3(core, rd["secondary_3"], entropy, B) if "secondary_3" in rd else "not run"
    out["S_T"] = secondary_t(desc["st"]) if desc.get("st") else "not run"
    return out


# ======================================================================================================================
# Diagnostics D1-D3 (plan §A9; FR_ruling_B24_B25 §9.12; prompt 2026-12-25_estimator_probe, A5). Probe file format v1:
# A8_wave2_report.md §22.1 (runner.probe). Diagnostic only: never in a code, a Holm family, the abstract or the
# conclusions, never a "best" mark; every arm reported together, no ranking. Wording fixed in thresholds.yaml
# metrics.diagnostics (tested for equality).
# ======================================================================================================================
D1_TEXT = "estimate error at visit ends against each regime's model (diagnostic, descriptive)"
D2_TEXT = "change in estimate error between first and later visits (diagnostic, descriptive)"
DIAG_SENTENCE = ("These diagnostics describe estimate accuracy only; they were not tested, and the closed-loop value "
                 "of any accuracy difference is bounded by the value gate and the F2 results.")
D3_NOT_PRODUCED = "not produced (inputs not stored; decided before the freeze)"
NOT_STORED = "not stored"
PROBE_ROLES = dict(start=0, visit_end=1, pre_next=2, end=3)
DIAG_CSV_COLS = ("diagnostic", "quantity", "cell_role", "feeder", "cell", "arm", "draw", "seed", "run_id", "status",
                 "tick", "entry", "entry_cfg", "regime", "estimate", "value")


class RegimeTruth:
    """AC truth of each regime (plant configuration j) from the FROZEN feeder code, not from the runs (prompt item
    1): X_j = d|V|/dQ of configuration j at the mean operating point (grid.operating.injections 'mean'), the same
    construction as X0 = X_{j=0} (runner.world); Pi(X_j) by the frozen projector onto the feeder's hull (wolfe2,
    as D4). Built lazily per configuration."""

    def __init__(self, feeder: str, method: str = "wolfe2"):
        from ..runner import world
        from ..grid import operating
        self.W = world.get(feeder)
        self.inj = operating.injections(self.W.F, "mean")
        self.method = method
        self._X, self._PX, self._proj = {}, {}, None
        self.X0, self.x0_norm = np.asarray(self.W.X0, float), float(self.W.x0_norm)

    def X(self, j: int) -> np.ndarray:
        j = int(j)
        if j not in self._X:
            pl = self.W.plants[j]
            V = pl.solve(pl.S_from(*self.inj))
            self._X[j] = np.asarray(pl.sens(V, "q"), float)
        return self._X[j]

    def PX(self, j: int) -> np.ndarray:
        j = int(j)
        if j not in self._PX:
            if self._proj is None:
                from ..control.projection import Projector
                self._proj = Projector(self.W.V, self.W.x0_norm, self.method)
            self._PX[j] = np.asarray(self._proj(self.X(j)), float)
        return self._PX[j]


class SyntheticTruth:
    """Truth with given matrices (tests): X = {j: X_j}, PX = {j: Pi(X_j)} (default X_j), X0."""

    def __init__(self, X: dict, X0, PX: dict | None = None):
        self._X = {int(k): np.asarray(v, float) for k, v in X.items()}
        self._PX = {int(k): np.asarray(v, float) for k, v in (PX or X).items()}
        self.X0 = np.asarray(X0, float); self.x0_norm = float(np.linalg.norm(self.X0, 2))

    def X(self, j):
        return self._X[int(j)]

    def PX(self, j):
        return self._PX[int(j)]


def _E(Xe, Xj, x0n) -> float:
    return float(np.linalg.norm(np.asarray(Xe, float) - Xj, 2) / x0n)


def probe_run(pr: dict, truth) -> dict:
    """D1-D3 of one run from its probe dict (runner.probe.read_probe). D1: E_{e,j} = ||X(end of visit e) - X_j||_2 /
    ||X0||_2 for every regime j of the run, raw (X_raw) and projected (X_proj), and the compression ratio
    ||X_proj - Pi(X_j)|| / ||X_raw - X_j|| at the visit's own regime. D2 (A3 §3.3 (a)): per entry e into regime j,
    with the estimate on the tick before e starts (pre_next): a re-entry adds E_pre(e),j - E_end(prev visit to j),j
    to BWT_X; a first entry adds E_pre(e),j - b_j to FWT_X, b_j = ||X0 - X_j|| / ||X0||. D3: lambda_min / max."""
    role = np.asarray(pr["role"]).astype(int); entry = np.asarray(pr["entry"]).astype(int)
    ecfg = np.asarray(pr["entry_cfg"]).astype(int); tick = np.asarray(pr["t"]).astype(int)
    est = {"raw": np.asarray(pr["X_raw"], float), "proj": np.asarray(pr["X_proj"], float)}
    x0n = truth.x0_norm
    ve = [i for i in np.argsort(tick, kind="stable") if role[i] == PROBE_ROLES["visit_end"] and entry[i] >= 0]
    cfg_of = {int(entry[i]): int(ecfg[i]) for i in ve}
    regimes = sorted(set(cfg_of.values()))
    d1 = []
    for i in ve:
        j0 = int(ecfg[i])
        den = float(np.linalg.norm(est["raw"][i] - truth.X(j0), 2))
        num = float(np.linalg.norm(est["proj"][i] - truth.PX(j0), 2))
        d1.append(dict(tick=int(tick[i]), entry=int(entry[i]), entry_cfg=j0,
                       E={k: {j: _E(v[i], truth.X(j), x0n) for j in regimes} for k, v in est.items()},
                       compression=(num / den if den > 0 else None)))
    pre = {int(entry[i]) + 1: i for i in range(len(role)) if role[i] == PROBE_ROLES["pre_next"]}   # before entry e
    end_of = {int(entry[i]): i for i in ve}
    terms = {k: dict(BWT=[], FWT=[]) for k in est}
    last = {}
    for e in sorted(cfg_of):
        j = cfg_of[e]
        if e in pre:
            for k, v in est.items():
                ep = _E(v[pre[e]], truth.X(j), x0n)
                if j in last:
                    terms[k]["BWT"].append(ep - _E(v[last[j]], truth.X(j), x0n))
                else:
                    terms[k]["FWT"].append(ep - _E(truth.X0, truth.X(j), x0n))
        last[j] = end_of[e]
    d2 = {k: {m: (float(np.mean(t)) if t else None) for m, t in v.items()} | {f"n_{m}": len(t) for m, t in v.items()}
          for k, v in terms.items()}
    if "lam_min" in pr and "lam_max" in pr:
        d3 = dict(h_t=[int(x) for x in np.asarray(pr.get("h_t", []))], lam_min=[float(x) for x in pr["lam_min"]],
                  lam_max=[float(x) for x in pr["lam_max"]])
    else:
        d3 = "not applicable (no F_IV instrument matrix)"
    return dict(status="stored", regimes=regimes, D1=d1, D2=d2, D3=d3)


def _q(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if not len(v):
        return None
    return dict(n=int(len(v)), min=float(v.min()), p10=float(np.quantile(v, .1)), median=float(np.median(v)),
                p90=float(np.quantile(v, .9)), max=float(v.max()))


def _draw_spread(vals: dict):
    """{draw: [run values]} -> mean over runs, draw means and their SD (ddof 1) across draws."""
    allv = [x for v in vals.values() for x in v if x is not None]
    if not allv:
        return None
    dm = {d: float(np.mean([x for x in v if x is not None])) for d, v in sorted(vals.items())
          if any(x is not None for x in v)}
    sd = float(np.std(list(dm.values()), ddof=1)) if len(dm) > 1 else None
    return dict(mean=float(np.mean(allv)), n_runs=len(allv), draw_means=dm, draw_sd=sd)


def diagnostics(probes, truth=None) -> dict:
    """D1-D3 for every run of an arm with an estimate. probes: [{"run": {feeder, cell, arm, variant, draw, seed,
    run_id, cell_role}, "probe": runner.probe.read_probe(...) or None}]. A run without a probe file reads 'not
    stored', never 0; an aborted run's probe (meta.complete False) is listed and left out of the summaries.
    truth: {feeder: RegimeTruth | SyntheticTruth}; missing feeders are built from the frozen feeder code."""
    truth = dict(truth or {})
    runs, groups = [], defaultdict(list)
    for p in probes:
        r = p["run"]; pr = p.get("probe")
        key = (str(r.get("cell_role") or "core"), r["feeder"], r["cell"], arm_id(r))
        base = dict(cell_role=key[0], feeder=key[1], cell=key[2], arm=key[3], draw=int(r["draw"]),
                    seed=int(r["seed"]), run_id=r.get("run_id"))
        if pr is None:
            res = dict(base, status=NOT_STORED)
        else:
            meta = pr.get("meta") or {}
            if isinstance(meta, str):
                import json
                meta = json.loads(meta)
            if r["feeder"] not in truth:
                truth[r["feeder"]] = RegimeTruth(r["feeder"])
            res = dict(base, **probe_run(pr, truth[r["feeder"]]))
            if meta.get("complete") is False:
                res["status"] = f"stored, run not complete ({meta.get('status')})"
        runs.append(res); groups[key].append(res)
    arms = {}
    for key, rs in sorted(groups.items()):
        ok = [r for r in rs if r["status"] == "stored"]
        row = dict(n_runs=len(rs), n_not_stored=sum(r["status"] == NOT_STORED for r in rs),
                   n_not_complete=sum(r["status"].startswith("stored, run not complete") for r in rs))
        if not ok:
            row.update(D1=NOT_STORED, D2=NOT_STORED, D3=NOT_STORED)
        else:
            own = {k: [x["E"][k][x["entry_cfg"]] for r in ok for x in r["D1"]] for k in ("raw", "proj")}
            oth = {k: [v for r in ok for x in r["D1"] for j, v in x["E"][k].items() if j != x["entry_cfg"]]
                   for k in ("raw", "proj")}
            comp = [x["compression"] for r in ok for x in r["D1"] if x["compression"] is not None]
            row["D1"] = dict(own_regime={k: _q(v) for k, v in own.items()}, other_regimes={k: _q(v) for k, v in oth.items()},
                             compression_ratio=_q(comp))
            row["D2"] = {k: {m: _draw_spread(_by_draw(ok, k, m)) for m in ("BWT", "FWT")} for k in ("raw", "proj")}
            if all(isinstance(r["D3"], str) for r in ok):
                row["D3"] = "not applicable (no F_IV instrument matrix)"
            else:
                row["D3"] = dict(lam_min=_q([x for r in ok if isinstance(r["D3"], dict) for x in r["D3"]["lam_min"]]),
                                 lam_max=_q([x for r in ok if isinstance(r["D3"], dict) for x in r["D3"]["lam_max"]]),
                                 not_produced={"IV_error": D3_NOT_PRODUCED, "dither_signature": D3_NOT_PRODUCED})
        arms["|".join(key)] = row
    return dict(status="diagnostic only: never in a code, a Holm family, the abstract or the conclusions; no ranking",
                sentence=DIAG_SENTENCE, D1_text=D1_TEXT, D2_text=D2_TEXT,
                D3_text="lambda_min and lambda_max of the instrument matrix per hour; IV error and dither signature: "
                        + D3_NOT_PRODUCED, arms=arms, runs=runs)


def _by_draw(runs, k, m) -> dict:
    out = defaultdict(list)
    for r in runs:
        out[r["draw"]].append(r["D2"][k][m])
    return out


def diagnostics_rows(diag: dict) -> list:
    """Long-format rows (DIAG_CSV_COLS) of every run: D1 E per (visit end, regime, estimate) and compression ratio,
    D2 per run, D3 per hour; a run without a probe gives one row with status 'not stored' and an empty value."""
    rows = []
    for r in diag["runs"]:
        b = {c: r.get(c) for c in ("cell_role", "feeder", "cell", "arm", "draw", "seed", "run_id", "status")}
        if r["status"] == NOT_STORED:
            rows.append(dict(b, diagnostic="", quantity="", value="")); continue
        for x in r["D1"]:
            for k, E in x["E"].items():
                for j, v in E.items():
                    rows.append(dict(b, diagnostic="D1", quantity="E", tick=x["tick"], entry=x["entry"],
                                     entry_cfg=x["entry_cfg"], regime=j, estimate=k, value=v))
            rows.append(dict(b, diagnostic="D1", quantity="compression_ratio", tick=x["tick"], entry=x["entry"],
                             entry_cfg=x["entry_cfg"], value="" if x["compression"] is None else x["compression"]))
        for k, v in r["D2"].items():
            for m in ("BWT", "FWT"):
                rows.append(dict(b, diagnostic="D2", quantity=f"{m}_X", estimate=k, value="" if v[m] is None else v[m]))
        if isinstance(r["D3"], dict):
            for t, lo, hi in zip(r["D3"]["h_t"], r["D3"]["lam_min"], r["D3"]["lam_max"]):
                rows.append(dict(b, diagnostic="D3", quantity="lam_min", tick=t, value=lo))
                rows.append(dict(b, diagnostic="D3", quantity="lam_max", tick=t, value=hi))
    return [{c: ("" if row.get(c) is None else row.get(c)) for c in DIAG_CSV_COLS} for row in rows]


def write_diagnostics_csv(diag: dict, path) -> str:
    import csv
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=DIAG_CSV_COLS); w.writeheader()
        for row in diagnostics_rows(diag):
            w.writerow(row)
    return str(path)
