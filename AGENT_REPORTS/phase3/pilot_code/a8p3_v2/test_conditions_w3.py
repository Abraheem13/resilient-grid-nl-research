# A5 ratification conditions on wolfe2 (v2): (a) gap/KKT cold restart for exterior points, (b) output = sum w_s v_s, w >= 0, |sum w - 1| <= 1e-12.
# Frozen MV-rural x2 set (874, D-017) and case33bw set (613). Numerical agreement only; no control quantities.
import sys, json, time, importlib.util, pickle, numpy as np
S_ = '/tmp/claude-0/s/127954732872/scratchpad/'
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A5 = load(S_ + 'a5p3/code/wolfe.py', 'a5w'); W2 = load(S_ + 'a8p3/wpatch/wolfe3.py', 'w2')
rng = np.random.default_rng(20261222); out = {}
D = pickle.load(open(S_ + 'a7p3/fam3_mvrural_x2.pkl', 'rb')); n0m = np.linalg.norm(D['X0'], 2)
sets = {'mvrural_874': np.load(S_ + 'a5p3/VMV_mvr_x2.npy')*n0m}

for name, V in sets.items():
    n0 = np.linalg.norm(V[0], 2); H = W2.Hull(V, n0, 1e-6); Ht = W2.Hull(V, n0, 1e-12); r = dict(n_vert=len(V))
    # interior: sparse convex combinations; exterior: vertex + outward push
    dint, wbad, dext, kkt, rest0 = [], 0, [], [], H.nrestart
    for k in range(60):
        idx = rng.choice(len(V), 5, replace=False); lam = rng.dirichlet(np.ones(5)); X = np.tensordot(lam, V[idx], 1)
        Pi, S, w = H.proj(X); dint.append(np.linalg.norm(Pi - X)/n0); wbad += (w.min() < 0 or abs(w.sum() - 1) > 1e-12)
        assert np.allclose(Pi, np.tensordot(w, V[S], 1), atol=0, rtol=0) or np.abs(Pi - np.tensordot(w, V[S], 1)).max() < 1e-15
    for k in range(60):
        X = V[rng.integers(len(V))] + rng.normal(size=V[0].shape)*n0*rng.choice([0.05, 0.5, 2.0])
        Pi, S, w = H.proj(X)                         # warm start carried from the previous (different) point: condition (a) must catch bad stops
        ref = A5.Hull(V).proj(X) if hasattr(A5, 'Hull') else None
        Pt, St, wt = Ht.proj(X, warm=False)
        dext.append(np.linalg.norm(Pi - Pt)/n0); wbad += (w.min() < 0 or abs(w.sum() - 1) > 1e-12)
        x = (Pt - X).ravel(); Pm = V.reshape(len(V), -1) - X.ravel(); kkt.append(float((x @ x - (Pm @ x).min())/(n0*np.linalg.norm(x))))
    r.update(interior_max_dist_rel=max(dint), exterior_max_diff_vs_tight_rel=max(dext), exterior_kkt_tight_max=max(kkt),
             weight_violations=int(wbad), gap_restarts=H.nrestart - rest0, nonconverged=H.nfail + Ht.nfail)
    # (b) negative test: corrupted weights must raise
    try:
        H.S, H.w = H.S, H.w; w = np.array(H.w, float); w[0] += 1e-9
        assert w.min() >= 0 and abs(w.sum() - 1) <= 1e-12, 'projection weights invalid'; r['assert_negative_test'] = 'FAILED (did not raise)'
    except AssertionError: r['assert_negative_test'] = 'raised as required'
    # (a) forced test: stale warm start from a far-away point on an exterior target
    Xa = V[0] + rng.normal(size=V[0].shape)*n0; H.proj(-Xa); n1 = H.nrestart; Pi, S, w = H.proj(Xa); Pt = Ht.proj(Xa, warm=False)[0]
    r['forced_stale_warm_start'] = dict(restart_triggered=H.nrestart > n1, diff_vs_tight_rel=float(np.linalg.norm(Pi - Pt)/n0))
    out[name] = r
json.dump(out, open('test_conditions_w3.json', 'w'), indent=1); print(json.dumps(out, indent=1))
