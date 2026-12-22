"""One run = (feeder, cell, draw, seed, arm). Shared loop for every arm (A6 §2.2; A8 §2), D-018 box, checkpoints.

Before the freeze (no valid prereg/SHA256SUMS) the run is TIMING ONLY: only the timing draw 2000 is accepted (the seed
tree refuses any other), and manifest.json carries timing, numerical-health counters and the strict trajectory hash,
never a cost, voltage, violation or box-change field (PHASE4_BRIEF). After the freeze, per-day trace files are written
for protocol/metrics (A5).
"""
from __future__ import annotations

import dataclasses
import hashlib
import importlib
import pathlib
import time
from dataclasses import dataclass, field

import numpy as np

from .. import _env
from ..control import droop, ofo
from ..control.projection import Projector
from ..data import exo, schedules, seeds
from ..estimators import base
from ..estimators.reference_arms import B0, U2
from . import checkpoint, manifest, world

T_CPU = time.process_time


@dataclass(frozen=True)
class RunSpec:
    feeder: str
    cell: str
    draw: int
    seed: int
    arm: str
    days: int = 365
    hp: dict = field(default_factory=dict)
    a_d: float = 0.10
    sigma_n: float = 2e-3
    projection: str = "wolfe2"
    abst_rel: float = 1e-6
    label_latency: int | None = None      # B7: 0; B8: minutes, or None = infinity
    ckpt_days: int = 30
    d4_every: int = 15                    # A1 §A9 D4: 15-min checkpoints (costs ~0.12 CPU-s/day per arm; issue OI-6)
    analysis_family: str = "timing"
    cell_role: str = "timing"
    allow_unratified_projection: bool = False   # tests/timing only (wolfe3 before A5's ratification)

    def canonical(self) -> dict:
        return dataclasses.asdict(self)


class RunAborted(RuntimeError):
    def __init__(self, status, msg):
        super().__init__(msg); self.status = status


def _estimator(spec: RunSpec, ctx, rng):
    if spec.arm in ("B_nc", "B1"):
        return None
    reg = {"B0": B0, "U2": U2}
    try:                                                   # A6's arms register themselves here (A6-owned module)
        reg.update(importlib.import_module("cvvbench.estimators.registry").ARMS)
    except ModuleNotFoundError:
        pass
    if spec.arm not in reg:
        raise KeyError(f"arm {spec.arm} not implemented")
    return reg[spec.arm](spec.hp, ctx, rng)


def _day_exo(W, sp, ex, day):
    """Element-level injections for one simulated day (1440 ticks)."""
    blk = ex.day_block(day)
    t0 = day * 1440; F = W.F
    if F.name == "case33bw":
        lm = exo.interp15(W.prof["lm"], t0, 1440)[:, 0]; pm = exo.interp15(W.prof["pm"], t0, 1440)[:, 0]
        L = lm[:, None] * blk["load_mult"]
        Lp = F.net.load.p_mw.values[None, :] * L; Lq = F.net.load.q_mvar.values[None, :] * L
        Gp = np.clip(pm[:, None] * blk["pv_mult"], 0.0, 1.1) * W.pv_rating[None, :]
    else:
        Lp = exo.interp15(W.prof["Lp"], t0, 1440) * blk["load_mult"]
        Lq = exo.interp15(W.prof["Lq"], t0, 1440) * blk["load_mult"]
        Gp = exo.interp15(W.prof["Gp"], t0, 1440)
        pv = W.pv_mask
        Gp[:, pv] = np.clip(Gp[:, pv] * blk["pv_mult"], 0.0, 1.1 * W.pv_rating[pv][None, :])
    p_der = np.stack([Gp[:, ix].sum(1) for ix in F.der_sgens], 1)
    return Lp, Lq, Gp, p_der, blk["noise"], blk["dither_u"]


def run(spec: RunSpec, run_dir: pathlib.Path | None = None, *, return_trace: bool = False, stop_after_day: int | None = None,
        leak_probe: bool = False) -> dict:
    _env.check(strict=True)
    is_frozen = manifest.frozen()
    timing_only = not is_frozen
    if timing_only and spec.draw != seeds.TIMING_DRAW:
        raise seeds.FreezeError(f"draw {spec.draw} refused before the freeze (timing draw {seeds.TIMING_DRAW} only)")
    if return_trace and timing_only and spec.arm in manifest.LEARNING_ARMS:
        raise PermissionError("no trace of a learning arm before the freeze")
    c_setup = T_CPU()
    W = world.get(spec.feeder)
    F = W.F; m = len(F.der_buses)
    sched = schedules.generate(spec.cell, spec.draw)
    if schedules.CELLS[spec.cell].feeder != spec.feeder:
        raise ValueError("cell/feeder mismatch")
    ex = exo.ExoStreams(spec.feeder, spec.cell, spec.draw, spec.seed, n_load=W.n_load, n_pv=int(W.pv_mask.sum()), m=m,
                        sigma_n=spec.sigma_n)
    a_d = 0.0 if spec.arm in ("B_nc", "B1") else spec.a_d
    ctx = base.Context(feeder=spec.feeder, m=m, X0=W.X0, R0=W.R0, vertices=W.V, bank=None, S=F.S, v_ref=F.v_ref,
                       a_d=a_d, sigma_n=spec.sigma_n)
    est = _estimator(spec, ctx, seeds.arm_rng(spec.feeder, spec.cell, spec.draw, spec.seed, spec.arm))
    proj = None if est is None else Projector(W.V, W.x0_norm, spec.projection, spec.abst_rel,
                                              allow_unratified=spec.allow_unratified_projection)
    P = ofo.OFOParams.frozen(W.X0, F.rho_bar, F.alpha_bar, F.v_ref, a_d)
    dP = droop.DroopParams(**{"d_db": 0.02, "d_s": 0.08, "gamma_r": 0.5, **spec.hp}, v_ref=F.v_ref) if spec.arm == "B1" else None
    access = est.access if est is not None else base.Access.NONE
    # D4 diagnostic (A1 §A9): every 15 ticks the true X, its distance to the hull (delta_out audit, own projector so the
    # arm's warm start is untouched) and ||X_c - X_true||. Computed in every mode (timing realism), stored after the freeze.
    proj_d4 = Projector(W.V, W.x0_norm, "wolfe2", spec.abst_rel) if est is not None else None
    const_ok = False
    # ---- state (possibly resumed) ----
    st = dict(day=0, q_c=np.zeros(m), prev=None, digest=hashlib.sha256(b"cvvbench-traj-v1").hexdigest(),
              box_change=0, cpu=dict(plant=0.0, sens=0.0, est=0.0, proj=0.0, ofo=0.0, d4=0.0, other=0.0), const_ok=False)
    Vw = [None] * len(W.plants)
    if run_dir is not None:
        ck = checkpoint.latest(run_dir)
        if ck is not None:
            _, s = ck
            st.update(day=int(s["day"]), q_c=np.asarray(s["q_c"], float), digest=str(s["digest"]),
                      box_change=int(s["box_change"]), cpu={k: float(v) for k, v in s["cpu"].items()},
                      const_ok=bool(s["const_ok"]), prev=None if s.get("prev") is None else {k: np.asarray(v) for k, v in s["prev"].items()})
            for k, v in (s.get("Vw") or {}).items():
                Vw[int(k)] = np.asarray(v)
            if est is not None:
                est.load_state_dict(s.get("est", {}))
                proj.load_state_dict(s["proj"]); proj_d4.load_state_dict(s["d4proj"])
    const_ok = st["const_ok"]
    c_setup = T_CPU() - c_setup
    trace = {k: [] for k in ("q_c", "q", "d", "qmax", "v_true", "box_change", "config", "d4")} if (return_trace or not timing_only) else None
    status = "OK"; q_c = st["q_c"]; prev = st["prev"]; digest = st["digest"]; nbc = st["box_change"]; acc = st["cpu"]
    try:
        for day in range(st["day"], spec.days):
            a0 = T_CPU()
            Lp, Lq, Gp, p_der, noise, u = _day_exo(W, spec, ex, day)
            cfg_day = sched.config[day * 1440:(day + 1) * 1440]
            hday = hashlib.sha256(bytes.fromhex(digest))
            acc["other"] += T_CPU() - a0
            for k in range(1440):
                t = day * 1440 + k
                a = T_CPU()
                qmax = F.qmax(p_der[k])
                if spec.arm == "B_nc":
                    q = np.zeros(m); d = np.zeros(m); bc = False
                elif spec.arm == "B1":
                    q = droop.applied(q_c, qmax); d = np.zeros(m); bc = False
                else:
                    q_c, q, d, bc = ofo.enter_tick(q_c, qmax, a_d, u[k])
                nbc += bc
                qc_t = q_c
                ci = int(cfg_day[k]); Pl = W.plants[ci]
                S = Pl.S_from(Lp[k], Lq[k], Gp[k], q_der=q)
                Vn = Pl.solve(S, Vw[ci]); Vw[ci] = Vn
                if Pl.balance_residual(Vn, S) > 1e-8:
                    raise RunAborted("SOLVER_FAIL", f"power-balance residual at tick {t}")
                v_true = Pl.vm_der(Vn); v = v_true + noise[k]
                b = T_CPU(); acc["plant"] += b - a
                if est is not None:
                    Xt = None
                    if base.Access.TRUTH in access and est.wants_truth(t):
                        Xt = Pl.sens_q(Vn)
                        if leak_probe:
                            Xt = Xt * 1.5
                    c = T_CPU(); acc["sens"] += c - b
                    if prev is None:
                        y = phi = z = None
                    else:
                        y = v - prev["v"]; phi = np.r_[q - prev["q"], p_der[k] - prev["p"]]; z = np.r_[d - prev["d"], p_der[k] - prev["p"]]
                    obs = base.Obs(t=t, v=v, q=q, q_c=q_c, d=d, p=p_der[k], qmax=qmax, y=y, phi=phi, z=z,
                                   minute_of_day=k, day_of_year=day)
                    lab = int(sched.config[t - spec.label_latency]) if (spec.label_latency is not None and t >= spec.label_latency) else 0
                    if leak_probe:
                        lab = (lab + 7) % len(W.cfgs)
                    priv = base.privileged_view(access, label=lab,
                                                label_tick=None if spec.label_latency is None else t - spec.label_latency,
                                                regime=(ci + 7) % len(W.cfgs) if leak_probe else ci, multipliers=None, X_true=Xt)
                    Xh = est.step(obs, priv)
                    try:
                        base.check_output(Xh, m)
                    except (TypeError, FloatingPointError) as e:
                        raise RunAborted("ESTIMATOR_FAIL", str(e))
                    d_ = T_CPU(); acc["est"] += d_ - c
                    if est.constant_estimate:
                        if not const_ok:                         # cut 2: exact only for the constant X0 (= vertex 0)
                            if not np.array_equal(Xh, W.V[0]):
                                raise RunAborted("CERT_BREACH", "constant estimate is not vertex 0")
                            const_ok = True
                        Xc = Xh
                    else:
                        try:
                            Xc = proj(Xh)
                        except AssertionError as e:              # wolfe2 condition (b): weights invalid
                            raise RunAborted("CERT_BREACH", str(e))
                    e_ = T_CPU(); acc["proj"] += e_ - d_
                    q_c = ofo.step(q_c, Xc, v, qmax, P)
                    f_ = T_CPU(); acc["ofo"] += f_ - e_
                    if spec.d4_every and t % spec.d4_every == 0:
                        Xtr = Xt if Xt is not None else Pl.sens_q(Vn)
                        d4 = (np.linalg.norm(Xtr - proj_d4(Xtr), 2) / W.x0_norm, np.linalg.norm(Xc - Xtr, 2) / W.x0_norm)
                        if trace is not None:
                            trace["d4"].append((t,) + d4)
                        acc["d4"] = acc.get("d4", 0.0) + T_CPU() - f_
                elif spec.arm == "B1":
                    q_c = droop.step(q_c, v, qmax, dP)
                prev = dict(v=v, q=q, p=p_der[k], d=d)
                hday.update(q_c.tobytes()); hday.update(q.tobytes())
                if trace is not None:
                    trace["q_c"].append(np.array(qc_t)); trace["q"].append(q.copy()); trace["d"].append(d.copy())
                    trace["qmax"].append(qmax); trace["v_true"].append(v_true)
                    trace["box_change"].append(bc); trace["config"].append(ci)
            digest = hday.hexdigest()
            if run_dir is not None and not timing_only:
                np.savez_compressed(run_dir / f"trace_day_{day:03d}.npz",
                                    **{k: np.array(v[-1440:] if k != "d4" else v[-96:]) for k, v in trace.items()})
            if run_dir is not None and ((day + 1) % spec.ckpt_days == 0) and day + 1 < spec.days:
                checkpoint.save(run_dir, (day + 1) * 1440, dict(d4proj=proj_d4.state_dict() if proj_d4 is not None else {},
                    day=day + 1, q_c=q_c, digest=digest, box_change=nbc, cpu=acc, const_ok=const_ok,
                    prev=prev, Vw={str(i): v for i, v in enumerate(Vw) if v is not None},
                    est=est.state_dict() if est is not None else {}, proj=proj.state_dict() if proj is not None else {}))
            if stop_after_day is not None and day + 1 >= stop_after_day:
                return dict(status="INTERRUPTED", day=day + 1)
    except RunAborted as e:
        status = e.status
    loop = sum(acc.values())
    out = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status=status, frozen=is_frozen,
               timing_only=timing_only, traj_sha256=digest, days=spec.days,
               cpu_setup_s=c_setup, cpu_loop_s=loop, cpu_loop_s_per_day=loop / spec.days, cpu_parts_s=dict(acc),
               projection=None if proj is None else dict(method=proj.method, **proj.counters),
               n_vertices=len(W.V), env=_env.env_record()["pins"], code_tree_sha256=manifest.code_tree_sha(),
               analysis_family=spec.analysis_family, cell_role=spec.cell_role)
    if not timing_only:
        out["box_change_minutes"] = int(nbc)
    if run_dir is not None:
        run_dir.mkdir(parents=True, exist_ok=True)
        checkpoint.write_json_atomic(run_dir / "manifest.json", out)
        if status == "OK":
            checkpoint.clear(run_dir)
    if return_trace:
        out["trace"] = {k: np.array(v) for k, v in trace.items()}
    return out
