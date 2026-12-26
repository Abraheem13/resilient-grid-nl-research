"""Rebuild the frozen vertex sets from the pinned SimBench wheel and the package's exact AC plant (I-054).

The frozen files (A5) are the reference: the certificate was computed on their bytes. This module re-runs A5's
recipes with the package plant (exact polar Jacobian; A5 used central differences, dq = 1e-5), so a rebuild cannot
reproduce the bytes. It is a provenance check: every frozen vertex must have a rebuilt vertex within REL_TOL x ||X0||_2,
and vice versa (Hausdorff, spectral norm). Vertex order is not compared (a hull is a set), except that vertex 0 of the
run-time set is X0 (frozen.vertex_set).

Recipes (stored units: X / ||X0||_2, X in p.u./MVAr):
  VC612.npy       A5 `code/certC2.py` verts((0.2, 0.6, 1.0), (0, PV_MW), (-1, 0, 1)), called by `code/certC3.py`:
                  34 configurations (base, (ii), (iii)) x load scale {0.2, 0.6, 1.0} of the case33bw nominal loads x
                  PV {0, 0.65 MW} at every DER x common-mode q = s Q_max, s in {-1, 0, 1}  -> 612 (X0 prepended at run time)
  VMV_mvr_x2.npy  A5 `code/mvr_cert2.py`: X0 + 97 configurations x {peak load without PV, maximum reverse flow,
                  annual mean} x s in {-1, 0, 1}                                                     -> 874
"""
from __future__ import annotations

import numpy as np

from ..grid import operating

REL_TOL = 1e-8          # x ||X0||_2; A5's central differences (dq = 1e-5) are accurate to ~1e-10 (measured 8e-11)


def _X(P, F, Lp, Lq, Gp, s):
    q = s * F.qmax(operating.p_der(F, Gp))
    V = P.solve(P.S_from(Lp, Lq, Gp, q_der=q))
    return P.sens(V, "q")


def parts(feeder: str):
    """What rebuild() reads of a World, without the frozen vertex set (for a host that does not have it yet)."""
    from types import SimpleNamespace
    from ..grid import configs, feeders
    from ..plants import nominal
    F = feeders.build(feeder); cl = configs.load(feeder)
    plants = [nominal.plant_for(F, c) for c in cl]
    X0 = plants[0].sens(plants[0].solve(plants[0].S_from(*operating.injections(F, "mean"))), "q")
    return SimpleNamespace(F=F, cfgs=cl, plants=plants, X0=X0, x0_norm=float(np.linalg.norm(X0, 2)))


def rebuild(W) -> np.ndarray:
    """Vertex set of world W in the stored units (no X0 prepended for case33bw, X0 first for MV-rural)."""
    F = W.F; n0 = W.x0_norm
    out = []
    if F.name == "case33bw":
        L0p, L0q = F.net.load.p_mw.values, F.net.load.q_mvar.values
        pmw = F.decl["pv"]["p_mw"]
        for ci in range(len(W.cfgs)):
            P = W.plants[ci]
            for al in (0.2, 0.6, 1.0):
                for pv in (0.0, pmw):
                    Gp = np.full(len(F.net.sgen), pv)
                    for s in (-1.0, 0.0, 1.0):
                        out.append(_X(P, F, al * L0p, al * L0q, Gp, s))
    else:
        out.append(W.X0)
        tr = operating.special_points(F)["max_reverse"]
        ops = [operating.injections(F, t) for t in ("peak_nopv", tr, "mean")]
        for ci in range(len(W.cfgs)):
            P = W.plants[ci]
            for Lp, Lq, Gp in ops:
                for s in (-1.0, 0.0, 1.0):
                    out.append(_X(P, F, Lp, Lq, Gp, s))
    return np.ascontiguousarray(np.array(out) / n0)


def compare(frozen: np.ndarray, rebuilt: np.ndarray) -> dict:
    """Both in stored units (relative to ||X0||). Hausdorff distance in the spectral norm, both directions."""
    if frozen.shape != rebuilt.shape:
        return dict(shape_ok=False, frozen_shape=list(frozen.shape), rebuilt_shape=list(rebuilt.shape))
    Ff = frozen.reshape(len(frozen), -1); Fr = rebuilt.reshape(len(rebuilt), -1)
    # nearest neighbour in Frobenius (cheap), then the spectral distance of that pair
    d2 = (Ff * Ff).sum(1)[:, None] + (Fr * Fr).sum(1)[None] - 2 * Ff @ Fr.T
    a = np.argmin(d2, 1); b = np.argmin(d2, 0)
    f2r = np.array([np.linalg.norm(frozen[i] - rebuilt[a[i]], 2) for i in range(len(frozen))])
    r2f = np.array([np.linalg.norm(rebuilt[j] - frozen[b[j]], 2) for j in range(len(rebuilt))])
    return dict(shape_ok=True, n=len(frozen), max_frozen_to_rebuilt=float(f2r.max()),
                max_rebuilt_to_frozen=float(r2f.max()), hausdorff=float(max(f2r.max(), r2f.max())),
                bijective=bool(len(set(a.tolist())) == len(frozen)), rel_tol=REL_TOL,
                within_tol=bool(max(f2r.max(), r2f.max()) <= REL_TOL))


def restore_low24(R: np.ndarray, low: bytes) -> np.ndarray:
    """The frozen doubles from the rebuild R and the low 24 mantissa bits of each frozen value (3 bytes, little-endian,
    C order). Exact if every rebuilt value is within 2**23 - 1 units in the last place (relative 1e-9) of the frozen
    one; the caller checks the SHA-256. The bits alone carry no usable SimBench data (the 40 leading bits are absent)."""
    i = np.ascontiguousarray(R, dtype=np.float64).view(np.int64).ravel()
    b = np.frombuffer(low, np.uint8).reshape(-1, 3).astype(np.int64)
    if len(b) != len(i):
        raise ValueError(f"{len(b)} corrections for {len(i)} values (the rebuild has another shape)")
    d = ((b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16) - i + (1 << 23)) % (1 << 24) - (1 << 23)
    return (i + d).view(np.float64).reshape(R.shape)
