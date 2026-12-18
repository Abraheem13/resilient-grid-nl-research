import sys; sys.path.insert(0,sys.argv[1]); from rec import *
import json
D=sys.argv[2]; R={}
hh=pd.read_pickle(f'{D}/hh15_sub.pkl'); itp=pd.read_pickle(f'{D}/hh15_interp.pkl').fillna('')
def pw(c):
    s=hh[c].diff()*4; s[s<0]=np.nan; s[s>50]=np.nan; return s
def daymat(s, spd):
    df=pd.DataFrame({'v':s.values,'d':s.index.floor('D') if hasattr(s.index,'floor') else s.index//spd})
    g=df.groupby('d')['v']; M=g.apply(lambda x: x.values if len(x)==spd and not np.isnan(x.values).any() else None).dropna()
    return np.vstack(M.values), np.array(M.index)
summ={}
for h in ['residential3','residential4','residential6']:
    cols=[f'DE_KN_{h}_grid_import',f'DE_KN_{h}_grid_export',f'DE_KN_{h}_pv']
    net=(pw(cols[0])-pw(cols[1])); pv=pw(cols[2])
    bad=itp.str.contains('|'.join(cols)); net[bad]=np.nan; pv[bad]=np.nan
    net.index=net.index.tz_convert('Europe/Berlin'); pv.index=net.index
    # hourly-averaged daily profiles; drop DST days
    Mn,dn=daymat(net,96); Mp,dp=daymat(pv,96)
    common=np.intersect1d(dn,dp); Mn=Mn[np.isin(dn,common)]; Mp=Mp[np.isin(dp,common)]; days=pd.DatetimeIndex(common); days=days.tz_localize(None) if days.tz is not None else days
    Xn=Mn.reshape(len(Mn),24,4).mean(2); Xp=Mp.reshape(len(Mp),24,4).mean(2)
    sc=np.percentile(np.abs(Xn),99); X=np.hstack([Xn/sc, Xp/np.percentile(Xp,99)])
    kb,sil=choose_k(X); km=cluster(X,kb); lab=km.labels_
    # label sequence on calendar grid: gaps (missing days) break runs -> insert -1 placeholders
    full=pd.Series(-1,index=pd.date_range(days.min(),days.max(),freq='D'))
    full[days]=lab
    seq=full.values
    rr=recurrence(seq)
    km6=cluster(X,6); f6=pd.Series(-1,index=full.index); f6[days]=km6.labels_; r6=recurrence(f6.values); c6=cross_period(X[:min(365,len(X)//2)],X[min(365,len(X)//2):],6)

    n1=min(365,len(X)//2); cp=cross_period(X[:n1],X[n1:],kb)
    # reverse-flow regime at 15-min
    rf=(net<-0.05).astype(float); rf[net.isna()]=np.nan
    rfv=rf.dropna(); rrf=recurrence(rfv.values.astype(int), unit=0.25/24)
    rfday=rfv.groupby(rfv.index.date).max()
    st=stationarity(Xn.mean(1)); st_d=stationarity(deseason(Xn.mean(1)))
    summ[h]=dict(valid_days=len(X), span=f'{days.min().date()}..{days.max().date()}', calendar_days=len(full), k_sil=kb,
        sil={k:round(v,3) for k,v in sil.items()}, rec=rr, cross_year=cp, rec_k6=r6, cross_k6=c6,
        revflow_frac=float(rfv.mean()), revflow_dwell_med_h=rrf['dwell_med']*24, revflow_runs=rrf['n_runs'],
        revflow_days_frac=float(rfday.mean()), stat_daily_mean=st, stat_deseason=st_d, acf_efold_15min=acf_efold(net.dropna().values,200)*0.25)
    np.save(f'{D}/hh_{h}_cent.npy', km.cluster_centers_); np.save(f'{D}/hh_{h}_cent6.npy', km6.cluster_centers_); f6.to_pickle(f'{D}/hh_{h}_lab6.pkl'); pd.Series(seq,index=full.index).to_pickle(f'{D}/hh_{h}_lab.pkl')
# SimBench feeders
sbd=pd.read_pickle(f'{D}/sb_feeders.pkl'); idx=pd.date_range('2016-01-01',periods=35136,freq='15min')
for code,df in sbd.items():
    df.index=idx; net=df.P-df.PV-df.RESother
    M=net.values.reshape(366,96); X=M.reshape(366,24,4).mean(2); X=X/np.percentile(np.abs(X),99)
    kb,sil=choose_k(X); km=cluster(X,kb); lab=km.labels_
    r=recurrence(lab); cp=cross_period(X[:183],X[183:],kb); km6=cluster(X,6); r6=recurrence(km6.labels_); c6=cross_period(X[:183],X[183:],6)
    rf=(net<0).astype(int); rrf=recurrence(rf.values,unit=0.25/24)
    st=stationarity(X.mean(1)); st_d=stationarity(deseason(X.mean(1)))
    # profile-family check: number of distinct load profile types (repeats of standard profiles)
    summ[code]=dict(k_sil=kb, sil={k:round(v,3) for k,v in sil.items()}, rec=r, half_year=cp, rec_k6=r6, half_k6=c6, revflow_frac=float(rf.mean()),
        revflow_dwell_med_h=rrf['dwell_med']*24, revflow_runs=rrf['n_runs'], revflow_days=int(rf.groupby(idx.date).max().sum()),
        stat_daily_mean=st, stat_deseason=st_d, acf_efold_h=acf_efold(net.values,400)*0.25)
    np.save(f'{D}/sb_{code}_cent.npy',km.cluster_centers_); np.save(f'{D}/sb_{code}_lab.npy',lab); np.save(f'{D}/sb_{code}_lab6.npy',km6.labels_); np.save(f'{D}/sb_{code}_cent6.npy',km6.cluster_centers_)
json.dump(summ,open(f'{D}/feeder_summary.json','w'),indent=1,default=float)
