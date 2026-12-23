"""B10 meta-features + adaptive last layer (M2 twin), A6 specification §4.10, owner A6.

theta_t = Theta0 + sum_j a_j B_j(h), B_j(h) = B_j^0 + sum_l h_l B_j^l (stored as Bt[j, 0] = B_j^0, Bt[j, l] = B_j^l).
Online: vector-output RLS on Phi = [B_1(h)kappa, ...] with forgetting lambda_a and a CUSUM-triggered reset.
Offline meta-training: B^0 from the top-d_a directions of {theta_j - Theta0} (uncentred, R-22), B^l = 0; then the
episodic online loss of the RLS inner loop over OE is minimised by truncated back-propagation over 60-tick windows
(hand-derived adjoint, checked against finite differences), Adam, lr 1e-3, N_pass = 3. The CUSUM reset is off
during meta-training (R-23). The key is refreshed every C_key = 15 ticks (R-24).
"""
from __future__ import annotations

import numpy as np

from .arm import A6Arm
from .common import KeyPipeline, KeyStatic, as_days, oe_passes, pack_sym, require_library, unpack_sym
from .keyed import oe_chunk_features


def window_forward_backward(Bt, a0, P0, kap, nu0, hs, lam, want_grad=True):
    """Loss sum_t ||nu0_t - Phi_t a_t||^2 of the RLS inner loop over one window, and dLoss/dBt.
    nu0 = nu - Theta0 kappa; hs[t] = key in use at tick t (length 8). a0, P0 are detached (truncated BPTT).
    Forward per tick: Phi = [B_j(h) kappa]; r = nu0 - Phi a; M = P Phi^T; G = lam I + Phi M; K = M G^-1;
    a+ = a + K r; P+ = (P - K M^T)/lam."""
    d = Bt.shape[0]
    m = nu0.shape[1]
    a, P = a0.copy(), P0.copy()
    tape, loss = [], 0.0
    for t in range(len(kap)):
        hb = np.r_[1.0, hs[t]]
        Bh = np.tensordot(Bt, hb, axes=([1], [0]))            # (d, m, n)
        Phi = np.einsum("jin,n->ij", Bh, kap[t])               # (m, d)
        r = nu0[t] - Phi @ a
        M = P @ Phi.T
        G = lam * np.eye(m) + Phi @ M
        Gi = np.linalg.inv(G)
        K = M @ Gi
        tape.append((hb, Phi, r, M, Gi, K, a, P))
        loss += float(r @ r)
        a = a + K @ r
        P = (P - K @ M.T) / lam
    if not want_grad:
        return loss, None
    gB = np.zeros_like(Bt)
    abar, Pbar = np.zeros(d), np.zeros((d, d))
    for t in range(len(kap) - 1, -1, -1):
        hb, Phi, r, M, Gi, K, a_t, P_t = tape[t]
        rbar = 2 * r + K.T @ abar
        Kbar = np.outer(abar, r)
        Tbar = -Pbar / lam
        Pb = Pbar / lam
        Kbar += Tbar @ M
        Mbar = Tbar.T @ K
        Mbar += Kbar @ Gi.T
        Gbar = -Gi.T @ M.T @ Kbar @ Gi.T
        Phibar = Gbar @ M.T
        Mbar += Phi.T @ Gbar
        Pb += Mbar @ Phi
        Phibar += Mbar.T @ P_t
        Phibar += -np.outer(rbar, a_t)
        abar = abar - Phi.T @ rbar
        Pbar = Pb
        # Phi[:, j] = B_j(h) kappa  ->  dB_j^l += h_l Phibar[:, j] kappa^T
        gB += np.einsum("l,ji,n->jlin", hb, Phibar.T, kap[t])
    return loss, gB


class B10(A6Arm):
    arm_id = "B10"
    uses_library = True
    needs_offline = True
    learned_keys = ("a", "Pp")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        require_library(ctx)
        self.d = int(self.hp.get("d_a", 11))
        self.la = 1.0 - float(self.hp.get("one_minus_lambda_a", 1e-3))
        self.p0t = float(self.hp.get("p0_tilde", 100.0))
        hcs = self.hp.get("h_cs", np.inf)
        self.hcs = np.inf if hcs is None else float(hcs)
        self.kcs = float(self.hp.get("kappa_cs", 0.5))
        self.Ck = int(self.hp.get("C_key", 15))
        self.T_h = float(self.hp.get("T_h", 60))
        self.Bt = np.zeros((self.d, 9, self.m, self.n))
        self.kp = KeyPipeline(self.m, self.Theta0, ctx.S, KeyStatic(np.zeros((self.m * self.n, 4)), np.zeros(8), np.ones(8)), self.T_h)
        self.Bh = np.zeros((self.d, self.m, self.n))
        self.a = np.zeros(self.d)
        self.P = np.zeros((self.d, self.d))
        self.g, self.s2, self.started = 0.0, 2.0 * ctx.sigma_n ** 2, 0

    def _refresh_Bh(self):
        self.Bh = np.tensordot(self.Bt, np.r_[1.0, self.kp.h], axes=([1], [0]))

    def _P0(self):
        return self.p0t / max(self.ebar, 1e-300) * np.eye(self.d)

    def _core(self, obs, priv, kappa, nu):
        if not self.started:
            self.P, self.started = self._P0(), 1
        self.kp.tick(kappa, nu, obs.p, obs.v)
        Phi = np.einsum("jin,n->ij", self.Bh, kappa)
        r = nu - self.Theta0 @ kappa - Phi @ self.a
        rr = float(r @ r)
        self.g = max(0.0, self.g + rr / (self.m * self.s2) - 1.0 - self.kcs)
        self.s2 = self.s2 + (rr / self.m - self.s2) / 60.0
        if self.g > self.hcs:
            self.a, self.P, self.g = np.zeros(self.d), self._P0(), 0.0
        else:
            M = self.P @ Phi.T
            K = M @ np.linalg.inv(self.la * np.eye(self.m) + Phi @ M)
            self.a = self.a + K @ r
            self.P = (self.P - K @ M.T) / self.la
            self.P = 0.5 * (self.P + self.P.T)
        if (obs.t + 1) % self.Ck == 0:
            self.kp.boundary(obs.minute_of_day)
            self._refresh_Bh()
        self.out = (self.Theta0 + np.tensordot(self.a, self.Bh, 1))[:, :self.m].copy()

    def offline_init(self, rec=None, rng=None, E_off=200, N_pass=3, window=60, lr=1e-3, **kw):
        if rec is None:
            return
        seed = int(rng.integers(2 ** 62))
        lib = self.ctx.bank
        D = (lib.thetas - self.Theta0[None]).reshape(len(lib), -1)
        _, _, Vt = np.linalg.svd(D, full_matrices=False)
        self.Bt[:] = 0.0
        self.Bt[:, 0] = Vt[:self.d].reshape(self.d, self.m, self.n)
        raw, mu, sd, Ph = oe_chunk_features(self, rec, seed, E_off, self.Ck, self.T_h)
        self.kp = KeyPipeline(self.m, self.Theta0, self.ctx.S, KeyStatic(Ph, mu, sd), self.T_h)
        eb = float(np.mean(np.concatenate([(d.kappa ** 2).sum(1) for d in as_days(rec)])))   # pooled over days
        mom, vel, it = np.zeros_like(self.Bt), np.zeros_like(self.Bt), 0
        for kap, nu, p, v, minute, _ in oe_passes(lib, rec, E_off, seed, N_pass):
            a, P = np.zeros(self.d), self.p0t / max(eb, 1e-300) * np.eye(self.d)
            hs = np.empty((len(kap), 8))
            for t in range(len(kap)):
                hs[t] = self.kp.h
                self.kp.tick(kap[t], nu[t], p[t], v[t])
                if (t + 1) % self.Ck == 0:
                    self.kp.boundary(int(minute[t]))
            nu0 = nu - kap @ self.Theta0.T
            for s0 in range(0, len(kap), window):
                sl = slice(s0, min(s0 + window, len(kap)))
                _, gB = window_forward_backward(self.Bt, a, P, kap[sl], nu0[sl], hs[sl], self.la)
                it += 1
                mom = 0.9 * mom + 0.1 * gB
                vel = 0.999 * vel + 0.001 * gB ** 2
                self.Bt -= lr * (mom / (1 - 0.9 ** it)) / (np.sqrt(vel / (1 - 0.999 ** it)) + 1e-8)
                a, P = self._advance(a, P, kap[sl], nu0[sl], hs[sl])
        self._refresh_Bh()
        self._mark_offline(rec, E_off=E_off, N_pass=N_pass, window=window, lr=lr)

    def _advance(self, a, P, kap, nu0, hs):
        for t in range(len(kap)):
            Bh = np.tensordot(self.Bt, np.r_[1.0, hs[t]], axes=([1], [0]))
            Phi = np.einsum("jin,n->ij", Bh, kap[t])
            r = nu0[t] - Phi @ a
            M = P @ Phi.T
            K = M @ np.linalg.inv(self.la * np.eye(self.m) + Phi @ M)
            a, P = a + K @ r, (P - K @ M.T) / self.la
        return a, P

    def _arm_state(self):
        s = {"Bt": self.Bt.copy(), "a": self.a.copy(), "Pp": pack_sym(self.P), "g": float(self.g),
             "s2": float(self.s2), "Bh": self.Bh.copy(), "started": int(self.started)}
        s.update(self.kp.state())
        return s

    def _arm_load(self, s):
        self.Bt, self.a = np.array(s["Bt"], float), np.array(s["a"], float)
        self.P = unpack_sym(np.asarray(s["Pp"], float), self.d)
        self.g, self.s2, self.Bh, self.started = float(s["g"]), float(s["s2"]), np.array(s["Bh"], float), int(s["started"])
        self.kp.load(s)

    def static_floats(self):
        return 0

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"one_minus_lambda_a": (1e-4, 1e-1, "log"), "p0_tilde": (1.0, 1e4, "log"),
                "h_cs": ("inf_or_log", 2.0, 50.0), "kappa_cs": (0.0, 1.0, "lin")}
