# MV-rural x s: AC bank (A7 families), linearised pseudo-measurement identifier model, certification. Uses A7's g1lib (scratchpad a7p3).
import sys, pickle, copy, time, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a7p3')
from g1lib import *
s = float(sys.argv[1]); tag = f'x{s:g}'; t0 = time.time()
F = Feeder('mvrural', s); d = sb_mv()
A3 = pickle.load(open(f'/tmp/claude-0/s/127954732872/scratchpad/a7p3/fam3_mvrural_{tag}.pkl', 'rb'))
A2 = pickle.load(open(f'/tmp/claude-0/s/127954732872/scratchpad/a7p3/fam12_mvrural_{tag}.pkl', 'rb'))
cfgs = {'T0 base': (frozenset(), frozenset())}
for k, c in A2['cfgs2'].items(): cfgs['II ' + k] = c
lost = {r['line']: r['lost_der'] for r in A3['rec']}
for c in A3['cfgs']: l = list(c[0])[0]; cfgs[f"III f{l} {list(c[1])[0][1]}"] = c
pv = d['pv']; wind = (F.net.sgen.type == 'Wind_MV').values
derset = set(i for L in F.der_sgen for i in L); other_pv = pv & ~np.isin(np.arange(len(pv)), list(derset))
Lp0, Lq0, Gp0 = d['Lp'].mean(0), d['Lq'].mean(0), d['Gp'].mean(0)*np.where(pv, s, 1.0)
B = {}
for n, c in cfgs.items():
    net = F.set_op(F.apply_config(c), 'mean'); A = ACFP(net).set_der(F.der)
    def V(Lp=Lp0, Lq=Lq0, Gp=Gp0, q=None): return np.abs(A.solve(A.S_from(Lp, Lq, Gp, 0*Gp, q))[0])
    v0 = V(); S = A.sens(A.solve(A.S_from(Lp0, Lq0, Gp0, 0*Gp0))[0]); h = 1e-3
    G = np.stack([(V(Lp=Lp0*(1+h), Lq=Lq0*(1+h)) - v0)/h,
                  (V(Gp=Gp0+h*Gp0*other_pv) - v0)/h, (V(Gp=Gp0+h*Gp0*wind) - v0)/h], 1)[A.dbus]
    D = np.zeros((6, 6))
    for c_, L in enumerate(F.der_sgen):
        g = Gp0.copy(); g[L] += 1e-3; D[:, c_] = (V(Gp=g)[A.dbus] - v0[A.dbus])/1e-3
    Pk = np.eye(6) - G@np.linalg.pinv(G)
    B[n] = dict(Z=A.Z, Vnl=A.Vnl, lbus=A.lbus, gbus=A.gbus, dbus=A.dbus, base=A.base, inload=A.inload, insg=A.insg,
                v0=v0[A.dbus], S=S, D=D, P=Pk, Vs=A.Vs, Y=A.Y, nr=A.nr, ref=A.ref, n=A.n,
                lost=(lost[int(n.split()[1][1:])] if n.startswith('III') else []))
X0 = A3['X0']; nX = np.linalg.norm(X0, 2)
der_sn = np.array([F.net.sgen.sn_mva.values[L].sum() for L in F.der_sgen])
pickle.dump(dict(B=B, X0=X0, der=F.der, der_sgen=F.der_sgen, der_sn=der_sn, qmax=F.qmax, pvmask=pv, s=s), open(f'../mvr_{tag}.pkl', 'wb'))
print(f"{tag}: {len(B)} configs ((ii) {sum(n.startswith('II ') for n in B)}, (iii) {sum(n.startswith('III') for n in B)}); ||X0||2={nX:.4f} pu/MVAr; bus count {len(B['T0 base']['nr'])}; Vs={B['T0 base']['Vs']:.4f}; qmax {np.round(F.qmax,3)}; {time.time()-t0:.0f}s")
# certification: normalised rho_bar=0.0728, eps_bar=0.137 (case33bw design values)
V_ = np.array([b['S'] for b in B.values()]); names = list(B)
lam = pair_lam(list(V_)); print(f"vertex-pair min lambda_min(sym)/||X0||^2 = {lam.min()/nX**2:.4f}")
for rb, eb in [(0.0728, 0.137), (0.0728, 0.3), (0.0728, 0.5)]:
    rho, eps = rb*nX**2, eb/nX**2; I = np.eye(6)
    H = np.einsum('iab,jac->ijbc', V_, V_) + rho*I; c = np.linalg.norm(I - eps*H, 2, axis=(2, 3)).max()
    print(f"  rho_bar={rb} eps_bar={eb}: max vertex-pair ||I-eps(Si^T Sj+rho I)|| = {c:.5f}")
dist = sorted((np.linalg.norm(b['S']-B['T0 base']['S'], 2)/nX, n) for n, b in B.items())
print('distance from base: median %.3f, max %.3f (%s); #>0.05: %d' % (np.median([x for x, _ in dist]), dist[-1][0], dist[-1][1], sum(x > 0.05 for x, _ in dist)))
