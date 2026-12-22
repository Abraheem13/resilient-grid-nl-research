# A7 Gate-3: MV-rural x2 between-window SD of the best-NL excess over oracle (A5 resK2 pickle, 1 seed), and TOST N_w needed
import pickle, sys, numpy as np
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}
def W(r): e = r['ev']; return r['Jt'][e:e+120].sum(0)
for fam in ('ii', 'iii'):
    rs = [r for r in R if r['fam'] == fam]
    J = np.array([W(r) for r in rs]); rel = J/J[:, [0]]*100
    for m in ('IMM', 'lib_ML', 'B0_X0'):
        c = rel[:, mi[m]]-rel[:, mi['oracle_bank']]; sb = c.std(ddof=1)
        for sw in (0.153, 0.090):
            # SE^2 = sb^2/N + sw^2/(N*10); TOST 80% power at 0: margin 0.25 >= f*SE
            for f in (2.93, 3.67):
                N = (f/0.25)**2*(sb**2+sw**2/10)
                print(f"{fam} {m:7s} n={len(rs)} mean {c.mean():.3f} s_b {sb:.3f} s_w {sw} factor {f}: N_w needed {N:.0f}")
