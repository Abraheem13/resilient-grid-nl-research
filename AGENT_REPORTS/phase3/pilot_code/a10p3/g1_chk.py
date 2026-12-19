import sys, pickle, numpy as np, collections
sys.path.insert(0, '.')
from g1lib import n2, dir_residual, cheb, pair_lam
A = pickle.load(open('fam12_case33bw.pkl','rb')); B = pickle.load(open('fam3_case33bw.pkl','rb'))
X0 = A['X0']; n0 = n2(X0); nz = lambda M: M/n0
print('||X0||2 =', n0, ' sigma_min(X0/n0)=', np.linalg.svd(nz(X0))[1][-1])
S1 = {('base', k[1]): nz(v) for k, v in A['X1'].items()}; S1[('base','X0')] = nz(X0)
S2 = {k: nz(v) for k, v in A['X2'].items()}
S3 = {k: nz(v) for k, v in B['X'].items() if k[0] != 'base'}
baseop = {str(k[1]): nz(v) for k, v in B['X'].items() if k[0] == 'base'}
cd = collections.defaultdict(float)
for k, v in S3.items():
    e, c = dir_residual(v, baseop[str(k[1])]); cd[k[0]] = max(cd[k[0]], e)
vals = sorted(cd.values(), reverse=True)
print('(iii) n_cfg', len(cd), 'n_vert', len(S3), 'dir max', round(vals[0],3), 'second', round(vals[1],3), 'median', round(float(np.median(list(cd.values()))),3))
for err in (0.553, 0.274, 0.135):
    print('  n configs with dir residual >', err, ':', sum(v > err for v in vals))
V3 = list(S1.values()) + list(S3.values()); print('(iii)+(i) rho_bar_need', round(max(0, -pair_lam(V3).min()), 4))
V2 = list(S1.values()) + list(S2.values()); print('(ii)+(i) rho_bar_need', round(max(0, -pair_lam(V2).min()), 4))
Vall = V2 + list(S3.values()); print('all families: n_vert', len(Vall), 'rho_bar_need', round(max(0, -pair_lam(Vall).min()), 4), 'cheb', round(cheb(Vall)[0], 3))
# X0 sensitivity of the normalisation: X at base topology, peak_nopv op
for k in baseop: print('base op', k, '||X||/||X0|| =', round(n2(baseop[k]), 4))
