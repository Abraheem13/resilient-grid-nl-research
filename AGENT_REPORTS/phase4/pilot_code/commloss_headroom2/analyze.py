"""Tables from results/main_pv*_cap*.{json,npz}: every number goes to results/tables.json, markdown to results/tables.md.

Intervals: percentile bootstrap, 2000 resamples of snapshots, stratified by topology, seed 20261231; paired differences
use the same resamples for both rules. "Best baseline" at an age = the baseline with the lowest J_eval at that age on
the SELECTION half of the validation weeks; all numbers shown are from the REPORT half.
"""
import json, pathlib, sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
AGES = ["0", "5", "14", "30", "60", "120", "240", "720", "1440", "inf"]
LOCAL = ["none", "default1547", "droop_shared", "droop_local", "affine_local", "affdz_local"]
BASELINES = ["none", "default1547", "droop_shared", "droop_local", "affine_local", "hold", "setpoint"]
CMD = ["hold", "setpoint", "aware", "aware_noage", "aware_nodrift", "aware_noanchor"]
NB = 2000


class Run:
    def __init__(self, pv, cap):
        tag = f"pv{pv}_cap{cap}"
        self.js = json.load(open(RES / f"main_{tag}.json"))
        self.z = np.load(RES / f"main_{tag}.npz")
        self.topo = self.z["topo"]; self.n = len(self.topo)
        rng = np.random.default_rng(20261231)
        idx = np.empty((NB, self.n), dtype=np.int64)
        for k in np.unique(self.topo):
            w = np.flatnonzero(self.topo == k)
            idx[:, w] = rng.choice(w, (NB, len(w)))
        self.idx = idx
        self.idx_mis = None
        self.rules = self.js["config"]["rules"]

    def key(self, rule, age, mis=False):
        a = "inf" if (rule in LOCAL or rule.startswith("REF") or rule.startswith("OFO:")) else age
        return ("MIS:" if mis else "") + f"{rule}|{a}"

    def series(self, rule, age, metric, mis=False):
        """Per-snapshot value. metric: loss_kw, anyviol (0/1), violint (1e-3 p.u. summed over buses), J_eval (kW-equivalent)."""
        k = self.key(rule, age, mis)
        if mis and (rule in LOCAL or age == "inf"):          # local rules / never-commanded: same as matched, subset T1-T5
            return self.series(rule, age, metric)[self.topo > 0]
        g = lambda m: self.z[f"{k}|{m}"].astype(float)
        if metric == "loss_kw":
            return 1e3 * g("loss")
        if metric == "anyviol":
            return 100.0 * (g("maxviol") > 1e-4)
        if metric == "violint":
            return 1e3 * g("sumviol")
        if metric == "J_eval":
            return 1e3 * (g("loss") + 1000.0 * g("sumviol2"))
        if metric == "ofo":
            return 1e3 * g("ofo")
        if metric == "qabs":
            return g("qabs")
        if metric == "worst":
            return g("maxviol")
        raise KeyError(metric)

    def mix(self, rule, metric, mis=False):
        return np.mean([self.series(rule, a, metric, mis) for a in AGES], 0)

    def ci(self, x, mis=False):
        idx = self.idx
        if mis:
            if self.idx_mis is None:
                sub = np.flatnonzero(self.topo > 0); t = self.topo[sub]
                rng = np.random.default_rng(20261232)
                im = np.empty((NB, len(sub)), dtype=np.int64)
                for k in np.unique(t):
                    w = np.flatnonzero(t == k); im[:, w] = rng.choice(w, (NB, len(w)))
                self.idx_mis = im
            idx = self.idx_mis
        b = x[idx].mean(1)
        return [float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]

    def sel(self, rule, age, what="J_eval"):
        return self.js["selection_means"][self.key(rule, age)][what]


def fmt(c, d=2):
    return f"{c[0]:.{d}f} [{c[1]:.{d}f}, {c[2]:.{d}f}]"


def main():
    out = {}; md = []
    runs = {}
    for f in sorted(RES.glob("main_pv*_cap*.json")):
        pv, cap = f.stem.replace("main_pv", "").split("_cap")
        runs[(pv, cap)] = Run(pv, cap)
    METS = [("J_eval", "J_eval, kW-equivalent (loss_MW + 1000 * sum excess^2, no margin, x1000)", 2), ("loss_kw", "Mean losses, kW", 2),
            ("anyviol", "Share of snapshots with any bus outside 0.95-1.05 by more than 1e-4 p.u., %", 2),
            ("violint", "Violation integral: sum over buses of the excess, 1e-3 p.u. per snapshot (= 1e-3 p.u.*min per minute)", 3)]
    for (pv, cap), r in runs.items():
        o = out.setdefault(f"pv{pv}_cap{cap}", {})
        main_cap = cap == "2.0"
        rules = [x for x in r.rules]
        cfg = r.js["config"]
        md.append(f"\n## PV scale {pv}, slope cap {cap if cap.startswith('abs') else 'x' + cap} ({cfg['cap_qS_per_pu']:.2f} q/S per p.u. = {cfg['cap_mvar_per_pu']:.2f} MVAr per p.u.), report set: {r.n} snapshots ({cfg['N_REP']} per topology)\n")
        # ---- references and age-independent rows
        refs = [("REF_hard", "hard-constrained optimum (min losses s.t. 0.95-1.05 at every bus)"), ("REF_pen0", "argmin J_eval (penalised, no margin)"),
                ("hold@0", "central command, fresh (argmin J, LAM 1000, MARGIN 0.005) = every command rule at age 0")]
        o["references"] = {}
        md.append("### References and rules that never use a command\n")
        md.append("| rule | n par | J_eval | losses kW | any-viol % | viol integral | worst excess p.u. | mean abs q/S | not converged |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        rows = [(k, d) for k, d in refs] + [(x, x) for x in LOCAL if x in rules]
        for k, d in rows:
            rule, age = ("hold", "0") if k == "hold@0" else (k, "inf")
            c = {m: r.ci(r.series(rule, age, m)) for m, _, _ in METS}
            c["worst"] = float(r.series(rule, age, "worst").max()); c["qabs"] = float(r.series(rule, age, "qabs").mean())
            c["nonconv"] = r.js["diagnostics"]["nonconv"].get(r.key(rule, age), 0)
            c["n_params"] = r.js["training"].get(rule, {}).get("n_params", 0)
            o["references"][k] = c
            md.append(f"| {d} | {c['n_params']} | {fmt(c['J_eval'])} | {fmt(c['loss_kw'])} | {fmt(c['anyviol'])} | {fmt(c['violint'], 3)} | {c['worst']:.4f} | {c['qabs']:.3f} | {c['nonconv']} |")
        gap = r.ci(r.series("hold", "0", "loss_kw") - r.series("REF_hard", "inf", "loss_kw"))
        gapj = r.ci(r.series("hold", "0", "J_eval") - r.series("REF_pen0", "inf", "J_eval"))
        gaph = r.ci(r.series("REF_hard", "inf", "J_eval") - r.series("REF_pen0", "inf", "J_eval"))
        o["central_vs_hard_loss_kw"] = gap; o["central_vs_pen0_J_eval"] = gapj; o["hard_vs_pen0_J_eval"] = gaph
        md.append(f"\nPenalised central optimum (the planned controller) minus hard-constrained optimum, losses: {fmt(gap, 3)} kW; "
                  f"its J_eval minus the J_eval minimum: {fmt(gapj, 3)}; hard-constrained optimum J_eval minus the J_eval minimum: {fmt(gaph, 3)}.")
        h = r.js["diagnostics"]["hard"]
        md.append(f"Hard-constrained reference: {h['infeasible']} of {h['n']} snapshots infeasible even at the best q (largest unavoidable excess {h['tstar_max']:.4f} p.u.), "
                  f"{h['fallback']} fell back to a start point, {h['failed_starts']} of {h['failed_starts'] + h['ok_starts']} SLSQP starts rejected, "
                  f"{h['spread_gt_1w']} snapshots where accepted starts differ by more than 1 W (largest {h['spread_max_kw']:.4f} kW), worst excess at the solution {h['maxviol_max']:.2e} p.u.\n")
        o["hard_diag"] = h
        # ---- by age
        o["by_age"] = {}
        show = [x for x in ["none", "default1547", "droop_shared", "droop_local", "affine_local", "affdz_local", "hold", "setpoint", "aware",
                            "aware_noage", "aware_nodrift", "aware_noanchor"] if x in rules]
        for m, title, dg in METS:
            md.append(f"### {title}\n")
            md.append("| rule | " + " | ".join(f"age {a}" for a in AGES) + " | age mixture |")
            md.append("|---|" + "---|" * (len(AGES) + 1))
            for rule in show:
                cs = {a: r.ci(r.series(rule, a, m)) for a in (AGES if rule not in LOCAL else ["inf"])}
                cm = r.ci(r.mix(rule, m))
                o["by_age"].setdefault(rule, {})[m] = dict(cs, mixture=cm)
                if rule in LOCAL:
                    md.append(f"| {rule} | " + " | ".join(["same"] * (len(AGES) - 1)) + f" | {fmt(cs['inf'], dg)} | {fmt(cm, dg)} |")
                else:
                    md.append(f"| {rule} | " + " | ".join(fmt(cs[a], dg) for a in AGES) + f" | {fmt(cm, dg)} |")
            md.append("")
        # ---- paired differences: proposed minus best baseline
        md.append("### Paired differences: proposed rule (aware) minus the best baseline (negative = proposed better)\n")
        md.append("Best baseline per age chosen on the selection half by J_eval; numbers from the report half. 'Extended' adds `affdz_local` "
                  "(per-inverter affine rule with dead band, the proposed rule without any command) to the baseline list.\n")
        md.append("| age | best baseline | d J_eval | d losses kW | d any-viol %-points | d viol integral | best extended baseline | d J_eval vs extended | d any-viol vs extended |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        o["paired"] = {}
        bl = [b for b in BASELINES if b in rules]
        blx = bl + ["affdz_local"]
        env = {}; envx = {}
        for a in AGES:
            best = min(bl, key=lambda b: r.sel(b, a)); bestx = min(blx, key=lambda b: r.sel(b, a))
            env[a] = best; envx[a] = bestx
            d = {m: r.ci(r.series("aware", a, m) - r.series(best, a, m)) for m, _, _ in METS}
            d["best_baseline"] = best; d["best_extended"] = bestx
            d["ext_J_eval"] = r.ci(r.series("aware", a, "J_eval") - r.series(bestx, a, "J_eval"))
            d["ext_anyviol"] = r.ci(r.series("aware", a, "anyviol") - r.series(bestx, a, "anyviol"))
            d["ext_loss_kw"] = r.ci(r.series("aware", a, "loss_kw") - r.series(bestx, a, "loss_kw"))
            d["vs_affdz_J_eval"] = r.ci(r.series("aware", a, "J_eval") - r.series("affdz_local", a, "J_eval"))
            o["paired"][a] = d
            md.append(f"| {a} | {best} | {fmt(d['J_eval'], 3)} | {fmt(d['loss_kw'], 3)} | {fmt(d['anyviol'], 2)} | {fmt(d['violint'], 4)} | {bestx} | {fmt(d['ext_J_eval'], 3)} | {fmt(d['ext_anyviol'], 2)} |")
        selmix = lambda b: np.mean([r.sel(b, a) for a in AGES])
        best_single = min(bl, key=selmix); best_single_x = min(blx, key=selmix)
        d1 = {m: r.ci(r.mix("aware", m) - r.mix(best_single, m)) for m, _, _ in METS}
        d1x = {m: r.ci(r.mix("aware", m) - r.mix(best_single_x, m)) for m, _, _ in METS}
        envmix = lambda e, m: np.mean([r.series(e[a], a, m) for a in AGES], 0)
        d2 = {m: r.ci(r.mix("aware", m) - envmix(env, m)) for m, _, _ in METS}
        d2x = {m: r.ci(r.mix("aware", m) - envmix(envx, m)) for m, _, _ in METS}
        d3 = r.ci(r.mix("aware", "J_eval") - r.mix("affdz_local", "J_eval"))
        rel = lambda d, ref: [100 * v / ref for v in d]
        refJ = float(r.mix(best_single_x, "J_eval").mean())
        o["paired"]["mixture_vs_best_single"] = dict(d1, best_baseline=best_single)
        o["paired"]["mixture_vs_best_single_extended"] = dict(d1x, best_baseline=best_single_x, J_eval_pct=rel(d1x["J_eval"], refJ))
        o["paired"]["mixture_vs_switch_envelope"] = dict(d2, envelope=env)
        o["paired"]["mixture_vs_switch_envelope_extended"] = dict(d2x, envelope=envx, J_eval_pct=rel(d2x["J_eval"], refJ))
        o["paired"]["mixture_vs_affdz_J_eval"] = d3
        md.append(f"| mixture, best single rule | {best_single} | {fmt(d1['J_eval'], 3)} | {fmt(d1['loss_kw'], 3)} | {fmt(d1['anyviol'], 2)} | {fmt(d1['violint'], 4)} | {best_single_x} | {fmt(d1x['J_eval'], 3)} | {fmt(d1x['anyviol'], 2)} |")
        md.append(f"| mixture, per-age best rule (ideal switch) | per age | {fmt(d2['J_eval'], 3)} | {fmt(d2['loss_kw'], 3)} | {fmt(d2['anyviol'], 2)} | {fmt(d2['violint'], 4)} | per age | {fmt(d2x['J_eval'], 3)} | {fmt(d2x['anyviol'], 2)} |")
        wk = (r.z["t_min"] // 1440) // 7
        pw = {}
        for nm, other in (("best_single", r.mix(best_single, "J_eval")), ("best_single_extended", r.mix(best_single_x, "J_eval")),
                          ("switch_envelope_extended", envmix(envx, "J_eval"))):
            dd = r.mix("aware", "J_eval") - other
            pw[nm] = {int(w): float(dd[wk == w].mean()) for w in np.unique(wk)}
        o["paired"]["mixture_J_eval_by_report_week"] = pw
        md.append("\nThe intervals resample snapshots, not weeks; the report half has only five weeks. Mixture d J_eval per report week (weeks "
                  + ", ".join(str(w) for w in pw["best_single"]) + f"): against {best_single} " + ", ".join(f"{v:.2f}" for v in pw["best_single"].values())
                  + f"; against {best_single_x} " + ", ".join(f"{v:.2f}" for v in pw["best_single_extended"].values())
                  + "; against the extended ideal switch " + ", ".join(f"{v:.2f}" for v in pw["switch_envelope_extended"].values()) + ".")
        md.append(f"\nIn per cent of the best extended single rule's mixture J_eval ({refJ:.2f}): against it {fmt(rel(d1x['J_eval'], refJ), 2)} %, against the extended ideal switch {fmt(rel(d2x['J_eval'], refJ), 2)} %.\n")
        abl = [x for x in ("aware_noage", "aware_nodrift", "aware_noanchor", "affdz_local", "setpoint", "hold") if x in rules]
        o["ablations_mixture_J_eval_aware_minus"] = {x: r.ci(r.mix("aware", "J_eval") - r.mix(x, "J_eval")) for x in abl}
        md.append("Mixture d J_eval, proposed rule minus its ablations and special cases (negative = the full rule is better): "
                  + "; ".join(f"{x} {fmt(v, 3)}" for x, v in o["ablations_mixture_J_eval_aware_minus"].items()) + ".\n")
        # ---- distance of the best rules to the references
        md.append("### Distance to the references (paired, report half)\n")
        md.append("| rule, age | losses minus hard-constrained optimum, kW | any-viol minus hard optimum, %-points | J_eval minus J_eval minimum |")
        md.append("|---|---|---|---|")
        o["to_refs"] = {}
        cand = [("droop_local", "inf"), ("affine_local", "inf"), ("affdz_local", "inf")] + [("aware", a) for a in ("5", "14", "60", "240", "1440", "inf")] + [("hold", "14"), ("setpoint", "14")]
        for rule, a in cand:
            if rule not in rules:
                continue
            c = dict(loss=r.ci(r.series(rule, a, "loss_kw") - r.series("REF_hard", "inf", "loss_kw")),
                     anyviol=r.ci(r.series(rule, a, "anyviol") - r.series("REF_hard", "inf", "anyviol")),
                     J=r.ci(r.series(rule, a, "J_eval") - r.series("REF_pen0", "inf", "J_eval")))
            o["to_refs"][f"{rule}@{a}"] = c
            md.append(f"| {rule}, {a} | {fmt(c['loss'], 3)} | {fmt(c['anyviol'], 2)} | {fmt(c['J'], 3)} |")
        md.append("")
        # ---- command computed on the base topology
        md.append("### Command computed on the base topology, network on T1-T5 (report half, T1-T5 snapshots only)\n")
        md.append("| rule | condition | " + " | ".join(f"age {a}" for a in AGES[:-1]) + " |")
        md.append("|---|---|" + "---|" * (len(AGES) - 1))
        o["mismatch"] = {}
        sub = r.topo > 0
        for rule in [x for x in ("hold", "setpoint", "aware") if x in rules]:
            for cond in ("matched", "base command"):
                cs = {}
                for a in AGES[:-1]:
                    x = r.series(rule, a, "J_eval", mis=True) if cond == "base command" else r.series(rule, a, "J_eval")[sub]
                    y = r.series(rule, a, "anyviol", mis=True) if cond == "base command" else r.series(rule, a, "anyviol")[sub]
                    cs[a] = dict(J_eval=r.ci(x, mis=True), anyviol=r.ci(y, mis=True))
                o["mismatch"][f"{rule}|{cond}"] = cs
                md.append(f"| {rule} | {cond}: J_eval | " + " | ".join(fmt(cs[a]["J_eval"]) for a in AGES[:-1]) + " |")
                md.append(f"| {rule} | {cond}: any-viol % | " + " | ".join(fmt(cs[a]["anyviol"]) for a in AGES[:-1]) + " |")
        loc = {x: r.ci(r.series(x, "inf", "J_eval")[sub], mis=True) for x in LOCAL if x in rules}
        o["mismatch"]["local_rules_J_eval"] = loc
        md.append("\nLocal rules on the same T1-T5 snapshots, J_eval: " + "; ".join(f"{k} {fmt(v)}" for k, v in loc.items()) + ".\n")
        md.append("Best baseline under the base-topology command = lowest J_eval on these same report snapshots (chosen after the fact, which favours the baseline).\n")
        md.append("| age | best baseline under base command | aware (base command) minus it, d J_eval | d any-viol %-points | aware (base command) minus affdz_local, d J_eval | aware: base command minus matched, d J_eval |")
        md.append("|---|---|---|---|---|---|")
        for a in AGES[:-1]:
            best = min(bl, key=lambda b: r.series(b, a, "J_eval", mis=True).mean())
            d = dict(best_baseline=best, J_eval=r.ci(r.series("aware", a, "J_eval", mis=True) - r.series(best, a, "J_eval", mis=True), mis=True),
                     anyviol=r.ci(r.series("aware", a, "anyviol", mis=True) - r.series(best, a, "anyviol", mis=True), mis=True),
                     vs_affdz=r.ci(r.series("aware", a, "J_eval", mis=True) - r.series("affdz_local", a, "J_eval", mis=True), mis=True),
                     aware_base_minus_matched=r.ci(r.series("aware", a, "J_eval", mis=True) - r.series("aware", a, "J_eval")[sub], mis=True))
            o["mismatch"][f"paired|{a}"] = d
            md.append(f"| {a} | {best} | {fmt(d['J_eval'], 3)} | {fmt(d['anyviol'], 2)} | {fmt(d['vs_affdz'], 3)} | {fmt(d['aware_base_minus_matched'], 3)} |")
        md.append("")
        # ---- training record
        md.append("### Training record (cost J in kW-equivalent: training set | selection set, per candidate; last candidate = DE + L-BFGS-B)\n")
        md.append("| rule | n par | training J per candidate | selection J per candidate | chosen |")
        md.append("|---|---|---|---|---|")
        for n, t in r.js["training"].items():
            md.append(f"| {n} | {t['n_params']} | " + ", ".join(f"{1e3 * c['train']:.3f}" for c in t["candidates"]) + " | "
                      + ", ".join(f"{1e3 * c['sel']:.3f}" for c in t["candidates"]) + f" | {t['chosen']} |")
        nc = {k: v for k, v in r.js["diagnostics"]["nonconv"].items() if v}
        o["nonconverged"] = nc
        md.append(f"\nSnapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): {nc if nc else 'none'}.")
        md.append(f"Central commands: largest last QP step {max(r.js['diagnostics']['cmd_last_qp_step_max_mvar'].values()):.1e} MVAr; "
                  f"line searches that stopped at numerical precision: {r.js['diagnostics']['cmd_line_search_stops']}.\n")
        # ---- OFO objective
        if r.js.get("training_ofo"):
            md.append("### Voltage-regulation objective of the existing OFO controller (0.5 * sum_6 (V_i - 1)^2 + 0.5 * 0.2828 * ||q / 10 MVA||^2), x1000\n")
            md.append("| rule (tuned on this objective) | n par | mean objective | % of no control | minus central optimum (paired) |")
            md.append("|---|---|---|---|---|")
            o["ofo"] = {}
            cen = r.series("REF_ofo", "inf", "ofo"); non = r.series("none", "inf", "ofo")
            rows = [("none", "none"), ("default1547", "default1547")] + [(f"OFO:{n}", n) for n in r.js["training_ofo"]] + [("REF_ofo", "central optimum")]
            for k, d in rows:
                x = r.series(k, "inf", "ofo")
                b = x[r.idx].mean(1) / non[r.idx].mean(1) * 100
                c = dict(mean=r.ci(x), pct_of_none=[float(100 * x.mean() / non.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))],
                         minus_central=r.ci(x - cen), n_params=r.js["training_ofo"].get(d, {}).get("n_params", 0),
                         anyviol=r.ci(r.series(k, "inf", "anyviol")), loss_kw=r.ci(r.series(k, "inf", "loss_kw")))
                o["ofo"][d] = c
                md.append(f"| {d} | {c['n_params']} | {fmt(c['mean'], 4)} | {fmt(c['pct_of_none'], 2)} | {fmt(c['minus_central'], 4)} |")
            best = min(r.js["training_ofo"], key=lambda n: r.js["selection_means"][f"OFO:{n}|inf"]["ofo"])
            x = r.series(f"OFO:{best}", "inf", "ofo")
            b = (x - cen)[r.idx].mean(1) / (non - cen)[r.idx].mean(1) * 100
            share = [float(100 * (x - cen).mean() / (non - cen).mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
            b2 = (x - cen)[r.idx].mean(1) / non[r.idx].mean(1) * 100
            pct = [float(100 * (x - cen).mean() / non.mean()), float(np.percentile(b2, 2.5)), float(np.percentile(b2, 97.5))]
            o["ofo"]["best_local"] = best; o["ofo"]["gap_share_of_none_to_central_pct"] = share; o["ofo"]["gap_pct_of_none"] = pct
            md.append(f"\nBest local rule on the selection half: {best}. Its gap to the central optimum is {fmt(pct, 2)} % of the no-control objective, "
                      f"i.e. {fmt(share, 2)} % of the distance between no control and the central optimum.\n")
    # ---- cap sensitivity
    md.append("\n## Sensitivity to the slope cap (age-mixture mean J_eval, report half)\n")
    md.append("| PV | cap | " + " | ".join(["droop_shared", "droop_local", "affine_local", "affdz_local", "hold", "setpoint", "aware"]) + " | aware minus best single baseline | aware minus per-age best baseline | aware minus best single extended | aware minus per-age best extended |")
    md.append("|---|---|" + "---|" * 11)
    for (pv, cap), r in sorted(runs.items()):
        o = out[f"pv{pv}_cap{cap}"]
        cells = [fmt(o["by_age"][x]["J_eval"]["mixture"]) for x in ["droop_shared", "droop_local", "affine_local", "affdz_local", "hold", "setpoint", "aware"]]
        md.append(f"| {pv} | {cap if cap.startswith('abs') else 'x' + cap} ({r.js['config']['cap_mvar_per_pu']:.1f} MVAr/p.u.) | " + " | ".join(cells) + f" | {fmt(o['paired']['mixture_vs_best_single']['J_eval'], 3)} ({o['paired']['mixture_vs_best_single']['best_baseline']}) | {fmt(o['paired']['mixture_vs_switch_envelope']['J_eval'], 3)} | {fmt(o['paired']['mixture_vs_best_single_extended']['J_eval'], 3)} ({o['paired']['mixture_vs_best_single_extended']['best_baseline']}) | {fmt(o['paired']['mixture_vs_switch_envelope_extended']['J_eval'], 3)} |")
    json.dump(out, open(RES / "tables.json", "w"), indent=1)
    text = "\n".join(md) + "\n"
    open(RES / "tables.md", "w").write(text)
    parts = ["## " + x for x in text.split("\n## ")[1:]]
    main = [x for x in parts if "slope cap x2.0" in x.split("\n")[0] or x.startswith("## Sensitivity")]
    open(RES / "tables_main.md", "w").write("\n".join(main))
    print(text)


if __name__ == "__main__":
    main()
