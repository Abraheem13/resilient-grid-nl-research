import json, numpy as np, collections
D=json.load(open(__import__('sys').argv[1])); W=[30,120,480,1440,4320,10079]
g=collections.defaultdict(list)
for r in D['iv']: g[(r['f'],r['s'],r['cfg'] is not None,r['a_d'],r['sig'])].append(r)
print('feeder s restcfg a_d sigma_n | median-over-windows IV error (rel ||X0||2), mean over 3 seeds, windows', W, '| sat | Xvar(week)')
for k in sorted(g, key=str):
    rs=g[k]; e=[np.mean([r.get(f'err_{N}',np.nan) for r in rs]) for N in W]
    print(k, ' '.join(f'{x:7.3f}' for x in e), '| sat %.3f'%np.mean([r['sat_frac'] for r in rs]), '| Xvar %.3f'%np.mean([r['Xvar'] for r in rs]), 'V %.3f-%.3f'%(min(r['Vrange'][0] for r in rs),max(r['Vrange'][1] for r in rs)))
print('\nDither voltage signature (closed loop, paired vs a_d=0, sigma_n=2e-3), mean over seeds:')
s=collections.defaultdict(list)
for r in D['sig']: s[(r['f'],r['s'],r['cfg'] is not None,r['a_d'])].append(r)
for k in sorted(s,key=str):
    rs=s[k]; print(k, {m: round(float(np.mean([r[m] for r in rs])),5) for m in ['dV_rms','dV_p99','dV_max','dVstep_max','dQ_abs_mean']})
