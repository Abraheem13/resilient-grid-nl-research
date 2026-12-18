# A6 P3: matched-budget accounting for case33bw (state floats S, learned-parameter writes per simulated hour U,
# offline AC configurations O, tuning trials T). Formulas as in A6_method_specification.md section 5.
import sys
m = 6; n = 2*m; mn = m*n; sn = n*(n + 1)//2; nn = n*n; dh = 8; r = 4; T = 32
FE_S = nn + sn + nn + 4*m; FE_U = nn*60//15          # front-end F_IV: Gamma, Szz, Sphiz, buffers; Gamma rewritten every 15 min
FP_S = sn + mn + r*mn + 4 + 2*dh + dh                 # feature pipeline: fingerprint stats, P_h, exo accumulators, normaliser, key
def nl(K, C2, kw, meta, keyed):
    S = K*mn + (K*dh + K + mn + FP_S if keyed else 0) + mn + (nn + sn + mn if meta else sn + mn) + FE_S
    U = mn*60 + (60//C2)*kw*(mn + (dh if keyed else 0)) + (mn*60//C2 if meta else 0) + FE_U   # slot values (+ keys if keyed) written per chunk
    return S, U
def gp(K, Cg):
    q = K*n; return q*(q + 1)//2 + 2*m*q + K*dh + K*(K + 1)//2 + sn + mn + K + FE_S + FP_S, round((60/Cg)*(q*(q + 1)//2 + m*q)) + FE_U
def meta(da): return da*(dh + 1)*mn + da + da*(da + 1)//2 + 2 + da*mn + FE_S + FP_S, (da + da*(da + 1)//2)*60 + FE_U
def table(Nb):
    rows = {}
    rows['NOM  nominal X0 OFO'] = (m*m, 0, 1, 0)
    rows['DRP  tuned 1547-type droop'] = (5 + m, 0, 0, T)
    rows['IVR  IV-RLS (A7 regression)'] = (mn + nn + 4*m, (mn + nn)*60, 1, T)
    rows['AMU  Amuda-style RLS'] = (mn + sn + 4*m + m, (mn + sn)*60, 1, T)
    rows['MFF  two-rate RLS (M0 twin)'] = (2*(mn + sn) + 1 + FE_S, (2*(mn + sn) + 1)*60 + FE_U, Nb, T)
    rows['XU   Xu-style library id.'] = (mn*Nb + 2*Nb + 2 + FE_S, 2*60 + FE_U, Nb, T)
    rows['IMM  IMM over AC bank'] = (mn*Nb + 3*Nb + 1 + FE_S, (3*Nb + 1)*60 + FE_U, Nb, T)
    rows['LBC  labelled bank, comms'] = (mn*Nb + 2*Nb + 2 + FE_S, 2*60 + FE_U, Nb, T)
    rows['LBD  labelled bank, delay<=120'] = (mn*Nb + 2*Nb + 2 + 120 + FE_S, 2*60 + FE_U, Nb, T)
    Simm, Uimm = rows['IMM  IMM over AC bank'][:2]
    # NL-DP size: choose K so that the bank family, GP and META all fall inside +-5 % if possible (minimax relative deviation)
    best = None
    for K in range(4, 400):
        Snl = nl(K, 15, 1, True, True)[0]
        for Kg in range(2, 40):
            for da in range(2, 40):
                devs = [abs(x/Snl - 1) for x in (Simm, rows['XU   Xu-style library id.'][0], rows['LBC  labelled bank, comms'][0], gp(Kg, 15)[0], meta(da)[0])]
                if best is None or max(devs) < best[0]: best = (max(devs), K, Kg, da)
    _, K, Kg, da = best
    kw = {C2: max(1, min(K, round((Uimm - nl(K, C2, 0, True, True)[1])/((60//C2)*(mn + dh))))) for C2 in (10, 15, 20)}
    Cg = min(range(5, 121), key=lambda c: abs(gp(Kg, c)[1]/nl(K, 15, kw[15], True, True)[1] - 1))
    rows[f'GP   sparse GP (M1 twin), K={Kg}, C={Cg}'] = gp(Kg, Cg) + (Nb, T)
    rows[f'MET  meta-feat.+last layer (M2 twin), d_a={da}'] = meta(da) + (Nb, T)
    rows['M0   NL arm M0 (K=1, fit, no reset)'] = nl(1, 15, 1, False, False) + (Nb, T)
    rows['M2   NL arm M0+M2 (K=1, meta, reset)'] = nl(1, 15, 1, True, False) + (Nb, T)
    rows[f'M1   NL arm M0+M1 (K={K}, fit)'] = nl(K, 15, kw[15], False, True) + (Nb, T)
    rows[f'DP   NL design point M1+M2 (K={K}, C2=15, k_w={kw[15]})'] = nl(K, 15, kw[15], True, True) + (Nb, T)
    rows['ORB  oracle-regime bank (exempt)'] = (mn*Nb + 2*Nb, 0, Nb, 0)
    rows['TRX  true X (exempt)'] = (0, 0, 0, 0)
    Sref, Uref = rows[f'DP   NL design point M1+M2 (K={K}, C2=15, k_w={kw[15]})'][:2]
    print(f'\n=== case33bw, N_b = {Nb} declared AC configurations; m={m}, n={n}; front-end S={FE_S}, feature pipeline S={FP_S}')
    print(f'NL-DP knobs: K={K}; k_w by C2: {kw}; GP K={Kg}, chunk={Cg}; META d_a={da}')
    print(f'{"method":58s} {"S floats":>9s} {"S/S_NL":>7s} {"U writes/h":>11s} {"U/U_NL":>7s} {"O":>4s} {"T":>3s}  flags')
    for k, (S, U, O, Tt) in rows.items():
        fs = 'ok' if abs(S/Sref - 1) <= 0.05 else ('L' if S < Sref else 'H'); fu = 'ok' if abs(U/Uref - 1) <= 0.05 else ('L' if U < Uref else 'H')
        ex = ' (exempt)' if 'exempt' in k else ''
        print(f'{k:58s} {S:9d} {S/Sref:7.3f} {U:11d} {U/Uref:7.3f} {O:4d} {Tt:3d}  S:{fs} U:{fu}{ex}')
    print('M2-arm kw check (S,U) at C2=10/20:', {c: nl(K, c, kw[c], True, True) for c in (10, 20)})
table(110); table(26)
