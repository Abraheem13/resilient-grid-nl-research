"""Screen counts for B1 candidates on the frozen vertex sets (D-028 §4; coordinator request 2026-12-24).
Candidates: a STAND-IN scrambled Sobol sequence (scipy seed 0), because the frozen Sobol seeds need the frozen ROOT
(FreezeError before the freeze). No plant is simulated; no cost, voltage or outcome is computed. Prints counts only.
Usage: python screen_counts.py <feeder> [n_first=64] [cap=256]"""
import sys

import numpy as np
from scipy.stats import qmc

from cvvbench.control import droop
from cvvbench.runner import world

feeder = sys.argv[1]; n_first = int(sys.argv[2]) if len(sys.argv) > 2 else 64; cap = int(sys.argv[3]) if len(sys.argv) > 3 else 256
W = world.get(feeder); V = np.asarray(W.V); qm = W.F.qmax_static(); v_ref = W.F.v_ref
pts = qmc.Sobol(5, scramble=True, seed=0).random_base2(int(np.log2(cap)))
old = new = stable = 0; n_adm = 0; j = 0; first_rej = 0
while j < cap and (j < n_first or n_adm < n_first):
    hp = droop.hp_from_unit(pts[j], v_ref=v_ref); P = droop.DroopParams(**hp, v_ref=v_ref)
    ok = droop.admissible_adaptive(V, qm, P)[0]                      # D-028 screen, all dead-band patterns
    if j < n_first:
        k = qm / (P.d_s - P.d_db)
        old += droop.admissible(V, qm, P, patterns=False)            # pre-D-026 screen (full slope only)
        new += ok
        rho = max(max(abs(np.linalg.eigvals(droop.augmented(X, k, P.gamma_r, P.alpha) if P.alpha > 0 else
                                             (1 - P.gamma_r) * np.eye(len(k)) - P.gamma_r * (k[:, None] * X)))) for X in V)
        stable += rho < 1.0                                          # every vertex stable (full slope, frozen X)
    n_adm += ok; j += 1
print(f"{feeder} v_ref={v_ref}: first {n_first} candidates: old screen pass {old}, D-028 screen pass {new} "
      f"(rejected {n_first - new}), stable at every vertex {stable}; Sobol points drawn to reach {n_first} admissible: "
      f"{j} (admissible {n_adm}, cap {cap})")
