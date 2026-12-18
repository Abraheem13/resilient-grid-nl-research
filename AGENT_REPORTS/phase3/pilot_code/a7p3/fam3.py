# Family (iii) FIRST: enumerate post-fault radial configurations reachable by standard single-fault
# isolation + single tie-switch restoration; feasibility on AC (pandapower NR); AC sensitivities at 3 ops.
import numpy as np, pandapower as pp, pickle, sys, time, copy
from g1lib import *
nm = sys.argv[1]; s = float(sys.argv[2]) if len(sys.argv) > 2 else None
F = Feeder(nm, s); tag = f"{nm}" + (f"_x{s:g}" if nm == 'mvrural' else '')
print(time.strftime('%H:%M:%S'), 'family (iii) enumeration', tag, flush=True)
base = F.net; c0 = cyclomatic(base); assert energised_ok(base)
tie_lines = [i for k, i in F.ties if k == 'line']
if nm == 'mvrural': tie_lines = [int(base.switch.at[i, 'element']) for k, i in F.ties]
fault_lines = [l for l in base.line.index[base.line.in_service] if l not in tie_lines]
OPS = ['peak_nopv', F.t_maxrev, 'mean']
def feasible(net):
    out = {}
    for t in ['peak_nopv', F.t_maxrev]:
        n = F.set_op(copy.deepcopy(net), t)
        try: pp.runpp(n, tolerance_mva=1e-8)
        except Exception: return False, 'PF fail'
        vm = n.res_bus.vm_pu.values[n.bus.in_service.values]
        ll = n.res_line.loading_percent.values[n.line.in_service.values].max() if nm == 'mvrural' else 0
        lt = n.res_trafo.loading_percent.max() if len(n.trafo) else 0
        out[str(t)] = (vm.min(), vm.max(), ll, lt)
        if vm.min() < 0.90 or vm.max() > 1.10 or ll > 100 or lt > 100: return False, out
    return True, out
rec = []; configs = {}
for l in fault_lines:
    nf = copy.deepcopy(base); nf.line.at[l, 'in_service'] = False
    U = top.unsupplied_buses(nf, respect_switches=True)
    lost_der = [b for b in F.der if b in U]
    cands = []
    for tie in F.ties:
        cfg = (frozenset([l]), frozenset([tie])); n = F.apply_config(cfg)
        if not energised_ok(n) or cyclomatic(n) != c0: continue
        ok, info = feasible(n); cands.append((tie, ok, info))
        if ok: configs[cfg] = n
    rec.append(dict(line=int(l), n_unsupplied=len(U), lost_der=lost_der, cands=cands))
    print(f"fault line {l}: {len(U)} buses out, DER lost {lost_der}; ties topologically able {len(cands)}, feasible {sum(c[1] for c in cands)}", flush=True)
# sensitivities
X = {}; verr = 0
for t in OPS:
    Xb, e, S, vm = sens_at(F, base, t); X[('base', str(t))] = Xb; verr = max(verr, e)
for cfg, n in configs.items():
    for t in OPS:
        Xc, e, S, vm = sens_at(F, n, t); X[(cfg, str(t))] = Xc; verr = max(verr, e)
X0, e, _, _ = sens_at(F, base, 'mean')
print(f"feasible restoration configs: {len(configs)}; max solver-vs-pandapower |dV| over all configs x ops: {verr:.1e}")
nout = sum(r['n_unsupplied'] > 0 for r in rec); nrest = sum(any(c[1] for c in r['cands']) for r in rec if r['n_unsupplied'] > 0)
print(f"faults with outage {nout}; fully restorable by one tie {nrest}; unrestorable {nout-nrest}")
pickle.dump(dict(rec=rec, X=X, X0=X0, ops=[str(o) for o in OPS], cfgs=list(configs), verr=verr), open(f'fam3_{tag}.pkl', 'wb'))
print(time.strftime('%H:%M:%S'), 'done')
