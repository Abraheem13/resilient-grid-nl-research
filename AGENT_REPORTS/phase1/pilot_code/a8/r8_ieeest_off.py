"""Stock ANDES (no patch): segmented stepping on IEEE-39 with all IEEEST PSS disabled (u=0) vs enabled.
Also count micro-steps (h<1e-9) that the stepping produces."""
import numpy as np, andes
from andes.routines.tds import TDS
andes.config_logger(stream_level=50)
_ch = TDS.calc_h; micro=[]
def ch(self, resume=False):
    h=_ch(self, resume)
    if 0 < h < 1e-9: micro.append((float(self.system.dae.t), h))
    return h
TDS.calc_h = ch
for case in ("ieee39/ieee39_full.xlsx", "kundur/kundur_full.xlsx"):
  for pss_off in (False, True):
    ss = andes.load(andes.get_case(case), default_config=True, no_output=True)
    if pss_off and ss.IEEEST.n:
        for i in ss.IEEEST.idx.v: ss.IEEEST.set('u', i, 'v', 0)
    ss.PFlow.run(); ss.TDS.config.no_tqdm=1; ss.TDS.config.save_every=0; ss.TDS.config.criteria=0; ss.TDS.init()
    micro.clear(); ok=True
    while ok and float(ss.dae.t) < 20-1e-9:
        ss.TDS.config.tf=min(float(ss.dae.t)+0.1,20); ok=ss.TDS.run(no_summary=True)
    print(f"{case} IEEEST n={ss.IEEEST.n} off={pss_off}: ok={ok} t={float(ss.dae.t):.4f} micro-steps={len(micro)} first={micro[:2]}")
