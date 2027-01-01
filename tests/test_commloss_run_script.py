"""The run script's bookkeeping: what `--add` keeps, seeds, age bins, and the refusals of the confirmatory run."""
import argparse
import importlib.util
import json
import pathlib
import subprocess
import sys

import numpy as np
import pytest

torch = pytest.importorskip("torch")

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("commloss_run", ROOT / "scripts" / "commloss_run.py")
R = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(R)
from cvvbench.commloss import policies, scenarios, simulate  # noqa: E402

BASE = dict(week=np.array([3, 8]), cfg_true=np.array([0, 1]), cfg_cmd=np.array([0, 1]), group=np.array([0, 0]),
            settings=np.array([(0.5, 60.0)]))


@pytest.fixture()
def args(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "ROOT", tmp_path)
    a = argparse.Namespace(tag="t", task="loss", add=True, feeder="case33bw", steps=5, restarts=1, lr=0.03, batch=8, pool=2,
                           val_batches=1, val_every=0, seed=0, noise_seed=0, unroll=False)
    (R.outdir(a, 1.0) / "policies").mkdir()
    for n in ("hold", "aware"):
        (R.outdir(a, 1.0) / "policies" / f"{n}.pt").write_bytes(n.encode())
    return a


def result(args, ids, **over):
    f = R.rollout_file(args, 1.0, "main", "val", 0)
    R.save_npz(f, names=np.array(["hold", "aware"]), lock="None", j_eval=np.array([[1.0, 2.0], [3.0, 4.0]]),
               age_j=np.ones((2, 2, 5)), **({} if ids is None else {"policy_ids": json.dumps(ids)}), **{**BASE, **over})
    return f


def test_add_keeps_results_only_for_the_same_trajectories_and_parameters(args):
    ids = R._policy_ids(args, 1.0, ["hold", "aware", "switch_setpoint"])
    assert ids["switch_setpoint"] == "-"
    f = result(args, {n: ids[n] for n in ("hold", "aware")})
    k = R._keep(args, 1.0, f, BASE, ids)
    assert set(k) == {"hold", "aware"} and k["aware"]["j_eval"].tolist() == [3.0, 4.0] and k["hold"]["age_j"].shape == (2, 5)
    assert "week" not in k["hold"]
    assert R._keep(args, 1.0, f, {**BASE, "week": np.array([3, 13])}, ids) == {}
    assert set(R._keep(args, 1.0, f, BASE, {**ids, "aware": "retrained"})) == {"hold"}


def test_add_accepts_older_files_unless_the_parameters_are_newer(args):
    import os
    f = result(args, None)
    p = R.outdir(args, 1.0) / "policies" / "aware.pt"
    ids = R._policy_ids(args, 1.0, ["hold", "aware"])
    assert set(R._keep(args, 1.0, f, BASE, ids)) == {"hold", "aware"}
    os.utime(p, (f.stat().st_mtime + 60,) * 2)
    assert set(R._keep(args, 1.0, f, BASE, ids)) == {"hold"}


def test_stored_training_is_kept_only_with_the_same_settings(args):
    R.save_text(R.outdir(args, 1.0) / "train.json", json.dumps(dict(cap=19.0, methods={"hold": {}, "aware": {}, "gone": {}},
                                                                    args=vars(args))))
    assert set(R.stored_training(args, 1.0, 19.0)) == {"hold", "aware"}                 # "gone" has no parameter file
    with pytest.raises(SystemExit, match="steps"):
        R.stored_training(argparse.Namespace(**{**vars(args), "steps": 6}), 1.0, 19.0)
    with pytest.raises(SystemExit, match="slope cap"):
        R.stored_training(args, 1.0, 18.0)
    assert R.stored_training(argparse.Namespace(**{**vars(args), "add": False}), 1.0, 19.0) == {}


def test_seed_zero_keeps_the_old_file_name_and_further_seeds_differ(args):
    assert R.rollout_file(args, 1.0, "main", "val", 0).name == "rollout_main_val.npz"
    assert R.rollout_file(args, 1.0, "main", "val", 2).name == "rollout_main_val_s2.npz"
    st = [(0.5, 60.0)]
    a, b = R._links(st, 8, 672, (301, 0)), R._links(st, 8, 672, (301, 0, 1))
    assert (a[0] != b[0]).any() and (a[0] == R._links(st, 8, 672, (301, 0))[0]).all() and a[0][0].all()


def test_common_mode_condition_gives_every_inverter_the_same_link():
    up = R._links(R.COMMON, 20, 672, (303, 0), 1.0)
    for (a, _), u in zip(R.COMMON, up):
        assert (u == u[:, :, :1]).all()
    assert abs(np.concatenate(up[:2]).mean() - 0.8) < 0.05


def test_confirmatory_steps_refuse_without_a_lock_and_never_train():
    if (ROOT / R.locking.LOCK_FILE).exists():
        pytest.skip("the study is locked in this checkout")
    for cmd, msg in (("static", "no lock"), ("rollout", "no lock"), ("report", "no lock"), ("train", "nothing is trained")):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/commloss_run.py"), cmd, "--tag", "none", "--confirm"],
                           capture_output=True, text=True)
        assert r.returncode != 0 and msg in r.stderr, (cmd, r.stderr[-300:])


def test_age_bins_and_optimum_reference_on_a_short_run():
    """One validation day, base topology: minutes add up over the bins, and the reference is the table's optimum."""
    from cvvbench.commloss import plant
    grid = plant.Grid.build("case33bw", 1.0)
    day = int(scenarios.days_of("val")[0])
    table = scenarios.Table.build(grid, splits=("val",), days=[day, day + 1], cache=False)
    flat = scenarios.stream(grid, days=[day, day + 1])
    st = {k: flat[k][None] for k in ("S", "p", "qmax", "r")}
    st["minute0"] = flat["minute0"]
    up = np.ones((192, 1, 6), bool)
    up[97:] = False                                               # last command at 00:00 of the second day
    traj = simulate.build_trajectories(1, [0], [up])
    pol = policies.make("hold", grid.S, 19.0)
    r = simulate.per_unit(simulate.rollout(pol, grid, table, st, traj))
    assert r["age_minutes"].tolist() == [[15.0, 45.0, 180.0, 1200.0, 0.0]]
    assert r["age_j"].sum() / 1440 == pytest.approx(r["j_eval"][0], rel=1e-12)
    ref = simulate.optimum_reference(grid, table, st, traj)
    k = table.k_of(torch.as_tensor(np.arange((day + 1) * 1440, (day + 2) * 1440, 15)))
    # J_eval of the optimum is its loss plus the small excess above the limits without margin
    assert ref[0] >= float(table.loss_mw[k, 0].mean()) - 1e-12 and ref[0] < r["j_eval"][0]


class Flip(torch.nn.Module):
    """An unstable rule: full output with the opposite sign every minute. `amp` scales it."""
    def __init__(self, amp):
        super().__init__()
        self.amp, self.k = amp, 0

    def target(self, q0, v0, p0, age, v, p, qmax, rating):
        self.k += 1
        return self.amp * rating * (-1) ** self.k


@pytest.mark.parametrize("amp, want", [(0.3, 1.0), (0.001, 0.0)])
def test_oscillation_metric_sees_a_rule_that_changes_direction_every_minute(amp, want):
    from cvvbench.commloss import plant
    grid = plant.Grid.build("case33bw", 1.0)
    day = int(scenarios.days_of("val")[0])
    table = scenarios.Table.build(grid, splits=("val",), days=[day, day + 1], cache=False)
    flat = scenarios.stream(grid, days=[day, day + 1])
    st = {k: flat[k][None] for k in ("S", "p", "qmax", "r")}
    st["minute0"] = flat["minute0"]
    traj = simulate.build_trajectories(1, [0], [np.ones((192, 1, 6), bool)])
    pol = Flip(amp)
    assert simulate.per_unit(simulate.rollout(pol, grid, table, st, traj))["osc"][0] == pytest.approx(want, abs=1e-9)
