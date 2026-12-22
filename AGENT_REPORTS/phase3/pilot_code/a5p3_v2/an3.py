# Analysis of G2 under K2 run conditions (resK2_*.pkl): ceilings, droop rows, latency, G2-HO, run-to-run variance (SLOT-A5-3/4/5)
import pickle, sys, numpy as np
from collections import defaultdict
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}; HO = set(map(str, d['HO']))
print(f"file {sys.argv[1]}; rho {d['rho']:.4f} alpha {d['alpha']:.4f}; windows {len(R)}; nonfinite runs {sum(r['nonfinite']>0 for r in R)}")
NL = ['B0_X0', 'cheb_centre', 'lib_ML', 'IMM']; rng = np.random.default_rng(0)
def W(r): e = r['ev']; s = slice(e, e+120); return r['Jt'][s].sum(0), r['VMt'][s].sum(0)
def boot(vals, keys, B=2000):
    g = defaultdict(list)
    for k, v in zip(keys, vals): g[k].append(v)
    G = [np.array(v) for v in g.values()]; m = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(B)]
    return np.percentile(m, [2.5, 97.5])
def st(x): return f"mean {x.mean():7.3f} p90 {np.percentile(x,90):7.3f} max {x.max():7.3f}"
cells = [('33-ii family T1-T5 (first seed)', lambda r: r['fam'] == 'ii' and r['seed'] == 100, 'key'), ('33-ii-T5', lambda r: r['fam'] == 'ii' and r['key'].startswith('T5'), 'day'), ('33-ii T1-T4 (1 seed)', lambda r: r['fam'] == 'ii' and not r['key'].startswith('T5'), 'key'),
         ('33-iii (all)', lambda r: r['fam'] == 'iii', 'key'), ('33-iii held-out configs', lambda r: r['fam'] == 'iii' and r['key'] in HO, 'key'),
         ('33-iii in-library configs', lambda r: r['fam'] == 'iii' and r['key'] not in HO, 'key')]
if 'gs5' in sys.argv[1] or 'mvr' in sys.argv[1]:
    import pickle as _p; _L = _p.load(open('../mvr_x2.pkl', 'rb')) if 'mvr_x2' in sys.argv[1] else None
    BIG = set(n for n, b in _L['B'].items() if np.linalg.norm(b['S']-_L['X0'], 2)/np.linalg.norm(_L['X0'], 2) >= 0.28) if _L else set()
    EN = sys.argv[2]; first = lambda r: r['seed'] == 100
    cells = [('family (ii), first seed, all configs', lambda r: first(r), 'key'), (f'{EN} windows, 5 seeds', lambda r: r['key'] == EN, 'day'),
             ('family (ii) all windows incl. extra seeds', lambda r: r['fam'] == 'ii', 'key'), ('family (iii)', lambda r: r['fam'] == 'iii', 'key'),
             ('family (iii) configs with |S_k - X0| >= 0.28', lambda r: r['fam'] == 'iii' and r['key'] in BIG, 'key')]
for name, f, ck in cells:
    rs = [r for r in R if f(r)]
    if not rs: continue
    JV = [W(r) for r in rs]; J = np.array([x[0] for x in JV]); VM = np.array([x[1] for x in JV]); Jnc = J[:, 0]; rel = J/Jnc[:, None]*100
    keys = [r[ck] for r in rs]
    print(f"\n=== {name}: n={len(rs)} windows; Jnc mean {Jnc.mean():.4f}; VM/window no-control {VM[:,0].mean():.2f}; DU2 hull exit (U2 arm, W) max {max(r['dU2'][r['ev']:r['ev']+120].max() for r in rs):.4f} median {np.median(np.concatenate([r['dU2'][r['ev']:r['ev']+120] for r in rs])):.5f}; B0-arm exit max {max(r['dB0'].max() for r in rs):.4f}")
    for m in M: print(f"   {m:13s} J/Jnc % {st(rel[:, mi[m]])}  VM/window {VM[:, mi[m]].mean():6.3f}  Q-sat share {np.mean([r['sat'][mi[m]] for r in rs]):.2f}")
    best = min(NL, key=lambda m: rel[:, mi[m]].mean()); b = mi[best]
    print(f"   ratio-of-sums J_exc (sum J - sum J_orc)/sum Jnc, %: " + ', '.join(f"{m} {(J[:, mi[m]].sum()-J[:, mi['oracle_bank']].sum())/Jnc.sum()*100:.3f}" for m in NL + ['U2_proj', 'delayed_bank', 'droop_ref', 'droop_tight']))
    for ref in ('oracle_bank', 'U2_proj'):
        c = rel[:, b]-rel[:, mi[ref]]; dv = VM[:, b]-VM[:, mi[ref]]; lo, hi = boot(c, keys)
        print(f"   STEP1 ceiling {best} - {ref}: {st(c)} [CI {lo:.3f}, {hi:.3f}]; frac>=0.5: {(c>=0.5).mean():.2f}; dVM mean {dv.mean():.3f} max {dv.max():.0f}")
    lab = [m for m in NL if m in ('lib_ML', 'IMM')]; bl = min(lab, key=lambda m: rel[:, mi[m]].mean())
    c = rel[:, mi[bl]]-rel[:, mi['oracle_bank']]; lo, hi = boot(c, keys); print(f"   best label-free identifier ({bl}) - oracle_bank: {st(c)} [CI {lo:.3f}, {hi:.3f}]")
    for a, bb in (('B0_X0', 'oracle_bank'), ('B0_X0', 'IMM'), ('B0_X0', 'lib_ML'), ('delayed_bank', 'oracle_bank'), ('droop_ref', 'B0_X0'), ('droop_tight', 'B0_X0'), ('nocontrol', 'B0_X0'), ('trueX_raw', 'U2_proj')):
        c = rel[:, mi[a]]-rel[:, mi[bb]]; dv = VM[:, mi[a]]-VM[:, mi[bb]]; lo, hi = boot(c, keys)
        print(f"   {a:12s} - {bb:12s}: dJ {st(c)} [CI {lo:.3f}, {hi:.3f}]; dVM mean {dv.mean():.3f} [max {dv.max():.0f}]")
    if 'iii' in name and '33' in name:
        bh = min(['lib_ML_HO', 'IMM_HO'], key=lambda m: rel[:, mi[m]].mean()); bf = min(['lib_ML', 'IMM'], key=lambda m: rel[:, mi[m]].mean())
        c = rel[:, mi[bh]]-rel[:, mi['oracle_bank']]; lo, hi = boot(c, keys); c2 = rel[:, mi[bh]]-rel[:, mi[bf]]; lo2, hi2 = boot(c2, keys)
        print(f"   G2-HO: best HO-library identifier ({bh}) - oracle_bank (complete): {st(c)} [CI {lo:.3f}, {hi:.3f}]; HO-library minus full-library ({bf}): {st(c2)} [CI {lo2:.3f}, {hi2:.3f}]")
        print(f"   lib_ML id accuracy post-event: full {np.mean([r['idacc'] for r in rs]):.2f}, HO {np.mean([r['idacc_ho'] for r in rs]):.2f}")
    # run-to-run (seed) variance: windows replicated over seeds with identical (key, day, m0)
    g = defaultdict(list)
    for r, j, v in zip(rs, rel, VM): g[(r['key'], r['day'], r['m0'])].append((j, v))
    rep = [v for v in g.values() if len(v) > 1]
    if rep:
        ns = len(rep[0]); out = []
        for m in ('B0_X0', 'IMM', 'lib_ML', 'oracle_bank', 'U2_proj'):
            jx = [np.std([x[0][mi[m]]-x[0][mi['oracle_bank']] if m != 'oracle_bank' else x[0][mi[m]] for x in v], ddof=1) for v in rep]
            vx = [np.std([x[1][mi[m]] for x in v], ddof=1) for v in rep]
            out.append(f"{m}: seed-SD J_exc {np.sqrt(np.mean(np.square(jx))):.3f} %, VM {np.sqrt(np.mean(np.square(vx))):.3f}")
        jd = [np.std([x[0][mi['IMM']]-x[0][mi['B0_X0']] for x in v], ddof=1) for v in rep]
        btw = np.std([np.mean([x[0][mi['IMM']]-x[0][mi['oracle_bank']] for x in v]) for v in rep], ddof=1)
        print(f"   RUN-TO-RUN ({len(rep)} windows x {ns} seeds; oracle_bank row = SD of J/Jnc itself): " + '; '.join(out))
        print(f"   paired IMM-B0 seed-SD {np.sqrt(np.mean(np.square(jd))):.3f} %; between-window SD of the IMM excess {btw:.3f} %")
