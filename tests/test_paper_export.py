"""The export for figures and tables: same comparisons as the analysis module, no silent use of an incomplete run."""
import importlib.util
import pathlib

import numpy as np
import pytest

pytest.importorskip("torch")
spec = importlib.util.spec_from_file_location("commloss_export", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "commloss_export.py")
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)


def write(base, pv, seed, shift):
    weeks, cfg, grp = [a.ravel() for a in np.meshgrid([4, 9, 14], [0, 1], [0, 1, 2], indexing="ij")]
    rng = np.random.default_rng(seed)
    x = 0.03 + 0.01 * rng.random((3, len(weeks))); x[2] = x[1] - shift
    d = base / f"pv{pv:g}"; d.mkdir(parents=True, exist_ok=True)
    np.savez(d / f"rollout_main_test{f'_s{seed}' if seed else ''}.npz", names=np.array(["hold", "switch_setpoint", "aware_sharp"]), week=weeks, cfg_true=cfg,
             cfg_cmd=cfg, group=grp, settings=np.array([(1.0, 60.0), (0.5, 60.0), (0.0, 60.0)]), lock="abc", j_eval=x, loss_kw=x * 900, any_viol=x / 10)


def test_export_repeats_the_analysis(tmp_path):
    for pv in (1.0, 1.5):
        for s in (0, 1):
            write(tmp_path, pv, s, 0.002)
    r = X.one_task(tmp_path, "loss", "test", {"j_eval": 0.5, "loss_kw": 0.5, "any_viol": 0.05})["main"]
    c = r["analysis"]["comparisons"]["switch_setpoint/j_eval"]
    assert c["diff"] == pytest.approx(-2.0) and c["verdict"] == "win" and r["seeds"] == [0, 1] and r["locks"] == ["abc"]
    assert r["primary_mean"]["aware_sharp"]["j_eval"] - r["primary_mean"]["switch_setpoint"]["j_eval"] == pytest.approx(-2.0)
    assert np.mean(r["week_means"]["hold"]["j_eval"]) == pytest.approx(r["primary_mean"]["hold"]["j_eval"])
    assert r["by_setting"][1]["hold"]["j_eval"] == pytest.approx(r["primary_mean"]["hold"]["j_eval"])    # only 0 < a < 1 is primary
    w = r["weight_sensitivity"]                                   # 90 % of the cost is losses, 10 % the voltage term
    assert w["1"]["proposed_minus"]["switch_setpoint"]["diff"] == pytest.approx(-2.0)
    assert w["10"]["proposed_minus"]["switch_setpoint"]["diff"] == pytest.approx(-2.0 * 1.9)
    assert w["0.1"]["proposed_minus"]["switch_setpoint"]["diff"] == pytest.approx(-2.0 * 0.91)


def test_incomplete_run_is_refused(tmp_path):
    write(tmp_path, 1.0, 0, 0.002); write(tmp_path, 1.0, 1, 0.002); write(tmp_path, 1.5, 0, 0.002)
    with pytest.raises(SystemExit, match="not complete"):
        X.one_task(tmp_path, "loss", "test", {})
