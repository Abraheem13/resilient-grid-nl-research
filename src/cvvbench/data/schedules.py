"""Schedule draws (A1 §A4.3 with FR Gate 3 / A7 C1, C2, C5 'text as given'). One schedule per (feeder, cell, draw),
from the draw's schedule stream; shared by every seed and arm of the draw.

33-ii  switching: each family-(ii) configuration is assigned to `days_per_config` (24) days, drawn without replacement
       (5 x 24 = 120 switch days); on its day the network switches from base to T_k at 06:00 and back at 24:00. The W = 2 h
       window starts at 06:00. Every entry is tagged first-occurrence or repeat.
33-iii events (A7 C1, text as given): exactly lambda_ev events per draw-year (fixed count); onset minutes drawn uniformly
       without replacement from the 527,040 minutes of the year (366 days, 2016 profile year; I-053/I-058); an onset whose interval [t, t + max(W, D_r)] overlaps an
       earlier event's interval is redrawn; an onset whose interval passes the last minute of the episode is redrawn
       (D-020 item 3; switch CellSpec.event_end_rule). Faulted configuration uniform over the admissible (iii) set; restoration
       configuration active for D_r (2 h), then base.
MV-mix (A7 C2, text as given): (ii) switching as above over its 7 configurations (7 x 24 = 168 switch days, without
       replacement); (iii) onsets drawn only from minutes of non-switch days (198 days = 366 - 168), no fault on a switch day;
       everything else is family-(i) background, tagged as such. 87 admissible (iii) configurations (2 dropped, R5).
       Ladder step (iii) (6-month MV-mix; A7 C5): event and switch counts scale with the episode.
33-i   base topology all year (family (i) = recurring load/PV regimes of the real profiles).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ..grid import configs as gcfg
from . import seeds

DAY = 1440
YEAR_DAYS = 366                 # 2016 profile year: 35,136 quarter-hours = 366 x 96 (I-053, I-058)
MIN_YEAR = YEAR_DAYS * DAY      # 527,040


@dataclass(frozen=True)
class CellSpec:
    cell: str
    feeder: str
    kind: str                     # 'i' | 'ii' | 'iii' | 'mix'
    days: int = YEAR_DAYS
    days_per_config: int = 24     # (ii)
    switch_on: int = 6 * 60       # (ii) 06:00
    switch_off: int = 24 * 60     # (ii) 24:00
    lambda_ev: int = 12           # (iii) events per draw-year (D-019 item 4: 12 in MV-mix)
    D_r: int = 120                # minutes
    W: int = 120                  # minutes
    event_end_rule: str = "redraw"   # D-020 item 3: 'redraw' (ruled) | 'truncate' (not ruled; kept for a sensitivity run only)


CELLS = {
    "33-i": CellSpec("33-i", "case33bw", "i"),
    "33-ii": CellSpec("33-ii", "case33bw", "ii"),
    "33-iii": CellSpec("33-iii", "case33bw", "iii"),
    "MV-mix": CellSpec("MV-mix", "mvrural_x2", "mix"),
}


@dataclass
class Schedule:
    spec: CellSpec
    draw: int
    config: np.ndarray                       # int16 per tick: configuration index (0 = base), configs.load() order
    entries: list = field(default_factory=list)   # dicts: t, end, cfg, family, kind ('switch'|'event'), first (bool)

    def window_tags(self) -> list:
        return [dict(e) for e in self.entries]


def _scaled(spec: CellSpec):
    """Counts scale with the episode length (A7 C5)."""
    f = spec.days / YEAR_DAYS
    return max(1, int(round(spec.days_per_config * f))), max(1, int(round(spec.lambda_ev * f)))


def _switching(spec, rng, cfgs_ii, config, entries, n_days):
    dpc, _ = _scaled(spec)
    n_sw = dpc * len(cfgs_ii)
    if n_sw > n_days:
        raise ValueError("more switch days than days")
    days = rng.choice(n_days, size=n_sw, replace=False)
    assign = np.repeat(np.arange(len(cfgs_ii)), dpc)
    rng.shuffle(assign)
    order = np.argsort(days, kind="stable")
    seen = set()
    for j in order:
        d, c = int(days[j]), cfgs_ii[int(assign[j])]
        t0, t1 = d * DAY + spec.switch_on, d * DAY + spec.switch_off
        config[t0:t1] = c.index
        entries.append(dict(t=t0, end=t1, cfg=c.index, label=c.label, family="ii", kind="switch", first=c.index not in seen))
        seen.add(c.index)
    return set(int(d) for d in days)


def _events(spec, rng, cfgs_iii, config, entries, n_min, allowed_days=None):
    if spec.event_end_rule not in ("redraw", "truncate"):
        raise ValueError(f"event_end_rule {spec.event_end_rule!r}")
    _, n_ev = _scaled(spec)
    span = max(spec.W, spec.D_r)
    if allowed_days is None:
        pool = np.arange(n_min)
    else:
        pool = np.concatenate([np.arange(d * DAY, (d + 1) * DAY) for d in sorted(allowed_days)])
    taken = []                                   # intervals [t, t + span)
    used = set()
    events = []
    while len(events) < n_ev:
        t = int(pool[rng.integers(len(pool))])
        if t in used:
            continue                             # without replacement
        used.add(t)
        if t + span > n_min and spec.event_end_rule == "redraw":
            continue                             # interval would leave the episode: redrawn (D-020 item 3)
        if any(t < b and a < t + span for a, b in taken):
            continue                             # overlaps an earlier event's interval: redrawn (A7 C1)
        taken.append((t, t + span))
        c = cfgs_iii[int(rng.integers(len(cfgs_iii)))]
        events.append((t, c))
    seen = set()
    for t, c in sorted(events, key=lambda e: e[0]):
        config[t:t + spec.D_r] = c.index
        entries.append(dict(t=t, end=t + spec.D_r, cfg=c.index, label=c.label, family="iii", kind="event", first=c.index not in seen))
        seen.add(c.index)


def generate(cell: str, draw: int, spec: CellSpec | None = None) -> Schedule:
    spec = spec or CELLS[cell]
    rng = seeds.schedule_rng(spec.feeder, spec.cell, draw)
    n_days = spec.days; n_min = n_days * DAY
    config = np.zeros(n_min, dtype=np.int16)
    entries: list = []
    allc = gcfg.load(spec.feeder)
    ii = [c for c in allc if c.family == "ii"]
    iii = gcfg.event_admissible(spec.feeder)
    if spec.kind == "ii":
        _switching(spec, rng, ii, config, entries, n_days)
    elif spec.kind == "iii":
        _events(spec, rng, iii, config, entries, n_min)
    elif spec.kind == "mix":
        sw_days = _switching(spec, rng, ii, config, entries, n_days)
        _events(spec, rng, iii, config, entries, n_min, allowed_days=set(range(n_days)) - sw_days)
    elif spec.kind != "i":
        raise ValueError(spec.kind)
    entries.sort(key=lambda e: e["t"])
    return Schedule(spec=spec, draw=draw, config=config, entries=entries)
