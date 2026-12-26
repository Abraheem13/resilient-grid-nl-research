"""Rebuild and check every frozen input from the pinned SimBench wheel (I-054). Writes nothing into the repository.

    python scripts/build_inputs.py --out <dir>            # rebuild both vertex sets, compare with the frozen files
    python scripts/build_inputs.py --install <file> ...   # copy transferred frozen files into $CVVBENCH_DATA, SHA-checked
    python scripts/build_inputs.py --restore <name>.npy   # no transfer: rebuild + configs/feeders/<name>.low24.bin, SHA-checked

Frozen inputs the runner needs: the two A5 vertex sets (configs/feeders/*.yaml `vertex_set`). Everything else
(profiles, networks, X0, the library) is rebuilt at run time from the wheel and is covered by the AC validation suite and
the golden hashes. For each vertex set the script:
  1. rebuilds it with A5's recipe on the package plant (cvvbench.data.rebuild) and writes <out>/<name>.rebuilt.npy;
  2. if the frozen file is found ($CVVBENCH_DATA or the container scratchpad), checks its SHA-256 against the declaration
     and reports the rebuilt-vs-frozen Hausdorff distance relative to ||X0||_2 (tolerance rebuild.REL_TOL);
  3. prints the verdict. The runner accepts ONLY the frozen bytes (the certificate is tied to them; any other set needs
     A5's test again, D-021). If the frozen file is missing on a host, the fallback is to transfer it (scp) and run
     --install, which checks the SHA-256. The rebuild then shows the host computes the same physics within tolerance.
It also rebuilds the 33-i regime centroids (D-023 RL-11) and checks their SHA-256 against
configs/feeders/case33bw_regimes.yaml; the 16 values are never written.
Exit code 0 = every check passed (or the frozen file is absent and the rebuild ran); 1 = a hash or tolerance failure.
"""
import argparse
import json
import os
import pathlib
import shutil
import sys

if __name__ == "__main__":
    import cvvbench  # noqa: F401  -- pins first
    import numpy as np
    from cvvbench.data import frozen, rebuild
    from cvvbench.grid import feeders
    from cvvbench.runner import world

    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--install", nargs="+"); ap.add_argument("--restore")
    a = ap.parse_args()
    decls = {f: feeders.load_decl(f)["vertex_set"] for f in feeders.FEEDERS}
    if a.restore:
        dest = pathlib.Path(os.environ.get("CVVBENCH_DATA", ""))
        if not os.environ.get("CVVBENCH_DATA") or not dest.is_dir():
            sys.exit("set CVVBENCH_DATA to an existing directory first")
        f, d = next((f, d) for f, d in decls.items() if d["file"] == a.restore)
        low = pathlib.Path(__file__).resolve().parents[1] / "configs" / "feeders" / f"{pathlib.Path(a.restore).stem}.low24.bin"
        tmp = dest / f".{a.restore}.tmp.npy"
        np.save(tmp, rebuild.restore_low24(rebuild.rebuild(rebuild.parts(f)), low.read_bytes()))
        if frozen.sha256(tmp) != d["sha256"]:
            tmp.unlink(); sys.exit(f"FAIL {a.restore}: the restored bytes do not have the declared SHA-256; transfer the file")
        os.replace(tmp, dest / a.restore); print(f"OK   {a.restore} rebuilt and restored in {dest} (SHA-256 verified)")
        sys.exit(0)
    if a.install:
        dest = pathlib.Path(os.environ.get("CVVBENCH_DATA", ""))
        if not str(dest) or not dest.is_dir():
            sys.exit("set CVVBENCH_DATA to an existing directory first")
        want = {d["file"]: d["sha256"] for d in decls.values()}
        bad = 0
        for p in map(pathlib.Path, a.install):
            if p.name not in want:
                print(f"SKIP {p}: not a declared frozen input"); continue
            sha = frozen.sha256(p)
            if sha != want[p.name]:
                print(f"FAIL {p}: SHA-256 {sha[:12]}... != declared {want[p.name][:12]}..."); bad += 1; continue
            shutil.copy2(p, dest / p.name); print(f"OK   {p.name} installed in {dest} (SHA-256 verified)")
        sys.exit(1 if bad else 0)
    if not a.out:
        sys.exit("--out or --install is required")
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    report, fail = {}, False
    for f, d in decls.items():
        W = world.get(f)
        R = rebuild.rebuild(W)
        np.save(out / f"{pathlib.Path(d['file']).stem}.rebuilt.npy", R)
        r = dict(file=d["file"], declared_sha256=d["sha256"], rebuilt_shape=list(R.shape))
        try:
            p = frozen.locate(d["file"], d["sha256"])
            Fz = np.load(p)
            r.update(frozen_path=str(p), frozen_sha_ok=True, rebuilt_sha_equal=bool(Fz.tobytes() == R.tobytes()),
                     **rebuild.compare(Fz, R))
            fail |= not r.get("within_tol", False)
            verdict = "OK (frozen bytes present; rebuild within tolerance)" if r.get("within_tol") else "FAIL (rebuild outside tolerance)"
        except frozen.FrozenInputError as e:
            r.update(frozen_path=None, error=str(e))
            if "mismatch" in str(e):
                fail = True; verdict = "FAIL (frozen file present but SHA-256 differs)"
            else:
                verdict = "FROZEN FILE ABSENT: transfer it and run --install (rebuild written for comparison)"
        report[f] = r
        print(f"{f:10s} {d['file']:16s} |V| {R.shape[0]:4d}  " + (f"Hausdorff {r['hausdorff']:.2e} x ||X0||  " if "hausdorff" in r else "") + verdict)
    from cvvbench.grid import regimes                      # D-023 RL-11: centroids by hash, values never committed
    h = regimes.centroid_sha(); exp = regimes._declared()["centroid_sha256"]
    report["regime_centroids"] = dict(declared_sha256=exp, rebuilt_sha256=h, labels_sha256=regimes.labels_sha(),
                                      ok=h == exp)
    fail |= h != exp
    print(f"{'case33bw':10s} 33-i regime centroids  SHA-256 {h[:12]}...  " +
          ("OK (matches the declared hash)" if h == exp else f"FAIL (declared {exp[:12]}...)"))
    (out / "build_inputs_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8", newline="\n")
    sys.exit(1 if fail else 0)
