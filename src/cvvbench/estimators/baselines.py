"""Tier-1 classical and library arms B2-B8 and U1 (A6 method specification §4.3-§4.8, §4.11), owner A6.
Readings of ambiguous text are marked R-n and listed in AGENT_REPORTS/phase4/A6_wave1_report.md."""
from __future__ import annotations

import numpy as np

from .arm import A6Arm
from .base import Access, Budget
from .common import pack_sym, require_library, unpack_sym


def _sig(a):
    return 1.0 / (1.0 + np.exp(-a))


# ============================================================================================ B2


class B2(A6Arm):
    """§4.3 recursive IV with exponential forgetting on (y, phi, z); P shared by the m rows, non-symmetric.
    p0 = p0_tilde/||z_1||^2 at the first data tick (R-7); trace guard tr(P) <= pmax_ratio * tr(P0) (R-8)."""
    arm_id = "B2"
    uses_fiv = False
    learned_keys = ("theta", "P")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        self.lam = 1.0 - float(self.hp.get("one_minus_lambda", 1e-3))
        self.p0t = float(self.hp.get("p0_tilde", 100.0))
        self.pmr = float(self.hp.get("pmax_ratio", 10.0))
        self.theta = self.Theta0.copy()
        self.P = np.zeros((self.n, self.n))
        self.trmax = 0.0

    def _core(self, obs, priv, kappa, nu):
        y, phi, z = (np.asarray(a, float) for a in (obs.y, obs.phi, obs.z))
        if self.trmax == 0.0:
            p0 = self.p0t / max(float(z @ z), 1e-300)
            self.P = p0 * np.eye(self.n)
            self.trmax = self.pmr * p0 * self.n
        g = self.P @ z
        dl = self.lam + float(phi @ g)
        if abs(dl) >= 1e-6 * self.lam:
            k = g / dl
            self.theta = self.theta + np.outer(y - self.theta @ phi, k)
            self.P = (self.P - np.outer(k, phi @ self.P)) / self.lam
            tr = np.trace(self.P)
            if tr > self.trmax:
                self.P *= self.trmax / tr
        self.out = self.theta[:, :self.m].copy()

    def _arm_state(self):
        return {"theta": self.theta.copy(), "P": self.P.copy(), "trmax": float(self.trmax)}

    def _arm_load(self, s):
        self.theta, self.P, self.trmax = np.array(s["theta"], float), np.array(s["P"], float), float(s["trmax"])

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"one_minus_lambda": (1e-4, 2e-2, "log"), "p0_tilde": (1.0, 1e4, "log"), "pmax_ratio": (1.0, 100.0, "log")}


# ============================================================================================ B3


class B3(A6Arm):
    """§4.4 Amuda-style RLS on (y, phi) (no instrument) with excitation built into the regulator.
    Excitation: exact windowed Gram G_t of the applied Delta q over W_pe ticks (ring buffer, R-9); if
    lambda_min(G_t) < gamma_pe W_pe (a_d Qbar)^2, xi_t = s_t a_x Qbar u_min with s_t = +-1 from the arm's stream.
    D-020 item 9: xi_t enters at the DITHER'S POSITION, q = q_c + xi_t, and is never fed back into the q_c
    recursion; q_c lives in the same (1 - a_d) Q_max box as every dithered arm. a_x <= a_d is a hard cap. If any
    |xi_i| > a_d Q_max,i(t), xi is scaled UNIFORMLY (direction kept, never clipped element-wise) and the scaling is
    counted (`_log_n_scaled`). `excitation()` returns xi_t for the runner (IR-1); the runner re-applies
    `scale_to_box` with Q_max at the application tick. a_x is calibrated by the rule in A6 §4.3 (D-020 item 7)."""
    arm_id = "B3"
    uses_fiv = False
    uses_rng = True
    replaces_dither = True
    learned_keys = ("theta", "Pp")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        self.lam = 1.0 - float(self.hp.get("one_minus_lambda", 1e-3))
        self.p0t = float(self.hp.get("p0_tilde", 100.0))
        self.gpe = float(self.hp.get("gamma_pe", 0.2))
        self.W = int(self.hp.get("W_pe", 15))
        self.ad = float(self.hp.get("a_d_ref", ctx.a_d if ctx.a_d > 0 else 0.1))
        self.ax = min(float(self.hp.get("a_x", self.ad)), self.ad)      # hard cap a_x <= a_d (D-020 item 9)
        self.n_scaled = 0
        self.theta = self.Theta0.copy()
        self.P = np.zeros((self.n, self.n))
        self.buf = np.zeros((self.W, self.m))
        self.ptr = 0
        self.nbuf = 0
        self.xi = np.zeros(self.m)
        self.started = 0

    def _core(self, obs, priv, kappa, nu):
        y, phi = np.asarray(obs.y, float), np.asarray(obs.phi, float)
        if not self.started:
            self.P = self.p0t / max(float(phi @ phi), 1e-300) * np.eye(self.n)
            self.started = 1
        g = self.P @ phi
        dl = self.lam + float(phi @ g)
        k = g / dl
        self.theta = self.theta + np.outer(y - self.theta @ phi, k)
        self.P = (self.P - np.outer(k, g)) / self.lam
        self.P = 0.5 * (self.P + self.P.T)
        self.out = self.theta[:, :self.m].copy()
        # excitation
        self.buf[self.ptr] = phi[:self.m]
        self.ptr = (self.ptr + 1) % self.W
        self.nbuf = min(self.nbuf + 1, self.W)
        G = self.buf.T @ self.buf
        Qb = float(np.mean(obs.qmax))
        w, V = np.linalg.eigh(G)
        if self.nbuf == self.W and w[0] < self.gpe * self.W * (self.ad * Qb) ** 2:
            s = 1.0 if self.rng.random() < 0.5 else -1.0
            xi, scaled = self.scale_to_box(s * self.ax * Qb * V[:, 0], self.ad * np.asarray(obs.qmax, float))
            self.xi = xi
            self.n_scaled += int(scaled)
        else:
            self.xi = np.zeros(self.m)

    @staticmethod
    def scale_to_box(xi: np.ndarray, cap: np.ndarray) -> tuple:
        """Uniform scaling of xi into |xi_i| <= cap_i (direction kept). Returns (xi, scaled?)."""
        xi = np.asarray(xi, float)
        cap = np.asarray(cap, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(cap > 0, np.abs(xi) / np.where(cap > 0, cap, 1.0), np.where(xi != 0, np.inf, 0.0))
        rmax = float(r.max()) if r.size else 0.0
        if rmax <= 1.0:
            return xi.copy(), False
        return (xi / rmax if np.isfinite(rmax) else np.zeros_like(xi)), True

    def excitation(self) -> np.ndarray:
        return self.xi.copy()

    def _arm_state(self):
        return {"theta": self.theta.copy(), "Pp": pack_sym(self.P), "buf": self.buf.copy(), "ptr": int(self.ptr),
                "nbuf": int(self.nbuf), "xi": self.xi.copy(), "started": int(self.started),
                "_log_n_scaled": int(self.n_scaled)}

    def _arm_load(self, s):
        self.theta = np.array(s["theta"], float)
        self.P = unpack_sym(np.asarray(s["Pp"], float), self.n)
        self.buf, self.ptr, self.nbuf = np.array(s["buf"], float), int(s["ptr"]), int(s["nbuf"])
        self.xi, self.started = np.array(s["xi"], float), int(s["started"])
        self.n_scaled = int(s.get("_log_n_scaled", 0))

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"one_minus_lambda": (1e-4, 2e-2, "log"), "p0_tilde": (1.0, 1e4, "log"),
                "gamma_pe": (0.05, 1.0, "log"), "W_pe": ("choice", [15, 60])}


# ============================================================================================ B4


class _RLS:
    """Symmetric-P RLS on (kappa, nu) with forgetting; state packed."""

    def __init__(self, theta, n):
        self.theta, self.P, self.n = theta.copy(), np.zeros((n, n)), n

    def update(self, kappa, nu, lam):
        g = self.P @ kappa
        k = g / (lam + float(kappa @ g))
        self.theta = self.theta + np.outer(nu - self.theta @ kappa, k)
        self.P = (self.P - np.outer(k, g)) / lam
        self.P = 0.5 * (self.P + self.P.T)


class B4(A6Arm):
    """§4.5 two-rate RLS combination (MFF family), M0 twin. a <- clip(a - mu_a e_c^T (theta_f - theta_s) kappa
    sigma(1 - sigma)/p_hat, +-4); p_hat = 60-min EW power of (theta_f - theta_s) kappa (R-11).
    Initial point: pooled offline LS over OE (offline_init), else Theta0."""
    arm_id = "B4"
    uses_library = True
    needs_offline = True
    learned_keys = ("th_f", "P_f", "th_s", "P_s", "a")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        require_library(ctx)
        self.lf = float(self.hp.get("lambda_f", 0.98))
        self.ls = float(self.hp.get("lambda_s", 0.999))
        self.mu = float(self.hp.get("mu_a", 0.1))
        self.p0t = float(self.hp.get("p0_tilde", 100.0))
        self.f, self.s = _RLS(self.Theta0, self.n), _RLS(self.Theta0, self.n)
        self.a, self.ph, self.started = 0.0, 0.0, 0

    def offline_init(self, rec=None, rng=None, E_off=200, N_pass=3, **kw):
        from .common import oe_passes
        if rec is None:
            return
        seed = int(rng.integers(2 ** 62))
        Skk = 1e-12 * np.eye(self.n)
        Cnk = np.zeros((self.m, self.n))
        # pooled LS is an exact accumulator: one pass over the E_off days (D-020 item 8); N_pass is not used here
        for kap, nu, *_ in oe_passes(self.ctx.bank, rec, E_off, seed, 1):
            Skk += kap.T @ kap
            Cnk += nu.T @ kap
        th = np.linalg.solve(Skk.T, Cnk.T).T
        self.f.theta, self.s.theta = th.copy(), th.copy()
        self.out = th[:, :self.m].copy()
        self._mark_offline(rec, E_off=E_off, N_pass=1)

    def _core(self, obs, priv, kappa, nu):
        if not self.started:
            p0 = self.p0t / max(self.ebar, 1e-300)
            self.f.P, self.s.P = p0 * np.eye(self.n), p0 * np.eye(self.n)
            self.started = 1
        sg = _sig(self.a)
        th = sg * self.f.theta + (1 - sg) * self.s.theta
        ec = th @ kappa - nu
        dif = (self.f.theta - self.s.theta) @ kappa
        self.ph = self.ph + (float(dif @ dif) - self.ph) / 60.0
        if self.ph > 0:
            self.a = float(np.clip(self.a - self.mu * float(ec @ dif) * sg * (1 - sg) / self.ph, -4.0, 4.0))
        self.f.update(kappa, nu, self.lf)
        self.s.update(kappa, nu, self.ls)
        sg = _sig(self.a)
        self.out = (sg * self.f.theta + (1 - sg) * self.s.theta)[:, :self.m].copy()

    def _arm_state(self):
        return {"th_f": self.f.theta.copy(), "P_f": pack_sym(self.f.P), "th_s": self.s.theta.copy(),
                "P_s": pack_sym(self.s.P), "a": float(self.a), "p_hat": float(self.ph), "started": int(self.started)}

    def _arm_load(self, s):
        self.f.theta, self.s.theta = np.array(s["th_f"], float), np.array(s["th_s"], float)
        self.f.P, self.s.P = unpack_sym(np.asarray(s["P_f"]), self.n), unpack_sym(np.asarray(s["P_s"]), self.n)
        self.a, self.ph, self.started = float(s["a"]), float(s["p_hat"]), int(s["started"])

    def static_floats(self):
        return 0          # B4 uses the library offline only (O = N_b) and keeps none of it online

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"lambda_f": (0.9, 0.995, "lin"), "lambda_s": (0.995, 0.99995, "lin"), "mu_a": (1e-3, 1.0, "log"),
                "p0_tilde": (1.0, 1e4, "log")}


# ============================================================================================ B5


class B5(A6Arm):
    """§4.6 Xu-2020-style known-library identifier (closed-form windowed scores with a fitted scale)."""
    arm_id = "B5"
    uses_library = True
    learned_keys = ("j", "c")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        lib = require_library(ctx)
        self.beta = 1.0 - 1.0 / float(self.hp.get("T_id", 30))
        self.hsw = float(self.hp.get("h_sw", 0.05))
        self.scale = bool(self.hp.get("scale_fit", True))
        N = len(lib)
        self.A, self.B, self.q = np.zeros(N), np.zeros(N), 0.0
        self.j = int(np.argmin(np.linalg.norm((lib.thetas - self.Theta0[None]).reshape(N, -1), axis=1)))
        self.c = 1.0

    def scores(self):
        if self.scale:
            ch = np.clip(self.A / np.where(self.B > 0, self.B, 1.0), 0.7, 1.5)
        else:
            ch = np.ones_like(self.A)
        return ch, self.q - 2 * ch * self.A + ch ** 2 * self.B

    def _core(self, obs, priv, kappa, nu):
        H = self.ctx.bank.thetas @ kappa                       # (N, m)
        self.A = self.beta * self.A + H @ nu
        self.B = self.beta * self.B + (H * H).sum(1)
        self.q = self.beta * self.q + float(nu @ nu)
        ch, s = self.scores()
        js = int(np.argmin(s))
        if js != self.j and s[js] < (1 - self.hsw) * s[self.j]:
            self.j = js
        self.c = float(ch[self.j])
        self.out = self.c * self.ctx.bank.X[self.j]

    def _arm_state(self):
        return {"A": self.A.copy(), "B": self.B.copy(), "q": float(self.q), "j": int(self.j), "c": float(self.c)}

    def _arm_load(self, s):
        self.A, self.B, self.q = np.array(s["A"], float), np.array(s["B"], float), float(s["q"])
        self.j, self.c = int(s["j"]), float(s["c"])

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"T_id": ("choice", [15, 30, 60, 120]), "h_sw": (0.0, 0.2, "lin"), "scale_fit": ("choice", [True, False])}


# ============================================================================================ B6


class B6(A6Arm):
    """§4.7 IMM over the AC bank, per-mode scalar gain KF, tempered mode likelihood (zeta).
    Initial mu uniform, c = 1, P = P0 (hp 'P0', default 1e-2, R-12); sigma_e^2 starts at 2 sigma_n^2 (differenced
    noise) and is the 60-min EW of ||r||^2/m of the mode with the largest mixed probability (R-13)."""
    arm_id = "B6"
    uses_library = True
    learned_keys = ("mu", "c", "Pc", "se2")

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        lib = require_library(ctx)
        N = len(lib)
        self.ps = float(self.hp.get("p_s", 1e-4))
        self.zeta = float(self.hp.get("zeta", 0.5))
        self.qc = float(self.hp.get("q_c", 1e-6))
        self.mix = str(self.hp.get("output", "mixture")) == "mixture"
        self.mu, self.c, self.P = np.full(N, 1.0 / N), np.ones(N), np.full(N, float(self.hp.get("P0", 1e-2)))
        self.se2 = float(self.hp.get("se2_0", 2.0 * ctx.sigma_n ** 2))
        self.log_se2 = []                                     # test hook (not state): sigma_e^2 used per tick

    def _core(self, obs, priv, kappa, nu):
        N, ps, mu, c, P = len(self.mu), self.ps, self.mu, self.c, self.P
        if N > 1:
            mub = (1 - ps) * mu + ps * (1 - mu) / (N - 1)
            W1 = (1 - ps) * mu * c + ps * (np.sum(mu * c) - mu * c) / (N - 1)
            x2 = mu * (P + c ** 2)
            W2 = (1 - ps) * x2 + ps * (np.sum(x2) - x2) / (N - 1)
            cb = W1 / mub
            Pb = np.maximum(W2 / mub - cb ** 2, 0.0) + self.qc
        else:
            mub, cb, Pb = mu.copy(), c.copy(), P + self.qc
        H = self.ctx.bank.thetas @ kappa                       # h_j, (N, m)
        R = nu[None] - cb[:, None] * H
        hh, hr, rr = (H * H).sum(1), (H * R).sum(1), (R * R).sum(1)
        se2 = self.se2
        self.log_se2.append(se2)
        den = se2 + Pb * hh
        quad = (rr - Pb * hr ** 2 / den) / se2
        logdet = self.m * np.log(se2) + np.log1p(Pb * hh / se2)
        self.c = cb + Pb * hr / den
        self.P = Pb * se2 / den
        lm = np.log(np.maximum(mub, 1e-300)) - self.zeta * 0.5 * (quad + logdet)
        lm -= lm.max()
        self.mu = np.exp(lm) / np.exp(lm).sum()
        jm = int(np.argmax(mub))
        self.se2 = self.se2 + (rr[jm] / self.m - self.se2) / 60.0
        X = self.ctx.bank.X
        if self.mix:
            self.out = np.tensordot(self.mu * self.c, X, 1)
        else:
            j = int(np.argmax(self.mu))
            self.out = self.c[j] * X[j]

    def _arm_state(self):
        return {"mu": self.mu.copy(), "c": self.c.copy(), "Pc": self.P.copy(), "se2": float(self.se2)}

    def _arm_load(self, s):
        self.mu, self.c, self.P = np.array(s["mu"], float), np.array(s["c"], float), np.array(s["Pc"], float)
        self.se2 = float(s["se2"])

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"p_s": (1e-6, 1e-2, "log"), "zeta": (0.05, 1.0, "lin"), "q_c": (1e-8, 1e-3, "log"),
                "output": ("choice", ["mixture", "map"])}


# ============================================================================================ B7 / B8


class B7(A6Arm):
    """§4.8 labelled bank. The runner delivers the label of tick t - L (priv.label, priv.label_tick); before any
    label (and always with L = inf) the base configuration is used. Entry o*: nearest library entry of the
    labelled configuration in the standardised (mean p/S, mean v - 1) feature space, features = 15-min EW means
    (R-14). Scale c by scalar RLS on (nu, theta_e kappa) with forgetting lambda_c, c0 = 1, Pc0 = 1e-2 (R-15)."""
    arm_id = "B7"
    access = Access.LABEL_DELAYED
    uses_library = True
    learned_keys = ("c", "Pcs")
    label_delay = 0

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        lib = require_library(ctx)
        self.lc = 1.0 - float(self.hp.get("one_minus_lambda_c", 1e-2))
        self.scale = bool(self.hp.get("scale", True))
        self.fsd = np.where(lib.feat.std(0) > 0, lib.feat.std(0), 1.0)
        self.lab, self.c, self.Pc, self.fp, self.fv = int(lib.base_cfg), 1.0, 1e-2, 0.0, 0.0
        self.e = self._entry()

    def _entry(self):
        lib = self.ctx.bank
        idx = np.flatnonzero(lib.cfg == self.lab)
        d = (((lib.feat[idx] - np.array([self.fp, self.fv])) / self.fsd) ** 2).sum(1)
        return int(idx[int(np.argmin(d))])

    def _read_label(self, priv):
        lab = priv.label
        if lab is not None:
            self.lab = int(lab)

    def _core(self, obs, priv, kappa, nu):
        self._read_label(priv)
        self.fp = self.fp + (float(np.mean(np.asarray(obs.p) / self.ctx.S)) - self.fp) / 15.0
        self.fv = self.fv + (float(np.mean(np.asarray(obs.v) - 1.0)) - self.fv) / 15.0
        self.e = self._entry()
        if self.scale:
            h = self.ctx.bank.thetas[self.e] @ kappa
            hh = float(h @ h)
            K = self.Pc / (self.lc + self.Pc * hh)
            self.c = self.c + K * float(h @ (nu - self.c * h))
            self.Pc = (self.Pc - K * hh * self.Pc) / self.lc
        self.out = self.c * self.ctx.bank.X[self.e]

    def _arm_state(self):
        return {"lab": int(self.lab), "c": float(self.c), "Pcs": float(self.Pc), "fp": float(self.fp),
                "fv": float(self.fv), "e": int(self.e)}

    def _arm_load(self, s):
        self.lab, self.c, self.Pc = int(s["lab"]), float(s["c"]), float(s["Pcs"])
        self.fp, self.fv, self.e = float(s["fp"]), float(s["fv"]), int(s["e"])

    def static_floats(self):
        return self.ctx.bank.n_floats() + int(self.ctx.bank.feat.size)

    def runner_buffers(self):
        return super().runner_buffers() + int(self.label_delay)      # label queue held by the runner (R-16)

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)

    @classmethod
    def hyperparameter_space(cls):
        return {"one_minus_lambda_c": (1e-4, 1e-1, "log"), "scale": ("choice", [True, False])}


class B8(B7):
    """B7 with delayed labels, L in {30 min, inf} (hp 'L' in ticks; inf -> no label ever delivered)."""
    arm_id = "B8"

    def __init__(self, hp, ctx, rng):
        super().__init__(hp, ctx, rng)
        L = self.hp.get("L", 30)
        self.label_delay = 0 if (L is None or not np.isfinite(float(L))) else int(L)


# ============================================================================================ U1


class U1(A6Arm):
    """§4.11 oracle-regime bank: entry of the true configuration nearest in the true (load, PV) multipliers."""
    arm_id = "U1"
    access = Access.ORACLE_REGIME
    uses_library = True
    uses_fiv = False
    learned_keys = ()

    def _no_data(self, obs, priv):
        self._core(obs, priv, None, None)

    def _core(self, obs, priv, kappa, nu):
        lib = self.ctx.bank
        idx = np.flatnonzero(lib.cfg == int(priv.regime))
        d = ((lib.mult[idx] - np.asarray(priv.multipliers, float)[None]) ** 2).sum(1)
        self.out = lib.X[int(idx[int(np.argmin(d))])].copy()

    def _arm_state(self):
        return {}

    def _arm_load(self, s):
        pass

    def static_floats(self):
        return self.ctx.bank.n_floats() + int(self.ctx.bank.mult.size)

    def runner_buffers(self):
        return 0          # U1 reads no measurement

    def budget(self):
        from ..protocol.budget import declared
        return declared(self)
