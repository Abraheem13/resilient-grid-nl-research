# A7 Gate-3 check: 33-iii per-configuration step-1 ceiling at the frozen controller, from A5's resK2 pickle (read-only)
import pickle, sys, numpy as np
from collections import defaultdict
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}
NL = ['B0_X0', 'cheb_centre', 'lib_ML', 'IMM']; rng = np.random.default_rng(0)
def W(r): e = r['ev']; return r['Jt'][e:e+120].sum(0)
rs = [r for r in R if r['fam'] == 'iii']
J = np.array([W(r) for r in rs]); rel = J/J[:, [0]]*100; keys = np.array([r['key'] for r in rs]); days = np.array([r['day'] for r in rs])
fam_best = min(NL, key=lambda m: rel[:, mi[m]].mean())
print('family best NL', fam_best, 'mean', (rel[:, mi[fam_best]]-rel[:, mi['oracle_bank']]).mean())
def boot(c, k, B=4000):
    g = defaultdict(list)
    for a, b in zip(k, c): g[a].append(b)
    G = [np.array(v) for v in g.values()]
    return np.percentile([np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(B)], [2.5, 97.5])
out = []
for k in sorted(set(keys)):
    s = keys == k
    cf = rel[s, mi[fam_best]]-rel[s, mi['oracle_bank']]
    bl = min(NL, key=lambda m: rel[s, mi[m]].mean()); cb = rel[s, mi[bl]]-rel[s, mi['oracle_bank']]
    out.append((cf.mean(), k, s.sum(), cb.mean(), bl))
out.sort(reverse=True)
for o in out[:8]: print(f"{o[1]:12s} n={o[2]:3d} ceil(family-best {fam_best}) {o[0]:.3f}  ceil(per-config best {o[4]}) {o[3]:.3f}")
for k in [x for x in set(keys) if 'f31' in str(x)]:
    s = keys == k
    for m in NL:
        c = rel[s, mi[m]]-rel[s, mi['oracle_bank']]; lo, hi = boot(c, [f"{a}_{b}" for a, b in zip(days[s], np.array([r['m0'] for r in rs])[s])])
        print(f"{k} {m:12s} mean {c.mean():.3f} [day x time cluster CI {lo:.3f}, {hi:.3f}] p90 {np.percentile(c,90):.3f} n {s.sum()}")
    c = rel[s, mi['delayed_bank']]-rel[s, mi['oracle_bank']]; print(f"{k} delayed_bank-oracle mean {c.mean():.3f}")
