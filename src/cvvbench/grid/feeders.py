"""Feeder declarations (A1 v2.2 §A3.1, D-017). Port of A7's Phase-3 `g1lib.Feeder` (same rules, same numbers),
driven by configs/feeders/<name>.yaml.

Units: MW / MVAr / p.u. Sensitivities X = d|V|/dQ at the DER buses in p.u. per MVAr.
"""
from __future__ import annotations

import copy
import pathlib
from dataclasses import dataclass, field

import numpy as np
import yaml

from ..data import simbench_io

CONFIG_DIR = pathlib.Path(__file__).resolve().parents[3] / "configs" / "feeders"
FEEDERS = ("case33bw", "mvrural_x2")


def load_decl(name: str) -> dict:
    return yaml.safe_load((CONFIG_DIR / f"{name}.yaml").read_text())


@dataclass
class Feeder:
    name: str
    net: object                      # pandapower net, base topology (all declared sgens present)
    der_buses: list                  # pandapower bus ids of the 6 DER buses, controller order
    der_sgens: list                  # per DER bus: list of sgen indices that form its inverter
    S: np.ndarray                    # inverter rating per DER (MVA)
    v_ref: float
    rho_bar: float
    alpha_bar: float
    ties: list
    decl: dict = field(repr=False, default_factory=dict)

    # ---- Q limit, A1 §A3.1 (R3, S-9): Q_max,i(t) = min(k S_i, sqrt(S_i^2 - p_i(t)^2)) ----
    def qmax(self, p_der: np.ndarray) -> np.ndarray:
        k = self.decl["q_limit"]["k_s"]
        head = np.sqrt(np.maximum(self.S**2 - np.asarray(p_der)**2, 0.0))
        return np.minimum(k * self.S, head)

    def qmax_static(self) -> np.ndarray:
        """G1's constant 0.44 S (A7); used only where A1 says so (G-screen G1)."""
        return self.decl["q_limit"]["k_s"] * self.S

    # ---- configurations ----
    def apply_config(self, cfg) -> object:
        """cfg = None (base) or dict(open_lines=[...], close=[[kind, idx], ...]); returns a new net."""
        net = copy.deepcopy(self.net)
        if cfg is None:
            return net
        for ln in cfg["open_lines"]:
            net.line.at[ln, "in_service"] = False
        for kind, i in cfg["close"]:
            if kind == "line":
                net.line.at[i, "in_service"] = True
            elif kind == "switch":
                net.switch.at[i, "closed"] = True
            else:
                raise ValueError(f"unknown element kind {kind!r}")
        return net


def build(name: str) -> Feeder:
    d = load_decl(name)
    if name == "case33bw":
        import pandapower as pp
        import pandapower.networks as pn
        net = pn.case33bw()
        pv = d["pv"]
        for b in pv["buses"]:
            pp.create_sgen(net, b, p_mw=pv["p_mw"], q_mvar=0.0, sn_mva=pv["s_over_p"] * pv["p_mw"], type="PV")
        der_buses = list(pv["buses"])
        der_sgens = [[i] for i in range(len(der_buses))]
        S = np.full(len(der_buses), pv["s_over_p"] * pv["p_mw"])
        ties = [tuple(t) for t in d["ties"]]
    elif name == "mvrural_x2":
        r = simbench_io.mv_rural(); net = r["net"]
        s = d["pv"]["scale"]
        sn = net.sgen.sn_mva.values * np.where(r["pv"], s, 1.0)
        net.sgen["sn_mva"] = sn
        der_buses = list(d["der_buses"])
        der_sgens = [net.sgen.index[(net.sgen.bus == b) & r["pv"]].tolist() for b in der_buses]
        # A7: S_i = 1.1 x scaled PV rating; the SimBench sn_mva of a PV sgen equals its rating, Q limit uses 0.44 * 1.1 * sum(sn)
        S = np.array([d["pv"]["s_over_p"] * sn[ix].sum() for ix in der_sgens])
        ties = [("switch", int(i)) for i in net.switch.index[~net.switch.closed]]
    else:
        raise KeyError(name)
    c = d["controller"]
    return Feeder(name=name, net=net, der_buses=der_buses, der_sgens=der_sgens, S=S, v_ref=float(d["v_ref"]),
                  rho_bar=float(c["rho_bar"]), alpha_bar=float(c["alpha_bar"]), ties=ties, decl=d)
