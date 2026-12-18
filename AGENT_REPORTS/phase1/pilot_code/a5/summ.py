import json, numpy as np, collections
res = json.load(open('results.json'))
G = collections.defaultdict(list)
for r in res: G[(r['mode'], r['sn'], r['s'], r['a'])].append(r)
print("mode   sn     s    a    | RLS_final        RLS_med2h  diagErr  LS      IV      | invcond_med  win<1e-3 slope  alldb")
for k in sorted(G):
    L = G[k]; f = lambda key: np.array([x.get(key, np.nan) for x in L])
    print("%-6s %.0e %-4s %-4s | %.3f±%.3f  %.3f  %.3f  %.3f  %s | %.1e  %.2f  %.2f  %.2f" % (k[0], k[1], k[2], k[3],
        f('rls_final').mean(), f('rls_final').std(), f('rls_2ndhalf').mean(), f('rls_diag').mean(), f('ls').mean(),
        ("%.3f±%.3f" % (f('iv').mean(), f('iv').std())) if k[3] else "  -        ",
        np.median(f('invcond_med')), f('win_invcond_lt_1e-3').mean(), f('frac_slope').mean(), f('frac_all_db').mean()))
x = [r for r in res if r['mode']=='static' and r['a']==0 and r['s']==1 and r['sn']==5e-4][0]
print("static a=0 diag_hat seed0:", x['diag_hat'], " -1/k =", -0.06/0.44/0.06*0.06)
