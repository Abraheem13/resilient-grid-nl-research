# A6 Gate 3: wolfe2 warm-start cost vs per-tick movement of an exterior estimate; and the error after projection.
import sys, io, contextlib, time, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a6g3/code')
sys.path.insert(0, '/home/user/resilient-grid-nl-research/AGENT_REPORTS/phase3/pilot_code/a8p3_v2')
from wolfe2 import Hull
with contextlib.redirect_stdout(io.StringIO()):
    import sim as SM, deltaout as D
rng = np.random.default_rng(7)
n0 = np.linalg.norm(D.X0m, 2)
V33 = np.vstack([np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/VC612.npy'), (D.X0m/n0)[None]])
VMV = np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/VMV_mvr_x2.npy')
TMV = np.load('/tmp/claude-0/s/127954732872/scratchpad/a6g3/envMV_x2.npz')['hold']
def unit():
    E = rng.standard_normal((6, 6)); return E/np.linalg.norm(E, 2)
X0 = D.X0m/n0
for nm, V, base in (('case33bw', V33, X0 + 0.004*unit()), ('MV-rural x2', VMV, TMV[0])):
    print(nm)
    for lev, step in ((0.01, 1e-5), (0.01, 1e-4), (0.01, 1e-3), (0.01, 3e-3), (0.05, 3e-3)):
        H = Hull(V, 1.0); E = lev*unit(); tt = []; ni = []
        for t in range(1440):
            E = E + step*unit(); E *= lev/np.linalg.norm(E, 2)      # random walk on the sphere of radius lev
            t0 = time.perf_counter(); P, S, w = H.proj(base + E); tt.append(time.perf_counter() - t0); ni.append(len(S))
        tt = np.array(tt)*1e3
        print(f"  error {lev}, per-tick move {step:g}: median {np.median(tt):.3f} ms, p99 {np.percentile(tt,99):.2f}; CPU-s/day {tt.sum()/1e3:.3f}; active set median {int(np.median(ni))}; cap hits {H.nfail}")
    # error after projection vs before (non-expansiveness towards the projected truth)
    Hc = Hull(V, 1.0, abst_rel=0.0); r = []
    Xt = base; Pt = Hc.proj(Xt, warm=False)[0]
    for lev in (0.005, 0.02, 0.05):
        rr = [np.linalg.norm(Hc.proj(Xt + lev*unit(), warm=False)[0] - Pt, 2)/lev for _ in range(60)]
        print(f"  ||Pi(X+E) - Pi(X)||2 / ||E||2 at ||E||={lev}: median {np.median(rr):.3f}, max {np.max(rr):.3f}")
