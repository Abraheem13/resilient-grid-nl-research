# SimBench screen feeders (urban, comm; DER rule a): AC bank for base + family (ii) (A7 G-screen configs), identifier model, X0.
import sys, pickle, time, numpy as np
GS = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/gscreen'; sys.path.insert(0, GS); sys.path.insert(0, GS + '/..')
from gslib import *
key = sys.argv[1]; t0 = time.time(); F = SBFeeder(key, 'a'); s = F.s
A2 = pickle.load(open(f'{GS}/fam12_{key}_a.pkl', 'rb'))
cfgs = {'T0 base': (frozenset(), frozenset())}
for k, c in A2['cfgs2'].items(): cfgs['II ' + k] = c
pv, wind = F.pv, F.wind; derset = set(i for L in F.der_sgen for i in L); other_pv = pv & ~np.isin(np.arange(len(pv)), list(derset))
Lp0, Lq0, Gp0 = F.Lp.mean(0), F.Lq.mean(0), F.Gp.mean(0)*np.where(pv, s, 1.0)
B = {}
for n, c in cfgs.items():
    net = F.set_op(F.apply_config(c), 'mean'); A = ACFP(net).set_der(F.der)
    def V(Lp=Lp0, Lq=Lq0, Gp=Gp0, q=None): return np.abs(A.solve(A.S_from(Lp, Lq, Gp, 0*Gp, q))[0])
    v0 = V(); S = A.sens(A.solve(A.S_from(Lp0, Lq0, Gp0, 0*Gp0))[0]); h = 1e-3
    cols = [(V(Lp=Lp0*(1+h), Lq=Lq0*(1+h)) - v0)/h, (V(Gp=Gp0+h*Gp0*other_pv) - v0)/h]
    if wind.any(): cols.append((V(Gp=Gp0+h*Gp0*wind) - v0)/h)
    G = np.stack(cols, 1)[A.dbus]; D = np.zeros((6, 6))
    for c_, L in enumerate(F.der_sgen):
        g = Gp0.copy(); g[L] += 1e-3; D[:, c_] = (V(Gp=g)[A.dbus] - v0[A.dbus])/1e-3
    B[n] = dict(Z=A.Z, Vnl=A.Vnl, lbus=A.lbus, gbus=A.gbus, dbus=A.dbus, base=A.base, inload=A.inload, insg=A.insg, v0=v0[A.dbus], S=S, D=D,
                P=np.eye(6) - G@np.linalg.pinv(G), Vs=A.Vs, Y=A.Y, nr=A.nr, ref=A.ref, n=A.n, lost=[])
X0 = B['T0 base']['S']; nX = np.linalg.norm(X0, 2); X0a = A2['X0']
der_sn = np.array([F.net.sgen.sn_mva.values[L].sum() for L in F.der_sgen])
pickle.dump(dict(B=B, X0=X0, der=F.der, der_sgen=F.der_sgen, der_sn=der_sn, qmax=F.qmax, pvmask=pv, s=s, key=key, t_peak=F.t_peak, t_rev=F.t_maxrev),
            open(f'../gs5_{key}.pkl', 'wb'))
dist = {n: np.linalg.norm(b['S']-X0, 2)/nX for n, b in B.items()}
print(f"{key}: {len(B)} configs; ||X0||2={nX:.4f} pu/MVAr (A7 X0 {np.linalg.norm(X0a,2):.4f}, rel diff {np.linalg.norm(X0-X0a,2)/nX:.1e}); buses {len(B['T0 base']['nr'])}; Vs={B['T0 base']['Vs']:.4f}; s={s:.3f}; qmax {np.round(F.qmax,3)}; dist from base " + ', '.join(f'{k} {v:.3f}' for k, v in dist.items()) + f"; {time.time()-t0:.0f}s")
