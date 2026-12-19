# FR R5 check: coverage of 95% CIs for a paired mean difference with D schedule draws x 10 seeds.
# Model: delta_{d,s} = mu + u_d + e_{d,s}; u_d ~ N(0, su^2) (schedule effect), e ~ N(0, 1).
# (H) two-level hierarchical percentile bootstrap (resample draws, then seeds within draws): target mu (unconditional).
# (S) stratified bootstrap (draws fixed, resample seeds within draws): target mu + mean(u_d) (conditional on drawn schedules).
import numpy as np
rng = np.random.default_rng(7); S = 10; B = 500; R = 1500
def run(D, su):
    covH = covS_unc = covS_cond = 0; wH = []
    for _ in range(R):
        u = su*rng.standard_normal(D); x = u[:, None] + rng.standard_normal((D, S)); cond = u.mean()
        di = rng.integers(0, D, (B, D)); si = rng.integers(0, S, (B, D, S))
        bh = x[di[:, :, None], si].mean((1, 2))
        bs = x[np.arange(D)[None, :, None], si].mean((1, 2))
        lh, hh = np.percentile(bh, [2.5, 97.5]); ls, hs = np.percentile(bs, [2.5, 97.5])
        covH += lh <= 0 <= hh; covS_unc += ls <= 0 <= hs; covS_cond += ls <= cond <= hs; wH.append(hh - lh)
    return covH/R, covS_unc/R, covS_cond/R
print('D  su  | hier.boot cover(mu) | strat.boot cover(mu) | strat.boot cover(conditional mean)')
for D in (3, 5):
    for su in (0.0, 0.3, 1.0):
        h, su_, sc = run(D, su); print('%d  %.1f |        %.3f        |        %.3f         |        %.3f' % (D, su, h, su_, sc))
