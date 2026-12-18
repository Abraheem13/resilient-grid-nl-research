# A6 P3 numeric sanity checks of the update equations in A6_method_specification.md (scratchpad only).
import numpy as np
rng = np.random.default_rng(0); m, n = 6, 12
def rand_psd(T=15):
    K = rng.standard_normal((T, n)); return K.T@K, K
print("S1 fast implicit update with retention == argmin (closed form vs normal equations)")
th = rng.standard_normal((m, n)); pri = rng.standard_normal((m, n)); k = rng.standard_normal(n); nu = rng.standard_normal(m); b, eta = 0.97, 3.0
tb = b*th + (1-b)*pri
cf = tb - eta/(1+eta*k@k)*np.outer(tb@k - nu, k)
bf = np.linalg.solve((np.outer(k, k) + np.eye(n)/eta).T, (np.outer(nu, k) + tb/eta).T).T
print("   max abs err", np.abs(cf - bf).max())
print("S2 joint implicit update, L active levels (2 matrix levels + keyed memory with w), chunk statistics S, C")
S, Kd = rand_psd(); Nu = rng.standard_normal((15, m)); C = Nu.T@Kd
Kslots = 5; w = rng.dirichlet(np.ones(Kslots)); etas = [2.0, 0.5]; etaM = 4.0
P = [rng.standard_normal((m, n)) for _ in etas]; U = [rng.standard_normal((m, n)) for _ in range(Kslots)]
th0 = rng.standard_normal((m, n))
tsum = th0 + sum(P) + sum(w[k]*U[k] for k in range(Kslots)); g = sum(etas) + etaM*(w@w)
Gam = (tsum@S - C)@np.linalg.inv(np.eye(n) + g*S)
Pn = [P[i] - etas[i]*Gam for i in range(2)]; Un = [U[k] - etaM*w[k]*Gam for k in range(Kslots)]
# brute force: stacked per-row problem, variables v = [P1, P2, U1..UK] (each n), loss 0.5||(th0 + sum)k - nu||^2 + prox
nb = 2 + Kslots; coef = np.r_[1.0, 1.0, w]; D = np.r_[etas, [etaM]*Kslots]
A = np.kron(np.outer(coef, coef), S) + np.kron(np.diag(1/D), np.eye(n))
err = 0
for i in range(m):
    vbar = np.concatenate([P[0][i], P[1][i]] + [U[k][i] for k in range(Kslots)])
    rhs = np.kron(coef, C[i] - th0[i]@S) + vbar/np.repeat(D, n)
    v = np.linalg.solve(A, rhs); vc = np.concatenate([Pn[0][i], Pn[1][i]] + [Un[k][i] for k in range(Kslots)])
    err = max(err, np.abs(v - vc).max())
print("   max abs err closed form vs stacked solve", err)
hom = np.linalg.norm(np.linalg.inv(np.eye(n) + g*S), 2); print("   ||(I+gS)^-1||_2 =", round(hom, 6), "(<=1: sum-mode non-expansive)")
print("S2b A5 counterexample: 3 levels, beta=0.9, eta*||k||^2=0.94 each, same tick")
kk = np.ones(4)/2.0; Kp = np.outer(kk, kk); beta = 0.9; e = 0.94/(kk@kk)
expl = beta*np.eye(4) - 3*e*Kp            # explicit single-shrinkage, steps add on the sum mode
impl = beta*np.linalg.inv(np.eye(4) + 3*e*Kp)
print("   explicit sum-mode spectral radius", round(max(abs(np.linalg.eigvals(expl))), 4), " joint implicit", round(max(abs(np.linalg.eigvals(impl))), 4))
print("S3 M2 meta-gradient through the implicit fast learner (reset to 0, retention b toward 0)")
T = 15; Ks = rng.standard_normal((T, n)); Ns = rng.standard_normal((T, m)); eta1, b = 1.5, 0.995
def chunk(thi, Ks=Ks, Ns=Ns):
    F = np.zeros((m, n)); L = 0; A = np.eye(n); Hm = np.zeros((n, n)); Ea = np.zeros((m, n))
    for t in range(T):
        k, nu = Ks[t], Ns[t]; Z = thi + F; e_ = Z@k - nu; L += 0.5*e_@e_
        a = A@k; Hm += np.outer(a, a); Ea += np.outer(e_, a)
        ep = eta1/(1 + eta1*k@k); Fb = b*F
        F = Fb - ep*np.outer((thi + Fb)@k - nu, k)
        Ab = (1 - b)*np.eye(n) + b*A; A = Ab - ep*np.outer(Ab@k, k)
    return L, Ea, Hm
thi = rng.standard_normal((m, n)); L0, Ea, Hm = chunk(thi)
fd = np.zeros((m, n)); h = 1e-6
for i in range(m):
    for j in range(n):
        d = np.zeros((m, n)); d[i, j] = h; fd[i, j] = (chunk(thi + d)[0] - chunk(thi - d)[0])/(2*h)
print("   max rel err analytic vs finite-difference meta-gradient", np.abs(fd - Ea).max()/np.abs(Ea).max())
eta3 = 0.7; step = thi - eta3*Ea@np.linalg.inv(np.eye(n) + eta3*Hm)
# brute force: meta-loss is quadratic in thi -> minimise L(x) + ||x - thi||^2/(2 eta3) by solving the gradient = 0 linear system
G0 = chunk(np.zeros((m, n)))[1]          # gradient at 0 = sum e(0) a^T ; gradient(x) = x Hm + G0
xb = np.linalg.solve((Hm + np.eye(n)/eta3).T, (thi/eta3 - G0).T).T
print("   implicit meta-step closed form vs brute force", np.abs(step - xb).max(), "; ||(I+eta Hm)^-1||_2", round(np.linalg.norm(np.linalg.inv(np.eye(n)+eta3*Hm), 2), 6))
print("S4 recursive IV (lambda=1, P0 large) == batch IV")
T = 400; Zs = rng.standard_normal((T, n)); Ph = Zs@rng.standard_normal((n, n))*0.3 + Zs + 0.5*rng.standard_normal((T, n)); Ys = Ph@rng.standard_normal((n, m)) + 0.1*rng.standard_normal((T, m))
th = np.zeros((m, n)); Pm = 1e8*np.eye(n)
for t in range(T):
    z, ph, y = Zs[t], Ph[t], Ys[t]; kv = Pm@z/(1.0 + ph@Pm@z); th = th + np.outer(y - th@ph, kv); Pm = Pm - np.outer(kv, ph@Pm)
thb = np.linalg.solve(Zs.T@Ph, Zs.T@Ys).T
print("   max abs err", np.abs(th - thb).max())
print("S5 sparse-GP twin (SoR form): posterior covariance shared by all m output rows")
Kind, dh = 4, 3; Zi = rng.standard_normal((Kind, dh)); kern = lambda A, B: np.exp(-0.5*((A[:, None] - B[None])**2).sum(-1))
Kuu = kern(Zi, Zi) + 1e-6*np.eye(Kind); Hs = rng.standard_normal((30, dh)); Ks = rng.standard_normal((30, n)); s2 = 0.1
Psi = np.linalg.solve(Kuu, kern(Zi, Hs)).T                        # 30 x Kind, psi(h)
Reg = np.stack([np.kron(Psi[t], Ks[t]) for t in range(30)])       # regressor for one output row, dim Kind*n
prior = np.kron(Kuu, np.eye(n))                                   # prior cov of vec(U) per row (inducing values ~ GP)
covrow = np.linalg.inv(np.linalg.inv(prior) + Reg.T@Reg/s2)
Wtrue = rng.standard_normal((m, Kind*n)); Y = Reg@Wtrue.T + 0.3*rng.standard_normal((30, m))
# full multi-output (m rows stacked, independent rows a priori, same regressor) -> block-diagonal posterior with identical blocks
Rfull = np.kron(np.eye(m), Reg); covfull = np.linalg.inv(np.kron(np.eye(m), np.linalg.inv(prior)) + Rfull.T@Rfull/s2)
blk = Kind*n; print("   max |full-block - shared|", max(np.abs(covfull[i*blk:(i+1)*blk, i*blk:(i+1)*blk] - covrow).max() for i in range(m)),
      "; max off-diagonal block", np.abs(covfull - np.kron(np.eye(m), covrow)).max())
print("S6 cascade composition (A5 (ii)), homogeneous dynamics nu=0: keyed slow memory (C2=15, top-4 of 16 slots) + fast residual")
worst = 0
for trial in range(200):
    K_, C2 = 16, 15; U = rng.standard_normal((K_, m, n)); F = rng.standard_normal((m, n)); n0 = np.sqrt((U**2).sum() + (F**2).sum())
    Sacc = np.zeros((n, n)); eta1, eta2, b = rng.uniform(0.1, 20), rng.uniform(0.01, 5), 0.999
    peak = 1.0
    for t in range(1, 60*24*2 + 1):
        k = rng.standard_normal(n)*rng.uniform(0.1, 3); hw = rng.dirichlet(0.3*np.ones(K_)); idx = np.argsort(hw)[-4:]; w = np.zeros(K_); w[idx] = hw[idx]/hw[idx].sum()
        M = np.tensordot(w, U, 1); ep = eta1/(1 + eta1*k@k); Fb = b*F
        F = Fb - ep*np.outer((M + Fb)@k, k)                         # fast fits residual of slow (nu = 0)
        Sacc += np.outer(k, k)
        if t % C2 == 0:                                             # slow fits measured target with its own prediction (cascade)
            M = np.tensordot(w, U, 1); Gm = (M@Sacc)@np.linalg.inv(np.eye(n) + eta2*(w@w)*Sacc)
            U = b*U - eta2*w[:, None, None]*Gm[None]; Sacc[:] = 0
        peak = max(peak, np.sqrt((U**2).sum() + (F**2).sum())/n0)
    worst = max(worst, peak)
print("   worst peak ||state||/||state_0|| over 200 random runs x 2 days:", round(worst, 4))
