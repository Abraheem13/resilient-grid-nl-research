import time
from ivsim import run
for f,s in [('case33bw',None),('mvrural',2.0)]:
    t=time.time(); r=run((f,s,None,0.1,2e-3,0,1)); print(f, '%.1fs'%(time.time()-t), {k:round(v,3) for k,v in r.items() if k.startswith('err_') and 'p90' not in k}, r['Vrange'], 'sat',round(r['sat_frac'],3),'Xvar',round(r['Xvar'],3))
