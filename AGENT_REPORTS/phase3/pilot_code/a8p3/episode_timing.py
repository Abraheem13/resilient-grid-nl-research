# A8 Phase 3 pilot (scratchpad only, not project code): time one representative closed-loop episode
# AC plant = A7's validated fixed-point Z-bus solver (a7p3/g1lib.py); 1-min ticks; estimator -> hull projection -> projected OFO.
# Usage: python episode_timing.py <feeder: case33bw|mvrural> <method> <days> <seed> [proj_every]
#   methods: nominal | ivrls | imm | gp | truex | batch (all of the above + 12 IV-RLS clones in lockstep, M=16)
import os, sys, time, json, hashlib, copy, pickle
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[v] = '1'
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
import numpy as np
from g1lib import Feeder, ACFP, sb_mv, n2, sens_at
A7 = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/'

def ou(T, tau, rng, n):
    a = np.exp(-1/tau); z = np.zeros((T, n)); e = rng.standard_normal((T, n))*np.sqrt(1 - a*a)
    for t in range(1, T): z[t] = a*z[t-1] + e[t]
    return z
def interp15(A, t0, T):
    k = np.arange(T)/15.0; i = np.floor(k).astype(int); f = (k - i)[:, None]
    n = len(A); return A[(t0 + i) % n]*(1 - f) + A[(t0 + i + 1) % n]*f   # circular year

def vertices(tag):
    D = pickle.load(open(A7 + f'fam3_{tag}.pkl', 'rb')); E = pickle.load(open(A7 + f'fam12_{tag}.pkl', 'rb'))
    V = list(D['X'].values()) + list(E['X1'].values()) + list(E['X2'].values())
    V = np.array(V)
    if os.environ.get('DEDUP') == '1':                      # drop vertices within 1e-6 ||X0|| of an earlier one (identical X at DER buses)
        n0 = n2(D['X0']); keep = []
        for k in range(len(V)):
            if all(n2(V[k] - V[j]) > 1e-6*n0 for j in keep): keep.append(k)
        V = V[keep]
    return V, D['X0']

class HullProj:
    """Frobenius projection of Xhat onto conv{V_k} by FISTA on simplex weights (proxy for A6's certified-set projection)."""
    def __init__(self, V, iters=30):
        self.A = V.reshape(len(V), -1).T; self.L = np.linalg.norm(self.A, 2)**2; self.it = iters
        self.w = np.full(len(V), 1/len(V))
    @staticmethod
    def simplex(y):
        u = np.sort(y)[::-1]; c = np.cumsum(u) - 1; k = np.arange(1, len(y) + 1)
        r = np.nonzero(u - c/k > 0)[0][-1]; return np.maximum(y - c[r]/(r + 1), 0)
    def __call__(self, X):
        x = X.ravel(); w = self.w.copy(); z = w.copy(); tk = 1.0
        for _ in range(self.it):
            wn = self.simplex(z - (self.A.T@(self.A@z - x))/self.L)
            tn = 0.5*(1 + np.sqrt(1 + 4*tk*tk)); z = wn + (tk - 1)/tn*(wn - w); w, tk = wn, tn
        self.w = w; return (self.A@w).reshape(X.shape)

class Est:  # common interface: update(...) -> Xhat (m x m)
    def __init__(s, X0): s.X = X0.copy()
    def update(s, dv, dq, dp, dd, Xtrue=None): return s.X

class IVRLS(Est):
    """recursive IV on differences: y = dv, phi = [dq; dp], z = [dd; dp], forgetting lam"""
    def __init__(s, X0, lam=0.999):
        m = X0.shape[0]; s.th = np.vstack([X0.T, np.zeros((m, m))]); s.P = 1e3*np.eye(2*m); s.lam = lam; s.X = X0.copy()
    def update(s, dv, dq, dp, dd, Xtrue=None):
        phi = np.concatenate([dq, dp]); z = np.concatenate([dd, dp]); Pz = s.P@z
        k = Pz/(s.lam + phi@Pz); s.th += np.outer(k, dv - phi@s.th); s.P = (s.P - np.outer(k, phi@s.P))/s.lam
        s.X = s.th[:len(dv)].T; return s.X

class IMM(Est):
    """mode probabilities over a bank of N_b AC sensitivities; Markov switching p_sw; Gaussian innovation on dv"""
    def __init__(s, X0, bank, sig=2e-3, psw=1e-3):
        s.B = bank; s.lp = np.full(len(bank), -np.log(len(bank))); s.s2 = 2*(sig**2)*2; s.psw = psw; s.X = X0.copy()
    def update(s, dv, dq, dp, dd, Xtrue=None):
        p = np.exp(s.lp - s.lp.max()); p /= p.sum(); p = (1 - s.psw)*p + s.psw/len(p)
        r = dv[None, :] - np.einsum('kij,j->ki', s.B, dq); s.lp = np.log(p) - (r*r).sum(1)/s.s2
        w = np.exp(s.lp - s.lp.max()); w /= w.sum(); s.X = np.einsum('k,kij->ij', w, s.B); return s.X

class SGP(Est):
    """sparse-GP cost proxy: M inducing points on a 2-d key (load, PV), Bayesian linear model over 36 outputs, O(M^2) per tick"""
    def __init__(s, X0, M=64, ell=0.2):
        g = np.linspace(0, 1, int(np.sqrt(M))); s.Zi = np.array([[a, b] for a in g for b in g]); s.ell = ell
        s.Pinv = np.eye(len(s.Zi)); s.b = np.zeros((len(s.Zi), X0.size)); s.X0 = X0.copy(); s.X = X0.copy(); s.key = np.zeros(2)
    def feat(s, key): return np.exp(-((s.Zi - key)**2).sum(1)/(2*s.ell**2))
    def update(s, dv, dq, dp, dd, Xtrue=None):
        f = s.feat(s.key); nq = dq@dq + 1e-12
        tgt = np.outer(dv - s.X0@dq, dq)/nq                     # rank-1 pseudo-observation of X - X0
        s.Pinv += np.outer(f, f)*nq*1e2; s.b += np.outer(f, tgt.ravel())*nq*1e2
        mu = f@np.linalg.solve(s.Pinv, s.b); s.X = s.X0 + mu.reshape(s.X0.shape); return s.X

class TrueX(Est):
    def update(s, dv, dq, dp, dd, Xtrue=None): s.X = Xtrue; return s.X

def run(feeder, methods, days, seed, proj_every=1, a_d=0.10, sig=2e-3, log_true_every=15):
    tw = time.perf_counter(); tc = time.process_time()
    F = Feeder(feeder, 2.0 if feeder == 'mvrural' else None); tag = 'case33bw' if feeder == 'case33bw' else 'mvrural_x2'
    net = F.set_op(copy.deepcopy(F.net), 'mean'); S = ACFP(net).set_der(F.der)
    V, X0 = vertices(tag); proj = HullProj(V) if os.environ.get('NBPROJ') != '1' else __import__('nbproj').HullProjNB(V); proj(X0); bank = V[::3]                       # IMM bank: 1 operating point per config
    T = days*1440; t0 = (F.t_maxrev//96)*96 - 0*96; rng = np.random.default_rng(seed); d = sb_mv()
    if feeder == 'case33bw':
        lm = interp15(F.lm[:, None], t0, T)[:, 0]; pm = interp15(F.pm[:, None], t0, T)[:, 0]
        Lp = F.L0p[None, :]*lm[:, None]; Lq = F.L0q[None, :]*lm[:, None]; G = F.pv_mw*pm[:, None]*np.ones((1, 6)); cols = [[i] for i in range(6)]
    else:
        Lp = interp15(d['Lp'], t0, T); Lq = interp15(d['Lq'], t0, T); G = interp15(d['Gp'], t0, T); G[:, d['pv']] *= F.s; cols = F.der_sgen
    u = 1 + 0.03*ou(T, 15, rng, Lp.shape[1]); Lp = Lp*u; Lq = Lq*u; G = G*np.clip(1 + 0.10*ou(T, 5, rng, G.shape[1]), 0, 1.2)
    m = 6; qmax = F.qmax; dith = a_d*qmax*rng.uniform(-1, 1, (T, m)); noise = sig*rng.standard_normal((T, m))   # CRN: same draws for all methods
    ppv = np.array([[G[t, c].sum() for c in cols] for t in range(T)])
    M = len(methods); n0 = n2(X0); r = 0.06*n0**2; alpha = 0.5/(n0**2 + r)
    est = []
    for mt in methods:
        est.append({'nominal': lambda: Est(X0), 'ivrls': lambda: IVRLS(X0), 'imm': lambda: IMM(X0, bank), 'gp': lambda: SGP(X0),
                    'truex': lambda: TrueX(X0)}[mt]())
    t_setup_w = time.perf_counter() - tw; t_setup_c = time.process_time() - tc; tl = time.perf_counter()
    q = np.zeros((M, m)); qc = np.zeros((M, m)); Vc = [None]*M; vprev = [None]*M; qprev = np.zeros((M, m))
    J = np.zeros(M); VM = np.zeros(M); err = np.zeros(M); nerr = 0; Xhat = [X0.copy() for _ in range(M)]; Xuse = [X0.copy() for _ in range(M)]
    t_plant = t_est = t_proj = t_sens = 0.0; h = hashlib.sha256(); maxit = 0
    for t in range(T):
        for i in range(M):
            qt = np.clip(qc[i] + dith[t], -qmax, qmax)
            a = time.perf_counter()
            Sn = S.S_from(Lp[t], Lq[t], G[t], np.zeros(G.shape[1]), extraQ=qt); Vc[i], it = S.solve(Sn, Vc[i], tol=1e-10); maxit = max(maxit, it)
            b = time.perf_counter(); t_plant += b - a
            v = np.abs(Vc[i][S.dbus]) + noise[t]
            Xt = None
            if methods[i] == 'truex' or (t % log_true_every == 0):
                Xt = S.sens(Vc[i]); t_sens += time.perf_counter() - b
            b = time.perf_counter()
            if vprev[i] is not None:
                Xhat[i] = est[i].update(v - vprev[i], qt - qprev[i], ppv[t] - ppv[t-1], dith[t] - dith[t-1], Xt)
            c = time.perf_counter(); t_est += c - b
            if methods[i] in ('truex', 'nominal'): Xuse[i] = Xhat[i]
            elif t % proj_every == 0: Xuse[i] = proj(Xhat[i])          # controller only ever uses the last projected (certified) estimate
            t_proj += time.perf_counter() - c
            g = Xuse[i].T@(v - 1.0) + r*qc[i]; qc[i] = np.clip(qc[i] - alpha*g, -qmax, qmax)   # projected OFO step
            vt = np.abs(Vc[i]); J[i] += 0.5*np.sum((v - 1)**2) + 0.5*r*np.sum(qt**2); VM[i] += float(np.any(np.abs(vt - 1) > 0.05))
            if Xt is not None and methods[i] != 'truex': err[i] += n2(Xuse[i] - Xt)/n0; nerr += (i == 0)
            vprev[i] = v; qprev[i] = qt
        if t % 60 == 0: h.update(np.round(qc, 12).tobytes())
    out = dict(feeder=feeder, methods=methods, days=days, seed=seed, proj_every=proj_every, ticks=T, M=M, nbus=S.n, n_vert=len(V), n_bank=len(bank),
               wall_s=time.perf_counter() - tw, setup_wall_s=t_setup_w, setup_cpu_s=t_setup_c, loop_wall_s=time.perf_counter() - tl, cpu_s=time.process_time() - tc, plant_s=t_plant, est_s=t_est, proj_s=t_proj, sens_s=t_sens,
               max_fp_iter=int(maxit), J=J.tolist(), viol_min=VM.tolist(), mean_err=(err/max(nerr, 1)).tolist(), qhash=h.hexdigest()[:16])
    return out

if __name__ == '__main__':
    feeder, meth, days, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); pe = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    methods = ['nominal', 'ivrls', 'imm', 'gp'] + ['ivrls']*12 if meth == 'batch' else [meth]
    o = run(feeder, methods, days, seed, pe)
    print(json.dumps(o))
