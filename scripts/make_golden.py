"""Generate the golden files (tests/golden/). Run only under the pins of cvvbench._env; the orchestrator reviews any
change. Timing draw 2000, non-learning arms only (no outcome values of a learner).

    python scripts/make_golden.py                    print the strict hashes of this platform
    python scripts/make_golden.py --write            write them: on Linux x86-64 tests/golden/timing_draw2000.json (the
                                                     reference); elsewhere tests/golden/<platform>/timing_draw2000.json,
                                                     and only if the tolerance check against Linux passes first
    python scripts/make_golden.py --tolerance --write   (Linux x86-64 only) tests/golden/tolerance_draw2000.json; after
                                                     the freeze tests/golden/tolerance_postfreeze_draw2000.json (with
                                                     vm_flag and v_int)
    python scripts/make_golden.py --limits --write      (Linux x86-64 only) tests/golden/violation_limits.json
    python scripts/make_golden.py --post-freeze-check --results <dir> | --out <file>
                                                     any platform, after the freeze only: the golden episodes with
                                                     vm_flag and v_int against the Linux post-freeze reference; writes
                                                     the result (default <dir>/../postfreeze_check.json, which
                                                     launch.py requires); exit 0 = pass
"""
import json
import sys

import cvvbench  # noqa: F401
from cvvbench.runner import golden
from cvvbench.runner.run_one import RunSpec, run

CASES, key = golden.CASES, golden.key


def compute():
    out = {}
    for f, c, a, hp, d in CASES:
        r = run(RunSpec(f, c, 2000, 0, a, days=d + 1, hp=hp), first_day=d)
        out[key(f, c, a, d)] = dict(spec=r["spec"], first_day=d, traj_sha256=r["traj_sha256"], status=r["status"])
    return out


def _write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print("wrote", p)


if __name__ == "__main__":
    from cvvbench.runner import manifest
    tag = golden.platform_tag(); ref = tag == golden.REFERENCE_PLATFORM
    if "--post-freeze-check" in sys.argv:
        import pathlib
        if "--out" in sys.argv:
            out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
        elif "--results" in sys.argv:
            out = golden.result_path(sys.argv[sys.argv.index("--results") + 1])
        else:
            sys.exit("REFUSED: give --results <results folder> (result next to it) or --out <file>")
        try:
            res = golden.run_postfreeze_check(out, progress=lambda k: print("  ", k, flush=True))
        except golden.PostFreezeCheckError as e:
            sys.exit(f"REFUSED: {e}")
        print(("POST-FREEZE GOLDEN CHECK PASSED" if res["passed"] else "POST-FREEZE GOLDEN CHECK FAILED")
              + f" on {res['platform']}: {res['n_differences']} differences, largest relative {res['max_rel']:.1e};"
              + f" result {out}")
        for x in res["differences"][:20]:
            print("  ", x)
        sys.exit(0 if res["passed"] else 1)
    if "--limits" in sys.argv:
        if not ref:
            sys.exit(f"the limit reference is made on {golden.REFERENCE_PLATFORM} only (this is {tag})")
        v = golden.limit_values()
        if "--write" in sys.argv:
            _write(golden.GOLDEN_DIR / golden.LIMITS_NAME, v)
        sys.exit(0)
    if "--tolerance" in sys.argv:
        if not ref:
            sys.exit(f"the tolerance reference is made on {golden.REFERENCE_PLATFORM} only (this is {tag})")
        rec = golden.compute(progress=lambda k: print("  ", k, flush=True))
        if "--write" in sys.argv:
            post = manifest.frozen()
            if post and golden.check_complete_after_freeze(rec):
                sys.exit("after the freeze every episode must carry vm_flag and v_int")
            _write(golden.GOLDEN_DIR / (golden.POSTFREEZE_NAME if post else golden.TOLERANCE_NAME), rec)
        sys.exit(0)
    if "--write" in sys.argv and not ref:
        bad = golden.compare(golden.load(golden.GOLDEN_DIR / golden.TOLERANCE_NAME), golden.compute())
        if bad:
            sys.exit(f"REFUSED: {len(bad)} differences beyond {golden.REL_TOL:g} against Linux; no file for {tag}:\n"
                     + "\n".join(bad[:20]))
    g = compute()
    if "--write" in sys.argv:
        _write((golden.GOLDEN_DIR / golden.GOLDEN_NAME) if ref else (golden.GOLDEN_DIR / tag / golden.GOLDEN_NAME), g)
    print(json.dumps({k: v["traj_sha256"][:16] for k, v in g.items()}, indent=1))
