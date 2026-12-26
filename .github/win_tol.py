"""Lists every value beyond the tolerance on this platform, with its inputs."""
import json
from cvvbench.runner import golden
if __name__ == "__main__":
    R = golden.load(golden.GOLDEN_DIR / golden.TOLERANCE_NAME); g = golden.compute()
    bad = golden.compare(R, g)
    print("::notice::n", len(bad), "max_rel", golden.max_rel(R, g))
    for i, x in enumerate(bad[:7]):
        print(f"::notice::{i} {x[:700]}")
