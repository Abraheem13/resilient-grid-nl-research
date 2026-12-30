"""Shared setup: feeder, six topologies, SimBench aggregate shapes (cached outside the repo: ODbL, never committed)."""
import os, pathlib, pickle, tempfile, time
import numpy as np
import hr2

CACHE = pathlib.Path(os.environ.get("HR2_CACHE", pathlib.Path(tempfile.gettempdir()) / "hr2cache"))


def setup():
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "setup.pkl"
    if f.exists():
        return pickle.load(open(f, "rb"))
    from cvvbench.grid import feeders, configs
    from cvvbench.data import simbench_io
    F = feeders.build("case33bw")
    fam = [None] + [c for c in configs.load("case33bw") if c.family == "ii"]
    pls = [hr2.Plant(F, None if c is None else c.spec) for c in fam]
    lm, pm = simbench_io.aggregate_shapes()
    assert len(lm) == 366 * 96
    out = (pls, (np.array(lm), np.array(pm)), ["base"] + [c.label for c in fam[1:]])
    pickle.dump(out, open(f, "wb"))
    return out
