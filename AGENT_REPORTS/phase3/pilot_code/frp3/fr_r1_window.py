# FR R1 check: minimum post-event data window each case33bw (iii) configuration needs before a dithered IV learner
# can see it (directional residual > pooled IV error), from A7's measured scaling err ~ sigma_n/(a_d sqrt(N)).
import json, numpy as np
d = json.load(open('a7_gate.json'))['case33bw']
res = np.array(sorted(d['iii']['cfg_dir'].values(), reverse=True))
g = d['gate']
e2h = g['iii|N=120|a_d=0.1|sig=0.002']['iv_err']; e24 = g['iii|N=1440|a_d=0.1|sig=0.002']['iv_err']
print('A7 IV err, a_d=0.10, sigma=2e-3: 2h %.3f, 24h %.3f; ratio %.2f (1/sqrt(12)=%.2f expected 3.46x)' % (e2h, e24, e2h/e24, 1/np.sqrt(12)))
print('residuals top5', np.round(res[:5], 3), 'median %.3f' % np.median(res))
for ad in (0.10, 0.20):
    e = e2h*0.10/ad
    Nneed = 120*(e/res)**2      # minutes of post-event data needed
    print('a_d=%.2f: 2h-error %.3f; configs visible within 2h %d, 4h %d, 8h %d, 24h %d (of %d); median window needed %.0f min' % (
        ad, e, (Nneed <= 120).sum(), (Nneed <= 240).sum(), (Nneed <= 480).sum(), (Nneed <= 1440).sum(), len(res), np.median(Nneed)))
print('margin of the single 2h pass at a_d=0.10: %.1f %%' % (100*(res[0]/e2h - 1)))
print('sigma_n at which the 2h pass vanishes (a_d=0.10): %.2e' % (2e-3*res[0]/e2h))
