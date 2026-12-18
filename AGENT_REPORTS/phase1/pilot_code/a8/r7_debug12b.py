"""Trace the 12 s event under segmented stepping with the snap patch."""
import sys, numpy as np, andes, logging
sys.path.insert(0, __file__.rsplit('/',1)[0]); import andes_snap_patch as P; P.apply()
andes.config_logger(stream_level=50)
dt=float(sys.argv[1]); tstep=float(sys.argv[2])
ss = andes.load(andes.get_case("ieee39/ieee39_full.xlsx"), default_config=True, no_output=True)
ss.PFlow.run(); ss.TDS.config.no_tqdm=1; ss.TDS.config.save_every=0; ss.TDS.config.tstep=tstep; ss.TDS.init()
while float(ss.dae.t) < 11.8:
    ss.TDS.config.tf=min(float(ss.dae.t)+dt,20); ss.TDS.run(no_summary=True)
andes.config_logger(stream_level=10)
for k in range(5):
    ss.TDS.config.tf=float(ss.dae.t)+dt; print("=== run to", repr(ss.TDS.config.tf), "from", repr(float(ss.dae.t)), "switch_idx", ss.TDS._switch_idx); ok=ss.TDS.run(no_summary=True)
    if not ok: break
