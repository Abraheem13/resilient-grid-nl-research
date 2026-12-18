import json,sys
D=sys.argv[1]; f=json.load(open(f'{D}/feeder_summary.json')); t=json.load(open(f'{D}/tso_summary.json'))
rows=[]
def r(n): return f'{n:.2f}' if isinstance(n,float) else str(n)
print('| dataset | days | K* (sil) | sil@6 | K* dwell med/p90 | K6 dwell med/p90 (d) | K6 gap med/p90/max (d) | K6 regimes returning after >=7/30/90 d | K6 returns >=30 d | K6 persistence (iid) | Cramer V | in-family K*/K6 | dist ratio K6 | missing |')
for k,v in list(f.items())+list(t.items()):
    rec=v.get('rec') or v.get('daily_rec'); r6=v.get('rec_k6') or v.get('daily_rec_k6'); cp=v.get('cross_year') or v.get('half_year') or v.get('daily_cross'); c6=v.get('cross_k6') or v.get('half_k6') or v.get('daily_cross_k6')
    sil=v.get('sil') or v.get('daily_sil'); K=v.get('k_sil') or v.get('daily_k_sil'); nd=v.get('valid_days') or v.get('n_days') or 366
    print(f"| {k} | {nd} | {K} ({sil[str(K)]}) | {sil['6']} | {rec['dwell_med']:.0f}/{rec['dwell_p90']:.0f} | {r6['dwell_med']:.0f}/{r6['dwell_p90']:.0f} | {r6['gap_med']:.0f}/{r6['gap_p90']:.0f}/{r6['gap_max']:.0f} | {r6['regimes_return_after_ge7']}/{r6['regimes_return_after_ge30']}/{r6['regimes_return_after_ge90']} | {r6['returns_ge30']} | {r6['persistence']:.2f} ({r6['iid_persistence']:.2f}) | {r6['cramers_v']:.2f} | {cp['in_family']:.2f}/{c6['in_family']:.2f} | {c6['dist_ratio']:.2f} | {r6['missing_frac']:.2f} |")
print()
print('| feeder | rev-flow time share | rev-flow days | rev-flow episode dwell med (h) | episodes | ADF p / KPSS p (daily mean) | same, deseasoned | ACF e-fold (h) |')
for k,v in f.items():
    rd=v.get('revflow_days_frac', v.get('revflow_days')); ac=v.get('acf_efold_h', v.get('acf_efold_15min'))
    print(f"| {k} | {v['revflow_frac']:.2f} | {rd} | {v['revflow_dwell_med_h']:.2f} | {v['revflow_runs']} | {v['stat_daily_mean']['adf_p']:.3f} / {v['stat_daily_mean']['kpss_p']:.3f} | {v['stat_deseason']['adf_p']:.3f} / {v['stat_deseason']['kpss_p']:.3f} | {ac} |")
print()
print('| TSO | coverage | longest contiguous (h) | mean VRE share by year 2015..2019 | state occupancy [<15,15-30,30-50,>50%] | dwell med/p90/max (h) | gap med/p90 (h), max (d) | states returning after >=7/30/90 d | transitions/day | persistence (iid) | |dv| p99 per h | ACF e-fold (h) | ADF/KPSS daily v | deseasoned |')
for k,v in t.items():
    h=v['hourly_state_rec']
    print(f"| {k} | {v['coverage']:.3f} | {v['longest_contig_h']} | {', '.join(str(x) for x in v['v_mean_by_year'].values())} | {v['state_occ']} | {h['dwell_med']*24:.0f}/{h['dwell_p90']*24:.0f}/{h['dwell_max']*24:.0f} | {h['gap_med']*24:.0f}/{h['gap_p90']*24:.0f}, {h['gap_max']:.1f} | {h['regimes_return_after_ge7']}/{h['regimes_return_after_ge30']}/{h['regimes_return_after_ge90']} | {v['trans_per_day']:.2f} | {h['persistence']:.2f} ({h['iid_persistence']:.2f}) | {v['dv_p99']:.3f} | {v['acf_efold_h']} | {v['stat_v_daily']['adf_p']:.1e}/{v['stat_v_daily']['kpss_p']:.2f} | {v['stat_v_deseason']['adf_p']:.1e}/{v['stat_v_deseason']['kpss_p']:.2f} |")
for k,v in t.items(): print(k,'K6 count by year', v['k6_count_by_year'])
