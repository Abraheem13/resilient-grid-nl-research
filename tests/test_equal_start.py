"""I-070: equal start. Every arm with an F_IV front-end (A6 `uses_fiv`) starts from the pooled Gamma_0 of the feeder's
REC recording (A6 spec §3.1 line 146; A6_tuning_schedules.md RL-5), and the runner fails closed without it.

Synthetic recordings only; F_IV arms run with days = 0 (constructed, no tick, no outcome). B5-B8 are not learning
arms of PHASE4_BRIEF; the offline arms are checked through their state files, not run."""
import dataclasses

import numpy as np
import pytest

from cvvbench.data import seeds
from cvvbench.runner import matrix, offline, run_one
from cvvbench.runner.run_one import RunSpec, run

D = seeds.TIMING_DRAW
FIV = {"B4", "B5", "B6", "B7", "B8", "B9", "B10", "N0", "N1", "N2", "N3"}
ONLINE_FIV = ["B5", "B6", "B7", "B8"]


def _rec(tmp_path, name="rec", draw_class="timing", draw=D, cell="REC", seed=0):
    rng = np.random.default_rng(seed); T, m = 60, 6
    tr = dict(q=rng.normal(size=(T, m)), d=rng.normal(size=(T, m)), v=1 + 0.01 * rng.normal(size=(T, m)),
              p=rng.random((T, m)))
    meta = dict(version=offline.RECORDING_VERSION, feeder="case33bw", cell=cell, draw=draw, seed=0, days=[0],
                draw_class=draw_class)
    rp = tmp_path / name
    rm = offline._write(rp, tr, meta)
    return rm, offline.write_gamma0(rp), rp


def test_declared_no_fiv_arms_match_code():
    """D-024: configs/methods/arms.yaml `fixed.no_fiv_arms` is pinned to A6's `uses_fiv` over set F."""
    import pathlib
    import yaml
    cfg = yaml.safe_load(pathlib.Path(__file__).resolve().parents[1].joinpath("configs/methods/arms.yaml").read_text())
    declared = set(cfg["fixed"]["no_fiv_arms"])
    code = {a for a in matrix.SET_F if not getattr(run_one.estimator_class(a), "uses_fiv", False)}
    assert declared == code == {"B_nc", "B0", "B1", "B2", "B3", "U1", "U2"}
    assert declared.isdisjoint(matrix.fiv_arms()) and declared | matrix.fiv_arms() == set(matrix.SET_F)


def test_fiv_arm_set():
    assert matrix.fiv_arms() == FIV
    reg = run_one._registry()
    assert not any(getattr(reg[a], "uses_fiv", False) for a in ("B0", "U2", "B2", "B3", "U1"))


@pytest.mark.parametrize("arm", ONLINE_FIV)
def test_online_fiv_arm_refused_without_gamma0(arm):
    with pytest.raises(offline.OfflineStateError):
        run(RunSpec("case33bw", "33-ii", D, 0, arm, days=0))


@pytest.mark.parametrize("arm", ONLINE_FIV)
def test_gamma0_mismatches_refused(tmp_path, arm):
    rm, gm, rp = _rec(tmp_path)
    ok = RunSpec("case33bw", "33-ii", D, 0, arm, gamma0=str(offline.gamma0_path(rp)))
    cls = run_one.estimator_class(arm)
    g0, meta = offline.check_gamma0(ok, cls)
    assert meta["gamma0_sha256"] == gm["gamma0_sha256"]
    bad = [dataclasses.replace(ok, draw=1001),                     # timing recording on a tuning draw
           dataclasses.replace(ok, draw=5),                        # ... or an evaluation draw
           dataclasses.replace(ok, feeder="mvrural_x2"),
           dataclasses.replace(ok, hp={"gamma0": np.eye(12)})]     # Gamma_0 only from the file
    for b in bad:
        with pytest.raises(offline.OfflineStateError):
            offline.check_gamma0(b, cls)
    _, _, rp2 = _rec(tmp_path, "rec_tun", draw_class="tuning", draw=1000)
    tun = dataclasses.replace(ok, gamma0=str(offline.gamma0_path(rp2)))
    with pytest.raises(offline.OfflineStateError):                 # REC (tuning-class) Gamma_0 on the timing draw
        offline.check_gamma0(tun, cls)
    offline.check_gamma0(dataclasses.replace(tun, draw=1001), cls)  # accepted on tuning and evaluation draws
    offline.check_gamma0(dataclasses.replace(tun, draw=7), cls)
    _, _, rp3 = _rec(tmp_path, "rec_other", draw_class="tuning", draw=1000, cell="33-i")
    with pytest.raises(offline.OfflineStateError):                 # not the REC cell
        offline.check_gamma0(dataclasses.replace(ok, draw=7, gamma0=str(offline.gamma0_path(rp3))), cls)
    (tmp_path / "rec.npz").write_bytes((tmp_path / "rec.npz").read_bytes() + b"x")
    with pytest.raises(offline.OfflineStateError):                 # recording changed after Gamma_0 was made
        offline.check_gamma0(ok, cls)


def test_same_gamma0_reaches_every_fiv_arm(tmp_path, monkeypatch):
    rm, gm, rp = _rec(tmp_path)
    file_g0 = offline._read(offline.gamma0_path(rp))[0]["gamma0"]
    seen = {}
    reg = dict(run_one._registry())
    for a in ONLINE_FIV:
        base_cls = reg[a]

        class Spy(base_cls):                                       # records what the runner passes; no tick runs
            def __init__(self, hp, ctx, rng, _a=a):
                super().__init__(hp, ctx, rng)
                seen[_a] = (np.array(hp["gamma0"]), np.array(self.fiv.Gamma))
        Spy.__name__ = base_cls.__name__
        reg[a] = Spy
    monkeypatch.setattr(run_one, "_registry", lambda: reg)
    mans = [run(RunSpec("case33bw", "33-ii", D, 0, a, days=0, gamma0=str(offline.gamma0_path(rp)))) for a in ONLINE_FIV]
    assert {m["gamma0_sha256"] for m in mans} == {gm["gamma0_sha256"]}
    for a in ONLINE_FIV:
        assert np.array_equal(seen[a][0], file_g0) and np.array_equal(seen[a][1], file_g0)   # F_IV starts at Gamma_0
        assert not np.allclose(seen[a][1], np.eye(12))
    # offline arms: make_offline_state's Gamma_0 is the same bytes as the file (pass 1 is shared)
    _, g0_rec, _ = offline.load_recording(rp, np.zeros((6, 12)))
    assert offline.gamma0_sha(g0_rec) == gm["gamma0_sha256"]
    # summary check
    mans.append(run(RunSpec("case33bw", "33-ii", D, 0, "B0", days=0)))
    assert matrix.check_equal_start(mans) == {("case33bw", "33-ii", D): gm["gamma0_sha256"]}
    with pytest.raises(AssertionError):
        matrix.check_equal_start(mans + [dict(mans[0], gamma0_sha256="0" * 64)])
    with pytest.raises(AssertionError):
        matrix.check_equal_start(mans + [dict(mans[0], gamma0_sha256=None)])


def test_offline_state_from_other_recording_refused(tmp_path):
    rm, gm, rp = _rec(tmp_path)
    _, gm2, rp2 = _rec(tmp_path, "rec2", seed=1)
    meta = dict(arm="B4", feeder="case33bw", hp_sha256=offline.hp_sha({}), recording_sha256=rm["sha256"],
                recording_file=str(rp.with_suffix(".npz")), draw_class="timing", gamma0_sha256=gm["gamma0_sha256"])
    offline.write_state(tmp_path / "st", {"dummy": np.zeros(1)}, meta)
    sp = RunSpec("case33bw", "33-ii", D, 0, "B4", offline_state=str(tmp_path / "st"), gamma0=str(offline.gamma0_path(rp2)))
    _, om = offline.check_offline_state(sp)
    with pytest.raises(offline.OfflineStateError):
        offline.check_gamma0(sp, run_one.estimator_class("B4"), om)
    offline.check_gamma0(dataclasses.replace(sp, gamma0=str(offline.gamma0_path(rp))), run_one.estimator_class("B4"), om)


@pytest.mark.parametrize("arm", ["B_nc", "B0", "B1", "U2", "B2", "B3", "U1"])
def test_arms_without_fiv_unaffected(tmp_path, arm):
    r = run(RunSpec("case33bw", "33-ii", D, 0, arm, days=0))
    assert r["gamma0_sha256"] is None
    _, _, rp = _rec(tmp_path)
    if arm not in ("B_nc", "B1"):
        with pytest.raises(offline.OfflineStateError):                 # a Gamma_0 given to a non-F_IV arm is an error
            run(RunSpec("case33bw", "33-ii", D, 0, arm, days=0, gamma0=str(offline.gamma0_path(rp))))


class _AnyHP(dict):
    """A frozen hp table with an (empty) entry for every arm and trial: to_runspec never defaults silently."""
    def __missing__(self, k):
        return _AnyHP()


ANY_HP = _AnyHP()


def test_matrix_assigns_one_gamma0_per_feeder():
    doc = matrix.generate(None, draft=True)
    rows = [r for r in doc["runs"] + doc["tuning_runs"] if r["arm"] in FIV]
    specs = [matrix.to_runspec(r, ANY_HP, "/off") for r in rows]
    by_f = {}
    for s in specs:
        by_f.setdefault(s.feeder, set()).add((s.gamma0, s.offline_path("gamma0").as_posix().split(":")[-1]))   # O-18a: relative to the root
    assert by_f == {"case33bw": {("case33bw/rec_gamma0", "/off/case33bw/rec_gamma0")},
                    "mvrural_x2": {("mvrural_x2/rec_gamma0", "/off/mvrural_x2/rec_gamma0")}}
    assert all(matrix.to_runspec(r, ANY_HP, "/off").gamma0 is None for r in doc["runs"] if r["arm"] not in FIV)
