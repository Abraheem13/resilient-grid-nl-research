# FR R4: core-matrix arithmetic for the ruled arm sets, using A8's measured cost classes (budget3_setupfix.txt, CPU-min per 1-yr run).
c33 = dict(plant=1.6, bank=2.2, learner=3.2, heavy=5.0, truex=2.9)
cmv = dict(plant=2.1, bank=3.9, learner=8.9, heavy=10.8, truex=19.0)
cls = {'B_nc':'plant','B0':'plant','B1':'plant','B7':'plant','B8':'plant','U1':'plant','B5':'bank','B6':'bank',
       'B2':'learner','B3':'learner','B4':'learner','B9':'heavy','B10':'heavy','N0':'heavy','N1':'heavy','N2':'heavy','N3':'heavy','U2':'truex'}
F = ['B_nc','B0','B1','B2','B3','B4','B5','B6','B7','B8','B9','B10','N0','N1','N2','N3','U1','U2']   # 18 (B8 at one latency)
R = ['B_nc','B0','B1','B2','B4','B5','B6','N3','U1','U2']                                         # 10 (A8)
def cell(arms, costs, draws, seeds=10, extra=()):
    per = sum(costs[cls[a]] for a in arms) + sum(extra); return per, per*draws*seeds/60, len(arms) + len(extra)
rows = []
rows.append(('33-ii  (A8 C2) active; F, B8 L=30 min', *cell(F, c33, 5)))
rows.append(('33-iii (A8 C1) predicted null; R + B7 + B8 L in {30 min, inf}', *cell(R + ['B7','B8','B8'], c33, 5)))
rows.append(('33-i   (A8 C3) predicted null; R (J_mix windows inside)', *cell(R, c33, 3)))
mvR = [a for a in R if a != 'U2']
u2_15 = cmv['plant'] + (cmv['truex'] - cmv['plant'])/15          # true-X refreshed every 15 ticks (A8 ladder step 2)
rows.append(('MV-mix (A8 C5) predicted null; R, U2 refreshed /15 ticks', *cell(mvR, cmv, 3, extra=(u2_15,))))
tot = 0
for name, per, h, n in rows: print('%-62s arms %2d  %.1f CPU-min per (draw,seed)  -> %5.1f CPU-h' % (name, n, per, h)); tot += h
T1 = 13*32*3*(9.0*60/1170)/60; T2 = 6*32*3*(6.2*60/540)/60
print('tuning: 32 Sobol trials x 3 tuning draws x 30 d x 1 seed: T1 %.1f + T2 %.1f CPU-h' % (T1, T2)); tot += T1 + T2 + 0.1
print('CORE TOTAL %.1f CPU-h (cap 150; A8 plan 130.0)' % tot)
s1 = cell(R, c33, 3)[1]; print('S1 a_d=0.20, 33-iii, R, 3 draws: +%.1f -> %.1f' % (s1, tot + s1))
s2 = (c33['plant']*2 + c33['bank']*2 + c33['truex'])*5*10/60*2; print('S2 no-dither probe (B0,B5,B6,U1,U2) in 33-ii and 33-iii, 5 draws: +%.1f -> %.1f' % (s2, tot + s1 + s2))
