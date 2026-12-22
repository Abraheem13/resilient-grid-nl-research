import time, numpy as np
from sim import *
Xc, rc = cheb_centre(BANK); print('cheb radius of union bank (rel ||X0_AC||):', round(rc, 3))
t0 = time.time(); o = run(100, 600, 120, [(0, 'T0 base'), (60, F3[5])], BANK, Xc=Xc)
print('time per step %.1f ms' % ((time.time()-t0)/120*1e3))
for m, J, VM, vmin, vmax in zip(METHODS, o['J'], o['VM'], o['Vmin'], o['Vmax']): print(f"{m:14s} J={J:.4f} VM={VM:.0f} Vmin={vmin:.3f} Vmax={vmax:.3f}")
print(o['ktrace'][55:75:2], F3[5])
