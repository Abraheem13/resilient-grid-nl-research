"""Contraction certificate for the local Volt/VAR loop between central commands (docs/COMMLOSS_DESIGN.md section 9;
statement and proof in docs/COMMLOSS_STABILITY.md). NumPy / SciPy only.

Closed loop, one tick per minute, m = 6 inverters:

    q_i(t+1) = q_i(t) + gamma * (clip(f_i(v_i(t), ...), -qmax_i, qmax_i) - q_i(t)),      v = h(q)

with f_i non-increasing in its own voltage and |d f_i / d v_i| <= K_i (MVAr per p.u.). The difference of two
trajectories under the same inputs obeys dq(t+1) = M_t dq(t),

    M_t = (1 - gamma) I - gamma D_t K X_t,      D_t = diag(d), d in [0, 1]^m,      X_t in conv{X_s}.

Certificate: one fixed norm ||x||_T = ||T x||_2 (T = I, T = diag(W), or a full matrix) with

    rate = max_s max_{d in {0,1}^m} || T ((1 - gamma) I - gamma D K X_s) T^-1 ||_2  <  1.

Units: K in MVAr per p.u., X in p.u. per MVAr, so K X is dimensionless.
Pattern p <-> d: bit j of p is d_j (inverter j, controller order); pattern 0 is "every slope off".
"""
from __future__ import annotations

import functools
import json
import os
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

try:                                                   # constants live in cvvbench/commloss/__init__.py (design §10)
    from . import GAMMA
except ImportError:                                    # package file not written yet: design values
    GAMMA = 0.35
try:
    from . import COMMLOSS_ROOT
except ImportError:
    COMMLOSS_ROOT = 20261230
from . import FEEDERS

__all__ = ["GAMMA", "patterns", "rate", "weighted_rate", "search_weight", "matrix_weight", "max_uniform_scale", "cap",
           "sample_sensitivities", "covering_margin", "rate_with_margin", "slope_1547", "classical", "necessary_scale",
           "anchor_memory_gain", "report", "main"]

SEED_STREAM = 9                 # spawn_key prefix of this module in the COMMLOSS_ROOT tree (section 9)
K_S = 0.44                      # reactive limit as a share of the rating
PV_P_MW = 0.65                  # case33bw PV rating per inverter at pv_scale = 1 (configs/feeders/case33bw.yaml)
S_OVER_P = 1.1
CURVE_1547 = (0.92, 0.98, 1.02, 1.08)
_CHUNK = 1024


# --------------------------------------------------------------------------------------------- core: batched norms
def patterns(m: int = 6) -> np.ndarray:
    """All 2^m corner patterns of D as a (2^m, m) array of 0/1; bit j of the row index is d_j."""
    return ((np.arange(2 ** m)[:, None] >> np.arange(m)[None, :]) & 1).astype(float)


def _workers(workers):
    return max(1, min(4, os.cpu_count() or 1)) if workers is None else max(1, int(workers))


def _as_T(m: int, W=None, T=None):
    """(T, T^-1) of the norm ||T x||_2. W: diagonal (m,), T: full (m, m); neither -> identity."""
    if W is not None and T is not None:
        raise ValueError("give W (diagonal) or T (full matrix), not both")
    if W is not None:
        w = np.asarray(W, float)
        if w.shape != (m,) or not np.all(np.isfinite(w)) or np.any(w <= 0):
            raise ValueError("W must be m finite positive numbers")
        return np.diag(w), np.diag(1.0 / w)
    if T is None:
        return np.eye(m), np.eye(m)
    T = np.asarray(T, float)
    if T.shape == (m,):
        return _as_T(m, W=T)
    if T.shape != (m, m):
        raise ValueError("T must be (m, m)")
    return T, np.linalg.inv(T)


def _prep(K, X_set, W=None, T=None):
    """B_s = K X_s T^-1 (N, m, m) and L_p = T diag(d_p) (2^m, m, m), so that T D K X_s T^-1 = L_p B_s."""
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    if X.ndim != 3 or X.shape[1] != X.shape[2]:
        raise ValueError("X_set must be (N, m, m)")
    m = X.shape[1]
    K = np.broadcast_to(np.asarray(K, float), (m,))
    if np.any(K < 0) or not np.all(np.isfinite(K)):
        raise ValueError("slope bounds K must be finite and >= 0")
    Tm, Ti = _as_T(m, W, T)
    B = (K[None, :, None] * X) @ Ti
    L = Tm[None, :, :] * patterns(m)[:, None, :]
    return B, L


def _top_sv(M: np.ndarray) -> np.ndarray:
    """Spectral norm of a stack of square matrices: sqrt(lambda_max(M M^T)) (batched LAPACK, releases the GIL)."""
    G = M @ np.swapaxes(M, -1, -2)
    return np.sqrt(np.maximum(np.linalg.eigvalsh(G)[..., -1], 0.0))


def _pair_norms(B, L, gamma, scale, i_s, i_p, workers=None) -> np.ndarray:
    """|| (1 - gamma) I - gamma * scale * L[i_p] B[i_s] ||_2 for the listed (sample, pattern) pairs."""
    m = B.shape[1]
    cI = (1.0 - gamma) * np.eye(m)
    n = len(i_s)
    if n == 0:
        return np.zeros(0)

    def blk(a):
        return _top_sv(cI - (gamma * scale) * (L[i_p[a:a + 32 * _CHUNK]] @ B[i_s[a:a + 32 * _CHUNK]]))
    starts = range(0, n, 32 * _CHUNK)
    w = _workers(workers)
    if w == 1 or n <= 32 * _CHUNK:
        return np.concatenate([blk(a) for a in starts])
    with ThreadPoolExecutor(w) as ex:
        return np.concatenate(list(ex.map(blk, starts)))


def _all_norms(B, L, gamma, scale=1.0, workers=None) -> np.ndarray:
    """(N, 2^m) spectral norms of T ((1 - gamma) I - gamma * scale * D_p K X_s) T^-1."""
    N, m, _ = B.shape
    cI = (1.0 - gamma) * np.eye(m)

    def blk(a):
        return _top_sv(cI - (gamma * scale) * (L[None, :, :, :] @ B[a:a + _CHUNK, None, :, :]))
    starts = range(0, N, _CHUNK)
    w = _workers(workers)
    if w == 1 or N <= _CHUNK:
        return np.concatenate([blk(a) for a in starts])
    with ThreadPoolExecutor(w) as ex:
        return np.concatenate(list(ex.map(blk, starts)))


def _check_gamma(gamma):
    if not (0.0 < gamma <= 1.0):
        raise ValueError("gamma must be in (0, 1]")


def rate(K, X_set, gamma: float = GAMMA, *, W=None, T=None, per_sample: bool = False, workers=None) -> dict:
    """Worst spectral norm of T ((1 - gamma) I - gamma D K X_s) T^-1 over the samples X_s (N, m, m) and over all 2^m
    corner patterns D. T = I by default; W (m,) is a diagonal T; T (m, m) a full one.

    Returns: rate; argmax = (sample index, pattern index); argmax_D (m,) 0/1; per_pattern (2^m,) maxima over the
    samples and per_pattern_argmax (2^m,) sample indices; per_sample (N,) maxima over patterns if asked."""
    _check_gamma(gamma)
    B, L = _prep(K, X_set, W, T)
    nrm = _all_norms(B, L, gamma, 1.0, workers)
    pp = nrm.max(0)
    pa = nrm.argmax(0)
    p = int(pp.argmax())
    out = {"rate": float(pp[p]), "argmax": (int(pa[p]), p), "argmax_D": patterns(B.shape[1])[p],
           "per_pattern": pp, "per_pattern_argmax": pa, "gamma": float(gamma), "n_samples": int(B.shape[0])}
    if per_sample:
        out["per_sample"] = nrm.max(1)
    return out


def weighted_rate(K, X_set, W, gamma: float = GAMMA, **kw) -> dict:
    """rate() in the norm ||diag(W) x||_2, i.e. the spectral norm of W M W^-1."""
    return rate(K, X_set, gamma, W=W, **kw)


# --------------------------------------------------------------------------------------------- weights
def _gmean1(w):
    w = np.asarray(w, float)
    return w / np.exp(np.mean(np.log(w)))


def search_weight(K, X_set, gamma: float = GAMMA, *, n_pairs: int = 384, rounds: int = 4, maxiter: int = 400,
                  W0=None, workers=None) -> dict:
    """Search a diagonal W that makes the certified rate small. Candidates: W = 1, W = K^(-1/2) (symmetrises K X for a
    symmetric X), W0 if given; then Nelder-Mead on log W over a working list of (sample, pattern) pairs: the n_pairs
    largest norms and the worst sample of every pattern from each full evaluation so far (cutting planes). Every
    reported rate is a FULL evaluation, and W = 1 is always a candidate, so the result is never worse than the
    unweighted rate. Deterministic.

    Returns: rate, W (geometric mean 1), rate_unweighted, rate_K_half, n_full_evals."""
    from scipy.optimize import minimize
    _check_gamma(gamma)
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    N, m, _ = X.shape
    K = np.broadcast_to(np.asarray(K, float), (m,)).copy()
    kpos = np.where(K > 0, K, np.max(K) if np.max(K) > 0 else 1.0)
    cands = [np.ones(m), _gmean1(kpos ** -0.5)]
    if W0 is not None:
        cands.append(_gmean1(W0))
    P = patterns(m)
    KX = K[None, :, None] * X
    pairs = set()
    full = []                                                  # (rate, W)

    def full_eval(w):
        B, L = _prep(K, X, W=w)
        nrm = _all_norms(B, L, gamma, 1.0, workers)
        full.append((float(nrm.max()), np.array(w, float)))
        n0 = len(pairs)
        flat = nrm.ravel()
        top = np.argpartition(flat, -min(n_pairs, flat.size))[-min(n_pairs, flat.size):]
        pairs.update(int(i) for i in top)
        pairs.update(int(s) * nrm.shape[1] + p for p, s in enumerate(nrm.argmax(0)))
        return float(nrm.max()), len(pairs) > n0

    r_unw, _ = full_eval(cands[0])
    r_half, _ = full_eval(cands[1])
    for w in cands[2:]:
        full_eval(w)
    for _ in range(max(0, rounds)):
        idx = np.fromiter(sorted(pairs), int)
        i_s, i_p = idx // P.shape[0], idx % P.shape[0]
        KXs, Ps = KX[i_s], P[i_p]
        cI = (1.0 - gamma) * np.eye(m)

        def obj(lw):                                           # W D K X W^-1 = D K (W X W^-1): entrywise scaling
            w = np.exp(lw - lw.mean())
            A = KXs * (Ps * w[None, :])[:, :, None] / w[None, None, :]
            return float(_top_sv(cI - gamma * A).max())
        w0 = min(full, key=lambda t: t[0])[1]
        res = minimize(obj, np.log(w0), method="Nelder-Mead", options={"maxiter": maxiter, "xatol": 1e-4, "fatol": 1e-8})
        r_new, grew = full_eval(_gmean1(np.exp(res.x - res.x.mean())))
        if not grew or r_new <= res.fun + 1e-9:                # the working list already held the binding pairs
            break
    r_best, w_best = min(full, key=lambda t: t[0])
    return {"rate": float(r_best), "W": _gmean1(w_best), "rate_unweighted": float(r_unw), "rate_K_half": float(r_half),
            "n_full_evals": len(full)}


def matrix_weight(X_ref) -> np.ndarray:
    """T = P^(1/2) with P the symmetric part of X_ref (a sample, or the mean of a set if X_ref is (N, m, m)).

    Why: for ONE symmetric positive definite X and T = X^(1/2), T M T^-1 = (1 - gamma) I - gamma X^(1/2) D K X^(1/2) is
    symmetric with spectrum in [1 - gamma - gamma lambda_max(K X), 1 - gamma], so the certified rate equals
    max(1 - gamma, gamma (1 + lambda_max(K X)) - 1): the necessary value. For a set of X it is a common norm only as
    good as the set is tight: on case33bw with six topologies it certifies LESS than T = I (report, norms="matrix").
    Caution: a full T does not cover an extra clip of the state q itself (docs/COMMLOSS_STABILITY.md section 6);
    T = I and diagonal W do."""
    X = np.asarray(X_ref, float)
    if X.ndim == 3:
        X = X.mean(0)
    P = 0.5 * (X + X.T)
    lam, U = np.linalg.eigh(P)
    if lam.min() <= 0:
        raise ValueError("the symmetric part of X_ref is not positive definite")
    return (U * np.sqrt(lam)) @ U.T


def _kappa(K, W=None, T=None) -> float:
    """max over D in [0,1]^m of ||T D K T^-1||_2 (= max K for T = I or diagonal)."""
    K = np.asarray(K, float)
    m = len(K)
    if T is None or np.asarray(T).ndim == 1:
        return float(np.max(K))
    Tm, Ti = _as_T(m, None, T)
    return float(_top_sv((Tm[None] * (patterns(m) * K[None, :])[:, None, :]) @ Ti).max())


# --------------------------------------------------------------------------------------------- slope caps
def max_uniform_scale(K_shape, X_set, gamma: float = GAMMA, target_rate: float = 0.98, *, W=None, T=None,
                      delta: float = 0.0, rtol: float = 1e-7, workers=None) -> float:
    """Largest s >= 0 with rate(s * K_shape) + gamma * s * kappa * delta <= target_rate (kappa = max K_shape for T = I
    or diagonal; delta = covering margin, 0 by default).

    Exact bisection: for every (sample, pattern) pair g(s) = ||T ((1-gamma) I - gamma s D K X) T^-1|| + gamma s kappa
    delta is convex in s with g(0) = 1 - gamma < target, so {s: g(s) <= target} is an interval [0, s_pair] and a pair
    that passes at an upper bracket can never bind below it. Only the failing pairs are kept from one step to the
    next. Returns inf if no finite scale violates the target (K_shape X = 0)."""
    _check_gamma(gamma)
    if not (1.0 - gamma < target_rate <= 1.0):
        raise ValueError("target_rate must be in (1 - gamma, 1]: the pattern D = 0 has norm exactly 1 - gamma")
    B, L = _prep(K_shape, X_set, W, T)
    N, m, _ = B.shape
    kap = _kappa(np.broadcast_to(np.asarray(K_shape, float), (m,)), W, T) if delta > 0 else 0.0
    nB = float(np.sqrt((B ** 2).sum((1, 2)).max()))
    if nB == 0.0:
        return float("inf")
    lam = np.linalg.eigvals(B @ L[-1])                       # spectrum of K X (similar): necessary bound, D = I
    lam = lam.real[np.abs(lam.imag) < 1e-9 * np.abs(lam).max()]
    hi = ((1.0 + target_rate) / gamma - 1.0) / lam.max() * (1.0 + 1e-6) if lam.size and lam.max() > 0 else 1.0 / nB
    lo = 0.0
    while True:                                              # upper bracket: a scale that fails
        g = _all_norms(B, L, gamma, hi, workers) + gamma * hi * kap * delta
        bad = g > target_rate
        if bad.any():
            break
        lo, hi = hi, 2.0 * hi
        if hi > 1e12 / nB:
            return float("inf")
    i_s, i_p = np.nonzero(bad)
    while hi - lo > rtol * hi:
        mid = 0.5 * (lo + hi)
        g = _pair_norms(B, L, gamma, mid, i_s, i_p, workers) + gamma * mid * kap * delta
        bad = g > target_rate
        if bad.any():
            hi = mid
            i_s, i_p = i_s[bad], i_p[bad]
        else:
            lo = mid
    return float(lo)


def _shape(X_set, shape) -> np.ndarray:
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    m = X.shape[1]
    if isinstance(shape, str):
        if shape == "uniform":
            return np.ones(m)
        if shape == "inverse_diag":                           # same own-bus loop gain K_i X_ii for every inverter
            d = np.einsum("nii->i", X) / len(X)               # mean over the samples of X_ii
            return d.min() / d                                # largest entry 1
        raise ValueError(f"unknown shape {shape!r}")
    k = np.asarray(shape, float)
    if k.shape != (m,):
        raise ValueError("shape must be 'uniform', 'inverse_diag' or an (m,) array")
    return k


def cap(X_set, gamma: float = GAMMA, target_rate: float = 0.98, shape="uniform", *, norm: str = "euclid", W=None,
        T=None, delta: float = 0.0, search_rounds: int = 2, return_info: bool = False, workers=None):
    """Slope caps K_cap (m,), MVAr per p.u.: the largest multiple of the shape whose certified rate (plus the covering
    term gamma * kappa * delta, if delta > 0) stays at or below target_rate.

    shape: "uniform" (the same K for every inverter), "inverse_diag" (K_i proportional to 1 / mean_s X_s,ii), or an
    (m,) array. norm: "euclid" (T = I), "diag" (diagonal W, searched), "matrix" (T = matrix_weight(X_set)); an explicit
    W or T overrides it. delta must be measured in the SAME norm (covering_margin(..., W=, T=)).
    With return_info=True also returns {scale, shape, rate, W, T, norm}."""
    ks = _shape(X_set, shape)
    info = {"norm": norm, "W": None, "T": None}
    if W is not None or T is not None:
        info["norm"] = "given"
        s = max_uniform_scale(ks, X_set, gamma, target_rate, W=W, T=T, delta=delta, workers=workers)
        info["W"], info["T"] = W, T
    elif norm == "euclid":
        s = max_uniform_scale(ks, X_set, gamma, target_rate, delta=delta, workers=workers)
    elif norm == "matrix":
        T = matrix_weight(X_set)
        s = max_uniform_scale(ks, X_set, gamma, target_rate, T=T, delta=delta, workers=workers)
        info["T"] = T
    elif norm == "diag":
        s = max_uniform_scale(ks, X_set, gamma, target_rate, delta=delta, workers=workers)
        W = np.ones(len(ks))
        w_half = _gmean1(np.where(ks > 0, ks, ks.max() if ks.max() > 0 else 1.0) ** -0.5)   # scale-free candidate
        if np.ptp(w_half) > 1e-12:
            s_half = max_uniform_scale(ks, X_set, gamma, target_rate, W=w_half, delta=delta, workers=workers)
            if s_half > s:
                s, W = s_half, w_half
        for _ in range(max(0, search_rounds)):                # W searched at the current cap; the cap can only grow
            if not np.isfinite(s):
                break
            w_new = search_weight(s * ks, X_set, gamma, W0=W, workers=workers)["W"]
            s_new = max_uniform_scale(ks, X_set, gamma, target_rate, W=w_new, delta=delta, workers=workers)
            gain = s_new / s - 1.0
            if s_new > s:
                s, W = s_new, w_new
            if gain <= 5e-3:
                break
        info["W"] = W
    else:
        raise ValueError(f"unknown norm {norm!r}")
    K_cap = s * ks
    if not return_info:
        return K_cap
    info.update(scale=float(s), shape=ks)
    if np.isfinite(s):
        info["rate"] = rate(K_cap, X_set, gamma, W=info["W"], T=info["T"], workers=workers)["rate"]
    return K_cap, info


def necessary_scale(K_shape, X_set, gamma: float = GAMMA, target_rate: float = 0.98) -> float:
    """Upper limit of ANY certificate: with D = I the matrix M has the eigenvalue 1 - gamma - gamma s lambda for every
    real eigenvalue lambda of K_shape X_s, so no norm certifies target_rate beyond
    s = ((1 + target) / gamma - 1) / max_s lambda_max(K_shape X_s)."""
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    K = np.broadcast_to(np.asarray(K_shape, float), (X.shape[1],))
    lam = np.linalg.eigvals(K[None, :, None] * X)
    lam = lam.real[np.abs(lam.imag) < 1e-9 * np.abs(lam).max()]
    return float(((1.0 + target_rate) / gamma - 1.0) / lam.max())


# --------------------------------------------------------------------------------------------- AC sensitivities
@functools.lru_cache(maxsize=2)
def _plants(feeder: str):
    """(Feeder, [(label, ACPlant)]) for the base topology and the family-(ii) configurations. Built once per process:
    the admittance matrix does not depend on the PV scale or on the injections."""
    from ..grid import configs, feeders
    from ..plants.fixed_point_ac import ACPlant
    F = feeders.build(feeder)
    fam = [c for c in configs.load(feeder) if c.family in ("base", "ii")]
    return F, [(c.label, ACPlant(F.apply_config(c.spec), F.der_buses, tol=1e-12)) for c in fam]


def sample_sensitivities(feeder: str = "case33bw", pv_scale: float = 1.0, n_states: int = 200, seed: int = 0, *,
                         n_random_q: int = 5, q_mode: str = "corners", q_box: str = "static",
                         load_range: tuple = (0.2, 1.1), load_sd: float = 0.10, pv_sd: float = 0.25,
                         pv_over: float = S_OVER_P, extremes: bool = True, holdout: bool = False,
                         return_states: bool = False):
    """AC sensitivities X = d|V_der| / dq (p.u. per MVAr) from ACPlant.sens_q: (N, 6, 6),
    N = 6 configurations x (n_states + 128 extreme states) x (3 + n_random_q).

    Configurations: base topology and the five family-(ii) ones. Per configuration:
    - n_states random states: load multiplier a ~ U(load_range) times a per-load factor
      clip(1 + load_sd N(0,1), 0.5, 1.5) at constant power factor; PV per inverter =
      0.65 MW x pv_scale x clip(b (1 + pv_sd N(0,1)), 0, pv_over), b ~ U(0, 1). pv_over = 1.1 is the inverter rating S
      (the clip of cvvbench.data.exo); 1.0 stops at the PV rating;
    - extremes=True (main sets; never for holdout=True): the 2 x 2^6 corner states, load multiplier at either end of
      load_range (no element spread) x every inverter's PV at 0 or at its maximum. They come first.
    q patterns per state (q_mode="corners"): 0, all +qbar, all -qbar, n_random_q random mixed-sign corners;
    q_mode="interior": 3 + n_random_q points uniform in the box (for hold-out sets).
    q_box="static": qbar = 0.44 S, the box that contains q(t) for every history, because
    qmax_i(t) = min(0.44 S, sqrt(S^2 - p^2)) <= 0.44 S and q(t) is a convex combination of clipped targets;
    q_box="dynamic": qbar = qmax_i of the sampled state.
    Random numbers: SeedSequence(COMMLOSS_ROOT, spawn_key=(9, 1, 1000 pv_scale, seed, holdout, configuration)).
    return_states=True also returns the states (config index, load multipliers, PV MW, q MVAr) for independent checks."""
    if feeder not in FEEDERS:
        raise NotImplementedError(f"only {FEEDERS} are wired (aggregate shapes)")
    if q_mode not in ("corners", "interior") or q_box not in ("static", "dynamic"):
        raise ValueError("q_mode in {'corners','interior'}, q_box in {'static','dynamic'}")
    F, fam = _plants(feeder)
    L0p, L0q = F.net.load.p_mw.values.astype(float), F.net.load.q_mvar.values.astype(float)
    nl, m = len(L0p), len(F.der_buses)
    p_rated = F.decl["pv"]["p_mw"] * pv_scale
    S = F.S * pv_scale
    k_s = F.decl["q_limit"]["k_s"]
    nq = 3 + n_random_q
    lo, hi = load_range
    Xs, st = [], {"config": [], "load_mult": [], "p_pv": [], "q": []}
    for ci, (_, P) in enumerate(fam):
        rng = np.random.default_rng(np.random.SeedSequence(
            COMMLOSS_ROOT, spawn_key=(SEED_STREAM, 1, int(round(1000 * pv_scale)), int(seed), int(holdout), ci)))
        a = rng.uniform(lo, hi, n_states)
        fl = np.clip(1.0 + load_sd * rng.standard_normal((n_states, nl)), 0.5, 1.5)
        b = rng.uniform(0.0, 1.0, n_states)
        fp = 1.0 + pv_sd * rng.standard_normal((n_states, m))
        mult = a[:, None] * fl
        pv = np.clip(b[:, None] * fp, 0.0, pv_over)
        if extremes and not holdout:                           # corner states first: load end x PV on/off pattern
            pe = np.tile(patterns(m) * pv_over, (2, 1))
            me = np.repeat(np.array([lo, hi]), 2 ** m)[:, None] * np.ones((1, nl))
            mult, pv = np.concatenate([me, mult]), np.concatenate([pe, pv])
        ns = len(mult)
        p = p_rated * pv                                       # MW per inverter, (ns, m)
        qdyn = np.minimum(k_s * S, np.sqrt(np.maximum(S ** 2 - p ** 2, 0.0)))
        qbar = np.broadcast_to(k_s * S, p.shape) if q_box == "static" else qdyn
        if q_mode == "corners":
            sg = np.concatenate([np.zeros((ns, 1, m)), np.ones((ns, 1, m)), -np.ones((ns, 1, m)),
                                 rng.choice([-1.0, 1.0], size=(ns, n_random_q, m))], axis=1)
        else:
            sg = rng.uniform(-1.0, 1.0, (ns, nq, m))
        q = sg * qbar[:, None, :]                              # (ns, nq, m)
        n = ns * nq
        mult_r = np.repeat(mult, nq, 0); p_r = np.repeat(p, nq, 0); q_r = q.reshape(n, m)
        Sinj = np.zeros((len(P.nr), n), complex)
        np.add.at(Sinj, P.lbus, -((L0p + 1j * L0q)[:, None] * mult_r.T) * P.inload[:, None] / P.base)
        np.add.at(Sinj, P.gbus, p_r.T * P.insg[:, None] / P.base)
        np.add.at(Sinj, P.dbus, 1j * q_r.T / P.base)
        V = P.solve_batch(Sinj)
        Xs.append(np.stack([P.sens_q(V[:, k]) for k in range(n)]))
        st["config"].append(np.full(n, ci)); st["load_mult"].append(mult_r); st["p_pv"].append(p_r); st["q"].append(q_r)
    X = np.concatenate(Xs)
    if not return_states:
        return X
    states = {k: np.concatenate(v) for k, v in st.items()}
    states.update(labels=[lab for lab, _ in fam], S=S, qbar_static=k_s * S, pv_scale=float(pv_scale), feeder=feeder)
    return X, states


# --------------------------------------------------------------------------------------------- covering margin
def covering_margin(X_main, X_holdout, *, W=None, T=None, k: int = 16, mode: str = "nearest",
                    return_all: bool = False):
    """delta = max over the hold-out samples of the spectral-norm distance to the nearest main sample
    (mode="nearest"), measured in the certificate norm: ||T (X_h - X_s) T^-1||_2.

    The nearest sample is searched among the k main samples closest in the Frobenius norm, so the value is exact when
    k >= len(X_main) and otherwise an upper bound on the true minimum (safe side). mode="hull": distance to the best
    convex combination of those k samples found by non-negative least squares (an upper bound on the distance to the
    convex hull of the main set, never larger than the nearest-sample distance)."""
    A = np.asarray(X_main, float); H = np.asarray(X_holdout, float)
    if H.ndim == 2:
        H = H[None]
    m = A.shape[1]
    Tm, Ti = _as_T(m, W, T)
    A = Tm @ A @ Ti; H = Tm @ H @ Ti
    a = A.reshape(len(A), -1); h = H.reshape(len(H), -1)
    k = min(k, len(A))
    aa = (a ** 2).sum(1)
    out = np.empty(len(H))
    for s in range(0, len(H), 512):
        hb = h[s:s + 512]
        d2 = aa[None, :] - 2.0 * hb @ a.T
        idx = np.argpartition(d2, k - 1, axis=1)[:, :k] if k < len(A) else np.broadcast_to(np.arange(k), (len(hb), k))
        diff = H[s:s + 512, None, :, :] - A[idx]
        d = _top_sv(diff).min(1)
        if mode == "hull":
            from scipy.optimize import nnls
            big = 1e3 * max(1.0, float(np.abs(a).max()))
            for j in range(len(hb)):
                Y = a[idx[j]]                                  # (k, m*m)
                lam, _ = nnls(np.vstack([Y.T, big * np.ones((1, k))]), np.r_[hb[j], big], maxiter=50 * k)
                if lam.sum() > 0:
                    lam = lam / lam.sum()
                    d[j] = min(d[j], float(_top_sv((hb[j] - lam @ Y).reshape(m, m))))
        elif mode != "nearest":
            raise ValueError("mode in {'nearest','hull'}")
        out[s:s + 512] = d
    return (float(out.max()), out) if return_all else float(out.max())


def rate_with_margin(rate_value: float, K, gamma: float, delta: float, *, T=None) -> float:
    """rate + gamma * kappa * delta: bound on the norm of M for any X within delta (certificate norm) of a sample or
    of a convex combination of samples. kappa = max(K) for T = I or diagonal; max_D ||T D K T^-1||_2 for a full T."""
    K = np.atleast_1d(np.asarray(K, float))
    return float(rate_value + gamma * _kappa(K, None, T) * delta)


# --------------------------------------------------------------------------------------------- reference conditions
def slope_1547(S, k_s: float = K_S, curve: tuple = CURVE_1547) -> np.ndarray:
    """Slope of the default curve 0.92/0.98/1.02/1.08 saturating at qmax = k_s S: k_s S / 0.06 MVAr per p.u.
    (the static limit; a smaller dynamic qmax gives a flatter curve, so this is the bound)."""
    return k_s * np.asarray(S, float) / (curve[1] - curve[0])


def classical(K, X_set, eps: float = 0.0) -> dict:
    """Non-incremental conditions (rule q(t+1) = clip(f(v(t))), i.e. gamma = 1), for reference:
    kx_2norm = max_s ||K X_s||_2, sufficient if < 1 (this is rate(K, X_set, gamma=1));
    row_sum = max_s max_i (X_s K 1)_i, the polytopic form X K 1 <= (1 - eps) 1."""
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    K = np.broadcast_to(np.asarray(K, float), (X.shape[1],))
    n2 = float(_top_sv(K[None, :, None] * X).max())
    rs = float((np.abs(X) @ K).max())
    return {"kx_2norm": n2, "kx_2norm_pass": bool(n2 < 1.0), "row_sum": rs, "row_sum_pass": bool(rs <= 1.0 - eps),
            "eps": float(eps)}


def anchor_memory_gain(K1, X_set, rate_value: float, gamma: float = GAMMA, *, W=None) -> dict:
    """Condition for a stored LOCAL voltage v0_i = v_i(t_c) in a rule with the term -k1_i (v_i - v0_i)
    (docs/COMMLOSS_STABILITY.md, remark on v0). v0 then depends on q(t_c) and is not exogenous. In the norm
    ||W x||_2 the stored term feeds back at most kappa_F = max_s ||W K1 X_s W^-1||_F times the largest past ||dq||, so

        ||dq(t+1)|| <= rate ||dq(t)|| + gamma kappa_F max_{s <= t} ||dq(s)||,

    and rate + gamma kappa_F <= 1 keeps the difference of two trajectories from growing (strictly below 1 and a
    finite memory: exponential decay). Returns kappa_F, total = rate + gamma kappa_F, ok = total < 1."""
    X = np.asarray(X_set, float)
    if X.ndim == 2:
        X = X[None]
    m = X.shape[1]
    w = np.ones(m) if W is None else np.asarray(W, float)
    K1 = np.broadcast_to(np.asarray(K1, float), (m,))
    A = (w * K1)[None, :, None] * X / w[None, None, :]
    kf = float(np.sqrt((A ** 2).sum(2).max(0).sum()))        # each row may use a different sample (and time)
    tot = float(rate_value + gamma * kf)
    return {"kappa_F": kf, "total": tot, "ok": bool(tot < 1.0)}


# --------------------------------------------------------------------------------------------- report
def _norm_block(name, X, Xh, gamma, target, k1547, workers):
    """Caps, rates and margins in one norm family ('euclid' | 'diag' | 'matrix')."""
    out = {}
    T = matrix_weight(X) if name == "matrix" else None
    for shp in ("uniform", "inverse_diag"):
        Kc, info = cap(X, gamma, target, shp, norm=name, return_info=True, workers=workers)
        W, Tm = info["W"], info["T"]
        delta = covering_margin(X, Xh, W=W, T=Tm)
        delta_hull = covering_margin(X, Xh, W=W, T=Tm, mode="hull")
        Km = max_uniform_scale(info["shape"], X, gamma, target, W=W, T=Tm, delta=delta, workers=workers) * info["shape"]
        out[shp] = {"K_cap": Kc, "K_cap_over_1547": Kc / k1547, "rate_at_cap": info["rate"],
                    "W": W, "delta": delta, "delta_hull": delta_hull,
                    "rate_at_cap_with_margin": rate_with_margin(info["rate"], Kc, gamma, delta, T=Tm),
                    "K_cap_margin": Km, "K_cap_margin_over_1547": Km / k1547,
                    "rate_holdout_at_cap": rate(Kc, Xh, gamma, W=W, T=Tm, workers=workers)["rate"]}
    # default 1547 curve in this norm (for 'diag' the weight is searched for that K)
    if name == "diag":
        sw = search_weight(k1547, X, gamma, workers=workers)
        W, r = sw["W"], sw["rate"]
    else:
        W, r = None, rate(k1547, X, gamma, T=T, workers=workers)["rate"]
    delta = covering_margin(X, Xh, W=W, T=T)
    rm = rate_with_margin(r, k1547, gamma, delta, T=T)
    out["default1547"] = {"rate": r, "delta": delta, "rate_with_margin": rm, "passes": bool(rm < 1.0),
                          "passes_target": bool(rm <= target), "W": W}
    if T is not None:
        out["T"] = T
    return out


def report(pv_scales=(1.0, 1.5), feeder: str = "case33bw", n_states: int = 150, n_holdout_states: int = 60,
           gamma: float = GAMMA, target_rate: float = 0.98, seed: int = 0, norms=("euclid", "diag"),
           extremes: bool = True, workers=None) -> dict:
    """Everything for the paper table, per PV scale: slope caps (uniform and inverse-diagonal shape) in each norm
    ("euclid", "diag", optionally "matrix"), certified rates without and with the covering margin, the default 1547
    curve, and the classical conditions. Main set: sample_sensitivities(n_states, extremes); hold-out: an independent
    stream of n_holdout_states random states with q uniform inside the box.

    Per norm and shape: K_cap (rate <= target on the samples), rate_at_cap, delta (hold-out covering margin in that
    norm, nearest sample) and delta_hull, rate_at_cap_with_margin, K_cap_margin (rate + margin <= target: the cap to
    use if the margin is to be honoured), rate_holdout_at_cap (the rate evaluated directly on the hold-out)."""
    out = {"gamma": float(gamma), "target_rate": float(target_rate), "feeder": feeder, "seed": int(seed),
           "n_states": int(n_states), "n_holdout_states": int(n_holdout_states), "extremes": bool(extremes), "pv": {}}
    for pv in pv_scales:
        t0 = time.time()
        X, st = sample_sensitivities(feeder, pv, n_states, seed, extremes=extremes, return_states=True)
        Xh = sample_sensitivities(feeder, pv, n_holdout_states, seed, q_mode="interior", holdout=True)
        S = st["S"]
        k1547 = slope_1547(S)
        r = {"pv_scale": float(pv), "n_main": int(len(X)), "n_holdout": int(len(Xh)), "S_mva": S,
             "slope_1547": k1547, "X_diag_mean": np.einsum("nii->i", X) / len(X),
             "X_2norm_max": float(_top_sv(X).max()),
             "X_asymmetry_max": float((_top_sv(X - np.swapaxes(X, 1, 2)) / _top_sv(X)).max()),
             "necessary_uniform_K": necessary_scale(np.ones(len(S)), X, gamma, target_rate),
             "necessary_uniform_K_rate1": necessary_scale(np.ones(len(S)), X, gamma, 1.0)}
        r["necessary_uniform_over_1547"] = r["necessary_uniform_K"] / float(k1547.max())
        for nm in norms:
            r[nm] = _norm_block(nm, X, Xh, gamma, target_rate, k1547, workers)
        cl = classical(k1547, X)
        cl["cap_uniform_kx_2norm"] = 1.0 / classical(np.ones(len(S)), X)["kx_2norm"]
        cl["cap_uniform_row_sum"] = 1.0 / classical(np.ones(len(S)), X)["row_sum"]
        cl["cap_uniform_kx_2norm_over_1547"] = cl["cap_uniform_kx_2norm"] / float(k1547.max())
        cl["cap_uniform_row_sum_over_1547"] = cl["cap_uniform_row_sum"] / float(k1547.max())
        r["classical_at_1547"] = cl
        r["seconds"] = round(time.time() - t0, 1)
        out["pv"][f"{pv:g}"] = r
    return out


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def format_table(rep: dict) -> str:
    g, tg = rep["gamma"], rep["target_rate"]
    lines = [f"Contraction certificate, {rep['feeder']}, gamma = {g}, target rate = {tg} "
             f"(K in MVAr per p.u.; x1547 = multiple of the default-curve slope)"]
    for key, r in rep["pv"].items():
        k0 = float(np.max(r["slope_1547"]))
        lines.append(f"\nPV scale {key}: {r['n_main']} sensitivities + {r['n_holdout']} hold-out; 1547 slope {k0:.3f}; "
                     f"no norm can certify a uniform K above {r['necessary_uniform_K']:.2f} "
                     f"({r['necessary_uniform_over_1547']:.2f} x1547)")
        lines.append(f"  {'norm':7s} {'shape':13s} {'K_cap min..max':>17s} {'x1547':>11s} {'rate':>7s} {'delta':>9s} "
                     f"{'rate+margin':>11s} {'K_cap(margin)':>17s} {'x1547':>11s}")
        for nm in ("euclid", "diag", "matrix"):
            if nm not in r:
                continue
            for shp in ("uniform", "inverse_diag"):
                b = r[nm][shp]
                K, Km = np.asarray(b["K_cap"]), np.asarray(b["K_cap_margin"])
                lines.append(f"  {nm:7s} {shp:13s} {K.min():8.2f}..{K.max():7.2f} {K.min() / k0:5.2f}..{K.max() / k0:4.2f} "
                             f"{b['rate_at_cap']:7.4f} {b['delta']:9.2e} {b['rate_at_cap_with_margin']:11.4f} "
                             f"{Km.min():8.2f}..{Km.max():7.2f} {Km.min() / k0:5.2f}..{Km.max() / k0:4.2f}")
        for nm in ("euclid", "diag", "matrix"):
            if nm in r:
                d = r[nm]["default1547"]
                lines.append(f"  default 1547 curve, {nm:6s}: rate {d['rate']:.4f}, with margin {d['rate_with_margin']:.4f} "
                             f"-> {'PASS' if d['passes'] else 'FAIL'} (<1), "
                             f"{'PASS' if d['passes_target'] else 'FAIL'} (<= target)")
        c = r["classical_at_1547"]
        lines.append(f"  classical (gamma = 1) at the 1547 slope: ||K X||_2 = {c['kx_2norm']:.3f} "
                     f"({'pass' if c['kx_2norm_pass'] else 'fail'}), row sum X K 1 = {c['row_sum']:.3f} "
                     f"({'pass' if c['row_sum_pass'] else 'fail'}); uniform caps {c['cap_uniform_kx_2norm']:.2f} "
                     f"({c['cap_uniform_kx_2norm_over_1547']:.2f} x1547) and {c['cap_uniform_row_sum']:.2f} "
                     f"({c['cap_uniform_row_sum_over_1547']:.2f} x1547)")
    return "\n".join(lines)


def certificate_name(feeder: str) -> str:
    return "commloss_certificate.json" if feeder == "case33bw" else f"commloss_certificate_{feeder}.json"


def main(argv=None) -> dict:
    import argparse
    ap = argparse.ArgumentParser(description="Contraction certificate of the local Volt/VAR loop (design section 9)")
    ap.add_argument("--n-states", type=int, default=150)
    ap.add_argument("--n-holdout-states", type=int, default=60)
    ap.add_argument("--target", type=float, default=0.98)
    ap.add_argument("--gamma", type=float, default=GAMMA)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--pv", type=float, nargs="+", default=[1.0, 1.5])
    ap.add_argument("--norms", nargs="+", default=["euclid", "diag"], choices=["euclid", "diag", "matrix"])
    ap.add_argument("--feeder", default="case33bw", choices=FEEDERS)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    rep = report(tuple(a.pv), feeder=a.feeder, n_states=a.n_states, n_holdout_states=a.n_holdout_states, gamma=a.gamma,
                 target_rate=a.target, seed=a.seed, norms=tuple(a.norms))
    print(format_table(rep))
    out = pathlib.Path(a.out or "results/" + certificate_name(a.feeder))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(_jsonable(rep), indent=1))
    print(f"\nwritten: {out}")
    return rep


if __name__ == "__main__":
    main()
