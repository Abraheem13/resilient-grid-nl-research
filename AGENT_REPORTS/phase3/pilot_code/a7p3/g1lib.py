# A7 Phase 3 G1 regime gate -- shared library (scratchpad pilot, not project code)
# Feeders, declared PV, real profiles, configuration handling, fixed-point AC solver (Z-bus),
# exact AC sensitivities dV/dQ from the power-flow Jacobian, set-based tests.
import numpy as np, pandapower as pp, pandapower.networks as pn, pandapower.topology as top
import simbench as sb, networkx as nx, copy, warnings
from scipy.optimize import minimize_scalar
warnings.filterwarnings('ignore')

_SB = {}
def sb_mv():
    if 'net' not in _SB:
        net = sb.get_simbench_net('1-MV-rural--0-sw')
        prof = sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
        _SB['net'] = net
        _SB['Lp'] = prof[('load', 'p_mw')].values; _SB['Lq'] = prof[('load', 'q_mvar')].values
        _SB['Gp'] = prof[('sgen', 'p_mw')].values
        _SB['pv'] = net.sgen.type.isin(['lv_RES', 'PV_MV']).values
    return _SB

class Feeder:
    """name in {'case33bw','mvrural'}; s = PV scaling (MV-rural: lv_RES+PV_MV); case33bw: PV MW per DER bus"""
    def __init__(self, name, s=None):
        self.name = name; d = sb_mv()
        Ltot = d['Lp'].sum(1); PVtot = d['Gp'][:, d['pv']].sum(1)
        if name == 'case33bw':
            self.pv_mw = 0.65 if s is None else s
            net = pn.case33bw(); self.der = [8, 13, 17, 24, 29, 32]
            for b in self.der:
                pp.create_sgen(net, b, p_mw=self.pv_mw, q_mvar=0, sn_mva=1.1*self.pv_mw, type='PV')
            self.lm = Ltot/Ltot.max(); self.pm = PVtot/PVtot.max()     # normalised real 2016 profiles
            self.L0p = net.load.p_mw.values.copy(); self.L0q = net.load.q_mvar.values.copy()
            self.ties = [('line', i) for i in (32, 33, 34, 35, 36)]
            self.qmax = np.full(6, 0.44*1.1*self.pv_mw)                 # MVAr
            self.der_sgen = list(range(6))
        else:
            self.s = 2.0 if s is None else s
            net = copy.deepcopy(d['net']); self.der = [28, 17, 80, 12, 74, 82]
            self.ties = [('switch', i) for i in net.switch.index[~net.switch.closed]]
            sn = net.sgen.sn_mva.values*np.where(d['pv'], self.s, 1.0)
            net.sgen['sn_mva'] = sn
            self.der_sgen = [net.sgen.index[(net.sgen.bus == b) & d['pv']].tolist() for b in self.der]
            self.qmax = np.array([0.44*1.1*sn[i].sum() for i in self.der_sgen])
        self.net = net
        self.T = len(Ltot)
        tot_pv = (self.pm*self.pv_mw*6) if name == 'case33bw' else self.s*PVtot
        tot_l = (self.lm*self.L0p.sum()) if name == 'case33bw' else Ltot
        self.netload = tot_l - tot_pv
        self.t_peak = int(np.argmax(tot_l - (0 if name == 'case33bw' else 0)*tot_pv))
        self.t_maxrev = int(np.argmax(tot_pv - tot_l))
        self.tot_l, self.tot_pv = tot_l, tot_pv

    def set_op(self, net, t=None, op=None):
        """op: dict(lm=, pm=) for case33bw or a time index t (real snapshot). 'mean' -> annual mean snapshot."""
        d = sb_mv()
        if self.name == 'case33bw':
            if t == 'mean': lm, pm = self.lm.mean(), self.pm.mean()
            elif t == 'peak_nopv': lm, pm = self.lm.max(), 0.0
            elif t is not None: lm, pm = self.lm[t], self.pm[t]
            else: lm, pm = op['lm'], op['pm']
            net.load['p_mw'] = self.L0p*lm; net.load['q_mvar'] = self.L0q*lm
            net.sgen['p_mw'] = self.pv_mw*pm; net.sgen['q_mvar'] = 0.0
        else:
            if t == 'mean': Lp, Lq, G = d['Lp'].mean(0), d['Lq'].mean(0), d['Gp'].mean(0).copy()
            elif t == 'peak_nopv':
                tp = self.t_peak; Lp, Lq, G = d['Lp'][tp], d['Lq'][tp], d['Gp'][tp].copy(); G[d['pv']] = 0
            else: Lp, Lq, G = d['Lp'][t], d['Lq'][t], d['Gp'][t].copy()
            G = G.copy(); G[d['pv']] *= self.s
            net.load['p_mw'] = Lp; net.load['q_mvar'] = Lq; net.sgen['p_mw'] = G; net.sgen['q_mvar'] = 0.0
        return net

    def apply_config(self, cfg):
        """cfg = (frozenset of base-in-service lines to open, frozenset of ties to close)"""
        net = copy.deepcopy(self.net); lo, tc = cfg
        for l in lo: net.line.at[l, 'in_service'] = False
        for kind, i in tc:
            if kind == 'line': net.line.at[i, 'in_service'] = True
            else: net.switch.at[i, 'closed'] = True
        return net

def cyclomatic(net):
    g = top.create_nxgraph(net, respect_switches=True, multi=True)
    return g.number_of_edges() - g.number_of_nodes() + nx.number_connected_components(g)

def energised_ok(net):
    return len(top.unsupplied_buses(net, respect_switches=True)) == 0

# ---------------- AC solver (fixed-point Z-bus) and exact sensitivities ----------------
class ACFP:
    def __init__(self, net):
        pp.runpp(net, tolerance_mva=1e-10, max_iteration=50)
        I = net._ppc['internal']; self.base = I['baseMVA']
        Y = I['Ybus'].toarray(); n = Y.shape[0]; ref = int(I['ref'][0])
        self.nr = np.array([i for i in range(n) if i != ref]); self.ref = ref
        self.Vs = I['V'][ref]; self.Y = Y
        Ynn = Y[np.ix_(self.nr, self.nr)]; Yns = Y[self.nr, ref]
        self.Z = np.linalg.inv(Ynn); self.Vnl = -self.Z@(Yns*self.Vs)
        lk = net._pd2ppc_lookups['bus']; pos = {b: k for k, b in enumerate(self.nr)}
        self.lbus = np.array([pos[lk[b]] for b in net.load.bus.values])
        self.gbus = np.array([pos[lk[b]] for b in net.sgen.bus.values])
        self.dbus = None; self.n = n; self.lk = lk; self.pos = pos
        self.V_pp = I['V'].copy(); self.net = net
        self.vm_pp = net.res_bus.vm_pu.values.copy()
        self.inload = net.load.in_service.values; self.insg = net.sgen.in_service.values
    def set_der(self, der):
        self.dbus = np.array([self.pos[self.lk[b]] for b in der]); return self
    def S_from(self, Lp, Lq, Gp, Gq, extraQ=None):
        S = np.zeros(len(self.nr), complex)
        np.add.at(S, self.lbus, -(Lp + 1j*Lq)*self.inload/self.base)
        np.add.at(S, self.gbus, (Gp + 1j*Gq)*self.insg/self.base)
        if extraQ is not None: np.add.at(S, self.dbus, 1j*extraQ/self.base)
        return S
    def solve(self, S, V=None, tol=1e-12, it=200):
        V = self.Vnl.copy() if V is None else V
        for k in range(it):
            Vn = self.Vnl + self.Z@np.conj(S/V)
            if np.max(np.abs(Vn - V)) < tol: return Vn, k
            V = Vn
        raise RuntimeError('fixed point did not converge')
    def sens(self, Vn):
        """exact dVm/dQ (pu V per MVAr) at DER buses, Jacobian of the polar power-flow equations"""
        V = np.empty(self.n, complex); V[self.nr] = Vn; V[self.ref] = self.Vs
        Ibus = self.Y@V; dV = np.diag(V); dVn = np.diag(V/np.abs(V))
        dS_dVm = dV@np.conj(self.Y@dVn) + np.conj(np.diag(Ibus))@dVn
        dS_dVa = 1j*dV@np.conj(np.diag(Ibus) - self.Y@dV)
        nr = self.nr
        J = np.block([[dS_dVa[np.ix_(nr, nr)].real, dS_dVm[np.ix_(nr, nr)].real],
                      [dS_dVa[np.ix_(nr, nr)].imag, dS_dVm[np.ix_(nr, nr)].imag]])
        m = len(nr); rhs = np.zeros((2*m, len(self.dbus)))
        for c, b in enumerate(self.dbus): rhs[m + b, c] = 1.0/self.base
        sol = np.linalg.solve(J, rhs)
        return sol[m:][self.dbus, :]

def op_arrays(F, net):
    return (net.load.p_mw.values.copy(), net.load.q_mvar.values.copy(), net.sgen.p_mw.values.copy(),
            net.sgen.q_mvar.values.copy())

def sens_at(F, net_cfg, t):
    """AC sensitivity of configuration net_cfg at operating point t; also validates solver vs pandapower"""
    net = F.set_op(copy.deepcopy(net_cfg), t)
    S = ACFP(net).set_der(F.der)
    Vn, k = S.solve(S.S_from(*op_arrays(F, net)))
    err = np.max(np.abs(np.abs(Vn) - np.abs(S.V_pp[S.nr])))
    vm = np.abs(Vn)
    return S.sens(Vn), err, S, vm

# ---------------- set-based tools (all in units of ||X0||_2) ----------------
n2 = lambda A: np.linalg.norm(A, 2)
def dir_residual(A, B):
    """min_c ||A - c B||_2 and argmin c"""
    r = minimize_scalar(lambda c: n2(A - c*B), bounds=(0.05, 20), method='bounded', options={'xatol': 1e-6})
    return r.fun, r.x
def cheb(Xs):
    import cvxpy as cp
    m = Xs[0].shape[0]; C = cp.Variable((m, m)); r = cp.Variable()
    cp.Problem(cp.Minimize(r), [cp.sigma_max(X - C) <= r for X in Xs]).solve(solver=cp.CLARABEL)
    return float(r.value), C.value
def pair_lam(Xs):
    """lam_min(sym(Xi^T Xj)) for all vertex pairs (vectorised)"""
    A = np.array(Xs); M = np.einsum('iab,jac->ijbc', A, A); M = 0.5*(M + np.swapaxes(M, 2, 3))
    return np.linalg.eigvalsh(M)[..., 0]
