"""Cross-platform tolerance test (plan Compute: native Windows fallback). The golden episodes on this platform against
the Linux x86-64 reference values in tests/golden/tolerance_draw2000.json: per-day aggregates of the per-minute cost,
v_int and set points, and every pre-specified metric, <= 1e-9 relative; vm_flag / config / box_change counts and every
integer, flag and label exact. Timing draw 2000, non-learning arms only (cvvbench.runner.golden)."""
import pytest

from cvvbench.runner import golden

REF = golden.load(golden.GOLDEN_DIR / golden.TOLERANCE_NAME)


@pytest.fixture(scope="module")
def got():
    return golden.compute()


def test_reference_is_small_and_has_no_per_minute_arrays():
    assert REF["version"] == golden.TOLERANCE_VERSION and REF["platform"] == golden.REFERENCE_PLATFORM
    assert set(golden.key(f, c, a, d) for f, c, a, hp, d in golden.CASES) <= set(REF["episodes"])
    for k, e in REF["episodes"].items():
        assert len(e["cost"]) == len(e.get("v_int", e["cost"])) == e["n_ticks"] // 1440 and all(len(v) <= 8 for v in e["sums"].values())


def test_golden_tolerance(got):
    bad = golden.compare(REF, got)
    assert not bad, f"{len(bad)} differences beyond {golden.REL_TOL:g} on {golden.platform_tag()}:\n" + "\n".join(bad[:40])


def test_compare_catches_a_change():
    import copy
    k = sorted(REF["episodes"])[0]
    g = copy.deepcopy(REF); g["episodes"][k]["cost"][0]["sum"] *= 1 + 1e-8
    assert any("relative" in x for x in golden.compare(REF, g))
    g = copy.deepcopy(REF); g["episodes"][k]["config"][0] += 1
    assert any("exact" in x for x in golden.compare(REF, g))
    g = copy.deepcopy(REF); g["episodes"][k]["cost"][0]["sum"] *= 1 + 1e-12
    assert golden.compare(REF, g) == []
    g = copy.deepcopy(REF); g["metrics"][sorted(REF["metrics"])[0]]["n_ticks"] += 1
    assert any("exact" in x for x in golden.compare(REF, g))


def test_withheld_violation_fields_are_skipped_not_dropped():
    """Before the freeze vm_flag / v_int are not computed (run_one I-064): the reference lists them as withheld. A
    platform that computes them (after the freeze) is compared on every other field; a missing field still fails."""
    import copy
    k = sorted(REF["episodes"])[0]
    assert REF["episodes"][k]["withheld"] == ["v_int", "vm_flag"]
    g = copy.deepcopy(REF); g["episodes"][k]["vm_flag"] = [3]
    assert golden.compare(REF, g) == []
    g = copy.deepcopy(REF); del g["episodes"][k]["config"]
    assert golden.compare(REF, g)


def test_platform_file_choice(tmp_path, monkeypatch):
    monkeypatch.setattr(golden, "GOLDEN_DIR", tmp_path)
    (tmp_path / golden.GOLDEN_NAME).write_text("{}", encoding="utf-8")
    assert golden.golden_path("windows-x86_64") == tmp_path / golden.GOLDEN_NAME
    assert not golden.has_own_hashes("windows-x86_64") and golden.has_own_hashes(golden.REFERENCE_PLATFORM)
    (tmp_path / "windows-x86_64").mkdir(); (tmp_path / "windows-x86_64" / golden.GOLDEN_NAME).write_text("{}", encoding="utf-8")
    assert golden.golden_path("windows-x86_64") == tmp_path / "windows-x86_64" / golden.GOLDEN_NAME
    assert golden.has_own_hashes("windows-x86_64")
    assert golden.golden_path(golden.REFERENCE_PLATFORM) == tmp_path / golden.GOLDEN_NAME
    assert golden.platform_tag() in ("linux-x86_64", "windows-x86_64", "linux-arm64", "macos-arm64", "macos-x86_64")


def test_violation_and_cost_functions_at_the_limits():
    """Ruling 2026-12-26 (b): vm_flag / v_int / cost on a synthetic voltage array at, just below and just above every
    limit (offsets 0, +-1e-12, +-1e-9, +-1e-6 p.u.) against stored Linux values: flags exact, values <= 1e-9 relative.
    The runner's own per-tick expression is checked too, and must still be the one in run_one."""
    import inspect
    from cvvbench.runner import run_one
    assert golden.RUNNER_VIOLATION_EXPR in inspect.getsource(run_one)
    ref = golden.load(golden.GOLDEN_DIR / golden.LIMITS_NAME)
    got = golden.limit_values()
    bad = golden.compare_limits(ref, got)
    assert not bad, "\n".join(bad[:40])
    assert got["vm_flag"] == got["runner_vm_flag"]
    assert ref["platform"] == golden.REFERENCE_PLATFORM


def test_post_freeze_check_refuses_before_the_freeze(tmp_path):
    import pathlib
    import subprocess
    import sys
    from cvvbench.runner import manifest
    if manifest.frozen():
        pytest.skip("frozen: the check itself runs (workstation run)")
    root = pathlib.Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, str(root / "scripts" / "make_golden.py"), "--post-freeze-check", "--out",
                        str(tmp_path / "pf.json")], capture_output=True, text=True, cwd=root)
    assert r.returncode != 0 and "only after the freeze" in (r.stdout + r.stderr)
    assert not (tmp_path / "pf.json").exists()


WIN_KEY = "mvrural_x2/MV-mix/U2|MV-mix:background"
WIN = dict(primary=2.466836117982643e-06, day_num=1.4799972833969745e-09)      # the Windows values (A10 §2)


def _with(ref, pp=None, num=None):
    import copy
    g = copy.deepcopy(ref); m = g["metrics"][WIN_KEY]
    if pp is not None:
        m["primary"] = m["ratio_of_sums"] = pp; m["x_window"]["array"][0] = pp
    if num is not None:
        m["day_num"]["array"][0] = num
    return g


def test_cost_difference_rule_a10():
    """A10 §2: the four Windows values pass (they fail the plain 1e-9 relative rule); 2e-9 pp fails; a changed episode
    cost (1e-8 relative) still fails; a VM metric is not covered by the new rule."""
    import copy
    m = REF["metrics"][WIN_KEY]
    assert m["endpoint"] in golden.COST_DIFF_ENDPOINTS
    assert m["primary"] == 2.4668361121998235e-06 and m["day_num"]["array"][0] == 1.479997277704066e-09
    g = _with(REF, WIN["primary"], WIN["day_num"])
    assert golden.compare(REF, g) == []
    assert abs(WIN["primary"] - m["primary"]) / m["primary"] > golden.REL_TOL      # the old rule would fail them
    bad = golden.compare(REF, _with(REF, m["primary"] + 2e-9))
    assert len(bad) == 3 and all("absolute" in x for x in bad)                     # primary, ratio_of_sums, x_window
    bad = golden.compare(REF, _with(REF, num=m["day_num"]["array"][0] + 2e-11 * m["day_den"]["array"][0]))
    assert len(bad) == 1 and ".day_num" in bad[0]
    g = copy.deepcopy(g); g["episodes"]["mvrural_x2/MV-mix/U2"]["cost"][0]["sum"] *= 1 + 1e-8
    assert any("episodes.mvrural_x2/MV-mix/U2.cost" in x for x in golden.compare(REF, g))
    R = copy.deepcopy(REF); R["metrics"][WIN_KEY]["VM_W"] = 1e-3                     # a VM metric: 1e-9 relative
    g = copy.deepcopy(R); g["metrics"][WIN_KEY]["VM_W"] = 1e-3 * (1 + 2e-9)          # 2e-12 absolute, 2e-9 relative
    assert any(".VM_W" in x and "relative" in x for x in golden.compare(R, g))
    assert set(golden.PP_KEYS) == {"primary", "ratio_of_sums", "x_window"} and golden.DAY_NUM_KEY == "day_num"
