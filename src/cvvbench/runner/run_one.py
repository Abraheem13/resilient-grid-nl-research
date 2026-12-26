"""One run = (feeder, cell, draw, seed, arm). Shared loop for every arm (A6 §2.2; A8 §2), D-018 box, checkpoints.

Before the freeze (no valid prereg/SHA256SUMS) the run is TIMING ONLY: only the timing draw 2000 is accepted (the seed
tree refuses any other), and manifest.json carries timing, numerical-health counters and the strict trajectory hash,
never a cost, voltage, violation or box-change field (PHASE4_BRIEF; D-020 item 5: box-change counts are not even
counted before the freeze). After the freeze, per-day trace files are written for protocol/metrics (A5) and the
in-memory day buffers are cleared after each file (I-056).

D-020 rulings implemented here, each behind one named RunSpec switch (default = the ruling):
  item 1  D4 hourly in every arm + every 15 ticks inside each W-window   d4_every = 60, d4_window_every = 15
  item 2  A5's G2 DER reconnect rule at the event minute, every arm       reconnect_rule = "g2" (case33bw; MV: not modelled)
  item 3  onsets passing the episode end are redrawn                      CellSpec.event_end_rule = "redraw" (schedules.py)
  item 4  PV after OU clipped to [0, 1.1 x rating] on both feeders        pv_clip_upper = 1.1
  item 5  box-change minutes withheld before the freeze, every arm        BOX_CHANGE_WITHHELD_BEFORE_FREEZE = True
  item 7  offline state from a recording; timing recording -> draw 2000   offline_state (path), runner/offline.py
  item 9  B3: xi at the dither's position, uniform scaling to a_d Q_max    excitation_cap = "uniform_scale"
  item 11 refuse an offline arm without a valid offline state (I-055)     runner/offline.check_offline_state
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
from ..control.projection import DEFAULT_METHOD, Projector
from ..data import exo, schedules, seeds
from ..estimators import base
from ..estimators.reference_arms import B0, U2
from ..grid import configs as gcfg
from ..grid import library as glib
from . import checkpoint, manifest, offline, osc_record, probe, world

T_CPU = time.process_time
BOX_CHANGE_WITHHELD_BEFORE_FREEZE = True        # D-020 item 5 (switch; the ruling)
RECONNECT_FEEDERS = frozenset({"case33bw"})     # D-020 item 2: MV-rural not modelled (A1 §A3.1)


@dataclass(frozen=True)
class RunSpec:
    feeder: str
    cell: str
    draw: int
    seed: int
    arm: str
    days: int = schedules.YEAR_DAYS       # 366 (I-053, I-058)
    hp: dict = field(default_factory=dict)
    a_d: float = 0.10
    sigma_n: float = 2e-3
    projection: str = DEFAULT_METHOD    # "wolfe3" (D-021); run_timing.py may revert every arm to "wolfe2"
    abst_rel: float = 1e-6
    label_latency: int | None = None      # B7: 0; B8: minutes, or None = infinity
    ckpt_days: int = 30
    d4_every: int = 60                    # D-020 item 1: minute 0 of every hour (0 = off)
    d4_window_every: int = 15             # D-020 item 1: every 15 ticks inside each W-window (0 = off)
    reconnect_rule: str = "g2"            # D-020 item 2: 'g2' (A5's G2 rule) | 'none'
    reconnect_minutes: int = 5            # A5 G2: p = q = 0 for 5 min (IEEE 1547-type delay, A5 §3.3)
    pv_clip_upper: float | None = 1.1     # D-020 item 4: PV clipped to [0, pv_clip_upper x rating]; None = no upper clip
    excitation_cap: str = "uniform_scale" # D-020 item 9 (B3): 'uniform_scale' | 'none' (testing only)
    offline_state: str | None = None      # D-020 items 7, 11: path (without suffix) of the arm's offline state
    gamma0: str | None = None             # I-070: path (without suffix) of the REC recording's pooled Gamma_0 (F_IV arms)
    topology_override: str | None = None  # 'base' for the offline recording only (A6 §3.5: base-topology data)
    episode_days: int | None = None       # schedule episode length if not the year (ladder step (iii): MV-mix 183 d)
    analysis_family: str = "timing"
    cell_role: str = "timing"
    allow_unratified_projection: bool = False   # tests only (a method or vertex set A5 has not ratified)
    offline_root: str | None = None       # O-18a: with a root, offline_state / gamma0 are POSIX paths relative to it

    def __post_init__(self):
        if self.offline_root is not None:
            for k in ("offline_state", "gamma0"):
                v = getattr(self, k)
                if v is not None and (pathlib.PurePosixPath(v).is_absolute() or pathlib.PureWindowsPath(v).is_absolute()
                                      or ".." in pathlib.PurePosixPath(v).parts or "\\" in v):
                    raise ValueError(f"{k} {v!r}: with offline_root it is a relative POSIX path inside the root")

    def canonical(self) -> dict:
        """The run id's input. offline_root is left out, so the id does not depend on where the results folder
        lies (O-18a); the content of the offline files is bound by the hashes in the manifest instead
        (offline.stale_reason). Without offline_root the key is absent too: ids of such specs are unchanged."""
        d = dataclasses.asdict(self)
        d.pop("offline_root")
        return d

    def offline_path(self, k: str) -> pathlib.Path | None:
        """offline_state or gamma0 as a path on this machine (without suffix)."""
        v = getattr(self, k)
        if v is None:
            return None
        return pathlib.Path(self.offline_root) / v if self.offline_root is not None else pathlib.Path(v)


class RunAborted(RuntimeError):
    def __init__(self, status, msg):
        super().__init__(msg); self.status = status


def _registry() -> dict:
    reg = {"B0": B0, "U2": U2}
    try:                                                   # A6's arms register themselves here (A6-owned module)
        reg.update(importlib.import_module("cvvbench.estimators.registry").ARMS)
    except ModuleNotFoundError:
        pass
    return reg


def estimator_class(arm: str):
    if arm in ("B_nc", "B1"):
        return None
    reg = _registry()
    if arm not in reg:
        raise KeyError(f"arm {arm} not implemented")
    return reg[arm]


def needs_library(cls) -> bool:
    return cls is not None and (bool(getattr(cls, "uses_library", False)) or offline.has_offline_phase(cls))


def _day_exo(W, sp, ex, day, sched=None):
    """Element-level injections for one simulated (episode) day. Profiles at profile day profile_start + day; OU, noise
    and dither streams keyed by the episode day. 33-i mixture visits rescale the load and PV shapes over the visit
    before OU and the clip (D-022). PV after OU: clip [0, pv_clip_upper x rating]."""
    blk = ex.day_block(day)
    pday = day + (sched.profile_start if sched is not None else 0)
    t0 = pday * 1440; F = W.F
    up = np.inf if sp.pv_clip_upper is None else float(sp.pv_clip_upper)
    if F.name == "case33bw":
        lm = exo.interp15(W.prof["lm"], t0, 1440)[:, 0]; pm = exo.interp15(W.prof["pm"], t0, 1440)[:, 0]
        for v in (sched.visits if sched is not None else ()):
            if v["day"] == day:
                sl = slice(v["t0"], v["t0"] + schedules.MIX["length"])
                lm = lm.copy(); pm = pm.copy(); lm[sl] *= v["L_fac"]; pm[sl] *= v["P_fac"]
        L = lm[:, None] * blk["load_mult"]
        Lp = F.net.load.p_mw.values[None, :] * L; Lq = F.net.load.q_mvar.values[None, :] * L
        Gp = np.clip(pm[:, None] * blk["pv_mult"], 0.0, up) * W.pv_rating[None, :]
    else:
        Lp = exo.interp15(W.prof["Lp"], t0, 1440) * blk["load_mult"]
        Lq = exo.interp15(W.prof["Lq"], t0, 1440) * blk["load_mult"]
        Gp = exo.interp15(W.prof["Gp"], t0, 1440)
        pv = W.pv_mask
        Gp[:, pv] = np.clip(Gp[:, pv] * blk["pv_mult"], 0.0, up * W.pv_rating[pv][None, :])
    p_der = np.stack([Gp[:, ix].sum(1) for ix in F.der_sgens], 1)
    return Lp, Lq, Gp, p_der, blk["noise"], blk["dither_u"]


def reconnect_events(W, sched, spec) -> dict:
    """tick -> DER indices re-energised at that event minute (A5 G2 rule, D-020 item 2)."""
    if spec.reconnect_rule == "none" or W.F.name not in RECONNECT_FEEDERS or spec.topology_override == "base":
        return {}
    if spec.reconnect_rule != "g2":
        raise ValueError(f"reconnect_rule {spec.reconnect_rule!r}")
    out = {}
    for e in sched.entries:
        if e["kind"] == "event":
            ders = gcfg.restored_ders(W.F, W.cfgs[e["cfg"]])
            if ders:
                out[int(e["t"])] = np.array(ders, int)
    return out


def d4_window_mask(sched, n_min: int, every: int) -> np.ndarray:
    """Ticks inside each W-window (onset .. onset + W - 1) at which D4 is sampled: onset, onset + every, ..."""
    m = np.zeros(n_min, bool)
    if every:
        for e in sched.entries:
            if e["kind"] in ("switch", "event"):          # D-020 item 1: event and switch W-windows only
                m[int(e["t"]):min(int(e["t"]) + sched.spec.W, n_min):every] = True
    return m


_QC_HIDDEN = base.Hidden("q_c")   # D-023 RL-6: estimators observe the applied q (0 while disconnected), never q_c
TRACE_KEYS = ("q_c", "q", "d", "qmax", "v_true", "v", "p", "box_change", "config", "d4", "vm_flag", "v_int")
COMPACT_KEYS = ("cost", "vm_flag", "v_int", "box_change", "config", "d4")   # O-19d: what the loader and tuning read


def full_trace(spec) -> bool:
    """Frozen rule (prompt 2026-12-25_last_gaps A8 item 1): the FULL per-day trace (every TRACE_KEYS field) is kept
    for seed 0 of every cell, evaluation draw and arm (the figures); every other run (seeds 1.., the audit seeds
    10000+, the tuning draws 1000-1003) keeps the COMPACT trace (COMPACT_KEYS). Both carry 'cost'."""
    return seeds.draw_class(spec.draw) == "evaluation" and int(spec.seed) == 0


def day_arrays(spec, buf: dict, rho: float, full: bool | None = None) -> dict:
    """One day's trace file. 'cost' = metrics.tick_cost(v_true, q, rho, v_ref_for(feeder)) per tick, float64: the
    same function and inputs as loader / tuning on the full trace (rowwise, so per day = over the run, bitwise)."""
    from ..protocol import metrics as M
    arr = {k: (np.array(v) if k != "d4" else np.array(v, float).reshape(-1, 4)) for k, v in buf.items()}
    arr["cost"] = M.tick_cost(arr["v_true"], arr["q"], float(rho), M.v_ref_for(spec.feeder))
    return arr if (full_trace(spec) if full is None else full) else {k: arr[k] for k in COMPACT_KEYS if k in arr}


_debug_day_end = None          # test hook: called with the day-buffer lengths after each day (I-056 memory test)
_tick_wall = None              # timing checkpoint only (run_timing.py): a list that receives the wall time of every tick
#                                (perf_counter); refused outside timing-only runs: no per-tick timer in production
_debug_vbus = False            # test hook: also keep all-bus |V| (never in production; I-064 asks for two scalars only)


def _energised_count(W, sched, first_day, days) -> dict:
    """D-023 P-14: energised-bus count of the run (min / max over the simulated ticks; declared bus count)."""
    cf = np.unique(sched.config[first_day * 1440:days * 1440]) if days > first_day else np.array([], int)
    n = [W.plants[int(c)].n_energised for c in cf]
    return dict(min=min(n) if n else None, max=max(n) if n else None, declared=W.plants[0].n_bus_declared,
                de_energising_configs=sorted(int(c) for c in cf if W.plants[int(c)].n_energised < W.plants[int(c)].n_bus_declared))


def run(spec: RunSpec, run_dir: pathlib.Path | None = None, *, return_trace: bool = False, stop_after_day: int | None = None,
        leak_probe: bool = False, first_day: int = 0) -> dict:
    _env.check(strict=True)
    is_frozen = manifest.frozen()
    timing_only = not is_frozen
    if timing_only and spec.draw != seeds.TIMING_DRAW:
        raise seeds.FreezeError(f"draw {spec.draw} refused before the freeze (timing draw {seeds.TIMING_DRAW} only)")
    if is_frozen and spec.draw != seeds.TIMING_DRAW:
        manifest.check_code()                                  # F-6: changed code after the freeze is refused
        seeds.check_listed(spec.cell, spec.draw, spec.seed)    # A7 m-3: only draw ids listed in thresholds.yaml
    if _tick_wall is not None and spec.draw != seeds.TIMING_DRAW:
        raise PermissionError("the per-tick wall timer is for the timing checkpoint only (draw 2000)")
    if return_trace and timing_only and spec.arm in manifest.LEARNING_ARMS:
        raise PermissionError("no trace of a learning arm before the freeze")
    cls = estimator_class(spec.arm)
    off_state = off_meta = None
    if offline.has_offline_phase(cls):                         # I-055 / D-020 item 11: before anything is built
        off_state, off_meta = offline.check_offline_state(spec)
    g0, g0_meta = offline.check_gamma0(spec, cls, off_meta)  # I-070: equal start for every F_IV arm, fail closed
    if getattr(cls, "replaces_dither", False) and float(spec.hp.get("a_x", spec.a_d)) > spec.a_d:
        raise ValueError("D-020 item 9: a_x <= a_d is a hard cap")
    c_setup = T_CPU()
    W = world.get(spec.feeder)
    F = W.F; m = len(F.der_buses)
    cs = schedules.cell_spec(spec.cell, spec.feeder, spec.draw)
    if cs.feeder != spec.feeder:
        raise ValueError("cell/feeder mismatch")
    if spec.cell == "REC" and spec.topology_override != "base":
        raise ValueError("the REC cell is the base-topology offline recording only (D-022 item 3)")
    sched = schedules.generate(spec.cell, spec.draw, cs if spec.episode_days is None else
                               dataclasses.replace(cs, days=int(spec.episode_days)))
    n_min = len(sched.config)
    if spec.days > n_min // 1440:
        raise ValueError("run longer than the schedule")
    ex = exo.ExoStreams(spec.feeder, spec.cell, spec.draw, spec.seed, n_load=W.n_load, n_pv=int(W.pv_mask.sum()), m=m,
                        sigma_n=spec.sigma_n)
    a_d = 0.0 if spec.arm in ("B_nc", "B1") else spec.a_d
    lib = mref = None
    if needs_library(cls):
        lib, _, mref = world.library(spec.feeder)
    ctx = base.Context(feeder=spec.feeder, m=m, X0=W.X0, R0=W.R0, vertices=W.V, bank=lib, S=F.S, v_ref=F.v_ref,
                       a_d=a_d, sigma_n=spec.sigma_n)
    hp_run = spec.hp if g0 is None else {**spec.hp, "gamma0": g0}
    est = None if cls is None else cls(hp_run, ctx, seeds.arm_rng(spec.feeder, spec.cell, spec.draw, spec.seed, spec.arm))
    if off_state is not None:
        own = {k: v for k, v in est.state_dict().items() if k.startswith("_rng")}
        est.load_state_dict({**off_state, **own})        # the run keeps its own arm stream (reading RL-12)
        est.offline_sig = off_meta.get("offline_sig")
    if est is not None and hasattr(est, "require_offline"):
        est.require_offline(None if off_meta is None else off_meta.get("offline_sig"))   # A6-T4: before tick 0
    excite = bool(getattr(est, "replaces_dither", False))
    if spec.excitation_cap not in ("uniform_scale", "none"):
        raise ValueError(spec.excitation_cap)
    if spec.projection == "none" and spec.cell_role not in ("safety_pair", "test"):
        raise ValueError("projection 'none' is the unprojected safety pair only (A1 §A6.2, FR Gate 3 item 6)")
    unproj = spec.projection == "none"
    proj = None if (est is None or unproj) else Projector(W.V, W.x0_norm, spec.projection, spec.abst_rel,
                                              allow_unratified=spec.allow_unratified_projection,
                                              vertex_set_sha=F.decl["vertex_set"]["sha256"])
    P = ofo.OFOParams.frozen(W.X0, F.rho_bar, F.alpha_bar, F.v_ref, a_d)
    dP = (droop.Droop(droop.DroopParams(**{"d_db": 0.02, "d_s": 0.08, "gamma_r": 0.5, **spec.hp}, v_ref=F.v_ref), m)
          if spec.arm == "B1" else None)                 # A6 (D-026): stateful when d_c != 0 or T_v < inf
    access = est.access if est is not None else base.Access.NONE
    # D4 diagnostic (A1 §A9, D-020 item 1): true X, its distance to the hull (own projector, so the arm's warm start is
    # untouched) and ||X_c - X_true||, hourly and every 15 ticks inside W-windows. Computed in every mode (timing
    # realism), stored only after the freeze.
    proj_d4 = Projector(W.V, W.x0_norm, "wolfe2", spec.abst_rel) if est is not None else None
    d4w = d4_window_mask(sched, n_min, spec.d4_window_every)
    rec_ev = reconnect_events(W, sched, spec)
    off_until = np.full(m, -1, dtype=np.int64)
    count_bc = not (timing_only and BOX_CHANGE_WITHHELD_BEFORE_FREEZE)
    viol = not timing_only                     # I-064: all-bus VM flag and v(t) are outcome fields, after the freeze only
    from ..protocol.metrics import BAND
    # FR D-028 §9.10 / A6 §10: sustained-oscillation count (read-only, never feeds back, never aborts). Computed in
    # every mode (timing realism); before the freeze nothing of it is stored for a learning arm (prompt
    # 2026-12-25_oscillation_apply A8 item 1). Excerpts: A8_wave2_report.md §21.1.
    osc_withheld = timing_only and spec.arm in manifest.LEARNING_ARMS
    if spec.arm == "B1":
        osc_step = dict(kind="droop", **{k: float(v) for k, v in dataclasses.asdict(dP.P).items()})
    elif est is None:
        osc_step = dict(kind="none")
    else:
        osc_step = dict(kind="ofo", alpha=float(P.alpha), rho=float(P.rho), v_ref=float(P.v_ref), a_d=float(P.a_d))
    osc = osc_record.OscRecorder(m, a_d, lambda ci_, Vn_: W.plants[ci_].sens_q(Vn_),
                                 None if (run_dir is None or osc_withheld) else run_dir,
                                 dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical())), osc_step)
    # D1-D3 probe (prompt 2026-12-25_estimator_probe; A8_wave2_report.md §22.1): arms with an estimate only; the same
    # withholding as the oscillation count; read-only.
    prb = None if est is None else probe.ProbeRecorder(
        sched.entries, first_day * 1440, spec.days * 1440 - 1, None if (run_dir is None or osc_withheld) else run_dir,
        dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical())))
    fiv = getattr(est, "fiv", None)
    # ---- state (possibly resumed) ----
    st = dict(day=first_day, q_c=np.zeros(m), prev=None, digest=hashlib.sha256(b"cvvbench-traj-v1").hexdigest(),
              box_change=0, xi_scaled=0, cpu=dict(plant=0.0, sens=0.0, est=0.0, proj=0.0, ofo=0.0, d4=0.0, other=0.0),
              const_ok=False, off_until=off_until)
    Vw = [None] * len(W.plants)
    if run_dir is not None:
        ck = checkpoint.latest(run_dir)
        if ck is not None:
            if first_day:
                raise ValueError("first_day and a checkpoint resume are exclusive")
            _, s = ck
            st.update(day=int(s["day"]), q_c=np.asarray(s["q_c"], float), digest=str(s["digest"]),
                      box_change=int(s["box_change"]), xi_scaled=int(s.get("xi_scaled", 0)),
                      cpu={k: float(v) for k, v in s["cpu"].items()}, const_ok=bool(s["const_ok"]),
                      off_until=np.asarray(s.get("off_until", off_until), np.int64),
                      prev=None if s.get("prev") is None else {k: np.asarray(v) for k, v in s["prev"].items()})
            for k, v in (s.get("Vw") or {}).items():
                Vw[int(k)] = np.asarray(v)
            if dP is not None:                               # A6 (D-026): B1 adapted reference L
                dP.load_state_dict(s.get("droop") or {})
            if s.get("osc") is None:
                raise ValueError(f"{run_dir}: checkpoint without the oscillation detector state (older code): "
                                 "delete the checkpoint and run again")
            osc.load_state_dict(s["osc"])
            if prb is not None:
                prb.load_state_dict(s.get("probe") or {})
            if est is not None:
                est.load_state_dict(s.get("est", {}))
                if proj is not None:
                    proj.load_state_dict(s["proj"])
                proj_d4.load_state_dict(s["d4proj"])
    const_ok = st["const_ok"]; off_until = st["off_until"]
    c_setup = T_CPU() - c_setup
    keep = return_trace or not timing_only
    buf = {k: [] for k in TRACE_KEYS} if keep else None          # ONE day; cleared after each day (I-056)
    full = {k: [] for k in TRACE_KEYS} if return_trace else None
    status = "OK"; q_c = st["q_c"]; prev = st["prev"]; digest = st["digest"]; nbc = st["box_change"]; acc = st["cpu"]
    nxi = st["xi_scaled"]
    zeros_m = np.zeros(m)
    xi = np.zeros(m)
    try:
        for day in range(st["day"], spec.days):
            a0 = T_CPU()
            Lp, Lq, Gp, p_der, noise, u = _day_exo(W, spec, ex, day, sched)
            cfg_day = (np.zeros(1440, np.int16) if spec.topology_override == "base"
                       else sched.config[day * 1440:(day + 1) * 1440])
            hday = hashlib.sha256(bytes.fromhex(digest))
            if mref is not None:
                mult_day = np.stack([Lp.sum(1) / mref[0], Gp[:, W.pv_mask].sum(1) / mref[1]], 1)
            acc["other"] += T_CPU() - a0
            for k in range(1440):
                t = day * 1440 + k
                a = T_CPU()
                w0 = time.perf_counter() if _tick_wall is not None else 0.0
                pk = p_der[k]; Gk = Gp[k]
                qmax = F.qmax(pk)                           # A5 G2: Q limit from the PV availability (before zeroing)
                if t in rec_ev:                             # D-020 item 2: event minute -> reset, start the delay
                    ix = rec_ev[t]; q_c = q_c.copy(); q_c[ix] = 0.0; off_until[ix] = t + spec.reconnect_minutes
                off = off_until > t
                if spec.arm == "B_nc":
                    q = np.zeros(m); d = np.zeros(m); bc = False
                elif spec.arm == "B1":
                    q = droop.applied(q_c, qmax); d = np.zeros(m); bc = False
                elif excite:                                # D-020 item 9: xi at the dither's position, no dither
                    q_c, q, d, bc = ofo.enter_tick(q_c, qmax, a_d, zeros_m)
                    if spec.excitation_cap == "uniform_scale":
                        lim = a_d * qmax
                        if hasattr(est, "scale_to_box"):        # A6's B3.scale_to_box: one implementation
                            xi, sc = est.scale_to_box(xi, lim)
                        else:
                            r = float(np.max(np.abs(xi) / np.where(lim > 0, lim, np.inf)))
                            sc = r > 1.0
                            xi = xi / r if sc else xi
                        nxi += bool(sc)
                    d = xi.copy(); q = q_c + d
                else:
                    q_c, q, d, bc = ofo.enter_tick(q_c, qmax, a_d, u[k])
                if off.any():                               # disconnected DERs: p = q = 0, dither 0
                    q = q.copy(); d = d.copy(); q[off] = 0.0; d[off] = 0.0
                    pk = pk.copy(); pk[off] = 0.0
                    Gk = Gk.copy()
                    for i in np.flatnonzero(off):
                        Gk[F.der_sgens[i]] = 0.0
                if count_bc:
                    nbc += bc
                qc_t = q_c
                ci = int(cfg_day[k]); Pl = W.plants[ci]
                S = Pl.S_from(Lp[k], Lq[k], Gk, q_der=q)
                Vn = Pl.solve(S, Vw[ci]); Vw[ci] = Vn
                if Pl.balance_residual(Vn, S) > 1e-8:
                    raise RunAborted("SOLVER_FAIL", f"power-balance residual at tick {t}")
                v_true = Pl.vm_der(Vn); v = v_true + noise[k]
                if viol and buf is not None:           # A5 metrics.tick_violation over ALL buses, two scalars per tick
                    vb = Pl.vm_energised(Vn); dev = np.maximum(0.0, np.abs(vb - 1.0) - BAND)   # P-14: energised only
                    buf["vm_flag"].append(bool(dev.max() > 0)); buf["v_int"].append(float(dev.sum()))
                    if _debug_vbus:
                        buf.setdefault("_v_bus", []).append(vb)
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
                        y = v - prev["v"]; phi = np.r_[q - prev["q"], pk - prev["p"]]; z = np.r_[d - prev["d"], pk - prev["p"]]
                    obs = base.Obs(t=t, v=v, q=q, q_c=_QC_HIDDEN, d=d, p=pk, qmax=qmax, y=y, phi=phi, z=z,
                                   minute_of_day=k, day_of_year=day + sched.profile_start)
                    lab = int(sched.config[t - spec.label_latency]) if (spec.label_latency is not None and t >= spec.label_latency) else 0
                    if leak_probe:
                        lab = (lab + 7) % len(W.cfgs)
                    mu = None
                    if base.Access.ORACLE_REGIME in access:
                        mu = mult_day[k] if not off.any() else glib.multipliers(Lp[k], Gk, W.pv_mask, mref)
                    priv = base.privileged_view(access, label=lab,
                                                label_tick=None if spec.label_latency is None else t - spec.label_latency,
                                                regime=(ci + 7) % len(W.cfgs) if leak_probe else ci, multipliers=mu, X_true=Xt)
                    Xh = est.step(obs, priv)
                    try:
                        base.check_output(Xh, m)
                    except (TypeError, FloatingPointError) as e:
                        raise RunAborted("ESTIMATOR_FAIL", str(e))
                    if excite:
                        xi = np.asarray(est.excitation(), float)
                    d_ = T_CPU(); acc["est"] += d_ - c
                    if unproj:                                   # safety pair: the estimate is used as is
                        Xc = Xh
                    elif est.constant_estimate:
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
                    if (spec.d4_every and t % spec.d4_every == 0) or d4w[t]:
                        Xtr = Xt if Xt is not None else Pl.sens_q(Vn)
                        d4 = (np.linalg.norm(Xtr - proj_d4(Xtr), 2) / W.x0_norm, np.linalg.norm(Xc - Xtr, 2) / W.x0_norm,
                              float(not np.array_equal(Xc, Xh)))       # D4 columns: t, delta_out, ||Xc - X||, Pi active
                        if buf is not None:
                            buf["d4"].append((t,) + d4)
                        acc["d4"] = acc.get("d4", 0.0) + T_CPU() - f_
                elif spec.arm == "B1":
                    q_c = droop.step(q_c, v, qmax, dP)
                prev = dict(v=v, q=q, p=pk, d=d)
                osc.tick(t, q, d, qmax, ci, Vn, Xc if est is not None else None, Xh if est is not None else None)
                if prb is not None:
                    prb.tick(t, ci, Xh, Xc, fiv)
                hday.update(q_c.tobytes()); hday.update(q.tobytes())
                if buf is not None:
                    buf["q_c"].append(np.array(qc_t)); buf["q"].append(q.copy()); buf["d"].append(d.copy())
                    buf["qmax"].append(qmax); buf["v_true"].append(v_true); buf["v"].append(v); buf["p"].append(pk)
                    buf["box_change"].append(bc); buf["config"].append(ci)
                if _tick_wall is not None:
                    _tick_wall.append(time.perf_counter() - w0)
            digest = hday.hexdigest()
            osc.end_block()                                  # the detector's block = the day (window carries over)
            if buf is not None:
                if run_dir is not None and not timing_only:
                    run_dir.mkdir(parents=True, exist_ok=True)
                    np.savez_compressed(run_dir / f"trace_day_{day:03d}.npz", **day_arrays(spec, buf, P.rho))
                if full is not None:
                    for k_, v_ in buf.items():
                        full.setdefault(k_, []).extend(v_)
                for v_ in buf.values():
                    v_.clear()                                   # I-056: nothing of the day stays in memory
                if _debug_day_end is not None:
                    _debug_day_end({k_: len(v_) for k_, v_ in buf.items()})
            if run_dir is not None and ((day + 1) % spec.ckpt_days == 0) and day + 1 < spec.days:
                checkpoint.save(run_dir, (day + 1) * 1440, dict(d4proj=proj_d4.state_dict() if proj_d4 is not None else {},
                    day=day + 1, q_c=q_c, digest=digest, box_change=nbc, xi_scaled=nxi, cpu=acc, const_ok=const_ok,
                    prev=prev, Vw={str(i): v for i, v in enumerate(Vw) if v is not None}, off_until=off_until,
                    est=est.state_dict() if est is not None else {}, proj=proj.state_dict() if proj is not None else {},
                    droop=dP.state_dict() if dP is not None else {}, osc=osc.state_dict(),
                    probe=prb.state_dict() if prb is not None else {}))
            if stop_after_day is not None and day + 1 >= stop_after_day:
                return dict(status="INTERRUPTED", day=day + 1)
    except RunAborted as e:
        status = e.status
    osc_out = osc.finish()                                   # the partial last day of an aborted run included
    if prb is not None:
        prb.write(status)
    loop = sum(acc.values())
    nd = spec.days - first_day
    out = dict(spec=spec.canonical(), run_id=manifest.run_id(spec.canonical()), status=status, frozen=is_frozen,
               timing_only=timing_only, traj_sha256=digest, days=nd,
               cpu_setup_s=c_setup, cpu_loop_s=loop, cpu_loop_s_per_day=loop / max(nd, 1), cpu_parts_s=dict(acc),
               projection=None if proj is None else dict(method=proj.method, **proj.counters),
               n_vertices=len(W.V), env=_env.env_record()["pins"], code_tree_sha256=manifest.code_tree_sha(),
               analysis_family=spec.analysis_family, cell_role=spec.cell_role,
               offline_state_sha256=None if off_meta is None else off_meta["sha256"],
               offline_recording_sha256=None if off_meta is None else off_meta["recording_sha256"],
               energised_buses=_energised_count(W, sched, first_day, spec.days),
               ofo=dict(rho=float(P.rho), v_ref=float(F.v_ref)),      # cost parameters for the loader (not outcomes)
               gamma0_sha256=None if g0_meta is None else g0_meta["gamma0_sha256"],
               gamma0_recording_sha256=None if g0_meta is None else g0_meta["recording_sha256"])
    if osc_withheld:
        out["osc"] = dict(withheld="learning arm before the freeze (timing draw): no count or excerpt is stored")
    else:                                    # FR §9.10 item 1: P6 as n_br (ticks with X~ outside H after projection)
        out.update(osc_out)                  # and n_osc / n_osc_ticks; a breach aborts the run, so n_br is 0 or 1
        out["n_br"] = None if (est is None or unproj) else int(status == "CERT_BREACH")
        out["probe"] = (None if prb is None else
                        dict(stored=prb.out_dir is not None, rows=len(prb.rows), hours=len(prb.hours) if fiv is not None else 0))
    if not timing_only:
        out["box_change_minutes"] = int(nbc)
        if excite:
            out["xi_scaled_ticks"] = int(nxi)
    if run_dir is not None:
        run_dir.mkdir(parents=True, exist_ok=True)
        checkpoint.write_json_atomic(run_dir / "manifest.json", out)
        if status == "OK":
            checkpoint.clear(run_dir)
    if return_trace:
        out["trace"] = {k: np.array(v) for k, v in full.items()}
    return out
