import json, numpy as np, collections
res = json.load(open('results.json')); G = collections.defaultdict(list)
for r in res: G[(r['mode'], r['sn'], r['s'], r['a'])].append(r)
print("mode   sn    s    a    | RLS(all)  RLS(exc)      IV(exc)       | dVdith_rms nexc slope_per_inv(seed0)")
for k in sorted(G):
    L = G[k]; f = lambda key: np.array([x.get(key, np.nan) for x in L])
    print("%-6s %.0e %-4s %-4s | %.2f  %.3f±%.3f  %s | %.1e  %d %s" % (k[0],k[1],k[2],k[3], f('rls_final').mean(), f('rls_exc').mean(), f('rls_exc').std(),
      ("%.3f±%.3f" % (f('iv_exc').mean(), f('iv_exc').std())) if k[3] else "     -     ", f('dV_dither_rms').mean(), L[0]['n_exc'], L[0]['slope_per_inv']))
