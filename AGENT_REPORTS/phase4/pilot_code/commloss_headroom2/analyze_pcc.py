"""Tables for the substation-exchange follow-up: reads results/main_pv*_B*_pcc.json/.npz, writes
results/tables_pcc.json and results/tables_pcc.md. Report half only (validation weeks 8, 18, 28, 38, 48).
Intervals: 'snap' = percentile bootstrap over snapshots, stratified by topology (2000 resamples); 'week' = percentile
bootstrap over the five report weeks (blocks = weeks, 2000 resamples; with five blocks this is coarse and is given
together with the five per-week values)."""
import glob, json, pathlib

import numpy as np

RES = pathlib.Path(__file__).resolve().parent / "results"
LAM, MU = 1000.0, 0.5
AGES = ["0", "5", "14", "30", "60", "120", "240", "720", "1440", "inf"]
LOCAL = ["none", "default1547", "droop_local", "affine_local", "affdz_local"]
BASE = ["none", "default1547", "droop_local", "affine_local", "affdz_local", "hold", "setpoint"]
ALL = ["REF_central"] + BASE + ["aware", "aware_noage"]
NB = 2000


class Run:
    def __init__(self, f):
        self.j = json.load(open(f)); self.z = np.load(f.replace(".json", ".npz"))
        self.topo = self.z["topo"]; self.n = len(self.topo)
        self.week = (self.z["t_min"] // 1440) // 7; self.weeks = np.unique(self.week)
        rng = np.random.default_rng(20261231)
        idx = np.empty((NB, self.n), int)
        for k in np.unique(self.topo):
            w = np.flatnonzero(self.topo == k); idx[:, w] = w[rng.integers(0, len(w), (NB, len(w)))]
        self.idx = idx
        self.wmult = np.stack([np.bincount(rng.integers(0, len(self.weeks), len(self.weeks)), minlength=len(self.weeks)) for _ in range(NB)])
        self.wmask = np.stack([self.week == w for w in self.weeks]).astype(float)        # (5, n)

    def a(self, rule, age, m):
        key = f"{rule}|{'inf' if rule in LOCAL or rule == 'REF_central' else age}|"
        g = lambda x: self.z[key + x].astype(float)
        if m == "J2":
            return 1e3 * (g("loss") + LAM * g("sumviol2") + MU * g("err") ** 2)
        if m == "loss":
            return 1e3 * g("loss")
        if m == "viol":
            return 100.0 * (g("maxviol") > 1e-4)
        if m == "err2":
            return g("err") ** 2
        if m == "abserr":
            return np.abs(g("err"))
        if m == "err":
            return g("err")
        raise KeyError(m)

    def mix(self, rule, m):
        return np.mean([self.a(rule, a_, m) for a_ in AGES], 0)

    def ci(self, x, f=lambda v: v):
        b = f(x[self.idx].mean(1))
        return [float(f(x.mean())), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]

    def wk(self, x):
        return [float(x[self.week == w].mean()) for w in self.weeks]

    def ciw(self, x, f=lambda v: v):
        s = self.wmask @ x; c = self.wmask.sum(1)
        b = f((self.wmult @ s) / (self.wmult @ c))
        return [float(f(x.mean())), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]

    def drms(self, x2, y2, week=False):
        """difference of RMS errors from two per-snapshot squared-error arrays, with interval"""
        if week:
            c = self.wmult @ self.wmask.sum(1)
            b = np.sqrt((self.wmult @ (self.wmask @ x2)) / c) - np.sqrt((self.wmult @ (self.wmask @ y2)) / c)
        else:
            b = np.sqrt(x2[self.idx].mean(1)) - np.sqrt(y2[self.idx].mean(1))
        return [float(np.sqrt(x2.mean()) - np.sqrt(y2.mean())), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


fmt = lambda v, p=2: f"{v[0]:.{p}f} [{v[1]:.{p}f}, {v[2]:.{p}f}]"


def main():
    T = {}; md = []
    for f in sorted(glob.glob(str(RES / "main_pv*_B*_pcc.json"))):
        r = Run(f); c = r.j["config"]; sel = r.j["selection_means"]; dg = r.j["diagnostics"]; o = {}
        tag = f"pv{c['pv']}_{c['mode']}"
        srch = c["search"]["t3"]
        md.append(f"## Request model {c['mode']}, PV scale {c['pv']}: report set {r.n} snapshots ({r.n // 6} per topology), {len(r.weeks)} weeks "
                  f"({', '.join(str(w) for w in r.weeks)}); search per rule: {srch['R']} L-BFGS-B x {srch['MAXIT']} iterations"
                  + (f" + DE {srch['DE_pop']}x{srch['DE_gens']} with polish" if srch["DE_gens"] else ", no DE")
                  + (f" + {c['search']['t4']['polish_iterations']} more L-BFGS-B iterations from the rule's best candidate" if "t4" in c["search"] else "") + "\n")
        o["config"] = c
        # ---- mixture table
        md.append("### Age mixture (mean over the ten ages), snapshot-level 95 % intervals\n")
        md.append("| rule | n par | J2_eval kW-eq | tracking RMS MVAr | mean abs error MVAr | losses kW | any-viol % |")
        md.append("|---|---|---|---|---|---|---|")
        o["mixture"] = {}
        for n in ALL:
            e = dict(J2_eval=r.ci(r.mix(n, "J2")), rms=r.ci(r.mix(n, "err2"), np.sqrt), abserr=r.ci(r.mix(n, "abserr")),
                     loss_kw=r.ci(r.mix(n, "loss")), anyviol=r.ci(r.mix(n, "viol")),
                     n_params=r.j["training"].get(n, {}).get("n_params", 0))
            o["mixture"][n] = e
            nm = "central optimum (argmin J2, present state and request)" if n == "REF_central" else n
            md.append(f"| {nm} | {e['n_params']} | {fmt(e['J2_eval'])} | {fmt(e['rms'], 3)} | {fmt(e['abserr'], 3)} | {fmt(e['loss_kw'])} | {fmt(e['anyviol'])} |")
        # ---- by age
        o["by_age"] = {n: {m: {a_: r.ci(r.a(n, a_, mm), ff) for a_ in AGES} for m, mm, ff in
                           (("J2_eval", "J2", lambda v: v), ("rms", "err2", np.sqrt), ("loss_kw", "loss", lambda v: v), ("anyviol", "viol", lambda v: v))}
                       for n in ALL}
        for m, ttl, p in (("J2_eval", "J2_eval, kW-equivalent", 2), ("rms", "Tracking RMS error, MVAr", 3)):
            md.append(f"\n### {ttl}, by age of the command (means; intervals in tables_pcc.json)\n")
            md.append("| rule | " + " | ".join(f"age {a_}" for a_ in AGES) + " | mixture |"); md.append("|---|" + "---|" * 11)
            for n in ["hold", "setpoint", "affdz_local", "aware", "aware_noage", "REF_central"]:
                md.append(f"| {'central' if n == 'REF_central' else n} | " + " | ".join(f"{o['by_age'][n][m][a_][0]:.{p}f}" for a_ in AGES)
                          + f" | {o['mixture'][n]['J2_eval' if m == 'J2_eval' else 'rms'][0]:.{p}f} |")
        # ---- paired
        selJ = lambda n, a_: sel[f"{n}|{'inf' if n in LOCAL else a_}"]["J2_eval"]
        best = {a_: min(BASE, key=lambda n: selJ(n, a_)) for a_ in AGES}
        best_single = min(BASE, key=lambda n: np.mean([selJ(n, a_) for a_ in AGES]))
        o["paired"] = {}
        md.append("\n### Paired differences, proposed rule (`aware`) minus ... (negative = `aware` better). Best baseline chosen on the selection half "
                  "among none, default1547, droop_local, affine_local, affdz_local, hold, setpoint. `snap` / `week` = 95 % interval over snapshots / over the five weeks; "
                  "`w<0` = weeks (of 5) in which the difference is negative\n")
        md.append("| age | best baseline | d J2_eval snap | d J2_eval week | w<0 | d RMS MVAr week | minus affdz_local: d J2_eval week | w<0 | d RMS week | minus aware_noage: d J2_eval week | w<0 |")
        md.append("|---|---|---|---|---|---|---|---|---|---|---|")

        def row(label, bname, xa, xb, ea, eb, xz, ez, xn):
            d = xa - xb; dz = xa - xz; dn = xa - xn
            e = dict(best=bname, dJ2_snap=r.ci(d), dJ2_week=r.ciw(d), dJ2_by_week=r.wk(d), dRMS_week=r.drms(ea, eb, True), dRMS_snap=r.drms(ea, eb),
                     affdz_dJ2_snap=r.ci(dz), affdz_dJ2_week=r.ciw(dz), affdz_dJ2_by_week=r.wk(dz), affdz_dRMS_week=r.drms(ea, ez, True),
                     noage_dJ2_snap=r.ci(dn), noage_dJ2_week=r.ciw(dn), noage_dJ2_by_week=r.wk(dn))
            o["paired"][label] = e
            neg = lambda v: sum(x < 0 for x in v)
            md.append(f"| {label} | {bname} | {fmt(e['dJ2_snap'])} | {fmt(e['dJ2_week'])} | {neg(e['dJ2_by_week'])} | {fmt(e['dRMS_week'], 3)} | {fmt(e['affdz_dJ2_week'])} | "
                      f"{neg(e['affdz_dJ2_by_week'])} | {fmt(e['affdz_dRMS_week'], 3)} | {fmt(e['noage_dJ2_week'])} | {neg(e['noage_dJ2_by_week'])} |")

        for a_ in AGES:
            row(a_, best[a_], r.a("aware", a_, "J2"), r.a(best[a_], a_, "J2"), r.a("aware", a_, "err2"), r.a(best[a_], a_, "err2"),
                r.a("affdz_local", a_, "J2"), r.a("affdz_local", a_, "err2"), r.a("aware_noage", a_, "J2"))
        row("mixture, best single rule", best_single, r.mix("aware", "J2"), r.mix(best_single, "J2"), r.mix("aware", "err2"), r.mix(best_single, "err2"),
            r.mix("affdz_local", "J2"), r.mix("affdz_local", "err2"), r.mix("aware_noage", "J2"))
        env = lambda m: np.mean([r.a(best[a_], a_, m) for a_ in AGES], 0)
        row("mixture, per-age best rule (ideal switch)", "per age", r.mix("aware", "J2"), env("J2"), r.mix("aware", "err2"), env("err2"),
            r.mix("affdz_local", "J2"), r.mix("affdz_local", "err2"), r.mix("aware_noage", "J2"))
        pm = o["paired"]
        md.append(f"\nMixture d J2_eval per report week ({', '.join(str(w) for w in r.weeks)}): against {best_single} "
                  + ", ".join(f"{v:.2f}" for v in pm['mixture, best single rule']['dJ2_by_week']) + "; against the ideal switch "
                  + ", ".join(f"{v:.2f}" for v in pm['mixture, per-age best rule (ideal switch)']['dJ2_by_week']) + "; against affdz_local "
                  + ", ".join(f"{v:.2f}" for v in pm['mixture, best single rule']['affdz_dJ2_by_week']) + "; against aware_noage "
                  + ", ".join(f"{v:.2f}" for v in pm['mixture, best single rule']['noage_dJ2_by_week']) + ".")
        cen = r.mix("REF_central", "J2")
        o["gap_to_central_mixture_J2"] = {n: r.ciw(r.mix(n, "J2") - cen) for n in BASE + ["aware", "aware_noage"]}
        md.append("Distance to the central optimum, mixture J2_eval (week intervals): "
                  + "; ".join(f"{n} {fmt(v)}" for n, v in o["gap_to_central_mixture_J2"].items()) + ".")
        # ---- diagnostics
        o["diagnostics"] = {k: v for k, v in dg.items() if k not in ("nonconv", "resid_max")}
        ce = np.abs(r.a("REF_central", "inf", "err")); ce05, ce20, cemax = float((ce > 0.05).mean()), float((ce > 0.2).mean()), float(ce.max())
        o["diagnostics"].update(central_abs_err_gt_0p05_share=ce05, central_abs_err_gt_0p2_share=ce20, central_abs_err_max=cemax)
        nc = {k: v for k, v in dg["nonconv"].items() if v}
        o["nonconverged"] = nc
        md.append(f"\nRequest and reference: request outside the range the six inverters can span at their limits in {100 * dg['unreachable_share']:.2f} % of report "
                  f"snapshots (below the range, i.e. not enough injection: {100 * dg['unreachable_too_low_share']:.2f} %); all six inverters at a limit in the central optimum: "
                  f"{100 * dg['central_all_six_at_limit_share']:.2f} %; central optimum misses the request by more than 0.05 MVAr in {100 * ce05:.1f} % and by more than 0.2 MVAr in "
                  f"{100 * ce20:.1f} % of snapshots (it trades tracking against losses and voltage limits; largest miss {cemax:.2f} MVAr). Request differs between command instant and evaluation instant: "
                  + ", ".join(f"age {k}: {100 * v:.0f} %" for k, v in dg["request_changed_share_by_age"].items()) + ".")
        md.append(f"Central solver: largest last QP step {max(dg['cmd_last_qp_step_max_mvar'].values()):.1e} MVAr; line-search stops {dg['cmd_line_search_stops']}; four starts at the "
                  f"evaluation instant differ by at most {max(dg['multistart_spread_max_kw'].values()):.1e} kW in cost and {max(dg['multistart_dq_max_mvar'].values()):.1e} MVAr in q.")
        md.append("Snapshots where the damped local loop did not reach a fixed point (residual > 1e-6 MVAr after 400 steps): " + (json.dumps(nc) if nc else "none") + ".")
        md.append("\n### Training record (cost = mean J2 with margin, kW-equivalent; candidates in order: L-BFGS-B starts, then DE + polish)\n")
        md.append("| rule | n par | training cost per candidate | selection cost per candidate | chosen |"); md.append("|---|---|---|---|---|")
        for n, v in r.j["training"].items():
            md.append(f"| {n} | {v['n_params']} | " + " ".join(f"{1e3 * cc['train']:.3f}" for cc in v["candidates"]) + " | "
                      + " ".join(f"{1e3 * cc['sel']:.3f}" for cc in v["candidates"]) + f" | {v['chosen']} ({v['candidates'][v['chosen']]['kind']}) |")
        th = np.array(r.j["training"]["aware"]["theta"]); pn = r.j["training"]["aware"]["param_names"]
        o["aware_T_min"] = np.exp(th[:, pn.index("lT")]).tolist(); o["aware_P"] = np.exp(th[:, pn.index("lP")]).tolist()
        md.append("\nTrained `aware`: time constants T_i (min) " + ", ".join(f"{x:.3g}" for x in o["aware_T_min"]) + "; drift scales P_i (p / S) "
                  + ", ".join(f"{x:.3g}" for x in o["aware_P"]) + f". Seconds: {json.dumps({k: round(v) for k, v in r.j['seconds'].items()})}.\n")
        T[tag] = o
    json.dump(T, open(RES / "tables_pcc.json", "w"), indent=1)
    text = "\n".join(md) + "\n"
    open(RES / "tables_pcc.md", "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
