import pickle, numpy as np, sys
from g1lib import n2, dir_residual, pair_lam
for tag in ['case33bw','mvrural_x2','mvrural_x3']:
    D=pickle.load(open(f'fam3_{tag}.pkl','rb')); X=D['X']; n0=n2(D['X0'])
    rows=[]
    for (cfg,op),Xc in X.items():
        if cfg=='base': continue
        Xb=X[('base',op)]; e,c=dir_residual(Xc,Xb); rows.append((n2(Xc-Xb)/n0, e/n0, c))
    r=np.array(rows)
    print(tag, 'n0=%.4g'%n0, 'N vertices',len(r), 'dist med %.3f p90 %.3f max %.3f'%(np.median(r[:,0]),np.percentile(r[:,0],90),r[:,0].max()),
          '| dir-res med %.3f p90 %.3f max %.3f'%(np.median(r[:,1]),np.percentile(r[:,1],90),r[:,1].max()), '| c range %.2f-%.2f'%(r[:,2].min(),r[:,2].max()))
    for th in [0.02,0.05,0.1,0.2]: print('   frac dir-res >',th, round(np.mean(r[:,1]>th),3))
    Xs=[v/n0 for v in X.values()]; L=pair_lam(Xs); print('   rho_bar needed (all vertices incl base ops):', round(max(0,-L.min()),4))
