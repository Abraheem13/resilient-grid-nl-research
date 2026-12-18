import sys; sys.path.insert(0,sys.argv[1]); from rec import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D,F=sys.argv[2],sys.argv[3]; S=pd.read_pickle(f'{D}/sens.pkl'); sbd=pd.read_pickle(f'{D}/sb_feeders.pkl')
fig,ax=plt.subplots(1,2,figsize=(9,3)); PAL=['#257de0','#f47230']
for j,(code,df) in enumerate(S.items()):
    x=df.dvdq.values; idx=pd.date_range('2016-01-01',periods=len(df),freq='h'); s=pd.Series(x,idx)
    f=sbd[code]; net=(f.P-f.PV-f.RESother).values[df.index.values]
    day=s.groupby(s.index.date); between=day.mean().var(); within=day.var().mean()
    M=s.values.reshape(366,24); Xd=M/np.abs(M).mean()
    kb,sil=choose_k(Xd,2,8); km=cluster(Xd,kb); r=recurrence(km.labels_)
    print(code,'dVdQ pu/MVAr mean %.4f p5 %.4f p95 %.4f p95/p5 %.3f CV %.3f'%(x.mean(),np.percentile(x,5),np.percentile(x,95),np.percentile(x,95)/np.percentile(x,5),x.std()/abs(x.mean())),
      'within/between-day var %.2f/%.2f'%(within/(within+between),between/(within+between)),'corr(net,dvdq) %.2f'%np.corrcoef(net,x)[0,1],
      'V min %.3f max %.3f hrs>1.05 %d hrs<0.95 %d'%(df.v.min(),df.v.max(),(df.v>1.05).sum(),(df.v<0.95).sum()),
      'Ksil',kb,{k:round(v,2) for k,v in sil.items()},'dwell med',r['dwell_med'],'persist %.2f iid %.2f'%(r['persistence'],r['iid_persistence']), 'acf_efold_h',acf_efold(x,400), 'dvdq hourly |d| p99 %.4f'%np.percentile(np.abs(np.diff(x)),99))
    d=s.resample('D'); ax[j].fill_between(d.min().index,d.min().values,d.max().values,color=PAL[j],alpha=0.35,lw=0); ax[j].plot(d.mean().index,d.mean().values,color=PAL[j],lw=1.5)
    ax[j].set(title=f'{code}: dV/dQ at remote bus',ylabel='p.u. per MVAr'); ax[j].tick_params(axis='x',rotation=30)
fig.suptitle('SimBench 2016 profiles, hourly AC power flow: daily mean (line) and min-max band',fontsize=9); fig.tight_layout(); fig.savefig(f'{F}/fig5_dvdq_year.png',dpi=130)
