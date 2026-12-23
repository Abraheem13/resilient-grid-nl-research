"""Family-(i) regime centroids for the 33-i mixture visits (A6_tuning_schedules.md §2; A7 G1 §3.3), rebuilt at run time.

A7 ran sklearn k-means (K = 8, n_init = 10, random_state = 0) on the standardised hourly [total load, total PV] of the
2016 profiles and froze the snapshot nearest each centroid (configs/feeders/case33bw_library.yaml). sklearn is not a
project dependency and nothing SimBench-derived is committed, so the centroids are rebuilt here by plain Lloyd
iterations started at A7's 8 representative hours. A k-means solution is a Lloyd fixed point, so this returns A7's
partition when it converges to it; tests/test_d022.py checks the labels against A7's pickle (all 8,784 hours).

Centroids are returned in multiplier units: (total load / peak load, PV / rated) = (lm, pm) of
`simbench_io.aggregate_shapes()`, i.e. the hourly-mean multipliers averaged over the hours of each regime. Both
features are proportional to A7's, and standardisation is affine, so the partition is the same.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ..data import simbench_io


def hourly_features() -> np.ndarray:
    lm, pm = simbench_io.aggregate_shapes()
    T = len(lm) - len(lm) % 4
    return np.stack([lm[:T].reshape(-1, 4).mean(1), pm[:T].reshape(-1, 4).mean(1)], 1)


@lru_cache(maxsize=1)
def centroids(max_iter: int = 300) -> tuple[np.ndarray, np.ndarray]:
    """(centroids (8, 2) in multiplier units, hourly labels (8784,))."""
    from . import library
    H = hourly_features()
    Z = (H - H.mean(0)) / H.std(0)
    reps = library.decl("case33bw")["family_i_snapshots"]
    C = Z[[(int(t) - 2) // 4 for t in reps]].copy()                # A7: rep = 4 h + 2
    lab = None
    for _ in range(max_iter):
        new = np.argmin(((Z[:, None, :] - C[None]) ** 2).sum(-1), 1)
        if lab is not None and np.array_equal(new, lab):
            break
        lab = new
        C = np.array([Z[lab == k].mean(0) for k in range(len(C))])
    else:
        raise RuntimeError("Lloyd iterations did not converge")
    cen = np.array([H[lab == k].mean(0) for k in range(len(C))])
    return cen, lab
