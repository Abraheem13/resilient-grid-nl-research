"""Substation reactive-power exchange follow-up. Usage: run_pcc.py PV_SCALE MODE PHASE
  MODE  B1 (request 0 at all times) or B2 (request piecewise constant over 60-min blocks, uniform in +-0.5 MVAr)
  PHASE sets  scenario sets with J2 commands (cached outside the repo)
        t1    L-BFGS-B runs of affine_local, setpoint, droop_local                         -> results/ck_*_t1_pcc.pkl
        t2    L-BFGS-B runs of affdz_local (nested warm start) + DE runs of the four rules -> results/ck_*_t2_pcc.pkl
        t3    L-BFGS-B and DE runs of aware and aware_noage (nested warm start)            -> results/ck_*_t3_pcc.pkl
        t4    every rule: HR2_POLISH (300) more L-BFGS-B iterations from its best candidate -> results/ck_*_t4_pcc.pkl
        eval  selection among the candidates, evaluation on the report half, references    -> results/main_*_pcc.json/.npz
Slope cap 19.1 MVAr per p.u. for every rule. Environment: HR2_NPROC (3), HR2_R (4), HR2_MAXIT (100), HR2_POP (30),
HR2_GENS (25; 0 = no DE), HR2_N ("240,200,300"). Training weeks and validation weeks only; test weeks never sampled.
"""
import json, os, pathlib, pickle, sys, time

import numpy as np

import hr2, common, pipeline, pcc

HERE = pathlib.Path(__file__).resolve().parent
MET = ("loss", "maxviol", "sumviol2", "err", "qabs", "resid")
PH = dict(t1=(["affine_local", "setpoint", "droop_local"], []),
          t2=(["affdz_local"], ["affine_local", "setpoint", "droop_local", "affdz_local"]),
          t3=(["aware", "aware_noage"], ["aware", "aware_noage"]))
E = lambda k, d: int(os.environ.get(k, d))


def main():
    pv, mode, phase = float(sys.argv[1]), sys.argv[2], sys.argv[3]
    assert mode in ("B1", "B2")
    capm = pcc.CAP_MVAR / (hr2.DEF_SLOPE * 0.715 * pv)
    N_TR, N_SEL, N_REP = [int(x) for x in os.environ.get("HR2_N", "240,200,300").split(",")]
    R, MAXIT, POP, GENS = E("HR2_R", 4), E("HR2_MAXIT", 100), E("HR2_POP", 30), E("HR2_GENS", 25)
    tag = f"pv{pv}_{mode}"
    (HERE / "results").mkdir(exist_ok=True)
    ck = lambda ph: HERE / "results" / f"ck_{tag}_{ph}_pcc.pkl"
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)
    pls, shapes, labels = common.setup()
    pool = pcc.make_pool(pls, shapes, E("HR2_NPROC", 3))
    log(f"{phase}: {mode} PV {pv} cap {pcc.CAP_MVAR} MVAr/p.u. (x{capm:.3f}) N {N_TR},{N_SEL},{N_REP} R {R} MAXIT {MAXIT} DE {POP}x{GENS}")
    kw = dict(cache_dir=common.CACHE, log=log)
    tr = pcc.build_set2(pool, pv, "train", N_TR, mode, mixed=True, **kw)
    sel = pcc.build_set2(pool, pv, "sel", N_SEL, mode, **kw)
    rep = pcc.build_set2(pool, pv, "rep", N_REP, mode, **kw)
    n_de = N_TR // 6
    rules = hr2.make_rules(capm)
    paths = {}

    def dump(key, obj):
        paths[key] = str(common.CACHE / f"tmp2_{tag}_{phase}_{key}.pkl")
        pickle.dump(obj, open(paths[key], "wb"))

    def prior(phases):
        c = {}
        for ph in phases:
            for n, v in pickle.load(open(ck(ph), "rb"))["cands"].items():
                c.setdefault(n, []).extend(v)
        return c

    if phase in PH:
        dump("tr", pcc.stack2([pcc.view_mixed2(d) for d in tr]))
        dump("de", pcc.stack2([{k: (v[:, :n_de] if k == "S0" else v[:n_de] if isinstance(v, np.ndarray) else v) for k, v in pcc.view_mixed2(d).items()} for d in tr]))
        prev = prior([p for p in ("t1", "t2") if p < phase])
        best = {n: min(((rules[n].theta(c["x"]), c["train"]) for c in v), key=lambda z: z[1]) for n, v in prev.items()}
        lb_names, de_names = PH[phase]
        tasks = [(n, capm, x0, MAXIT, paths["tr"]) for n in lb_names
                 for x0 in pipeline.starts(rules[n], R, pipeline.warm_theta(n, best), hr2.TRAINED.index(n))]
        ar = pool.map_async(pcc._lb_task, tasks, chunksize=1)
        de_async = {n: pool.apply_async(pcc._de_task, ((n, capm, POP, GENS, 1000 + hr2.TRAINED.index(n), MAXIT, paths["de"], paths["tr"]),))
                    for n in de_names} if GENS > 0 else {}
        cands = {}
        for (n, *_), (x, f, nfev, dt) in zip(tasks, ar.get()):
            cands.setdefault(n, []).append(dict(kind="lbfgs", x=x, train=f, nfev=nfev, sec=dt))
        log("  L-BFGS-B done: " + "; ".join(f"{n} " + " ".join(f"{c['train'] * 1e3:.3f}" for c in v) for n, v in cands.items()))
        for n, r in de_async.items():
            x, f, nfev, dt, fde, nde = r.get()
            cands.setdefault(n, []).append(dict(kind="de+lbfgs", x=x, train=f, nfev=nfev, sec=dt, de_subset_cost=fde, de_nfev=nde))
            log(f"  DE {n}: subset cost {fde * 1e3:.3f} ({nde} evaluations), after polish {f * 1e3:.3f}")
        pickle.dump(dict(cands=cands, search=dict(R=R, MAXIT=MAXIT, DE_pop=POP, DE_gens=GENS, DE_subset_per_topology=n_de),
                         seconds=time.time() - t0), open(ck(phase), "wb"))
    elif phase == "t4":
        dump("tr", pcc.stack2([pcc.view_mixed2(d) for d in tr]))
        prev = prior(list(PH)); npol = E("HR2_POLISH", 300)
        tasks = [(n, capm, min(prev[n], key=lambda c: c["train"])["x"], npol, paths["tr"]) for n in pcc.TRAINED2]
        cands = {}
        for (n, *_), (x, f, nfev, dt) in zip(tasks, pool.map(pcc._lb_task, tasks, chunksize=1)):
            cands[n] = [dict(kind="polish", x=x, train=f, nfev=nfev, sec=dt)]
            log(f"  polish {n}: {min(c['train'] for c in prev[n]) * 1e3:.3f} -> {f * 1e3:.3f} ({nfev} evaluations)")
        pickle.dump(dict(cands=cands, search=dict(polish_iterations=npol), seconds=time.time() - t0), open(ck(phase), "wb"))
    elif phase == "eval":
        phs = list(PH) + (["t4"] if ck("t4").exists() else [])
        cks = {ph: pickle.load(open(ck(ph), "rb")) for ph in phs}
        cands = prior(phs)
        dump("sel", [pcc.stack2([pcc.view2(d, a_) for d in sel]) for a_ in hr2.AGES])
        tasks = [(n, capm, c["x"], paths["sel"]) for n in pcc.TRAINED2 for c in cands[n]]
        out = pool.map(pcc._sel_task, tasks, chunksize=1)
        res = {}; i = 0
        for n in pcc.TRAINED2:
            for c in cands[n]:
                c["sel"] = float(out[i]); i += 1
            j = int(np.argmin([c["sel"] for c in cands[n]])); c = cands[n][j]
            res[n] = dict(x=c["x"], theta=rules[n].theta(c["x"]), chosen=j, n_params=rules[n].n_params(),
                          candidates=[{k: v for k, v in cc.items() if k != "x"} for cc in cands[n]])
            log(f"  {n:13s} n_par {rules[n].n_params():2d} train " + " ".join(f"{cc['train'] * 1e3:.3f}" for cc in cands[n])
                + " | sel " + " ".join(f"{cc['sel'] * 1e3:.3f}" for cc in cands[n]) + f" | chosen {j}")
        X = {n: res[n]["x"] for n in res}
        for n in pcc.FIXED2:
            X[n] = np.zeros(0)
        allr = pcc.FIXED2 + pcc.TRAINED2
        B = {}
        for a_ in hr2.AGES:
            B[("rep", str(a_))] = pcc.stack2([pcc.view2(d, a_) for d in rep])
            B[("sel", str(a_))] = pcc.stack2([pcc.view2(d, a_) for d in sel])
        dump("ev", B)
        jobs = [(n, X[n], (s_, str(a_))) for n in allr for a_ in ([np.inf] if n in pcc.LOCAL2 else hr2.AGES) for s_ in ("rep", "sel")]
        out = pool.map(pcc._eval_task, [(n, capm, x, paths["ev"], key) for n, x, key in jobs], chunksize=1)
        arrays = {}; selmean = {}; diag = dict(nonconv={}, resid_max={})
        J2e = lambda e: e["loss"] + hr2.LAM * e["sumviol2"] + pcc.MU * e["err"] ** 2
        sm = lambda e: dict(J2_eval=float(J2e(e).mean()), J2m=float(e["J2m"].mean()), rms=float(np.sqrt((e["err"] ** 2).mean())),
                            loss=float(e["loss"].mean()), anyviol=float((e["maxviol"] > 1e-4).mean()))

        def put(key, e):
            for m in MET:
                arrays[f"{key}|{m}"] = e[m].astype(np.float64 if m in ("loss", "err") else np.float32)

        for (n, _, (s_, a_)), e in zip(jobs, out):
            if s_ == "sel":
                selmean[f"{n}|{a_}"] = sm(e)
            else:
                put(f"{n}|{a_}", e)
                diag["nonconv"][f"{n}|{a_}"] = int((e["resid"] > 1e-6).sum()); diag["resid_max"][f"{n}|{a_}"] = float(e["resid"].max())
        log("rules evaluated")
        for s_, ds in (("rep", rep), ("sel", sel)):
            e = [pcc.eval_q2(pls[d["k"]], d, d["q0"][-1]) for d in ds]
            e = {m: np.concatenate([x[m] for x in e]) for m in MET + ("J2m",)}
            if s_ == "rep":
                put("REF_central|inf", e)
            else:
                selmean["REF_central|inf"] = sm(e)
        cat = lambda key, ds=rep: np.concatenate([d[key] for d in ds])
        arrays["topo"] = np.concatenate([np.full(d["qmax"].shape[0], d["k"]) for d in rep]); arrays["t_min"] = cat("t")
        arrays["r"] = cat("r"); arrays["qs_lo"] = cat("qs_lo"); arrays["qs_hi"] = cat("qs_hi")
        qc = np.concatenate([d["q0"][-1] for d in rep]); qm = cat("qmax")
        arrays["central_n_at_limit"] = (np.abs(qc) >= qm - 1e-7).sum(1)
        arrays["r_cmd"] = np.concatenate([d["r_cmd"] for d in rep], 1)
        unre = (arrays["r"] < arrays["qs_lo"] - 1e-6) | (arrays["r"] > arrays["qs_hi"] + 1e-6)
        sets = (("train", tr), ("sel", sel), ("rep", rep))
        diag.update(unreachable_share=float(unre.mean()), unreachable_too_low_share=float((arrays["r"] < arrays["qs_lo"] - 1e-6).mean()),
                    central_all_six_at_limit_share=float((arrays["central_n_at_limit"] == 6).mean()),
                    central_abs_err_gt_1e3_share=float((np.abs(arrays["REF_central|inf|err"]) > 1e-3).mean()),
                    request_changed_share_by_age={str(a_): float((arrays["r_cmd"][hr2.AGE_TO_J[int(a_)]] != arrays["r"]).mean()) for a_ in hr2.AGES[:-1]},
                    cmd_last_qp_step_max_mvar={s: float(max(d["cmd_pg"] for d in ds)) for s, ds in sets},
                    cmd_line_search_stops={s: int(sum(d["cmd_stalled"] for d in ds)) for s, ds in sets},
                    multistart_spread_max_kw={s: float(1e3 * max(d["ms_spread"].max() for d in ds)) for s, ds in sets[1:]},
                    multistart_dq_max_mvar={s: float(max(d["ms_dq"].max() for d in ds)) for s, ds in sets[1:]})
        np.savez_compressed(HERE / "results" / f"main_{tag}_pcc.npz", **arrays)
        out = dict(config=dict(pv=pv, mode=mode, MU=pcc.MU, r_half_width=pcc.R_HALF, block_min=pcc.BLOCK, cap_mvar_per_pu=pcc.CAP_MVAR, cap_mult=capm,
                               N_TR=N_TR, N_SEL=N_SEL, N_REP=N_REP, search={ph: c["search"] for ph, c in cks.items()}, root_seed=hr2.ROOT,
                               ages=[str(a_) for a_ in hr2.AGES], topologies=labels, LAM=hr2.LAM, MARGIN=hr2.MARGIN, GAMMA=hr2.GAMMA, rules=allr,
                               weeks={s: hr2.split_weeks(s).tolist() for s in ("train", "sel", "rep")}),
                   training={n: dict(n_params=res[n]["n_params"], chosen=res[n]["chosen"], theta=res[n]["theta"].tolist(), param_names=hr2.PNAMES,
                                     candidates=res[n]["candidates"]) for n in res},
                   selection_means=selmean, diagnostics=diag, seconds=dict({ph: c["seconds"] for ph, c in cks.items()}, eval=time.time() - t0))
        json.dump(out, open(HERE / "results" / f"main_{tag}_pcc.json", "w"), indent=1)
    elif phase != "sets":
        raise SystemExit("unknown phase")
    pool.close(); pool.join()
    for p_ in paths.values():
        os.remove(p_)
    log("done")


if __name__ == "__main__":
    main()
