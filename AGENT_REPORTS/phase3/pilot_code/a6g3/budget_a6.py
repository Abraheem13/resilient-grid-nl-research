# FINAL core budget (D-017): ratified wolfe2 (abst 1e-6 ||X0||, warm (S, w), A5 conditions a/b) on every arm;
# frozen vertex sets: case33bw 613 (A5 VC612 + X0), MV-rural x2 874 (A5 VMV_mvr_x2). CPU s per simulated day MEASURED (mvr7d.jsonl, 7 d).
import json
M = {}
for l in open('/tmp/claude-0/s/127954732872/scratchpad/a8p3/mvr7d.jsonl'):
    o = json.loads(l)
    if o['abst_rel'] == 1e-6: M.setdefault(o['feeder'], {}).setdefault(o['arm'], []).append(o)
for l in open('/tmp/claude-0/s/127954732872/scratchpad/a8p3/fix7d.jsonl'):                                   # earlier v1-of-wolfe2 case33bw runs: kept, budget takes the max
    o = json.loads(l)
    if o['proj'] == 'fix' and o['abst_rel'] == 1e-6: M['case33bw'].setdefault(o['arm'], []).append(o)
import os; AGG = min if os.environ.get('AGG') == 'min' else max
day = {f: {a: AGG(o['cpu_loop_s_per_day'] for o in v) for a, v in M[f].items()} for f in M}
setup = {f: max(o['cpu_build_s'] + o['cpu_setup_s'] for v in M[f].values() for o in v) for f in M}
proj0 = {f: max(o['cpu_proj_s']/o['days'] for o in M[f]['B0']) for f in M}
def classes(f, n3):
    d = day[f]; c = dict(B_nc=d['B0'] - proj0[f], B1=d['B0'] - proj0[f], B0=d['B0'], B5=d['B0'], B7=d['B0'], B8=d['B0'], U1=d['B0'],
                         B2=d['B2'], B3=d['B2'], B4=d['B2'], B6=d['B6'], U2=d['U2'], U2_15=d.get('U2_15', d['U2']))
    h = d['B2'] + 0.30 + {'central': 0.0, 'a6fast': {'case33bw': 0.67, 'mvrural': 0.60}[f], 'conservative': None}[n3] if n3 != 'conservative' else max(d['B2'], d['B6']) + 0.30
    for a in ('B9', 'B10', 'N0', 'N1', 'N2', 'N3'): c[a] = h
    return c
def cost(f, arms, days, draws, seeds, c): return sum(c[a]*days + setup[f] for a in arms)*draws*seeds/3600
F18 = ['B_nc', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3', 'U1', 'U2']
R10 = ['B_nc', 'B0', 'B1', 'B2', 'B4', 'B5', 'B6', 'N3', 'U1', 'U2']; I13 = R10 + ['B7', 'B8', 'B8']
RMV = [a if a != 'U2' else 'U2_15' for a in R10]
T13 = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3']; T6 = ['B1', 'B2', 'B4', 'B5', 'B6', 'N3']
for f in day: print(f, 'CPU s/day:', {a: round(v, 3) for a, v in day[f].items()}, 'setup %.1f s' % setup[f],
                    'proj failures', sum(o['proj_fail'] or 0 for v in M[f].values() for o in v),
                    'KKT restarts', sum(o.get('proj_kkt_restarts') or 0 for v in M[f].values() for o in v))
for n3 in ('central', 'a6fast', 'conservative'):
    c3, cm = classes('case33bw', n3), classes('mvrural', n3)
    def core(trials=32, mv_days=365):
        r = {'33-ii': cost('case33bw', F18, 365, 5, 10, c3), '33-iii': cost('case33bw', I13, 365, 5, 10, c3), '33-i': cost('case33bw', R10, 365, 3, 10, c3),
             'MV-mix': cost('mvrural', RMV, mv_days, 3, 10, cm), 'TP-1': cost('case33bw', T13, 30, 3*trials, 1, c3),
             'TP-2': cost('mvrural', T6, 30, 3*trials, 1, cm), 'V': 0.1}
        return r, sum(r.values())
    r, t = core()
    print(f'\n[{n3}: N3 = {c3["N3"]:.3f} (case33bw) / {cm["N3"]:.3f} (MV) s/day]  ' + '; '.join(f'{k} {v:.1f}' for k, v in r.items()) + f'  -> CORE {t:.1f} {"<= 150" if t <= 150 else "> 150"}')
    if t > 150:
        r3, t3 = core(trials=16); print(f'  ladder 3 (tuning 32 -> 16): {t3:.1f}');
        if t3 > 150: r4, t4 = core(trials=16, mv_days=182); print(f'  ladder 4 (+ MV-mix 6 months): {t4:.1f} {"<= 150" if t4 <= 150 else "> 150"}')
    else:
        cum = t
        for n, h in (('S1 unprojected B2+N3, 33-ii, 3 draws', cost('case33bw', ['B2', 'N3'], 365, 3, 10, c3)),
                     ('S2 a_d 0.20, 33-iii, R, 3 draws', cost('case33bw', R10, 365, 3, 10, c3)),
                     ('S3 no-dither probe, 33-ii, 3 draws', cost('case33bw', ['B0', 'B5', 'B6', 'U1', 'U2'], 365, 3, 10, c3))):
            cum += h; print(f'  {n:40s} +{h:5.1f} -> {cum:6.1f} {"" if cum <= 150 else "(> 150: not run)"}')
        print(f'  escalation reserve: case33bw cell {cost("case33bw", F18, 365, 3, 10, c3) - cost("case33bw", R10, 365, 3, 10, c3):.1f}; MV-mix {cost("mvrural", [a if a != "U2" else "U2_15" for a in F18], 365, 3, 10, cm) - cost("mvrural", RMV, 365, 3, 10, cm):.1f}')
