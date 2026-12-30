"""Batched AC truth plant in PyTorch (docs/COMMLOSS_DESIGN.md sections 2 and 4).

Same fixed point as `cvvbench.plants.fixed_point_ac.ACPlant` (Z-bus iteration `V = Vnl + Z conj(S / V)` on pandapower's
Ybus), for a batch of samples that may sit on different configurations. Units: MW / MVAr / p.u.; float64 / complex128.

Gradients. `PlantBatch.solve` is differentiable with respect to `q` by the implicit function theorem: the forward pass
iterates without a graph to a step below `tol` (plus one polishing step), the backward pass solves the adjoint linear
system `lam = g - conj(S / V^2) * (Z^T conj(lam))` by the same kind of fixed-point iteration (relative tolerance
`ADJ_RTOL`). Memory per solve is therefore two (B, n) complex tensors whatever the number of iterations, which is
what makes a 60-step unrolled local loop affordable. The backward pass is written with differentiable operations, so
with `create_graph=True` a second derivative is obtained by differentiating the adjoint iteration (tested against
finite differences of the gradient); without it the backward pass builds no graph.

Task with a reactive-power request at the substation: `PlantBatch.set_request` (effective loss), `parts`, `q_sub`.

Losses. True AC feeder loss = slack injection + sum of nodal injections. The slack current is evaluated as
`k0 + w . I` with `I = conj(S / V)`, `w = Y_sn Z` and `k0 = Y_sn Vnl + Y_ss Vs`, which is algebraically
`Y_sn V + Y_ss Vs` at the fixed point but does not multiply the solver residual by |Y| (about 140 p.u. on case33bw).
"""
from __future__ import annotations

import functools
from dataclasses import dataclass

import numpy as np
import torch

from . import LAM, MARGIN, VHI, VLO, VTOL

RDTYPE = torch.float64
CDTYPE = torch.complex128
FP_TOL = 1e-10          # p.u., step size at which the forward iteration stops (one polishing step follows)
FP_MAX_ITER = 200
ADJ_RTOL = 1e-12        # adjoint iteration: step relative to the largest incoming gradient of the sample
TAN_TOL = 1e-13         # tangent iteration: step in p.u. per MVAr
V_CENTRE = 0.5 * (VHI + VLO)
V_HALF = 0.5 * (VHI - VLO)


class SolverError(RuntimeError):
    pass


def _step(a: torch.Tensor, b: torch.Tensor) -> float:
    """Largest real or imaginary change between two complex iterates (cheaper than the modulus; NaN propagates)."""
    if a.numel() == 0:
        return 0.0
    return float(torch.view_as_real(a - b).abs().max())


# ---------------------------------------------------------------------------------------------------------------- grid
@functools.lru_cache(maxsize=4)
def _topology(feeder: str) -> dict:
    """NumPy matrices of every configuration (index 0 = base, then family (ii) in file order), from `ACPlant`.

    `plants` holds the validated NumPy plants themselves (used by the tests as the reference).
    """
    from ..grid import configs, feeders
    from ..plants.fixed_point_ac import ACPlant

    F = feeders.build(feeder)
    cfgs = [c for c in configs.load(feeder) if c.family in ("base", "ii")]
    plants = [ACPlant(F.apply_config(c.spec), F.der_buses) for c in cfgs]
    C = len(plants)
    n = max(len(P.nr) for P in plants)
    n_bus = plants[0].n_energised
    n_der = len(F.der_buses)
    n_load = len(F.net.load)
    base = plants[0].base
    if any(P.n_energised != n_bus or P.base != base for P in plants):
        raise ValueError("configurations differ in the number of energised buses or in the base power")
    if any(list(P.bus_ids) != list(plants[0].bus_ids) for P in plants):
        raise ValueError("configurations differ in their energised bus set")
    Z = np.zeros((C, n, n), complex); Vnl = np.ones((C, n), complex); Vs = np.zeros(C, complex)
    w_s = np.zeros((C, n), complex); k0 = np.zeros(C, complex); Hh = np.zeros((C, n, n), complex)
    e_idx = np.zeros((C, n_bus), np.int64); d_idx = np.zeros((C, n_der), np.int64)
    E = np.zeros((C, n_der, n)); M_load = np.zeros((C, n_load, n), complex); M_pv = np.zeros((C, n_der, n))
    Lp = F.net.load.p_mw.values.astype(float); Lq = F.net.load.q_mvar.values.astype(float)
    der_sgens = [ix[0] for ix in F.der_sgens] if all(len(ix) == 1 for ix in F.der_sgens) else None
    for c, P in enumerate(plants):
        m = len(P.nr)
        Ynn = P.Y[np.ix_(P.nr, P.nr)]; Ysn = P.Y[P.ref, P.nr]
        Z[c, :m, :m] = P.Z; Vnl[c, :m] = P.Vnl; Vs[c] = P.Vs
        w_s[c, :m] = Ysn @ P.Z
        k0[c] = Ysn @ P.Vnl + P.Y[P.ref, P.ref] * P.Vs
        Hh[c, :m, :m] = 0.5 * (Ynn + Ynn.conj().T)
        pos = {int(b): k for k, b in enumerate(P.nr)}
        e_idx[c] = [n if int(e) == P.ref else pos[int(e)] for e in P.ebus]
        d_idx[c] = P.dbus
        E[c, np.arange(n_der), P.dbus] = 1.0
        for k, b in enumerate(P.lbus):
            M_load[c, k, b] -= (Lp[k] + 1j * Lq[k]) * P.inload[k] / base
        if der_sgens is not None:                      # one PV unit per inverter (case33bw); else s_base refuses
            for i, sg in enumerate(der_sgens):
                M_pv[c, i, P.gbus[sg]] += P.insg[sg] / base
    uniform = bool(all(np.array_equal(M_load[c], M_load[0]) and np.array_equal(M_pv[c], M_pv[0])
                       and np.array_equal(E[c], E[0]) for c in range(C)))
    pv = F.decl.get("pv", {})
    return dict(plants=plants, Z=Z, Vnl=Vnl, Vs=Vs, w_s=w_s, k0=k0, Hh=Hh, e_idx=e_idx, d_idx=d_idx, E=E,
                M_load=M_load, M_pv=M_pv, uniform=uniform, base=float(base), k_s=float(F.decl["q_limit"]["k_s"]),
                S=np.asarray(F.S, dtype=float), pv_p_mw=float(pv.get("p_mw", float("nan"))),
                pv_cap=float(pv.get("s_over_p", float("nan"))), labels=tuple(c.label for c in cfgs),
                der_bus_ids=tuple(int(b) for b in F.der_buses), bus_ids=tuple(int(b) for b in plants[0].bus_ids),
                load_p=Lp, load_q=Lq)


@dataclass
class Grid:
    """Base topology plus the family-(ii) configurations of one feeder (index 0 = base, 1.. = T1..)."""
    feeder: str
    pv_scale: float
    device: torch.device
    n_cfg: int
    n: int                      # non-slack buses of the internal bus-branch model (padded to the largest configuration)
    n_bus: int                  # energised feeder buses (metrics are taken over these, slack included)
    n_der: int
    n_load: int
    base_mva: float
    k_s: float
    pv_rating: float            # MW per inverter, already times pv_scale
    pv_cap: float               # upper clip of PV power as a multiple of pv_rating (= s_over_p of the declaration)
    labels: tuple
    der_bus_ids: tuple          # pandapower bus ids of the inverters, controller order
    bus_ids: tuple              # pandapower bus ids of the columns of vm_all
    uniform_injection: bool     # True when S_base has the same bus layout in every configuration (case33bw: True)
    S: torch.Tensor             # (n_der,) MVA, already times pv_scale
    Z: torch.Tensor             # (n_cfg, n, n) complex
    ZT: torch.Tensor            # (n_cfg, n, n) complex, transposed copies (contiguous)
    Vnl: torch.Tensor           # (n_cfg, n) complex no-load voltages
    Vs: torch.Tensor            # (n_cfg,) complex slack voltage
    w_s: torch.Tensor           # (n_cfg, n) complex, Y_sn Z
    k0: torch.Tensor            # (n_cfg,) complex, Y_sn Vnl + Y_ss Vs
    HhT: torch.Tensor           # (n_cfg, n, n) complex, transpose of the Hermitian part of Y_nn (loss curvature)
    e_idx: torch.Tensor         # (n_cfg, n_bus) long: column of [V_nonslack | V_slack] of every energised bus
    d_idx: torch.Tensor         # (n_cfg, n_der) long: position of every inverter bus among the non-slack buses
    E: torch.Tensor             # (n_cfg, n_der, n) real one-hot, MVAr at inverter i -> non-slack position
    M_load: torch.Tensor        # (n_cfg, n_load, n) complex: load multipliers -> p.u. injections (sign included)
    M_pv: torch.Tensor          # (n_cfg, n_der, n) real: PV MW -> p.u. injections

    # ------------------------------------------------------------------------------------------------------- build
    @classmethod
    def build(cls, feeder: str = "case33bw", pv_scale: float = 1.0, device="cpu") -> "Grid":
        """Base topology and the family-(ii) configurations. The network part is built once per process and feeder."""
        t = _topology(feeder)
        dev = torch.device(device)
        tc = lambda a: torch.as_tensor(np.ascontiguousarray(a), dtype=CDTYPE, device=dev)
        tr = lambda a: torch.as_tensor(np.ascontiguousarray(a), dtype=RDTYPE, device=dev)
        Z = t["Z"]
        return cls(feeder=feeder, pv_scale=float(pv_scale), device=dev, n_cfg=Z.shape[0], n=Z.shape[1],
                   n_bus=t["e_idx"].shape[1], n_der=t["d_idx"].shape[1], n_load=t["M_load"].shape[1],
                   base_mva=t["base"], k_s=t["k_s"], pv_rating=t["pv_p_mw"] * float(pv_scale), pv_cap=t["pv_cap"],
                   labels=t["labels"], der_bus_ids=t["der_bus_ids"], bus_ids=t["bus_ids"],
                   uniform_injection=t["uniform"], S=tr(t["S"] * float(pv_scale)), Z=tc(Z),
                   ZT=tc(Z.transpose(0, 2, 1)), Vnl=tc(t["Vnl"]), Vs=tc(t["Vs"]), w_s=tc(t["w_s"]), k0=tc(t["k0"]),
                   HhT=tc(t["Hh"].transpose(0, 2, 1)), e_idx=torch.as_tensor(t["e_idx"], device=dev),
                   d_idx=torch.as_tensor(t["d_idx"], device=dev), E=tr(t["E"]), M_load=tc(t["M_load"]),
                   M_pv=tr(t["M_pv"]))

    # ----------------------------------------------------------------------------------------------------- helpers
    def qmax(self, p_der: torch.Tensor) -> torch.Tensor:
        """(B, 6) MW -> (B, 6) MVAr: min(k_s S, sqrt(max(S^2 - p^2, 0)))."""
        p = torch.as_tensor(p_der, dtype=RDTYPE, device=self.device)
        return torch.minimum(self.k_s * self.S, torch.sqrt(torch.clamp(self.S**2 - p**2, min=0.0)))

    def _cfg(self, cfg, B: int) -> torch.Tensor:
        cfg = torch.as_tensor(cfg, dtype=torch.long, device=self.device)
        if cfg.ndim == 0:
            cfg = cfg.expand(B)
        if cfg.shape != (B,):
            raise ValueError(f"cfg must have shape ({B},), got {tuple(cfg.shape)}")
        if B and (int(cfg.min()) < 0 or int(cfg.max()) >= self.n_cfg):
            raise ValueError("configuration index out of range")
        return cfg

    def s_base(self, cfg, load_mult: torch.Tensor, p_der: torch.Tensor) -> torch.Tensor:
        """Nodal injections without inverter reactive power, (B, n) complex p.u.

        load_mult (B, n_load) multiplies the nominal P and Q of every load; p_der (B, 6) is the PV power in MW.
        """
        if float(self.M_pv.abs().sum()) == 0.0:
            raise NotImplementedError(f"s_base is wired for one PV unit per inverter only (feeder {self.feeder!r})")
        lm = torch.as_tensor(load_mult, dtype=RDTYPE, device=self.device)
        p = torch.as_tensor(p_der, dtype=RDTYPE, device=self.device)
        B = lm.shape[0]
        cfg = self._cfg(cfg, B)
        lmc = torch.complex(lm, torch.zeros_like(lm))
        if self.uniform_injection:
            return lmc @ self.M_load[0] + (p @ self.M_pv[0]).to(CDTYPE)
        out = torch.zeros(B, self.n, dtype=CDTYPE, device=self.device)
        for c in torch.unique(cfg).tolist():
            ix = torch.nonzero(cfg == c).squeeze(1)
            out[ix] = lmc[ix] @ self.M_load[c] + (p[ix] @ self.M_pv[c]).to(CDTYPE)
        return out

    def bind(self, cfg, S_base: torch.Tensor) -> "PlantBatch":
        """cfg (B,) long (or an int), S_base (B, n) complex p.u. nodal injections WITHOUT inverter reactive power."""
        return PlantBatch(self, cfg, S_base)


# --------------------------------------------------------------------------------------------------- implicit solve
class _FixedPoint(torch.autograd.Function):
    """V(S) with V = Vnl + Z conj(S / V), rows already sorted by configuration."""

    @staticmethod
    def forward(ctx, S, pb):
        V = pb._iterate(S)
        ctx.pb = pb
        ctx.save_for_backward(S, V)
        return V

    @staticmethod
    def backward(ctx, gV):
        S, V = ctx.saved_tensors
        pb = ctx.pb
        a = torch.conj(S / (V * V))
        scale = gV.abs().amax(dim=1, keepdim=True)
        scale = torch.where(scale > 0, scale, torch.ones_like(scale))
        lam = gV
        for _ in range(FP_MAX_ITER):
            new = gV - a * pb._mm(torch.conj(lam), pb.grid.Z)
            err = float(((new - lam).detach().abs().amax(dim=1, keepdim=True) / scale.detach()).max())
            lam = new
            if err < ADJ_RTOL:
                break
        else:
            raise SolverError("adjoint fixed point did not converge")
        return pb._mm(torch.conj(lam), pb.grid.Z) / torch.conj(V), None


class PlantBatch:
    """B samples bound to their configuration and base injections. Keeps the last solution as the warm start."""

    def __init__(self, grid: Grid, cfg, S_base: torch.Tensor):
        self.grid = grid
        S_base = torch.as_tensor(S_base, dtype=CDTYPE, device=grid.device)
        if S_base.ndim != 2 or S_base.shape[1] != grid.n:
            raise ValueError(f"S_base must have shape (B, {grid.n}), got {tuple(S_base.shape)}")
        B = S_base.shape[0]
        self.B = B
        self.cfg = grid._cfg(cfg, B)
        cs, perm = torch.sort(self.cfg, stable=True)
        self._sorted = bool((perm == torch.arange(B, device=grid.device)).all())
        self._perm = perm
        self._inv = torch.empty_like(perm)
        self._inv[perm] = torch.arange(B, device=grid.device)
        counts = torch.bincount(cs, minlength=grid.n_cfg).tolist()
        self._segs, lo = [], 0
        for c, k in enumerate(counts):
            if k:
                self._segs.append((c, lo, lo + k)); lo += k
        self._cs = cs
        self._Vnl = grid.Vnl[cs]
        self._Vs = grid.Vs[cs]
        self._w = grid.w_s[cs]
        self._k0 = grid.k0[cs]
        self._e = grid.e_idx[cs]
        self._d = grid.d_idx[self.cfg]              # original order (used by vm_der)
        self._vd_cols = self._der_columns()
        self._V = None                               # warm start of the voltages, sorted order, detached
        self._T = None                               # warm start of the tangent, sorted order
        self._last_S = None                          # injections of the solution held in _V (sorted, detached)
        self._r = None                               # request at the substation, MVAr, sorted order (None: no request)
        self._mu = 0.0                               # weight of the tracking term, MW per MVAr^2
        self.last_iters = 0
        self.set_injections(S_base)

    # ------------------------------------------------------------------------------------------------ plumbing
    def _der_columns(self) -> torch.Tensor:
        """Column of vm_all that holds every inverter bus, per sample (original order)."""
        g = self.grid
        col = torch.full((g.n_cfg, g.n + 1), -1, dtype=torch.long, device=g.device)
        ar = torch.arange(g.n_bus, device=g.device)
        for c in range(g.n_cfg):
            col[c, g.e_idx[c]] = ar
        cols = torch.gather(col[self.cfg], 1, self._d)
        if self.B and int(cols.min()) < 0:
            raise ValueError("an inverter bus is not an energised bus")
        return cols

    def _to_sorted(self, x: torch.Tensor) -> torch.Tensor:
        return x if self._sorted else x[self._perm]

    def _to_orig(self, x: torch.Tensor) -> torch.Tensor:
        return x if self._sorted else x[self._inv]

    def _mm(self, X: torch.Tensor, mats: torch.Tensor, k: int = 1) -> torch.Tensor:
        """Row-wise product X[b] @ mats[cfg[b]] for sorted rows; X is (B, n) or (B, k, n)."""
        if X.ndim == 3:                                   # one 2-D product per configuration (much faster than bmm)
            k = X.shape[1]
            return self._mm(X.reshape(-1, X.shape[2]), mats, k).reshape(X.shape[0], k, -1)
        if len(self._segs) == 1:
            return X @ mats[self._segs[0][0]]
        return torch.cat([X[k * lo:k * hi] @ mats[c] for c, lo, hi in self._segs], dim=0)

    def set_injections(self, S_base: torch.Tensor) -> None:
        """New base injections for the same samples (same B and cfg); the warm start is kept."""
        S_base = torch.as_tensor(S_base, dtype=CDTYPE, device=self.grid.device)
        if S_base.shape != (self.B, self.grid.n):
            raise ValueError(f"S_base must have shape ({self.B}, {self.grid.n}), got {tuple(S_base.shape)}")
        self._S0 = self._to_sorted(S_base.detach())

    def set_request(self, r, mu: float = 0.0) -> None:
        """Bind a reactive-power request at the substation: r (B,) MVAr (import from the upstream grid, positive =
        import) with weight mu in MW per MVAr^2; r = None clears it. Kept across `set_injections`, carried by `subset`.

        While a request is bound, `solve` returns the effective loss `loss_mw + mu * (q_sub - r)^2` in place of the
        losses (same implicit gradient), and `linearize` returns the gradient and Gauss-Newton curvature of that
        effective loss, so every consumer of (vm_all, loss) minimises the task cost
        J2 = loss + LAM * sum excess^2 + mu * (q_sub - r)^2 without any other change. `parts(q)` gives the terms.
        """
        if r is None:
            self._r, self._mu = None, 0.0
            return
        r = torch.as_tensor(r, dtype=RDTYPE, device=self.grid.device).detach()
        if r.ndim == 0:
            r = r.expand(self.B)
        if r.shape != (self.B,):
            raise ValueError(f"r must have shape ({self.B},), got {tuple(r.shape)}")
        if not float(mu) >= 0.0:
            raise ValueError("mu must be non-negative")
        self._r, self._mu = self._to_sorted(r), float(mu)

    @property
    def request(self):
        """(r (B,) in the original order, mu) or (None, 0.0)."""
        return (None, 0.0) if self._r is None else (self._to_orig(self._r), self._mu)

    def subset(self, rows: torch.Tensor) -> "PlantBatch":
        """A new PlantBatch for some rows (bool mask or indices, original order); the warm start and the request are
        carried over."""
        rows = torch.as_tensor(rows, device=self.grid.device)
        new = PlantBatch(self.grid, self.cfg[rows], self._to_orig(self._S0)[rows])
        if self._r is not None:
            new.set_request(self._to_orig(self._r)[rows], self._mu)
        if self._V is not None:
            new._V = new._to_sorted(self._to_orig(self._V)[rows])
        if self._T is not None:
            new._T = new._to_sorted(self._to_orig(self._T)[rows])
        return new

    def reset(self) -> None:
        """Forget the warm start (the next solve starts from the no-load voltages)."""
        self._V = None
        self._T = None

    def _injections(self, q: torch.Tensor) -> torch.Tensor:
        q = torch.as_tensor(q, dtype=RDTYPE, device=self.grid.device)
        if q.shape != (self.B, self.grid.n_der):
            raise ValueError(f"q must have shape ({self.B}, {self.grid.n_der}), got {tuple(q.shape)}")
        qn = self._mm(self._to_sorted(q), self.grid.E) / self.grid.base_mva
        return self._S0 + torch.complex(torch.zeros_like(qn), qn)

    @torch.no_grad()
    def _iterate(self, S: torch.Tensor) -> torch.Tensor:
        V = self._Vnl if self._V is None else self._V
        ZT = self.grid.ZT
        for it in range(FP_MAX_ITER):
            Vn = self._Vnl + self._mm(torch.conj(S / V), ZT)
            step = _step(Vn, V)
            V = Vn
            if not step < FP_TOL:
                continue
            V = self._Vnl + self._mm(torch.conj(S / V), ZT)      # polishing step: error ~ contraction rate * tol
            self._V = V
            self._last_S = S.detach()
            self.last_iters = it + 2
            return V
        raise SolverError("fixed point did not converge (or produced a non-finite voltage)")

    def _outputs(self, S: torch.Tensor, V: torch.Tensor):
        g = self.grid
        I = torch.conj(S / V)
        i_slack = self._k0 + (I * self._w).sum(dim=1)
        loss = (self._Vs * torch.conj(i_slack)).real * g.base_mva + S.real.sum(dim=1) * g.base_mva
        if self._r is not None:                       # effective loss of the task with a request at the substation
            q_sub = (self._Vs * torch.conj(i_slack)).imag * g.base_mva
            loss = loss + self._mu * (q_sub - self._r) ** 2
        vext = torch.cat([V, self._Vs[:, None]], dim=1)
        vm_all = torch.gather(vext, 1, self._e).abs()
        return self._to_orig(vm_all), self._to_orig(loss)

    def _slack_power(self, S: torch.Tensor, V: torch.Tensor):
        """(true losses in MW, reactive power imported at the slack bus in MVAr), sorted rows."""
        g = self.grid
        s_slack = self._Vs * torch.conj(self._k0 + (torch.conj(S / V) * self._w).sum(dim=1))
        return s_slack.real * g.base_mva + S.real.sum(dim=1) * g.base_mva, s_slack.imag * g.base_mva

    # -------------------------------------------------------------------------------------------------- public
    def solve(self, q: torch.Tensor):
        """q (B, 6) MVAr at the inverter buses -> (vm_all (B, n_bus) p.u., loss_mw (B,)). Differentiable in q.

        With a request bound (`set_request`) the second item is the effective loss `loss_mw + mu * (q_sub - r)^2`.
        """
        S = self._injections(q)
        V = _FixedPoint.apply(S, self)
        return self._outputs(S, V)

    def q_sub(self, q: torch.Tensor) -> torch.Tensor:
        """(B,) MVAr reactive power imported from the upstream grid at the slack bus (imaginary part of the slack
        complex power, positive = import). Differentiable in q."""
        S = self._injections(q)
        V = _FixedPoint.apply(S, self)
        return self._to_orig(self._slack_power(S, V)[1])

    @torch.no_grad()
    def parts(self, q: torch.Tensor) -> dict:
        """Terms of the task cost at q, no graph: `loss_mw` (B,) true losses, `q_sub` (B,) MVAr, `r` (B,) request or
        None, `err` = q_sub - r (NaN when no request is bound) and `mu`. Reuses the solution of the last `solve`
        when it was for the same q and injections."""
        S = self._injections(q)
        same = self._V is not None and self._last_S is not None and torch.equal(S, self._last_S)
        V = self._V if same else self._iterate(S)
        loss, q_sub = self._slack_power(S, V)
        o = self._to_orig
        if self._r is None:
            return dict(loss_mw=o(loss), q_sub=o(q_sub), r=None, err=torch.full_like(loss, float("nan")), mu=0.0)
        return dict(loss_mw=o(loss), q_sub=o(q_sub), r=o(self._r), err=o(q_sub - self._r), mu=self._mu)

    def vm_der(self, vm_all: torch.Tensor) -> torch.Tensor:
        """(B, n_bus) -> (B, 6) voltage magnitudes at the inverter buses."""
        return torch.gather(vm_all, 1, self._vd_cols)

    @torch.no_grad()
    def _tangent(self, S: torch.Tensor, V: torch.Tensor):
        """T (B, 6, n) = dV/dq_k and dI (B, 6, n) = d conj(S / V)/dq_k, per MVAr, sorted rows."""
        g = self.grid
        dS_over_V = (1j / g.base_mva) * self._per_row(g.E).to(CDTYPE) / V[:, None, :]
        a = (S / (V * V))[:, None, :]
        T = torch.zeros_like(dS_over_V) if self._T is None else self._T
        for _ in range(FP_MAX_ITER):
            Tn = self._mm(torch.conj(dS_over_V - a * T), g.ZT)
            step = _step(Tn, T)
            T = Tn
            if step < TAN_TOL:
                break
        else:
            raise SolverError("tangent fixed point did not converge")
        dI = torch.conj(dS_over_V - a * T)
        T = self._mm(dI, g.ZT)
        self._T = T
        return T, dI

    def _per_row(self, mats: torch.Tensor) -> torch.Tensor:
        """mats[cfg[b]] for sorted rows, without a copy when one configuration is bound."""
        if len(self._segs) == 1:
            return mats[self._segs[0][0]][None]
        return mats[self._cs]

    @torch.no_grad()
    def linearize(self, q: torch.Tensor) -> dict:
        """Exact first-order model at q (no graph), in the original row order.

        vm_all (B, n_bus), loss_mw (B,), jm (B, n_bus, 6) = d vm_all / dq in p.u. per MVAr, g_loss (B, 6) = d loss / dq
        in MW per MVAr, h_loss (B, 6, 6) = 2 base Re(T^H herm(Y_nn) T), the positive semi-definite part of the loss
        Hessian (the part that ignores the curvature of V(q)); q_sub (B,) MVAr and g_qsub (B, 6) = d q_sub / dq.
        With a request bound, loss_mw, g_loss and h_loss are those of the effective loss: the tracking term adds
        2 mu (q_sub - r) g_qsub to the gradient and its Gauss-Newton curvature 2 mu g_qsub g_qsub^T.
        """
        g = self.grid
        S = self._injections(q)
        V = self._iterate(S)
        T, dI = self._tangent(S, V)
        vm_all, loss = self._outputs(S, V)
        ds_slack = self._Vs[:, None] * torch.conj((dI * self._w[:, None, :]).sum(dim=2))      # d slack power / dq
        g_loss = ds_slack.real * g.base_mva
        g_qsub = ds_slack.imag * g.base_mva
        W = self._mm(T, g.HhT)
        h_loss = 2.0 * g.base_mva * (torch.conj(T) @ W.transpose(1, 2)).real
        h_loss = 0.5 * (h_loss + h_loss.transpose(1, 2))
        q_sub = self._slack_power(S, V)[1]
        if self._r is not None:
            g_loss = g_loss + 2.0 * self._mu * (q_sub - self._r)[:, None] * g_qsub
            h_loss = h_loss + 2.0 * self._mu * g_qsub[:, :, None] * g_qsub[:, None, :]
        vext = torch.cat([V, self._Vs[:, None]], dim=1)
        vsel = torch.gather(vext, 1, self._e)                                        # (B, n_bus)
        text = torch.cat([T, torch.zeros_like(T[:, :, :1])], dim=2)                 # slack column: zero
        tsel = torch.gather(text, 2, self._e[:, None, :].expand(-1, g.n_der, -1))    # (B, 6, n_bus)
        jm = (torch.conj(vsel / vsel.abs())[:, None, :] * tsel).real.transpose(1, 2)
        o = self._to_orig
        return dict(vm_all=vm_all, loss_mw=loss, jm=o(jm), g_loss=o(g_loss), h_loss=o(h_loss), q_sub=o(q_sub),
                    g_qsub=o(g_qsub))

    @torch.no_grad()
    def sens_q(self, q: torch.Tensor) -> torch.Tensor:
        """(B, 6, 6) d|V_der_i| / dq_k in p.u. per MVAr at q (exact tangent, detached)."""
        jm = self.linearize(q)["jm"]
        return torch.gather(jm, 1, self._vd_cols[:, :, None].expand(-1, -1, self.grid.n_der))


# ----------------------------------------------------------------------------------------------------- cost, metrics
def excess(vm_all: torch.Tensor, margin: float = 0.0) -> torch.Tensor:
    """Per bus max(|v - 1| - (0.05 - margin), 0), written with the limits VLO / VHI."""
    return torch.relu((vm_all - V_CENTRE).abs() - (V_HALF - margin))


def cost(vm_all: torch.Tensor, loss_mw: torch.Tensor, margin: float = MARGIN, lam: float = LAM) -> torch.Tensor:
    """(B,) J = loss_MW + lam * sum_i max(|v_i - 1| - (0.05 - margin), 0)^2."""
    return loss_mw + lam * (excess(vm_all, margin) ** 2).sum(dim=1)


def metrics(vm_all: torch.Tensor, loss_mw: torch.Tensor, parts: dict | None = None) -> dict:
    """Per-sample metrics of design section 4, each (B,), over all energised buses (no margin).

    parts = None: `loss_mw` is the true loss (no request bound) and the result is as it always was.
    parts = `PlantBatch.parts(q)` (task with a request at the substation; `loss_mw` is then the effective loss and is
    not used): `loss_kw` comes from the true losses `parts["loss_mw"]`, `q_sub` is added, `q_err` (signed, MVAr) and
    `q_abs_err` are the tracking error, and `j_eval` = true loss + LAM * sum excess^2 + mu * err^2 with
    mu = `parts["mu"]`. If the parts carry no request, the error entries are NaN and j_eval has no tracking term.
    """
    ex = excess(vm_all, 0.0)
    viol = ex > VTOL
    if parts is not None:
        loss_mw = parts["loss_mw"]
    out = dict(loss_kw=1e3 * loss_mw,
               bus_viol=viol.to(RDTYPE).mean(dim=1),
               any_viol=viol.any(dim=1).to(RDTYPE),
               viol_int=ex.sum(dim=1),
               worst=ex.amax(dim=1),
               j_eval=loss_mw + LAM * (ex ** 2).sum(dim=1))
    if parts is not None:
        err = parts["err"]
        out["q_sub"], out["q_err"], out["q_abs_err"] = parts["q_sub"], err, err.abs()
        if parts.get("r") is not None:
            out["j_eval"] = out["j_eval"] + float(parts.get("mu", 0.0)) * err ** 2
    return out
