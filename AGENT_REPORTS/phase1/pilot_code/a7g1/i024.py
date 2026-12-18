# Verify I-024: Alter on PQ.Ppf under default PQ conversion vs constant-power loads (Kundur, stock line trip disabled)
import andes, numpy as np, warnings; warnings.filterwarnings('ignore'); andes.config_logger(stream_level=50)
def run(cp):
    ss=andes.load(andes.get_case('kundur/kundur_full.xlsx'), setup=False, no_output=True, default_config=True)
    pq=ss.PQ.idx.v[0]
    ss.add('Alter', dict(idx='LS1', t=1.0, model='PQ', dev=pq, src='Ppf', attr='v', method='+', amount=1.0))
    ss.setup()
    for i in ss.Toggle.idx.v: ss.Toggle.set('u', i, 0)
    if cp: ss.PQ.config.p2p=1; ss.PQ.config.q2q=1; ss.PQ.config.p2z=0; ss.PQ.config.q2z=0
    ss.PFlow.run(); ss.TDS.config.tf=10; ss.TDS.config.criteria=0; ss.TDS.run()
    om=ss.dae.ts.x[:, np.array(ss.GENROU.omega.a)]; t=ss.dae.ts.t
    return np.abs(om-1).max()*60, ss.PQ.config.p2z
for cp in [False, True]:
    d,p2z=run(cp); print(f"constant-power={cp} (PQ p2z={p2z}): max|f-60| over 0-10 s = {d*1000:.3f} mHz")
