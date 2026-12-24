"""configs/analysis/g2_inputs.yaml (A10 recheck N-1): generated from the G2 re-run files, equal to the plan's values."""
import pathlib

import pytest

from cvvbench.protocol import g2_inputs as G

PICKLES = pathlib.Path("/tmp/claude-0/s/127954732872/scratchpad/a5p3")


def _get(doc_c, doc_o, mc, wt):
    return doc_c[mc] if wt in G.PRIMARY else doc_o[mc][wt]


def test_file_loads_and_matches_the_plan():
    ce, ot, p, sha = G.load()
    assert p == G.PATH and len(sha) == 64
    assert set(ce) == {"33-i", "33-ii", "33-ii-T5", "33-iii", "MV-mix:ii", "MV-mix:iii", "MV-mix:background"}
    assert set(ot) == {"33-ii"} and set(ot["33-ii"]) == {"pooled_windows", "equal_config_weights"}
    for (mc, wt), want in G.PLAN.items():
        got = _get(ce, ot, mc, wt)
        for k, v in want.items():
            if k == "arm":
                assert got["arm"] == v, (mc, wt)
            elif (mc, k) == ("MV-mix:background", "mean"):
                assert round(got[k], 2) + 0.0 == v       # plan prints 0.000 for the v1 value -0.003 (issue N1-a)
            else:
                assert round(got[k], 3) + 0.0 == v, (mc, wt, k, got[k], v)
    assert G.means(ot) == {"33-ii": (ot["33-ii"]["pooled_windows"]["mean"], ot["33-ii"]["equal_config_weights"]["mean"])}


def test_sources_are_hashed_and_named():
    doc = G.yaml.safe_load(G.PATH.read_text())
    assert doc["format"] == G.FORMAT
    used = {c["source"] for c in doc["ceilings"].values()} | {c["source"] for w in doc["other_weightings"].values()
                                                               for c in w.values()}
    assert used == set(doc["sources"]) and all(len(s["sha256"]) == 64 for s in doc["sources"].values())


def test_file_regenerates_identically_from_the_result_files():
    if not all((PICKLES / f).exists() for f in (G.F33, G.FI, G.FMV, G.FMV_V1)):
        pytest.skip("G2 re-run result files not available")
    doc = G.yaml.safe_load(G.PATH.read_text())
    for f, s in doc["sources"].items():
        assert G.sha256(PICKLES / f) == s["sha256"], f
    assert G.dump(G.generate(PICKLES)) == G.PATH.read_text()


def test_load_refuses_a_ceiling_without_ci(tmp_path):
    doc = G.yaml.safe_load(G.PATH.read_text())
    del doc["ceilings"]["33-ii"]["lo"]
    p = tmp_path / "g.yaml"; p.write_text(G.yaml.safe_dump(doc))
    with pytest.raises(ValueError, match="lacks finite"):
        G.load(p)
