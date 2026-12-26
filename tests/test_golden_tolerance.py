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
