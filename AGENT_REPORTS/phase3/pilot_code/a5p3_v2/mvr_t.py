import time, numpy as np, mvr_sim as S
S.XC, r = S.cheb_centre(); t0 = time.time(); o = S.run(100, 660, 120, [(0, 'T0 base'), (60, 'III f74 199')])
print('ms/step %.1f' % ((time.time()-t0)/120*1e3)); J = o['Jt'][60:].sum(0); print(dict(zip(S.METHODS, np.round(J/J[0]*100, 2)))); print('VM', o['VMt'][60:].sum(0), 'sat', np.round(o['sat'], 2), 'idacc', round(o['idacc'], 2))
