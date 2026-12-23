"""I-059 / D-020 item 7: CPU time of offline_init for every offline arm, at the frozen sizes (m = 6, n = 12,
N_b and knobs of protocol.budget.KNOBS, E_off = 200, one 1,440-tick recorded day, N_pass = 3 where iterative).

SYNTHETIC DATA ONLY (D-019 item 7): random linear library and random recorded day, not taken from any feeder,
schedule, tuning or evaluation draw. Prints CPU seconds only; no estimate, cost or error quantity is computed.
Usage: OMP_NUM_THREADS=1 nice python time_offline_init.py <feeder knob set> <arm> [E_off] [reps] [C2]
"""
import os
import sys
import time

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np  # noqa: E402

from cvvbench.estimators import base  # noqa: E402
from cvvbench.estimators.common import Library, Recorded  # noqa: E402
from cvvbench.estimators.registry import ARMS  # noqa: E402
from cvvbench.protocol.budget import KNOBS  # noqa: E402

M, T = 6, 1440


def synthetic(N_b, seed=0):
    r = np.random.default_rng(seed)
    n = 2 * M
    X0 = 0.05 * np.eye(M) + 0.01 * r.standard_normal((M, M))
    R0 = 0.02 * np.eye(M) + 0.005 * r.standard_normal((M, M))
    Th0 = np.hstack([X0, R0])
    th = np.array([Th0 + 0.01 * r.standard_normal((M, n)) for _ in range(N_b)])
    th[0] = Th0
    lib = Library(thetas=th, cfg=np.arange(N_b) // 5, feat=r.uniform(-1, 1, (N_b, 2)), mult=r.uniform(0.2, 1, (N_b, 2)),
                  base_cfg=0)
    ctx = base.Context(feeder="synthetic", m=M, X0=X0, R0=R0, vertices=th[:, :, :M], bank=lib, S=np.full(M, 0.7),
                       v_ref=1.0, a_d=0.1, sigma_n=2e-3)
    rec = Recorded(kappa=0.05 * r.standard_normal((T, n)), resid=1e-4 * r.standard_normal((T, M)),
                   p=np.abs(0.3 + 0.05 * r.standard_normal((T, M))), v=1 + 0.01 * r.standard_normal((T, M)),
                   minute=np.arange(T) % 1440)
    return ctx, rec


def hp_for(arm, kn, C2):
    if arm in ("N1", "N3"):
        return dict(K=kn["K"], k_w=kn["k_w"][C2], C2=C2)
    if arm in ("N0", "N2"):
        return dict(C2=C2)
    if arm == "B9":
        return dict(K_GP=kn["K_GP"], C_GP=kn["C_GP"])
    if arm == "B10":
        return dict(d_a=kn["d_a"])
    return {}


def main():
    feeder, arm = sys.argv[1], sys.argv[2]
    E_off = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    reps = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    C2 = int(sys.argv[5]) if len(sys.argv) > 5 else 15
    kn = KNOBS[feeder]
    ctx, rec = synthetic(kn["N_b"])
    ts = []
    for k in range(reps):
        a = ARMS[arm](hp_for(arm, kn, C2), ctx, np.random.default_rng(5))
        t0 = time.process_time()
        a.offline_init(rec, np.random.default_rng(11 + k), E_off=E_off, N_pass=3)
        ts.append(time.process_time() - t0)
    print(f"{feeder} {arm} C2={C2} E_off={E_off} cpu_s " + " ".join(f"{x:.1f}" for x in ts) + f" median {np.median(ts):.1f}")


if __name__ == "__main__":
    main()
