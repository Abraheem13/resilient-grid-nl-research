import pickle, sys, numpy as np
from collections import defaultdict
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}
NL = [m for m in ('nominal_LDF', 'nominal_AC', 'cheb_centre', 'lib_ML', 'IMM') if m in mi]; rng = np.random.default_rng(0)
def boot(keys, v, B=2000):
    g = defaultdict(list)
    for k, x in zip(keys, v): g[k].append(x)
    ks = list(g); arr = [np.array(g[k]) for k in ks]; m = [np.concatenate([arr[i] for i in rng.choice(len(ks), len(ks))]).mean() for _ in range(B)]
    return np.percentile(m, [2.5, 97.5])
for fam in sorted(set(r['fam'] for r in R)):
    rs = [r for r in R if r['fam'] == fam]
    for mode in (['day'] if fam == 'i' else ['W2h', '18h'] if fam == 'ii' else ['W2h']):
        def win(r):
            e = r['ev']; s = slice(60, None) if fam == 'i' else slice(e, e+120) if mode == 'W2h' else slice(e, None)
            return r['Jt'][s].sum(0), r['VMt'][s].sum(0)
        W = [win(r) for r in rs]; J = np.array([w[0] for w in W]); VM = np.array([w[1] for w in W]); rel = J/J[:, [0]]*100
        best = min(NL, key=lambda m: rel[:, mi[m]].mean()); b = mi[best]; o = mi['oracle_bank']
        c = rel[:, b]-rel[:, o]; lo, hi = boot([r['key'] for r in rs], c)
        sat = np.mean([r['sat'][o] for r in rs])
        print(f"\n[{fam} {mode}] n={len(rs)} unstable={sum(r['unstable'].sum() > 0 for r in rs)}; VM/window: nocontrol {VM[:,0].mean():.1f}, " + ", ".join(f"{m} {VM[:, mi[m]].mean():.2f}" for m in M[1:]) + f"; oracle Q-saturation share {sat:.2f}")
        print("  J/Jnc mean %: " + ", ".join(f"{m} {rel[:, mi[m]].mean():.2f}" for m in M[1:]))
        print(f"  STEP1 ceiling ({best} - oracle_bank): mean {c.mean():.3f} [CI {lo:.3f}, {hi:.3f}] p90 {np.percentile(c, 90):.3f} max {c.max():.3f}; frac>=0.5%: {(c >= 0.5).mean():.2f}; dVM mean {(VM[:, b]-VM[:, o]).mean():.2f} max {(VM[:, b]-VM[:, o]).max():.0f}")
        ct = rel[:, b]-rel[:, mi['true_X']]; print(f"  STEP1 vs true_X: mean {ct.mean():.3f} p90 {np.percentile(ct, 90):.3f}")
        s2 = rel[:, mi['nominal_AC']]-rel[:, o]; s2l = rel[:, mi['nominal_AC']]-rel[:, mi['lib_ML']]
        print(f"  STEP2 nominal_AC - oracle: mean {s2.mean():.3f} p90 {np.percentile(s2, 90):.3f} max {s2.max():.3f}; nominal_AC - lib_ML mean {s2l.mean():.3f}; latency30 (delayed-oracle) mean {(rel[:, mi['delayed_bank']]-rel[:, o]).mean():.3f}")
        if fam != 'i':
            g = defaultdict(list)
            for r, x in zip(rs, c): g[r['key']].append(x)
            top = sorted(((np.mean(v), k) for k, v in g.items()), reverse=True)[:4]
            print('  top configs by mean ceiling: ' + '; '.join(f"{k} {v:.3f}" for v, k in top) + f"; configs with mean>=0.5: {sum(np.mean(v) >= 0.5 for v in g.values())}/{len(g)}; lib_ML id acc {np.mean([r['idacc'] for r in rs]):.2f}")
