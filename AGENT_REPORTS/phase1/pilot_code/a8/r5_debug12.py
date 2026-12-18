"""Debug the t=12 s crash (GENROU_1 trip Toggle) under segmented stepping."""
import sys, numpy as np, andes, logging
andes.config_logger(stream_level=50)
dt=float(sys.argv[1])
ss = andes.load(andes.get_case("ieee39/ieee39_full.xlsx"), default_config=True, no_output=True)
ss.PFlow.run(); ss.TDS.config.no_tqdm=1; ss.TDS.config.save_every=0; ss.TDS.init()
t=0.0
while float(ss.dae.t) < 11.9 :
    ss.TDS.config.tf=min(float(ss.dae.t)+dt,20); ss.TDS.run(no_summary=True)
andes.config_logger(stream_level=10)
lg=logging.getLogger('andes')
for k in range(int(0.2/dt)):
    ss.TDS.config.tf=float(ss.dae.t)+dt; ok=ss.TDS.run(no_summary=True)
    if not ok: break
