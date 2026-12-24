"""Statistics of the pre-registration (A1 v2.3 §A8.4, §A10.2-§A10.4; A5 Gate 3 C6), owner A5.

Data model. A paired contrast in one cell is held as `Paired`: for every evaluation draw, an array of shape
(n_windows, n_seeds) of per-window differences Delta = x(arm) - x(comparator) in % J_nc (windows are shared by the
seeds of a draw, A1 §A10.4 correction: the schedule stream is keyed on the draw, not the seed). A whole-run endpoint
(33-i J_exc, MV-mix background) has n_windows = 1. The point estimate is the per-window mean over all
(draw, window, seed) units (aggregation rule, FR Gate 3 item 1).

Procedures (D-027 §1; the list is FIXED PER CELL in thresholds.yaml `statistics.procedures`, never chosen from the
number of draws; a missing draw is an error; every code needs every listed procedure)
  33-ii, 33-iii (5 draws):       'hier_boot' (draws, then one seed vector per draw over run means) + 'draw_t' (df 4).
  MV-mix (ii), (iii) windows:    'two_stage' (draws as strata; windows within draws, then ONE seed vector per draw shared
                                 by all windows, A7 B-2 (a)) + 'draw_t' (df 2).
  33-i, MV-mix background:       whole-run ratio (BlockRatio, day-level sums); 'block7' (52 blocks) and 'block28'
                                 (13 blocks), days 364-365 in the last block, the same block and seed indices for every
                                 seed and arm, draws as strata; + 'draw_t' (df 2) on the per-draw estimates.
  Seeds are resampled by RUN in every bootstrap (one index vector per draw), never per window.
  G2 ceilings (§A4.5):           cluster bootstrap of a per-window mean (clusters resampled, values concatenated),
                                 the algorithm of A5's `an4.py`, so the G2 values reproduce exactly; t-interval over
                                 cluster means.
  TOST                           margin = max(Delta_K2/2 * comparator excess, 0.25 % J_nc); 90 % CI inside +-margin.
  VM non-inferiority             upper limit of the 95 % CI of Delta VM (arm - B0) <= +1 VM per event/revisit.
  Power rule (§A10.4)            required margin = (z_.95 + z_.90) SE (bootstrap) or (t_.95 + t_.90; df) SE (draw t);
                                 if it exceeds the margin, the cell is "inconclusive", never "tie".
  Holm                           step-down over a family's p-values; the study-level null is an intersection-union
                                 claim over F2 (all F2 tests must pass at their own level).
Every resampling function takes an explicit numpy Generator; `analysis_rng(tag)` gives the frozen one.
"""
from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from scipy import stats as _st

ALPHA = 0.05
B_MAIN = 10_000
B_G2 = 2_000                # G2 ceilings only (A5's an3/an4 rule; unchanged by D-024 item 3)
B_3DRAW = B_33I = B_MAIN    # D-024 item 3: MV-mix two-stage and 33-i block bootstrap also B = 10,000
DELTA_K2 = 0.15
FLOOR = 0.5                 # % J_nc
TIE_ABS = 0.25              # % J_nc
VM_NI = 1.0                 # VM per event / revisit
STATS_ENTROPY = 20261223    # PRE-FREEZE placeholder only (synthetic tests); after the freeze `frozen_entropy()` is used
TRIGGER_CI = 0.90           # D-023 O-1: item-9 triggers (ii), (iii) at the one-sided 5 % (TOST) level
BLOCK_DAYS = (7, 28)        # D-026 §1 / D-027 §1: 33-i and MV-mix background blocks; days 364-365 join the last block
E_HALF_CEILING = 0.5        # D-023 §8 (3): family-E discriminating TOST at margin = 1/2 x G2 ceiling (frozen, primary)


def frozen_entropy() -> int:
    """D-023 P-5: statistics.analysis_entropy from prereg/thresholds.yaml, frozen with ROOT. Before the freeze
    (no prereg/SHA256SUMS) the placeholder is returned for synthetic work; after it a null value is an error."""
    import yaml
    from ..runner import manifest                      # A10 F-6 (A8 edit): a VALID freeze with the frozen code tree
    if not manifest.frozen():
        return STATS_ENTROPY
    manifest.check_code()
    v = yaml.safe_load((manifest.PREREG / "thresholds.yaml").read_text())["statistics"]["analysis_entropy"]
    if v is None:
        raise ValueError("statistics.analysis_entropy is null in a frozen thresholds.yaml")
    return int(v)


def analysis_rng(tag: str, entropy: int | None = None) -> np.random.Generator:
    """One independent, reproducible generator per analysis tag '(cell)|(contrast)|(endpoint)' (D-023 P-5)."""
    entropy = frozen_entropy() if entropy is None else entropy
    key = int.from_bytes(hashlib.sha256(tag.encode()).digest()[:8], "little")
    return np.random.default_rng(np.random.SeedSequence(entropy=entropy, spawn_key=(key,)))


# ------------------------------------------------------------------------------------------------------- data model
@dataclass
class Paired:
    """Per-draw arrays (n_windows, n_seeds) of paired per-window differences, % J_nc (or VM counts)."""
    draws: dict

    def __post_init__(self):
        self.draws = {int(k): np.atleast_2d(np.asarray(v, float)) for k, v in self.draws.items()}
        if not self.draws:
            raise ValueError("no draws")
        for k, v in self.draws.items():
            if v.ndim != 2 or v.size == 0 or not np.all(np.isfinite(v)):
                raise ValueError(f"draw {k}: need a finite (n_windows, n_seeds) array")

    @classmethod
    def from_runs(cls, runs: dict) -> "Paired":
        """runs[(draw, seed)] = per-window differences (same window order within a draw)."""
        by = defaultdict(dict)
        for (d, s), x in runs.items():
            by[int(d)][int(s)] = np.asarray(x, float).ravel()
        out = {}
        for d, ss in by.items():
            n = {len(v) for v in ss.values()}
            if len(n) != 1:
                raise ValueError(f"draw {d}: seeds have different window counts {sorted(n)}")
            out[d] = np.stack([ss[s] for s in sorted(ss)], 1)
        return cls(out)

    @property
    def n_draws(self) -> int:
        return len(self.draws)

    def estimate(self) -> float:
        """Per-window mean over all (draw, window, seed) units."""
        return float(np.concatenate([v.ravel() for v in self.draws.values()]).mean())

    def draw_means(self) -> np.ndarray:
        return np.array([v.mean() for _, v in sorted(self.draws.items())])

    def between_draw_sd(self) -> float:
        dm = self.draw_means(); return float(dm.std(ddof=1)) if len(dm) > 1 else float("nan")


# ------------------------------------------------------------------------------------------------------ resampling
def hier_bootstrap(p: Paired, B: int, rng: np.random.Generator) -> np.ndarray:
    """Resample draws with replacement, then seeds with replacement within each drawn draw; statistic = mean of the
    run means (per-window means of each (draw, seed) run), i.e. the per-window mean for a balanced design."""
    run_means = [v.mean(0) for _, v in sorted(p.draws.items())]          # per draw: (n_seeds,)
    nd = len(run_means); out = np.empty(B)
    for b in range(B):
        di = rng.integers(nd, size=nd); tot = 0.0; cnt = 0
        for d in di:
            rm = run_means[d]; si = rng.integers(len(rm), size=len(rm)); tot += rm[si].sum(); cnt += len(rm)
        out[b] = tot / cnt
    return out


def two_stage_bootstrap(p: Paired, B: int, rng: np.random.Generator) -> np.ndarray:
    """Draws fixed as strata; within each draw resample windows, then ONE seed index vector per draw, shared by all
    resampled windows (A7 B-2 (a)): a run's windows share one learner state, so a run (draw, seed) is never split.
    (The pre-2026-12-23 code drew seeds separately per window: coverage 0.60-0.82 under a run-level component.)"""
    arrs = [v for _, v in sorted(p.draws.items())]; tot = np.zeros(B); cnt = 0
    for a in arrs:
        nw, ns = a.shape
        wi = rng.integers(nw, size=(B, nw)); si = rng.integers(ns, size=(B, ns))
        tot += a[wi[:, :, None], si[:, None, :]].sum((1, 2)); cnt += nw * ns
    return tot / cnt


def cluster_bootstrap_mean(values, clusters, B: int, rng: np.random.Generator) -> np.ndarray:
    """G2 convention (A5 an3/an4): clusters in order of first appearance, resampled with replacement, values
    concatenated, mean. Returns the B bootstrap means."""
    g = defaultdict(list)
    for k, v in zip(clusters, values):
        g[k].append(v)
    G = [np.asarray(v, float) for v in g.values()]
    if len(G) < 2:
        raise ValueError("cluster bootstrap needs at least 2 clusters")
    return np.array([np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(B)])


def percentile_ci(boot: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    a = (1 - level) / 2
    lo, hi = np.percentile(boot, [100 * a, 100 * (1 - a)])
    return float(lo), float(hi)


def t_interval(values, level: float = 0.95) -> tuple[float, float]:
    """Two-sided t-interval of the mean of `values` (draw means, or cluster means for G2), df = n - 1."""
    x = np.asarray(values, float); n = len(x)
    if n < 2:
        return float("nan"), float("nan")
    h = _st.t.ppf(1 - (1 - level) / 2, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return float(x.mean() - h), float(x.mean() + h)


def cluster_means(values, clusters) -> np.ndarray:
    g = defaultdict(list)
    for k, v in zip(clusters, values):
        g[k].append(v)
    return np.array([np.mean(v) for v in g.values()])


def bca_ci(p: Paired, boot: np.ndarray, level: float = 0.95, *, jackknife: str = "draw") -> tuple[float, float]:
    """BCa interval (sensitivity check, §A10.3). Acceleration from a leave-one-out jackknife over draws
    ('draw', 5-draw cells) or over windows within draws ('window', 3-draw cells)."""
    theta = p.estimate()
    z0 = _st.norm.ppf(np.clip(np.mean(boot < theta) + 0.5 * np.mean(boot == theta), 1e-12, 1 - 1e-12))
    if jackknife == "draw":
        keys = sorted(p.draws)
        if len(keys) < 3:
            return percentile_ci(boot, level)
        jk = np.array([Paired({k: p.draws[k] for k in keys if k != d}).estimate() for d in keys])
    else:
        jk = []
        for d, a in p.draws.items():
            for w in range(a.shape[0]):
                if a.shape[0] < 2:
                    continue
                rest = dict(p.draws); rest[d] = np.delete(a, w, 0); jk.append(Paired(rest).estimate())
        jk = np.array(jk)
        if len(jk) < 3:
            return percentile_ci(boot, level)
    dj = jk.mean() - jk
    den = 6.0 * (dj ** 2).sum() ** 1.5
    acc = float((dj ** 3).sum() / den) if den > 0 else 0.0
    out = []
    for a in ((1 - level) / 2, 1 - (1 - level) / 2):
        z = _st.norm.ppf(a); q = _st.norm.cdf(z0 + (z0 + z) / (1 - acc * (z0 + z)))
        out.append(float(np.percentile(boot, 100 * q)))
    return out[0], out[1]


# ------------------------------------------------------------------------------------------------- one cell, one test
@dataclass
class Interval:
    procedure: str              # 'hier_boot' | 'draw_t' | 'two_stage' | 'block7' | 'block28' (33-i, D-026)
    estimate: float
    ci95: tuple
    ci90: tuple
    se: float
    df: int | None = None
    boot: np.ndarray | None = None   # bootstrap distribution (bootstrap procedures); p-values are taken from it

    @property
    def is_bootstrap(self) -> bool:
        return self.df is None


PAIRED_PROCS = ("hier_boot", "draw_t", "two_stage")
RATIO_PROCS = ("block7", "block28", "draw_t")


def _draw_t(est_draws: np.ndarray, est: float) -> Interval:
    n = len(est_draws)
    if n < 2:
        raise ValueError("draw_t needs at least 2 draws")
    se = float(est_draws.std(ddof=1) / np.sqrt(n))
    return Interval("draw_t", float(est_draws.mean()), t_interval(est_draws, .95), t_interval(est_draws, .90), se, n - 1)


def _check_draws(have, expected):
    if expected is None:
        raise ValueError("the expected draw ids of the cell are required (A10 F-4: no silent procedure switch)")
    if sorted(have) != sorted(int(d) for d in expected):
        raise ValueError(f"draws {sorted(have)} != expected {sorted(expected)}: a missing draw is an error (F-4)")


def intervals(p, rng: np.random.Generator, B: int = B_MAIN, procs=None, expected_draws=None,
              dropped_pairs: int = 0) -> list[Interval]:
    """The interval(s) of a cell, by the procedure list FIXED PER CELL in the analysis configuration (A10 F-4);
    nothing is chosen from the number of draws. Paired: 'hier_boot', 'draw_t', 'two_stage'. BlockRatio: 'block7',
    'block28', 'draw_t' (draw-level t on the draws' mean run values, df = n_draws - 1; A7/A10 B-2 option).
    `expected_draws`: the cell's evaluation draw ids; a missing or extra draw raises. Unequal seed counts across draws
    raise unless explained by `dropped_pairs` (D-027 §4: failed (draw, seed) pairs dropped, never imputed)."""
    if procs is None:
        raise ValueError("procs must be given: the procedure is fixed per cell (A10 F-4)")
    _check_draws(p.draws.keys(), expected_draws)
    ns = [(v.shape[-1] if isinstance(p, Paired) else v[0].shape[0]) for v in p.draws.values()]
    if len(set(ns)) != 1 and sum(max(ns) - n for n in ns) > dropped_pairs:      # D-027 §1 balance check
        raise ValueError(f"unbalanced seeds across draws {ns} not explained by {dropped_pairs} recorded failed pairs")
    out = []
    if isinstance(p, BlockRatio):
        for pr in procs:
            if pr in BLOCK_PROCS:
                bt = block_bootstrap(p, B, rng, BLOCK_PROCS[pr])
                out.append(Interval(pr, p.estimate(), percentile_ci(bt, .95), percentile_ci(bt, .90), float(bt.std(ddof=1)), None, bt))
            elif pr == "draw_t":
                out.append(_draw_t(np.array([p.scale * (D.sum(1) / N.sum(1)).mean() for _, (D, N) in sorted(p.draws.items())]), p.estimate()))
            else:
                raise ValueError(f"procedure {pr!r} is not defined for a whole-run ratio")
        return out
    est = p.estimate()
    for pr in procs:
        if pr == "hier_boot":
            bt = hier_bootstrap(p, B, rng)
        elif pr == "two_stage":
            bt = two_stage_bootstrap(p, B, rng)
        elif pr == "draw_t":
            out.append(_draw_t(p.draw_means(), est)); continue
        else:
            raise ValueError(f"procedure {pr!r} is not defined for per-window data")
        out.append(Interval(pr, est, percentile_ci(bt, .95), percentile_ci(bt, .90), float(bt.std(ddof=1)), None, bt))
    return out


# ------------------------------------------------------------------------------- 33-i block bootstrap (P-8, D-026)
BLOCK_PROCS = {"block7": 7, "block28": 28}     # D-026 §1: two procedures; each code needs both


def n_blocks(block_days: int, n_days: int = 366) -> int:
    return n_days // block_days                 # 7 -> 52, 28 -> 13 (the remainder joins the last block)


def block_of_day(day, block_days: int = 7, n_days: int = 366) -> np.ndarray:
    """Block index of a day; days past the last full block (364-365 for both 7 and 28) join the last block."""
    return np.minimum(np.asarray(day, int) // block_days, n_blocks(block_days, n_days) - 1)


def block_sums(x, mask=None, day_len: int = 1440, block_days: int = 1, n_days: int = 366) -> np.ndarray:
    """Per-day (block_days = 1, the default) or per-block sums of a per-tick series; masked ticks contribute 0."""
    x = np.asarray(x, float)
    if mask is not None:
        x = np.where(np.asarray(mask, bool), x, 0.0)
    day = np.arange(len(x)) // day_len
    if block_days == 1:
        return np.bincount(day, weights=x, minlength=n_days)[:n_days]
    nb = n_blocks(block_days, n_days)
    return np.bincount(block_of_day(day, block_days, n_days), weights=x, minlength=nb)[:nb]


@dataclass
class BlockRatio:
    """33-i whole-run ratio contrast, at DAY level. draws[d] = (D, N), arrays (n_seeds, n_days): D = day sums of
    (c_arm - c_comparator) (U1 cancels, same seed), N = day sums of c_nc; masked ticks excluded from both.
    Run value = scale * sum D / sum N (scale 100: the whole-run J_exc difference in % J_nc; scale 1 with N = ones:
    a per-day mean, e.g. VM per day); estimate = mean over runs."""
    draws: dict
    scale: float = 100.0

    def __post_init__(self):
        self.draws = {int(k): (np.atleast_2d(np.asarray(D, float)), np.atleast_2d(np.asarray(N, float)))
                      for k, (D, N) in self.draws.items()}
        for k, (D, N) in self.draws.items():
            if D.shape != N.shape or np.any(N.sum(1) <= 0):
                raise ValueError(f"draw {k}: D and N must match and every run needs a positive J_nc")

    @classmethod
    def from_runs(cls, runs: dict, day_len: int = 1440) -> "BlockRatio":
        """runs[(draw, seed)] = (c_arm, c_comparator, c_nc, mask) per tick."""
        by = defaultdict(dict)
        for (d, sd), (ca, cb, cn, m) in runs.items():
            by[int(d)][int(sd)] = (block_sums(np.asarray(ca) - np.asarray(cb), m, day_len), block_sums(cn, m, day_len))
        return cls({d: (np.stack([v[s][0] for s in sorted(v)]), np.stack([v[s][1] for s in sorted(v)])) for d, v in by.items()})

    @property
    def n_draws(self) -> int:
        return len(self.draws)

    def run_values(self) -> np.ndarray:
        return np.concatenate([self.scale * D.sum(1) / N.sum(1) for D, N in self.draws.values()])

    def estimate(self) -> float:
        return float(self.run_values().mean())

    def blocked(self, block_days: int) -> dict:
        """{draw: (D_b, N_b)} with (n_seeds, n_blocks) block sums."""
        out = {}
        for k, (D, N) in self.draws.items():
            idx = block_of_day(np.arange(D.shape[1]), block_days, D.shape[1]); nb = int(idx.max()) + 1
            agg = lambda A: np.stack([np.bincount(idx, a, nb) for a in A])
            out[k] = (agg(D), agg(N))
        return out

    def autocorr(self, lags=(1, 7, 28)) -> dict:
        """D-026 §1 (2), descriptive only, never used to choose: autocorrelation of the per-day paired difference
        (100 D / N, seed-averaged per draw), averaged over draws."""
        out = {}
        for L in lags:
            r = []
            for D, N in self.draws.values():
                x = (100.0 * D / np.where(N > 0, N, np.nan)).mean(0); x = x[np.isfinite(x)] - np.nanmean(x)
                r.append(float((x[:-L] * x[L:]).sum() / (x * x).sum()) if len(x) > L and (x * x).sum() > 0 else np.nan)
            out[L] = float(np.nanmean(r))
        return out


def block_bootstrap(br: BlockRatio, B: int, rng: np.random.Generator, block_days: int = 7) -> np.ndarray:
    """D-023 P-8 / D-026 §1: draws as strata; within a draw, resample the blocks with replacement (the SAME block
    indices for every seed and both arms: D is already the paired difference), then the seeds; recompute every run's
    ratio; statistic = mean over all resampled runs."""
    tot = np.zeros(B); cnt = 0
    for D, N in br.blocked(block_days).values():
        ns, nb = D.shape
        bi = rng.integers(nb, size=(B, nb)); si = rng.integers(ns, size=(B, ns))
        Ds = D[si[:, :, None], bi[:, None, :]].sum(2); Ns = N[si[:, :, None], bi[:, None, :]].sum(2)
        tot += (br.scale * Ds / Ns).sum(1); cnt += ns
    return tot / cnt


def block_intervals(br: BlockRatio, rng: np.random.Generator, B: int = B_33I, procs: dict = BLOCK_PROCS) -> list:
    """The two block procedures only (D-026 §1), in the order block7, block28. The cell's full set (D-027 §1 adds the
    draw-level t) comes from `intervals(..., procs=<cell's list>)`."""
    out = []
    for name, L in procs.items():
        bt = block_bootstrap(br, B, rng, L)
        out.append(Interval(name, br.estimate(), percentile_ci(bt, .95), percentile_ci(bt, .90), float(bt.std(ddof=1)), None, bt))
    return out


def tie_margin(comparator_excess: float) -> float:
    """§A10.2 item 3: max(Delta_K2/2 * comparator excess over U1, 0.25 % J_nc)."""
    return max(DELTA_K2 / 2 * abs(float(comparator_excess)), TIE_ABS)


def required_margin(iv: Interval, alpha: float = ALPHA, power: float = 0.80) -> float:
    """§A10.4: margin needed for 80 % TOST power at a true difference of 0 (2.93 SE normal; 3.67 SE t, df 4)."""
    if iv.df is None:
        f = _st.norm.ppf(1 - alpha) + _st.norm.ppf(1 - (1 - power) / 2)
    else:
        f = _st.t.ppf(1 - alpha, iv.df) + _st.t.ppf(1 - (1 - power) / 2, iv.df)
    return float(f * iv.se)


def tost(iv: Interval, margin: float) -> bool:
    """Equivalence: the 90 % CI inside (-margin, +margin) (alpha = 0.05 per side)."""
    return -margin < iv.ci90[0] and iv.ci90[1] < margin


def _p_boot(boot: np.ndarray, side: str, x: float) -> float:
    B = len(boot)
    n = np.sum(boot <= x) if side == "le" else np.sum(boot >= x)
    return float((1 + n) / (B + 1))


def void_interval(procedure: str, df: int | None = None) -> Interval:
    """No evaluable runs (every run of an arm failed, D-027 §4): estimate 0, CI (-inf, inf), se = inf. Every code
    reads 'inconclusive (run failures: k)' anyway; every p-value is >= 0.5 (TOST, NI, difference), never a pass."""
    inf = float("inf")
    return Interval(procedure, 0.0, (-inf, inf), (-inf, inf), inf, df, None if df is not None else np.array([-inf, inf]))


def zero_spread(iv: Interval) -> bool:
    """se = 0 and a degenerate CI: the paired difference is the same in every run."""
    return iv.se == 0 or (iv.ci95[0] == iv.ci95[1] and iv.ci90[0] == iv.ci90[1])


def identical(iv: Interval) -> bool:
    """Zero spread AND zero difference: the arms are identical in every run (e.g. 0 VM for both arms)."""
    return zero_spread(iv) and iv.estimate == 0


def same_difference(iv: Interval) -> bool:
    """Zero spread with a constant NON-zero difference (A10 recheck item: 'same difference in every run')."""
    return zero_spread(iv) and iv.estimate != 0


def is_void(iv: Interval) -> bool:
    """The undefined interval of `void_interval` (no evaluable runs): never formatted as a number (FR §8.1)."""
    return not np.isfinite(iv.se)


def p_tost(iv: Interval, margin: float) -> float:
    """TOST p-value (max of the two one-sided p-values), for Holm. Bootstrap procedures: percentile p-values from the
    interval's own bootstrap distribution (consistent with its percentile CI); there is NO normal fallback, a
    bootstrap interval without its distribution is an error (orchestrator review O-4). t: Student t, the interval's df."""
    if iv.df is not None:
        if iv.se == 0:                            # limit of the t p-value (2026-12-24): 0 strictly inside, else 1
            return 0.0 if -margin < iv.estimate < margin else 1.0
        lo = _st.t.sf((iv.estimate + margin) / iv.se, iv.df); hi = _st.t.cdf((iv.estimate - margin) / iv.se, iv.df)
        return float(max(lo, hi))
    if iv.boot is None:
        raise ValueError(f"{iv.procedure}: bootstrap p-value needs the bootstrap distribution (Interval.boot)")
    return max(_p_boot(iv.boot, "le", -margin), _p_boot(iv.boot, "ge", margin))


def p_one_sided_lower(iv: Interval) -> float:
    """F1 win p-value, H0: Delta >= 0 (t: cdf(est/se); bootstrap: P(b >= 0)); se = 0 -> 0 if est < 0, else 1."""
    if iv.df is not None:
        if iv.se == 0:
            return 0.0 if iv.estimate < 0 else 1.0
        return float(_st.t.cdf(iv.estimate / iv.se, iv.df))
    if iv.boot is None:
        raise ValueError(f"{iv.procedure}: bootstrap p-value needs the bootstrap distribution (Interval.boot)")
    return _p_boot(iv.boot, "ge", 0.0)


def p_diff(iv: Interval) -> float:
    """Two-sided p-value of H0: Delta = 0 (F3, F4 difference tests), from the interval's own distribution: bootstrap
    2 x min(P(b <= 0), P(b >= 0)) with the +1 correction; t: 2 x t.sf(|est/se|, df). Capped at 1."""
    if iv.df is not None:
        if iv.se == 0:                            # limit: 1 if the difference is exactly 0; 0 if it is a constant shift
            return 1.0 if iv.estimate == 0 else 0.0
        return float(min(1.0, 2.0 * _st.t.sf(abs(iv.estimate) / iv.se, iv.df)))
    if iv.boot is None:
        raise ValueError(f"{iv.procedure}: bootstrap p-value needs the bootstrap distribution (Interval.boot)")
    return float(min(1.0, 2.0 * min(_p_boot(iv.boot, "le", 0.0), _p_boot(iv.boot, "ge", 0.0))))


def p_ni(iv: Interval, margin: float = VM_NI) -> float:
    """Non-inferiority p-value for Holm, H0: Delta >= +margin (VM: arm worse than B0 by at least 1 VM).
    Matches `vm_noninferior` (upper limit of the TWO-sided 95 % CI, A5 issue P-3 reading (a)): p = 2 x the one-sided
    p, capped at 1, so 'p <= 0.05' <=> 'upper 95 % limit <= margin'."""
    if iv.df is not None:
        if iv.se == 0:                            # limit: 0 if below the margin, else 1 (equality: 1, conservative)
            return 0.0 if iv.estimate < margin else 1.0
        p1 = float(_st.t.cdf((iv.estimate - margin) / iv.se, iv.df))
    else:
        if iv.boot is None:
            raise ValueError(f"{iv.procedure}: bootstrap p-value needs the bootstrap distribution (Interval.boot)")
        p1 = _p_boot(iv.boot, "ge", margin)
    return min(1.0, 2.0 * p1)


def vm_noninferior(iv: Interval, margin: float = VM_NI) -> bool:
    """§A10.2 item 1(b): upper limit of the 95 % CI of Delta VM (arm - B0) <= +1 VM per event/revisit."""
    return iv.ci95[1] <= margin


def holm(pvals, alpha: float = ALPHA) -> tuple[np.ndarray, np.ndarray]:
    """Holm step-down: (reject flags, adjusted p-values) in the input order."""
    p = np.asarray(pvals, float); m = len(p)
    o = np.argsort(p, kind="stable"); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * p[i])); adj[i] = run
    return adj <= alpha, adj


def intersection_union(rejects) -> bool:
    """Study-level confirmatory-null statement: every F2 test passes at its own level (A5 Gate 3, accepted by FR)."""
    r = list(rejects)
    return len(r) > 0 and all(bool(x) for x in r)


# ------------------------------------------------------------------------------------------- G2 ceilings (§A4.5)
# Cluster unit per G2 entry unit (orchestrator review O-6; A5 recommendation, FR to rule, A5 protocol report P-13):
#   family units -> configuration; single-configuration (ii) units (33-ii-T5, urban ring 288, comm ring 221) -> day;
#   single-configuration (iii) units (33-iii f31 c35) -> day as well (A1 v2.4 §A4.5, `an4.cell`): 0.077 [0.050, 0.114].
# (day, start minute) clusters (A7 `gate3/percfg.py`, 24 clusters) gave A5 §14.11's [0.038, 0.127]: sensitivity row only.
G2_CLUSTER_RULE = {"family": "key", "single_configuration": "day", "sensitivity_iii_single": ("day", "m0")}
def g2_ceiling(values, clusters, rng: np.random.Generator, B: int = B_G2) -> dict:
    """Per-window mean ceiling with the cluster-bootstrap 95 % CI and the t-interval over cluster means."""
    v = np.asarray(values, float)
    bt = cluster_bootstrap_mean(v, clusters, B, rng)
    lo, hi = percentile_ci(bt, .95)
    cm = cluster_means(v, clusters); tl, th = t_interval(cm, .95)
    return dict(mean=float(v.mean()), lo=lo, hi=hi, t_lo=tl, t_hi=th, n=len(v), n_clusters=len(cm))


CEILING_KEYS = ("mean", "lo", "hi")     # A10 F-1: the ONE ceiling format (g2_ceiling output); lo/hi = cluster bootstrap


def check_ceiling(ce) -> dict:
    """Refuse a ceiling dict without its CI (A10 F-1): needs finite mean, lo, hi with lo <= mean <= hi.
    The pre-2026-12-23 keys boot_lo/boot_hi are refused, never translated."""
    if not isinstance(ce, dict):
        raise ValueError("a G2 ceiling dict is required (A10 F-2)")
    if "boot_lo" in ce or "boot_hi" in ce:
        raise ValueError("old ceiling keys boot_lo/boot_hi: use stats.g2_ceiling's lo/hi (A10 F-1)")
    miss = [k for k in CEILING_KEYS if k not in ce or ce[k] is None or not np.isfinite(float(ce[k]))]
    if miss:
        raise ValueError(f"ceiling dict lacks finite {miss} (A10 F-1)")
    if not ce["lo"] <= ce["mean"] <= ce["hi"]:
        raise ValueError(f"ceiling CI does not contain its mean: {ce}")
    return ce
