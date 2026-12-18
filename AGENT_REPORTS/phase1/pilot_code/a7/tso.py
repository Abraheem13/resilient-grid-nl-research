import sys; sys.path.insert(0,sys.argv[1]); from rec import *
import json
D=sys.argv[2]; ts=pd.read_pickle(f'{D}/ts60_sub.pkl'); ts=ts.loc['2015-01-01':'2019-12-31 23:00']
spec={'DE':('DE_load_actual_entsoe_transparency','DE_solar_generation_actual',['DE_wind_generation_actual']),
 'NL':('NL_load_actual_entsoe_transparency','NL_solar_generation_actual',['NL_wind_onshore_generation_actual','NL_wind_offshore_generation_actual']),
 'GB':('GB_GBN_load_actual_entsoe_transparency','GB_GBN_solar_generation_actual',['GB_GBN_wind_generation_actual']),
 'ES':('ES_load_actual_entsoe_transparency','ES_solar_generation_actual',['ES_wind_onshore_generation_actual'])}
bins=[0,0.15,0.30,0.50,np.inf]; S={}; store={}
for c,(lc,sc,wc) in spec.items():
    L=ts[lc].interpolate(limit=3); Sg=ts[sc].interpolate(limit=3).clip(lower=0); W=ts[wc].sum(1,min_count=len(wc)).interpolate(limit=3)
    v=(Sg+W)/L; v[(L<=0)]=np.nan
    ok=v.notna(); cov=float(ok.mean())
    # hourly state sequence (only on the longest contiguous valid stretch to keep runs honest)
    grp=(~ok).cumsum(); seg=v[ok].groupby(grp[ok]).size(); g0=seg.idxmax(); vv=v[ok][grp[ok]==g0]
    st_lab=np.digitize(vv.values,bins)-1
    rh=recurrence(st_lab,unit=1/24)
    yr=v.groupby(v.index.year).mean()
    # daily mix-day clustering
    df=pd.DataFrame({'L':L/L.quantile(.99),'W':W/L.quantile(.99),'S':Sg/L.quantile(.99)})
    df['d']=df.index.floor('D'); df['h']=df.index.hour
    P=df.pivot_table(index='d',columns='h',values=['L','W','S']).dropna()
    X=P.values; days=P.index
    kb,sil=choose_k(X); km=cluster(X,kb); lab=km.labels_
    full=pd.Series(-1,index=pd.date_range(days.min(),days.max(),freq='D')); full[days]=lab
    rd=recurrence(full.values)
    tr=days.year<=2016; cp=cross_period(X[tr],X[~tr],kb)
    km6=cluster(X,6); f6=pd.Series(-1,index=full.index); f6[days]=km6.labels_; rd6=recurrence(f6.values)
    cp6=cross_period(X[tr],X[~tr],6)
    per_year_regimes=pd.crosstab(days.year,km6.labels_).astype(int).to_dict()
    dm=v.resample('D').mean()
    S[c]=dict(coverage=cov, longest_contig_h=int(len(vv)), v_mean_by_year={int(k):round(x,3) for k,x in yr.items()},
        state_occ=[round(float(np.mean(st_lab==i)),3) for i in range(4)], hourly_state_rec=rh,
        trans_per_day=rh['n_runs']/(len(vv)/24), dv_p99=float(vv.diff().abs().quantile(.99)), dv_max=float(vv.diff().abs().max()),
        acf_efold_h=acf_efold(vv.values,500),
        daily_k_sil=kb, daily_sil={k:round(x,3) for k,x in sil.items()}, daily_rec=rd, daily_cross=cp,
        daily_rec_k6=rd6, daily_cross_k6=cp6, k6_count_by_year=per_year_regimes,
        stat_v_daily=stationarity(dm.values), stat_v_deseason=stationarity(deseason(dm.interpolate().values)),
        n_days=len(X))
    store[c]=dict(v=v, lab6=f6, cent6=km6.cluster_centers_)
pd.to_pickle(store,f'{D}/tso_store.pkl')
json.dump(S,open(f'{D}/tso_summary.json','w'),indent=1,default=float)
for c,s in S.items():
    print('==',c,'cov',round(s['coverage'],3),'contig_h',s['longest_contig_h'],'v by yr',s['v_mean_by_year'],'occ',s['state_occ'])
    print(' hourly',{k:round(x,2) for k,x in s['hourly_state_rec'].items()})
    print(' trans/day',round(s['trans_per_day'],2),'dv p99',round(s['dv_p99'],3),'max',round(s['dv_max'],3),'acf_efold_h',s['acf_efold_h'])
    print(' daily K',s['daily_k_sil'],s['daily_sil'])
    print(' daily rec',{k:round(x,2) for k,x in s['daily_rec'].items()}); print(' cross',s['daily_cross'])
    print(' K6 rec',{k:round(x,2) for k,x in s['daily_rec_k6'].items()}); print(' K6 cross',s['daily_cross_k6'])
    print(' stat',s['stat_v_daily'],s['stat_v_deseason'])
