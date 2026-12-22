# Families (i) recurring load/PV regimes (real 2016 profiles, base topology) and (ii) declared tie-switch
# topology regimes; AC sensitivities; recurrence statistics. Run after fam3.py (family iii first).
import numpy as np, pandapower as pp, pickle, sys, time, copy, networkx as nx
from sklearn.cluster import KMeans
from gslib import *
key, rule = sys.argv[1], sys.argv[2]
F = SBFeeder(key, rule); tag = tag_of(key, rule); nm = 'sb'; VERR = [0.0]
print(time.strftime('%H:%M:%S'), 'families (i),(ii)', tag, flush=True)
# ---------- family (i): k-means on hourly (load, PV[, wind]) of the real 2016 profiles ----------
T = F.T - F.T % 4; H = T//4
feat = [F.tot_l[:T].reshape(H, 4).mean(1), F.tot_pv[:T].reshape(H, 4).mean(1)]
if F.wind.any(): feat.append(F.Gp[:T, F.wind].sum(1).reshape(H, 4).mean(1))
Fz = np.array(feat).T; Fz = (Fz - Fz.mean(0))/Fz.std(0)
K = 8; km = KMeans(K, n_init=10, random_state=0).fit(Fz); lab = km.labels_
reps = []; stats = []
for k in range(K):
    idx = np.where(lab == k)[0]; h = idx[np.argmin(((Fz[idx] - km.cluster_centers_[k])**2).sum(1))]
    reps.append(int(h*4 + 2))                                     # 15-min snapshot nearest centroid
    runs = np.diff(np.r_[0, (lab == k).astype(int), 0]); starts = np.where(runs == 1)[0]; ends = np.where(runs == -1)[0]
    dw = ends - starts; gaps = starts[1:] - ends[:-1]
    stats.append(dict(k=k, hours=int(len(idx)), visits=int(len(dw)), dwell_med_h=float(np.median(dw)),
                      gap_med_h=float(np.median(gaps)) if len(gaps) else None, load=float(F.tot_l[reps[-1]]), pv=float(F.tot_pv[reps[-1]])))
    print('regime', stats[-1], flush=True)
X1 = {}
def sv(net, t):
    r = sens_at(F, net, t); VERR[0] = max(VERR[0], r[1]); return r
for k, t in enumerate(reps): X1[('base', f'R{k}')] = sv(F.net, t)[0]
for t in ['peak_nopv', F.t_maxrev]: X1[('base', str(t))] = sv(F.net, t)[0]
X0 = sv(F.net, 'mean')[0]
# ---------- family (ii): declared tie-switch configurations ----------
OPS = ['peak_nopv', F.t_maxrev, 'mean']
if nm == 'case33bw':   # A5 Gate-1 declared set T1..T5 (T5 = Baran-Wu loss-optimal)
    T2 = {'T1': ([10], [34]), 'T2': ([15], [35]), 'T3': ([26], [36]), 'T4': ([13], [33]), 'T5': ([6, 8, 13, 31], [32, 33, 34, 35])}
    cfgs = {k: (frozenset(o), frozenset(('line', c) for c in cl)) for k, (o, cl) in T2.items()}
else:                  # per ring: loss-minimising branch exchange at peak load, plus all six combined
    c0 = cyclomatic(F.net); cfgs = {}; choice = []
    for kind, sw in F.ties:
        n = copy.deepcopy(F.net); n.switch.at[sw, 'closed'] = True
        g = top.create_nxgraph(n, respect_switches=True, include_trafos=False, multi=False)
        try: cyc = nx.find_cycle(g, source=int(n.switch.at[sw, 'bus']))
        except nx.NetworkXNoCycle:   # loop closes through the transformers (two substation busbars): G-screen fallback A-3
            g = top.create_nxgraph(n, respect_switches=True, include_trafos=True, multi=False)
            cyc = nx.find_cycle(g, source=int(n.switch.at[sw, 'bus'])); print('ring', sw, 'closes through transformers', flush=True)
        lines = []
        for a, b in cyc:
            l = n.line.index[((n.line.from_bus == a) & (n.line.to_bus == b)) | ((n.line.from_bus == b) & (n.line.to_bus == a))]
            if len(l): lines.append(int(l[0]))
        tie_line = int(n.switch.at[sw, 'element']); best = None
        for l in lines:
            if l == tie_line: continue
            cfg = (frozenset([l]), frozenset([(kind, sw)])); m = F.apply_config(cfg)
            if not energised_ok(m) or cyclomatic(m) != c0: continue
            m = F.set_op(m, 'peak_nopv')
            try: pp.runpp(m)
            except Exception: continue
            if m.res_bus.vm_pu.min() < 0.9 or m.res_line.loading_percent.max() > 100: continue
            loss = m.res_line.pl_mw.sum()
            if best is None or loss < best[0]: best = (loss, cfg)
        if best: cfgs[f'ring{sw}'] = best[1]; choice.append(best[1]); print('ring', sw, 'best open line', list(best[1][0]), 'loss %.4f MW' % best[0])
    comb = (frozenset().union(*[c[0] for c in choice]), frozenset().union(*[c[1] for c in choice]))
    m = F.apply_config(comb)
    if energised_ok(m) and cyclomatic(m) == c0: cfgs['combined'] = comb
X2 = {}; feas = {}
for k, cfg in cfgs.items():
    n = F.apply_config(cfg)
    for t in OPS:
        Xc, e, S, vm = sv(n, t); X2[(k, str(t))] = Xc; feas[(k, str(t))] = (float(vm.min()), float(vm.max()))
    print(k, 'V range by op', [tuple(round(v, 3) for v in feas[(k, str(t))]) for t in OPS], flush=True)
print('max solver-vs-pandapower |dV| over (i),(ii) configs x ops: %.1e' % VERR[0])
pickle.dump(dict(verr=VERR[0], X1=X1, X0=X0, stats=stats, reps=reps, X2=X2, cfgs2=cfgs, feas2=feas, labels=lab), open(f'fam12_{tag}.pkl', 'wb'))
print(time.strftime('%H:%M:%S'), 'done')
