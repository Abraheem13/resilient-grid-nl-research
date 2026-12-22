# case33bw quasi-static AC model: path-impedance fixed-point solver (batched), topology utilities, sensitivities.
import numpy as np, pandapower.networks as pn
_net = pn.case33bw(); BASE = _net.sn_mva; VN = _net.bus.vn_kv.values[0]; ZB = VN**2/BASE
NB = len(_net.bus); FB = _net.line.from_bus.values.astype(int); TB = _net.line.to_bus.values.astype(int)
ZL = (_net.line.r_ohm_per_km*_net.line.length_km + 1j*_net.line.x_ohm_per_km*_net.line.length_km).values/ZB
BASE_LINES = frozenset(range(32)); TIES = (32, 33, 34, 35, 36)
PL = np.zeros(NB); QL = np.zeros(NB)
for _, L in _net.load.iterrows(): PL[int(L.bus)] += L.p_mw/BASE; QL[int(L.bus)] += L.q_mvar/BASE
PL, QL = PL[1:], QL[1:]                      # reduced (buses 1..32), pu on 10 MVA
INV = np.array([8, 13, 17, 24, 29, 32]); II = INV-1
def tree(lines):
    """lines: iterable of in-service line idx. Returns parent-edge incidence Pm (NB-1 x nlines) or None if not a spanning tree."""
    lines = sorted(lines)
    if len(lines) != NB-1: return None
    adj = {b: [] for b in range(NB)}
    for l in lines: adj[FB[l]].append((TB[l], l)); adj[TB[l]].append((FB[l], l))
    par = {0: None}; order = [0]
    for b in order:
        for c, l in adj[b]:
            if c not in par: par[c] = (b, l); order.append(c)
    if len(par) != NB: return None
    Pm = np.zeros((NB, 37))
    for b in order[1:]:
        p, l = par[b]; Pm[b] = Pm[p]; Pm[b, l] = 1
    return Pm[1:]
def zmat(lines):
    Pm = tree(lines); assert Pm is not None, 'not radial/spanning'
    return (Pm*ZL) @ Pm.T, (Pm*ZL.imag) @ Pm.T
def pf(Z, s, V=None, tol=1e-12, it=60):
    """s: complex net consumption (NB-1,B) pu. Returns complex V (NB-1,B)."""
    if V is None: V = np.ones_like(s)
    for _ in range(it):
        Vn = 1.0 - Z @ np.conj(s/V)
        if np.max(np.abs(Vn-V)) < tol: return Vn
        V = Vn
    return Vn
def sens(Z, s, dq=1e-5):
    """AC dV/dq (|V| at INV rows, q at INV cols), pu/pu, by central differences (batched)."""
    B = np.repeat(s[:, None], 13, 1).astype(complex)
    for c, j in enumerate(II): B[j, 1+2*c] -= 1j*dq; B[j, 2+2*c] += 1j*dq   # q injection lowers net consumption
    Vm = np.abs(pf(Z, B))
    S = np.stack([(Vm[II, 1+2*c]-Vm[II, 2+2*c])/(2*dq) for c in range(6)], 1)
    return S
def restoration_configs():
    """Single-line fault on base line l (isolate by opening l) + close one tie that re-energises the downstream island.
    Returns list of (l, tie, frozenset(lines)); and list of unrestorable fault lines."""
    out, unr = [], []
    for l in range(32):
        rest = BASE_LINES-{l}; ok = False
        for t in TIES:
            L = rest | {t}
            if tree(L) is not None: out.append((l, t, frozenset(L))); ok = True
        if not ok: unr.append(l)
    return out, unr
TOPO_II = {'T0 base': BASE_LINES, 'T1 c34 o10': BASE_LINES-{10}|{34}, 'T2 c35 o15': BASE_LINES-{15}|{35},
           'T3 c36 o26': BASE_LINES-{26}|{36}, 'T4 c33 o13': BASE_LINES-{13}|{33}, 'T5 BaranWu-opt': BASE_LINES-{6,8,13,31}|{32,33,34,35}}
