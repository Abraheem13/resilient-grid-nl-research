"""Isolate I-014: segmented ss.TDS.run() on IEEE-39 without AndesEnv, with/without paux setter."""
import sys, numpy as np, andes
andes.config_logger(stream_level=40)
case = sys.argv[1]; dt=float(sys.argv[2]); mode=sys.argv[3]  # mode: plain | paux
ss = andes.load(andes.get_case(case), default_config=True, no_output=True)
ss.PFlow.run(); ss.TDS.config.no_tqdm=1; ss.TDS.config.save_every=0
ss.TDS.init()
grp = ss.groups['SynGen']; idxs = grp.get_all_idxes()
t=0.0; ok=True
while t < 20.0 - 1e-9 and ok:
    if mode=='paux':
        for i in idxs: grp.set_paux(ss, i, 0.0)
    t = min(float(ss.dae.t)+dt, 20.0); ss.TDS.config.tf=t; ok = ss.TDS.run(no_summary=True)
print(f"{case} dt={dt} mode={mode}: ok={ok} t={float(ss.dae.t):.4f} busted={ss.TDS.busted} niter={ss.TDS.niter} h={ss.TDS.h}")
