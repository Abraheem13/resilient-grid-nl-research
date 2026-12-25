"""A6 §10 evidence (2): synthetic loops only (no plant, no draw, no learner). Linear plant v = v0(t) + X q + noise,
with sun/load drift, switches (X and v0 step), DER disconnections, moving Q_max, the D-018 box and the uniform dither;
the frozen OFO step (control/ofo.py) on a GIVEN, unprojected X_c, and the B1 droop (control/droop.py).
Output: events n_osc, oscillation ticks and the threshold sweep per case. Run: uv run python osc_synthetic.py
"""
import json
import math
import sys

import numpy as np

from cvvbench.control import droop, ofo
from cvvbench.control import oscillation as OS

M, DAYS, A_D = 6, 7, 0.1
T = DAYS * 1440


def plant(seed=0):
    r = np.random.default_rng(seed)
    L = np.abs(r.standard_normal((M, M))) * 0.3 + np.eye(M)
    X = 0.3 * (L @ L.T) / np.linalg.norm(L @ L.T, 2)          # symmetric, positive, ||X|| = 0.3 pu per unit q:
    #   authority ||X|| b ~ 0.08 pu > the voltage swing 0.03 pu, so the loop is mostly inside the box
    X2 = X * (1 + 0.3 * r.uniform(-1, 1, (M, M)))            # switched topology: different X
    X2 = 0.5 * (X2 + X2.T)
    return X, X2, r


def scenario(seed=0, box_active=False):
    X, X2, r = plant(seed)
    t = np.arange(T)
    sun = np.clip(np.sin(2 * np.pi * ((t % 1440) - 360) / 1440), 0, None)
    v0 = (1.0 + 0.04 * sun - 0.02 * np.sin(2 * np.pi * (t % 1440) / 1440 + 1.0))[:, None] + 0.002 * r.standard_normal((T, 1))
    if box_active:
        v0 = v0 + 0.15                                        # over-voltage beyond the authority: q_c held at -b
    v0 = np.repeat(v0, M, axis=1) + 0.003 * r.standard_normal((1, M))
    qmax = 0.3 * (0.4 + 0.6 * np.sqrt(np.clip(1 - sun ** 2, 0, 1)))[:, None] * np.ones(M)
    sw = np.zeros(T, bool)
    sw[r.choice(T, 12, replace=False)] = True                 # 12 switches in 7 days (X <-> X2, v0 step)
    disc = {int(k): int(r.integers(M)) for k in r.choice(T, 6, replace=False)}   # 6 DER disconnections, 15-min delay
    return X, X2, v0, qmax, sw, disc, r


def run_ofo(alpha_bar, Xc_scale=1.0, Xc_rot=0.0, seed=0, box_active=False, rho_bar=0.25):
    X, X2, v0, qmax, sw, disc, r = scenario(seed, box_active)
    n2 = np.linalg.norm(X, 2) ** 2
    P = ofo.OFOParams(rho=rho_bar * n2, alpha=alpha_bar / n2, v_ref=1.0, a_d=A_D)
    K = np.zeros((M, M)); K[0, 1], K[1, 0] = 1, -1
    Xa, Xc_of = X, None
    qc = np.zeros(M); qcs = np.zeros((T, M)); off_until = np.zeros(M)
    step_v = 0.0
    for k in range(T):
        if sw[k]:
            Xa = X2 if Xa is X else X; step_v = 0.01 * r.uniform(-1, 1)
        if k in disc:
            i = disc[k]; qc = qc.copy(); qc[i] = 0.0; off_until[i] = k + 15
        Xc = Xc_scale * (Xa + Xc_rot * np.linalg.norm(Xa, 2) * K)      # wrong sensitivity, used unprojected
        qc, q, d, _ = ofo.enter_tick(qc, qmax[k], A_D, r.uniform(-1, 1, M))
        off = off_until > k
        q = q.copy(); d = d.copy(); q[off] = 0; d[off] = 0
        v = v0[k] + step_v + Xa @ q + 1e-3 * r.standard_normal(M)
        qcs[k] = q - d                                                   # detector input: q_c,t = q_t - d_t
        qc = ofo.step(qc, Xc, v, qmax[k], P)
    return qcs, qmax.mean(1)


def run_droop(gamma_r, d_s, d_db=0.0, T_v=math.inf, seed=0, gain=1.0):
    X, X2, v0, qmax, sw, disc, r = scenario(seed)
    Xg = gain * X
    dp = droop.Droop(droop.DroopParams(d_db=d_db, d_s=d_s, gamma_r=gamma_r, v_ref=1.0, d_c=0.0, T_v_s=T_v), M)
    qc = np.zeros(M); qcs = np.zeros((T, M)); Xa = Xg
    for k in range(T):
        if sw[k]:
            Xa = gain * X2 if Xa is Xg else Xg
        q = droop.applied(qc, qmax[k])
        v = v0[k] + Xa @ q + 1e-3 * r.standard_normal(M)
        qcs[k] = qc
        qc = droop.step(qc, v, qmax[k], dp)
    return qcs, qmax.mean(1)


def spectral_radius_ofo(alpha_bar, Xc_scale=1.0, Xc_rot=0.0, rho_bar=0.25, seed=0):
    X, X2, *_ = scenario(seed)
    K = np.zeros((M, M)); K[0, 1], K[1, 0] = 1, -1
    out = []
    for Xa in (X, X2):
        n2 = np.linalg.norm(X, 2) ** 2
        Xc = Xc_scale * (Xa + Xc_rot * np.linalg.norm(Xa, 2) * K)
        Mx = np.eye(M) - alpha_bar / n2 * (Xc.T @ Xa + rho_bar * n2 * np.eye(M))
        ev = np.linalg.eigvals(Mx)
        out.append((max(abs(ev)), max([abs(e) for e in ev if e.real < 0] or [0.0])))
    return max(o[0] for o in out), max(o[1] for o in out)          # spectral radius; |lambda| of the alternating modes


def evaluate(qcs, qbar):
    st = OS.trace_stats(qcs, np.repeat(qbar[:, None], M, 1))
    res = {"default": OS.count_events(st)}
    for r2 in (0.5, 0.6, 0.7, 0.8, 0.9):
        for rh in (0.9, 0.95, 0.97, 0.99, 1.0):
            res[f"R2>={r2},r>={rh}"] = OS.count_events(st, r2_min=r2, r_hat_min=rh)
    return res, st


if __name__ == "__main__":
    rows = []
    cases = [("stable frozen gain a=0.15", dict(kind="ofo", alpha_bar=0.15)),
             ("stable, box active (over-voltage)", dict(kind="ofo", alpha_bar=0.15, box_active=True)),
             ("stable, X_c 3x too large", dict(kind="ofo", alpha_bar=0.15, Xc_scale=3.0))]
    for ab in (0.8, 1.2, 1.4, 1.5, 1.55, 1.6, 1.65, 1.8, 2.5, 4.0):
        cases.append((f"gain sweep a={ab}", dict(kind="ofo", alpha_bar=ab)))
    for s in (5.0, 9.0, 10.0, 11.0, 12.0, 20.0):
        cases.append((f"unprojected X_c = {s} X", dict(kind="ofo", alpha_bar=0.15, Xc_scale=s)))
    for s, rot in ((8.0, 0.5), (12.0, 0.5), (12.0, 1.0)):
        cases.append((f"unprojected X_c = {s}(X + {rot}||X|| K) non-symmetric", dict(kind="ofo", alpha_bar=0.15,
                                                                                   Xc_scale=s, Xc_rot=rot)))
    for g, ds, gain in ((0.5, 0.08, 1.0), (1.0, 0.08, 1.0), (1.0, 0.01, 1.0), (1.0, 0.01, 3.0), (1.0, 0.01, 6.0),
                        (0.6, 0.01, 6.0)):
        cases.append((f"droop gamma_r={g} d_s={ds} plant x{gain}", dict(kind="droop", gamma_r=g, d_s=ds, gain=gain)))
    for name, c in cases:
        kind = c.pop("kind")
        if kind == "ofo":
            qcs, qbar = run_ofo(**c)
            rho, lneg = spectral_radius_ofo(c.get("alpha_bar"), c.get("Xc_scale", 1.0), c.get("Xc_rot", 0.0))
        else:
            qcs, qbar = run_droop(**c)
            rho = lneg = float("nan")
        res, st = evaluate(qcs, qbar)
        rows.append(dict(case=name, spectral_radius=rho, alt_mode_modulus=lneg, n_osc=res["default"][0], osc_ticks=res["default"][1],
                         r2_p99=float(np.nanpercentile(st[:, 1], 99)), sweep=res))
        print(f"{name:52s} rho(M)={rho:6.3f} |lam_alt|={lneg:6.3f}  n_osc={res['default'][0]:4d} ticks={res['default'][1]:6d}  "
              f"R2max p99 (windows with r_hat>=0.9)={rows[-1]['r2_p99']:.3f}", flush=True)
    json.dump(rows, open(sys.argv[1] if len(sys.argv) > 1 else "osc_synthetic.json", "w"), indent=1)
