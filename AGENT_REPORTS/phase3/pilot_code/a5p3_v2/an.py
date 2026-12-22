import pickle, sys, numpy as np
d = pickle.load(open(sys.argv[1], 'rb')); R = d['res']; M = d['methods']; mi = {m: i for i, m in enumerate(M)}
NL = ['nominal_LDF', 'nominal_AC', 'cheb_centre', 'lib_ML', 'IMM']
def windows(r, mode):
    e = r['ev']; n = len(r['Jt'])
    if mode == 'W2h': s = slice(e, min(e+120, n))
    elif mode == 'post': s = slice(max(e, 60 if r['fam'] == 'i' else e), n)
    return r['Jt'][s].sum(0), r['VMt'][s].sum(0), r['VIt'][s].sum(0)
def stats(x): x = np.asarray(x); return f"mean {x.mean():7.3f} p90 {np.percentile(x, 90):7.3f} max {x.max():7.3f}"
for fam in sorted(set(r['fam'] for r in R)):
    rs = [r for r in R if r['fam'] == fam]
    for mode in (['post'] if fam == 'i' else ['W2h', 'post']):
        W = [windows(r, mode) for r in rs]; J = np.array([w[0] for w in W]); VM = np.array([w[1] for w in W]); VI = np.array([w[2] for w in W])
        Jnc = J[:, 0]; rel = (J/Jnc[:, None])*100
        print(f"\n=== family ({fam}), window {mode}, {len(rs)} windows; Jnc mean {Jnc.mean():.4f}; no-control VM/window mean {VM[:,0].mean():.1f}; unstable runs: {sum(r['unstable'].sum()>0 for r in rs)}")
        for m in M: print(f"  {m:13s} J/Jnc {stats(rel[:, mi[m]])}  VM/window mean {VM[:, mi[m]].mean():7.2f}  VI mean {VI[:, mi[m]].mean():.4f}")
        best = min(NL, key=lambda m: rel[:, mi[m]].mean()); b = mi[best]
        print(f"  best no-learning baseline (by mean J): {best}")
        for lab, ref in [('true_X', 'true_X'), ('oracle_bank', 'oracle_bank')]:
            c = rel[:, b]-rel[:, mi[ref]]; dv = VM[:, b]-VM[:, mi[ref]]
            print(f"  STEP1 ceiling best-NL minus {lab}: dJ (% of Jnc) {stats(c)}; dVM/window mean {dv.mean():.2f} p90 {np.percentile(dv,90):.1f} max {dv.max():.0f}; frac windows dJ>=0.5%: {(c>=0.5).mean():.2f}; frac dVM>=1: {(dv>=1).mean():.2f}")
        for nom in ('nominal_LDF', 'nominal_AC'):
            for lib in ('lib_ML', 'IMM', 'oracle_bank'):
                c = rel[:, mi[nom]]-rel[:, mi[lib]]; dv = VM[:, mi[nom]]-VM[:, mi[lib]]
                print(f"  STEP2 {nom} minus {lib}: dJ {stats(c)}; dVM mean {dv.mean():.2f} p90 {np.percentile(dv,90):.1f}")
        if fam != 'i':
            c = rel[:, mi['delayed_bank']]-rel[:, mi['oracle_bank']]; dv = VM[:, mi['delayed_bank']]-VM[:, mi['oracle_bank']]
            print(f"  label latency 30 min (delayed minus oracle bank): dJ {stats(c)}; dVM mean {dv.mean():.2f}")
            print(f"  lib_ML identification accuracy (post-event, full sim window): mean {np.mean([r['idacc'] for r in rs]):.2f}; IMM mean weight on true config {np.mean([r['immw'] for r in rs]):.2f}")
