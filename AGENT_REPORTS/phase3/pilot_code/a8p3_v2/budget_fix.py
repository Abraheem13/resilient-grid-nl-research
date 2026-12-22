# Core re-cost with the fixed Wolfe projection (abst 1e-6 ||X0||, warm (S, w)), applied to every arm (no library-arm path).
# case33bw classes MEASURED in closed loop (fix7d.jsonl, A5's frozen 613-vertex set). MV-mix and TP-2 carried from FR R4 (v1 classes):
# the MV-rural hull is not declared final (A1 v2 SLOT-A5-7 open), so it is not re-timed.
import json
M = {}
for l in open('fix7d.jsonl'):
    o = json.loads(l)
    if o['proj'] == 'fix' and o['abst_rel'] == 1e-6: M.setdefault(o['arm'], []).append((o['cpu_loop_s_per_day'], o['cpu_build_s'] + o['cpu_setup_s']))
day = {a: max(v[0] for v in M[a]) for a in M}                     # conservative: max over the 7-d and 1-d runs
SET = max(v[1] for a in M for v in M[a])
proj0 = [json.loads(l) for l in open('fix7d.jsonl') if '"arm": "B0"' in l][0]; p0 = proj0['cpu_proj_s']/proj0['days']
def classes(n3):
    c = dict(B_nc=day['B0'] - p0, B1=day['B0'] - p0, B0=day['B0'], B5=day['B0'], B7=day['B0'], B8=day['B0'], U1=day['B0'],
             B2=day['B2'], B3=day['B2'], B4=day['B2'], B6=day['B6'], U2=day['U2'])
    h = day['B2'] + 0.30 if n3 == 'central' else max(day['B2'] + 0.30, day['B6'] + 0.30)
    for a in ('B9', 'B10', 'N0', 'N1', 'N2', 'N3'): c[a] = h
    return c
def cost(arms, days, draws, seeds, c): return sum(c[a]*days + SET for a in arms)*draws*seeds/3600
F18 = ['B_nc', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3', 'U1', 'U2']
R10 = ['B_nc', 'B0', 'B1', 'B2', 'B4', 'B5', 'B6', 'N3', 'U1', 'U2']; I13 = R10 + ['B7', 'B8', 'B8']
T13 = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3']
PROBE = ['B0', 'B5', 'B6', 'U1', 'U2']
print('case33bw per-day CPU s (fix, abst 1e-6):', {k: round(v, 3) for k, v in day.items()}, 'setup s/run %.1f' % SET)
for n3 in ('central', 'conservative'):
    c = classes(n3)
    rows = [('33-ii', cost(F18, 365, 5, 10, c), 47.1), ('33-iii', cost(I13, 365, 5, 10, c), 24.9), ('33-i', cost(R10, 365, 3, 10, c), 12.6),
            ('MV-mix (carried, not re-timed)', 24.0, 24.0), ('TP-1', cost(T13, 30, 3*32, 1, c), 9.6), ('TP-2 (carried)', 6.6, 6.6), ('V', 0.1, 0.1)]
    core = sum(r[1] for r in rows)
    print(f'\n[N3 {n3}: {c["N3"]:.3f} s/day]')
    for n, h, old in rows: print(f'  {n:32s} {h:6.1f}   [FR R4: {old}]')
    print(f'  {"CORE":32s} {core:6.1f}   [124.9]  cap 150: {"OK" if core <= 150 else "OVER"}')
    s1 = cost(['B2', 'N3'], 365, 3, 10, c); s2 = cost(R10, 365, 3, 10, c); s3 = cost(PROBE, 365, 3, 10, c)
    cum = core
    for n, h in (('S1 unprojected B2+N3, 33-ii, 3 draws', s1), ('S2 a_d 0.20, 33-iii, R, 3 draws', s2), ('S3 no-dither probe, 33-ii, 3 draws', s3)):
        cum += h; print(f'  {n:40s} +{h:5.1f} -> {cum:6.1f} {"" if cum <= 150 else "(over 150)"}')
    print(f'  escalation reserve (one predicted-null cell rerun with F, 3 draws): {cost(F18, 365, 3, 10, c) - cost(R10, 365, 3, 10, c):.1f}')
