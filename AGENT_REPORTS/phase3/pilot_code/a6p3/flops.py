# A6 P3: analytic multiply-add counts per 1-min tick (estimates; Phase 4 replaces them with measured timings). case33bw, N_b=110.
m = 6; n = 12; mn = 72; sn = 78; nn = 144; dh = 8; r = 4; Nb = 110
FE = sn + nn + nn + (2*n**3 + n**3//3)//15                      # S_zz, S_phiz, kappa=Gamma z, Gamma refresh every 15 ticks
FP = sn + mn + (n**3//3 + 2*n*n*m + r*mn + 4*dh)//15             # fingerprint EW stats, per-chunk solve+projection
c = {}
c['NOM'] = 0
c['DRP'] = 4*m
c['IVR'] = nn + n + mn + mn + 2*nn                               # Pz, phi'Pz, theta phi, theta update, P update
c['AMU'] = sn*2 + n + 2*mn + 2*sn + m*n                          # RLS (symmetric P) + PE test/perturbation (rank-1 Gram update)
c['MFF'] = 2*(2*sn + n + 2*mn) + 2*m + FE
c['XU'] = Nb*mn + 3*Nb + FE
c['IMM'] = Nb*mn + Nb*(2*m + 8) + 3*Nb + FE
c['LBC'] = mn + 4*m + FE
c['GP(K=9,C=20)'] = sn + mn + mn + ((9*n)**2 + 2*9*n*sn//n + (9*n)**3//3 + 2*m*(9*n)**2 + 9*9*dh)//20 + FE + FP
c['MET(d_a=11)'] = 11*mn + 11*11*m*2 + m*m*11 + m**3 + (11*dh*mn)//15 + FE + FP
K, kw, C2 = 90, 48, 15
fast = mn + mn + n + mn
meta_acc = 2*nn + nn + sn + mn                                   # A update (rank-1), a=A kappa, H, E
chunk = K*dh + kw*mn + n**3 + 2*nn*m + kw*(mn + dh)               # weights, readout, (I+gH)^-1, Gamma, slot+key writes
c['NL-DP'] = fast + meta_acc + chunk//C2 + FE + FP
c['NL-M0'] = fast + sn + mn + (n**3 + 2*nn*m + mn)//C2 + FE
for k, v in c.items(): print(f'{k:14s} ~{v:7d} mult-adds/tick')
print('shared OFO step ~', 2*m*m + 4*m, '; hull projection (Wolfe, warm, numpy) measured 0.19 ms median (wolfe_check.log)')
