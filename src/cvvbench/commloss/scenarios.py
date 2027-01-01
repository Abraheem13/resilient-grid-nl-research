"""Profiles, data split, link process and sample generator (docs/COMMLOSS_DESIGN.md sections 2, 3, 5 and 6).

Time. Tick = 1 min; minute `t` of the profile year (366 days, 527,040 minutes); command instant `k = t // T_C`.

Split. Week `w = day // 7`; `w % 5 == 3` validation, `w % 5 == 4` test, otherwise training. A "block" is a maximal run
of consecutive days of one split (training: 21 days, the last one 16; validation and test: 7 days).

TEST GUARD. Every public entry point that could touch a test week (`Profiles.at`, `Table.build`, `draw`, `stream`)
raises `PermissionError` unless `allow_test=True` is passed explicitly. Nothing in this file passes it.

No cross-split reads:
  * the multiplicative OU noise is generated per block from its own seed, with a stationary start, so no noise value
    of one split depends on a random number of another split;
  * the 15-min profile is interpolated to 1 min inside a block only: in the last 14 minutes of a block the next
    15-min value belongs to another split, so the last value of the block is held instead (around midnight);
  * `draw` takes the command an inverter holds from the same block as the sampled minute (see `draw`).

Profiles (as `cvvbench.data.exo`): SimBench 2016 aggregate shapes, linear interpolation to 1 min; every load is
multiplied by (1 + e), e an OU process with SD 3 % and time constant 15 min; every PV unit by (1 + e), SD 10 %, time
constant 5 min; PV power = rating * pv_scale * clip(shape * (1 + e), 0, 1.1), i.e. clipped to [0, S].

Random numbers: `numpy.random.SeedSequence(COMMLOSS_ROOT, spawn_key=...)`; keys starting with 1 are the profile
noise (1, seed, stream, block), keys starting with 2 are handed out by `make_gen`, (3, seed) is the request stream.

Tasks. `Task("loss")` is the default everywhere and leaves every result as it was. `Task("pcc0")` and
`Task("pccreq")` add a reactive-power request at the substation (see `Task`, `request`, `bind`).
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import pathlib
import time
from collections import OrderedDict
from dataclasses import dataclass, fields
from typing import Callable, Iterable, Sequence

import numpy as np
import torch
from scipy.signal import lfilter

from . import COMMLOSS_ROOT, FEEDERS, LAM, MARGIN, T_C, VHI, VLO
from . import central as _central
from . import plant as _plant
from .plant import CDTYPE, RDTYPE, Grid

DAY = 1440
YEAR_DAYS = 366
WEEK_MIN = 7 * DAY
N_MIN = YEAR_DAYS * DAY
N_INST = N_MIN // T_C
SPLITS = ("train", "val", "test")
OU_LOAD = (0.03, 15.0)          # SD, time constant in minutes
OU_PV = (0.10, 5.0)
CACHE_ENV = "CVVBENCH_COMMLOSS_CACHE"
_KEY_PROFILE, _KEY_USER, _KEY_REQUEST = 1, 2, 3
_STREAM_LOAD, _STREAM_PV = 0, 1


# ------------------------------------------------------------------------------------------------------------ split
def split_of_day(day: int) -> str:
    """"train" | "val" | "test" for a day 0..365 of the profile year, by week."""
    day = int(day)
    if not 0 <= day < YEAR_DAYS:
        raise ValueError(f"day {day} is outside the profile year (0..{YEAR_DAYS - 1})")
    r = (day // 7) % 5
    return "val" if r == 3 else "test" if r == 4 else "train"


def _guard(splits: Iterable[str], allow_test: bool) -> None:
    splits = tuple(splits)
    bad = [s for s in splits if s not in SPLITS]
    if bad:
        raise ValueError(f"unknown split {bad[0]!r}")
    if "test" in splits and allow_test is not True:
        raise PermissionError("test weeks are reserved for the confirmatory run: pass allow_test=True explicitly "
                              "(only scripts/commloss_run.py --confirm may do so)")


@dataclass(frozen=True)
class Block:
    index: int
    split: str
    day_lo: int
    day_hi: int          # exclusive

    @property
    def m_lo(self) -> int:
        return self.day_lo * DAY

    @property
    def m_hi(self) -> int:
        return self.day_hi * DAY


def _make_blocks() -> tuple:
    out, lo = [], 0
    for day in range(1, YEAR_DAYS + 1):
        if day == YEAR_DAYS or split_of_day(day) != split_of_day(lo):
            out.append(Block(len(out), split_of_day(lo), lo, day)); lo = day
    return tuple(out)


BLOCKS = _make_blocks()
_BLOCK_OF_DAY = np.concatenate([np.full(b.day_hi - b.day_lo, b.index) for b in BLOCKS])
_SPLIT_ID_OF_DAY = np.array([SPLITS.index(split_of_day(d)) for d in range(YEAR_DAYS)])


def blocks(split: str | None = None) -> tuple:
    """All blocks of the year, or those of one split."""
    return BLOCKS if split is None else tuple(b for b in BLOCKS if b.split == split)


def days_of(split: str) -> np.ndarray:
    return np.nonzero(_SPLIT_ID_OF_DAY == SPLITS.index(split))[0]


def weeks_of(split: str) -> np.ndarray:
    """Whole weeks (7 days) of a split, as week indices."""
    return np.array([w for w in range(YEAR_DAYS // 7) if split_of_day(7 * w) == split])


def _splits_of_minutes(t: np.ndarray) -> set:
    t = np.asarray(t)
    if t.size and (t.min() < 0 or t.max() >= N_MIN):
        raise ValueError("minute outside the profile year")
    return {SPLITS[i] for i in np.unique(_SPLIT_ID_OF_DAY[t // DAY])}


# ---------------------------------------------------------------------------------------------------------- randoms
def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(COMMLOSS_ROOT, spawn_key=tuple(int(k) for k in key)))


def make_gen(*key: int) -> np.random.Generator:
    """A generator of this sub-package's seed tree for callers (`draw`, `link_chain`): spawn key (2, *key)."""
    return _rng(_KEY_USER, *key)


def _as_gen(gen) -> np.random.Generator:
    """numpy Generator | torch.Generator | int -> numpy Generator (a torch generator is advanced by one draw)."""
    if isinstance(gen, np.random.Generator):
        return gen
    if isinstance(gen, torch.Generator):
        return make_gen(int(torch.randint(0, 2**62, (1,), generator=gen).item()))
    if isinstance(gen, (int, np.integer)):
        return make_gen(int(gen))
    raise TypeError(f"gen must be a numpy Generator, a torch Generator or an int, got {type(gen).__name__}")


def _ou(rng: np.random.Generator, n: int, m: int, sd: float, tau: float) -> np.ndarray:
    """n steps of x_t = a x_{t-1} + sd sqrt(1 - a^2) e_t from the stationary law (same model as data.exo)."""
    a = np.exp(-1.0 / tau)
    e = rng.standard_normal((n, m)) * (sd * np.sqrt(1 - a * a))
    x_prev = rng.standard_normal(m) * sd
    y, _ = lfilter([1.0], [1.0, -a], e, axis=0, zi=(a * x_prev)[None, :])
    return y


# --------------------------------------------------------------------------------------------------------- profiles
class Profiles:
    """Load multipliers (per load) and PV output as a share of the rating (per inverter), per minute, by block."""

    def __init__(self, seed: int, n_load: int, n_pv: int, pv_cap: float):
        self.seed, self.n_load, self.n_pv, self.pv_cap = int(seed), int(n_load), int(n_pv), float(pv_cap)
        self._blocks: dict = {}

    @staticmethod
    def shapes():
        from ..data import simbench_io
        return simbench_io.aggregate_shapes()

    def _block(self, b: Block):
        if b.index not in self._blocks:
            Ls, Ps = self.shapes()
            k = np.arange(b.m_lo, b.m_hi)
            i = k // 15
            f = (k % 15) / 15.0
            i_next = np.minimum(i + 1, b.m_hi // 15 - 1)                  # hold the last value of the block
            L = Ls[i] * (1 - f) + Ls[i_next] * f
            P = Ps[i] * (1 - f) + Ps[i_next] * f
            eL = _ou(_rng(_KEY_PROFILE, self.seed, _STREAM_LOAD, b.index), len(k), self.n_load, *OU_LOAD)
            eP = _ou(_rng(_KEY_PROFILE, self.seed, _STREAM_PV, b.index), len(k), self.n_pv, *OU_PV)
            lm = L[:, None] * (1.0 + eL)
            pu = np.clip(P[:, None] * (1.0 + eP), 0.0, self.pv_cap)
            lm.setflags(write=False); pu.setflags(write=False)
            self._blocks[b.index] = (lm, pu)
        return self._blocks[b.index]

    def at(self, t, allow_test: bool = False):
        """(load_mult (N, n_load), pv_unit (N, n_pv)) at minutes t (N,) of the year."""
        t = np.asarray(t, dtype=np.int64).ravel()
        _guard(_splits_of_minutes(t), allow_test)
        lm = np.empty((t.size, self.n_load)); pu = np.empty((t.size, self.n_pv))
        bi = _BLOCK_OF_DAY[t // DAY]
        for b in np.unique(bi):
            blk = BLOCKS[int(b)]
            sel = np.nonzero(bi == b)[0]
            a, c = self._block(blk)
            lm[sel] = a[t[sel] - blk.m_lo]; pu[sel] = c[t[sel] - blk.m_lo]
        return lm, pu


_PROFILES: "OrderedDict[tuple, Profiles]" = OrderedDict()


def profiles(grid: Grid, seed: int = 0) -> Profiles:
    """Process-wide cache (the four most recent seeds)."""
    if grid.feeder not in FEEDERS:
        raise NotImplementedError(f"scenarios are wired for {FEEDERS} (aggregate SimBench shapes) only")
    key = (int(seed), grid.n_load, grid.n_der, grid.pv_cap)
    if key in _PROFILES:
        _PROFILES.move_to_end(key)
    else:
        _PROFILES[key] = Profiles(*key)
        while len(_PROFILES) > 4:
            _PROFILES.popitem(last=False)
    return _PROFILES[key]


def _state(grid: Grid, seed: int, t: np.ndarray, cfg, allow_test: bool):
    """(S (N, n) complex, p (N, 6) MW, qmax (N, 6) MVAr) at minutes t, as tensors on the grid's device."""
    lm, pu = profiles(grid, seed).at(t, allow_test=allow_test)
    p = torch.as_tensor(pu * grid.pv_rating, dtype=RDTYPE, device=grid.device)
    S = grid.s_base(cfg, torch.as_tensor(lm, dtype=RDTYPE, device=grid.device), p)
    return S, p, grid.qmax(p)


# ----------------------------------------------------------------------------------------------------- link process
def _chain_params(availability, mean_outage_min: float, common_mode: float, n_der: int):
    """(r, f (n_der,), p_up (n_der,), f_c, p_up_c, a_own (n_der,), a_c): two-state chains per command instant, see
    `link_chain`. p_up is the stationary share of 'up' steps of the chain actually simulated."""
    a = np.broadcast_to(np.asarray(availability, dtype=float), (n_der,)).copy()
    c = float(common_mode)
    if np.any(a < 0) or np.any(a > 1) or not 0.0 <= c <= 1.0:
        raise ValueError("availability and common_mode must lie in [0, 1]")
    if not mean_outage_min > 0:
        raise ValueError("mean_outage_min must be positive")
    r = min(1.0, T_C / float(mean_outage_min))

    def fail(av):
        av = np.asarray(av, dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = np.where(av > 0, np.minimum(1.0, r * (1.0 - av) / np.where(av > 0, av, 1.0)), 1.0)
            up = np.where(av >= 1, 1.0, np.where(av <= 0, 0.0, r / (r + f)))      # stationary share (equals av
        return f, up                                                             # unless f was clipped to 1)

    if c > 0:
        if np.ptp(a) > 0:
            raise ValueError("common_mode needs one availability for all links")
        a_c = 1.0 - c * (1.0 - a[0])
        a_own = np.full(n_der, a[0] / a_c if a_c > 0 else 0.0)
    else:
        a_c, a_own = 1.0, a
    f, up = fail(a_own)
    f_c, up_c = fail(a_c)
    return r, f, up, float(f_c), float(up_c), a_own, a_c


class _Chain:
    """State of n_traj x n_der link chains and n_traj common chains; `step` advances all by one command instant."""

    def __init__(self, gen: np.random.Generator, n_traj: int, n_der: int, availability, mean_outage_min, common_mode):
        self.r, self.f, up, self.f_c, up_c, self.a_own, self.a_c = _chain_params(
            availability, mean_outage_min, common_mode, n_der)
        self.gen = gen
        self.own = gen.random((n_traj, n_der)) < up                   # stationary start
        self.com = gen.random(n_traj) < up_c
        self._fix()

    def _fix(self) -> None:
        self.own[:, self.a_own >= 1] = True; self.own[:, self.a_own <= 0] = False
        if self.a_c >= 1:
            self.com[:] = True
        elif self.a_c <= 0:
            self.com[:] = False

    @property
    def up(self) -> np.ndarray:
        return self.own & self.com[:, None]

    def step(self) -> None:
        u = self.gen.random(self.own.shape)
        self.own = np.where(self.own, u >= self.f, u < self.r)
        uc = self.gen.random(self.com.shape)
        self.com = np.where(self.com, uc >= self.f_c, uc < self.r)
        self._fix()

    def keep(self, rows: np.ndarray) -> None:
        self.own, self.com = self.own[rows], self.com[rows]


def link_chain(availability, mean_outage_min: float, common_mode: float = 0.0, n_steps: int = 1, n_traj: int = 1,
               n_der: int = 6, gen=0) -> np.ndarray:
    """Link state at consecutive command instants: bool array (n_steps, n_traj, n_der), True = command received.

    One step = T_C minutes. Per link a two-state Markov chain with recovery probability r = min(1, T_C /
    mean_outage_min) per step and failure probability f = min(1, r (1 - a) / a); a = 1 is always up, a = 0 always
    down; the first step is drawn from the stationary distribution. With common_mode c in (0, 1] there is in addition
    one common chain per trajectory with availability a_c = 1 - c (1 - a) and the same r, the per-link chains have
    availability a / a_c, and a link is up only if both are up (the long-run share of received commands stays a).
    `availability` may be one number or one per inverter (one number only when common_mode > 0).
    `age_sampler` uses the same chain.
    """
    ch = _Chain(_as_gen(gen), int(n_traj), int(n_der), availability, mean_outage_min, common_mode)
    out = np.empty((int(n_steps), int(n_traj), int(n_der)), dtype=bool)
    for s in range(int(n_steps)):
        if s:
            ch.step()
        out[s] = ch.up
    return out


def age_sampler(availability, mean_outage_min: float, common_mode: float = 0.0, n_der: int = 6,
                max_steps: int = 1_000_000) -> Callable:
    """Sampler `(gen, n) -> (n, n_der)` of command ages in minutes in the stationary regime of `link_chain`.

    age = T_C * (number of command instants since the last received one) + u, with u uniform on 0..T_C-1 and common
    to the inverters of a sample (the minute inside the current period). The count is read off the same chain as
    `link_chain`, run from its stationary start until every link has been up once; a two-state chain is reversible,
    so this is the law of the time since the last reception. An inverter whose link is never up has age = inf.
    """
    _chain_params(availability, mean_outage_min, common_mode, n_der)          # validate now

    def sample(gen, n: int) -> np.ndarray:
        gen = _as_gen(gen)
        n = int(n)
        ch = _Chain(gen, n, n_der, availability, mean_outage_min, common_mode)
        never = (ch.a_own <= 0) | (ch.a_c <= 0)
        missed = np.full((n, n_der), np.inf)
        rows = np.arange(n)
        found = np.zeros((n, n_der), dtype=bool)
        for s in range(max_steps):
            new = ch.up & ~found
            r_, c_ = np.nonzero(new)
            missed[rows[r_], c_] = s
            found |= new
            todo = ~(found | never[None, :]).all(axis=1)
            if not todo.any():
                break
            if 2 * int(todo.sum()) <= len(rows):
                rows, found = rows[todo], found[todo]
                ch.keep(todo)
            ch.step()
        else:
            raise RuntimeError("age sampler did not terminate")
        u = gen.integers(0, T_C, size=(n, 1)).astype(float)
        return missed * T_C + u

    sample.availability, sample.mean_outage_min, sample.common_mode = availability, mean_outage_min, common_mode
    return sample


def fixed_age(minutes: float, n_der: int = 6) -> Callable:
    """Sampler that gives every inverter the same age (minutes; inf = never received a command)."""
    def sample(gen, n: int) -> np.ndarray:
        return np.full((int(n), n_der), float(minutes))
    return sample


# ------------------------------------------------------------------------------------------------------------- task
TASKS = ("loss", "pcc0", "pccreq")


@dataclass(frozen=True)
class Task:
    """What the controllers are asked to do.

    "loss":   losses and voltage limits only (design section 4); mu = 0, no request.
    "pcc0":   in addition the reactive power imported at the substation should be r = 0 at all times.
    "pccreq": the same with a request r(t) that is constant over blocks of `block_min` minutes of the year and
              uniform in [-amp, amp] MVAr, independent between blocks.
    Task cost: J2 = loss_MW + LAM * sum excess^2 + mu * (q_sub - r)^2, mu in MW per MVAr^2 (0.5 unless given).
    """
    name: str = "loss"
    mu: float | None = None
    block_min: int = 60
    amp: float = 0.5

    def __post_init__(self):
        if self.name not in TASKS:
            raise ValueError(f"unknown task {self.name!r}; choose from {TASKS}")
        mu = (0.0 if self.name == "loss" else 0.5) if self.mu is None else float(self.mu)
        if self.name == "loss" and mu != 0.0:
            raise ValueError("the loss task has no request: mu must be 0")
        if mu < 0 or int(self.block_min) < 1 or float(self.amp) < 0:
            raise ValueError("mu and amp must be non-negative, block_min at least 1")
        object.__setattr__(self, "mu", mu)
        object.__setattr__(self, "block_min", int(self.block_min))
        object.__setattr__(self, "amp", float(self.amp))

    @property
    def has_request(self) -> bool:
        return self.mu > 0.0

    def spec(self) -> dict:
        """What the central solutions depend on (the cache key uses this)."""
        if self.name == "loss":
            return dict(name="loss")
        if self.name == "pcc0":
            return dict(name="pcc0", mu=self.mu)
        return dict(name="pccreq", mu=self.mu, block_min=self.block_min, amp=self.amp)


@functools.lru_cache(maxsize=8)
def _request_units(seed: int, n: int) -> np.ndarray:
    """u_b uniform in [-1, 1) for request block b = 0..n-1: a function of (seed, b) only."""
    u = _rng(_KEY_REQUEST, int(seed)).uniform(-1.0, 1.0, size=int(n))
    u.setflags(write=False)
    return u


def request(task: Task | None, t, seed: int = 0):
    """Request r in MVAr valid at minute(s) t of the year, same shape as t (a tensor for a tensor, else an array).

    Zero for the "loss" and "pcc0" tasks. For "pccreq": amp * u_b with b = t // block_min and u_b uniform in [-1, 1),
    a function of (seed, b) only, hence the same for every configuration, PV scale and split.
    """
    is_tensor = isinstance(t, torch.Tensor)
    tn = t.detach().cpu().numpy() if is_tensor else np.asarray(t)
    tn = tn.astype(np.int64)
    if task is None or task.name != "pccreq":
        r = np.zeros(tn.shape)
    else:
        if tn.size and (tn.min() < 0 or tn.max() >= N_MIN):
            raise ValueError("minute outside the profile year")
        r = task.amp * _request_units(int(seed), N_MIN)[tn // task.block_min]
    return torch.as_tensor(r, dtype=RDTYPE, device=t.device) if is_tensor else r


# ------------------------------------------------------------------------------------------------------------ table
def _source_hash() -> str:
    h = hashlib.sha256()
    for mod in (_plant, _central):
        h.update(pathlib.Path(mod.__file__).read_bytes())
    h.update(pathlib.Path(__file__).read_bytes())
    return h.hexdigest()


def _inputs_hash(grid: Grid) -> str:
    """Hash of everything outside this package that the central solutions depend on."""
    from ..grid import feeders
    h = hashlib.sha256()
    decl = feeders.load_decl(grid.feeder)
    for name in (f"{grid.feeder}.yaml", decl["configs"]):
        h.update((feeders.CONFIG_DIR / name).read_bytes())
    for a in Profiles.shapes():
        h.update(np.ascontiguousarray(a, dtype=np.float64).tobytes())
    for a in (grid.Z, grid.Vnl, grid.M_load, grid.M_pv, grid.S):
        h.update(a.detach().cpu().numpy().tobytes())
    return h.hexdigest()


def default_cache_dir() -> pathlib.Path:
    env = os.environ.get(CACHE_ENV)
    return pathlib.Path(env) if env else pathlib.Path(__file__).resolve().parents[3] / "results" / "commloss_cache"


def _segments(days: np.ndarray) -> list:
    """Maximal runs of consecutive days inside one block: [(split, m_lo, m_hi)]."""
    out = []
    days = np.unique(np.asarray(days, dtype=np.int64))
    i = 0
    while i < len(days):
        j = i
        while j + 1 < len(days) and days[j + 1] == days[j] + 1 and _BLOCK_OF_DAY[days[j + 1]] == _BLOCK_OF_DAY[days[i]]:
            j += 1
        out.append((split_of_day(days[i]), int(days[i]) * DAY, (int(days[j]) + 1) * DAY))
        i = j + 1
    return out


@dataclass(eq=False)
class Table:
    """Central solutions at every command instant of the covered days, for every configuration.

    Row r is command instant `k[r]` (minute `minutes[r] = T_C * k[r]`), rows in increasing time.
    q_star (K, n_cfg, 6) MVAr, v_star (K, n_cfg, 6) p.u. (inverter-bus voltages the central controller expects under
    its solution), p (K, 6) MW; cost, loss_mw, worst (K, n_cfg): task cost (J, or J2 with a request), true losses
    and largest voltage excess at the optimum; kkt (K, n_cfg): projected-gradient residual of the optimiser
    (convergence record); q_sub (K, n_cfg) and r (K,): reactive power imported at the substation under q_star and
    the request the solution was computed for; task: the `Task`.
    """
    feeder: str
    pv_scale: float
    seed: int
    splits: tuple
    days: np.ndarray                 # covered days, sorted
    k: torch.Tensor                  # (K,) long
    minutes: torch.Tensor            # (K,) long
    row_of_k: torch.Tensor           # (N_INST,) long, -1 where the instant is not covered
    q_star: torch.Tensor
    v_star: torch.Tensor
    p: torch.Tensor
    cost: torch.Tensor
    loss_mw: torch.Tensor
    worst: torch.Tensor
    kkt: torch.Tensor
    key: str = ""
    path: str = ""
    from_cache: bool = False
    build_seconds: float = 0.0
    q_sub: torch.Tensor | None = None    # (K, n_cfg) MVAr imported at the substation under q_star
    r: torch.Tensor | None = None        # (K,) MVAr request valid at each command instant (zeros without a request)
    task: Task = Task()

    _ARRAYS = ("q_star", "v_star", "p", "cost", "loss_mw", "worst", "kkt", "q_sub", "r")

    @property
    def device(self) -> torch.device:
        return self.q_star.device

    @property
    def n_cfg(self) -> int:
        return self.q_star.shape[1]

    def k_of(self, minute) -> torch.Tensor:
        """Row of the command instant `minute // T_C` (long tensor, same shape as `minute`); -1 if not covered."""
        m = torch.as_tensor(minute, dtype=torch.long, device=self.row_of_k.device)
        k = torch.div(m, T_C, rounding_mode="floor")
        ok = (k >= 0) & (k < N_INST)
        return torch.where(ok, self.row_of_k[k.clamp(0, N_INST - 1)], torch.full_like(k, -1))

    def at(self, minute, cfg):
        """(q_star, v_star, p) (..., 6) of the command instant `minute // T_C` for configuration(s) cfg."""
        r = self.k_of(minute)
        if bool((r < 0).any()):
            raise KeyError("command instant not covered by this table")
        cfg = torch.as_tensor(cfg, dtype=torch.long, device=self.device).expand(r.shape)
        return self.q_star[r, cfg], self.v_star[r, cfg], self.p[r]

    def segments(self, split: str | None = None) -> list:
        """Runs of covered minutes inside one block: [(split, m_lo, m_hi)], optionally of one split."""
        return [s for s in _segments(self.days) if split is None or s[0] == split]

    def to(self, device) -> "Table":
        kw = {f.name: getattr(self, f.name) for f in fields(self)}
        for name, v in kw.items():
            if isinstance(v, torch.Tensor):
                kw[name] = v.to(device)
        return Table(**kw)

    # ----------------------------------------------------------------------------------------------------- build
    @classmethod
    def build(cls, grid: Grid, splits: Sequence[str] = ("train", "val"), seed: int = 0, *, days=None,
              allow_test: bool = False, iters: int = _central.ITERS, batch: int = 4096, cache: bool = True,
              cache_dir=None, progress: Callable | None = None, task: Task | None = None) -> "Table":
        """Central optimum for every command instant of `splits` (or of `days`, which must lie in `splits`).

        task (default `Task("loss")`): with a request, the solution at each command instant minimises J2 for the
        request valid at that instant; the task is part of the cache key.

        The result is cached under `results/commloss_cache/` (git-ignored; `cache_dir` or $CVVBENCH_COMMLOSS_CACHE
        override), keyed by a hash of every input, of the feeder files, of the SimBench shapes and of the source of
        plant.py, central.py and scenarios.py. `progress(done, total)` is called after every batch.
        """
        _guard(tuple(splits), allow_test)
        task = Task() if task is None else task
        splits = tuple(s for s in SPLITS if s in tuple(splits))
        if not splits:
            raise ValueError("no split requested")
        if days is None:
            day_arr = np.concatenate([days_of(s) for s in splits])
        else:
            day_arr = np.unique(np.asarray(list(days), dtype=np.int64))
            outside = {split_of_day(d) for d in day_arr} - set(splits)
            if outside:
                _guard(outside, allow_test)
                raise ValueError(f"days of split(s) {sorted(outside)} were requested but are not in splits={splits}")
        day_arr = np.sort(day_arr)
        spec = dict(feeder=grid.feeder, pv_scale=float(grid.pv_scale), seed=int(seed), splits=list(splits),
                    days=hashlib.sha256(day_arr.tobytes()).hexdigest(), iters=int(iters), batch=int(batch),
                    T_C=T_C, LAM=LAM, MARGIN=MARGIN, VLO=VLO, VHI=VHI, root=COMMLOSS_ROOT, ou=[OU_LOAD, OU_PV],
                    tol=_central.TOL, device=grid.device.type, torch=torch.__version__.split("+")[0],
                    task=task.spec(),
                    source=_source_hash(), inputs=_inputs_hash(grid))
        key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
        cdir = pathlib.Path(cache_dir) if cache_dir is not None else default_cache_dir()
        tag = "" if task.name == "loss" else f"_{task.name}"
        path = cdir / f"table_{grid.feeder}_pv{grid.pv_scale:g}_s{int(seed)}{tag}_{key[:16]}.npz"
        kk = np.concatenate([np.arange(d * DAY // T_C, (d + 1) * DAY // T_C) for d in day_arr])
        if cache and path.exists():
            with np.load(path, allow_pickle=False) as z:
                if str(z["key"]) == key and np.array_equal(z["k"], kk):
                    arrs = {n: torch.as_tensor(z[n], dtype=RDTYPE, device=grid.device) for n in cls._ARRAYS}
                    return cls._assemble(grid, splits, seed, day_arr, kk, arrs, key, path, True,
                                         float(z["build_seconds"]), task)
        t0 = time.time()
        K, C, m = len(kk), grid.n_cfg, grid.n_der
        lm, pu = profiles(grid, seed).at(kk * T_C, allow_test=allow_test)
        p = torch.as_tensor(pu * grid.pv_rating, dtype=RDTYPE, device=grid.device)
        lm = torch.as_tensor(lm, dtype=RDTYPE, device=grid.device)
        qmax = grid.qmax(p)
        z2 = lambda *s: torch.zeros(*s, dtype=RDTYPE, device=grid.device)
        r = torch.as_tensor(request(task, kk * T_C, seed), dtype=RDTYPE, device=grid.device)
        arrs = dict(q_star=z2(K, C, m), v_star=z2(K, C, m), p=p, cost=z2(K, C), loss_mw=z2(K, C), worst=z2(K, C),
                    kkt=z2(K, C), q_sub=z2(K, C), r=r)
        done = 0
        for c in range(C):
            for lo in range(0, K, int(batch)):
                sl = slice(lo, min(lo + int(batch), K))
                pb = grid.bind(c, grid.s_base(c, lm[sl], p[sl]))
                if task.has_request:
                    pb.set_request(r[sl], task.mu)
                q, vm, loss, info = _central.optimum(pb, qmax[sl], iters=iters, return_info=True)
                parts = pb.parts(q)
                arrs["q_star"][sl, c] = q; arrs["v_star"][sl, c] = pb.vm_der(vm)
                arrs["cost"][sl, c] = info["cost"]; arrs["loss_mw"][sl, c] = parts["loss_mw"]
                arrs["q_sub"][sl, c] = parts["q_sub"]
                arrs["worst"][sl, c] = _plant.excess(vm).amax(dim=1); arrs["kkt"][sl, c] = info["kkt"]
                done += sl.stop - sl.start
                if progress is not None:
                    progress(done, K * C)
        secs = time.time() - t0
        if cache:
            cdir.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(path.stem + f".tmp{os.getpid()}.npz")
            np.savez(tmp, key=np.array(key), k=kk, build_seconds=np.array(secs), spec=np.array(json.dumps(spec)),
                     **{n: a.detach().cpu().numpy() for n, a in arrs.items()})
            os.replace(tmp, path)
        return cls._assemble(grid, splits, seed, day_arr, kk, arrs, key, path if cache else "", False, secs, task)

    @classmethod
    def _assemble(cls, grid, splits, seed, day_arr, kk, arrs, key, path, from_cache, secs, task) -> "Table":
        dev = grid.device
        k = torch.as_tensor(kk, dtype=torch.long, device=dev)
        row = torch.full((N_INST,), -1, dtype=torch.long, device=dev)
        row[k] = torch.arange(len(kk), device=dev)
        return cls(feeder=grid.feeder, pv_scale=float(grid.pv_scale), seed=int(seed), splits=tuple(splits),
                   days=day_arr, k=k, minutes=k * T_C, row_of_k=row, key=key, path=str(path), from_cache=from_cache,
                   build_seconds=secs, task=task, **arrs)


# ------------------------------------------------------------------------------------------------------------- draw
@dataclass(eq=False)
class Batch:
    """One batch of samples (tensors on the grid's device, float64 unless noted)."""
    cfg: torch.Tensor        # (B,) long
    t: torch.Tensor          # (B,) long, minute of the year
    S1: torch.Tensor         # (B, n) complex p.u., base injections at minute t (no inverter reactive power)
    p1: torch.Tensor         # (B, 6) MW at minute t
    qmax1: torch.Tensor      # (B, 6) MVAr at minute t
    q0: torch.Tensor         # (B, 6) MVAr, command held by each inverter (0 if it never received one)
    v0: torch.Tensor         # (B, 6) p.u., voltage the central controller expects under that command (1 if none)
    p0: torch.Tensor         # (B, 6) MW, the inverter's PV power when the command was issued (0 if none)
    age: torch.Tensor        # (B, 6) minutes since that command instant (inf if none)
    S: torch.Tensor          # (6,) MVA inverter rating
    r1: torch.Tensor | None = None   # (B,) MVAr request at the substation valid at minute t (zeros without a request)
    mu: float = 0.0                  # weight of the tracking term of the task, MW per MVAr^2 (0: no request)

    def __len__(self) -> int:
        return self.cfg.shape[0]

    def to(self, device) -> "Batch":
        kw = {f.name: getattr(self, f.name) for f in fields(self)}
        return Batch(**{k: v.to(device) if isinstance(v, torch.Tensor) else v for k, v in kw.items()})


def draw(table: Table, grid: Grid, n: int, gen, split: str = "train", ages: Callable | None = None, *,
         cfg=None, allow_test: bool = False, max_redraw: int = 200) -> Batch:
    """n random samples of one split.

    gen: numpy Generator (or torch Generator / int, converted by `make_gen`); `ages(gen, n) -> (n, 6)` minutes is
    called with the numpy Generator (default: `fixed_age(0)`); cfg: None = uniform over the configurations, an int,
    or (n,) indices.

    For each sample: ages first, then the minute t uniformly among the minutes of the split's covered segments for
    which every inverter's command instant `floor((t - age_i) / T_C)` lies in the same segment as t (a segment is a
    run of covered days inside one block, so no command is read across a split boundary) and for which
    `t % T_C == age_j % T_C`, j the first inverter with a finite age (so `age_j` is exactly the time since a command
    instant; if all ages are inf the minute inside the period is uniform). Drawing t given the ages, instead of
    rejecting the pair, keeps the age distribution of the sampler; only ages longer than every segment cannot be
    placed, and those samples get new ages (at most `max_redraw` times). The returned `age_i` is
    `t - T_C * floor((t - age_i) / T_C)`, which equals the sampled age whenever the ages of a sample share one
    remainder modulo T_C (true for `age_sampler` and `fixed_age`).

    Task: the table's. `r1` is the request valid at minute t and `mu` the task's weight (zeros and 0.0 for the loss
    task); the command an inverter holds was computed for the request valid at its own command instant
    (`table.r` at that row). `bind(grid, batch)` gives the plant with the request bound.
    """
    _guard((split,), allow_test)
    if split not in table.splits:
        raise ValueError(f"table covers {table.splits}, not {split!r}")
    if (table.feeder, table.pv_scale) != (grid.feeder, grid.pv_scale):
        raise ValueError("table and grid differ in feeder or PV scale")
    gen = _as_gen(gen)
    n, m = int(n), grid.n_der
    ages = fixed_age(0.0, m) if ages is None else ages
    segs = np.array([(lo, hi) for _, lo, hi in table.segments(split)], dtype=np.int64)
    if len(segs) == 0:
        raise ValueError(f"table has no covered day of split {split!r}")
    seg_lo, seg_hi = segs[:, 0], segs[:, 1]

    age = np.empty((n, m)); t = np.empty(n, dtype=np.int64)
    todo = np.arange(n)
    for _ in range(max_redraw + 1):
        a = np.asarray(_to_numpy(ages(gen, len(todo))), dtype=float).reshape(len(todo), m)
        if np.isnan(a).any() or (a < 0).any():
            raise ValueError("ages must be non-negative (inf allowed)")
        fin = np.isfinite(a)
        amax = np.where(fin, a, 0.0).max(axis=1)
        first = np.where(fin.any(axis=1), a[np.arange(len(a)), fin.argmax(axis=1)], np.nan)
        u = np.where(np.isnan(first), gen.integers(0, T_C, size=len(a)), np.mod(np.nan_to_num(first), T_C))
        u = np.floor(u).astype(np.int64)
        # valid minutes in segment s: t = T_C * j + u with seg_lo + amax <= t < seg_hi
        j_lo = np.ceil((seg_lo[None, :] + amax[:, None] - u[:, None]) / T_C).astype(np.int64)
        j_hi = (seg_hi[None, :] - 1 - u[:, None]) // T_C
        cnt = np.maximum(j_hi - j_lo + 1, 0)
        tot = cnt.sum(axis=1)
        ok = tot > 0
        pick = np.floor(gen.random(len(a)) * tot).astype(np.int64)
        pick = np.minimum(pick, np.maximum(tot - 1, 0))
        cum = np.cumsum(cnt, axis=1)
        s = (pick[:, None] >= cum).sum(axis=1).clip(max=len(segs) - 1)
        before = np.where(s > 0, cum[np.arange(len(a)), np.maximum(s - 1, 0)], 0)
        tt = T_C * (j_lo[np.arange(len(a)), s] + pick - before) + u
        age[todo[ok]] = a[ok]; t[todo[ok]] = tt[ok]
        todo = todo[~ok]
        if len(todo) == 0:
            break
    else:
        raise RuntimeError(f"{len(todo)} samples have ages longer than every covered segment of split {split!r}")

    fin = np.isfinite(age)
    k0 = np.floor((t[:, None] - np.where(fin, age, 0.0)) / T_C).astype(np.int64)
    age_out = np.where(fin, t[:, None] - T_C * k0, np.inf).astype(float)
    dev = grid.device
    if cfg is None:
        cfg_np = gen.integers(0, grid.n_cfg, size=n)
    else:
        cfg_np = np.broadcast_to(np.asarray(_to_numpy(cfg), dtype=np.int64), (n,)).copy()
    cfg_t = torch.as_tensor(cfg_np, dtype=torch.long, device=dev)
    rows = table.row_of_k[torch.as_tensor(k0, dtype=torch.long, device=dev)]                  # (n, 6)
    fin_t = torch.as_tensor(fin, device=dev)
    if bool((rows[fin_t] < 0).any()):
        raise RuntimeError("internal error: a command instant fell outside the table")
    rows = rows.clamp_min(0)
    col = torch.arange(m, device=dev)[None, :].expand(n, m)
    cc = cfg_t[:, None].expand(n, m)
    zero, one = torch.zeros((), dtype=RDTYPE, device=dev), torch.ones((), dtype=RDTYPE, device=dev)
    q0 = torch.where(fin_t, table.q_star[rows, cc, col], zero)
    v0 = torch.where(fin_t, table.v_star[rows, cc, col], one)
    p0 = torch.where(fin_t, table.p[rows, col], zero)
    S1, p1, qmax1 = _state(grid, table.seed, t, cfg_t, allow_test)
    return Batch(cfg=cfg_t, t=torch.as_tensor(t, dtype=torch.long, device=dev), S1=S1, p1=p1, qmax1=qmax1,
                 q0=q0, v0=v0, p0=p0, age=torch.as_tensor(age_out, dtype=RDTYPE, device=dev), S=grid.S,
                 r1=torch.as_tensor(request(table.task, t, table.seed), dtype=RDTYPE, device=dev),
                 mu=float(table.task.mu))


def bind(grid: Grid, batch: Batch):
    """PlantBatch of a batch: configuration and injections at minute t and, if the task has a request (mu > 0), the
    request `r1`, so that `solve` returns the task's effective loss."""
    pb = grid.bind(batch.cfg, batch.S1)
    if batch.mu > 0.0 and batch.r1 is not None:
        pb.set_request(batch.r1, batch.mu)
    return pb


def _to_numpy(x):
    return x.detach().cpu().numpy() if isinstance(x, torch.Tensor) else x


# ----------------------------------------------------------------------------------------------------------- stream
def stream(grid: Grid, days=None, seed: int = 0, *, weeks=None, cfg=0, allow_test: bool = False,
           task: Task | None = None) -> dict:
    """Minute-by-minute exogenous inputs, for rolling the system forward in time.

    Give either `days` (an int or a list of days; result flat over time: t (T,), S (T, n) complex, p (T, 6),
    qmax (T, 6), T = 1440 * number of days, days in the order given) or `weeks` (an int or a list of whole weeks,
    week w = days 7w..7w+6; result t (W, 10080), S (W, 10080, n), p and qmax (W, 10080, 6)). Both also return
    `minute0` (first minute of the year of each day block / of each week, long) and `cfg`.
    S has no inverter reactive power. `cfg` (default 0) only selects the bus layout of S, which on case33bw is the
    same for every configuration (`grid.uniform_injection`), so one stream serves all of them there.
    Days or weeks of the test split need `allow_test=True`.
    `r` (same time shape as t, MVAr) is the request of `task` at every minute (zeros for the default loss task) and
    `mu` its weight.
    """
    if (days is None) == (weeks is None):
        raise ValueError("give exactly one of days / weeks")
    if weeks is not None:
        w = np.atleast_1d(np.asarray(weeks, dtype=np.int64))
        if w.size and (w.min() < 0 or w.max() >= YEAR_DAYS // 7):
            raise ValueError(f"whole weeks are 0..{YEAR_DAYS // 7 - 1}")
        d = (7 * w[:, None] + np.arange(7)[None, :]).ravel()
        shape = (len(w), WEEK_MIN)
        minute0 = 7 * DAY * w
    else:
        d = np.atleast_1d(np.asarray(days, dtype=np.int64))
        shape = (len(d) * DAY,)
        minute0 = d[:1] * DAY
    _guard({split_of_day(x) for x in d}, allow_test)
    t = (d[:, None] * DAY + np.arange(DAY)[None, :]).ravel()
    if not grid.uniform_injection and np.ndim(cfg) != 0:
        raise NotImplementedError("per-sample cfg in stream is not needed on feeders with one bus layout")
    S, p, qmax = _state(grid, seed, t, int(cfg), allow_test)
    dev = grid.device
    task = Task() if task is None else task
    return dict(t=torch.as_tensor(t, dtype=torch.long, device=dev).reshape(shape),
                minute0=torch.as_tensor(minute0, dtype=torch.long, device=dev),
                S=S.reshape(*shape, -1), p=p.reshape(*shape, -1), qmax=qmax.reshape(*shape, -1), cfg=int(cfg),
                r=torch.as_tensor(request(task, t, seed), dtype=RDTYPE, device=dev).reshape(shape),
                mu=float(task.mu))
