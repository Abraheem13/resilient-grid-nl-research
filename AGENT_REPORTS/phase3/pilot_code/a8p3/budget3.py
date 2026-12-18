# Core run-matrix CPU-h budget v3 (final proposal). Cost classes from measured per-day loop costs (timing_summary.txt):
#  plant   : no learner, no projection (no-control, nominal X0, droop, oracle bank, labelled banks)        [MEASURED 365 d case33bw; 1 d MV-rural]
#  bank    : Xu-library identifier, IMM (convex combination of bank members => inside the hull, projection is identity)
#            = plant + bank update  [MEASURED IMM update 0.06 s/d, 38 members, case33bw; MV-rural allowance 0.30 s/d = ANALYSIS]
#  learner : projected RLS-type learners (IV-RLS, Amuda-RLS, MFF-RLS)  [MEASURED IV-RLS + numba hull projection every tick, 365 d / 3 d]
#  heavy   : projected learners with heavier updates (sparse GP, meta-features, NL arms) = learner + 0.30 s/d allowance [GP proxy measured +0.16 s/d]
#  truex   : true-X OFO, exact AC Jacobian every tick [MEASURED 1 d]
COST = {'case33bw': dict(plant=0.232, bank=0.332, learner=0.492, heavy=0.792, truex=0.44),
        'mvrural':  dict(plant=0.31,  bank=0.61,  learner=1.44,  heavy=1.74,  truex=3.09)}
import os; SETUP_S = float(os.environ.get("SETUP_S", "20.0"))   # per method-run [MEASURED 19.7-21.4 s for a 1-yr pilot episode; 9.3 s of it is a removable per-tick list comprehension]
CLS = dict(B_nc='plant', B0_nominal='plant', B1_droop='plant', U1_oracle='plant', B7_lab_comms='plant', B8_lab_delay='plant',
           B5_xulib='bank', B6_imm='bank', B2_ivrls='learner', B3_amuda='learner', B4_mff='learner',
           B9_sgp='heavy', B10_meta='heavy', N0='heavy', N1='heavy', N2='heavy', N3_full='heavy', U2_truex='truex')
R = ['B_nc', 'B0_nominal', 'B1_droop', 'B2_ivrls', 'B4_mff', 'B5_xulib', 'B6_imm', 'N3_full', 'U1_oracle', 'U2_truex']   # reduced set (10)
FULL = R + ['B3_amuda', 'B7_lab_comms', 'B8_lab_delay', 'B9_sgp', 'B10_meta', 'N0', 'N1', 'N2']                         # 18 = 17 Tier-1/NL + no-control
FULL_iii = FULL + ['B8_lab_delay', 'B8_lab_delay']                                                                        # B8 at L in {30 min, 2 h, inf} (20)
def run_min(f, m, days): return (COST[f][CLS[m]]*days + SETUP_S)/60
def cell(f, ms, days=365, seeds=10, draws=3): return sum(run_min(f, m, days) for m in ms)*seeds*draws/60
def tuning(f, ms, trials=30, draws=3, seeds=1, days=30):
    tun = [m for m in dict.fromkeys(ms) if m not in ('B_nc', 'B0_nominal', 'U1_oracle', 'U2_truex', 'B7_lab_comms')]
    return sum(run_min(f, m, days) for m in tun)*trials*draws*seeds/60, len(tun)
CORE = [('C1', 'case33bw', '(iii) post-fault restoration, lambda_ev = 12/yr, D_r = 2 h [OPTIONAL pending FR KR-1 ruling]', FULL_iii),
        ('C2', 'case33bw', '(ii) declared tie-switch topologies T1-T5', FULL),
        ('C3', 'case33bw', '(i) recurring load/PV, base topology [predicted null]', R),
        ('C4', 'case33bw', '(iv) continuous/mixture [predicted null, FR X3; definition pending A1/A6]', R),
        ('C5', 'mvrural', 'MV-rural x2, one combined year: (i) background + (ii) switches + (iii) events [predicted null]', R)]
tot = 0; nrun = 0; out = []
out.append('%-3s %-9s %-98s %3s %5s %6s' % ('id', 'feeder', 'cell (1-yr episodes, 1-min ticks, 10 seeds x 3 draws)', 'n_m', 'runs', 'CPU-h'))
for cid, f, c, ms in CORE:
    h = cell(f, ms); tot += h; nrun += len(ms)*30; out.append('%-3s %-9s %-98s %3d %5d %6.1f' % (cid, f, c, len(ms), len(ms)*30, h))
t1, n1 = tuning('case33bw', FULL_iii); t2, n2 = tuning('mvrural', R)
out.append('T1  tuning case33bw: %d tunable arms x 30 trials x 3 tuning draws x 30 d (event-dense) (disjoint draws): %.1f CPU-h' % (n1, t1))
out.append('T2  tuning MV-rural: %d tunable arms x 30 trials x 3 tuning draws x 30 d (event-dense): %.1f CPU-h' % (n2, t2))
out.append('V   AC validation suite + determinism/golden-hash tests: 0.1 CPU-h')
core = tot + t1 + t2 + 0.1
out.append('CORE TOTAL: %.1f CPU-h; %d one-year method-runs + %d tuning runs' % (core, nrun, (n1*90 + n2*90)))
out.append('CORE without C1 (FR drops family (iii) under KR-1): %.1f CPU-h' % (core - cell('case33bw', FULL_iii) - 0))
out.append('--- secondary items (run only in this order while the total stays <= 150 CPU-h) ---')
PROBE = ['B0_nominal', 'B5_xulib', 'B6_imm', 'U1_oracle', 'U2_truex']
S = [('S1', 'no-dither probe-cost run (B0,B5,B6,U1,U2) in C1 and C2 (A1 A8.3)', 2*cell('case33bw', PROBE)),
     ('S2', 'a_d = 0.20 secondary, C1, reduced set R (A1 A4.3)', cell('case33bw', R)),
     ('S3', 'lambda_ev in {4, 24}/yr, C1, reduced set R, 10 seeds x 1 draw', 2*cell('case33bw', R, draws=1)),
     ('S4', 'D_r = 24 h, C1, reduced set R, 10 seeds x 1 draw', cell('case33bw', R, draws=1)),
     ('S5', 'escalation contingency: one predicted-null cell rerun with the full set (pre-registered trigger)', cell('case33bw', FULL) - cell('case33bw', R)),
     ('S6', 'MV-rural x3 sensitivity row, reduced set R, 10 seeds x 1 draw', cell('mvrural', R, draws=1)),
     ('S7', 'five evaluation draws instead of three, C1+C2 only', (cell('case33bw', FULL_iii) + cell('case33bw', FULL))*2/3)]
run = core
for sid, txt, h in S:
    run += h; out.append('%-3s %-95s +%5.1f -> cumulative %6.1f %s' % (sid, txt, h, run, '' if run <= 150 else '(exceeds 150)'))
out.append('per one-year method-run: case33bw plant %.1f / bank %.1f / learner %.1f / heavy %.1f / true-X %.1f CPU-min' % tuple(run_min('case33bw', m, 365) for m in ['B0_nominal', 'B5_xulib', 'B2_ivrls', 'N3_full', 'U2_truex']))
out.append('per one-year method-run: MV-rural plant %.1f / bank %.1f / learner %.1f / heavy %.1f / true-X %.1f CPU-min' % tuple(run_min('mvrural', m, 365) for m in ['B0_nominal', 'B5_xulib', 'B2_ivrls', 'N3_full', 'U2_truex']))
print('\n'.join(out))
