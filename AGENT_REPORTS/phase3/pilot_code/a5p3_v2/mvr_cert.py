import sys, pickle, numpy as np
d = pickle.load(open(sys.argv[1], 'rb')); B = d['B']; X0 = d['X0']; nX = np.linalg.norm(X0, 2); I = np.eye(6)
names = list(B); V = np.array([B[n]['S'] for n in names])/nX       # normalised by ||X0||
M = np.einsum('iab,jac->ijbc', V, V); lam = np.linalg.eigvalsh(0.5*(M+np.swapaxes(M, 2, 3)))[..., 0]
i, j = np.unravel_index(lam.argmin(), lam.shape); print('worst pair', names[i], names[j], round(lam.min(), 4))
bad = sorted(((lam[k] < -0.05).sum(), names[k]) for k in range(len(names)))[-5:]; print('configs in most pairs with lam<-0.05:', bad)
for rb in (0.1,):
    for eb in (0.05, 0.1, 0.137, 0.2, 0.3):
        c = np.linalg.norm(I - eb*(M + rb*I), 2, axis=(2, 3)).max(); print(f'rho_bar={rb} eps_bar={eb}: max ||I-eps_bar(Si^T Sj/||X0||^2+rho_bar I)|| = {c:.5f}')
