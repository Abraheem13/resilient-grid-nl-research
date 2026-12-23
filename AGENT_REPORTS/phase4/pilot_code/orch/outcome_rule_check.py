import numpy as np
from cvvbench.protocol import stats as S, outcomes as O
rng=np.random.default_rng(1); from collections import Counter
def sim(gap, sd_draw, sd_seed, R=300, true=0.0, vm_sd=None):
    c=Counter()
    for _ in range(R):
        p=S.Paired({d: true+rng.normal(0,sd_draw)+rng.normal(0,sd_seed,(1,10)) for d in range(5)})
        iv=S.intervals(p,rng,B=300); vm=None
        if vm_sd is not None:
            q=S.Paired({d: rng.normal(0,vm_sd)+rng.normal(0,vm_sd,(1,10)) for d in range(5)}); vm=S.intervals(q,rng,B=300)
        c[O.decide(O.Contrast('x','y',iv,gap,vm=vm)).code]+=1
    return {k:round(v/R,2) for k,v in c.items()}
print('true diff 0, gap 0.00:', sim(0.0,.01,.01)); print('true diff 0, gap 0.02:', sim(0.02,.01,.01)); print('true diff 0, gap 0.19:', sim(0.19,.01,.01))
print('true +0.03 (worse by 0.03 %, far inside +-0.25), gap 0.19:', sim(0.19,.01,.01,true=.03))
print('cost tie, VM diff 0 but noisy (sd 1.5):', sim(0.19,.01,.01,vm_sd=1.5))
