"""NL-derived design point N3 and ablation arms N0-N2 (A6 specification §5), owner A6.

theta_t = Theta0 + M_c + F_t, M_c = sum_{k in K_c} w_{c,k} U_k (cascade composition, §5.5).
Level 1 (every tick): proximal step on the residual, retention beta_1 toward 0 (§5.2).
Level 2 (every C2 ticks): joint implicit write over the k_w slots read in the chunk, fit objective (N0, N1, §5.3)
or exact meta objective with a scheduled reset of the fast level (N2, N3, §5.4).
Level 3 (offline): keys by k-means over OE chunk features, then the same algorithm over OE for N_pass passes.
Step sizes: eta1 = eta1_tilde/e_kappa, eta2 = eta2_tilde/(C2 e_kappa) (§3.6).
Readout of a key-free arm (N0, N2): K = 1, w = 1, no key pipeline.
"""
from __future__ import annotations

import numpy as np

from .arm import A6Arm
from .common import KeyPipeline, KeyStatic, kmeans, oe_passes, pack_sym, require_library, unpack_sym
from .keyed import oe_chunk_features


class NLArm(A6Arm):
    keyed = True
    metamode = True
    uses_library = True
    needs_offline = True

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        require_library(ctx)
        g = self.hp.get
        self.eta1t = float(g("eta1_tilde", 0.3))
        self.b1 = 1.0 - float(g("one_minus_beta1", 1e-2))
        self.C2 = int(g("C2", 15))
        self.eta2t = float(g("eta2_tilde", 1.0))
        self.b2 = 1.0 - float(g("one_minus_beta2", 1e-3))
        m, n = self.m, self.n
        if self.keyed:
            self.K = int(g("K", 90))
            self.kw = int(g("k_w", 48))
            self.bh = float(g("b_h", 1.0))
            self.T_h = float(g("T_h", 60))
            self.etac = float(g("eta_c", 0.0))
            self.keys = np.zeros((self.K, 8))
            self.wfull = np.zeros(self.K)
            self.Mc = np.zeros((m, n))
            self.kp = KeyPipeline(m, self.Theta0, ctx.S, KeyStatic(np.zeros((m * n, 4)), np.zeros(8), np.ones(8)), self.T_h)
        else:
            self.K, self.kw = 1, 1
        self.U = np.zeros((self.K, m, n))
        self.F = np.zeros((m, n))
        if self.metamode:
            self.A, self.H, self.E = np.eye(n), np.zeros((n, n)), np.zeros((m, n))
        else:
            self.S, self.C = np.zeros((n, n)), np.zeros((m, n))
        self.nchunk = 0
        if self.keyed:
            self._select(self.kp.h)

    learned_keys_base = ("U", "F")

    @property
    def learned_keys(self):
        return self.learned_keys_base + (("keys",) if self.keyed else ())

    # ---------------------------------------------------------------- readout
    def _select(self, h):
        d2 = ((self.keys - h[None]) ** 2).sum(1)
        idx = np.argsort(d2, kind="stable")[: self.kw]
        w = np.exp(-(d2[idx] - d2[idx].min()) / (2 * self.bh ** 2))
        self.wfull[:] = 0.0
        self.wfull[idx] = w / w.sum()
        self.Mc = np.tensordot(self.wfull, self.U, 1)

    def M(self):
        return self.Mc if self.keyed else self.U[0]

    def weights(self):
        return (np.flatnonzero(self.wfull), self.wfull[self.wfull > 0]) if self.keyed else (np.array([0]), np.ones(1))

    # ---------------------------------------------------------------- level 2
    def _write(self):
        idx, w = self.weights()
        eta2 = self.eta2t / (self.C2 * max(self.ebar, 1e-300))
        g = eta2 * float(w @ w)
        n = self.n
        if self.metamode:
            rhs = self.E - (1.0 - self.b2) * self.M() @ self.H
            Gm = np.linalg.solve((np.eye(n) + g * self.H).T, rhs.T).T
        else:
            thb = self.Theta0 + self.b2 * self.M()
            rhs = thb @ self.S - self.C
            Gm = np.linalg.solve((np.eye(n) + g * self.S).T, rhs.T).T
        for k, wk in zip(idx, w):
            self.U[k] = self.b2 * self.U[k] - eta2 * wk * Gm
            if self.keyed:
                self.keys[k] = self.keys[k] + self.etac * wk * (self.kp.h - self.keys[k])

    def _boundary(self, minute):
        if self.nchunk > 0:
            self._write()
        if self.keyed:
            h = self.kp.boundary(minute)
            self._select(h)
        if self.metamode:
            self.F[:] = 0.0
            self.A, self.H, self.E = np.eye(self.n), np.zeros((self.n, self.n)), np.zeros((self.m, self.n))
        else:
            self.S, self.C = np.zeros((self.n, self.n)), np.zeros((self.m, self.n))
        self.nchunk = 0

    # ---------------------------------------------------------------- tick
    def _ingest(self, t, kappa, nu, p, v, minute):
        if self.keyed:
            self.kp.tick(kappa, nu, p, v)
        if t % self.C2 == 0:
            self._boundary(int(minute))
        pi = self.Theta0 + self.M()
        e = (pi + self.F) @ kappa - nu
        if self.metamode:
            a = self.A @ kappa
            self.H += np.outer(a, a)
            self.E += np.outer(e, a)
        else:
            self.S += np.outer(kappa, kappa)
            self.C += np.outer(nu, kappa)
        eta1 = self.eta1t / max(self.ebar, 1e-300)
        etap = eta1 / (1.0 + eta1 * float(kappa @ kappa))
        Fb = self.b1 * self.F
        self.F = Fb - etap * np.outer((pi + Fb) @ kappa - nu, kappa)
        if self.metamode:
            Ab = (1 - self.b1) * np.eye(self.n) + self.b1 * self.A
            self.A = Ab - etap * np.outer(Ab @ kappa, kappa)
        self.nchunk += 1

    def _core(self, obs, priv, kappa, nu):
        self._ingest(obs.t, kappa, nu, obs.p, obs.v, obs.minute_of_day)
        self.out = (self.Theta0 + self.M() + self.F)[:, :self.m].copy()

    # ---------------------------------------------------------------- level 3
    def offline_init(self, rec=None, rng=None, E_off=200, N_pass=3, **kw):
        if rec is None:
            return
        seed = int(rng.integers(2 ** 62))
        if self.keyed:
            raw, mu, sd, Ph = oe_chunk_features(self, rec, seed, E_off, self.C2, self.T_h)
            self.kp = KeyPipeline(self.m, self.Theta0, self.ctx.S, KeyStatic(Ph, mu, sd), self.T_h)
            self.keys = kmeans((raw - mu) / sd, self.K, rng)
            self._select(self.kp.h)
        for kap, nu, p, v, minute, _ in oe_passes(self.ctx.bank, rec, E_off, seed, N_pass):
            for t in range(len(kap)):
                k2 = float(kap[t] @ kap[t])
                self.ebar = k2 if self.ebar == 0.0 else self.ebar + (k2 - self.ebar) / 60.0
                self._ingest(t, kap[t], nu[t], p[t], v[t], minute[t])
        # start of the online run (§5.6): F = 0, A = I, H = E = 0 (or S = C = 0); slots and keys kept
        self.F[:] = 0.0
        if self.metamode:
            self.A, self.H, self.E = np.eye(self.n), np.zeros((self.n, self.n)), np.zeros((self.m, self.n))
        else:
            self.S, self.C = np.zeros((self.n, self.n)), np.zeros((self.m, self.n))
        self.nchunk = 0
        if self.keyed:
            self._select(self.kp.h)
        self.out = (self.Theta0 + self.M())[:, :self.m].copy()
        self._mark_offline(rec, E_off=E_off, N_pass=N_pass)

    # ---------------------------------------------------------------- state
    def _arm_state(self):
        s = {"U": self.U.copy(), "F": self.F.copy(), "nchunk": int(self.nchunk)}
        if self.metamode:
            s.update(A=self.A.copy(), H=pack_sym(self.H), E=self.E.copy())
        else:
            s.update(S=pack_sym(self.S), C=self.C.copy())
        if self.keyed:
            s.update(keys=self.keys.copy(), wfull=self.wfull.copy(), Mc=self.Mc.copy())
            s.update(self.kp.state())
        return s

    def _arm_load(self, s):
        self.U, self.F, self.nchunk = np.array(s["U"], float), np.array(s["F"], float), int(s["nchunk"])
        if self.metamode:
            self.A, self.H, self.E = np.array(s["A"], float), unpack_sym(np.asarray(s["H"]), self.n), np.array(s["E"], float)
        else:
            self.S, self.C = unpack_sym(np.asarray(s["S"]), self.n), np.array(s["C"], float)
        if self.keyed:
            self.keys, self.wfull, self.Mc = np.array(s["keys"], float), np.array(s["wfull"], float), np.array(s["Mc"], float)
            self.kp.load(s)

    def static_floats(self):
        return 0

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        sp = {"eta1_tilde": (0.01, 3.0, "log"), "one_minus_beta1": (1e-4, 1e-1, "log"), "C2": ("choice", [10, 15, 20]),
              "eta2_tilde": (0.01, 10.0, "log"), "one_minus_beta2": (1e-5, 1e-2, "log")}
        if cls.keyed:
            sp.update(b_h=(0.1, 3.0, "log"), T_h=("choice", [30, 60, 120]), eta_c=("zero_or_log", 1e-3, 1e-1))
        return sp


class N0(NLArm):
    arm_id, keyed, metamode = "N0", False, False


class N1(NLArm):
    arm_id, keyed, metamode = "N1", True, False


class N2(NLArm):
    arm_id, keyed, metamode = "N2", False, True


class N3(NLArm):
    arm_id, keyed, metamode = "N3", True, True
