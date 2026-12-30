"""Matched-budget accounting (A1 §A7, A6 MB-1..MB-8, FR R4.1, D-019 item 5), owner A6.

`formula(arm_id, ...)` gives the analytic S (persistent floats) and U (learned-parameter writes per simulated hour)
of each arm AS IMPLEMENTED in `cvvbench.estimators`; `declared(arm)` fills the `Budget` of an instance;
tests check declared S against the counted state (state_dict + library + runner buffers) and declared U against
counted writes. `table()` evaluates the frozen knobs per feeder and the +-5 % flags against N3 (MB-5, MB-6).
Differences from the Phase 3 table (A6 §6.2, which predates the code) are listed in the wave-1 report.
"""
from __future__ import annotations

import math

TICKS_PER_HOUR = 60
D_H, R_FP = 8, 4

# frozen per-feeder sizes (A1 v2.3 §A7, A6 Gate 3 C2; D-019)
KNOBS = {
    "case33bw": dict(N_b=110, K=90, k_w={10: 31, 15: 48, 20: 64}, K_GP=9, C_GP=20, d_a=11),
    "mvrural_x2": dict(N_b=97, K=82, k_w={10: 27, 15: 40, 20: 54}, K_GP=9, C_GP=23, d_a=10),
}
TUNED_DIMS = {"B1": 5, "B2": 3, "B3": 4, "B4": 4, "B5": 3, "B6": 4, "B7": 2, "B8": 2, "B9": 4, "B10": 4,
              "N0": 5, "N1": 8, "N2": 5, "N3": 8, "B0": 0, "U1": 0, "U2": 0}
# the sizes an estimator reads from its hp (nl.py K, k_w; gp.py K_GP, C_GP; meta.py d_a); N0 and N2 are key-free
SIZE_KEYS = {"N1": ("K", "k_w"), "N3": ("K", "k_w"), "B9": ("K_GP", "C_GP"), "B10": ("d_a",)}


def size_knobs(arm: str, feeder: str, hp: dict | None = None) -> dict:
    """The frozen sizes of `arm` on `feeder` as hp entries ({} for an arm without sizes); k_w is the entry of the
    hp's C2 (15 if absent, the estimator's default). The ONE source of the sizes for the hp of a run (`with_sizes`)
    and for the reported budget (loader.budget_of), so the two cannot differ (I-103)."""
    keys = SIZE_KEYS.get(arm, ())
    if not keys:
        return {}
    k = KNOBS[feeder]
    C2 = int((hp or {}).get("C2", 15))
    if "k_w" in keys and C2 not in k["k_w"]:
        raise ValueError(f"{feeder} {arm}: no k_w is declared for C2 = {C2} (KNOBS: {sorted(k['k_w'])})")
    return {x: (k["k_w"][C2] if x == "k_w" else k[x]) for x in keys}


def with_sizes(arm: str, feeder: str, hp: dict) -> dict:
    """A copy of hp with the arm's sizes on the feeder (`size_knobs`): the hp an estimator is built with and the hp
    that is hashed (run id, offline state). A size already in hp that differs from the declaration raises; it is
    never overwritten. Arms without sizes: an unchanged copy. Applied wherever the hp of a run is made
    (matrix.to_runspec, tuning.prepare_offline, scripts/run_timing.py) and in loader.budget_of (I-103)."""
    hp = dict(hp)
    for x, v in size_knobs(arm, feeder, hp).items():
        if x in hp and hp[x] != v:
            raise ValueError(f"{feeder} {arm}: hp has {x} = {hp[x]!r}, the declared size is {v} (budget.KNOBS)")
        hp[x] = v
    return hp


def trials(d: int) -> int:
    """D-019 item 5: at least 8 Sobol trials per tuned dimension, rounded up to a power of 2, at least 32."""
    if d <= 0:
        return 0
    return max(32, 2 ** math.ceil(math.log2(8 * d)))


def _parts(m: int):
    n = 2 * m
    return n, m * n, n * n, n * (n + 1) // 2


def fe(m):
    n, mn, nn, sn = _parts(m)
    return 2 * nn + sn, nn * TICKS_PER_HOUR // 15          # Gamma, S_zz (packed), S_phiz; Gamma per 15 ticks


def keypipe(m):
    n, mn, nn, sn = _parts(m)
    return sn + mn + 3 + D_H + R_FP * mn + 2 * D_H          # S_fp, C_fp, acc, h, P_h, standardiser


def formula(arm_id: str, m: int = 6, N_b: int = 110, *, K=90, k_w=48, C2=15, K_GP=9, C_GP=20, d_a=11,
            W_pe=15, L=0, scale=True):
    """(S, U, O): S counts state_dict floats (except the output cache and generator state) + library floats the
    arm keeps online + runner-held buffers (4m differencing; B8 label queue L); U = learned writes per hour."""
    n, mn, nn, sn = _parts(m)
    FS, FU = fe(m)
    buf = 4 * m
    e1 = 1                                                     # e_kappa
    if arm_id == "B2":
        return mn + nn + 1 + e1 + buf, (mn + nn) * TICKS_PER_HOUR, 1
    if arm_id == "B3":
        return mn + sn + W_pe * m + 2 + m + 1 + e1 + buf, (mn + sn) * TICKS_PER_HOUR, 1
    if arm_id == "B4":
        return 2 * (mn + sn) + 3 + e1 + FS + buf, (2 * (mn + sn) + 1) * TICKS_PER_HOUR + FU, N_b
    if arm_id == "B5":
        return mn * N_b + 2 * N_b + 3 + e1 + FS + buf, 2 * TICKS_PER_HOUR + FU, N_b
    if arm_id == "B6":
        return mn * N_b + 3 * N_b + 1 + e1 + FS + buf, (3 * N_b + 1) * TICKS_PER_HOUR + FU, N_b
    if arm_id in ("B7", "B8"):
        return (mn * N_b + 2 * N_b + 6 + e1 + FS + buf + (L if arm_id == "B8" else 0),
                (2 * TICKS_PER_HOUR if scale else 0) + FU, N_b)
    if arm_id == "U1":
        return mn * N_b + 2 * N_b + e1, 0, N_b
    if arm_id == "B9":
        q = K_GP * n
        S = q * (q + 1) // 2 + 2 * m * q + D_H * K_GP + K_GP * (K_GP + 1) // 2 + sn + mn + K_GP + keypipe(m)
        return S + e1 + FS + buf, round(TICKS_PER_HOUR / C_GP * (q * (q + 1) // 2 + m * q)) + FU, N_b
    if arm_id == "B10":
        S = d_a * (D_H + 1) * mn + d_a + d_a * (d_a + 1) // 2 + 3 + d_a * mn + keypipe(m)
        return S + e1 + FS + buf, (d_a + d_a * (d_a + 1) // 2) * TICKS_PER_HOUR + FU, N_b
    if arm_id in ("N0", "N1", "N2", "N3"):
        keyed, meta = arm_id in ("N1", "N3"), arm_id in ("N2", "N3")
        Kk, kw = (K, k_w) if keyed else (1, 1)
        S = Kk * mn + mn + 1 + ((nn + sn + mn) if meta else (sn + mn))
        if keyed:
            S += D_H * K + K + mn + keypipe(m)
        U = mn * TICKS_PER_HOUR + (TICKS_PER_HOUR // C2) * kw * (mn + (D_H if keyed else 0)) + FU
        return S + e1 + FS + buf, U, N_b
    raise KeyError(arm_id)

# ------------------------------------------------------------------------------------- mult-adds per tick (I-090)
# Counting rules (A6_tuning_schedules.md §9.1), applied to the code AS IMPLEMENTED:
#  R1 one multiply or divide (with its addition, if any) = 1; additions, subtractions, comparisons, clip, max/min,
#     argmin/argsort, indexing and copies = 0.
#  R2 product (i x k)(k x j) = i k j; dot of length k = k; outer (i, j) = i j; element-wise product or quotient,
#     scalar x array and x**2 = size of the result; einsum / tensordot = product of all index lengths; kron = size.
#  R3 exp, log, log1p, sqrt, sin, cos = 1 per element. R4 sum, mean, trace = 0.
#  R5 Cholesky n^3/6; Cholesky solve k n^2 (k right-hand sides); LU solve n^3/3 + k n^2; inverse n^3; symmetric
#     eigendecomposition with vectors 4.5 n^3 (~9 n^3 flops, Golub & Van Loan); pinv(hermitian) = eigh + n^3 + 2n^2 + n
#     (numpy: sign move, reciprocal, rescale, reconstruct).
#  Per-chunk work is amortised over the chunk (per-tick average). Data-dependent branches are NOT counted and are
#  listed in the report: B2/B3 trace guard, B3 excitation draw, B10 CUSUM reset; the projection Pi_H is iterative
#  and is declared per Wolfe major iteration (|V| m^2), not per tick.
# "est" = the arm's own work (Estimator.step, incl. the shared F_IV and key pipeline when used); "common" = the
# runner's controller work outside the estimator (dither and box, OFO step; droop law for B1).

LIB_ENTRIES_MAX = {"case33bw": 11, "mvrural_x2": 1}   # entries of one configuration (configs/feeders/*_library.yaml)
N_VERTICES = {"case33bw": 613, "mvrural_x2": 874}     # hull vertex sets (control/projection.py WOLFE3_RATIFIED_SETS)
N_MULT = 2                                            # (load, PV) multipliers per library entry (U1)
B1_PARAMS = 7                                         # A6 §4.2 budget: 7 curve/adaptation parameters (S = 7 + 2m)


def _lin(m):
    n = 2 * m
    eigh = 4.5 * n ** 3
    return dict(n=n, mn=m * n, nn=n * n, chol=lambda k: k ** 3 / 6.0, lu=lambda k, r: k ** 3 / 3.0 + r * k * k,
                eigh=lambda k: 4.5 * k ** 3, pinv=eigh + n ** 3 + 2 * n * n + n)


def _fe_ops(m):
    """F_IV step (Gamma z, two EW sums, pinv refresh every 15 ticks) + A6Arm e_kappa: (array part, scalar part)."""
    L = _lin(m); n, nn = L["n"], L["nn"]
    return 5 * nn + n + (L["pinv"] + n ** 3) / 15.0, 1


def _kp_tick(m):
    n, mn = 2 * m, 2 * m * m
    return 2 * n * n + 2 * mn + m, 1


def _kp_boundary(m):
    n, mn = 2 * m, 2 * m * m
    return n * n + n ** 3 / 3.0 + m * n * n + R_FP * mn + D_H, 9


def _est_ops(arm_id, m, N_b, *, K, k_w, C2, K_GP, C_GP, d_a, W_pe, n_e, scale, output, scale_fit, C_key):
    """(array part, scalar part) of the estimator's mult-adds per tick, per-chunk work amortised."""
    n, mn, nn = 2 * m, 2 * m * m, 4 * m * m
    L = _lin(m)
    if arm_id in ("B0", "U2", "B1", "B_nc"):
        return 0.0, 0.0
    if arm_id == "U1":
        return float(N_MULT * n_e), 0.0
    rls = 4 * nn + 2 * n + 2 * mn                                  # one RLS update on (kappa or phi), shared P
    if arm_id == "B2":
        return float(rls), 0.0
    if arm_id == "B3":
        return rls + W_pe * m * m + L["eigh"](m), 4.0
    fa, fs = _fe_ops(m)
    if arm_id == "B4":
        return fa + 2 * rls + 6 * mn + 2 * m, fs + 9.0
    if arm_id == "B5":
        N = N_b
        return fa + N * mn + 2 * N * m + (7 if scale_fit else 6) * N + m + m * m, fs + 2.0
    if arm_id == "B6":
        N = N_b
        mix = output == "mixture"
        out = N + N * m * m if mix else m * m
        return fa + N * mn + 4 * N * m + 34 * N + out, fs + 5.0
    if arm_id in ("B7", "B8"):
        a = m + 4 * n_e + m * m + ((mn + 3 * m) if scale else 0)
        return fa + a, fs + 2.0 + (6.0 if scale else 0.0)
    ka, ks = _kp_tick(m)
    ba, bs = _kp_boundary(m)
    if arm_id == "B9":
        q = K_GP * n
        chunk = 2 * K_GP ** 2 + 4 * q * q + m * n * n + 3 * m * q + L["chol"](q) + m * q * q + ba + 11 * K_GP
        return fa + ka + nn + mn + K_GP * mn + chunk / C_GP, fs + ks + (bs + 2.0) / C_GP
    if arm_id == "B10":
        d = d_a
        # Phi, r, r.r; P Phi^T, la I, Phi M, inv (m^3), K, K r, K M^T, /la, symmetrise
        tick = d * mn + mn + m * d + m + d * d * m + m * m + m * m * d + m ** 3 + d * m * m + d * m + d * d * m + 2 * d * d
        tick += d * mn                                             # output Theta0 + a . B_hat
        return fa + ka + tick + (ba + (D_H + 1) * d * mn) / C_key, fs + ks + 4.0 + bs / C_key
    if arm_id in ("N0", "N1", "N2", "N3"):
        keyed, meta = arm_id in ("N1", "N3"), arm_id in ("N2", "N3")
        Kk, kw = (K, k_w) if keyed else (1, 1)
        tick = (7 * nn if meta else nn) + 6 * mn + n + (ka if keyed else 0)
        chunk = kw + 2 * m * n * n + mn + nn + n ** 3 / 3.0 + kw * (2 * mn + (D_H if keyed else 0))
        cs = 3.0 + kw * (2 if keyed else 1)
        if keyed:
            chunk += ba + Kk * D_H + 3 * kw + Kk * mn
            cs += bs + 2.0
        return fa + tick + chunk / C2, fs + 3.0 + (ks if keyed else 0) + cs / C2
    raise KeyError(arm_id)


def _common_ops(arm_id, m, *, finite_T_v=False):
    """Controller work outside the estimator, per tick (array part; no scalar ops)."""
    if arm_id == "B_nc":
        return 0.0
    if arm_id == "B1":
        return float(5 * m if finite_T_v else 4 * m)               # slope, two branches, lag; + reference low-pass
    dither_box = 3 * m + (2 * m if arm_id == "B3" else 0)          # box, a_d qmax u; B3: + a_d qmax, ratio test
    return float(dither_box + m * m + 3 * m)                       # OFO step: box, X^T (v - v_ref), rho q, alpha (.)


def mult_adds(arm_id: str, m: int = 6, N_b: int = 110, *, K=90, k_w=48, C2=15, K_GP=9, C_GP=20, d_a=11, W_pe=15,
              n_e=11, scale=True, output="mixture", scale_fit=True, C_key=15, finite_T_v=False, n_vert=613,
              scalars=True) -> dict:
    """Declared mult-adds per tick (rules above): est (learner-specific), common (dither/box + OFO step, or the
    droop law), total = est + common, proj_per_iter = |V| m^2 per Wolfe major iteration of Pi_H (OFO arms with a
    projected estimate; B0's constant X0 = vertex 0 is not projected). scalars=False drops the scalar-only part
    (used by the instrumented test, which sees array operations only)."""
    a, s = _est_ops(arm_id, m, N_b, K=K, k_w=k_w, C2=C2, K_GP=K_GP, C_GP=C_GP, d_a=d_a, W_pe=W_pe, n_e=n_e,
                    scale=scale, output=output, scale_fit=scale_fit, C_key=C_key)
    est = a + (s if scalars else 0.0)
    com = _common_ops(arm_id, m, finite_T_v=finite_T_v)
    proj = 0 if arm_id in ("B0", "B1", "B_nc") else n_vert * m * m
    return dict(est=est, common=com, total=est + com, proj_per_iter=proj)


def declared(arm):
    """Budget of an instance (sizes read from the instance, so that tests compare like with like)."""
    from ..estimators.base import Budget
    aid = arm.arm_id
    kw = dict(m=arm.m, N_b=len(arm.ctx.bank) if getattr(arm, "uses_library", False) else 1)
    if aid == "B3":
        kw["W_pe"] = arm.W
    if aid in ("B7", "B8"):
        kw.update(L=arm.label_delay, scale=arm.scale)
    if aid == "B9":
        kw.update(K_GP=arm.K, C_GP=arm.C)
    if aid == "B10":
        kw["d_a"] = arm.d
    if aid.startswith("N"):
        kw.update(K=arm.K, k_w=arm.kw, C2=arm.C2)
    S, U, O = formula(aid, **kw)
    return Budget(persistent_floats=int(S), writes_per_hour=float(U), offline_configs=int(O),
                  tuned_dims=TUNED_DIMS[aid], flops_per_tick=int(round(mult_adds_of(arm)["est"])))


def mult_adds_kw(arm) -> dict:
    """mult_adds() keywords from an instance's own sizes and hp (like declared())."""
    import numpy as np
    aid = arm.arm_id
    kw = dict(m=arm.m)
    if getattr(arm, "uses_library", False):
        kw["N_b"] = len(arm.ctx.bank)
        kw["n_e"] = int(np.bincount(np.asarray(arm.ctx.bank.cfg)).max())
    if aid == "B3":
        kw["W_pe"] = arm.W
    if aid == "B5":
        kw["scale_fit"] = arm.scale
    if aid == "B6":
        kw["output"] = "mixture" if arm.mix else "map"
    if aid in ("B7", "B8"):
        kw["scale"] = arm.scale
    if aid == "B9":
        kw.update(K_GP=arm.K, C_GP=arm.C)
    if aid == "B10":
        kw.update(d_a=arm.d, C_key=arm.Ck)
    if aid.startswith("N"):
        kw.update(K=arm.K, k_w=arm.kw, C2=arm.C2)
    return kw


def mult_adds_of(arm, **extra) -> dict:
    return mult_adds(arm.arm_id, **{**mult_adds_kw(arm), **extra})


def table(feeder: str = "case33bw", m: int = 6, C2: int = 15):
    """Frozen knobs of `feeder` -> rows (arm, S, S/S_N3, U, U/U_N3, flags)."""
    k = KNOBS[feeder]
    common = dict(m=m, N_b=k["N_b"], K=k["K"], k_w=k["k_w"][C2], C2=C2, K_GP=k["K_GP"], C_GP=k["C_GP"], d_a=k["d_a"])
    S3, U3, _ = formula("N3", **common)
    rows = []
    for a in ("B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3", "U1"):
        extra = {"L": 30} if a == "B8" else {}
        S, U, O = formula(a, **common, **extra)
        fs = "ok" if abs(S / S3 - 1) <= 0.05 else ("L" if S < S3 else "H")
        fu = "ok" if abs(U / U3 - 1) <= 0.05 else ("L" if U < U3 else "H")
        rows.append((a, S, S / S3, U, U / U3, O, trials(TUNED_DIMS[a]), fs, fu))
    return rows


def mult_adds_table(feeder: str = "case33bw", m: int = 6, C2: int = 15) -> list:
    """Frozen knobs of `feeder` -> rows (arm, est, common, total, proj_per_iter) at the default hp (B5 scale_fit,
    B6 mixture, B7/B8 scale, B1 with a finite T_v)."""
    k = KNOBS[feeder]
    kw = dict(m=m, N_b=k["N_b"], K=k["K"], k_w=k["k_w"][C2], C2=C2, K_GP=k["K_GP"], C_GP=k["C_GP"], d_a=k["d_a"],
              n_e=LIB_ENTRIES_MAX[feeder], n_vert=N_VERTICES[feeder], finite_T_v=True)
    rows = []
    for a in ("B_nc", "B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3",
              "U1", "U2"):
        d = mult_adds(a, **kw)
        rows.append((a, round(d["est"]), round(d["common"]), round(d["total"]), d["proj_per_iter"]))
    return rows


if __name__ == "__main__":
    for f in KNOBS:
        print(f"\n== {f}, knobs {KNOBS[f]}")
        print(f"{'arm':5s} {'S':>7s} {'S/S_N3':>7s} {'U/h':>7s} {'U/U_N3':>7s} {'O':>4s} {'T':>3s}  flags")
        for a, S, rs, U, ru, O, T, fs, fu in table(f):
            print(f"{a:5s} {S:7d} {rs:7.3f} {U:7d} {ru:7.3f} {O:4d} {T:3d}  S:{fs} U:{fu}")
        for mm in (6, 12):
            print(f"-- mult-adds per tick, m = {mm}: arm, est, common, total, Pi_H per Wolfe iteration")
            for a, e, c, t, p in mult_adds_table(f, m=mm):
                print(f"{a:5s} {e:8d} {c:6d} {t:8d} {p:7d}")
