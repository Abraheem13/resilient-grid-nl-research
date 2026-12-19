# A10: static excess cost of the OFO fixed point with a wrong sensitivity, vs rho (A5 bank, case33bw, 10-MVA pu)
import numpy as np
d = np.load('/tmp/claude-0/s/127954732872/scratchpad/a10p3/a5/lib.npz'); S, AL, names = d['S'], d['AL'], list(d['names'])
a1 = list(AL).index(1.0); base = S[0, a1]; nX = np.linalg.norm(base, 2)
rng = np.random.default_rng(0); W = 0.04*np.ones((6, 1)) + 0.01*rng.standard_normal((6, 400))   # over-voltage disturbances (p.u.)
def J(q, X, w, rho): v = w + X@q; return 0.5*(v**2).sum(0) + 0.5*rho*(q**2).sum(0)
def qfix(Xh, X, w, rho): return -np.linalg.solve(Xh.T@X + rho*np.eye(6), Xh.T@w)     # OFO fixed point with estimate Xh, plant X
rows = []
for k, n in enumerate(names):
    if k == 0: continue
    X = S[k, a1]; e = np.linalg.norm(X - base, 2)/nX
    for rho in (0.01, 0.03, 0.1, 0.3):
        Jnc = J(np.zeros((6, W.shape[1])), X, W, rho); Jt = J(qfix(X, X, W, rho), X, W, rho); Jb = J(qfix(base, X, W, rho), X, W, rho)
        rows.append((n, e, rho, np.mean((Jb - Jt)/Jnc)*100, np.mean(Jt/Jnc)*100))
import collections
for rho in (0.01, 0.03, 0.1, 0.3):
    r = [x for x in rows if x[2] == rho]; ex = np.array([x[3] for x in r]); es = np.array([x[1] for x in r])
    big = [x for x in r if x[1] > 0.3]
    print('rho=%.2f: excess cost of base-X fixed point, mean %.3f %% / max %.3f %% of J_nc (configs with error>30%%: mean %.3f %%); controlled cost %.1f %% of J_nc' % (rho, ex.mean(), ex.max(), np.mean([x[3] for x in big]), np.mean([x[4] for x in r])))
t5 = [x for x in rows if x[0].startswith('T5')]; print('T5 (error %.2f):' % t5[0][1], ['rho %.2f: %.3f %%' % (x[2], x[3]) for x in t5])
