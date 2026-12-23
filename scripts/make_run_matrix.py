"""Write the run matrix (A1 §A6.2) for the freeze package. A1 owns prereg/; this script writes wherever --out says.

    python scripts/make_run_matrix.py --decision <timing out>/projection_decision.json --out prereg/run_matrix.yaml
           [--seeds 10] [--mv-months 12] [--secondaries 2 3] [--draft]
--draft allows a missing decision file (projection 'PENDING_CHECKPOINT') for review copies only."""
import argparse
import pathlib

if __name__ == "__main__":
    import cvvbench  # noqa: F401
    from cvvbench.runner import matrix
    ap = argparse.ArgumentParser()
    ap.add_argument("--decision"); ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=10); ap.add_argument("--mv-months", type=int, default=12)
    ap.add_argument("--secondaries", type=int, nargs="*", default=[]); ap.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    doc = matrix.generate(a.decision, a.seeds, a.mv_months, tuple(a.secondaries), draft=a.draft)
    matrix.write(doc, pathlib.Path(a.out))
    print(f"{a.out}: {doc['n_runs']} runs, projection {doc['projection']}")
    for k, v in doc["summary"].items():
        print(f"  {k:32s} {v['runs']:5d} runs  {len(v['arms']):2d} arms")
