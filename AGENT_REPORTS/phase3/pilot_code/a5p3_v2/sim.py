# Quasi-static closed-loop SIL pilot for the G2 value gate (case33bw, AC truth, 1-min control period).
import numpy as np, json
from f33 import *
P = np.load('../prof.npz'); LN, PVN = P['Ln'], P['PVn']
LIB = np.load('lib.npz'); SB, AL, NAMES = LIB['S'], LIB['AL'], list(LIB['names']); X0L, XAC = LIB['X0L'], LIB['XAC']
CFG = {n: frozenset(v) for n, v in json.load(open('cfgs.json')).items()}
F3 = [NAMES[k] for k in np.load('fam3_90.npy')]; F2 = [n for n in NAMES if n.startswith('T')]
BANK = F2 + F3                                    # declared AC physics bank (union), 34 configs
ZB_ = {n: zmat(CFG[n])[0] for n in BANK}
# --- exogenous profiles: 32 case33bw load buses <- 10 distinct SimBench MV-rural load shapes; 6 PV inverters <- 6 distinct PV shapes
_cols = [(3*b) % LN.shape[1] for b in range(32)]
_Lsh = LN[:, _cols]; _c = 1.0/np.max(_Lsh @ PL)*PL.sum()          # peak of aggregate load = case33bw nominal 3.715 MW
import os; PV_MW = float(os.environ.get("PV_MW", "0.65")); S_MVA = 1.1*PV_MW; QCAP = 0.44*S_MVA/BASE
def exo(day, m0, n):
    """1-min loads (32,n) and PV (6,n) in pu, linear interpolation of 15-min data, starting at minute m0 of day."""
    t = day*1440 + m0 + np.arange(n); i = np.minimum(t//15, len(LN)-2); f = (t % 15)/15.0
    L = (_Lsh[i]*(1-f)[:, None] + _Lsh[i+1]*f[:, None])*_c
    pv = (PVN[i]*(1-f)[:, None] + PVN[i+1]*f[:, None])*PV_MW/BASE
    return (L*PL).T, (L*QL).T, pv.T
METHODS = ['nocontrol', 'nominal_LDF', 'nominal_AC', 'cheb_centre', 'lib_ML', 'IMM', 'oracle_bank', 'delayed_bank', 'true_X']
IDM = ['lib_ML', 'IMM', 'oracle_bank', 'delayed_bank']
def cheb_centre(names):
    import cvxpy as cp
    V = [SB[NAMES.index(n), a] for n in names for a in range(len(AL))]
    X = cp.Variable((6, 6)); r = cp.Variable(); cp.Problem(cp.Minimize(r), [cp.sigma_max(v-X) <= r for v in V]).solve()
    return X.value, r.value/np.linalg.norm(XAC, 2)
def run(day, m0, n, schedule, bank, rho=0.1, eps=0.1, sig_n=2e-3, seed=0, latency=30, win=10, sig_r=5e-3, pswitch=1e-2,
        reconnect=(), q0=None, Xc=None, mstart=0):
    """schedule: list of (minute offset, config name) for the true topology. bank: config names known to identifiers.
    reconnect: inverter indices de-energised before minute 0 -> q state reset, p=q=0 for 5 min (IEEE 1547 reconnect delay)."""
    rng = np.random.default_rng(seed); M = len(METHODS); K = len(bank); A = len(AL)
    pl, ql, pv = exo(day, m0, n); q = np.zeros((6, M)) if q0 is None else q0.copy()
    for i in reconnect: q[i] = 0
    kb = {nm: k for k, nm in enumerate(bank)}; Sb = np.array([SB[NAMES.index(nm)] for nm in bank])  # (K,A,6,6)
    Zb = [ZB_[nm] for nm in bank]
    buf = np.full((win, len(IDM), K, A), np.nan); logp = np.log(np.full(K, 1e-3)); logp[kb[schedule[0][1]]] = 0
    logp -= np.log(np.exp(logp).sum()); prior_k = kb[schedule[0][1]]
    out = dict(J=np.zeros(M), Jv=np.zeros(M), VM=np.zeros(M), VMinv=np.zeros(M), VI=np.zeros(M), Vmin=np.ones(M), Vmax=np.ones(M), idacc=0.0, immw=0.0, unstable=np.zeros(M), Jt=np.zeros((n, M)), VMt=np.zeros((n, M), bool), VIt=np.zeros((n, M)))
    sch = sorted(schedule); Vw = None; Xh = np.zeros((M, 6, 6)); t_change = 0; ztrue = None
    for t in range(n):
        cur = [c for (m, c) in sch if m <= t][-1]
        if cur != ztrue: ztrue = cur; Zt = zmat(CFG[cur])[0]; t_change = t; Vw = None
        pvt = pv[:, t].copy(); qmax = np.minimum(QCAP, np.sqrt(np.maximum((S_MVA/BASE)**2-pvt**2, 0)))
        off = [i for i in reconnect if t < 5]
        pvt[off] = 0; q[off] = 0
        q[:, 0] = 0
        s = np.repeat((pl[:, t]+1j*ql[:, t])[:, None], M, 1).astype(complex); s[II] -= pvt[:, None] + 1j*q
        Vw = pf(Zt, s, Vw); Vm = np.abs(Vw)
        vi = Vm[II]; dev = vi-1; Jt = 0.5*(dev**2).sum(0) + 0.5*rho*(q**2).sum(0); rec = t >= mstart
        _v = np.maximum(0, np.abs(Vm-1)-0.05); out['Jt'][t] = Jt; out['VMt'][t] = _v.max(0) > 0; out['VIt'][t] = _v.sum(0)
        if rec:
            out['J'] += Jt; out['Jv'] += 0.5*(dev**2).sum(0)
            viol = np.maximum(0, np.abs(Vm-1)-0.05); out['VM'] += (viol.max(0) > 0); out['VMinv'] += (viol[II].max(0) > 0); out['VI'] += viol.sum(0)
            out['Vmin'] = np.minimum(out['Vmin'], Vm.min(0)); out['Vmax'] = np.maximum(out['Vmax'], Vm.max(0))
        meas = vi + sig_n*rng.standard_normal(6)[:, None]
        # --- estimates
        mi = {m: METHODS.index(m) for m in METHODS}
        Xh[mi['nominal_LDF']] = X0L; Xh[mi['nominal_AC']] = XAC; Xh[mi['cheb_centre']] = Xc
        sx = pl[:, t]+1j*ql[:, t]; s_t = s[:, mi['true_X']]
        Xh[mi['true_X']] = sens(Zt, s_t)
        # identifier residuals: predicted |V_inv| for each bank config k and pseudo-load level alpha (known own p, q)
        cols = [mi[m] for m in IDM]; r2 = np.zeros((len(IDM), K, A))
        for k in range(K):
            ss = (np.kron(AL, PL+1j*QL).reshape(A, -1).T)[:, :, None].repeat(len(IDM), 2).astype(complex)  # (32,A,nid)
            ss[II] -= (pvt[:, None] + 1j*q[:, cols])[:, None, :]
            Vk = np.abs(pf(Zb[k], ss.reshape(32, -1))).reshape(32, A, len(IDM))[II]
            r2[:, k, :] = ((Vk - meas[:, cols][:, None, :])**2).mean(0).T
        buf = np.roll(buf, 1, 0); buf[0] = r2; R = np.nanmean(buf, 0)                       # (nid,K,A)
        # lib_ML (Xu-2020-type known-library identifier): argmin over window
        j = 0; kk, aa = np.unravel_index(np.argmin(R[j]), R[j].shape); Xh[mi['lib_ML']] = Sb[kk, aa]
        if rec: out['idacc'] += (bank[kk] == cur)/(n-mstart)
        # IMM over the AC physics bank (Markov switching prior, Gaussian level likelihood)
        j = 1; ab = R[j].argmin(1); ll = -r2[j].min(1)/(2*sig_r**2)
        pr = np.exp(logp-logp.max()); pr /= pr.sum(); pr = (1-pswitch)*pr + pswitch/K
        logp = np.log(pr) + ll; logp -= logp.max(); w = np.exp(logp); w /= w.sum(); logp = np.log(w+1e-300)
        
        if rec: out['immw'] += w[kb[cur]]/(n-mstart)
        Xh[mi['IMM']] = np.einsum('k,kij->ij', w, Sb[np.arange(K), ab])
        j = 2; kt = kb[cur]; Xh[mi['oracle_bank']] = Sb[kt, R[j][kt].argmin()]
        j = 3; kd = kt if t-t_change >= latency or t_change == 0 else prior_k; Xh[mi['delayed_bank']] = Sb[kd, R[j][kd].argmin()]
        if t-t_change >= latency: prior_k = kt
        # --- projected OFO step (fixed certified controller; same rho, eps for every method)
        grad = np.einsum('mji,jm->im', Xh, meas-1) + rho*q
        q = np.clip(q-eps*grad, -qmax[:, None], qmax[:, None]); q[:, 0] = 0
        if np.any(~np.isfinite(q)): out['unstable'] += 1
    out['qend'] = q; out['Jnc'] = out['J'][0]
    return out
