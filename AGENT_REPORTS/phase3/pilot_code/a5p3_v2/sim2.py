# G2 re-run under the K2 run conditions (FR interim rulings R3/R5; A6 §2.2): case33bw, AC truth, 1-min SIL loop.
# Changes vs sim.py: A7 profile layout (aggregate load shape, one aggregate PV shape, peak PV/peak load 1.05); OU load 3 %/15 min and
# PV 10 %/5 min; dither U(+-a_d Qmax) in every OFO arm (same realisation, CRN); exact Wolfe projection onto the frozen hull H
# (C612 + X0); frozen certificate (rho, alpha); U2 = projected true X; droop (B1) rows; held-out-library (HO) identifier columns;
# reconnect delay applied at the event minute (fixes the sim.py offset bug).
import numpy as np, json, os
from f33 import *
from wolfe import Hull
import sim as SM
PA = np.load('../prof_a7.npz'); LM, PM = PA['lm'], PA['pm']
SB, AL, NAMES = SM.SB, SM.AL, SM.NAMES; BANK, F2, F3, CFG, ZB_ = SM.BANK, SM.F2, SM.F3, SM.CFG, SM.ZB_
PV_MW = 0.65; S_MVA = 1.1*PV_MW; QCAP = 0.44*S_MVA/BASE
# --- X0 = AC, base topology, annual-mean snapshot (FR R3)
X0 = sens(ZB_['T0 base'], (PL*LM.mean()+1j*QL*LM.mean()).astype(complex) - np.isin(np.arange(32), II)*PV_MW*PM.mean()/BASE); N0 = np.linalg.norm(X0, 2)
VH = np.vstack([np.load('../VC612.npy'), (X0/N0)[None]])*N0          # frozen hull vertices, 10-MVA pu
RHOB = float(os.environ.get('RHOBAR', '0.15')); ALB = float(os.environ.get('ALPHABAR', '0.1'))
RHO, ALPHA = RHOB*N0**2, ALB/N0**2; AD = float(os.environ.get('AD', '0.10'))
H0 = Hull(VH)
PSB = np.zeros_like(SB)
for k in range(len(NAMES)):
    if NAMES[k] in BANK:
        for a in range(len(AL)): PSB[k, a] = H0.proj(SB[k, a])[0]
HO_SEED = 20261222
def ho_set(seed=HO_SEED):
    """seeded stratified 7-of-28: strata = quartiles of spectral distance of S_k(alpha=1) from base (7 configs each); 2,2,2,1 drawn."""
    a1 = list(AL).index(1.0); d = np.array([np.linalg.norm(SB[NAMES.index(c), a1]-SB[0, a1], 2) for c in F3]); o = np.argsort(d)
    rng = np.random.default_rng(seed); take = [2, 2, 2, 1]; rng.shuffle(take); out = []
    for s in range(4): out += [F3[i] for i in rng.choice(o[7*s:7*s+7], take[s], replace=False)]
    return sorted(out)
HO = ho_set()
METHODS = ['nocontrol', 'droop_ref', 'droop_tight', 'B0_X0', 'cheb_centre', 'lib_ML', 'IMM', 'oracle_bank', 'delayed_bank',
           'lib_ML_HO', 'IMM_HO', 'U2_proj', 'trueX_raw']
OFO = METHODS[3:]; IDM = ['lib_ML', 'IMM', 'oracle_bank', 'delayed_bank', 'lib_ML_HO', 'IMM_HO']
DROOP = {'droop_ref': (0.02, 0.08, 0.5), 'droop_tight': (0.005, 0.035, 0.5)}     # (delta_db, delta_s, gamma_r); A7 curve; illustrative
def droop_screen():
    out = {}
    for m, (db, ds, g) in DROOP.items():
        k = QCAP/(ds-db); out[m] = max(np.linalg.norm((1-g)*np.eye(6) - g*k*v, 2) for v in VH)
    return out
def cheb(names):
    import cvxpy as cp
    V = [SB[NAMES.index(n), a] for n in names for a in range(len(AL))]
    X = cp.Variable((6, 6)); r = cp.Variable(); cp.Problem(cp.Minimize(r), [cp.sigma_max(v-X) <= r for v in V]).solve()
    return H0.proj(X.value)[0]
def ou(rng, n, m, sig, tau):
    a = np.exp(-1/tau); x = np.zeros((m, n)); x[:, 0] = sig*rng.standard_normal(m)
    e = sig*np.sqrt(1-a*a)*rng.standard_normal((m, n))
    for t in range(1, n): x[:, t] = a*x[:, t-1] + e[:, t]
    return x
def exo(day, m0, n, rng_l, rng_p):
    t = day*1440 + m0 + np.arange(n); i = np.minimum(t//15, len(LM)-2); f = (t % 15)/15.0
    lm = LM[i]*(1-f) + LM[i+1]*f; pm = PM[i]*(1-f) + PM[i+1]*f
    L = lm[None, :]*(1 + ou(rng_l, n, 32, 0.03, 15.0)); P = np.clip(pm[None, :]*(1 + ou(rng_p, n, 6, 0.10, 5.0)), 0, 1.1)*PV_MW/BASE
    return PL[:, None]*L, QL[:, None]*L, np.minimum(P, S_MVA/BASE)
def run(day, m0, n, schedule, bank, seed, Xc, ev, reconnect=(), sig_n=2e-3, latency=30, win=10, sig_r=5e-3, pswitch=1e-2, ho=True):
    ss = np.random.SeedSequence([seed, day, m0]); rl, rp, rn, rd = [np.random.default_rng(s) for s in ss.spawn(4)]
    M = len(METHODS); mi = {m: i for i, m in enumerate(METHODS)}; K = len(bank); A = len(AL); oc = [mi[m] for m in OFO]
    pl, ql, pv = exo(day, m0, n, rl, rp); noise = sig_n*rn.standard_normal((n, 6)); dith = rd.uniform(-1, 1, (n, 6))*AD
    kb = {nm: k for k, nm in enumerate(bank)}; Sb = np.array([PSB[NAMES.index(nm)] for nm in bank]); Zb = [ZB_[nm] for nm in bank]
    mask_ho = np.array([(nm in HO) and ho for nm in bank])
    qc = np.zeros((6, M)); q = np.zeros((6, M)); Xh = np.zeros((M, 6, 6)); Hu = Hull(VH); Hb = Hull(VH)
    buf = np.full((win, len(IDM), K, A), np.nan); k0 = kb[schedule[0][1]]
    logp = {j: np.log(np.full(K, 1e-3)) for j in (1, 5)}
    for j in (1, 5): logp[j][k0] = 0; logp[j] -= np.log(np.exp(logp[j]).sum())
    out = dict(Jt=np.zeros((n, M)), VMt=np.zeros((n, M), bool), VIt=np.zeros((n, M)), dout_U2=np.zeros(n), dout_B0=np.zeros(n),
               idacc=0.0, idacc_ho=0.0, nonfinite=0, sat=np.zeros(M))
    sch = sorted(schedule); Vw = None; ztrue = None; t_change = 0; prior_k = k0
    for t in range(n):
        cur = [c for (m, c) in sch if m <= t][-1]
        if cur != ztrue: ztrue = cur; Zt = ZB_[cur]; t_change = t; Vw = None
        pvt = pv[:, t].copy(); qmax = np.minimum(QCAP, np.sqrt(np.maximum((S_MVA/BASE)**2-pvt**2, 0)))
        if t == ev:
            for i in reconnect: qc[i] = 0
        off = [i for i in reconnect if ev <= t < ev+5]; pvt[off] = 0
        # applied q: OFO arms add the common dither; droop/no-control none; reconnecting DERs at 0
        q[:, oc] = np.clip(qc[:, oc] + (dith[t]*qmax)[:, None], -qmax[:, None], qmax[:, None])
        q[:, 1:3] = np.clip(qc[:, 1:3], -qmax[:, None], qmax[:, None]); q[:, 0] = 0; q[off] = 0
        s = np.repeat((pl[:, t]+1j*ql[:, t])[:, None], M, 1).astype(complex); s[II] -= pvt[:, None] + 1j*q
        Vw = pf(Zt, s, Vw); Vm = np.abs(Vw); vi = Vm[II]; dev = vi-1
        out['Jt'][t] = 0.5*(dev**2).sum(0) + 0.5*RHO*(q**2).sum(0)
        v_ = np.maximum(0, np.abs(Vm-1)-0.05); out['VMt'][t] = v_.max(0) > 0; out['VIt'][t] = v_.sum(0)
        meas = vi + noise[t][:, None]
        # --- estimates (projected onto H)
        Xh[mi['B0_X0']] = X0; Xh[mi['cheb_centre']] = Xc
        Xt = sens(Zt, s[:, mi['U2_proj']]); P_, _, _ = Hu.proj(Xt); Xh[mi['U2_proj']] = P_; Xh[mi['trueX_raw']] = Xt
        out['dout_U2'][t] = np.linalg.norm(Xt-P_, 2)/N0
        if t % 5 == 0: Xb = sens(Zt, s[:, mi['B0_X0']]); out['dout_B0'][t] = np.linalg.norm(Xb-Hb.proj(Xb)[0], 2)/N0
        cols = [mi[m] for m in IDM]; r2 = np.zeros((len(IDM), K, A))
        base_s = np.kron(AL, PL+1j*QL).reshape(A, -1).T
        for k in range(K):
            sk = base_s[:, :, None].repeat(len(IDM), 2).astype(complex); sk[II] -= (pvt[:, None] + 1j*q[:, cols])[:, None, :]
            Vk = np.abs(pf(Zb[k], sk.reshape(32, -1))).reshape(32, A, len(IDM))[II]
            r2[:, k, :] = ((Vk - meas[:, cols][:, None, :])**2).mean(0).T
        buf = np.roll(buf, 1, 0); buf[0] = r2; R = np.nanmean(buf, 0)
        for j, name, msk in ((0, 'lib_ML', False), (4, 'lib_ML_HO', True)):
            Rj = R[j].copy()
            if msk: Rj[mask_ho] = np.inf
            kk, aa = np.unravel_index(np.argmin(Rj), Rj.shape); Xh[mi[name]] = Sb[kk, aa]
            if t >= ev: out['idacc_ho' if msk else 'idacc'] += (bank[kk] == cur)/(n-ev)
        for j, name, msk in ((1, 'IMM', False), (5, 'IMM_HO', True)):
            ab = R[j].argmin(1); ll = -r2[j].min(1)/(2*sig_r**2); lp = logp[j]
            if msk: ll = np.where(mask_ho, -np.inf, ll)
            pr = np.exp(lp-lp.max()); pr /= pr.sum(); pr = (1-pswitch)*pr + pswitch/K
            if msk: pr = np.where(mask_ho, 0, pr); pr /= pr.sum()
            with np.errstate(divide='ignore'): lp = np.log(pr) + ll
            lp -= lp.max(); w = np.exp(lp); w /= w.sum(); logp[j] = np.log(w+1e-300)
            Xh[mi[name]] = np.einsum('k,kij->ij', w, Sb[np.arange(K), ab])
        kt = kb[cur]; Xh[mi['oracle_bank']] = Sb[kt, R[2][kt].argmin()]
        kd = kt if t-t_change >= latency or t_change == 0 else prior_k; Xh[mi['delayed_bank']] = Sb[kd, R[3][kd].argmin()]
        if t-t_change >= latency: prior_k = kt
        # --- fixed certified OFO (gradient on the set-point qc, A6 §2.2), droop rows
        g = np.einsum('mji,jm->im', Xh[oc], meas[:, oc]-1) + RHO*qc[:, oc]
        qc[:, oc] = np.clip(qc[:, oc] - ALPHA*g, -qmax[:, None], qmax[:, None])
        for m, (db, ds, gm) in DROOP.items():
            v = meas[:, mi[m]] - 1; f = np.where(np.abs(v) <= db, 0, -np.sign(v)*np.minimum(1, (np.abs(v)-db)/(ds-db)))*qmax
            qc[:, mi[m]] = qc[:, mi[m]] + gm*(f - qc[:, mi[m]])
        qc[off] = 0
        out['sat'] += (np.abs(q) >= qmax[:, None]-1e-12).mean(0)/n
        if not np.all(np.isfinite(qc)): out['nonfinite'] += 1
    return out
