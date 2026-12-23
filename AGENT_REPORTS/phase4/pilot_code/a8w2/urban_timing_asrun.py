# A8 (2026-12-22) TIMING-ONLY pilot: closed loop on SimBench 1-MV-urban--0-sw (A7 G-screen PV scaling s, DER rule a),
# 7 days at 1-min ticks, urban (ii) switching schedule, exact Wolfe projection (A5 code/wolfe.py, imported unchanged).
# Prints CPU time per component ONLY. No control cost, ceiling, violation count or arm comparison is computed or printed.
# Usage: python -I urban_timing.py <feeder: urban|case33bw> <arm: B0|B2|B6|U2|U2_15> <days> <seed>
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[v] = '1'
os.environ.setdefault('OPENBLAS_CORETYPE', 'Haswell')
S_ = '/tmp/claude-0/s/127954732872/scratchpad/'
sys.path[:0] = [S_ + 'a7p3/gscreen', S_ + 'a7p3', S_ + 'a5p3/code']
import time, json, hashlib, copy, pickle
import numpy as np
from scipy.signal import lfilter
from g1lib import Feeder, ACFP, n2, op_arrays
from gslib import SBFeeder
from wolfe import Hull                                   # A5's exact projection, unchanged
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location('wolfe2', S_ + 'a8p3/wpatch/' + os.environ.get('W2FILE', 'wolfe2.py')); W2 = _ilu.module_from_spec(_sp); _sp.loader.exec_module(W2)
PROJ = os.environ.get('PROJ', 'a5'); ABST = float(os.environ.get('ABST', '1e-6')); A5V = os.environ.get('A5V') == '1'; SAVE = os.environ.get('SAVE')
T_PROC = time.process_time
MEMB = os.environ.get('MEMB') == '1'

def ou(T, tau, rng, n):
    a = np.exp(-1/tau); e = rng.standard_normal((T, n))*np.sqrt(1 - a*a); e[0] = 0
    return lfilter([1.0], [1.0, -a], e, axis=0)
def interp15(A, t0, T):
    k = np.arange(T)/15.0; i = np.floor(k).astype(int); f = (k - i)[:, None]; n = len(A)
    return A[(t0 + i) % n]*(1 - f) + A[(t0 + i + 1) % n]*f

def build(feeder):
    """feeder object, list of configurations (base first), per-config ACFP, vertex set (A5-style layout, proxy)"""
    if feeder == 'urban':
        F = SBFeeder('urban', 'a'); D = pickle.load(open(S_ + 'a7p3/gscreen/fam12_urban_a.pkl', 'rb'))
        cfgs = [None] + list(D['cfgs2'].values())
        Lp, Lq, Gp, pv = F.Lp, F.Lq, F.Gp, F.pv
        def ex(net, aL, pvon):                            # vertex operating point: load aL x peak, PV 0 or rated
            tp = F.t_peak; net.load['p_mw'] = aL*Lp[tp]; net.load['q_mvar'] = aL*Lq[tp]
            G = Gp.mean(0).copy(); G[pv] = (net.sgen.sn_mva.values[pv]/1.1) if pvon else 0.0
            net.sgen['p_mw'] = G; net.sgen['q_mvar'] = 0.0; return net
    elif feeder == 'mvrural':
        F = Feeder('mvrural', 2.0); D3 = pickle.load(open(S_ + 'a7p3/fam3_mvrural_x2.pkl', 'rb')); E = pickle.load(open(S_ + 'a7p3/fam12_mvrural_x2.pkl', 'rb'))
        cfgs = [None] + list(E['cfgs2'].values()) + list(D3['cfgs'])
        def ex(net, aL, pvon): raise RuntimeError('MV-rural uses the frozen A5 vertex set (A5V=1)')
    else:
        F = Feeder('case33bw'); D3 = pickle.load(open(S_ + 'a7p3/fam3_case33bw.pkl', 'rb')); E = pickle.load(open(S_ + 'a7p3/fam12_case33bw.pkl', 'rb'))
        cfgs = [None] + list(E['cfgs2'].values()) + list(D3['cfgs'])
        def ex(net, aL, pvon):
            net.load['p_mw'] = F.L0p*aL; net.load['q_mvar'] = F.L0q*aL
            net.sgen['p_mw'] = F.pv_mw*float(pvon); net.sgen['q_mvar'] = 0.0; return net
    nets = [copy.deepcopy(F.net) if c is None else F.apply_config(c) for c in cfgs]
    plants, verts, verr = [], [], 0.0
    for net in nets:
        S = ACFP(F.set_op(copy.deepcopy(net), 'mean')).set_der(F.der); plants.append(S)
        Vn, _ = S.solve(S.S_from(*op_arrays(F, F.set_op(copy.deepcopy(net), 'mean'))))
        verr = max(verr, float(np.max(np.abs(np.abs(Vn) - np.abs(S.V_pp[S.nr])))))
        if net is nets[0]: X0 = S.sens(Vn)
        for aL in (() if A5V else (0.2, 0.6, 1.0)):
            for pvon in (0, 1):
                Se = ACFP(ex(copy.deepcopy(net), aL, pvon)).set_der(F.der); base = op_arrays(F, Se.net)
                for qm in (-1, 0, 1):
                    V, _ = Se.solve(Se.S_from(*base, extraQ=qm*F.qmax)); verts.append(Se.sens(V))
    if A5V and feeder == 'mvrural': return F, cfgs, plants, np.load(S_ + 'a5p3/VMV_mvr_x2.npy')*n2(X0), X0, verr   # D-017 set, stored /||X0||; vertex 0 = X0
    if A5V: verts = list(np.load(S_ + 'a5p3/VC612.npy')/10.0)      # A5's frozen case33bw set (10-MVA p.u. -> p.u./MVAr) + X0
    return F, cfgs, plants, np.array([X0] + verts), X0, verr

class IVRLS:
    def __init__(s, X0, lam=0.999):
        m = X0.shape[0]; s.th = np.vstack([X0.T, np.zeros((m, m))]); s.P = 1e3*np.eye(2*m); s.lam = lam
    def update(s, dv, dq, dp, dd):
        phi = np.concatenate([dq, dp]); z = np.concatenate([dd, dp]); Pz = s.P@z
        k = Pz/(s.lam + phi@Pz); s.th += np.outer(k, dv - phi@s.th); s.P = (s.P - np.outer(k, phi@s.P))/s.lam
        return s.th[:len(dv)].T
class IMM:
    def __init__(s, bank, sig=2e-3, psw=1e-3):
        s.B = bank; s.lp = np.full(len(bank), -np.log(len(bank))); s.s2 = 8*sig**2; s.psw = psw; s.w = np.full(len(bank), 1.0/len(bank))
    def update(s, dv, dq, dp, dd):
        p = np.exp(s.lp - s.lp.max()); p /= p.sum(); p = (1 - s.psw)*p + s.psw/len(p)
        r = dv[None, :] - np.einsum('kij,j->ki', s.B, dq); s.lp = np.log(p) - (r*r).sum(1)/s.s2
        w = np.exp(s.lp - s.lp.max()); w /= w.sum(); s.w = w; return np.einsum('k,kij->ij', w, s.B)

def run(feeder, arm, days, seed, a_d=0.10, sig=2e-3):
    c0 = T_PROC(); F, cfgs, plants, V, X0, verr = build(feeder); c_build = T_PROC() - c0
    c1 = T_PROC(); H = Hull(V) if PROJ == 'a5' else W2.Hull(V, n2(X0), abst_rel=ABST); T = days*1440; rng = np.random.default_rng(seed)
    t0 = (F.t_maxrev//96)*96 - 3*96
    if feeder == 'mvrural':
        from g1lib import sb_mv
        dd = sb_mv(); Lp = interp15(dd['Lp'], t0, T); Lq = interp15(dd['Lq'], t0, T); G = interp15(dd['Gp'], t0, T); G[:, dd['pv']] *= F.s
        cols = F.der_sgen; vref = 1.025
    elif feeder == 'urban':
        Lp = interp15(F.Lp, t0, T); Lq = interp15(F.Lq, t0, T); G = interp15(F.Gp, t0, T); G[:, F.pv] *= F.s
        cols = F.der_sgen; vref = 1.025
    else:
        lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]
        Lp = F.L0p[None, :]*lm[:, None]; Lq = F.L0q[None, :]*lm[:, None]; G = F.pv_mw*pm[:, None]*np.ones((1, 6))
        cols = [[i] for i in range(6)]; vref = 1.0
    u = 1 + 0.03*ou(T, 15, rng, Lp.shape[1]); Lp = Lp*u; Lq = Lq*u; G = G*np.clip(1 + 0.10*ou(T, 5, rng, G.shape[1]), 0, 1.2)
    m = 6; qmax = F.qmax; dith = a_d*qmax*rng.uniform(-1, 1, (T, m)); noise = sig*rng.standard_normal((T, m))
    ppv = np.stack([G[:, c].sum(1) for c in cols], 1); zG = np.zeros(G.shape[1])
    # switching schedule (timing proxy for the urban (ii) year): configuration k on day d from 06:00 to 24:00, base otherwise
    ncfg = len(cfgs); sched = np.zeros(T, int)
    for d in range(days): sched[d*1440 + 360:(d + 1)*1440] = 1 + (d % (ncfg - 1))
    n0 = n2(X0); rho = 0.25*n0**2; alpha = 0.15/n0**2          # frozen case33bw normalised values (A1 v2 §A5), used as a timing proxy
    est = {'B2': lambda: IVRLS(X0), 'B6': lambda: IMM(V[1::9])}.get(arm, lambda: None)()
    c_setup = T_PROC() - c1
    qc = np.zeros(m); Vc = [None]*ncfg; vprev = None; qprev = None; Xhat = X0.copy(); Xt = X0.copy()
    QS = np.zeros((T, 6)); XS = []
    acc = dict(plant=0.0, est=0.0, proj=0.0, sens=0.0, ofo=0.0); nproj_it = []; h = hashlib.sha256(); nrestart = 0
    cl = T_PROC()
    for t in range(T):
        k = sched[t]; S = plants[k]
        a = T_PROC(); qt = np.clip(qc + dith[t], -qmax, qmax)
        Vc[k], _ = S.solve(S.S_from(Lp[t], Lq[t], G[t], zG, extraQ=qt), Vc[k], tol=1e-10)
        v = np.abs(Vc[k][S.dbus]) + noise[t]; b = T_PROC(); acc['plant'] += b - a
        if arm == 'U2' or (arm == 'U2_15' and t % 15 == 0) or (arm != 'U2_15' and t % 15 == 0):
            Xt = S.sens(Vc[k])
        c = T_PROC(); acc['sens'] += c - b
        if est is not None and vprev is not None: Xhat = est.update(v - vprev, qt - qprev, ppv[t] - ppv[t-1], dith[t] - dith[t-1])
        elif arm in ('U2', 'U2_15'): Xhat = Xt
        d_ = T_PROC(); acc['est'] += d_ - c
        if MEMB and arm == 'B6' and np.all(est.w >= 0) and abs(est.w.sum() - 1) < 1e-12:
            Xc = Xhat; nproj_it.append(0)              # membership certified by explicit convex weights over vertices of V (lever, not frozen)
        else:
            Xc, Sact, _ = H.proj(Xhat); nproj_it.append(len(Sact))
        e_ = T_PROC(); acc['proj'] += e_ - d_
        qc = np.clip(qc - alpha*(Xc.T@(v - vref) + rho*qc), -qmax, qmax)
        acc['ofo'] += T_PROC() - e_
        vprev = v; qprev = qt; QS[t] = qc
        if t % 15 == 0: XS.append(Xc)
        if t % 60 == 0: h.update(qc.tobytes())
    c_loop = T_PROC() - cl
    if SAVE: np.savez(SAVE, q=QS, X=np.array(XS), qmax=qmax, n0=n2(X0))
    return dict(feeder=feeder, arm=arm, days=days, seed=seed, ticks=T, nbus=plants[0].n, n_cfg=ncfg, n_vert=len(V),
                solver_max_dV_vs_pp=verr, cpu_build_s=c_build, cpu_setup_s=c_setup, cpu_loop_s=c_loop,
                cpu_loop_s_per_day=c_loop/days, cpu_per_tick_ms=1e3*c_loop/T, **{f'cpu_{k}_s': v for k, v in acc.items()},
                active_set_median=float(np.median(nproj_it)), active_set_max=int(max(nproj_it)),
                openblas_coretype=os.environ.get('OPENBLAS_CORETYPE'), memb_lever=MEMB, proj=PROJ, abst_rel=ABST if PROJ != 'a5' else None, a5_vertex_set=A5V, proj_fail=getattr(H, 'nfail', None), proj_kkt_restarts=getattr(H, 'nrestart', None), qhash_strict=h.hexdigest()[:16])
if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))))
