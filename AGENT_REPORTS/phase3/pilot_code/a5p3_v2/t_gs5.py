import time, numpy as np, gs5_sim as S
t = time.time(); S.XC = S.cheb(); print('init+cheb %.1f s; screen %s; V_ref %.3f; bank proj moved max %.4f' % (time.time()-t, S.droop_screen(), S.VREF, max(np.linalg.norm(S.SB[k]-S.B[n]['S'], 2)/S.nX for k, n in enumerate(S.BANK))))
t = time.time(); o = S.run(37, 300, 30, [(0, 'T0 base'), (10, S.BANK[-1])], 10, 1); print('30 steps %.1f s' % (time.time()-t), (o['Jt'].sum(0)/o['Jt'][:, 0].sum()).round(3), o['dU2'].max())
