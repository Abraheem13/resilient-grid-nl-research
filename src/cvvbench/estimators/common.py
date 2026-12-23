"""Shared building blocks of the estimator arms (A6 method specification §3), owner A6.

Everything here is a plain function or a small class whose persistent state is exposed through `state()` /
`load()` so that the arms can put it into their `state_dict()` (contract rule 3 of `base.py`).

Units: X, R in p.u./MVAr and p.u./MW as delivered by the runner; theta = [X, R] has shape (m, n), n = 2m.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Mapping

import numpy as np

# --------------------------------------------------------------------------------------------- packing helpers


def tri_idx(n: int):
    return np.triu_indices(n)


def pack_sym(P: np.ndarray) -> np.ndarray:
    """Upper triangle of a symmetric matrix (the stored form; counted as n(n+1)/2 floats)."""
    return P[tri_idx(P.shape[0])].copy()


def unpack_sym(v: np.ndarray, n: int) -> np.ndarray:
    P = np.zeros((n, n))
    iu = tri_idx(n)
    P[iu] = v
    P = P + P.T - np.diag(np.diag(P))
    return P


def ew(old: float, new: float, tau: float) -> float:
    """Exponentially weighted mean with time constant tau (ticks): x <- x + (new - x)/tau."""
    return old + (new - old) / tau


# --------------------------------------------------------------------------------------------- §3.2 / §3.3


def prox_step(theta_bar: np.ndarray, kappa: np.ndarray, nu: np.ndarray, eta: float) -> np.ndarray:
    """§3.2: argmin_theta 1/2||theta kappa - nu||^2 + 1/(2 eta)||theta - theta_bar||_F^2 (closed form)."""
    etap = eta / (1.0 + eta * float(kappa @ kappa))
    return theta_bar - etap * np.outer(theta_bar @ kappa - nu, kappa)


def joint_implicit(theta_bar_sum: np.ndarray, S: np.ndarray, C: np.ndarray, g: float) -> np.ndarray:
    """§3.3: Gamma = (theta_bar_sum S - C)(I + g S)^-1. Block l then moves by -eta_l omega_l Gamma."""
    n = S.shape[0]
    rhs = theta_bar_sum @ S - C
    return np.linalg.solve((np.eye(n) + g * S).T, rhs.T).T


# --------------------------------------------------------------------------------------------- §3.1 F_IV


class FIV:
    """Shared IV front-end (2SLS key), §3.1.

    S_zz <- lam S_zz + z z^T ; S_phiz <- lam S_phiz + phi z^T ; Gamma = S_phiz S_zz^+ refreshed every `refresh`
    ticks (relative pinv tolerance 1e-10); kappa_t = Gamma_{t-1} z_t (causal), nu_t = y_t.
    State 366 floats here (Gamma 144, S_zz packed 78, S_phiz 144); the 24 differencing buffers of the declared
    390 are held by the runner, which delivers y, phi, z in `Obs` (reading R-1 in the wave-1 report).
    """

    def __init__(self, n: int, gamma0: np.ndarray | None = None, lam: float = 1.0 - 1.0 / 1440.0,
                 refresh: int = 15, rtol: float = 1e-10):
        self.n, self.lam, self.refresh, self.rtol = n, lam, refresh, rtol
        self.Gamma = np.eye(n) if gamma0 is None else np.array(gamma0, float)
        self.Szz = np.zeros((n, n))
        self.Sphiz = np.zeros((n, n))

    def step(self, t: int, phi: np.ndarray, z: np.ndarray, y: np.ndarray):
        kappa = self.Gamma @ z                      # Gamma of tick t-1
        self.Szz = self.lam * self.Szz + np.outer(z, z)
        self.Sphiz = self.lam * self.Sphiz + np.outer(phi, z)
        if t % self.refresh == 0:
            self.Gamma = self.Sphiz @ np.linalg.pinv(self.Szz, rcond=self.rtol, hermitian=True)
        return kappa, np.array(y, float)

    def state(self) -> dict:
        return {"fiv_Gamma": self.Gamma.copy(), "fiv_Szz": pack_sym(self.Szz), "fiv_Sphiz": self.Sphiz.copy()}

    def load(self, s: Mapping) -> None:
        self.Gamma = np.array(s["fiv_Gamma"], float)
        self.Szz = unpack_sym(np.asarray(s["fiv_Szz"], float), self.n)
        self.Sphiz = np.array(s["fiv_Sphiz"], float)

    learned_keys = ("fiv_Gamma",)                    # FE_U = n^2 writes per refresh (MB-1)


# --------------------------------------------------------------------------------------------- library


@dataclass(frozen=True)
class Library(Mapping):
    """Declared offline AC library (A6 §3.5; A1 §A7 item 3, C2: N_b = 110 case33bw, 97 MV-rural x2).

    thetas  (N_b, m, n) AC [X_j, R_j] (p.u./MVAr, p.u./MW) - bank scoring needs R_j, not only X_j
    cfg     (N_b,) configuration id of each entry; base_cfg = id of the base topology
    feat    (N_b, 2) observable operating-point features of the entry (mean PV / S, mean DER |V| - 1), used by B7/B8
    mult    (N_b, 2) true (load, PV) multipliers of the entry, used by U1 only
    """
    thetas: np.ndarray
    cfg: np.ndarray
    feat: np.ndarray
    mult: np.ndarray
    base_cfg: int = 0

    def __getitem__(self, k):
        return self.thetas[k]

    def __iter__(self) -> Iterator[int]:
        return iter(range(len(self.thetas)))

    def __len__(self) -> int:
        return len(self.thetas)

    def __hash__(self):
        return id(self)

    @property
    def X(self) -> np.ndarray:
        m = self.thetas.shape[1]
        return self.thetas[:, :, :m]

    def n_floats(self) -> int:
        return int(self.thetas.size)


def require_library(ctx) -> Library:
    if not isinstance(ctx.bank, Library):
        raise TypeError("this arm needs ctx.bank = estimators.common.Library (entries theta_j = [X_j, R_j], m x 2m)")
    return ctx.bank


# --------------------------------------------------------------------------------------------- §3.4 key pipeline


@dataclass
class KeyStatic:
    """Offline-fixed parts of the key pipeline: P_h (mn x r) principal directions of vec(theta_j - Theta0) over
    the library, and the standardiser (mean, sd) of the 8 raw features over OE chunk features."""
    Ph: np.ndarray
    mu: np.ndarray
    sd: np.ndarray


def key_static_from_library(lib: Library, Theta0: np.ndarray, r: int = 4) -> np.ndarray:
    D = (lib.thetas - Theta0[None]).reshape(len(lib), -1)
    _, _, Vt = np.linalg.svd(D - 0.0, full_matrices=False)     # uncentred: directions of theta_j - Theta0 (§3.4)
    return Vt[:r].T.copy()


class KeyPipeline:
    """§3.4: h_c (d_h = 8) at each chunk boundary from data of the previous chunk:
    [mean p/S, mean v - 1, sin, cos of time of day, 4 fingerprint PCs], standardised offline.
    Fingerprint theta_fp = C_fp (S_fp + lam_fp I)^-1, exponentially weighted with time constant T_h ticks,
    lam_fp = 1e-6 tr(S_fp)/n. p is normalised by the inverter rating S_i (reading R-6)."""

    def __init__(self, m: int, Theta0: np.ndarray, S_rating: np.ndarray, static: KeyStatic, T_h: float):
        self.m, self.n = m, 2 * m
        self.Theta0, self.Srat, self.st, self.T_h = Theta0, np.asarray(S_rating, float), static, float(T_h)
        self.Sfp = np.zeros((self.n, self.n))
        self.Cfp = np.zeros((m, self.n))
        self.acc = np.zeros(3)                # sum mean(p/S), sum mean(v - 1), count
        self.h = np.zeros(8)

    def tick(self, kappa, nu, p, v):
        lam = 1.0 - 1.0 / self.T_h
        if kappa is not None:
            self.Sfp = lam * self.Sfp + np.outer(kappa, kappa)
            self.Cfp = lam * self.Cfp + np.outer(nu, kappa)
        self.acc += (float(np.mean(np.asarray(p) / self.Srat)), float(np.mean(np.asarray(v) - 1.0)), 1.0)

    def raw(self, minute_of_day: int) -> np.ndarray:
        c = max(self.acc[2], 1.0)
        lam_fp = 1e-6 * np.trace(self.Sfp) / self.n
        if np.trace(self.Sfp) > 0:
            th = np.linalg.solve((self.Sfp + lam_fp * np.eye(self.n)).T, self.Cfp.T).T
        else:
            th = self.Theta0.copy()
        f = self.st.Ph.T @ (th - self.Theta0).ravel()
        ang = 2 * np.pi * minute_of_day / 1440.0
        return np.r_[self.acc[0] / c, self.acc[1] / c, np.sin(ang), np.cos(ang), f]

    def boundary(self, minute_of_day: int) -> np.ndarray:
        self.h = (self.raw(minute_of_day) - self.st.mu) / self.st.sd
        self.acc[:] = 0.0
        return self.h.copy()

    def state(self) -> dict:
        return {"key_Sfp": pack_sym(self.Sfp), "key_Cfp": self.Cfp.copy(), "key_acc": self.acc.copy(),
                "key_h": self.h.copy(), "key_Ph": self.st.Ph.copy(), "key_mu": self.st.mu.copy(),
                "key_sd": self.st.sd.copy()}

    def load(self, s: Mapping) -> None:
        self.Sfp = unpack_sym(np.asarray(s["key_Sfp"], float), self.n)
        self.Cfp = np.array(s["key_Cfp"], float)
        self.acc = np.array(s["key_acc"], float)
        self.h = np.array(s["key_h"], float)
        self.st = KeyStatic(np.array(s["key_Ph"], float), np.array(s["key_mu"], float), np.array(s["key_sd"], float))


# --------------------------------------------------------------------------------------------- §3.5 OE


@dataclass(frozen=True)
class Recorded:
    """One recorded nominal-loop day (inputs to OE, §3.5). In Phase 4 the runner builds R = 36 of them on the
    dedicated REC stream (D-022 item 3, A6_tuning_schedules.md §1.6); unit tests use synthetic arrays only
    (D-019 item 7). S_phiz, S_zz: that day's IV sums sum(phi z^T), sum(z z^T), used for the pooled Gamma_0."""
    kappa: np.ndarray      # (T, n) F_IV key sequence
    resid: np.ndarray      # (T, m) residuals nu - Theta0 kappa on base-topology data
    p: np.ndarray          # (T, m) PV injection
    v: np.ndarray          # (T, m) DER voltages
    minute: np.ndarray     # (T,) minute of day
    S_phiz: np.ndarray | None = None   # (n, n)
    S_zz: np.ndarray | None = None     # (n, n)


def as_days(rec) -> tuple:
    """A recording as a tuple of `Recorded` days (a single `Recorded` is one day)."""
    days = (rec,) if isinstance(rec, Recorded) else tuple(rec)
    if not days or not all(isinstance(d, Recorded) for d in days):
        raise TypeError("recording must be a Recorded or a non-empty sequence of Recorded")
    return days


def pooled_gamma0(rec, rtol: float = 1e-10) -> np.ndarray:
    """Gamma_0 = S_phiz S_zz^+ with the sums POOLED over all recorded days (D-022 item 3), not an average of
    per-day estimates. Same pseudo-inverse rule as F_IV."""
    days = as_days(rec)
    if any(d.S_phiz is None or d.S_zz is None for d in days):
        raise ValueError("every recorded day needs S_phiz and S_zz for the pooled Gamma_0")
    Sp = sum(np.asarray(d.S_phiz, float) for d in days)
    Sz = sum(np.asarray(d.S_zz, float) for d in days)
    return Sp @ np.linalg.pinv(Sz, rcond=rtol, hermitian=True)


def oe_days(lib: Library, rec, E_off: int, rng: np.random.Generator, block: int = 60,
            dwell: tuple = (120, 360)):
    """§3.5 offline episode generator: E_off surrogate days; OE day e uses recorded day e mod R (D-022 item 3);
    segments of dwell U(2 h, 6 h), each with one library entry j drawn uniformly; nu = theta_j kappa + e, e a
    `block`-tick block bootstrap of that recorded day's residuals. `rec` is a list of `Recorded` (or one).
    Yields (kappa, nu, p, v, minute, entry) arrays of one day. No AC solve is used (O = N_b)."""
    days = as_days(rec)
    for e_day in range(E_off):
        r = days[e_day % len(days)]
        T = len(r.kappa)
        ent = np.empty(T, int)
        t = 0
        while t < T:
            d = int(rng.integers(dwell[0], dwell[1] + 1))
            ent[t:t + d] = rng.integers(len(lib))
            t += d
        e = np.empty_like(r.resid)
        for s in range(0, T, block):
            b = int(rng.integers(0, max(T - block, 0) + 1))
            L = min(block, T - s)
            e[s:s + L] = r.resid[b:b + L]
        nu = np.einsum("tij,tj->ti", lib.thetas[ent], r.kappa) + e
        yield r.kappa, nu, r.p, r.v, r.minute, ent


def oe_passes(lib: Library, rec, E_off: int, seed: int, N_pass: int):
    """N_pass passes over the SAME E_off surrogate days (each pass regenerates them from `seed`)."""
    for _ in range(N_pass):
        yield from oe_days(lib, rec, E_off, np.random.default_rng(seed))


def kmeans(X: np.ndarray, K: int, rng: np.random.Generator, iters: int = 50) -> np.ndarray:
    """Plain Lloyd k-means (k-means++ seeding) for keys (N1/N3) and inducing inputs (B9)."""
    X = np.asarray(X, float)
    C = [X[int(rng.integers(len(X)))]]
    for _ in range(1, K):
        d2 = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(-1), 1)
        pr = d2 / d2.sum() if d2.sum() > 0 else np.full(len(X), 1.0 / len(X))
        C.append(X[int(rng.choice(len(X), p=pr))])
    C = np.array(C)
    for _ in range(iters):
        lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), 1)
        Cn = np.array([X[lab == k].mean(0) if np.any(lab == k) else C[k] for k in range(K)])
        if np.allclose(Cn, C):
            break
        C = Cn
    return C


def rng_state(rng: np.random.Generator) -> dict:
    s = rng.bit_generator.state
    return {"_rng_state": int(s["state"]["state"]), "_rng_inc": int(s["state"]["inc"]),
            "_rng_has": int(s["has_uint32"]), "_rng_u32": int(s["uinteger"])}


def rng_load(rng: np.random.Generator, s: Mapping) -> None:
    st = rng.bit_generator.state
    st["state"] = {"state": int(s["_rng_state"]), "inc": int(s["_rng_inc"])}
    st["has_uint32"], st["uinteger"] = int(s["_rng_has"]), int(s["_rng_u32"])
    rng.bit_generator.state = st
