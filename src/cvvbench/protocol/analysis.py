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

from collections import defaultdict

import numpy as np
import yaml

from ..runner import manifest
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
VARIANT_ARM = {"L30": "_30min", "Linf": "_inf"}          # B8 variants (A1 roster names B8_30min, B8_inf)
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
    return dict(procedures=procs, draws={k: [int(x) for x in v] for k, v in dr["evaluation"].items()},
                seeds=[int(s) for s in dr["evaluation_seed_ids"]], comparator_set=cset, rosters=rosters,
                fail_share=float(fr["failed_share_of_arm_runs_in_cell_ge"]), fail_whole_draw=bool(fr["or_whole_draw_lost"]),
                three_draw_label=st["three_draw_row_label"])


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


# ------------------------------------------------------------------------------------------------- data assembly
def arm_id(row: dict) -> str:
    return str(row["arm"]) + VARIANT_ARM.get(str(row.get("variant") or ""), "")


def _ok(row) -> bool:
    return row["status"] == "OK"


class Data:
    """Index over the run tables (lists of dicts; pandas rows via .to_dict('records'))."""

    def __init__(self, runs: list, windows: list, days: list):
        self.runs = defaultdict(dict)                # (mc, arm) -> {(draw, seed): row}
        for r in runs:
            self.runs[(r["metric_cell"], arm_id(r))][(int(r["draw"]), int(r["seed"]))] = r
        self.win = defaultdict(list)                 # (run_id, mc) -> rows sorted by w
        for w in windows:
            if w["kind"] != "run":
                self.win[(w["run_id"], w["metric_cell"])].append(w)
        for v in self.win.values():
            v.sort(key=lambda w: int(w["w"]))
        self.day = defaultdict(list)
        for d in days:
            self.day[(d["run_id"], d["metric_cell"])].append(d)
        for v in self.day.values():
            v.sort(key=lambda d: int(d["day"]))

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


class Analysis:
    def __init__(self, data: Data, cfg: dict, tuning: dict, ceilings: dict, *, other_weightings: dict | None = None,
                 entropy: int | None = None, B: int = S.B_MAIN, escalated: tuple = (), audits: dict | None = None):
        """tuning: {matrix cell: {arm: dict(J=<score on the cell's tuning windows>, excess=<per-window-mean excess
        over U1 on the tuning draws, % J_nc>)}}; ceilings: {metric cell: g2_ceiling dict}."""
        self.d, self.cfg, self.tuning, self.ceilings = data, cfg, tuning, ceilings
        self.other = other_weightings or {}
        self.entropy, self.B, self.escalated = entropy, B, set(escalated)
        self.audits = audits or {}                   # D-019 audit results of item-9 comparisons (D-028 §5.1)
        self.comparator = {c: self.select_comparator(c) for c in tuning}
        self._fail = {}

    # ----- D-027 §2, §9
    def cset(self, cell: str) -> list:
        return self.cfg["comparator_set"]["escalated_cell" if cell in self.escalated else cell]

    def select_comparator(self, cell: str) -> str:
        """Best arm of C- on the cell's tuning windows (lowest J; ties to the C- order). N3 can never be chosen."""
        cs = self.cset(cell); sc = self.tuning[cell]
        miss = [a for a in cs if a not in sc]
        if miss:
            raise ValueError(f"{cell}: no tuning score for {miss}")
        best = min(cs, key=lambda a: (sc[a]["J"], cs.index(a)))
        assert best not in O.NEVER_REFERENCE
        return best

    def resolve(self, vs: str, mc: str) -> str:
        return self.comparator[MATRIX_CELL[mc]] if vs == "C" else vs

    # ----- failures
    def fail(self, mc: str, arm: str) -> dict:
        k = (mc, arm)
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
        p, n_drop = self.paired(mc, a, b, metric)
        rule, _ = self._pair_fail(mc, a, b)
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
        rule, dropped = self._pair_fail(mc, arm, comp)
        rule = rule or self._pair_fail(mc, arm, "B0")[0]
        k = len(dropped | set(self.fail(mc, "B0")["failed"]))
        c = O.Contrast(cell=mc, contrast=f"{arm}-vs-{comp}", cost=self.intervals(mc, arm, comp, "cost"),
                       comparator_excess=self.tuning[cell][comp]["excess"],
                       vm=self.intervals(mc, arm, "B0", "VM"), vs_u1=self.intervals(mc, arm, "U1", "cost"),
                       vs_R={r: self.intervals(mc, arm, r, "cost") for r in self.cset(cell)},
                       ceiling=self.ceilings[mc], other_weightings=tuple(self.other.get(mc, ())),
                       exploratory=exploratory, run_failures=k, failure_rule_hit=rule)
        O.decide(c)
        if len(self.cfg["draws"][cell]) == 3:
            c.flags.append(self.cfg["three_draw_label"])
            if cell == "MV-mix":
                c.flags.append("conditional on the drawn schedules")
        return c

    def ni(self, mc: str, arm: str) -> dict:
        f = self.fail(mc, arm); rule, dropped = self._pair_fail(mc, arm, "B0")
        return O.vm_noninferiority(mc, self.intervals(mc, arm, "B0", "VM"), f"{arm}-vs-B0", arm, "B0",
                                   cert_breach=f["cert_breach"], failure_rule_hit=rule, run_failures=len(dropped))

    def diff(self, mc: str, arm: str, vs: str, metric: str) -> dict:
        vs = self.resolve(vs, mc); rule, dropped = self._pair_fail(mc, arm, vs)
        return O.difference_test(mc, arm, vs, metric, self.intervals(mc, arm, vs, metric), rule, len(dropped))

    def half_ceiling(self, mc: str, arm: str, vs: str) -> dict:
        comp = self.resolve(vs, mc)
        r = O.e_half_ceiling(mc, self.intervals(mc, arm, comp, "cost"), self.ceilings[mc])
        r.update(arm=arm, vs=comp, test="half_ceiling", exploratory=True)
        return r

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
        out["abstract"] = O.abstract_counts(out["F2"], self.audits)       # D-028 §5.1, §5.2
        out["comparator"] = dict(self.comparator)
        out["wording_ofo_droop"] = {c: O.ofo_droop_wording([t for t, _ in out["F4"]], cells) for c, cells in
                                    (("33-i", ("33-i",)), ("33-ii", ("33-ii",)), ("33-iii", ("33-iii",)),
                                     ("MV-mix", ("MV-mix:background", "MV-mix:ii", "MV-mix:iii")))}
        out["failures"] = {f"{m}|{a}": dict(k=v["k"], rule=v["rule"], cert_breach=v["cert_breach"])
                           for (m, a), v in self._fail.items() if v["k"]}
        return out

    # ----- Tab. S-ALL (descriptive)
    def s_all(self, mc: str, metric: str = "cost") -> dict:
        arms = self.d.arms(mc)
        nonref = [a for a in arms if a not in TB.REFERENCE_ARMS and a.split("_")[0] not in TB.REFERENCE_ARMS]
        point = {}
        for a in arms:
            if a == "U1":
                point[a] = 0.0
                continue
            point[a] = self.intervals(mc, a, "U1", metric)[0].estimate if metric == "cost" else \
                self.intervals(mc, a, "B0", metric)[0].estimate if a != "B0" else 0.0
        paired = {(a, b): self.intervals(mc, a, b, metric) for i, a in enumerate(nonref) for b in nonref[i + 1:]}
        ref = tuple(a for a in arms if a not in nonref)
        return TB.best_marks(point, "lower", "ci", paired, reference=ref)
