# G2 under K2 run conditions on MV feeders (MV-rural, urban, comm): dither a_d (CRN), OU load 3 %/15 min and PV 10 %/5 min,
# R3 Q-limit, exact Wolfe projection onto the feeder's frozen q-densified hull, frozen (rho_bar, alpha_bar), droop rows, U2 projected.
import os, numpy as np
import fdr as F
from wolfe import Hull
B, BANK, X0, nX, DS = F.B, F.BANK, F.X0, F.nX, F.DS; VREF = F.VREF
VH = np.load(f'../VMV_{F.FEED}.npy')*nX
RHOB = float(os.environ['RHOBAR']); ALB = float(os.environ['ALPHABAR']); AD = float(os.environ.get('AD', '0.10'))
RHO, ALPHA = RHOB*nX**2, ALB/nX**2
H0 = Hull(VH); SB = np.array([H0.proj(B[n]['S'])[0] for n in BANK]); V0B = np.array([B[n]['v0'] for n in BANK])
DB = np.array([B[n]['D'] for n in BANK]); PB = np.array([B[n]['P'] for n in BANK]); PD0 = F.pd_of(F.GP.mean(0))
METHODS = ['nocontrol', 'droop_ref', 'droop_tight', 'B0_X0', 'cheb_centre', 'lib_ML', 'IMM', 'oracle_bank', 'delayed_bank', 'U2_proj', 'trueX_raw']
OFO = METHODS[3:]; IDM = ['lib_ML', 'IMM', 'oracle_bank', 'delayed_bank']
DROOP = {'droop_ref': (0.02, 0.08, 0.5), 'droop_tight': (0.005, 0.035, 0.5)}
LOADS_N = F.LP.shape[1]; PVIDX = np.where(F.PVM)[0]
def droop_screen():
    return {m: max(np.linalg.norm((1-g)*np.eye(6) - g*np.diag(F.QM/(ds-db))@v, 2) for v in VH) for m, (db, ds, g) in DROOP.items()}
def cheb():
    import cvxpy as cp
    X = cp.Variable((6, 6)); r = cp.Variable(); cp.Problem(cp.Minimize(r), [cp.sigma_max(B[n]['S']-X) <= r for n in BANK]).solve()
    return H0.proj(X.value)[0]
XC = None
def ou(rng, n, m, sig, tau):
    a = np.exp(-1/tau); x = np.zeros((n, m)); x[0] = sig*rng.standard_normal(m); e = sig*np.sqrt(1-a*a)*rng.standard_normal((n, m))
    for t in range(1, n): x[t] = a*x[t-1] + e[t]
    return x
def exo(day, m0, n, rl, rp):
    t = day*1440 + m0 + np.arange(n); i = np.minimum(t//15, len(F.LP)-2); f = ((t % 15)/15.0)[:, None]
    ol = 1 + ou(rl, n, LOADS_N, 0.03, 15.0); Gp = F.GP[i]*(1-f) + F.GP[i+1]*f; Gp[:, PVIDX] *= np.clip(1 + ou(rp, n, len(PVIDX), 0.10, 5.0), 0, None)
    return (F.LP[i]*(1-f) + F.LP[i+1]*f)*ol, (F.LQ[i]*(1-f) + F.LQ[i+1]*f)*ol, Gp
def run(day, m0, n, sched, ev, seed, sig_n=2e-3, latency=30, win=10, sig_r=5e-3, psw=1e-2):
    ss = np.random.SeedSequence([seed, day, m0]); rl, rp, rn, rd = [np.random.default_rng(x) for x in ss.spawn(4)]
    M = len(METHODS); K = len(BANK); mi = {m: i for i, m in enumerate(METHODS)}; oc = [mi[m] for m in OFO]; kb = {nm: k for k, nm in enumerate(BANK)}
    Lp, Lq, Gp = exo(day, m0, n, rl, rp); noise = sig_n*rn.standard_normal((n, 6)); dith = rd.uniform(-1, 1, (n, 6))*AD
    qc = np.zeros((6, M)); q = np.zeros((6, M)); Xh = np.zeros((M, 6, 6)); Hu = Hull(VH)
    buf = np.full((win, len(IDM), K), np.nan); k0 = kb[sched[0][1]]; logp = np.log(np.full(K, 1e-3)); logp[k0] = 0; logp -= np.log(np.exp(logp).sum())
    prior_k = k0; cur = None; Vw = None; t_ch = 0
    out = dict(Jt=np.zeros((n, M)), VMt=np.zeros((n, M), bool), VIt=np.zeros((n, M)), dU2=np.zeros(n), idacc=0.0, nonfinite=0, sat=np.zeros(M))
    for t in range(n):
        c = [cc for (mm, cc) in sorted(sched) if mm <= t][-1]
        if c != cur: cur = c; b = B[c]; t_ch = t; Vw = None
        gp = Gp[t]; pd = np.array([gp[x].sum() for x in DS]); qmax = np.minimum(F.QM, np.sqrt(np.maximum(F.SN**2-pd**2, 0)))
        q[:, oc] = np.clip(qc[:, oc] + (dith[t]*qmax)[:, None], -qmax[:, None], qmax[:, None]); q[:, 1:3] = np.clip(qc[:, 1:3], -qmax[:, None], qmax[:, None]); q[:, 0] = 0
        S = np.repeat(F.Svec(b, Lp[t], Lq[t], gp)[:, None], M, 1); S[b['dbus']] += 1j*q/b['base']
        Vn = F.solve(b, S, Vw); Vw = Vn; Vm = np.abs(Vn); vi = Vm[b['dbus']]
        out['Jt'][t] = 0.5*((vi-VREF)**2).sum(0) + 0.5*RHO*(q**2).sum(0)
        v = np.maximum(0, np.abs(Vm-1)-0.05); out['VMt'][t] = v.max(0) > 0; out['VIt'][t] = v.sum(0)
        meas = vi + noise[t][:, None]
        Xh[mi['B0_X0']] = X0; Xh[mi['cheb_centre']] = XC
        Xt = F.sens(b, Vn[:, mi['U2_proj']]); P_ = Hu.proj(Xt)[0]; Xh[mi['U2_proj']] = P_; Xh[mi['trueX_raw']] = Xt; out['dU2'][t] = np.linalg.norm(Xt-P_, 2)/nX
        cols = [mi[m] for m in IDM]
        y = meas[None, :, cols] - V0B[:, :, None] - np.einsum('kij,jm->kim', SB, q[:, cols]) - np.einsum('kij,j->ki', DB, pd-PD0)[:, :, None]
        r2 = (np.einsum('kij,kjm->kim', PB, y)**2).mean(1).T
        buf = np.roll(buf, 1, 0); buf[0] = r2; R = np.nanmean(buf, 0)
        kk = R[0].argmin(); Xh[mi['lib_ML']] = SB[kk]
        if t >= ev: out['idacc'] += (BANK[kk] == cur)/(n-ev)
        pr = np.exp(logp-logp.max()); pr /= pr.sum(); pr = (1-psw)*pr + psw/K
        logp = np.log(pr) - r2[1]/(2*sig_r**2); logp -= logp.max(); w = np.exp(logp); w /= w.sum(); logp = np.log(w+1e-300)
        Xh[mi['IMM']] = np.einsum('k,kij->ij', w, SB)
        kt = kb[cur]; Xh[mi['oracle_bank']] = SB[kt]
        kd = kt if (t-t_ch >= latency or t_ch == 0) else prior_k; Xh[mi['delayed_bank']] = SB[kd]
        if t-t_ch >= latency: prior_k = kt
        g = np.einsum('mji,jm->im', Xh[oc], meas[:, oc]-VREF) + RHO*qc[:, oc]
        qc[:, oc] = np.clip(qc[:, oc] - ALPHA*g, -qmax[:, None], qmax[:, None])
        for m, (db, ds, gm) in DROOP.items():
            dv = meas[:, mi[m]] - VREF; f = np.where(np.abs(dv) <= db, 0, -np.sign(dv)*np.minimum(1, (np.abs(dv)-db)/(ds-db)))*qmax
            qc[:, mi[m]] += gm*(f - qc[:, mi[m]])
        out['sat'] += (np.abs(q) >= qmax[:, None]-1e-12).mean(0)/n
        if not np.all(np.isfinite(qc)): out['nonfinite'] += 1
    return out
