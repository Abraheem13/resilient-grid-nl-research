# v4 FINAL core budget (D-017) with the timing-noise analysis and symmetric cost reductions. CPU time, 1 process, 1 BLAS thread.
# Pool: every 7-day run with wolfe2 (v1 or v2, abst 1e-6) of the same arm/feeder; all pooled runs of an arm have the SAME trajectory hash,
# so their spread is pure shared-host timing variability. Statistics: min / median / max of loop CPU s per simulated day.
import json, numpy as np
def rd(f): return [json.loads(l) for l in open(f)]
pool = {}
def add(o, src):
    if o['days'] != 7 or o.get('abst_rel') != 1e-6: return
    pool.setdefault((o['feeder'], o['arm']), []).append(dict(o, src=src))
for o in rd('fix7d.jsonl'):
    if o['proj'] == 'fix': add(o, 'v3')
for f in ('mvr7d.jsonl', 'c33_repeat.jsonl', 'mvr_repeat.jsonl', 'paired_v1v2.jsonl'): [add(o, f) for o in rd(f)]
for f in ('w3.jsonl', 'w3b.jsonl'):            # these files alternate wolfe3 / wolfe2 runs; keep the wolfe2 ones as timing samples
    L = rd(f); w2 = [o for i, o in enumerate(L) if (f == 'w3b.jsonl' and i % 2 == 1) or (f == 'w3.jsonl' and o['feeder'] == 'case33bw' and i % 2 == 1)]
    [add(o, f) for o in w2]
W3 = {('case33bw', 'B6'): (2.95, 6.15), ('case33bw', 'B2'): (2.19, 3.21), ('case33bw', 'U2'): (4.83, 5.14),   # paired proj CPU s, wolfe3 vs wolfe2 (w3b.jsonl)
      ('mvrural', 'B6'): (1.47, 2.30), ('mvrural', 'B2'): (2.16, 2.63), ('mvrural', 'U2_15'): (2.24, 2.69)}
SP = json.load(open('speedups.json'))
out = []
def P(*a): s = ' '.join(str(x) for x in a); out.append(s); print(s)
P('Timing pool (CPU s / simulated day; n runs; distinct trajectory hashes):')
st = {}
for k, v in sorted(pool.items()):
    x = np.array([o['cpu_loop_s_per_day'] for o in v]); h = {o['qhash_strict'] for o in v}
    comp = {c: float(np.median([o[f'cpu_{c}_s']/o['days'] for o in v])) for c in ('plant', 'est', 'proj', 'sens', 'ofo')}
    st[k] = dict(min=x.min(), med=float(np.median(x)), max=x.max(), comp=comp)
    P(f'  {k[0]:9s} {k[1]:6s} n={len(x):2d} hashes={len(h)}  min {x.min():.3f}  median {np.median(x):.3f}  max {x.max():.3f}  (max/min {x.max()/x.min():.2f})',
      '  median parts/day: ' + ', '.join(f'{c} {v:.3f}' for c, v in comp.items()))
setup = {'case33bw': 8.6, 'mvrural': 20.0}
F18 = ['B_nc', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3', 'U1', 'U2']
R10 = ['B_nc', 'B0', 'B1', 'B2', 'B4', 'B5', 'B6', 'N3', 'U1', 'U2']; I13 = R10 + ['B7', 'B8', 'B8']; RMV = [a if a != 'U2' else 'U2_15' for a in R10]
T13 = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3']; T6 = ['B1', 'B2', 'B4', 'B5', 'B6', 'N3']
FIXED = ('B0',)   # only B0's estimate is constant (X0 = vertex 0, projection = identity, exact). Bank outputs c*X_j are continuous (A1 R-A8-6): not memoisable
def classes(f, stat, n3, red):
    g = lambda a: st[(f, a)][stat]; cp = lambda a: st[(f, a)]['comp']
    arms = {}
    base = {'B0': 'B0', 'B2': 'B2', 'B6': 'B6', 'U2': 'U2' if (f, 'U2') in st else 'U2_15', 'U2_15': 'U2_15' if (f, 'U2_15') in st else 'U2'}
    def cost(a):
        c = g(a); p = cp(a)
        if 'w3' in red and (f, a) in W3: c -= p['proj']*(1 - W3[(f, a)][0]/W3[(f, a)][1])
        if 'sens' in red and a.startswith('U2'): c -= p['sens']*(1 - SP[f]['fast_sens_ms']/SP[f]['sens_ms'])
        if 'batch' in red: c -= p['plant']*(1 - SP[f]['plant_10_batched_ms']/SP[f]['plant_10_single_ms'])
        return c
    c = {k: cost(v) for k, v in base.items()}
    p0 = st[(f, 'B0')]['comp']['proj']
    for a in ('B_nc', 'B1'): arms[a] = c['B0'] - p0
    for a in ('B0', 'B5', 'B7', 'B8', 'U1'): arms[a] = c['B0'] - (p0 if ('memo' in red and a in FIXED) else 0.0)
    for a in ('B2', 'B3', 'B4'): arms[a] = c['B2']
    arms['B6'] = c['B6']; arms['U2'] = c['U2']; arms['U2_15'] = c['U2_15']
    h = c['B2'] + 0.30 if n3 == 'central' else max(c['B2'], c['B6']) + 0.30
    for a in ('B9', 'B10', 'N0', 'N1', 'N2', 'N3'): arms[a] = h
    return arms
def core(stat, n3, red=(), trials=32, mv_days=365):
    c3, cm = classes('case33bw', stat, n3, red), classes('mvrural', stat, n3, red)
    su = {f: (SP[f]['cached_load_cpu_s'] if 'cache' in red else setup[f]) for f in setup}
    C = lambda f, c, arms, days, n: sum(c[a]*days + su[f] for a in arms)*n/3600
    r = {'33-ii': C('case33bw', c3, F18, 365, 50), '33-iii': C('case33bw', c3, I13, 365, 50), '33-i': C('case33bw', c3, R10, 365, 30),
         'MV-mix': C('mvrural', cm, RMV, mv_days, 30), 'TP-1': C('case33bw', c3, T13, 30, 3*trials), 'TP-2': C('mvrural', cm, T6, 30, 3*trials), 'V': 0.1}
    sec = [C('case33bw', c3, ['B2', 'N3'], 365, 30), C('case33bw', c3, R10, 365, 30), C('case33bw', c3, ['B0', 'B5', 'B6', 'U1', 'U2'], 365, 30)]
    res = C('case33bw', c3, F18, 365, 30) - C('case33bw', c3, R10, 365, 30)
    return r, sum(r.values()), sec, res
P('\nCore (cap 150 CPU-h) by timing statistic and N3 model, no reductions:')
for stat in ('min', 'med', 'max'):
    for n3 in ('central', 'conservative'):
        r, t, sec, res = core(stat, n3); P(f'  {stat:3s} {n3:12s} ' + '; '.join(f'{k} {v:.1f}' for k, v in r.items()) + f'  -> CORE {t:6.1f}')
P('\nDecomposition of the v3 -> v4 change (v3 central 135.9 used maxima of the runs then available):')
P('  budget_final.txt (first 11 runs, max) central 159.9; this pool: min %.1f / median %.1f / max %.1f' % (core('min', 'central')[1], core('med', 'central')[1], core('max', 'central')[1]))
r0 = core('med', 'central')[0]; P('  median/central by cell: ' + '; '.join(f'{k} {v:.1f}' for k, v in r0.items()))
P('\nSymmetric reductions (each applies to every arm that has the cost; cumulative), median timing:')
steps = [('none', ()), ('cache build per worker', ('cache',)), ('+ skip projection for B0 (X0 is a vertex)', ('cache', 'memo')),
         ('+ wolfe3 (Gram/KKT affmin, lazy norms)', ('cache', 'memo', 'w3')), ('+ fast exact sensitivity (U2)', ('cache', 'memo', 'w3', 'sens')),
         ('+ seed-batched plant solve (plant only)', ('cache', 'memo', 'w3', 'sens', 'batch'))]
for n3 in ('central', 'conservative'):
    for stat in ('med', 'max'):
        prev = None
        for name, red in steps:
            r, t, sec, res = core(stat, n3, red); d = '' if prev is None else f'  (-{prev - t:.1f})'; prev = t
            P(f'  [{n3}/{stat}] {name:45s} CORE {t:6.1f}{d}')
        P(f'      secondaries at this point: S1 +{sec[0]:.1f}, S2 +{sec[1]:.1f}, S3 +{sec[2]:.1f}; escalation reserve {res:.1f}')
open('budget_v4.txt', 'w').write('\n'.join(out) + '\n')
P('\nRecommended set = cache + B0-skip + wolfe3 + fast sens (all exact or <= 5e-12 Q_max), secondaries cumulative, reserve:')
for n3 in ('central', 'conservative'):
    for stat in ('med', 'max'):
        r, t, sec, res = core(stat, n3, ('cache', 'memo', 'w3', 'sens')); cum = t; s = []
        for n, h in zip(('S1', 'S2', 'S3'), sec): cum += h; s.append(f'{n} +{h:.1f} -> {cum:.1f}{"" if cum <= 150 else " (>150)"}')
        line = f'  [{n3}/{stat}] CORE {t:.1f}; ' + '; '.join(s) + f'; reserve {res:.1f}'
        if t > 150: line += f'; ladder 3 (tuning 16): {core(stat, n3, ("cache", "memo", "w3", "sens"), trials=16)[1]:.1f}'
        P(line)
        P('      cells: ' + '; '.join(f'{k} {v:.1f}' for k, v in r.items()))
open('budget_v4.txt', 'w').write('\n'.join(out) + '\n')
for stat, n3 in (('max', 'conservative'), ('med', 'conservative'), ('max', 'central')):
    P(f'  ladder on ratified code (no reductions) [{n3}/{stat}]: step 3 -> {core(stat, n3, trials=16)[1]:.1f}; step 4 -> {core(stat, n3, trials=16, mv_days=182)[1]:.1f}')
P(f'  ladder with recommended set [conservative/max]: step 3 -> {core("max", "conservative", ("cache", "memo", "w3", "sens"), trials=16)[1]:.1f}; step 4 -> {core("max", "conservative", ("cache", "memo", "w3", "sens"), trials=16, mv_days=182)[1]:.1f}')
open('budget_v4.txt', 'w').write('\n'.join(out) + '\n')
