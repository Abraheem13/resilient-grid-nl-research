"""A6 §10.4: (a) the block (vectorised) detector gives the same per-tick flags as the per-window version that was
reviewed (v2, kept as osc_v2_reference.py), on every synthetic loop of osc_synthetic.py; (b) time per tick."""
import importlib.util
import json
import sys
import time

import numpy as np

import osc_synthetic as S
from cvvbench.control import oscillation as OS

spec = importlib.util.spec_from_file_location("v2", "osc_v2_reference.py"); V2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V2)
M = S.M


def v2_flags(qc, qbar):
    with np.errstate(all="ignore"):
        st = V2.trace_stats(qc)
        E, r2, rh = st[:, 0], st[:, 1], st[:, 2]
        f = (E >= V2.W * M * (V2.EPS * qbar) ** 2) & (E > 0) & (r2 >= V2.R2_MIN) & (rh >= V2.R_HAT_MIN)
    return np.nan_to_num(f.astype(float)).astype(bool)


def timed(det_cls, qc, qmax, reps=1):
    best = np.inf
    for _ in range(reps):
        d = det_cls(M); t0 = time.perf_counter()
        for k in range(len(qc)):
            d.update(qc[k], qmax[k])
        d.n_osc if isinstance(d.n_osc, int) else None
        best = min(best, (time.perf_counter() - t0) / len(qc))
    return best, d.n_osc, d.n_osc_ticks


rows, same_all = [], True
cases = [("a=0.15", dict(alpha_bar=0.15)), ("box", dict(alpha_bar=0.15, box_active=True)), ("a=1.4", dict(alpha_bar=1.4)),
         ("a=1.5", dict(alpha_bar=1.5)), ("a=1.55", dict(alpha_bar=1.55)), ("a=1.6", dict(alpha_bar=1.6)),
         ("a=2.5", dict(alpha_bar=2.5)), ("Xc=12X", dict(alpha_bar=0.15, Xc_scale=12.0)),
         ("Xc=20X", dict(alpha_bar=0.15, Xc_scale=20.0)), ("Xc=12(X+0.5K)", dict(alpha_bar=0.15, Xc_scale=12.0, Xc_rot=0.5))]
for name, c in cases:
    qc, qbar = S.run_ofo(**c)
    qmax = np.repeat(qbar[:, None], M, 1)
    fo = v2_flags(qc, qbar)
    fn = np.zeros(len(qc), bool); fn[OS.W:] = OS.block_flags(qc, qbar, M)
    same = bool(np.array_equal(fo, fn)); same_all &= same
    rows.append(dict(case=name, flags_v2=int(fo.sum()), flags_block=int(fn.sum()), identical=same))
for name, c in (("droop g=1 ds=0.08", dict(gamma_r=1.0, d_s=0.08)), ("droop g=0.5", dict(gamma_r=0.5, d_s=0.08))):
    qc, qbar = S.run_droop(**c)
    fo = v2_flags(qc, qbar)
    fn = np.zeros(len(qc), bool); fn[OS.W:] = OS.block_flags(qc, qbar, M)
    same = bool(np.array_equal(fo, fn)); same_all &= same
    rows.append(dict(case=name, flags_v2=int(fo.sum()), flags_block=int(fn.sum()), identical=same))
for r in rows:
    print(r)
print("ALL IDENTICAL:", same_all)

r = np.random.default_rng(0)
tim = {}
for name, (qc, qmax) in {"random input": (r.standard_normal((20160, M)) * 0.01, np.full((20160, M), 0.3)),
                         "stable loop a=0.15": (lambda q, b: (q, np.repeat(b[:, None], M, 1)))(*S.run_ofo(alpha_bar=0.15)),
                         "unstable loop a=2.5 (R2 on most windows)": (lambda q, b: (q, np.repeat(b[:, None], M, 1)))(*S.run_ofo(alpha_bar=2.5))}.items():
    t_old = timed(V2.OscDetector, qc[:3000], qmax[:3000])[0]
    t_new, n, nt = timed(OS.OscDetector, qc, qmax, reps=3)
    tim[name] = dict(v2_us=t_old * 1e6, block_us=t_new * 1e6)
    print(f"{name:45s} v2 {t_old*1e6:7.1f} us/tick   block {t_new*1e6:6.2f} us/tick   (x{t_old/t_new:.0f})")
json.dump(dict(equivalence=rows, all_identical=same_all, timing_us_per_tick=tim), open("osc_speed_equiv.json", "w"), indent=1)
