# Gate-3 test of A8 wolfe2 (copied read-only) against A5 exact wolfe; KKT on every exterior return; membership; interior; warm drift
import sys, numpy as np, time
sys.path.insert(0, '/tmp/claude-0/s/127954732872/scratchpad/a5p3/code'); sys.path.insert(0, '.')
import wolfe2_a8 as W2, wolfe as W1
V = np.vstack([np.load('../VC612.npy')]); n0 = 1.0; F = V.reshape(len(V), -1); nmax = np.linalg.norm(F, axis=1).max()
def kkt(X, P):  # normalised variational-inequality violation, exterior points
    r = (X - P).ravel(); d = np.linalg.norm(r); return ((F - P.ravel()) @ r).max()/max(d, 1e-300)/nmax, d
rng = np.random.default_rng(42); out = {}
for mode, absr in (('tight', 0.0), ('run-time', 1e-6)):
    H2 = W2.Hull(V, scale=1.0, abst_rel=absr); H1 = W1.Hull(V)
    kk = []; dd = []; mem = []; tt = []; nint = 0; conv_bad = 0
    y = V[3] + 0.05*rng.standard_normal((6, 6))
    for n in range(3000):
        kind = n % 3
        if kind == 0: y = y + 0.01*rng.standard_normal((6, 6))                  # drifting exterior-ish sequence
        X = y if kind == 0 else (np.tensordot(rng.dirichlet(np.ones(len(V))*0.05), V, 1) if kind == 1 else V[rng.integers(len(V))] + 0.2*rng.standard_normal((6, 6)))
        t = time.process_time(); P2, S, w = H2.proj(X); tt.append(time.process_time()-t)
        mem.append((w.min(), abs(w.sum()-1)))
        P1 = H1.proj(X, warm=False)[0]; d1 = np.linalg.norm(X-P1)
        if d1 > 1e-9:
            k, d = kkt(X, P2); kk.append(k); dd.append(abs(d - d1))
        else: nint += 1; dd.append(np.linalg.norm(P2 - X))
    out[mode] = (np.max(kk), np.max(dd), min(m[0] for m in mem), max(m[1] for m in mem), nint, H2.nfail, H2.ncall, 1e3*np.median(tt), 1e3*np.max(tt))
    print(f"{mode:8s}: exterior KKT max {out[mode][0]:.2e}; |dist2 - dist_exact| (ext) or |Pi-X| (int) max {out[mode][1]:.2e}; min w {out[mode][2]:.1e}; max |sum w - 1| {out[mode][3]:.1e}; interior {nint}; cap failures {H2.nfail}/{H2.ncall}; time median {out[mode][7]:.2f} ms max {out[mode][8]:.1f} ms")
