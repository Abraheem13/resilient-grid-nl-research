#!/usr/bin/env python
"""Draw the result figures of the communication-loss study from the file of scripts/commloss_export.py (needs matplotlib).

    python scripts/commloss_figures.py paper_test.json out_dir
A file with another split than `test` gives figures marked as development results.
"""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
# colour, marker and line follow the rule in every figure
STYLE = {"aware_sharp": ("#257de0", "o", "-", "Proposed"), "switch_setpoint": ("#f47230", "s", "-", "Fitted time-out (switch_setpoint)"),
         "hold": ("#00b894", "^", "-", "Hold last command"), "default1547": ("#8a8a8a", "D", "-", "IEEE 1547 default curve"),
         "central_now": (SOFT, None, (0, (5, 3)), "Central optimum for the present state")}
TASKS = {"loss": "Loss task", "pcc0": "Zero-exchange task", "pccreq": "Hourly-request task"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": "#b5b5b5", "axes.linewidth": 0.8, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 8.5, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "pdf.fonttype": 42})


def finish(fig, out, name, d):
    if d["split"] != "test":
        fig.text(0.995, 0.005, "DEVELOPMENT DATA (validation weeks), not a result", ha="right", va="bottom", fontsize=7, color="#c02020")
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}", dpi=300)
    plt.close(fig)


def line(ax, x, y, n, **kw):
    c, mk, ls, lab = STYLE[n]
    ax.plot(x, y, color=c, marker=mk, ls=ls, lw=1.6 if mk else 1.2, ms=5, mec="white", mew=0.7, label=lab, zorder=3 if mk else 2, **kw)


def legend(fig, axes, ncol):
    seen = {}
    for ax in np.ravel(axes):
        for h, l in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(l, h)
    fig.legend(seen.values(), seen.keys(), loc="upper center", ncol=ncol, fontsize=8, handlelength=2.4, columnspacing=1.6)


def log_axis(ax, ticks):
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
    lo, hi = ax.get_ylim()
    ax.set_yscale("log"); ax.set_ylim(lo, hi)
    ax.yaxis.set_major_locator(FixedLocator([t for t in ticks if lo <= t <= hi]))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}")); ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)


def availability(d, out):
    """Mean cost against link availability, one column per mean outage duration."""
    tasks = [t for t in TASKS if t in d["tasks"]]
    fig, axes = plt.subplots(len(tasks), 3, figsize=(7.2, 0.75 + 1.9 * len(tasks)), sharex=True, sharey="row", squeeze=False)
    for r, t in enumerate(tasks):
        m = d["tasks"][t]["main"]; S = m["settings"]
        top, low = [], []
        for c, D in enumerate((60.0, 240.0, 1440.0)):
            ax = axes[r, c]
            ix = sorted((i for i, (a, dd) in enumerate(S) if (a == 1.0 or dd == D) and a > 0), key=lambda i: -S[i][0])
            for n in ("default1547", "hold", "switch_setpoint", "aware_sharp"):
                if n in d["tasks"][t]["methods"]:
                    y = [m["by_setting"][i][n]["j_eval"] for i in ix]
                    line(ax, [100 * S[i][0] for i in ix], y, n); top.append(max(y)); low.append(min(y))
            if m.get("central_optimum_by_setting"):
                y = [m["central_optimum_by_setting"][i] for i in ix]; line(ax, [100 * S[i][0] for i in ix], y, "central_now"); low.append(min(y))
            if r == 0:
                ax.set_title(f"Mean outage {D / 60:g} h", color=INK)
            if r == len(tasks) - 1:
                ax.set_xlabel("Link availability (%)")
        axes[r, 0].set_ylim(0.9 * min(low), 1.12 * max(top))
        axes[r, 0].set_ylabel(f"{TASKS[t]}\nmean cost (kW)")
        for ax in axes[r]:
            log_axis(ax, (15, 20, 25, 30, 40, 50, 70, 100, 150, 200, 300, 400, 600))
    axes[0, 0].set_xlim(104, 16); axes[0, 0].set_xticks([100, 90, 70, 50, 20])
    legend(fig, axes, 3)
    fig.tight_layout(rect=(0, 0.015, 1, 1 - 0.5 / fig.get_figheight())); finish(fig, out, "fig_availability", d)


def rival(d, out):
    """Difference to the fitted time-out in percent, both 95 % intervals, smallest effect of interest."""
    E = (("j_eval", "Cost"), ("loss_kw", "Losses"), ("any_viol", "Minutes with a violation"), ("q_abs_err", "Tracking error"))
    tasks = [t for t in TASKS if t in d["tasks"] and "switch_setpoint" in d["tasks"][t]["methods"]]
    fig, axes = plt.subplots(1, len(tasks), figsize=(7.2, 2.6), sharey=True, squeeze=False)
    for ax, t in zip(axes[0], tasks):
        a = d["tasks"][t]["main"]["analysis"]
        xs = [0.0]
        for i, (e, _) in enumerate(E):
            r = a["comparisons"].get(f"switch_setpoint/{e}")
            if r is None:
                ax.text(0, i, "not applicable", ha="center", va="center", fontsize=7, color=SOFT); continue
            k = 100.0 / r["other_mean"]
            ax.plot([k * r["t_lo"], k * r["t_hi"]], [i, i], color=STYLE["aware_sharp"][0], lw=1.0, zorder=2)
            ax.plot([k * r["lo"], k * r["hi"]], [i, i], color=STYLE["aware_sharp"][0], lw=3.2, solid_capstyle="butt", zorder=3)
            ax.plot(k * r["diff"], i, "o", color=STYLE["aware_sharp"][0], ms=6, mec="white", mew=0.9, zorder=4)
            xs += [k * r["t_lo"], k * r["t_hi"], k * r["lo"], k * r["hi"]]
            if a["delta"].get(e) is not None:
                w = k * a["delta"][e]; xs += [-w, w]
                ax.add_patch(plt.Rectangle((-w, i - 0.32), 2 * w, 0.64, color="#eeeeee", lw=0, zorder=1))
            ax.text(k * r["diff"], i - 0.22, f"{k * r['diff']:+.1f} %", ha="center", va="bottom", fontsize=7.5, color=INK, zorder=5)
        ax.axvline(0, color=SOFT, lw=1.0, zorder=1.5)
        pad = 0.08 * (max(xs) - min(xs)); ax.set_xlim(min(xs) - pad, max(xs) + pad)
        ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0)
        ax.set_title(TASKS[t])
    axes[0, 0].set_yticks(range(len(E)), [x for _, x in E]); axes[0, 0].set_ylim(len(E) - 0.5, -0.6)
    fig.supxlabel("Difference to the fitted time-out (%), negative = proposed rule lower; grey: smallest effect of interest", fontsize=8, x=0.55, y=0.055)
    fig.tight_layout(rect=(0, 0.06, 1, 1)); finish(fig, out, "fig_rival", d)


def command_age(d, out):
    """Cost of the settled state against the age of the command (PV scales averaged)."""
    tasks = [t for t in TASKS if "static" in d["tasks"].get(t, {})]
    if not tasks:
        print("no static file: fig_age skipped"); return
    fig, axes = plt.subplots(1, len(tasks), figsize=(7.2, 2.7), squeeze=False)
    for ax, t in zip(axes[0], tasks):
        s = list(d["tasks"][t]["static"].values()); ages = s[0]["ages"]
        x = [i for i, a in enumerate(ages) if a]                                      # age 0 and "never" have no place on a log axis
        vals = []
        for n in ("default1547", "hold", "switch_setpoint", "aware_sharp", "central_now"):
            if all(n in p["j_eval_kw"] for p in s):
                y = np.mean([p["j_eval_kw"][n] for p in s], 0)[x]; vals += y.tolist(); line(ax, [ages[i] for i in x], y, n)
        ax.set_xscale("log"); ax.set_xticks([5, 15, 60, 240, 1440], ["5", "15", "60", "240", "1440"]); ax.minorticks_off()
        ax.set_ylim(0.88 * min(vals), 1.15 * max(vals)); log_axis(ax, (10, 15, 20, 30, 50, 70, 100, 150, 200, 300, 500, 800))
        ax.set_title(TASKS[t]); ax.set_xlabel("Age of the last command (min)")
    axes[0, 0].set_ylabel("Mean cost (kW)")
    legend(fig, axes, 3); fig.tight_layout(rect=(0, 0.02, 1, 0.84)); finish(fig, out, "fig_age", d)


def trust(d, out):
    """Fitted weight of the last command against its age, without drift, one line per inverter."""
    tasks = [t for t in TASKS if d["tasks"].get(t, {}).get("fitted")]
    fig, axes = plt.subplots(1, len(tasks), figsize=(7.2, 2.4), sharey=True, squeeze=False)
    age = np.logspace(0, np.log10(2880), 300)
    for ax, t in zip(axes[0], tasks):
        for pv, c, ls in (("1", "#257de0", "-"), ("1.5", "#f47230", (0, (4, 2)))):
            p = d["tasks"][t]["fitted"][pv]["aware_sharp"]["physical"]
            for i, (T, n) in enumerate(zip(p["T_min"], p["sharpness"])):
                ax.plot(age, np.exp(-(age / T) ** n), color=c, ls=ls, lw=1.3, label=f"PV scale {float(pv):.1f}, one line per inverter" if i == 0 else None)
        ax.set_xscale("log"); ax.set_xticks([1, 15, 60, 240, 1440], ["1", "15", "60", "240", "1440"]); ax.minorticks_off()
        ax.set_ylim(-0.02, 1.02); ax.grid(axis="y", color=GRID, lw=0.7); ax.set_title(TASKS[t]); ax.set_xlabel("Age of the last command (min)")
    axes[0, 0].set_ylabel("Weight of the command")
    legend(fig, axes, 2); fig.tight_layout(rect=(0, 0.02, 1, 0.9)); finish(fig, out, "fig_trust", d)


def tables(d, out):
    """Markdown tables: means of every rule on the primary set, and the pre-listed comparisons."""
    L = [] if d["split"] == "test" else ["**DEVELOPMENT DATA (validation weeks), not a result**", ""]
    for t in (t for t in TASKS if t in d["tasks"]):
        x = d["tasks"][t]; m = x["main"]; a = m["analysis"]; E = a["endpoints"]
        H = {"j_eval": "Cost (kW)", "loss_kw": "Losses (kW)", "any_viol": "Minutes with violation (%)", "q_abs_err": "Tracking error (MVAr)"}
        L += [f"### {TASKS[t]}: {len(m['weeks'])} weeks, {len(m['seeds'])} seeds, {a['n_cells']} cells; lock {', '.join(m['locks'])}", "",
              "| Rule | " + " | ".join(H[e] for e in E) + " |", "|:--|" + "--:|" * len(E)]
        L += [f"| {n} | " + " | ".join(f"{v[e]:.{3 if e != 'j_eval' and e != 'loss_kw' else 2}f}" for e in E) + " |" for n, v in m["primary_mean"].items()]
        L += ["", "| Proposed minus | Quantity | Difference | % | Bootstrap 95 % | t 95 % | Holm p | Weeks lower | Verdict | Not worse |", "|:--|:--|--:|--:|:-:|:-:|--:|:-:|:--|:--|"]
        for k, r in [*a["comparisons"].items(), *((f"{n}/j_eval", r) for n, r in a["ablation_comparisons"].items())]:
            n, e = k.split("/")
            L.append(f"| {n} | {H[e]} | {r['diff']:.4g} | {r['percent'] if r['percent'] is not None else float('nan'):+.1f} | [{r['lo']:.4g}, {r['hi']:.4g}] | [{r['t_lo']:.4g}, {r['t_hi']:.4g}] "
                     f"| {r['p_holm']:.4f} | {r['weeks_better']}/{len(m['weeks'])} | {r['verdict']} | {r['not_worse']} |")
        L += ["", "Dominance (losses, violations, tracking): " + "; ".join(f"{n}: {v}" for n, v in a["dominance"].items()), ""]
    (out / "tables.md").write_text("\n".join(L), encoding="utf-8")


def main() -> None:
    d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for f in (availability, rival, command_age, trust, tables):
        f(d, out)
    print("written:", ", ".join(sorted(p.name for p in out.iterdir())))


if __name__ == "__main__":
    main()
