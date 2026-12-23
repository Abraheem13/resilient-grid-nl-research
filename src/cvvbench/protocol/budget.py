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
                  tuned_dims=TUNED_DIMS[aid])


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


if __name__ == "__main__":
    for f in KNOBS:
        print(f"\n== {f}, knobs {KNOBS[f]}")
        print(f"{'arm':5s} {'S':>7s} {'S/S_N3':>7s} {'U/h':>7s} {'U/U_N3':>7s} {'O':>4s} {'T':>3s}  flags")
        for a, S, rs, U, ru, O, T, fs, fu in table(f):
            print(f"{a:5s} {S:7d} {rs:7.3f} {U:7d} {ru:7.3f} {O:4d} {T:3d}  S:{fs} U:{fu}")
