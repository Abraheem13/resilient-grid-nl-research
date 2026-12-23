"""AC truth plant: fixed-point Z-bus solver on pandapower's Ybus, exact sensitivities from the polar Jacobian.

Port of A7's Phase-3 `g1lib.ACFP` (validated against pandapower NR to <= 1e-10 p.u.). Changes:
- `sens_q` uses broadcast diagonal products (A8 cut 4; same algebra, <= 3.3e-14 relative); `sens_q_reference` keeps
  A7's dense form for the test suite;
- the solver tolerance and iteration cap follow A8 §3 (tol 1e-10, raise on non-convergence, no silent fallback);
- `balance_residual` is the per-tick runtime guard (A8 §3).
"""
from __future__ import annotations

import numpy as np


class SolverError(RuntimeError):
    pass


class ACPlant:
    def __init__(self, net, der_buses, tol: float = 1e-10, max_iter: int = 200):
        import pandapower as pp
        pp.runpp(net, tolerance_mva=1e-10, max_iteration=50)           # builds the internal ppc / Ybus
        I = net._ppc["internal"]
        self.base = float(I["baseMVA"])
        Y = I["Ybus"].toarray()
        n = Y.shape[0]
        ref = I["ref"]
        if len(ref) != 1:
            raise ValueError("exactly one slack bus expected")
        self.ref = int(ref[0])
        self.nr = np.array([i for i in range(n) if i != self.ref])
        self.n = n
        self.Y = Y
        self.Vs = complex(I["V"][self.ref])
        Ynn = Y[np.ix_(self.nr, self.nr)]
        Yns = Y[self.nr, self.ref]
        self.Z = np.linalg.inv(Ynn)
        self.Vnl = -self.Z @ (Yns * self.Vs)
        lk = net._pd2ppc_lookups["bus"]
        pos = {int(b): k for k, b in enumerate(self.nr)}
        self._pos, self._lk = pos, lk
        self.lbus = np.array([pos[int(lk[b])] for b in net.load.bus.values], dtype=int)
        self.gbus = np.array([pos[int(lk[b])] for b in net.sgen.bus.values], dtype=int)
        self.inload = net.load.in_service.values.astype(float)
        self.insg = net.sgen.in_service.values.astype(float)
        self.dbus = np.array([pos[int(lk[b])] for b in der_buses], dtype=int)
        # D-023 P-14: energised buses = in-service pandapower buses connected to the slack. The internal ppc also holds
        # auxiliary buses (open line switches, MV-rural: 101 internal vs 97 real); they are NOT buses of the feeder.
        import networkx as nx
        import pandapower.topology as top
        g = top.create_nxgraph(net, respect_switches=True, include_trafos=True, multi=False)
        live = set()
        for b in net.ext_grid.bus.values:
            live |= nx.node_connected_component(g, int(b))
        self.bus_ids = np.array([int(b) for b in net.bus.index if bool(net.bus.at[b, "in_service"]) and int(b) in live])
        self.ebus = np.array([int(lk[b]) for b in self.bus_ids], dtype=int)      # index into full_V
        self.n_energised = len(self.ebus)
        self.n_bus_declared = int(len(net.bus))
        self.n_der = len(der_buses)
        self.tol, self.max_iter = tol, max_iter
        self.net = net

    # ---------- injections ----------
    def S_from(self, Lp, Lq, Gp, Gq=None, q_der=None) -> np.ndarray:
        """Complex nodal injection (p.u.) at non-slack buses. q_der (MVAr) is added at the DER buses."""
        S = np.zeros(len(self.nr), complex)
        np.add.at(S, self.lbus, -(np.asarray(Lp) + 1j * np.asarray(Lq)) * self.inload / self.base)
        G = np.asarray(Gp) + (0.0 if Gq is None else 1j * np.asarray(Gq))
        np.add.at(S, self.gbus, G * self.insg / self.base)
        if q_der is not None:
            np.add.at(S, self.dbus, 1j * np.asarray(q_der) / self.base)
        return S

    # ---------- solver ----------
    def solve(self, S, V0=None) -> np.ndarray:
        V = self.Vnl.copy() if V0 is None else V0
        for _ in range(self.max_iter):
            Vn = self.Vnl + self.Z @ np.conj(S / V)
            if np.max(np.abs(Vn - V)) < self.tol:
                return Vn
            V = Vn
        raise SolverError("fixed point did not converge")

    def solve_batch(self, S: np.ndarray, V0=None) -> np.ndarray:
        """Columns of S are independent cases (A8 cut 5, seed batching). Same fixed point, matrix right-hand side."""
        V = np.repeat(self.Vnl[:, None], S.shape[1], 1) if V0 is None else V0
        for _ in range(self.max_iter):
            Vn = self.Vnl[:, None] + self.Z @ np.conj(S / V)
            if np.max(np.abs(Vn - V)) < self.tol:
                return Vn
            V = Vn
        raise SolverError("fixed point (batch) did not converge")

    def full_V(self, Vn) -> np.ndarray:
        V = np.empty(self.n, complex); V[self.nr] = Vn; V[self.ref] = self.Vs
        return V

    def vm_energised(self, Vn) -> np.ndarray:
        """|V| at every energised bus of the feeder (pandapower bus order), p.u."""
        return np.abs(self.full_V(Vn))[self.ebus]

    def vm_der(self, Vn) -> np.ndarray:
        return np.abs(Vn[self.dbus])

    def balance_residual(self, Vn, S) -> float:
        """max |S - V conj(Y V)| over non-slack buses (p.u.); runtime guard <= 1e-8 (A8 §3)."""
        V = self.full_V(Vn)
        return float(np.max(np.abs(S - (V * np.conj(self.Y @ V))[self.nr])))

    # ---------- exact sensitivities ----------
    def _jac(self, Vn):
        V = self.full_V(Vn); Y = self.Y
        I = Y @ V
        Vu = V / np.abs(V)
        dS_dVm = V[:, None] * np.conj(Y * Vu[None, :])
        dS_dVm[np.diag_indices(self.n)] += np.conj(I) * Vu
        dS_dVa = 1j * V[:, None] * np.conj(-Y * V[None, :])
        dS_dVa[np.diag_indices(self.n)] += 1j * V * np.conj(I)
        nr = self.nr
        A = dS_dVa[np.ix_(nr, nr)]; B = dS_dVm[np.ix_(nr, nr)]
        return np.block([[A.real, B.real], [A.imag, B.imag]])

    def sens(self, Vn, which: str = "q") -> np.ndarray:
        """d|V_der| / d(Q or P)_der in p.u. per MVAr (or per MW); n_der x n_der."""
        J = self._jac(Vn); m = len(self.nr)
        rhs = np.zeros((2 * m, self.n_der))
        row = (m if which == "q" else 0) + self.dbus
        rhs[row, np.arange(self.n_der)] = 1.0 / self.base
        return np.linalg.solve(J, rhs)[m:][self.dbus, :]

    def sens_q(self, Vn) -> np.ndarray:
        return self.sens(Vn, "q")

    def sens_q_reference(self, Vn) -> np.ndarray:
        """A7's dense formulation, kept unchanged as the test reference."""
        V = self.full_V(Vn)
        Ibus = self.Y @ V; dV = np.diag(V); dVn = np.diag(V / np.abs(V))
        dS_dVm = dV @ np.conj(self.Y @ dVn) + np.conj(np.diag(Ibus)) @ dVn
        dS_dVa = 1j * dV @ np.conj(np.diag(Ibus) - self.Y @ dV)
        nr = self.nr
        J = np.block([[dS_dVa[np.ix_(nr, nr)].real, dS_dVm[np.ix_(nr, nr)].real],
                      [dS_dVa[np.ix_(nr, nr)].imag, dS_dVm[np.ix_(nr, nr)].imag]])
        m = len(nr); rhs = np.zeros((2 * m, self.n_der))
        for c, b in enumerate(self.dbus):
            rhs[m + b, c] = 1.0 / self.base
        return np.linalg.solve(J, rhs)[m:][self.dbus, :]
