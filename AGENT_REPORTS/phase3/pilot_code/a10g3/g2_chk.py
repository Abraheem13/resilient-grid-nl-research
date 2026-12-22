# A10 Gate 3: independent recompute of K2-condition G2 ceilings from A5's raw result pickles (own bootstrap, own aggregation)
import pickle, sys, numpy as np
from collections import defaultdict
f=sys.argv[1]; d=pickle.load(open(f,'rb')); R=d['res']; M=list(d['methods']); mi={m:i for i,m in enumerate(M)}
print(f, 'rho',round(d['rho'],4),'alpha',round(d['alpha'],4),'windows',len(R),'fams',sorted(set(r['fam'] for r in R)),'seeds',sorted(set(r['seed'] for r in R)))
NL=['B0_X0','cheb_centre','lib_ML','IMM']; rng=np.random.default_rng(12345)
def win(r): s=slice(r['ev'],r['ev']+120); return r['Jt'][s].sum(0), r['VMt'][s].sum(0)
def cboot(v,keys,B=5000):
    g=defaultdict(list)
    for k,x in zip(keys,v): g[k].append(x)
    G=[np.array(x) for x in g.values()]; n=len(G)
    m=[np.concatenate([G[i] for i in rng.integers(n,size=n)]).mean() for _ in range(B)]
    return np.percentile(m,[2.5,97.5]), n
def rep(name,sel,ck):
    rs=[r for r in R if sel(r)]
    if not rs: return
    JV=[win(r) for r in rs]; J=np.array([x[0] for x in JV]); VM=np.array([x[1] for x in JV]); rel=J/J[:,[mi['nocontrol']]]*100
    keys=[r[ck] for r in rs]; o=mi['oracle_bank']
    print(f"\n== {name}: n={len(rs)} windows")
    for m in NL:
        c=rel[:,mi[m]]-rel[:,o]; (lo,hi),nc=cboot(c,keys); ros=(J[:,mi[m]].sum()-J[:,o].sum())/J[:,mi['nocontrol']].sum()*100
        print(f"  {m:12s}-U1: per-window mean {c.mean():.3f} [{lo:.3f},{hi:.3f}] ({nc} clusters); ratio-of-sums {ros:.3f}; median {np.median(c):.3f}; dVM {(VM[:,mi[m]]-VM[:,o]).mean():.3f}")
    best=min(NL,key=lambda m:rel[:,mi[m]].mean()); print('  best NL (chosen after run):',best)
cells=[('33-ii family seed 100',lambda r:r['fam']=='ii' and r['seed']==100,'key'),('33-ii-T5 all seeds',lambda r:r['fam']=='ii' and r['key'].startswith('T5'),'day'),('33-iii all',lambda r:r['fam']=='iii','key')]
if 'mvr' in f:
    cells=[('MV (ii) seed 100',lambda r:r['fam']=='ii' and r['seed']==100,'key'),('MV (iii)',lambda r:r['fam']=='iii','key')]
for c in cells: rep(*c)
