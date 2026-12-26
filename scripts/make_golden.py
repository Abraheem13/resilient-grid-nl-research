"""Generate the golden files (tests/golden/). Run only under the pins of cvvbench._env; the orchestrator reviews any
change. Timing draw 2000, non-learning arms only (no outcome values of a learner).

    python scripts/make_golden.py                    print the strict hashes of this platform
    python scripts/make_golden.py --write            write them: on Linux x86-64 tests/golden/timing_draw2000.json (the
                                                     reference); elsewhere tests/golden/<platform>/timing_draw2000.json,
                                                     and only if the tolerance check against Linux passes first
    python scripts/make_golden.py --tolerance --write   (Linux x86-64 only) tests/golden/tolerance_draw2000.json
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
    tag = golden.platform_tag(); ref = tag == golden.REFERENCE_PLATFORM
    if "--tolerance" in sys.argv:
        if not ref:
            sys.exit(f"the tolerance reference is made on {golden.REFERENCE_PLATFORM} only (this is {tag})")
        rec = golden.compute(progress=lambda k: print("  ", k, flush=True))
        if "--write" in sys.argv:
            _write(golden.GOLDEN_DIR / golden.TOLERANCE_NAME, rec)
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
