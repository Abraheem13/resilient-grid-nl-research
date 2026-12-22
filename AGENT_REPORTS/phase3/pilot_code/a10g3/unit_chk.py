# A10 Gate 3: 33-iii K0 unit (f31 c35) at the frozen controller; per-config ranking; seed structure
import pickle, sys, numpy as np
from collections import defaultdict
d=pickle.load(open(sys.argv[1],'rb')); R=d['res']; M=list(d['methods']); mi={m:i for i,m in enumerate(M)}
r3=[r for r in R if r['fam']=='iii']; print('example keys', sorted(set(r['key'] for r in r3))[:6], 'seeds', sorted(set(r['seed'] for r in r3)))
def c(r,m): s=slice(r['ev'],r['ev']+120); J=r['Jt'][s].sum(0); return (J[mi[m]]-J[mi['oracle_bank']])/J[mi['nocontrol']]*100
g=defaultdict(list)
for r in r3: g[r['key']].append(r)
rows=[]
for k,rs in g.items():
    best=min(['B0_X0','cheb_centre','lib_ML','IMM'],key=lambda m: np.mean([c(r,m) for r in rs]))
    rows.append((np.mean([c(r,'lib_ML') for r in rs]), np.mean([c(r,'IMM') for r in rs]), k, len(rs)))
rows.sort(reverse=True)
for x in rows[:6]: print(f"  {x[2]}: lib_ML {x[0]:.3f}  IMM {x[1]:.3f}  n={x[3]}")
for x in rows:
    if '31' in str(x[2]) and '35' in str(x[2]): print('UNIT', x)
