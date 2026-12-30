"""Profiles, split, test-week guard, link process, sample generator and central optimum of the communication-loss
study (design sections 3, 5, 6). No test here reads a test week."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")

from cvvbench.commloss import T_C, central, plant  # noqa: E402
from cvvbench.commloss import scenarios as sc  # noqa: E402

TABLE_DAYS = [0, 1, 21]          # two training days (one segment) and one validation day


@pytest.fixture(scope="module")
def grid():
    return plant.Grid.build("case33bw", 1.0)


@pytest.fixture(scope="module")
def cache_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("commloss_cache")


@pytest.fixture(scope="module")
def table(grid, cache_dir):
    return sc.Table.build(grid, splits=("train", "val"), seed=0, days=TABLE_DAYS, cache_dir=cache_dir)


# ------------------------------------------------------------------------------------------------------------ split
def test_split_of_day():
    want = {0: "train", 6: "train", 20: "train", 21: "val", 27: "val", 28: "test", 34: "test", 35: "train",
            56: "val", 63: "test", 350: "train", 365: "train"}
    for day, s in want.items():
        assert sc.split_of_day(day) == s, day
    for day in range(sc.YEAR_DAYS):
        r = (day // 7) % 5
        assert sc.split_of_day(day) == ("val" if r == 3 else "test" if r == 4 else "train")
    assert {s: len(sc.days_of(s)) for s in sc.SPLITS} == {"train": 226, "val": 70, "test": 70}
    with pytest.raises(ValueError):
        sc.split_of_day(366)
    # blocks: whole weeks of one split, contiguous, covering the year
    assert sc.BLOCKS[0].day_lo == 0 and sc.BLOCKS[-1].day_hi == sc.YEAR_DAYS
    for a, b in zip(sc.BLOCKS[:-1], sc.BLOCKS[1:]):
        assert a.day_hi == b.day_lo and a.split != b.split
    for b in sc.BLOCKS:
        assert {sc.split_of_day(d) for d in range(b.day_lo, b.day_hi)} == {b.split}
        assert b.day_lo % 7 == 0
    assert list(sc.weeks_of("val")) == [3, 8, 13, 18, 23, 28, 33, 38, 43, 48]


def test_test_weeks_are_guarded(grid, table):
    gen = sc.make_gen(1)
    calls = [lambda: sc.Table.build(grid, splits=("train", "val", "test")),
             lambda: sc.Table.build(grid, splits=("test",)),
             lambda: sc.Table.build(grid, splits=("train",), days=[0, 30]),
             lambda: sc.draw(table, grid, 4, gen, "test"),
             lambda: sc.stream(grid, days=[27, 28]),
             lambda: sc.stream(grid, weeks=[3, 4]),
             lambda: sc.profiles(grid, 0).at([28 * 1440]),
             lambda: sc.profiles(grid, 0).at([27 * 1440 + 1439, 34 * 1440 + 1439])]
    for i, f in enumerate(calls):
        with pytest.raises(PermissionError):
            f()
    with pytest.raises(PermissionError):                 # a truthy value that is not True does not unlock it
        sc.stream(grid, days=[28], allow_test=1)
    assert "test" not in table.splits
    assert not any(sc.BLOCKS[i].split == "test" for i in sc.profiles(grid, 0)._blocks)   # nothing was generated


# --------------------------------------------------------------------------------------------------------- profiles
def test_profiles(grid):
    pr = sc.profiles(grid, 0)
    Ls, Ps = pr.shapes()
    t = np.arange(0, 2 * 1440)
    lm, pu = pr.at(t)
    assert lm.shape == (2880, 32) and pu.shape == (2880, 6)
    assert pu.min() >= 0.0 and pu.max() <= 1.1
    # multiplicative noise around the interpolated shape: load SD 3 %, mean 1
    i, f = t // 15, (t % 15) / 15.0
    L = Ls[i] * (1 - f) + Ls[i + 1] * f
    ratio = lm / L[:, None]
    assert abs(ratio.mean() - 1.0) < 0.005 and abs(ratio.std() - 0.03) < 0.004
    lag = np.corrcoef(ratio[:-15, 0] - 1, ratio[15:, 0] - 1)[0, 1]
    assert abs(lag - np.exp(-1.0)) < 0.12                                   # time constant 15 min
    # the same seed gives the same numbers from a fresh object; another seed does not
    again = sc.Profiles(0, 32, 6, 1.1).at(t)
    assert np.array_equal(again[0], lm) and np.array_equal(again[1], pu)
    assert not np.array_equal(sc.Profiles(1, 32, 6, 1.1).at(t)[0], lm)
    # last 14 minutes of a block: the last 15-min value is held (no read of the next split)
    b = sc.BLOCKS[0]
    tl = np.arange(b.m_hi - 15, b.m_hi)
    lm_end, _ = pr.at(tl)
    assert np.allclose((lm_end / Ls[b.m_hi // 15 - 1]).mean(), 1.0, atol=0.02)
    # midday PV in summer (training day 170 is a test day, so day 147 = week 21, training) follows the shape
    day = 147
    assert sc.split_of_day(day) == "train"
    tm = day * 1440 + 12 * 60 + np.arange(60)
    _, pum = pr.at(tm)
    Pm = Ps[tm // 15] * (1 - (tm % 15) / 15.0) + Ps[tm // 15 + 1] * ((tm % 15) / 15.0)
    assert Pm.min() > 0.05
    assert abs((pum / Pm[:, None]).mean() - 1.0) < 0.05


# ------------------------------------------------------------------------------------------------------ link process
def _run_lengths_down(up_1d):
    runs, n = [], 0
    for u in up_1d:
        if not u:
            n += 1
        elif n:
            runs.append(n); n = 0
    return runs


def test_link_chain_statistics():
    gen = sc.make_gen(11)
    up = sc.link_chain(0.7, 60.0, 0.0, 6000, 4, 6, gen)
    assert up.shape == (6000, 4, 6) and up.dtype == bool
    assert abs(up.mean() - 0.7) < 0.015
    runs = np.concatenate([_run_lengths_down(up[:, j, i]) for j in range(4) for i in range(6)])
    assert abs(runs.mean() - 60.0 / T_C) < 0.25                               # mean outage = 4 command periods
    assert sc.link_chain(1.0, 60.0, 0.0, 50, 3, 6, gen).all()
    assert not sc.link_chain(0.0, 60.0, 0.0, 50, 3, 6, gen).any()
    per = sc.link_chain([1.0, 0.0, 0.5, 0.5, 0.5, 0.5], 60.0, 0.0, 4000, 2, 6, gen)
    assert per[:, :, 0].all() and not per[:, :, 1].any() and abs(per[:, :, 2:].mean() - 0.5) < 0.04
    # failure probability clipped to 1: a = 0.1 with 15-min outages cannot be reached, the chain alternates
    clip = sc.link_chain(0.1, 15.0, 0.0, 2000, 2, 6, gen)
    assert abs(clip.mean() - 0.5) < 0.02
    # same generator state, same chain
    assert np.array_equal(sc.link_chain(0.7, 60.0, 0.3, 200, 3, 6, sc.make_gen(5)),
                          sc.link_chain(0.7, 60.0, 0.3, 200, 3, 6, sc.make_gen(5)))


def test_link_chain_common_mode():
    gen = sc.make_gen(12)
    full = sc.link_chain(0.6, 60.0, 1.0, 5000, 4, 6, gen)                       # only the common chain
    assert (full == full[:, :, :1]).all() and abs(full.mean() - 0.6) < 0.03
    half = sc.link_chain(0.6, 60.0, 0.5, 8000, 4, 6, gen)
    none = sc.link_chain(0.6, 60.0, 0.0, 8000, 4, 6, gen)
    assert abs(half.mean() - 0.6) < 0.03 and abs(none.mean() - 0.6) < 0.03      # the long-run share stays a
    all_down_half, all_down_none = (~half).all(axis=2).mean(), (~none).all(axis=2).mean()
    assert abs(all_down_none - 0.4**6) < 0.01
    assert all_down_half > 0.15                                                 # common chain down 20 % of the time
    with pytest.raises(ValueError):
        sc.link_chain([0.5, 0.6, 0.5, 0.5, 0.5, 0.5], 60.0, 0.5, 10, 1, 6, gen)


def test_age_sampler_matches_link_chain():
    a, D = 0.7, 60.0
    ages = sc.age_sampler(a, D)(sc.make_gen(21), 6000)
    assert ages.shape == (6000, 6)
    u = ages % T_C
    assert (u == u[:, :1]).all() and set(np.unique(u)) == set(range(T_C))       # one minute-in-period per sample
    missed = (ages // T_C).ravel()
    assert abs((ages < T_C).mean() - a) < 0.012                                 # availability
    assert abs(missed[missed > 0].mean() - D / T_C) < 0.15                      # elapsed outage is geometric
    # the same law read off a forward run of the shared chain: periods since the last received command
    up = sc.link_chain(a, D, 0.0, 300, 1500, 6, sc.make_gen(22))
    last = np.where(up, np.arange(300)[:, None, None], -1).max(axis=0)
    chain_missed = (299 - last).ravel()
    assert (last >= 0).all()
    for k in (0, 1, 4, 8):
        assert abs((missed >= k).mean() - (chain_missed >= k).mean()) < 0.025, k
    # common mode: every age is at least the common outage, availability unchanged
    cm = sc.age_sampler(0.6, 60.0, 0.5)(sc.make_gen(23), 6000)
    assert abs((cm < T_C).mean() - 0.6) < 0.03
    fresh = cm < T_C
    assert fresh.all(axis=1).mean() > 0.6**6 + 0.05                             # links are correlated
    # limits
    assert np.isinf(sc.age_sampler(0.0, 60.0)(sc.make_gen(1), 5)).all()
    assert (sc.age_sampler(1.0, 60.0)(sc.make_gen(1), 500) < T_C).all()
    mixed = sc.age_sampler([1.0, 0.0, 0.5, 0.5, 0.5, 0.5], 240.0)(sc.make_gen(2), 200)
    assert (mixed[:, 0] < T_C).all() and np.isinf(mixed[:, 1]).all() and np.isfinite(mixed[:, 2:]).all()
    assert (sc.fixed_age(45.0)(None, 3) == 45.0).all() and sc.fixed_age(45.0)(None, 3).shape == (3, 6)


# ------------------------------------------------------------------------------------------------------------ table
def test_table_contents(grid, table):
    K = 96 * len(TABLE_DAYS)
    assert table.q_star.shape == (K, 6, 6) and table.v_star.shape == (K, 6, 6) and table.p.shape == (K, 6)
    assert table.q_star.dtype == torch.float64 and not table.from_cache
    assert torch.equal(table.minutes, table.k * T_C)
    want = np.concatenate([np.arange(d * 1440, (d + 1) * 1440, T_C) for d in TABLE_DAYS])
    assert np.array_equal(table.minutes.numpy(), want)
    assert torch.equal(table.k_of(table.minutes), torch.arange(K))
    assert torch.equal(table.k_of(table.minutes + 7), torch.arange(K))
    assert table.k_of(torch.tensor([5 * 1440, 2 * 1440, -3, sc.N_MIN + 5])).tolist() == [-1, -1, -1, -1]
    assert table.k_of(21 * 1440 + 30).item() == 2 * 96 + 2
    assert table.segments("train") == [("train", 0, 2880)] and table.segments("val") == [("val", 30240, 31680)]
    # the stored commands respect the limits and are the optimiser's converged points
    lm, pu = sc.profiles(grid, 0).at(table.minutes.numpy())
    p = torch.as_tensor(pu * grid.pv_rating)
    assert torch.equal(p, table.p)
    qmax = grid.qmax(p)
    assert bool((table.q_star.abs() <= qmax[:, None, :] + 1e-15).all())
    assert float(table.kkt.max()) < central.TOL
    for c in (0, 5):
        pb = grid.bind(c, grid.s_base(c, torch.as_tensor(lm), p))
        vm, loss = pb.solve(table.q_star[:, c])
        assert float((pb.vm_der(vm) - table.v_star[:, c]).abs().max()) < 1e-10
        assert float((plant.cost(vm, loss) - table.cost[:, c]).abs().max()) < 1e-10
        assert float((loss - table.loss_mw[:, c]).abs().max()) < 1e-10
        vm0, loss0 = pb.solve(torch.zeros_like(qmax))
        assert bool((table.cost[:, c] <= plant.cost(vm0, loss0) + 1e-12).all())
        assert float(table.loss_mw[:, c].mean()) < float(loss0.mean())            # the reference does reduce losses
    q, v, pp = table.at(torch.tensor([15, 31]), torch.tensor([2, 3]))
    assert torch.equal(q, torch.stack([table.q_star[1, 2], table.q_star[2, 3]])) and torch.equal(pp, table.p[1:3])
    with pytest.raises(KeyError):
        table.at(10 * 1440, 0)


def test_table_cache_round_trip(grid, table, cache_dir):
    import pathlib
    assert pathlib.Path(table.path).exists() and pathlib.Path(table.path).parent == cache_dir
    again = sc.Table.build(grid, splits=("train", "val"), seed=0, days=TABLE_DAYS, cache_dir=cache_dir)
    assert again.from_cache and again.key == table.key
    for name in sc.Table._ARRAYS:
        assert torch.equal(getattr(again, name), getattr(table, name)), name
    assert torch.equal(again.row_of_k, table.row_of_k)
    # another input, another key (no computation needed to see it: the file is absent)
    files = {f.name for f in cache_dir.iterdir() if "_pcc" not in f.name}   # (tables of the other tasks aside)
    assert files == {pathlib.Path(table.path).name}
    assert table.key[:16] in table.path and len(table.key) == 64


def test_table_is_deterministic(grid):
    a = sc.Table.build(grid, splits=("train",), seed=3, days=[7], cache=False)
    b = sc.Table.build(grid, splits=("train",), seed=3, days=[7], cache=False, task=sc.Task("loss"))
    assert a.path == "" and not a.from_cache and a.key == b.key            # the loss task is the default
    for name in sc.Table._ARRAYS:
        assert torch.equal(getattr(a, name), getattr(b, name)), name
    c = sc.Table.build(grid, splits=("train",), seed=4, days=[7], cache=False)
    assert a.key != c.key and not torch.equal(a.p, c.p)


# ------------------------------------------------------------------------------------------------------------- draw
def test_draw_shapes_and_consistency(grid, table):
    n = 3000
    b = sc.draw(table, grid, n, sc.make_gen(31), "train", sc.age_sampler(0.7, 60.0))
    assert len(b) == n
    assert b.cfg.shape == (n,) and b.cfg.dtype == torch.long and b.t.shape == (n,) and b.t.dtype == torch.long
    assert b.S1.shape == (n, grid.n) and b.S1.dtype == torch.complex128
    for name in ("p1", "qmax1", "q0", "v0", "p0", "age"):
        x = getattr(b, name)
        assert x.shape == (n, 6) and x.dtype == torch.float64, name
    assert torch.equal(b.S, grid.S)
    assert set(b.cfg.tolist()) == set(range(6))
    # the state at minute t
    t = b.t.numpy()
    lm, pu = sc.profiles(grid, 0).at(t)
    p1 = torch.as_tensor(pu * grid.pv_rating)
    assert torch.equal(b.p1, p1) and torch.equal(b.qmax1, grid.qmax(p1))
    assert torch.equal(b.S1, grid.s_base(b.cfg, torch.as_tensor(lm), p1))
    # the command each inverter holds: instant floor((t - age) / T_C), same configuration, same segment
    age = b.age.numpy()
    assert np.isfinite(age).all() and (age >= 0).all() and (age == np.round(age)).all()
    t_cmd = t[:, None] - age
    assert (t_cmd % T_C == 0).all()
    assert (t_cmd >= 0).all() and (t < 2 * 1440).all()                    # inside the training segment of the table
    rows = table.k_of(torch.as_tensor(t_cmd, dtype=torch.long))
    assert int(rows.min()) >= 0
    col = torch.arange(6)[None, :].expand(n, 6)
    cc = b.cfg[:, None].expand(n, 6)
    assert torch.equal(b.q0, table.q_star[rows, cc, col])
    assert torch.equal(b.v0, table.v_star[rows, cc, col])
    assert torch.equal(b.p0, table.p[rows, col])
    assert bool((b.q0.abs() <= grid.k_s * grid.S + 1e-12).all())
    # ages follow the requested availability (0.7 of the inverters hold a command of the current period)
    assert abs(float((b.age < T_C).double().mean()) - 0.7) < 0.03
    missed = (age // T_C).ravel()
    assert abs(missed[missed > 0].mean() - 4.0) < 0.35


def test_draw_never_reads_across_a_split(grid, table):
    gen = sc.make_gen(32)
    val = sc.draw(table, grid, 500, gen, "val", sc.fixed_age(600.0))
    t = val.t.numpy()
    assert {sc.split_of_day(d) for d in np.unique(t // 1440)} == {"val"}
    assert (t - 600 >= 21 * 1440).all() and (t < 22 * 1440).all()       # the command instant is in the same block
    assert (val.age == 600.0).all()
    tr = sc.draw(table, grid, 500, gen, "train", sc.fixed_age(1500.0))
    assert (tr.t.numpy() >= 1500).all() and (tr.t.numpy() < 2880).all()
    assert {sc.split_of_day(d) for d in np.unique((tr.t.numpy() - 1500) // 1440)} == {"train"}
    with pytest.raises(RuntimeError):                                   # older than every covered segment
        sc.draw(table, grid, 10, gen, "train", sc.fixed_age(5000.0), max_redraw=3)
    with pytest.raises(ValueError):                                     # split not in the table
        sc.draw(sc.Table.build(grid, splits=("train",), days=[7], seed=3, cache=False), grid, 4, gen, "val")
    long = sc.draw(table, grid, 800, gen, "train", sc.age_sampler(0.2, 24 * 60.0))   # many ages beyond two days
    tl, al = long.t.numpy(), long.age.numpy()
    assert ((tl[:, None] - al) >= 0).all() and (tl < 2880).all()


def test_draw_special_cases_and_determinism(grid, table):
    never = sc.draw(table, grid, 50, sc.make_gen(33), "train", sc.age_sampler(0.0, 60.0))
    assert torch.isinf(never.age).all() and (never.q0 == 0).all() and (never.v0 == 1).all() and (never.p0 == 0).all()
    assert len(set((never.t % T_C).tolist())) > 1                       # minute inside the period is random
    fresh = sc.draw(table, grid, 50, sc.make_gen(34), "train")          # default: age 0 for everyone
    assert (fresh.age == 0).all() and (fresh.t % T_C == 0).all()
    assert torch.equal(fresh.p0, fresh.p1)
    one = sc.draw(table, grid, 20, sc.make_gen(35), "train", sc.fixed_age(22.0), cfg=4)
    assert (one.cfg == 4).all() and (one.t % T_C == 22 % T_C).all()
    a = sc.draw(table, grid, 300, sc.make_gen(36), "train", sc.age_sampler(0.5, 240.0, 0.5))
    b = sc.draw(table, grid, 300, sc.make_gen(36), "train", sc.age_sampler(0.5, 240.0, 0.5))
    for f in ("cfg", "t", "S1", "p1", "qmax1", "q0", "v0", "p0", "age"):
        assert torch.equal(getattr(a, f), getattr(b, f)), f
    g1 = sc.draw(table, grid, 30, torch.Generator().manual_seed(7), "train", sc.age_sampler(0.5, 60.0))
    g2 = sc.draw(table, grid, 30, torch.Generator().manual_seed(7), "train", sc.age_sampler(0.5, 60.0))
    assert torch.equal(g1.t, g2.t) and torch.equal(g1.age, g2.age)
    pb = grid.bind(a.cfg, a.S1)                                         # a batch is directly usable by the plant
    vm, loss = pb.solve(torch.clamp(a.q0, -a.qmax1, a.qmax1))
    assert vm.shape == (300, grid.n_bus) and bool(torch.isfinite(loss).all())


# ----------------------------------------------------------------------------------------------------------- stream
def test_stream(grid, table):
    st = sc.stream(grid, days=[0, 1], seed=0)
    assert st["t"].shape == (2880,) and st["S"].shape == (2880, grid.n) and st["S"].dtype == torch.complex128
    assert st["p"].shape == (2880, 6) and st["qmax"].shape == (2880, 6) and st["minute0"].tolist() == [0]
    assert torch.equal(st["t"], torch.arange(2880))
    assert torch.equal(st["p"][::T_C], table.p[:192])                    # same exogenous world as the table
    assert torch.equal(st["qmax"], grid.qmax(st["p"]))
    lm, _ = sc.profiles(grid, 0).at(np.arange(2880))
    assert torch.equal(st["S"], grid.s_base(0, torch.as_tensor(lm), st["p"]))
    wk = sc.stream(grid, weeks=[0, 3], seed=0)
    assert wk["S"].shape == (2, 10080, grid.n) and wk["p"].shape == (2, 10080, 6) and wk["qmax"].shape == (2, 10080, 6)
    assert wk["minute0"].tolist() == [0, 3 * 10080] and wk["t"][1, 5].item() == 3 * 10080 + 5
    assert torch.equal(wk["p"][0, :2880], st["p"]) and torch.equal(wk["S"][0, :2880], st["S"])
    assert torch.equal(wk["p"][1, 0], table.p[192])                      # day 21 = first day of week 3
    with pytest.raises(ValueError):
        sc.stream(grid)
    with pytest.raises(ValueError):
        sc.stream(grid, days=[0], weeks=[0])
    with pytest.raises(ValueError):
        sc.stream(grid, weeks=[52])                                      # week 52 has two days only


# ---------------------------------------------------------------------------------------------------------- central
@pytest.mark.parametrize("pv_scale", [1.0, 1.5])
def test_optimum_converged(pv_scale):
    """200 random training-week states: five extra random restarts with three times the iterations do not improve
    the cost by more than 1e-4 MW (or 1e-3 relative) on more than 1 % of the samples."""
    grid = plant.Grid.build("case33bw", pv_scale)
    gen = sc.make_gen(41, int(round(10 * pv_scale)))
    n = 200
    t = gen.choice(sc.days_of("train"), n) * 1440 + gen.integers(0, 1440, n)
    cfg = torch.as_tensor(gen.integers(0, grid.n_cfg, n))
    lm, pu = sc.profiles(grid, 0).at(t)
    p = torch.as_tensor(pu * grid.pv_rating)
    S, qmax = grid.s_base(cfg, torch.as_tensor(lm), p), grid.qmax(p)
    q, vm, loss, info = central.optimum(grid.bind(cfg, S), qmax, return_info=True)
    assert q.shape == (n, 6) and vm.shape == (n, grid.n_bus) and loss.shape == (n,)
    assert bool((q.abs() <= qmax).all()) and not q.requires_grad
    J = info["cost"]
    assert torch.allclose(J, plant.cost(vm, loss), rtol=0, atol=1e-13)
    assert float(info["kkt"].max()) < central.TOL and max(info["iters"]) < central.ITERS
    vm0, loss0 = grid.bind(cfg, S).solve(torch.zeros_like(qmax))
    assert bool((J <= plant.cost(vm0, loss0) + 1e-12).all())
    starts = torch.as_tensor(gen.uniform(-1.0, 1.0, (5, n, 6))) * qmax
    q2, _, _, info2 = central.optimum(grid.bind(cfg, S), qmax, iters=3 * central.ITERS, extra_starts=starts,
                                      return_info=True)
    assert info2["cost_by_start"].shape == (7, n)
    gain = J - info2["cost"]
    improved = (gain > 1e-4) | (gain > 1e-3 * J.abs())
    assert float(improved.double().mean()) <= 0.01
    # what is actually observed is far tighter: every start ends at the same cost
    assert float(gain.max()) < 1e-9, float(gain.max())
    spread = info2["cost_by_start"].max(dim=0).values - info2["cost_by_start"].min(dim=0).values
    assert float(spread.max()) < 1e-9, float(spread.max())
    assert float((q2 - q).abs().max()) < 1e-3
    # same inputs, same answer
    q3, _, _ = central.optimum(grid.bind(cfg, S), qmax)
    assert torch.equal(q3, q)


# ----------------------------------------------------------------- tasks with a request at the substation (pcc0, pccreq)
PCC0 = sc.Task("pcc0", mu=0.5)
PCCREQ = sc.Task("pccreq", mu=0.5, block_min=60, amp=0.5)


@pytest.fixture(scope="module")
def table_pcc0(grid, cache_dir):
    return sc.Table.build(grid, splits=("train", "val"), seed=0, days=[0, 21], cache_dir=cache_dir, task=PCC0)


@pytest.fixture(scope="module")
def table_req(grid, cache_dir):
    return sc.Table.build(grid, splits=("train",), seed=0, days=[0], cache_dir=cache_dir, task=PCCREQ)


def test_task_and_request():
    assert sc.Task() == sc.Task("loss") and sc.Task().mu == 0.0 and not sc.Task().has_request
    assert sc.Task("pcc0").mu == 0.5 and PCC0.has_request and PCCREQ.has_request
    assert (PCCREQ.block_min, PCCREQ.amp) == (60, 0.5) and sc.Task("pccreq") == PCCREQ
    assert len({str(t.spec()) for t in (sc.Task(), PCC0, PCCREQ, sc.Task("pccreq", amp=0.25),
                                        sc.Task("pccreq", block_min=30), sc.Task("pcc0", mu=1.0))}) == 6
    for bad in (lambda: sc.Task("other"), lambda: sc.Task("loss", mu=0.5), lambda: sc.Task("pccreq", block_min=0),
                lambda: sc.Task("pcc0", mu=-1.0)):
        with pytest.raises(ValueError):
            bad()
    t = np.arange(sc.N_MIN)                       # the request is a control input, not profile data: no split guard
    assert not sc.request(sc.Task(), t, 0).any() and not sc.request(PCC0, t, 3).any() and not sc.request(None, t).any()
    r = sc.request(PCCREQ, t, 0)
    assert r.shape == t.shape and r.dtype == np.float64 and np.abs(r).max() <= 0.5
    blocks = r.reshape(-1, 60)
    assert (blocks == blocks[:, :1]).all()                                # constant over each hour of the year
    assert (np.diff(blocks[:, 0]) != 0).all()                             # and drawn anew for each
    assert abs(blocks[:, 0].mean()) < 0.02 and abs(blocks[:, 0].std() - 0.5 / np.sqrt(3)) < 0.01     # uniform
    assert abs(np.corrcoef(blocks[:-1, 0], blocks[1:, 0])[0, 1]) < 0.04                              # independent
    # a function of (seed, block index) only
    pick = np.array([[5, 59, 60], [100000, 100019, 527039]])
    assert np.array_equal(sc.request(PCCREQ, pick, 0), r[pick])
    assert np.array_equal(sc.request(PCCREQ, t[::-1], 0), r[::-1])
    assert not np.array_equal(sc.request(PCCREQ, t, 1), r)
    assert np.array_equal(sc.request(sc.Task("pccreq", amp=0.25), t, 0), 0.5 * r)
    r30 = sc.request(sc.Task("pccreq", block_min=30), t, 0).reshape(-1, 30)
    assert (r30 == r30[:, :1]).all() and np.array_equal(r30[:8784, 0], blocks[:8784, 0])   # same stream of draws
    rt = sc.request(PCCREQ, torch.as_tensor(pick), 0)
    assert isinstance(rt, torch.Tensor) and rt.dtype == torch.float64 and np.array_equal(rt.numpy(), r[pick])
    with pytest.raises(ValueError):
        sc.request(PCCREQ, [sc.N_MIN], 0)


def test_table_with_request(grid, table, table_pcc0, table_req, cache_dir):
    assert table.task == sc.Task("loss") and table_pcc0.task == PCC0 and table_req.task == PCCREQ
    assert len({table.key, table_pcc0.key, table_req.key}) == 3
    assert "_pcc0_" in table_pcc0.path and "_pccreq_" in table_req.path and "_pcc" not in table.path
    K = table.k.numel()
    assert table.r.shape == (K,) and not table.r.any() and table.q_sub.shape == (K, 6)
    assert not table_pcc0.r.any() and table_pcc0.q_sub.shape == (192, 6)
    assert torch.equal(table_req.r, sc.request(PCCREQ, table_req.minutes, 0)) and len(table_req.r.unique()) == 24
    assert float(table_pcc0.kkt.max()) < 1e-6 and float(table_req.kkt.max()) < 1e-6
    lm, pu = sc.profiles(grid, 0).at(table_req.minutes.numpy())
    p = torch.as_tensor(pu * grid.pv_rating)
    qmax = grid.qmax(p)
    for c in (0, 4):
        # stored terms: true losses, exchange, and the task cost J2 they add up to
        pb = grid.bind(c, grid.s_base(c, torch.as_tensor(lm), p))
        parts = pb.parts(table_req.q_star[:, c])
        vm, loss = pb.solve(table_req.q_star[:, c])
        assert float((parts["loss_mw"] - table_req.loss_mw[:, c]).abs().max()) < 1e-10
        assert float((parts["q_sub"] - table_req.q_sub[:, c]).abs().max()) < 1e-10
        assert float((pb.vm_der(vm) - table_req.v_star[:, c]).abs().max()) < 1e-10
        j2 = plant.cost(vm, loss) + PCCREQ.mu * (table_req.q_sub[:, c] - table_req.r) ** 2
        assert float((j2 - table_req.cost[:, c]).abs().max()) < 1e-9
        # they are the central solution for the request valid at each command instant
        pb.set_request(table_req.r, PCCREQ.mu)
        q, _, _, info = central.optimum(pb, qmax, return_info=True)
        assert float((info["cost"] - table_req.cost[:, c]).abs().max()) < 1e-9
        assert float((q - table_req.q_star[:, c]).abs().max()) < 1e-4
        # ... and not the solution of the loss task
        assert float((table_req.q_star[:, c] - table.q_star[:96, c]).abs().max()) > 0.05
        # the request is followed far better than without control
        e0 = pb.parts(torch.zeros_like(qmax))["err"]
        e1 = table_req.q_sub[:, c] - table_req.r
        assert float(e1.pow(2).mean().sqrt()) < 0.2 * float(e0.pow(2).mean().sqrt())
    # the loss-task table is what the plant gives with the request cleared
    lm0, pu0 = sc.profiles(grid, 0).at(table.minutes[:96].numpy())
    p0 = torch.as_tensor(pu0 * grid.pv_rating)
    pb = grid.bind(2, grid.s_base(2, torch.as_tensor(lm0), p0))
    pb.set_request(table_req.r, 0.5)
    pb.set_request(None)
    q, vm, loss, info = central.optimum(pb, grid.qmax(p0), return_info=True)
    assert float((info["cost"] - table.cost[:96, 2]).abs().max()) < 1e-10
    assert float((q - table.q_star[:96, 2]).abs().max()) < 1e-4
    assert float((loss - table.loss_mw[:96, 2]).abs().max()) < 1e-8
    assert float((pb.parts(q)["q_sub"] - table.q_sub[:96, 2]).abs().max()) < 1e-4
    # cache round trip keeps the task and the new arrays
    again = sc.Table.build(grid, splits=("train",), seed=0, days=[0], cache_dir=cache_dir, task=PCCREQ)
    assert again.from_cache and again.key == table_req.key and again.task == PCCREQ
    for name in sc.Table._ARRAYS:
        assert torch.equal(getattr(again, name), getattr(table_req, name)), name


def test_draw_and_bind_with_request(grid, table, table_req):
    n = 500
    b = sc.draw(table_req, grid, n, sc.make_gen(61), "train", sc.age_sampler(0.6, 60.0))
    assert b.mu == 0.5 and b.r1.shape == (n,) and b.r1.dtype == torch.float64
    assert torch.equal(b.r1, sc.request(PCCREQ, b.t, table_req.seed))         # the request valid at minute t
    assert len(b.r1.unique()) > 10
    # the command an inverter holds was computed for the request valid at its own command instant
    t_cmd = (b.t[:, None] - b.age).long()
    rows = table_req.k_of(t_cmd)
    assert int(rows.min()) >= 0
    assert torch.equal(table_req.r[rows], sc.request(PCCREQ, t_cmd, table_req.seed))
    col = torch.arange(6)[None, :].expand(n, 6)
    assert torch.equal(b.q0, table_req.q_star[rows, b.cfg[:, None].expand(n, 6), col])
    assert bool((table_req.r[rows] != b.r1[:, None]).any())                  # stale commands follow an old request
    pb = sc.bind(grid, b)
    rr, mu = pb.request
    assert torch.equal(rr, b.r1) and mu == 0.5
    q = 0.5 * b.q0
    vm, eff = pb.solve(q)
    parts = pb.parts(q)
    assert torch.allclose(eff, parts["loss_mw"] + 0.5 * (parts["q_sub"] - b.r1) ** 2, rtol=0, atol=1e-10)
    m = plant.metrics(vm, eff, parts=parts)
    assert torch.allclose(m["j_eval"], plant.metrics(vm, parts["loss_mw"])["j_eval"] + 0.5 * m["q_err"] ** 2,
                          rtol=0, atol=1e-12)
    assert b.to("cpu").mu == 0.5 and torch.equal(b.to("cpu").r1, b.r1)
    # loss task: same samples as ever, zero request, nothing bound
    a1 = sc.draw(table, grid, 64, sc.make_gen(62), "train", sc.age_sampler(0.6, 60.0))
    assert a1.mu == 0.0 and a1.r1.shape == (64,) and not a1.r1.any()
    pl = sc.bind(grid, a1)
    assert pl.request == (None, 0.0)
    v1, l1 = pl.solve(a1.q0)
    v2, l2 = grid.bind(a1.cfg, a1.S1).solve(a1.q0)
    assert torch.equal(v1, v2) and torch.equal(l1, l2)
    # a Batch built without the new fields (as callers written before them do) still works
    old = sc.Batch(S=a1.S, **{k: getattr(a1, k) for k in ("cfg", "t", "S1", "p1", "qmax1", "q0", "v0", "p0", "age")})
    assert old.r1 is None and old.mu == 0.0 and sc.bind(grid, old).request == (None, 0.0) and len(old.to("cpu")) == 64


def test_stream_with_request(grid):
    base = sc.stream(grid, days=[0, 1], seed=0)
    assert base["r"].shape == (2880,) and not base["r"].any() and base["mu"] == 0.0
    st = sc.stream(grid, days=[0, 1], seed=0, task=PCCREQ)
    assert st["mu"] == 0.5 and st["r"].shape == (2880,) and st["r"].dtype == torch.float64
    assert torch.equal(st["r"], sc.request(PCCREQ, st["t"], 0)) and len(st["r"].unique()) == 48
    for k in ("t", "S", "p", "qmax"):                                     # the exogenous world does not depend on the task
        assert torch.equal(st[k], base[k]), k
    z = sc.stream(grid, days=[0], seed=0, task=PCC0)
    assert z["mu"] == 0.5 and not z["r"].any()
    wk = sc.stream(grid, weeks=[0, 3], seed=0, task=PCCREQ)
    assert wk["r"].shape == (2, 10080) and torch.equal(wk["r"], sc.request(PCCREQ, wk["t"], 0))
    assert torch.equal(wk["r"][0, :2880], st["r"])


def test_test_weeks_are_guarded_with_a_task(grid, table_pcc0):
    calls = [lambda: sc.Table.build(grid, splits=("test",), task=PCC0),
             lambda: sc.Table.build(grid, splits=("train", "test"), task=PCCREQ),
             lambda: sc.Table.build(grid, splits=("train",), days=[0, 30], task=PCC0),
             lambda: sc.draw(table_pcc0, grid, 4, sc.make_gen(1), "test"),
             lambda: sc.stream(grid, weeks=[4], task=PCCREQ),
             lambda: sc.stream(grid, days=[28], task=PCC0, allow_test=1)]
    for f in calls:
        with pytest.raises(PermissionError):
            f()
    assert "test" not in table_pcc0.splits
    assert not any(sc.BLOCKS[i].split == "test" for i in sc.profiles(grid, 0)._blocks)


@pytest.mark.parametrize("pv_scale", [1.0, 1.5])
def test_optimum_with_request_converged(pv_scale):
    """Task pcc0 (r = 0, mu = 0.5), 200 random training-week states: by the criterion of `test_optimum_converged`
    extra restarts do not improve the cost, and the request is followed wherever the inverters have room."""
    grid = plant.Grid.build("case33bw", pv_scale)
    gen = sc.make_gen(43, int(round(10 * pv_scale)))
    n = 200
    t = gen.choice(sc.days_of("train"), n) * 1440 + gen.integers(0, 1440, n)
    cfg = torch.as_tensor(gen.integers(0, grid.n_cfg, n))
    lm, pu = sc.profiles(grid, 0).at(t)
    p = torch.as_tensor(pu * grid.pv_rating)
    S, qmax = grid.s_base(cfg, torch.as_tensor(lm), p), grid.qmax(p)
    r = torch.zeros(n, dtype=torch.float64)

    def bound():
        pb = grid.bind(cfg, S)
        pb.set_request(r, PCC0.mu)
        return pb

    pb = bound()
    q, vm, eff, info = central.optimum(pb, qmax, return_info=True)
    assert bool((q.abs() <= qmax).all())
    J = info["cost"]
    parts = pb.parts(q)
    assert torch.allclose(J, plant.cost(vm, parts["loss_mw"]) + PCC0.mu * parts["err"] ** 2, rtol=0, atol=1e-10)
    # a few samples stop just above the residual tolerance: their remaining gain is below what the cost resolves
    assert float(info["kkt"].max()) < 1e-6
    vm0, eff0 = bound().solve(torch.zeros_like(qmax))
    assert bool((J <= plant.cost(vm0, eff0) + 1e-12).all())
    starts = torch.as_tensor(gen.uniform(-1.0, 1.0, (5, n, 6))) * qmax
    q2, _, _, info2 = central.optimum(bound(), qmax, iters=3 * central.ITERS, extra_starts=starts, return_info=True)
    gain = J - info2["cost"]
    improved = (gain > 1e-4) | (gain > 1e-3 * J.abs())
    assert float(improved.double().mean()) <= 0.01
    assert float(gain.max()) < 1e-9, float(gain.max())
    spread = info2["cost_by_start"].max(dim=0).values - info2["cost_by_start"].min(dim=0).values
    assert float(spread.max()) < 1e-9, float(spread.max())
    assert float((q2 - q).abs().max()) < 1e-3
    # tracking. The exchange falls nearly one for one with every inverter, so what the box allows is the interval
    # between the exchange with all inverters at +qmax and at -qmax.
    err = parts["err"]
    err0 = pb.parts(torch.zeros_like(q))["err"]
    assert float(err.pow(2).mean().sqrt()) < 0.15 * float(err0.pow(2).mean().sqrt())
    lo, hi = pb.q_sub(qmax), pb.q_sub(-qmax)
    assert bool((lo < hi).all())
    saturated = (q.abs() >= qmax - 1e-9).any(dim=1)
    in_band = plant.excess(vm, central.MARGIN).amax(dim=1) == 0
    free = ~saturated & in_band                                  # no inverter at its limit, no bus beyond the margin
    assert int(free.sum()) >= 40
    assert float(err[free].abs().max()) < 0.02, float(err[free].abs().max())
    unreachable = (r < lo) | (r > hi)
    assert bool((err[unreachable].abs() > 1e-3).all())           # outside the interval the error cannot vanish
    assert float(unreachable.double().mean()) < 0.05
