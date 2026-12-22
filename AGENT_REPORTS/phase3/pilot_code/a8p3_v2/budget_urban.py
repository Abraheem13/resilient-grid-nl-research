# TIMING-ONLY budget for urban-ii under D-016 (5 draws x 10 seeds x 11 arms = R + B7, 6-month episode, TP-3 32 trials),
# plus a case33bw re-costing under the exact Wolfe projection. Inputs: measured CPU s/simulated day from urban7d.jsonl, b6.jsonl.
import json, sys
M = {}
for f in ('urban7d.jsonl', 'b6.jsonl'):
    for l in open(f):
        o = json.loads(l)
        if 'arm' in o: M[(o['feeder'], o['arm'], o.get('memb_lever', False))] = o
def d(feeder, arm, memb=False): return M[(feeder, arm, memb)]['cpu_loop_s_per_day']
SETUP = {f: max(o['cpu_build_s'] + o['cpu_setup_s'] for k, o in M.items() if k[0] == f) for f in ('urban', 'case33bw')}
def classes(f, memb=False, n3='central'):
    b0 = d(f, 'B0'); proj0 = M[(f, 'B0', False)]['cpu_proj_s']/M[(f, 'B0', False)]['days']
    c = dict(B_nc=b0 - proj0, B1=b0 - proj0,                      # no OFO, no projection [ANALYSIS: B0 minus its projection time]
             B0=b0, B5=b0, B7=b0, B8=b0, U1=b0,                    # OFO on a fixed vertex / library member [B0 MEASURED; others ANALYSIS]
             B2=d(f, 'B2'), B3=d(f, 'B2'), B4=d(f, 'B2'),          # projected RLS learners [B2 MEASURED]
             B6=d(f, 'B6', memb), U2=d(f, 'U2'), U2_15=d(f, 'U2_15') if (f, 'U2_15', False) in M else None)
    heavy = d(f, 'B2') + 0.30 if n3 == 'central' else max(d(f, 'B2') + 0.30, d(f, 'B6', False))   # conservative: N3 estimates hull-interior like IMM under plain Wolfe
    for a in ('B9', 'B10', 'N0', 'N1', 'N2', 'N3'): c[a] = heavy
    return c
def cost(f, arms, days, draws, seeds, c):            # CPU-h
    return sum(c[a]*days + SETUP[f] for a in arms)*draws*seeds/3600
R11 = ['B_nc', 'B0', 'B1', 'B2', 'B4', 'B5', 'B6', 'N3', 'U1', 'U2', 'B7']
TUN = ['B1', 'B2', 'B4', 'B5', 'B6', 'N3']                   # 6 tuned arms of R (A1 v2 A6.4)
print('setup per run (CPU s, pilot incl. vertex build):', {k: round(v, 1) for k, v in SETUP.items()})
for memb in (False, True):
    for n3 in ('central', 'conservative'):
        c = classes('urban', memb, n3); lab = f"Wolfe on every arm{' + membership-by-weights lever for B6' if memb else ''}; N3 {n3}"
        tp3 = cost('urban', TUN, 30, 3*32, 1, c)
        def tot(draws, u215):
            arms = [a if not (a == 'U2' and u215) else 'U2_15' for a in R11]
            return cost('urban', arms, 182, draws, 10, c) + tp3
        print(f"\n[{lab}]  per-day CPU s: " + ', '.join(f"{a} {c[a]:.2f}" for a in R11))
        print(f"  TP-3 tuning (6 arms x 32 trials x 3 tuning draws x 30 d): {tp3:.1f} CPU-h")
        for name, dr, u in [('D-016 design: 5 draws x 10 seeds x 11 arms, 6 months, U2 every tick', 5, False),
                            ('step 1: U2 every 15 ticks', 5, True), ('step 2: + 3 draws', 3, True)]:
            t = tot(dr, u); print(f"  {name:72s} {t:6.1f} CPU-h incl. tuning  {'<= 70 OK' if t <= 70 else '> 70'}")
        print(f"  (for A8 task 1: 3 draws x 10 seeds x 11 arms, 6 months, U2 every tick: {tot(3, False):.1f}; 12 months, 3/5 draws: "
              f"{cost('urban', R11, 365, 3, 10, c) + tp3:.1f} / {cost('urban', R11, 365, 5, 10, c) + tp3:.1f})")
# case33bw core cells re-costed with Wolfe classes (MV-mix and TP-2 not re-costed: MV-rural hull not frozen, SLOT-A5-7)
F18 = ['B_nc', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3', 'U1', 'U2']
R10 = R11[:-1]; I13 = R10 + ['B7', 'B8', 'B8']
T13 = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B8', 'B9', 'B10', 'N0', 'N1', 'N2', 'N3']
print('\ncase33bw cells under exact Wolfe (FR R4 values with FISTA-proxy classes in brackets):')
for memb in (False, True):
    c = classes('case33bw', memb); s = 0
    rows = [('33-ii', F18, 5, 47.1), ('33-iii', I13, 5, 24.9), ('33-i', R10, 3, 12.6)]
    out = []
    for n, arms, dr, old in rows:
        h = cost('case33bw', arms, 365, dr, 10, c); s += h; out.append(f"{n} {h:.1f} [{old}]")
    tp1 = cost('case33bw', T13, 30, 3*32, 1, c); s += tp1
    print(f"  {'with B6 lever' if memb else 'Wolfe on every arm'}: " + '; '.join(out) + f"; TP-1 {tp1:.1f} [9.6]; case33bw subtotal {s:.1f} [94.2]"
          f" -> core {s + 24.0 + 6.6 + 0.1:.1f} [124.9] if MV-mix/TP-2 unchanged")
    print('   per-day CPU s: ' + ', '.join(f"{a} {c[a]:.2f}" for a in ['B_nc', 'B0', 'B2', 'B6', 'N3', 'U2']))
