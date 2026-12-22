# G1 gate analysis: scale/direction split, set-based distances, hull fit (vertex pairs), pruning,
# comparison with the pooled IV error from ivsim.json. Units: everything relative to ||X0||_2 (AC nominal).
import numpy as np, pickle, json, collections
import sys, glob
from gslib import n2, dir_residual, cheb, pair_lam
IV = sum((json.load(open(f))['iv'] for f in glob.glob('ivsim_*.json')), [])
def iv_err(f, s, N, sig, a_d=0.1):
    v = [r[f'err_{N}'] for r in IV if r['f'] == f and r['s'] == s and r['sig'] == sig and r['a_d'] == a_d and r['cfg'] is None]
    return float(np.mean(v))
SIGS = [5e-4, 2e-3, 5e-3]
FAM_N = {'i': 10079, 'ii': 10079, 'iii': 120}       # declared pooled data budget (min); (iii) also at 1440
out = {}
def prune(V, owner, keep_owner='base', rho_max=0.1):
    """greedy: drop the configuration involved in most pairs with lam < -rho_max until the set fits"""
    owners = list(owner); V = list(V); removed = []
    while True:
        L = pair_lam(V); need = max(0.0, -L.min())
        if need <= rho_max: return V, owners, removed, need
        bad = np.argwhere(L < -rho_max); cnt = collections.Counter()
        for i, j in bad:
            for k in (i, j):
                if owners[k] != keep_owner: cnt[owners[k]] += 1
        if not cnt: return V, owners, removed, need
        worst = cnt.most_common(1)[0][0]; removed.append(worst)
        idx = [k for k in range(len(V)) if owners[k] != worst]; V = [V[k] for k in idx]; owners = [owners[k] for k in idx]
for tag, f, s in [(a, a.split('_')[0], a.split('_')[1]) for a in sys.argv[1:]]:
    A = pickle.load(open(f'fam12_{tag}.pkl', 'rb')); B = pickle.load(open(f'fam3_{tag}.pkl', 'rb'))
    X0 = A['X0']; n0 = n2(X0); nz = lambda M: M/n0
    smin = np.linalg.svd(nz(X0))[1][-1]
    rstar = {r: float(np.sqrt(r + smin**2/2)) for r in (0.01, 0.05, 0.1)}
    # vertex sets
    S1 = {('base', k[1]): nz(v) for k, v in A['X1'].items()}; S1[('base', 'X0')] = nz(X0)
    S2 = {k: nz(v) for k, v in A['X2'].items()}
    S3 = {k: nz(v) for k, v in B['X'].items() if k[0] != 'base'}
    baseop = {str(k[1]): nz(v) for k, v in B['X'].items() if k[0] == 'base'}
    res = dict(n0=n0, smin=smin, rstar=rstar)
    # family (i): each regime vs X0
    rows = []
    for k, v in S1.items():
        if k[1] == 'X0': continue
        e, c = dir_residual(v, S1[('base', 'X0')]); rows.append((k[1], n2(v - S1[('base', 'X0')]), e, c))
    D1 = np.array([r[1:] for r in rows]); P1 = list(S1.values())
    pw = max(n2(a - b) for a in P1 for b in P1)
    res['i'] = dict(n=len(rows), dist_med=np.median(D1[:, 0]), dist_max=D1[:, 0].max(), dir_med=np.median(D1[:, 1]), dir_max=D1[:, 1].max(),
                    c_min=D1[:, 2].min(), c_max=D1[:, 2].max(), diam=pw, cheb=cheb(P1)[0], rho_need=max(0, -pair_lam(P1).min()), dir=[r[2] for r in rows], owners=[r[0] for r in rows])
    # families (ii),(iii): each config-op vs base at the same op
    for fam, S, opmap in [('ii', S2, lambda op: S1.get(('base', op)) if op != 'mean' else S1[('base', 'X0')]), ('iii', S3, None)]:
        rows = []
        for k, v in S.items():
            ref = baseop[str(k[1])] if fam == 'iii' else (S1[('base', 'X0')] if k[1] == 'mean' else baseop[str(k[1])])
            e, c = dir_residual(v, ref); rows.append((k[0], k[1], n2(v - ref), e, c))
        D = np.array([r[2:] for r in rows], float)
        V = list(S1.values()) + list(S.values()); own = ['base']*len(S1) + [k[0] for k in S]
        need_full = max(0, -pair_lam(V).min())
        Vk, ok, removed, need = prune(V, own)
        kept = set(ok) - {'base'}
        # max over ops of directional residual per configuration
        cfg_dir = collections.defaultdict(float)
        for r in rows: cfg_dir[r[0]] = max(cfg_dir[r[0]], r[3])
        res[fam] = dict(n_cfg=len(cfg_dir), n_vert=len(rows), dist_med=float(np.median(D[:, 0])), dist_p90=float(np.percentile(D[:, 0], 90)), dist_max=float(D[:, 0].max()),
                        dir_med=float(np.median(D[:, 1])), dir_p90=float(np.percentile(D[:, 1], 90)), dir_max=float(D[:, 1].max()), c_min=float(D[:, 2].min()), c_max=float(D[:, 2].max()),
                        frac_cfg_dir_gt_0p01=float(np.mean([v > 0.01 for v in cfg_dir.values()])),
                        cheb_fam=cheb(list(S.values()))[0], cheb_union=cheb(V)[0], rho_need_full=need_full, n_removed=len(removed), rho_need_pruned=need,
                        cheb_pruned=cheb(Vk)[0], removed=[str(r) for r in removed], cfg_dir=dict((str(k), v) for k, v in cfg_dir.items()), kept=[str(k) for k in kept])
    # all families together
    Vall = list(S1.values()) + list(S2.values()) + list(S3.values())
    res['all'] = dict(cheb=cheb(Vall)[0], rho_need=max(0, -pair_lam(Vall).min()))
    # gate: count configurations (in the pruned hull) whose max-over-ops directional residual exceeds the pooled IV error
    res['gate'] = {}
    for fam in ('i', 'ii', 'iii'):
        for N in ([FAM_N[fam]] + ([1440] if fam == 'iii' else [4320])):
            for a_d in (0.1, 0.2):
                for sig in SIGS:
                    err = iv_err(f, s, N, sig, a_d)
                    if fam == 'i':
                        npass = int(sum(d > err for d in res['i']['dir'])); ntot = len(res['i']['dir']); hull_ok = res['i']['rho_need'] <= 0.1
                    else:
                        cd = res[fam]['cfg_dir']; kept = set(res[fam]['kept'])
                        npass = int(sum(v > err for k, v in cd.items() if k in kept)); ntot = len(cd); hull_ok = len(kept) > 0
                    res['gate'][f'{fam}|N={N}|a_d={a_d}|sig={sig}'] = dict(iv_err=err, n_exceed_in_hull=npass, n_total=ntot, hull_ok=hull_ok)
    out[tag] = res
def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)): return float(o)
    return o
json.dump(clean(out), open('gate_'+'_'.join(sys.argv[1:])+'.json', 'w'), indent=1)
for tag, r in out.items():
    print(f'==== {tag}: ||X0||2 = {r["n0"]:.4g} pu/MVAr; sigma_min(X0)/||X0|| = {r["smin"]:.3f}; r*(rho)= {r["rstar"]}')
    i = r['i']; print(f' (i)  n={i["n"]} dist med {i["dist_med"]:.3f} max {i["dist_max"]:.3f}; dir-res med {i["dir_med"]:.3f} max {i["dir_max"]:.3f}; c {i["c_min"]:.2f}-{i["c_max"]:.2f}; diam {i["diam"]:.3f}; Cheb {i["cheb"]:.3f}; rho_need {i["rho_need"]:.4f}')
    for fam in ('ii', 'iii'):
        x = r[fam]; print(f' ({fam}) cfgs {x["n_cfg"]} (vertices {x["n_vert"]}); dist med {x["dist_med"]:.3f} p90 {x["dist_p90"]:.3f} max {x["dist_max"]:.3f}; dir-res med {x["dir_med"]:.3f} p90 {x["dir_p90"]:.3f} max {x["dir_max"]:.3f}; c {x["c_min"]:.2f}-{x["c_max"]:.2f}; frac cfgs with dir>0.01: {x["frac_cfg_dir_gt_0p01"]:.2f}')
        print(f'       Cheb(fam) {x["cheb_fam"]:.3f}; Cheb(fam U (i)) {x["cheb_union"]:.3f}; rho_need full {x["rho_need_full"]:.4f}; pruned {x["n_removed"]} cfg -> rho_need {x["rho_need_pruned"]:.4f}, Cheb {x["cheb_pruned"]:.3f}')
    print(f' all families: Cheb {r["all"]["cheb"]:.3f}; rho_need {r["all"]["rho_need"]:.4f}')
    for k, g in r['gate'].items():
        print(f'   gate {k}: IV err {g["iv_err"]:.3f}; configs with dir-res > err inside hull: {g["n_exceed_in_hull"]}/{g["n_total"]}; hull ok {g["hull_ok"]}')
