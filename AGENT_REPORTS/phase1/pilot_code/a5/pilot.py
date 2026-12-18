import numpy as np, sys, itertools, json
from feeder import build
net, R, X, pL, qL, base = build()
inv = np.array([8,13,17,24,29,32]) - 1          # indices in the 32 non-slack buses
m = len(inv); Xc = X[np.ix_(inv,inv)]; Rc = R[np.ix_(inv,inv)]
cap = 0.6/base; Qmax = 0.44*cap
V0 = 1.02
def vv(V):   # piecewise Volt/VAR curve with deadband (illustrative, 1547-like shape)
    q = np.interp(V, [0.92,0.98,1.02,1.08], [1,0,0,-1]); return Qmax*q
def ou(T, tau, rng, n=1):
    a = np.exp(-1/tau); z = np.zeros((T,n)); e = rng.standard_normal((T,n))*np.sqrt(1-a*a)
    for t in range(1,T): z[t] = a*z[t-1]+e[t]
    return z
def simulate(s, a_d, mode, seed, T=4320, sig_n=5e-4, g=0.5):
    rng = np.random.default_rng(seed)
    h = (np.arange(T)/60.0) % 24
    D = 0.65 + 0.25*np.sin(np.pi*(h-8)/12)**2*(h>8)*(h<20) + 0.1*np.sin(np.pi*h/24)
    c = ou(T,30,rng); u = ou(T,30,rng,len(pL))
    lf = D[:,None] + s*(0.05*c + 0.05*u)
    P = -pL[None,:]*lf; Qd = -qL[None,:]*lf            # injections
    cl = np.clip(ou(T,10,rng,m)*0.5+0.5,0,1)
    sun = np.clip(np.sin(np.pi*(h-6)/12),0,None)
    ppv = cap*sun[:,None]*np.clip(1 - s*0.3*cl,0,1)
    P[:,inv] += ppv
    d = a_d*Qmax*rng.uniform(-1,1,(T,m))
    q = np.zeros((T,m)); V = np.zeros((T,m)); Vm = np.zeros((T,m))
    for t in range(T):
        base_v = V0 + (R@P[t] + X@Qd[t])[inv]
        if mode == 'static':      # inverter settles within the sample: q = f(V)+d
            qt = np.zeros(m)
            for _ in range(60):
                qt = 0.5*qt + 0.5*np.clip(vv(base_v + Xc@qt)+d[t], -Qmax, Qmax)
        else:                     # lagged / sampled controller acting on last measurement
            prev = q[t-1] if t else np.zeros(m); vprev = Vm[t-1] if t else base_v
            qt = np.clip(prev + g*(vv(vprev)-prev) + d[t], -Qmax, Qmax)
        q[t] = qt; V[t] = base_v + Xc@qt; Vm[t] = V[t] + sig_n*rng.standard_normal(m)
    return dict(V=V, Vm=Vm, q=q, ppv=ppv, d=d)
def estimate(sim, lam=0.999):
    y = np.diff(sim['Vm'],axis=0); dq = np.diff(sim['q'],axis=0); dp = np.diff(sim['ppv'],axis=0)
    dd = np.diff(sim['d'],axis=0)
    Phi = np.hstack([dq, dp]); n = Phi.shape[1]; Tn = len(y)
    # RLS (multi-output, shared covariance)
    P = 1e6*np.eye(n); Th = np.zeros((n,m)); errs = []
    for t in range(Tn):
        f = Phi[t]; k = P@f/(lam + f@P@f)
        Th += np.outer(k, y[t]-f@Th); P = (P - np.outer(k, f@P))/lam
        errs.append(np.linalg.norm(Th[:m].T - Xc)/np.linalg.norm(Xc))
    errs = np.array(errs)
    Xh = Th[:m].T
    out = dict(rls_final=errs[-1], rls_2ndhalf=np.median(errs[Tn//2:]),
               rls_diag=np.median(np.abs(np.diag(Xh)-np.diag(Xc))/np.diag(Xc)),
               diag_hat=np.diag(Xh).round(3).tolist())
    # batch LS and batch IV (dither as instrument for dq)
    ls = np.linalg.lstsq(Phi, y, rcond=None)[0][:m].T
    out['ls'] = np.linalg.norm(ls-Xc)/np.linalg.norm(Xc)
    if np.abs(dd).sum() > 0:
        Z = np.hstack([dd, dp]); iv = np.linalg.solve(Z.T@Phi, Z.T@y)[:m].T
        out['iv'] = np.linalg.norm(iv-Xc)/np.linalg.norm(Xc)
    # K0 excitation audit on dq block: 60-min windows, inverse condition number of normalised covariance
    w = 60; rc = []; frac_db = []
    for k0 in range(0, Tn-w, w):
        B = dq[k0:k0+w]; C = B.T@B/w
        ev = np.linalg.eigvalsh(C); rc.append(ev[0]/max(ev[-1],1e-30))
        # deadband fraction: fraction of samples where all inverters inside deadband
        Vw = sim['V'][k0:k0+w]; frac_db.append(np.mean(np.all((Vw>0.98)&(Vw<1.02),axis=1)))
    out['invcond_med'] = float(np.median(rc)); out['win_invcond_lt_1e-3'] = float(np.mean(np.array(rc)<1e-3))
    out['frac_all_db'] = float(np.mean(frac_db))
    # fraction of time each inverter is on a sloped segment (not deadband, not saturated)
    V = sim['V']; slope = ((V>0.92)&(V<0.98))|((V>1.02)&(V<1.08))
    out['frac_slope'] = float(slope.mean()); out['slope_per_inv'] = slope.mean(0).round(2).tolist()
    ex = np.where(slope.mean(0) > 0.05)[0]; out['n_exc'] = len(ex)
    out['rls_exc'] = float(np.linalg.norm(Xh[np.ix_(ex,ex)]-Xc[np.ix_(ex,ex)])/np.linalg.norm(Xc[np.ix_(ex,ex)]))
    if 'iv' in out: out['iv_exc'] = float(np.linalg.norm(iv[np.ix_(ex,ex)]-Xc[np.ix_(ex,ex)])/np.linalg.norm(Xc[np.ix_(ex,ex)]))
    out['dV_dither_rms'] = float(np.sqrt(np.mean((sim['d']@Xc.T)**2)))
    return out
if __name__ == "__main__":
    print("Xc diag (LinDistFlow truth):", np.diag(Xc).round(3))
    print("loop gain max eig(Xc*k):", np.max(np.abs(np.linalg.eigvals(Xc*Qmax/0.06))).round(3))
    sim = simulate(1.0, 0.0, 'static', 0)
    print("V range inverter buses:", sim['V'].min().round(3), sim['V'].max().round(3))
