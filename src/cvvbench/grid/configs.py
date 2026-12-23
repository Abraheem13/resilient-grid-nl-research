"""Frozen regime configuration sets (A1 §A4.2; A7 G1), read from configs/feeders/<feeder>_configs.yaml.

Order is fixed: index 0 = base, then family (ii) in file order, then family (iii) in file order. Index lists are the
only thing stored; the networks are built at run time.
"""
from __future__ import annotations

from dataclasses import dataclass

import yaml

from .feeders import CONFIG_DIR, load_decl


@dataclass(frozen=True)
class Config:
    index: int
    family: str          # 'base' | 'ii' | 'iii'
    label: str
    spec: dict | None    # None for base

    @property
    def key(self):
        if self.spec is None:
            return ("base",)
        return (tuple(self.spec["open_lines"]), tuple(tuple(c) for c in self.spec["close"]))


def load(feeder: str) -> list[Config]:
    d = load_decl(feeder)
    doc = yaml.safe_load((CONFIG_DIR / d["configs"]).read_text())
    out = [Config(0, "base", "base", None)]
    for lab, spec in doc["family_ii"].items():
        out.append(Config(len(out), "ii", lab, spec))
    for j, spec in enumerate(doc["family_iii"]):
        out.append(Config(len(out), "iii", f"f{spec['open_lines'][0]}_{spec['close'][0][0][0]}{spec['close'][0][1]}", spec))
    return out


def event_admissible(feeder: str) -> list[Config]:
    """Family-(iii) configurations that may carry a fault event (excludes the declared out-of-hull ones, R5)."""
    d = load_decl(feeder)
    excl = {(tuple(e["open_lines"]), tuple(tuple(c) for c in e["close"])) for e in d.get("events_exclude", [])}
    return [c for c in load(feeder) if c.family == "iii" and c.key not in excl]


def restored_ders(F, cfg: Config) -> tuple:
    """DER indices (controller order) on buses re-energised by the restoration switching of a family-(iii)
    configuration: the buses cut off from the slack when the faulted line(s) open in the base topology, before the
    tie closes. Port of A5's G2 rule (a5p3/code/run_g2b.py line 9, `island_inv`: DERs downstream of the faulted line
    in the base tree), written for any radial feeder (D-020 item 2)."""
    if cfg.family != "iii":
        return ()
    import networkx as nx
    import pandapower.topology as top
    net = F.apply_config(None)
    for ln in cfg.spec["open_lines"]:
        net.line.at[ln, "in_service"] = False
    g = top.create_nxgraph(net, respect_switches=True, include_trafos=True, multi=False)
    live = set()
    for b in net.ext_grid.bus.values:
        live |= nx.node_connected_component(g, int(b))
    return tuple(i for i, b in enumerate(F.der_buses) if int(b) not in live)


def de_energising(feeder: str) -> list:
    """D-023 P-14: every declared configuration that leaves an in-service bus without a path to the slack, as
    (index, label, [bus ids]). Topology only (pandapower graph); [] on both frozen feeders."""
    import networkx as nx
    import pandapower.topology as top
    from .feeders import build
    F = build(feeder)
    out = []
    for c in load(feeder):
        net = F.apply_config(c.spec)
        g = top.create_nxgraph(net, respect_switches=True, include_trafos=True, multi=False)
        live = set()
        for b in net.ext_grid.bus.values:
            live |= nx.node_connected_component(g, int(b))
        dead = [int(b) for b in net.bus.index if bool(net.bus.at[b, "in_service"]) and int(b) not in live]
        if dead:
            out.append((c.index, c.label, dead))
    return out
