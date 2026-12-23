"""Statistics of the pre-registration (A1 v2.3 §A8.4, §A10.2-§A10.4; A5 Gate 3 C6), owner A5.

Data model. A paired contrast in one cell is held as `Paired`: for every evaluation draw, an array of shape
(n_windows, n_seeds) of per-window differences Delta = x(arm) - x(comparator) in % J_nc (windows are shared by the
seeds of a draw, A1 §A10.4 correction: the schedule stream is keyed on the draw, not the seed). A whole-run endpoint
(33-i J_exc, MV-mix background) has n_windows = 1. The point estimate is the per-window mean over all
(draw, window, seed) units (aggregation rule, FR Gate 3 item 1).

Procedures
  5-draw cells (33-ii, 33-iii):  paired hierarchical bootstrap (draws, then seeds within draws), B = 10,000,
                                 percentile CI; robustness: draw-level t-interval (df = n_draws - 1) on the draw means.
                                 A win, tie or non-inferiority needs BOTH (else "inconclusive", §A10.2 item 7).
  3-draw cells (33-i, MV-mix):   two-stage bootstrap, draws as strata: windows resampled within each draw, then seeds
                                 within each resampled window; the TOST uses this CI (A5 Gate 3 C6, text as given).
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
B_G2 = 2_000
DELTA_K2 = 0.15
FLOOR = 0.5                 # % J_nc
TIE_ABS = 0.25              # % J_nc
VM_NI = 1.0                 # VM per event / revisit
STATS_ENTROPY = 20261223    # placeholder: to be frozen in prereg/thresholds.yaml with ROOT (A5 issue P-5)


def analysis_rng(tag: str, entropy: int = STATS_ENTROPY) -> np.random.Generator:
    """One independent, reproducible generator per analysis tag (e.g. '33-iii|OC-6|N3-vs-B6')."""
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
    """Draws fixed as strata; within each draw resample windows, then seeds within each resampled window."""
    arrs = [v for _, v in sorted(p.draws.items())]; out = np.empty(B)
    for b in range(B):
        tot = 0.0; cnt = 0
        for a in arrs:
            nw, ns = a.shape
            wi = rng.integers(nw, size=nw); si = rng.integers(ns, size=(nw, ns))
            tot += a[wi[:, None], si].sum(); cnt += nw * ns
        out[b] = tot / cnt
    return out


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
    procedure: str              # 'hier_boot' | 'draw_t' | 'two_stage'
    estimate: float
    ci95: tuple
    ci90: tuple
    se: float
    df: int | None = None


def intervals(p: Paired, rng: np.random.Generator, B: int = B_MAIN) -> list[Interval]:
    """The pre-registered interval(s) for a cell: 5-draw -> [hier_boot, draw_t]; otherwise [two_stage]."""
    est = p.estimate()
    if p.n_draws >= 5:
        bt = hier_bootstrap(p, B, rng)
        dm = p.draw_means(); n = len(dm)
        se_t = float(dm.std(ddof=1) / np.sqrt(n))
        return [Interval("hier_boot", est, percentile_ci(bt, .95), percentile_ci(bt, .90), float(bt.std(ddof=1))),
                Interval("draw_t", float(dm.mean()), t_interval(dm, .95), t_interval(dm, .90), se_t, n - 1)]
    bt = two_stage_bootstrap(p, B, rng)
    return [Interval("two_stage", est, percentile_ci(bt, .95), percentile_ci(bt, .90), float(bt.std(ddof=1)))]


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


def p_tost(iv: Interval, margin: float, boot: np.ndarray | None = None) -> float:
    """TOST p-value (max of the two one-sided p-values), for Holm. Bootstrap: shifted percentile p-values from the
    bootstrap distribution; t: Student t with the interval's df."""
    if iv.df is not None:
        lo = _st.t.sf((iv.estimate + margin) / iv.se, iv.df); hi = _st.t.cdf((iv.estimate - margin) / iv.se, iv.df)
        return float(max(lo, hi))
    if boot is None:
        z = _st.norm
        return float(max(z.sf((iv.estimate + margin) / iv.se), z.cdf((iv.estimate - margin) / iv.se)))
    B = len(boot)
    lo = (1 + np.sum(boot <= -margin)) / (B + 1); hi = (1 + np.sum(boot >= margin)) / (B + 1)
    return float(max(lo, hi))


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
def g2_ceiling(values, clusters, rng: np.random.Generator, B: int = B_G2) -> dict:
    """Per-window mean ceiling with the cluster-bootstrap 95 % CI and the t-interval over cluster means."""
    v = np.asarray(values, float)
    bt = cluster_bootstrap_mean(v, clusters, B, rng)
    lo, hi = percentile_ci(bt, .95)
    cm = cluster_means(v, clusters); tl, th = t_interval(cm, .95)
    return dict(mean=float(v.mean()), boot_lo=lo, boot_hi=hi, t_lo=tl, t_hi=th, n=len(v), n_clusters=len(cm))
