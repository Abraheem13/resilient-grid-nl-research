"""B9 sparse GP keyed on the shared features (M1 twin), A6 specification §4.9, owner A6.

Weights per output row i: w_i = vec_k(M_k[i, :]) in R^{K n}; prediction (theta(h) - Theta0) kappa with
theta(h) = Theta0 + sum_k psi_k(h) M_k, psi(h) = K_uu^-1 k_u(h). Prior: the M_k[i, j] over k are the inducing
values of a GP with kernel k, so cov = K_uu (x) I_n and the prior precision is Lambda0 = K_uu^-1 (x) I_n (R-18: the
specification writes K_uu (x) I_n, which is the precision for regressor k_u, not for psi = K_uu^-1 k_u).
Chunk update in information form with forgetting lambda_GP; posterior precision shared by all rows (§4.9, S5).
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import cho_factor, cho_solve

from .arm import A6Arm
from .base import Budget
from .common import KeyPipeline, KeyStatic, kmeans, oe_passes, pack_sym, require_library, unpack_sym
from .keyed import oe_chunk_features


class B9(A6Arm):
    arm_id = "B9"
    uses_library = True
    needs_offline = True
    learned_keys = ("Lam", "mu")        # eta is the information accumulator (MB-1)

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        require_library(ctx)
        self.K = int(self.hp.get("K_GP", 9))
        self.C = int(self.hp.get("C_GP", 20))
        self.ell = float(self.hp.get("ell_h", 1.0))
        nth = np.linalg.norm(self.Theta0, 2) ** 2
        self.sf2 = float(self.hp.get("sf2_rel", 1e-2)) * nth            # sigma_f^2 relative to ||Theta0||_2^2 (R-19)
        self.se2 = float(self.hp.get("se2", 1e-4))
        self.lgp = 1.0 - float(self.hp.get("one_minus_lambda_gp", 0.0))
        self.T_h = float(self.hp.get("T_h", 60))                          # not tuned for B9 (R-20)
        self.q = self.K * self.n
        self.Z = np.zeros((self.K, 8))
        self.kp = KeyPipeline(self.m, self.Theta0, ctx.S, KeyStatic(np.zeros((self.m * self.n, 4)), np.zeros(8), np.ones(8)), self.T_h)
        self._set_kernel()
        self.Lam = self.Lam0.copy()
        self.eta = np.zeros((self.m, self.q))
        self.mu = np.zeros((self.m, self.q))
        self.S = np.zeros((self.n, self.n))
        self.Cs = np.zeros((self.m, self.n))
        self.psi = np.zeros(self.K)

    # kernel / prior
    def kern(self, A, B):
        d2 = ((A[:, None, :] - B[None]) ** 2).sum(-1)
        return self.sf2 * np.exp(-d2 / (2 * self.ell ** 2))

    def _set_kernel(self):
        Kuu = self.kern(self.Z, self.Z) + 1e-8 * self.sf2 * np.eye(self.K)
        self.Kc = cho_factor(Kuu, lower=True)
        Kinv = cho_solve(self.Kc, np.eye(self.K))
        self.Lam0 = np.kron(Kinv, np.eye(self.n))

    def psi_of(self, h):
        return cho_solve(self.Kc, self.kern(self.Z, h[None])[:, 0])

    def theta(self):
        M = self.mu.reshape(self.m, self.K, self.n)
        return self.Theta0 + np.einsum("k,ikj->ij", self.psi, M)

    # chunk logic
    def _ingest(self, t, kappa, nu, p, v, minute):
        self.kp.tick(kappa, nu, p, v)
        self.S += np.outer(kappa, kappa)
        self.Cs += np.outer(nu, kappa)
        if (t + 1) % self.C == 0:
            self._chunk_end(minute)

    def _chunk_end(self, minute):
        pp = np.outer(self.psi, self.psi)
        self.Lam = self.lgp * self.Lam + (1 - self.lgp) * self.Lam0 + np.kron(pp, self.S) / self.se2
        R = self.Cs - self.Theta0 @ self.S                                  # sum (nu - Theta0 kappa) kappa^T
        self.eta = self.lgp * self.eta + np.einsum("k,ij->ikj", self.psi, R).reshape(self.m, self.q) / self.se2
        cf = cho_factor(self.Lam, lower=True)
        self.mu = cho_solve(cf, self.eta.T).T
        h = self.kp.boundary(int(minute))
        self.psi = self.psi_of(h)
        self.S[:] = 0.0
        self.Cs[:] = 0.0

    def _core(self, obs, priv, kappa, nu):
        self._ingest(obs.t, kappa, nu, obs.p, obs.v, obs.minute_of_day)
        self.out = self.theta()[:, :self.m].copy()

    def offline_init(self, rec=None, rng=None, E_off=200, N_pass=3, **kw):
        """Inducing inputs by k-means on standardised OE chunk features; Lambda, eta pre-loaded with OE chunk
        statistics at lambda_GP = 1 over ONE pass: the posterior precision is an exact accumulator (D-020 item 8,
        R-21 overruled). N_pass is not used here."""
        if rec is None:
            return
        seed = int(rng.integers(2 ** 62))
        raw, mu, sd, Ph = oe_chunk_features(self, rec, seed, E_off, self.C, self.T_h)
        self.kp = KeyPipeline(self.m, self.Theta0, self.ctx.S, KeyStatic(Ph, mu, sd), self.T_h)
        self.Z = kmeans((raw - mu) / sd, self.K, rng)
        self._set_kernel()
        self.Lam = self.Lam0.copy()
        self.eta[:] = 0.0
        lg, self.lgp = self.lgp, 1.0
        self.psi = self.psi_of(self.kp.h)
        for kap, nu, p, v, minute, _ in oe_passes(self.ctx.bank, rec, E_off, seed, 1):
            for t in range(len(kap)):
                self._ingest(t, kap[t], nu[t], p[t], v[t], minute[t])
        self.lgp = lg
        self.out = self.theta()[:, :self.m].copy()
        self._mark_offline(rec, E_off=E_off, N_pass=1)

    # state
    def _arm_state(self):
        Lk = np.tril(self.Kc[0])
        s = {"Lam": pack_sym(self.Lam), "eta": self.eta.copy(), "mu": self.mu.copy(), "Z": self.Z.copy(),
             "Lk": Lk[np.tril_indices(self.K)].copy(), "S": pack_sym(self.S), "Cs": self.Cs.copy(), "psi": self.psi.copy()}
        s.update(self.kp.state())
        return s

    def _arm_load(self, s):
        self.Lam = unpack_sym(np.asarray(s["Lam"], float), self.q)
        self.eta, self.mu, self.Z = np.array(s["eta"], float), np.array(s["mu"], float), np.array(s["Z"], float)
        self._set_kernel()
        self.S = unpack_sym(np.asarray(s["S"], float), self.n)
        self.Cs, self.psi = np.array(s["Cs"], float), np.array(s["psi"], float)
        self.kp.load(s)

    def static_floats(self):
        return 0          # the library is used offline only (O = N_b); online B9 keeps no bank entry

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"ell_h": (0.1, 10.0, "log"), "sf2_rel": (1e-4, 1e-1, "log"), "se2": (1e-6, 1e-2, "log"),
                "one_minus_lambda_gp": (0.0, 1e-2, "lin")}
