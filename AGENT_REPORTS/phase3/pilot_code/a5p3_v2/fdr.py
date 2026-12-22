# Generic MV feeder access for bank pickles: MV-rural (mvr_x2/x3.pkl, A7 g1lib) and SimBench screen feeders (gs5_urban/comm.pkl).
import os, sys, pickle, numpy as np
GS = '/tmp/claude-0/s/127954732872/scratchpad/a7p3/gscreen'; sys.path.insert(0, GS); sys.path.insert(0, GS + '/..')
FEED = os.environ.get('FEED', 'mvr_x2')
L = pickle.load(open(f'../{FEED}.pkl', 'rb')); B, X0 = L['B'], L['X0']; nX = np.linalg.norm(X0, 2); s = L['s']
if FEED.startswith('mvr'):
    from g1lib import sb_mv
    d = sb_mv(); LP, LQ, GP = d['Lp'], d['Lq'], d['Gp']*np.where(L['pvmask'], s, 1.0)
else:
    from gslib import SBFeeder
    F = SBFeeder(L['key'], 'a'); LP, LQ, GP = F.Lp, F.Lq, F.Gp*np.where(F.pv, s, 1.0)
PVM = L['pvmask']; DS = L['der_sgen']; SN = L['der_sn']*1.1; QM = L['qmax']; BANK = list(B)
VREF = float(B['T0 base']['Vs'].real)                      # declared rule: V_ref = substation set-point
def Svec(b, Lp, Lq, Gp):
    S = np.zeros(len(b['nr']), complex)
    np.add.at(S, b['lbus'], -(Lp+1j*Lq)*b['inload']/b['base']); np.add.at(S, b['gbus'], Gp*b['insg']/b['base']); return S
def sens(b, Vn):
    n = b['n']; nr = b['nr']; Y = b['Y']; V = np.empty(n, complex); V[nr] = Vn; V[b['ref']] = b['Vs']
    Ib = Y@V; dV = np.diag(V); dVn = np.diag(V/np.abs(V))
    a = dV@np.conj(Y@dVn) + np.conj(np.diag(Ib))@dVn; g = 1j*dV@np.conj(np.diag(Ib) - Y@dV)
    J = np.block([[g[np.ix_(nr, nr)].real, a[np.ix_(nr, nr)].real], [g[np.ix_(nr, nr)].imag, a[np.ix_(nr, nr)].imag]])
    m = len(nr); r = np.zeros((2*m, 6))
    for c, k in enumerate(b['dbus']): r[m+k, c] = 1.0/b['base']
    return np.linalg.solve(J, r)[m:][b['dbus']]
def solve(b, S, V=None, tol=1e-11):
    """S: (nr,) or (nr,M) complex injections. Z-bus fixed point."""
    V = (b['Vnl'] if S.ndim == 1 else np.repeat(b['Vnl'][:, None], S.shape[1], 1)) if V is None else V
    for _ in range(300):
        Vn = (b['Vnl'] if S.ndim == 1 else b['Vnl'][:, None]) + b['Z']@np.conj(S/V)
        if np.max(np.abs(Vn-V)) < tol: return Vn
        V = Vn
    return Vn
def pd_of(Gp): return np.array([Gp[x].sum() for x in DS])
def qmax_of(Gp): return np.minimum(QM, np.sqrt(np.maximum(SN**2-pd_of(Gp)**2, 0)))
