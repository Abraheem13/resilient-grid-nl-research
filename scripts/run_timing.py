"""7-day timing checkpoint (A1 §A17 item 3; D-019 C3): every arm, 1 seed x 7 d on the timing draw 2000, 3 repeats,
median reported with the maximum. Prints TIMING ONLY (no outcome field exists before the freeze).

    python scripts/run_timing.py --out <dir> [--arms B0 U2 ...] [--repeats 3] [--days 7] [--workers 1]
"""
import argparse
import json
import pathlib
import statistics

if __name__ == "__main__":
    import cvvbench  # noqa: F401  -- pins first
    from cvvbench.runner.run_one import RunSpec, run

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--arms", nargs="+", default=["B0", "U2"])
    ap.add_argument("--repeats", type=int, default=3); ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    cells = [("case33bw", "33-ii"), ("mvrural_x2", "MV-mix")]
    res = {}
    for f, c in cells:
        for arm in a.arms:
            hp = {"refresh": 15} if (arm == "U2" and c == "MV-mix") else {}
            xs = [run(RunSpec(f, c, 2000, 0, arm, days=a.days, hp=hp))["cpu_loop_s_per_day"] for _ in range(a.repeats)]
            res[f"{f}/{c}/{arm}"] = dict(median=statistics.median(xs), max=max(xs), runs=xs)
            print(f"{f:10s} {c:7s} {arm:4s} median {statistics.median(xs):.3f}  max {max(xs):.3f} CPU-s/day")
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(a.out) / "timing.json").write_text(json.dumps(res, indent=1))
