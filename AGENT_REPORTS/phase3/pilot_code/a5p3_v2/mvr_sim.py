# MV-rural closed-loop SIL pilot for G2 (same definitions as case33bw sim.py; A7 families; A7 g1lib feeder).
import sys, os, pickle, time, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
from g1lib import sb_mv
TAG = os.environ.get('MVR', 'x2'); VREF = float(os.environ.get('VREF', '1.0'))
L = pickle.load(open(f'../mvr_{TAG}.pkl', 'rb')); B, X0 = L['B'], L['X0']; s = L['s']; nX = np.linalg.norm(X0, 2)
d = sb_mv(); LP, LQ, GP = d['Lp'], d['Lq'], d['Gp']*np.where(L['pvmask'], s, 1.0)
DS = L['der_sgen']; SN = L['der_sn']*1.1; QM = L['qmax']
RHO = 0.1*nX**2; EPS = 0.1/nX**2
NAMES = list(B); BANK = NAMES
METHODS = ['nocontrol', 'nominal_AC', 'cheb_centre', 'lib_ML', 'IMM', 'oracle_bank', 'delayed_bank', 'true_X']; IDM = METHODS[3:7]
Gp0 = d['Gp'].mean(0)*np.where(L['pvmask'], s, 1.0); PD0 = np.array([Gp0[x].sum() for x in DS])
def exo(day, m0, n):
    t = day*1440 + m0 + np.arange(n); i = np.minimum(t//15, len(LP)-2); f = ((t % 15)/15.0)[:, None]
    return LP[i]*(1-f)+LP[i+1]*f, LQ[i]*(1-f)+LQ[i+1]*f, GP[i]*(1-f)+GP[i+1]*f
def Svec(b, Lp, Lq, Gp):
    S = np.zeros(len(b['nr']), complex)
    np.add.at(S, b['lbus'], -(Lp+1j*Lq)*b['inload']/b['base']); np.add.at(S, b['gbus'], Gp*b['insg']/b['base']); return S
def sens(b, Vn):
    n = b['n']; nr = b['nr']; Y = b['Y']; V = np.empty(n, complex); V[nr] = Vn; V[b['ref']] = b['Vs']
    Ib = Y@V; dV = np.diag(V); dVn = np.diag(V/np.abs(V))
    a = dV@np.conj(Y@dVn) + np.conj(np.diag(Ib))@dVn; g = 1j*dV@np.conj(np.diag(Ib) - Y@dV)
    J = np.block([[g[np.ix_(nr, nr)].real, a[np.ix_(nr, nr)].real], [g[np.ix_(nr, nr)].imag, a[np.ix_(nr, nr)].imag]])
    m = len(nr); r = np.zeros((2*m, 6))
    for c, k in enumerate(b['dbus']): r[m+k, c] = 1.0/b['base']
    return np.linalg.solve(J, r)[m:][b['dbus']]
def cheb_centre():
    import cvxpy as cp
    X = cp.Variable((6, 6)); r = cp.Variable(); cp.Problem(cp.Minimize(r), [cp.sigma_max(B[n]['S']-X) <= r for n in BANK]).solve()
    return X.value, r.value/nX
XC = None
SB = np.array([B[n]['S'] for n in BANK]); V0B = np.array([B[n]['v0'] for n in BANK]); DB = np.array([B[n]['D'] for n in BANK]); PB = np.array([B[n]['P'] for n in BANK])
def run(day, m0, n, sched, rec=(), sig_n=2e-3, seed=0, latency=30, win=10, sig_r=5e-3, psw=1e-2):
    rng = np.random.default_rng(seed); M = len(METHODS); K = len(BANK); mi = {m: i for i, m in enumerate(METHODS)}
    Lp, Lq, Gp = exo(day, m0, n); q = np.zeros((6, M)); kb = {nm: k for k, nm in enumerate(BANK)}
    buf = np.full((win, len(IDM), K), np.nan); logp = np.log(np.full(K, 1e-3)); logp[kb[sched[0][1]]] = 0; logp -= np.log(np.exp(logp).sum())
    prior_k = kb[sched[0][1]]; cur = None; Vw = None; Xh = np.zeros((M, 6, 6)); t_ch = 0
    out = dict(Jt=np.zeros((n, M)), VMt=np.zeros((n, M), bool), VIt=np.zeros((n, M)), idacc=0.0, unstable=np.zeros(M), sat=np.zeros(M))
    for t in range(n):
        c = [cc for (mm, cc) in sorted(sched) if mm <= t][-1]
        if c != cur: cur = c; b = B[c]; t_ch = t; Vw = None
        gp = Gp[t].copy()
        if t-t_ch < 5 and t_ch > 0:
            for i in b['lost']: gp[DS[L['der'].index(i)]] = 0; q[L['der'].index(i)] = 0
        pd = np.array([gp[x].sum() for x in DS]); qmax = np.minimum(QM, np.sqrt(np.maximum(SN**2-pd**2, 0)))
        if t-t_ch < 5 and t_ch > 0:
            for i in b['lost']: qmax[L['der'].index(i)] = 0
        q[:, 0] = 0
        S = np.repeat(Svec(b, Lp[t], Lq[t], gp)[:, None], M, 1); S[b['dbus']] += 1j*q/b['base']
        V = np.repeat(b['Vnl'][:, None], M, 1) if Vw is None else Vw
        for _ in range(200):
            Vn = b['Vnl'][:, None] + b['Z']@np.conj(S/V)
            if np.max(np.abs(Vn-V)) < 1e-11: break
            V = Vn
        Vw = Vn; Vm = np.abs(Vn); vi = Vm[b['dbus']]
        out['Jt'][t] = 0.5*((vi-VREF)**2).sum(0) + 0.5*RHO*(q**2).sum(0)
        v = np.maximum(0, np.abs(Vm-1)-0.05); out['VMt'][t] = v.max(0) > 0; out['VIt'][t] = v.sum(0)
        meas = vi + sig_n*rng.standard_normal(6)[:, None]
        Xh[mi['nominal_AC']] = X0; Xh[mi['cheb_centre']] = XC; Xh[mi['true_X']] = sens(b, Vn[:, mi['true_X']])
        cols = [mi[m] for m in IDM]
        y = meas[None, :, cols] - V0B[:, :, None] - np.einsum('kij,jm->kim', SB, q[:, cols]) - np.einsum('kij,j->ki', DB, pd-PD0)[:, :, None]
        r2 = (np.einsum('kij,kjm->kim', PB, y)**2).mean(1).T            # (nid,K)
        buf = np.roll(buf, 1, 0); buf[0] = r2; R = np.nanmean(buf, 0)
        kk = R[0].argmin(); Xh[mi['lib_ML']] = SB[kk]
        if t >= sched[-1][0]: out['idacc'] += (BANK[kk] == cur)/(n-sched[-1][0])
        pr = np.exp(logp-logp.max()); pr /= pr.sum(); pr = (1-psw)*pr + psw/K
        logp = np.log(pr) - r2[1]/(2*sig_r**2); logp -= logp.max(); w = np.exp(logp); w /= w.sum(); logp = np.log(w+1e-300)
        Xh[mi['IMM']] = np.einsum('k,kij->ij', w, SB)
        kt = kb[cur]; Xh[mi['oracle_bank']] = SB[kt]
        kd = kt if (t-t_ch >= latency or t_ch == 0) else prior_k; Xh[mi['delayed_bank']] = SB[kd]
        if t-t_ch >= latency: prior_k = kt
        g = np.einsum('mji,jm->im', Xh, meas-VREF) + RHO*q
        qn = q-EPS*g; q = np.clip(qn, -qmax[:, None], qmax[:, None]); out['sat'] += (np.abs(qn) > qmax[:, None]).mean(0)/n; q[:, 0] = 0
        if not np.all(np.isfinite(q)): out['unstable'] += 1
    return out
