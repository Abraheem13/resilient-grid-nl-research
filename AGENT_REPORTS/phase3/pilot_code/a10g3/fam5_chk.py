# A10 Gate 3: 33-ii family ceiling as a 5-cluster mean: per-config means and a t-interval (df 4), frozen and rho 0.15 files
import pickle, sys, numpy as np
from scipy import stats
for f in sys.argv[1:]:
    d=pickle.load(open(f,'rb')); R=d['res']; M=list(d['methods']); mi={m:i for i,m in enumerate(M)}
    rs=[r for r in R if r['fam']=='ii' and r['seed']==100]
    def c(r,m): s=slice(r['ev'],r['ev']+120); J=r['Jt'][s].sum(0); return (J[mi[m]]-J[mi['oracle_bank']])/J[mi['nocontrol']]*100
    for m in ('lib_ML','IMM'):
        ks=sorted(set(r['key'] for r in rs)); mu=np.array([np.mean([c(r,m) for r in rs if r['key']==k]) for k in ks])
        se=mu.std(ddof=1)/np.sqrt(len(mu)); t=stats.t.ppf(0.975,len(mu)-1)
        print(f"{f.split('/')[-1]} {m}: config means {dict(zip(ks,np.round(mu,3)))}; mean {mu.mean():.3f}; t95 [{mu.mean()-t*se:.3f}, {mu.mean()+t*se:.3f}]")
