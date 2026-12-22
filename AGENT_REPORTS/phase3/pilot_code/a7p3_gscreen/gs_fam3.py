# G-screen family (iii) FIRST: identical rule to ../fam3.py (single fault, one tie, radial, energised, AC-feasible)
import numpy as np, pandapower as pp, pickle, sys, time, copy
from gslib import *
key, rule = sys.argv[1], sys.argv[2]; F = SBFeeder(key, rule); tag = tag_of(key, rule)
print(time.strftime('%H:%M:%S'), 'family (iii)', tag, 's=%.3f' % F.s, 'DER', F.der, 'qmax', F.qmax.round(3), 'ties', len(F.ties), flush=True)
base = F.net; c0 = cyclomatic(base); assert energised_ok(base)
fault_lines = [l for l in base.line.index[base.line.in_service] if l not in F.tie_lines]
OPS = ['peak_nopv', F.t_maxrev, 'mean']
def feasible(net):
    out = {}
    for t in ['peak_nopv', F.t_maxrev]:
        n = F.set_op(copy.deepcopy(net), t)
        try: pp.runpp(n, tolerance_mva=1e-8)
        except Exception: return False, 'PF fail'
        vm = n.res_bus.vm_pu.values[n.bus.in_service.values]
        ll = n.res_line.loading_percent.values[n.line.in_service.values].max(); lt = n.res_trafo.loading_percent.max()
        out[str(t)] = (vm.min(), vm.max(), ll, lt)
        if vm.min() < 0.90 or vm.max() > 1.10 or ll > 100 or lt > 100: return False, out
    return True, out
rec = []; configs = {}
for l in fault_lines:
    nf = copy.deepcopy(base); nf.line.at[l, 'in_service'] = False
    U = top.unsupplied_buses(nf, respect_switches=True); lost_der = [b for b in F.der if b in U]; cands = []
    if len(U):
        for tie in F.ties:
            cfg = (frozenset([l]), frozenset([tie])); n = F.apply_config(cfg)
            if not energised_ok(n) or cyclomatic(n) != c0: continue
            ok, info = feasible(n); cands.append((tie, ok, info))
            if ok: configs[cfg] = n
    rec.append(dict(line=int(l), n_unsupplied=len(U), lost_der=lost_der, cands=cands))
X = {}; verr = 0
for t in OPS:
    Xb, e, S, vm = sens_at(F, base, t); X[('base', str(t))] = Xb; verr = max(verr, e)
for cfg, n in configs.items():
    for t in OPS:
        Xc, e, S, vm = sens_at(F, n, t); X[(cfg, str(t))] = Xc; verr = max(verr, e)
X0, e, _, _ = sens_at(F, base, 'mean'); verr = max(verr, e)
nout = sum(r['n_unsupplied'] > 0 for r in rec); nrest = sum(any(c[1] for c in r['cands']) for r in rec if r['n_unsupplied'] > 0)
notie = sum(1 for r in rec if r['n_unsupplied'] > 0 and not r['cands'])
print(f"faults {len(fault_lines)}; with outage {nout}; restorable by one tie {nrest}; no tie in reach {notie}; admissible configs {len(configs)}; max solver-vs-pandapower |dV| {verr:.1e}")
pickle.dump(dict(rec=rec, X=X, X0=X0, ops=[str(o) for o in OPS], cfgs=list(configs), verr=verr, der=F.der, s=F.s, qmax=F.qmax), open(f'fam3_{tag}.pkl', 'wb'))
print(time.strftime('%H:%M:%S'), 'done')
