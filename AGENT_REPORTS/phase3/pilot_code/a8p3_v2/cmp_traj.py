# Numerical agreement of closed-loop trajectories between projection variants (no control cost computed).
import numpy as np, json, os
def load(f): return np.load(f) if os.path.exists(f) else None
out = []
pairs = [(f'traj/c33_{a}_fix1e-6.npz', f'traj/c33_{a}_fix1e-12.npz', f'{a}: fix 1e-6 vs fix 1e-12') for a in ('B0', 'B2', 'B6', 'U2')]
pairs += [(f'traj/c33_{a}_fix1e-12.npz', f'traj/c33_{a}_a5.npz', f'{a}: fix 1e-12 vs A5 original') for a in ('B0', 'B2', 'U2')]
pairs += [(f'traj/c33_{a}_fix1e-6.npz', f'traj/c33_{a}_a5.npz', f'{a}: fix 1e-6 vs A5 original') for a in ('B0', 'B2', 'U2')]
pairs += [('traj/c33_B6_fix1e-6_1d.npz', 'traj/c33_B6_a5_1d.npz', 'B6 (1 d): fix 1e-6 vs A5 original')]
for f1, f2, lab in pairs:
    A, B = load(f1), load(f2)
    if A is None or B is None: out.append(dict(pair=lab, missing=True)); continue
    n = min(len(A['q']), len(B['q'])); dq = np.abs(A['q'][:n] - B['q'][:n])/A['qmax'][None, :]
    m = min(len(A['X']), len(B['X'])); dX = max(np.linalg.norm(A['X'][k] - B['X'][k]) for k in range(m))/float(A['n0'])
    out.append(dict(pair=lab, ticks=int(n), max_dq_over_Qmax=float(dq.max()), max_dXc_over_normX0_frob=float(dX)))
for o in out: print(json.dumps(o))
