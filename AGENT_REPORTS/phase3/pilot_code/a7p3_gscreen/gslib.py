# G-screen: generic SimBench MV feeder for the unchanged G1 procedure (g1lib.py).
import sys, os, numpy as np, copy, simbench as sb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from g1lib import *          # ACFP, sens_at, cyclomatic, energised_ok, n2, dir_residual, cheb, pair_lam
CODES = {'semiurb': '1-MV-semiurb--0-sw', 'urban': '1-MV-urban--0-sw', 'comm': '1-MV-comm--0-sw'}
_C = {}
class SBFeeder:
    """rule 'a' = buses of the six largest individual PV-type sgens (G1 implementation, binding);
       rule 'b' = six buses with the largest total PV (declared non-binding sensitivity)"""
    def __init__(self, key, rule='a', target=2.0):
        code = CODES[key]; self.name = key; self.rule = rule
        if code not in _C:
            net = sb.get_simbench_net(code); prof = sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
            _C[code] = (net, prof[('load', 'p_mw')].values, prof[('load', 'q_mvar')].values, prof[('sgen', 'p_mw')].values)
        net0, self.Lp, self.Lq, self.Gp = _C[code]; net = copy.deepcopy(net0)
        self.pv = np.array([('PV' in t) or t == 'lv_RES' for t in net.sgen.type.values])
        Ltot = self.Lp.sum(1); PV0 = self.Gp[:, self.pv].sum(1)
        self.s = target*Ltot.max()/PV0.max()
        sn = net.sgen.sn_mva.values*np.where(self.pv, self.s, 1.0); net.sgen['sn_mva'] = sn
        if rule == 'a':
            order = net.sgen.bus.values[np.argsort(-net0.sgen.sn_mva.values*self.pv, kind='stable')]
            self.der = [int(b) for b in list(dict.fromkeys(order.tolist()))[:6]]
        else:
            bt = {}
            for b, v, p in zip(net.sgen.bus.values, sn, self.pv):
                if p: bt[int(b)] = bt.get(int(b), 0) + v
            self.der = sorted(bt, key=lambda b: (-bt[b], b))[:6]
        self.der_sgen = [net.sgen.index[(net.sgen.bus == b) & self.pv].tolist() for b in self.der]
        self.qmax = np.array([0.44*1.1*sn[i].sum() for i in self.der_sgen])
        opn = net.switch[(~net.switch.closed) & (net.switch.et == 'l')]
        self.ties = [('switch', int(i)) for i in opn.index]
        self.tie_lines = [int(opn.at[i, 'element']) for i in opn.index]
        self.net = net; self.T = len(Ltot); self.tot_l = Ltot; self.tot_pv = self.s*PV0
        self.t_peak = int(np.argmax(Ltot)); self.t_maxrev = int(np.argmax(self.tot_pv - Ltot))
        self.wind = (net.sgen.type == 'Wind_MV').values
    def set_op(self, net, t=None, op=None):
        if t == 'mean': Lp, Lq, G = self.Lp.mean(0), self.Lq.mean(0), self.Gp.mean(0).copy()
        elif t == 'peak_nopv':
            tp = self.t_peak; Lp, Lq, G = self.Lp[tp], self.Lq[tp], self.Gp[tp].copy(); G[self.pv] = 0
        else: Lp, Lq, G = self.Lp[t], self.Lq[t], self.Gp[t].copy()
        G = G.copy(); G[self.pv] *= self.s
        net.load['p_mw'] = Lp; net.load['q_mvar'] = Lq; net.sgen['p_mw'] = G; net.sgen['q_mvar'] = 0.0
        return net
    def apply_config(self, cfg):
        net = copy.deepcopy(self.net); lo, tc = cfg
        for l in lo: net.line.at[l, 'in_service'] = False
        for kind, i in tc: net.switch.at[i, 'closed'] = True
        return net
def tag_of(key, rule): return f'{key}_{rule}'
