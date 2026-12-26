"""Step 5: seed tree, exogenous streams (CRN), schedules under A7 C1/C2/C5. Timing draw 2000 only (pre-freeze)."""
import dataclasses

import numpy as np
import pytest

from cvvbench.data import exo, schedules, seeds

D = seeds.TIMING_DRAW


def test_prefreeze_refuses_other_draws():
    for d in (0, 4, 1000, seeds.AUDIT_BASE):
        with pytest.raises(seeds.FreezeError):
            seeds.schedule_rng("case33bw", "33-ii", d)
    seeds.schedule_rng("case33bw", "33-ii", D)       # allowed


def test_streams_are_keyed_and_reproducible():
    a = seeds.stream_rng("case33bw", "33-ii", D, 0, "noise", 3).standard_normal(5)
    b = seeds.stream_rng("case33bw", "33-ii", D, 0, "noise", 3).standard_normal(5)
    c = seeds.stream_rng("case33bw", "33-ii", D, 1, "noise", 3).standard_normal(5)
    e = seeds.stream_rng("case33bw", "33-iii", D, 0, "noise", 3).standard_normal(5)
    assert np.array_equal(a, b) and not np.array_equal(a, c) and not np.array_equal(a, e)
    assert len({seeds.ARM_ID[x] for x in seeds.ARMS}) == 18


def test_exo_crn_and_blockwise_equals_resume():
    mk = lambda: exo.ExoStreams("case33bw", "33-ii", D, 0, n_load=32, n_pv=6, m=6, sigma_n=2e-3)
    s1, s2 = mk(), mk()
    days1 = [s1.day_block(d) for d in range(4)]
    days2 = [s2.day_block(d) for d in range(4)]
    for x, y in zip(days1, days2):            # two arms of the same triple: byte-identical
        for k in x:
            assert x[k].tobytes() == y[k].tobytes()
    s3 = mk(); s3.seek(3); d3 = s3.day_block(3)   # resume at day 3 without stored RNG state
    for k in d3:
        assert d3[k].tobytes() == days1[3][k].tobytes()


def test_ou_statistics():
    s = exo.ExoStreams("case33bw", "33-ii", D, 0, n_load=32, n_pv=6, m=6, sigma_n=2e-3)
    L = np.concatenate([s.day_block(d)["load_mult"] for d in range(10)]) - 1
    sd = L.std(); r1 = np.mean([np.corrcoef(L[:-1, j], L[1:, j])[0, 1] for j in range(32)])
    print(f"load OU: SD {sd:.4f} (target 0.03), lag-1 corr {r1:.4f} (target {np.exp(-1/15):.4f})")
    assert abs(sd - 0.03) < 0.003 and abs(r1 - np.exp(-1 / 15)) < 0.01


def test_interp15_hand():
    A = np.array([[0.0], [15.0], [30.0]])
    y = exo.interp15(A, 0, 45)[:, 0]
    assert np.allclose(y[:31], np.arange(31.0)) and np.allclose(y[30:45], 30 + (0 - 30) * np.arange(15) / 15)


def _overlap(entries, span):
    iv = sorted((e["t"], e["t"] + span) for e in entries if e["kind"] == "event")
    return any(a2 < b1 for (a1, b1), (a2, b2) in zip(iv, iv[1:]))


def test_schedule_33ii():
    S = schedules.generate("33-ii", D)
    sw = [e for e in S.entries if e["kind"] == "switch"]
    assert len(sw) == 120 and len({e["t"] // 1440 for e in sw}) == 120
    assert all(e["t"] % 1440 == 360 and e["end"] - e["t"] == 18 * 60 for e in sw)
    for k in range(1, 6):
        mine = [e for e in sw if e["cfg"] == k]
        assert len(mine) == 24 and sum(e["first"] for e in mine) == 1 and mine[0]["first"]
    assert S.config.max() == 5 and (S.config > 0).sum() == 120 * 18 * 60
    S2 = schedules.generate("33-ii", D); assert np.array_equal(S.config, S2.config)


def test_schedule_33iii_c1():
    S = schedules.generate("33-iii", D)
    ev = [e for e in S.entries if e["kind"] == "event"]
    assert len(ev) == 12 and not _overlap(ev, 120)
    assert all(6 <= e["cfg"] <= 33 for e in ev) and (S.config > 0).sum() == 12 * 120
    hours = sorted(e["t"] % 1440 // 60 for e in ev); print("33-iii onset hours (draw 2000):", hours)


def test_schedule_mvmix_c2_and_c5():
    S = schedules.generate("MV-mix", D)
    sw = [e for e in S.entries if e["kind"] == "switch"]; ev = [e for e in S.entries if e["kind"] == "event"]
    sw_days = {e["t"] // 1440 for e in sw}
    assert len(sw) == 168 and len(sw_days) == 168 and len(ev) == 12
    assert all(e["t"] // 1440 not in sw_days for e in ev)        # C2: no fault on a switch day
    assert not _overlap(ev, 120)
    assert all(8 <= e["cfg"] <= 96 for e in ev)
    excl = {c.index for c in schedules.gcfg.load("mvrural_x2") if c.family == "iii"} - {c.index for c in schedules.gcfg.event_admissible("mvrural_x2")}
    assert len(excl) == 2 and not any(e["cfg"] in excl for e in ev)
    half = dataclasses.replace(schedules.CELLS["MV-mix"], days=182)
    H = schedules.generate("MV-mix", D, half)                    # C5: counts scale with the episode
    assert sum(e["kind"] == "event" for e in H.entries) == 6 and sum(e["kind"] == "switch" for e in H.entries) == 7 * 12


def test_restore_low24_recovers_the_frozen_bytes():
    """scripts/build_inputs.py --restore: a rebuild that differs in the last digits plus the low 24 bits = the original."""
    from cvvbench.data import rebuild
    rng = np.random.default_rng(3)
    F = rng.uniform(0.1, 1.0, (50, 6, 6)) * rng.choice([-1.0, 1.0], (50, 6, 6))
    low = (F.view(np.int64).ravel() & 0xFFFFFF).astype("<u4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    R = F * (1 + rng.uniform(-5e-10, 5e-10, F.shape))
    assert not np.array_equal(R, F) and rebuild.restore_low24(R, low).tobytes() == F.tobytes()
    assert rebuild.restore_low24(F * (1 + 1e-6), low).tobytes() != F.tobytes()          # too far: the SHA check refuses
    with pytest.raises(ValueError, match="another shape"):
        rebuild.restore_low24(R[:-1], low)
