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
