"""D-025 checkpoint costing (runner/costing.py): worker count, wall time, ladder, escalation plan. Timing data only
(synthetic tables and the container timing of no-learning arms); nothing is run here."""
import json
import pathlib

import pytest

from cvvbench.runner import costing, matrix

TIMING = pathlib.Path(__file__).resolve().parents[1] / "AGENT_REPORTS/phase4/pilot_code/a8w2/timing.json"


def test_tables_priors_and_measured_override():
    tab, src = costing.tables("central")
    assert tab["case33bw"]["day"] == matrix.PRIOR_COST["case33bw"]["day"] and set(src["case33bw"].values()) == {"prior"}
    con, _ = costing.tables("conservative")
    assert con["case33bw"]["day"]["N3"] > tab["case33bw"]["day"]["N3"] and con["case33bw"]["offline"]["N3"] == 130.4
    t = {"results": {"case33bw/33-ii/N3": dict(median=2.0, parts_median_s_per_day={"proj": 0.5}, offline_init_cpu_s=99.0)}}
    m, s = costing.tables("conservative", t)
    assert m["case33bw"]["day"]["N3"] == 2.0 and m["case33bw"]["proj"]["N3"] == 0.5 and m["case33bw"]["offline"]["N3"] == 99.0
    assert s["case33bw"]["N3"] == "measured" and s["mvrural_x2"]["N3"] == "prior"


def test_cost_by_hand():
    tab, _ = costing.tables("central")
    rows = [dict(feeder="case33bw", arm="B2", days=10, cell_role="core"),
            dict(feeder="case33bw", arm="B2", days=10, cell_role="safety_pair", projection="none"),
            dict(feeder="case33bw", arm="N3", days=30, cell_role="tuning", hp_key="trial0"),
            dict(feeder="case33bw", arm="N3", days=30, cell_role="tuning", hp_key="trial0"),   # same state: one init
            dict(feeder="case33bw", arm="N3", days=30, cell_role="tuning", hp_key="trial1")]
    t = tab["case33bw"]
    want = (t["day"]["B2"] * 10 + (t["day"]["B2"] - t["proj"]["B2"]) * 10 + 3 * 30 * t["day"]["N3"] + 5 * t["setup"]
            + 2 * t["offline"]["N3"]) / 3600
    c = costing.cost(rows, tab)
    assert c["cpu_h"] == pytest.approx(want, rel=1e-12) and c["runs"] == 5


def test_workers_ram_or_cores():
    w = costing.workers(2048.0, 32.0, 8)                 # RAM: floor(28 GB / 2.5 GB) = 11; cores: 7
    assert (w["workers"], w["by_ram"], w["by_cores"], w["limited_by"]) == (7, 11, 7, "cores")
    w = costing.workers(6000.0, 32.0, 16)                # RAM: floor(28672 / 7500) = 3
    assert (w["workers"], w["limited_by"]) == (3, "RAM")
    assert costing.workers(1e9, 32.0, 8)["workers"] == 1
    assert costing.wall_h(70.0, 7, 0.1) == pytest.approx(10.1)


def _scaled(k):
    tab, _ = costing.tables("central")
    for f in tab:
        tab[f]["day"] = {a: v * k for a, v in tab[f]["day"].items()}
    return tab


def test_ladder_steps_in_order():
    base = costing.C(_scaled(1.0))["cpu_h"]
    assert costing.ladder(_scaled(1.0), 7)["step"] == 1                      # ~180 CPU-h, ~26 h on 7 workers
    k = 260.0 / base                                                         # > 250 at step 1
    lad = costing.ladder(_scaled(k), 7)
    assert lad["step"] >= 2 and [s["step"] for s in lad["steps"]] == list(range(1, lad["step"] + 1))
    assert all(not s["fits"] for s in lad["steps"][:-1]) and lad["steps"][-1]["fits"]
    cs = [s["C_cpu_h"] for s in lad["steps"]]
    assert cs == sorted(cs, reverse=True)
    lad = costing.ladder(_scaled(1.0), 1)                                    # 1 worker: the 72-h condition binds
    assert lad["step"] in (3, 4, 5) and all(s["wall_h"] > 72 for s in lad["steps"][:-1])
    assert costing.ladder(_scaled(100.0), 7)["step"] == 5                    # KR-6 redirect, no raise


@pytest.mark.skipif(not TIMING.exists(), reason="container timing record absent")
def test_checkpoint_record_container_timing():
    t = json.loads(TIMING.read_text())
    ck = costing.checkpoint(t, peak_rss_mb=1500.0, ram_gb=32.0, cores=8, kr6_wall_h=120.0)
    assert ck["cap_cpu_h"] == 250.0 and ck["wall_cap_h"] == 72.0 and ck["workers"]["workers"] == 7
    c, k = ck["models"]["central"], ck["models"]["conservative"]
    assert 170 < c["C_cpu_h"] < 190 and c["C_cpu_h"] < k["C_cpu_h"]        # A8 report §12.2: 179.6 / 188.4
    assert c["ladder"]["step"] == 1 and c["escalation_plan_worst_case"]["not_run"] == []
    assert c["learning_arms_timed"] == [] and c["sources"]["case33bw"]["B5"] == "measured"
    banned = {"J", "VM", "J_exc", "J_post", "box_change_minutes", "v_int", "vm_flag", "cost"}
    def keys(d):
        if isinstance(d, dict):
            for kk, v in d.items():
                yield kk; yield from keys(v)
        elif isinstance(d, list):
            for v in d:
                yield from keys(v)
    assert banned.isdisjoint(set(keys(ck)))                                  # timing fields only
