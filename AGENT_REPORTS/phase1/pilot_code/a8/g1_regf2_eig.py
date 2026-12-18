"""Diagnose the REGF2 ~77 Hz mode on Kundur: eigenvalues, participation, parameter sweeps."""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0]); from g0_common import *
def report(label, model, pars=None):
    ss = build_kundur(model, pars); mu = eig(ss)
    i = int(np.argmax(mu.real)); m = mu[i]
    s = f"{label:<38} n_x={ss.dae.n:3d} max Re={m.real:+9.3f} at Im={abs(m.imag):8.2f} rad/s ({abs(m.imag)/2/np.pi:6.2f} Hz)"
    return ss, i, s
for model, pars, lab in [(None,None,'Kundur no GFM'), ('REGF1',{}, 'REGF1 defaults'), ('REGF2',{}, 'REGF2 defaults'),
                         ('REGF3',{}, 'REGF3 defaults'), ('REGCV1',{}, 'REGCV1 defaults')]:
    ss, i, s = report(lab, model, pars); print(s)
    if model == 'REGF2':
        print("   top participation:", top_participation(ss, i))
        print("   PLL models:", ss.PLL2.n if hasattr(ss,'PLL2') else None, {k: getattr(ss.PLL2,k).v for k in ('Kp','Ki') if hasattr(ss.PLL2,k)} if ss.PLL2.n else '')
print("--- REGF2 sweeps (max Re of eigenvalues; mode freq) ---")
sweeps = [dict(), dict(dd=0.0), dict(mf=1.5), dict(mf=4.0), dict(Tpm=0.1), dict(Tpm=0.0125), dict(Tr=0.02), dict(Te=0.02),
          dict(KPv=1.0), dict(KPv=0.5,KIv=10), dict(KPi=0.2), dict(xf=0.1), dict(xf=0.3), dict(mf=4.0, Tpm=0.1)]
for p in sweeps:
    ss, i, s = report('REGF2 '+str(p), 'REGF2', p); print(s, '|', top_participation(ss, i, 4))
