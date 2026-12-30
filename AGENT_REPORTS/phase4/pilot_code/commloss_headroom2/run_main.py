"""Headroom pilot 2. Usage: run_main.py PV_SCALE CAP PHASE     PHASE in {train, ablate, ofo, eval}

  CAP: multiple of the default-curve slope (0.44 S / 0.06 MVAr per p.u.), e.g. 2.0, or absX = X MVAr per p.u. (abs19.1).

  train   scenario sets (cached outside the repo) + training of the six core tuned rules on J  -> results/ck_*_train.pkl
  ablate  the three ablations of the proposed rule, warm-started from the 'train' checkpoint    -> results/ck_*_ablate.pkl
  ofo     local rules tuned on the OFO voltage-regulation objective (second table)              -> results/ck_*_ofo.pkl
  eval    every rule in the checkpoints on the selection and report halves, references          -> results/main_*.json/.npz

Environment overrides: HR2_NPROC (6), HR2_R (4), HR2_MAXIT (100), HR2_POP (30), HR2_GENS (25), HR2_N ("240,200,300").
Development data only: training weeks and validation weeks. Test weeks are never sampled (hr2.sample_minutes asserts it).
"""
import json, os, pathlib, pickle, sys, time

import numpy as np

import hr2, common, pipeline

HERE = pathlib.Path(__file__).resolve().parent
MET = ("loss", "maxviol", "sumviol", "sumviol2", "qabs", "resid", "ofo")
CORE = ["droop_shared", "droop_local", "affine_local", "affdz_local", "setpoint", "aware"]
ABL = ["aware_noage", "aware_nodrift", "aware_noanchor"]
OFO_RULES = ["droop_shared", "droop_local", "affine_local", "affdz_local"]
E = lambda k, d: int(os.environ.get(k, d))


def main():
    pv, capstr, phase = float(sys.argv[1]), sys.argv[2], sys.argv[3]
    # CAP_MULT: multiple of the default-curve slope 0.44 S / 0.06, or "absX" = X MVAr per p.u. for every rule
    capm = float(capstr[3:]) / (hr2.DEF_SLOPE * 0.715 * pv) if capstr.startswith("abs") else float(capstr)
    N_TR, N_SEL, N_REP = [int(x) for x in os.environ.get("HR2_N", "240,200,300").split(",")]
    R, MAXIT, POP, GENS = E("HR2_R", 4), E("HR2_MAXIT", 100), E("HR2_POP", 30), E("HR2_GENS", 25)
    tag = f"pv{pv}_cap{capstr if capstr.startswith('abs') else capm}"
    (HERE / "results").mkdir(exist_ok=True)
    ck = lambda ph: HERE / "results" / f"ck_{tag}_{ph}.pkl"
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)
    pls, shapes, labels = common.setup()
    pool = pipeline.make_pool(pls, shapes, E("HR2_NPROC", 6))
    log(f"{phase}: PV {pv} cap x{capm} N_TR {N_TR} N_SEL {N_SEL} N_REP {N_REP} R {R} MAXIT {MAXIT} DE {POP}x{GENS}")
    kw = dict(cache_dir=common.CACHE, log=log)
    tr = pipeline.build_set(pool, 6, pv, "train", N_TR, mixed=True, **kw)
    sel = pipeline.build_set(pool, 6, pv, "sel", N_SEL, **kw)
    rep = pipeline.build_set(pool, 6, pv, "rep", N_REP, with_refs=True, mismatch=True, **kw)
    n_de = N_TR // 6                                        # fixed subset of the training set for the DE stage
    search = dict(R=R, MAXIT=MAXIT, DE_pop=POP, DE_gens=GENS, DE_subset_per_topology=n_de)
    paths = {}

    def dump(key, obj):
        paths[key] = str(common.CACHE / f"tmp_{tag}_{phase}_{key}.pkl")
        pickle.dump(obj, open(paths[key], "wb"))

    if phase in ("train", "ablate", "ofo"):
        dump("tr", hr2.stack([hr2.view_mixed(d) for d in tr]))
        dump("de", hr2.stack([{k: (v[:, :n_de] if k == "S0" else v[:n_de] if isinstance(v, np.ndarray) else v) for k, v in hr2.view_mixed(d).items()} for d in tr]))
        if phase == "ofo":                                  # local rules ignore the command: one age is enough
            dump("sel", [hr2.stack([hr2.view(d, np.inf) for d in sel])])
        else:
            dump("sel", [hr2.stack([hr2.view(d, a_) for d in sel]) for a_ in hr2.AGES])
        best0 = None
        if phase == "ablate":
            prev = pickle.load(open(ck("train"), "rb"))["res"]
            best0 = {n: (prev[n]["theta"], prev[n]["train"]) for n in prev}
        names = dict(train=CORE, ablate=ABL, ofo=OFO_RULES)[phase]
        res = pipeline.train_all(pool, paths["tr"], paths["de"], paths["sel"], capm, "ofo" if phase == "ofo" else "J", names,
                                 R=R, maxit=MAXIT, pop=POP, gens=GENS, best0=best0, log=log)
        pickle.dump(dict(res=res, search=search, seconds=time.time() - t0), open(ck(phase), "wb"))
    elif phase == "eval":
        cks = {ph: pickle.load(open(ck(ph), "rb")) for ph in ("train", "ablate", "ofo") if ck(ph).exists()}
        res = dict(cks["train"]["res"]); res.update(cks.get("ablate", {}).get("res", {}))
        res_ofo = cks.get("ofo", {}).get("res", {})
        names = list(res)
        rules = hr2.make_rules(capm)
        X = {n: res[n]["x"] for n in names}
        for n in ("none", "default1547", "hold"):
            X[n] = np.zeros(0)
        allr = ["none", "default1547", "hold"] + names
        B = {}
        for a_ in hr2.AGES:
            B[("rep", str(a_))] = hr2.stack([hr2.view(d, a_) for d in rep])
            B[("sel", str(a_))] = hr2.stack([hr2.view(d, a_) for d in sel])
            if np.isfinite(a_):                             # command computed on the base topology, network on T1..T5
                B[("mis", str(a_))] = hr2.stack([hr2.view(d, a_, base_cmd=True) for d in rep[1:]])
        dump("ev", B)
        jobs = []
        for n in allr:
            for a_ in ([np.inf] if n in hr2.LOCAL_ONLY else hr2.AGES):
                jobs += [(n, X[n], ("rep", str(a_))), (n, X[n], ("sel", str(a_)))]
                if n not in hr2.LOCAL_ONLY and np.isfinite(a_):
                    jobs.append((n, X[n], ("mis", str(a_))))
        out = pipeline.eval_many(pool, capm, paths["ev"], jobs)
        arrays = {}; selmean = {}; diag = dict(nonconv={}, resid_max={})

        def put(key, e):
            for m in MET:
                arrays[f"{key}|{m}"] = e[m].astype(np.float32 if m != "loss" else np.float64)

        for (n, _, (s_, a_)), e in zip(jobs, out):
            if s_ == "sel":
                selmean[f"{n}|{a_}"] = dict(J_eval=float((e["loss"] + hr2.LAM * e["sumviol2"]).mean()), Jm=float(e["Jm"].mean()),
                                            loss=float(e["loss"].mean()), anyviol=float((e["maxviol"] > 1e-4).mean()),
                                            nonconv=int((e["resid"] > 1e-6).sum()))
            else:
                key = ("MIS:" if s_ == "mis" else "") + f"{n}|{a_}"
                put(key, e)
                diag["nonconv"][key] = int((e["resid"] > 1e-6).sum()); diag["resid_max"][key] = float(e["resid"].max())
        log("rules evaluated")
        if res_ofo:
            jobs = [(n, res_ofo[n]["x"], (s_, "inf")) for n in res_ofo for s_ in ("rep", "sel")]
            for (n, _, (s_, a_)), e in zip(jobs, pipeline.eval_many(pool, capm, paths["ev"], jobs)):
                if s_ == "rep":
                    put(f"OFO:{n}|inf", e); diag["nonconv"][f"OFO:{n}|inf"] = int((e["resid"] > 1e-6).sum())
                else:
                    selmean[f"OFO:{n}|inf"] = dict(ofo=float(e["ofo"].mean()))
        for key, qk in (("REF_pen0", "q_pen0"), ("REF_ofo", "q_ofo")):
            e = [hr2.eval_q(pls[d["k"]], d, d[qk]) for d in rep]
            put(f"{key}|inf", {m: np.concatenate([x[m] for x in e]) for m in MET})
        log("hard-constrained reference (SLSQP, multi-start)")
        hard = pipeline.hard_refs(pool, rep)
        e = [hr2.eval_q(pls[d["k"]], d, np.array([h["q"] for h in hs])) for d, hs in zip(rep, hard)]
        put("REF_hard|inf", {m: np.concatenate([x[m] for x in e]) for m in MET})
        flat = [h for hs in hard for h in hs]
        arrays["hard_tstar"] = np.array([h["tstar"] for h in flat]); arrays["hard_spread"] = np.array([h["spread"] for h in flat])
        arrays["topo"] = np.concatenate([np.full(d["qmax"].shape[0], d["k"]) for d in rep])
        arrays["t_min"] = np.concatenate([d["t"] for d in rep]); arrays["pv_mean_pn"] = np.concatenate([d["g"].mean(1) / d["Sr"] for d in rep])
        diag["hard"] = dict(n=len(flat), infeasible=int(sum(h["infeasible"] for h in flat)), fallback=int(sum(h["fallback"] for h in flat)),
                            failed_starts=int(sum(h["n_fail"] for h in flat)), ok_starts=int(sum(h["n_ok"] for h in flat)),
                            spread_max_kw=float(1e3 * max(h["spread"] for h in flat)),
                            spread_gt_1w=int(sum(h["spread"] > 1e-6 for h in flat)), maxviol_max=float(max(h["maxviol"] for h in flat)),
                            tstar_max=float(max(h["tstar"] for h in flat)))
        sets = (("train", tr), ("sel", sel), ("rep", rep))
        diag["cmd_last_qp_step_max_mvar"] = {s: float(max(d["cmd_pg"] for d in ds)) for s, ds in sets}
        diag["cmd_line_search_stops"] = {s: int(sum(d["cmd_stalled"] for d in ds)) for s, ds in sets}
        diag["pen0_last_qp_step_max_mvar"] = float(max(d["pen0_pg"] for d in rep))
        diag["ofo_last_qp_step_max_mvar"] = float(max(d["ofo_pg"] for d in rep))
        np.savez_compressed(HERE / "results" / f"main_{tag}.npz", **arrays)
        tj = lambda r: {n: dict(n_params=r[n]["n_params"], chosen=r[n]["chosen"], theta=r[n]["theta"].tolist(), param_names=hr2.PNAMES,
                                candidates=r[n]["candidates"]) for n in r}
        out = dict(config=dict(pv=pv, cap_mult=capm, cap_qS_per_pu=rules["aware"].cap, cap_mvar_per_pu=rules["aware"].cap * 0.715 * pv, N_TR=N_TR, N_SEL=N_SEL, N_REP=N_REP,
                               search={ph: c["search"] for ph, c in cks.items()}, root_seed=hr2.ROOT, ages=[str(a_) for a_ in hr2.AGES],
                               topologies=labels, weeks={s: hr2.split_weeks(s).tolist() for s in ("train", "sel", "rep")}, LAM=hr2.LAM,
                               MARGIN=hr2.MARGIN, GAMMA=hr2.GAMMA, rules=allr),
                   training=tj(res), training_ofo=tj(res_ofo), selection_means=selmean, diagnostics=diag,
                   seconds=dict({ph: c["seconds"] for ph, c in cks.items()}, eval=time.time() - t0))
        json.dump(out, open(HERE / "results" / f"main_{tag}.json", "w"), indent=1)
    else:
        raise SystemExit("unknown phase")
    pool.close(); pool.join()
    for p_ in paths.values():
        os.remove(p_)
    log("done")


if __name__ == "__main__":
    main()
