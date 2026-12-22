import pickle, sys, numpy as np
from collections import defaultdict
L = np.load('lib.npz'); SB, AL, NAMES, XAC = L['S'], L['AL'], list(L['names']), L['XAC']; nX = np.linalg.norm(XAC, 2); a1 = list(AL).index(1.0)
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}
rng = np.random.default_rng(0)
def dist(c): return np.linalg.norm(SB[NAMES.index(c), a1]-SB[0, a1], 2)/nX
def W(r, h=120): e = r['ev']; s = slice(e, min(e+h, len(r['Jt']))); return r['Jt'][s].sum(0)
def boot(groups, B=2000):   # cluster bootstrap over keys (configs)
    keys = list(groups); means = []
    for _ in range(B):
        ks = rng.choice(len(keys), len(keys)); v = np.concatenate([groups[keys[k]] for k in ks]); means.append(v.mean())
    return np.percentile(means, [2.5, 97.5])
for fam, best in [('ii', 'IMM'), ('iii', 'lib_ML')]:
    rs = [r for r in R if r['fam'] == fam]; J = np.array([W(r) for r in rs]); Jnc = J[:, 0]
    c = (J[:, mi[best]]-J[:, mi['oracle_bank']])/Jnc*100; lat = (J[:, mi['delayed_bank']]-J[:, mi['oracle_bank']])/Jnc*100
    g = defaultdict(list)
    for r, v in zip(rs, c): g[r['key']].append(v)
    g = {k: np.array(v) for k, v in g.items()}; lo, hi = boot(g)
    print(f"\nfamily ({fam}) W=2h ceiling [{best} - oracle_bank] mean {c.mean():.3f}% of Jnc, cluster-bootstrap 95% CI [{lo:.3f}, {hi:.3f}]; absolute ceiling mean {np.mean(J[:, mi[best]]-J[:, mi['oracle_bank']]):.5f} (cost units)")
    print("  relative to best-NL excess over no-control... best-NL J/Jnc mean %.2f%%; ceiling as share of best-NL cost: mean %.2f%%" % ((J[:, mi[best]]/Jnc).mean()*100, np.mean((J[:, mi[best]]-J[:, mi['oracle_bank']])/J[:, mi[best]])*100))
    rows = []
    for k, v in g.items(): rows.append((dist(k), k, v.mean(), np.percentile(v, 90), (v >= 0.5).mean()))
    rows.sort()
    print("  per config (sorted by spectral distance of S_k from base at alpha=1, rel ||X0_AC||): dist, mean, p90, frac>=0.5%")
    for r_ in rows: print(f"   {r_[1]:16s} d={r_[0]:.3f} mean {r_[2]:6.3f} p90 {r_[3]:6.3f} frac {r_[4]:.2f}")
    dd = np.array([dist(r['key']) for r in rs]); tod = np.array([(r['m0']+r['ev'])//60 for r in rs]); mon = np.array([r['day']//30.5 for r in rs])
    for lab, mask in [('d>=0.3', dd >= 0.3), ('d<0.3', dd < 0.3)] + [(f'hour {h:02d}', tod == h) for h in sorted(set(tod))] + [('Nov-Feb', (mon <= 1) | (mon >= 10)), ('May-Aug', (mon >= 4) & (mon <= 7))]:
        if mask.sum(): print(f"  subset {lab:8s} n={mask.sum():4d}: ceiling mean {c[mask].mean():.3f} p90 {np.percentile(c[mask], 90):.3f}; latency-30min value mean {lat[mask].mean():.3f}; Jnc mean {Jnc[mask].mean():.4f}")
    best_sub = (dd >= 0.3) & np.isin(tod, [17, 20]) if fam == 'iii' else (dd >= 0.3)
    print(f"  candidate pre-registrable sub-cell ({'d>=0.3 & evening (17/20 h)' if fam=='iii' else 'd>=0.3'}): n={best_sub.sum()}, ceiling mean {c[best_sub].mean():.3f} p90 {np.percentile(c[best_sub],90):.3f}")
