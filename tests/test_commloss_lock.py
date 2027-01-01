"""Lock and one-time rule of the intermittent-communication study, on a small copy of the repository layout."""
import json
import subprocess

import numpy as np
import pytest

from cvvbench.commloss import lock as L

RUN = dict(tag="full", tasks=["loss", "pccreq"], feeder="case33bw", pv=[1.0, 1.5], methods=["hold", "aware"], seed=0,
           noise_seed=0, eval_seeds=2, n_static=100, cap=None, weeks=0, no_stress=False)
EFFECT = {"j_eval": 0.1, "loss_kw": 0.1, "any_viol": 0.01}
OK = dict(proposed="aware", primary_tasks=["loss", "pccreq"], eval_seeds=2, professor_approval="D-099, 2027-01-05",
          smallest_effect={"loss": EFFECT, "pcc0": {"j_eval": None}, "pccreq": {**EFFECT, "q_abs_err": 0.01}})


@pytest.fixture()
def repo(tmp_path):
    for f in L.FILES:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("x\n")
    (tmp_path / L.PLAN).write_text("| Status | LOCKED v1.0 |\n")
    (tmp_path / "src/cvvbench/commloss").mkdir(parents=True)
    (tmp_path / "src/cvvbench/commloss/policies.py").write_text("a = 1\n")
    (tmp_path / ".gitignore").write_text("results/\n")
    (tmp_path / "results").mkdir()
    (tmp_path / L.CERT_FILE).write_text("{}")
    for f in L.policy_files(tmp_path, RUN):
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"weights")
    for a in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", str(tmp_path), *a], check=True)
    return tmp_path


def test_ready_study_has_no_problem_and_each_gap_is_named(repo):
    assert L.problems(repo, RUN, OK) == []
    p = " | ".join(L.problems(repo, RUN, {**OK, "professor_approval": None, "eval_seeds": 5}))
    assert "professor_approval" in p and "eval_seeds" in p
    assert "smallest_effect.loss.j_eval" in " ".join(L.problems(
        repo, RUN, {**OK, "smallest_effect": {**OK["smallest_effect"], "loss": {**EFFECT, "j_eval": None}}}))
    (repo / L.PLAN).write_text("| Status | **DRAFT** |\n text **[SLOT S-9]** and **[SLOT S-1] - later**\n")
    p = " | ".join(L.problems(repo, RUN, OK))
    assert "S-1, S-9" in p and "DRAFT" in p and "uncommitted" in p


def test_missing_policy_and_test_week_in_development_results_block_the_lock(repo):
    f = repo / "results/commloss/full/pv1/policies/aware.pt"
    f.unlink()
    assert "missing" in L.problems(repo, RUN, OK)[0]
    f.write_bytes(b"weights")
    np.savez(repo / "results/commloss/full/pv1/static_val.npz", week=np.array([3, 8]))
    assert L.problems(repo, RUN, OK) == []
    np.savez(repo / "results/commloss/full/pv1/rollout_main_val.npz", week=np.array([3, 4]))
    assert "test weeks" in L.problems(repo, RUN, OK)[0]


@pytest.mark.parametrize("name", ["results/commloss/full/pccreq/pv1.5/policies/aware.pt", L.CERT_FILE, L.PLAN,
                                  L.SETTINGS, "src/cvvbench/commloss/policies.py",
                                  "results/commloss/full/pv1/train.json"])
def test_any_change_after_the_lock_refuses(repo, name):
    L.write(repo, RUN)
    assert L.check(repo, RUN, "loss")["total"]
    (repo / name).write_bytes(b"changed")
    with pytest.raises(L.Refused, match=name.split("/")[-1]):
        L.check(repo, RUN, "loss")


def test_a_new_source_file_or_another_package_version_refuses(repo, monkeypatch):
    L.write(repo, RUN)
    (repo / "src/cvvbench/commloss/extra.py").write_text("b = 2\n")
    with pytest.raises(L.Refused, match="extra.py"):
        L.check(repo, RUN)
    (repo / "src/cvvbench/commloss/extra.py").unlink()
    v = L.versions()
    monkeypatch.setattr(L, "versions", lambda: {**v, "torch": "0.0"})
    with pytest.raises(L.Refused, match="torch"):
        L.check(repo, RUN)


def test_no_lock_and_other_settings_refuse(repo):
    with pytest.raises(L.Refused, match="no lock"):
        L.check(repo, RUN)
    L.write(repo, RUN)
    with pytest.raises(L.Refused, match="n_static"):
        L.check(repo, {**RUN, "n_static": 10})
    with pytest.raises(L.Refused, match="pcc0"):
        L.check(repo, RUN, "pcc0")


def test_line_ends_do_not_matter_for_text(repo):
    L.write(repo, RUN)
    (repo / L.PLAN).write_bytes((repo / L.PLAN).read_bytes().replace(b"\n", b"\r\n"))
    L.check(repo, RUN)


def test_a_finished_step_runs_once_and_an_interrupted_one_may_be_repeated(repo):
    rec = L.write(repo, RUN)
    out = repo / "results/commloss/full/pv1/rollout_main_test.npz"
    assert L.begin(repo, rec, "loss/pv1/main") == 1
    assert L.begin(repo, rec, "loss/pv1/main") == 2                      # power cut: started, never finished
    np.savez(out, week=np.array([4]))
    L.finish(repo, rec, "loss/pv1/main", out)
    with pytest.raises(L.Refused, match="once"):
        L.begin(repo, rec, "loss/pv1/main")
    assert L.begin(repo, rec, "loss/pv1.5/main") == 1
    assert L.verify_outputs(repo, rec) == []
    np.savez(out, week=np.array([9]))
    assert L.verify_outputs(repo, rec) == ["results/commloss/full/pv1/rollout_main_test.npz"]


def test_a_second_lock_is_an_amendment_with_history(repo):
    a = L.write(repo, RUN)
    with pytest.raises(L.Refused, match="amend"):
        L.write(repo, RUN)
    out = repo / "results/x.npz"
    np.savez(out, week=np.array([4]))
    L.begin(repo, a, "s"), L.finish(repo, a, "s", out)
    (repo / "src/cvvbench/commloss/policies.py").write_text("a = 2\n")
    b = L.write(repo, RUN, amend="bug in x")
    assert b["after_results"] and b["changed"] == ["src/cvvbench/commloss/policies.py"]
    assert b["history"][0]["total"] == a["total"] != b["total"]
    assert json.loads((repo / L.LOCK_FILE).read_text())["amendment"] == "bug in x"


def test_one_process_may_cover_one_of_the_locked_pv_scales_only_where_allowed(repo):
    rec = L.write(repo, RUN)
    one = {**RUN, "pv": [1.5]}
    assert L.check(repo, one, "loss", part=True)["total"] == rec["total"]
    with pytest.raises(L.Refused, match="pv"):
        L.check(repo, one, "loss")                                         # the report needs both
    with pytest.raises(L.Refused, match="pv"):
        L.check(repo, {**RUN, "pv": [2.0]}, "loss", part=True)
    with pytest.raises(L.Refused, match="eval_seeds"):
        L.check(repo, {**one, "eval_seeds": 1}, "loss", part=True)


def test_finished_is_known_per_step_and_per_lock(repo):
    rec = L.write(repo, RUN)
    L.begin(repo, rec, "s")
    assert not L.finished(repo, rec, "s")
    out = repo / "results/x.npz"
    np.savez(out, week=np.array([4]))
    L.finish(repo, rec, "s", out)
    assert L.finished(repo, rec, "s") and not L.finished(repo, rec, "t") and not L.finished(repo, {"total": "other"}, "s")
