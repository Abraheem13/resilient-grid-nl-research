import time, numpy as np, io, contextlib
t0 = time.time()
import sim2 as S
import deltaout as D
print('init %.1f s; ||X0||=%.4f (A7 1.0636); rel diff to A7 X0 %.2e; rho %.4f alpha %.4f; HO %s' % (time.time()-t0, S.N0, np.linalg.norm(S.X0-D.X0m,2)/S.N0, S.RHO, S.ALPHA, S.HO))
print('droop screen', S.droop_screen())
print('bank projection moved max %.4f (rel ||X0||)' % max(np.linalg.norm(S.SB[k,a]-S.PSB[k,a],2)/S.N0 for k in range(len(S.NAMES)) if S.NAMES[k] in S.BANK for a in range(len(S.AL))))
Xc = S.cheb(S.BANK); t0 = time.time()
c = S.F3[0]; o = S.run(7, 420, 30, [(0, 'T0 base'), (10, c)], S.BANK, 1, Xc, 10, reconnect=(0,))
print('30 steps %.1f s' % (time.time()-t0), o['Jt'].sum(0).round(4), o['dout_U2'].max())
