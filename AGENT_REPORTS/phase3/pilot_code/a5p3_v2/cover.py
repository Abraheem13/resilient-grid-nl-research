# covering radius of the truth sample: hold-out truth -> nearest main sample (Frobenius >= spectral), rel ||X0||
import numpy as np, sys, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import env_gen as G
m = G.main.reshape(len(G.main), -1); h = G.hold.reshape(len(G.hold), -1)
d = np.array([np.sqrt(((m - x)**2).sum(1)).min() for x in h]); print(f"hold-out -> nearest main sample, Frobenius (upper bound on spectral): max {d.max():.4f}, p99 {np.percentile(d,99):.4f}, median {np.median(d):.4f}")
