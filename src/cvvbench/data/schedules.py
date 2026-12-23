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

import dataclasses
from dataclasses import dataclass, field

import numpy as np

from ..grid import configs as gcfg
from . import exo, seeds, simbench_io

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
    scale_counts: bool = True        # counts scale with days/366 (A7 C5); TP episodes use fixed counts (D-022)
    event_cfg_rule: str = "uniform"  # 'uniform' per event | 'permutation' (TP: a random permutation over the onsets)
    placement: str = "year"          # 'year' (profile day = episode day) | 'tp' (s_k = 112 k + U{0..111}) | 'free'
    mixture_visits: bool = False     # 33-i: J_mix visits (A6_tuning_schedules.md §2, D-022 item 2)


CELLS = {
    "33-i": CellSpec("33-i", "case33bw", "i", mixture_visits=True),
    "33-ii": CellSpec("33-ii", "case33bw", "ii"),
    "33-iii": CellSpec("33-iii", "case33bw", "iii"),
    "MV-mix": CellSpec("MV-mix", "mvrural_x2", "mix"),
    # D-022 / A6_tuning_schedules.md §1: TP episodes (draws 1000-1002), 30 days, fixed counts, every (iii) config once
    # (case33bw: 28; MV: the first 32 of a permutation of the 87 admissible ones), placement s_k = 112 k + U{0..111}.
    "TP-1": CellSpec("TP-1", "case33bw", "mix", days=30, days_per_config=3, lambda_ev=28, scale_counts=False,
                     event_cfg_rule="permutation", placement="tp"),
    "TP-2": CellSpec("TP-2", "mvrural_x2", "mix", days=30, days_per_config=2, lambda_ev=32, scale_counts=False,
                     event_cfg_rule="permutation", placement="tp"),
    # D-022 item 3: dedicated recording key; base topology; the 36 recorded days are chosen in runner/offline.py
    "REC": CellSpec("REC", "*", "i"),
}
ST_DRAW = 1003                    # D-022 item 4: sparse-density check S-T, one 90-day episode per feeder
TP_DRAWS = (1000, 1001, 1002)


def cell_spec(cell: str, feeder: str | None = None, draw: int | None = None) -> CellSpec:
    """The schedule spec of a run. 'REC' takes the run's feeder. TP-n on draw 1003 is the S-T episode: 90 days,
    events at 12 per year (3) and switching scaled from the evaluation rule (24 days per configuration per year),
    uniform configurations, placement 'free' (start day = first integer U{0..276}; reading RL-10)."""
    cs = CELLS[cell]
    if cell == "REC":
        if feeder is None:
            raise ValueError("REC needs the feeder")
        return dataclasses.replace(cs, feeder=feeder)
    if cell in ("TP-1", "TP-2") and draw == ST_DRAW:
        return dataclasses.replace(cs, days=90, days_per_config=24, lambda_ev=12, scale_counts=True,
                                   event_cfg_rule="uniform", placement="free")
    return cs


@dataclass
class Schedule:
    spec: CellSpec
    draw: int
    config: np.ndarray                       # int16 per tick: configuration index (0 = base), configs.load() order
    entries: list = field(default_factory=list)   # dicts: t, end, cfg, family, kind ('switch'|'event'|'mix_visit'), first
    profile_start: int = 0                   # profile day of episode day 0 (TP placement; 0 for the year cells)
    visits: list = field(default_factory=list)    # 33-i mixture visits: dicts day, t0, r1, r2, u, L_fac, P_fac
    log: list = field(default_factory=list)       # e.g. blocks without a visit after 100 redraws (D-022 item 2)

    def window_tags(self) -> list:
        return [dict(e) for e in self.entries]


def _scaled(spec: CellSpec):
    """Counts scale with the episode length (A7 C5)."""
    if not spec.scale_counts:
        return spec.days_per_config, spec.lambda_ev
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
        if spec.event_cfg_rule == "uniform":
            events.append((t, cfgs_iii[int(rng.integers(len(cfgs_iii)))]))
        else:
            events.append((t, None))
    if spec.event_cfg_rule == "permutation":         # D-022 / A6 §1.3: drawn after the onsets, assigned in time order
        if n_ev > len(cfgs_iii):
            raise ValueError("more events than admissible configurations")
        perm = rng.permutation(len(cfgs_iii))
        events = [(t, cfgs_iii[int(perm[i])]) for i, (t, _) in enumerate(sorted(events, key=lambda e: e[0]))]
    elif spec.event_cfg_rule != "uniform":
        raise ValueError(spec.event_cfg_rule)
    seen = set()
    for t, c in sorted(events, key=lambda e: e[0]):
        config[t:t + spec.D_r] = c.index
        entries.append(dict(t=t, end=t + spec.D_r, cfg=c.index, label=c.label, family="iii", kind="event", first=c.index not in seen))
        seen.add(c.index)


MIX = dict(blocks=52, block_days=7, t0=(540, 781), length=240, u=(0.25, 0.75), pv_min=0.05, max_redraw=100, mask=360)


def _mixture_visits(rng, n_days):
    """A6_tuning_schedules.md §2 with D-022 item 2: one 4-h visit per 7-day block, drawn from the 33-i schedule stream
    (d, t0, (r1, r2), u, in this order); redrawn if the segment's mean PV multiplier < 0.05 or a rescaled tick's PV
    multiplier > 1; after 100 redraws the block has no visit (logged). Loads (P and Q) are scaled by L*/mean(lm) and
    the PV shape by P*/mean(pm) over the segment, before OU and the PV clip; base topology."""
    from ..grid import regimes
    lm, pm = simbench_io.aggregate_shapes()
    regimes.check_frozen()                               # D-023 RL-11: fail closed if the rebuild differs
    cen, _ = regimes.centroids()
    visits, log = [], []
    for b in range(MIX["blocks"]):
        if 7 * b + 6 >= n_days:
            break
        for _ in range(MIX["max_redraw"]):
            d = 7 * b + int(rng.integers(0, 7)); t0 = int(rng.integers(*MIX["t0"]))
            r1, r2 = (int(x) for x in rng.choice(len(cen), 2, replace=False)); u = float(rng.uniform(*MIX["u"]))
            t = d * DAY + t0
            L = exo.interp15(lm[:, None], t, MIX["length"])[:, 0]; P = exo.interp15(pm[:, None], t, MIX["length"])[:, 0]
            Ls, Ps = u * cen[r1] + (1 - u) * cen[r2]
            if P.mean() < MIX["pv_min"] or np.any(P * (Ps / P.mean()) > 1.0):
                continue
            visits.append(dict(day=d, t0=t0, t=t, r1=r1, r2=r2, u=u, L_fac=float(Ls / L.mean()), P_fac=float(Ps / P.mean())))
            break
        else:
            log.append(dict(block=b, event="no visit after 100 redraws"))
    return visits, log


def generate(cell: str, draw: int, spec: CellSpec | None = None) -> Schedule:
    spec = spec or CELLS[cell]
    if spec.feeder == "*":
        raise ValueError("REC needs cell_spec(cell, feeder)")
    rng = seeds.schedule_rng(spec.feeder, spec.cell, draw)
    n_days = spec.days; n_min = n_days * DAY
    start = 0
    if spec.placement == "tp":                       # A6 §1.2: the first integer of the stream
        k = draw - seeds.TUNING_DRAW_MIN
        if not 0 <= k <= 2:
            raise ValueError("TP placement is for draws 1000-1002")
        start = 112 * k + int(rng.integers(0, 112))
    elif spec.placement == "free":
        start = int(rng.integers(0, YEAR_DAYS - n_days + 1))
    elif spec.placement != "year":
        raise ValueError(spec.placement)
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
    visits, log = ([], [])
    if spec.mixture_visits:
        visits, log = _mixture_visits(rng, n_days)
        for v in visits:
            entries.append(dict(t=v["t"], end=v["t"] + MIX["length"], cfg=0, label=f"mix{v['r1']}{v['r2']}", family="i",
                                kind="mix_visit", first=True, mask_end=v["t"] + MIX["mask"]))
    entries.sort(key=lambda e: e["t"])
    return Schedule(spec=spec, draw=draw, config=config, entries=entries, profile_start=start, visits=visits, log=log)
