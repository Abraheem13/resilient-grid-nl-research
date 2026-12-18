"""Common builders for GFM tests (ANDES 2.0.0)."""
import numpy as np, andes
andes.config_logger(stream_level=50)

def build_kundur(model=None, pars=None, bus=7, p0=1.0, case="kundur/kundur_full.xlsx", alter=None, tds=None, pll=None):
    ss = andes.load(andes.get_case(case), setup=False, no_output=True, default_config=True)
    # disable stock events (line trip Toggle) so only our disturbance acts
    ss.Toggle.u.v = [0.0]*len(ss.Toggle.u.v) if hasattr(ss.Toggle.u, 'v') else ss.Toggle.u.v
    if model:
        vn = ss.Bus.Vn.v[ss.Bus.idx.v.index(bus)]
        ss.add('PV', dict(idx='PV_GFM', name='PV_GFM', bus=bus, Sn=100, Vn=vn, p0=p0, q0=0.0, v0=1.0,
                          pmax=2, pmin=0, qmax=2, qmin=-2))
        d = dict(idx='GFM_1', bus=bus, gen='PV_GFM', Sn=100); d.update(pars or {}); ss.add(model, d)
    if alter: ss.add('Alter', alter)
    ss.setup()
    return ss

def eig(ss, k=6):
    ss.PFlow.run(); ss.TDS.init(); ss.EIG.config.plot = 0
    ss.EIG.run()
    mu = np.array(ss.EIG.mu); return mu

def top_participation(ss, mode_index, k=8):
    """Participation factors p_ki = |W_ki N_ki| / sum_k |W_ki N_ki| (own computation from EIG.N, EIG.W;
    state names from EIG.x_name, i.e. after ANDES folds zero-time-constant states)."""
    N = np.asarray(ss.EIG.N); W = np.asarray(ss.EIG.W)
    p = np.abs(W[:, mode_index] * N[:, mode_index]); p = p / p.sum()
    order = np.argsort(-p)[:k]; names = list(ss.EIG.x_name)
    return [(names[i], round(float(p[i]), 3)) for i in order]
