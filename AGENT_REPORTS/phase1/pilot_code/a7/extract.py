import pandas as pd, sys
dl=sys.argv[1]
cols=pd.read_csv(f'{dl}/ts60.csv',nrows=0).columns
keep=['utc_timestamp']+[c for c in cols if any(c.startswith(p) for p in ('DE_load_actual','DE_solar_generation','DE_wind_generation','DE_solar_capacity','DE_wind_capacity','NL_load_actual','NL_solar_generation','NL_wind','GB_GBN_load_actual','GB_GBN_solar_generation','GB_GBN_wind_generation','ES_load_actual','ES_solar_generation','ES_wind_onshore_generation'))]
ts=pd.read_csv(f'{dl}/ts60.csv',usecols=keep,parse_dates=['utc_timestamp'],index_col=0)
print(ts.shape); print(ts.notna().mean().round(3).to_string())
ts.to_pickle(f'{dl}/ts60_sub.pkl')
hc=pd.read_csv(f'{dl}/hh15.csv',nrows=0).columns
hk=['utc_timestamp']+[c for c in hc if ('residential' in c or 'public' in c or 'industrial' in c) and any(c.endswith(s) for s in ('grid_import','grid_export','_pv','pv_1','pv_2','pv_roof','pv_facade'))]
hh=pd.read_csv(f'{dl}/hh15.csv',usecols=hk,parse_dates=['utc_timestamp'],index_col=0)
print(hh.shape, hh.index.min(), hh.index.max())
print(hh.notna().sum().to_string())
hh.to_pickle(f'{dl}/hh15_sub.pkl')
