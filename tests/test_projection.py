"""Step 4a: projection onto the frozen hulls. References: an independent NNLS formulation (scipy), the KKT
certificate, and the vertex/interior identities. Uses the frozen 613- and 874-vertex sets."""
import numpy as np
import pytest
from scipy.optimize import nnls

from cvvbench.control import projection
from cvvbench.data import frozen
from cvvbench.grid import feeders
from cvvbench.plants import nominal


@pytest.fixture(scope="module", params=["case33bw", "mvrural_x2"])
def hull(request):
    F = feeders.build(request.param)
    X0 = nominal.x0(F)
    return request.param, frozen.vertex_set(F.decl, X0), X0


def _nnls_ref(V, X, big=1e4):
    """min ||sum w_k V_k - X||_F, w >= 0, sum w = 1, via NNLS with a heavily weighted sum row (independent of Wolfe)."""
    F = V.reshape(len(V), -1).T; s = np.abs(F).max()
    A = np.vstack([F / s, big * np.ones(len(V))]); b = np.r_[X.ravel() / s, big]
    w, _ = nnls(A, b, maxiter=20000)
    w = w / w.sum()
    return (w @ V.reshape(len(V), -1)).reshape(X.shape)


def test_files_are_the_frozen_ones():
    for m in ("wolfe2", "wolfe3"):
        assert projection.file_sha(m) == projection.FROZEN_SHA[m]


def test_wolfe3_only_on_ratified_vertex_sets(hull):
    """D-021: wolfe3 is ratified for the two frozen vertex sets only; any other set needs A5's test again."""
    _, V, X0 = hull
    with pytest.raises(PermissionError):
        projection.Projector(V, np.linalg.norm(X0, 2), method="wolfe3")
    with pytest.raises(PermissionError):
        projection.Projector(V, np.linalg.norm(X0, 2), method="wolfe3", vertex_set_sha="0" * 64)
    for sha in projection.WOLFE3_RATIFIED_SETS:
        P = projection.Projector(V, np.linalg.norm(X0, 2), method="wolfe3", vertex_set_sha=sha)
        assert P.counters["cap_hits"] == 0


def test_cap_hit_counter_sees_capped_first_pass(hull, monkeypatch):
    """The wrapper counts a first pass that stops at its cap; forcing the cap to 1 iteration must register hits
    while the retry still returns a valid convex combination."""
    from cvvbench.control import wolfe3
    _, V, X0 = hull
    n0 = np.linalg.norm(X0, 2)
    P = projection.Projector(V, n0, method="wolfe3", vertex_set_sha=next(iter(projection.WOLFE3_RATIFIED_SETS)))
    inner = wolfe3.wolfe.__wrapped__
    monkeypatch.setattr(wolfe3, "wolfe", projection._counting(
        lambda P_, S=None, w=None, tol=1e-12, abst=0.0, itmax=500: inner(P_, S, w, tol, abst, 1 if itmax == 500 else itmax)))
    rng = np.random.default_rng(3)
    for _ in range(5):
        P(X0 + 0.5 * n0 * rng.standard_normal(X0.shape) / 6)
    assert P.counters["cap_hits"] > 0


def test_vertices_interior_exterior(hull):
    name, V, X0 = hull
    n0 = np.linalg.norm(X0, 2); rng = np.random.default_rng(11)
    P = projection.Projector(V, n0)
    # vertices return themselves
    for k in rng.choice(len(V), 10, replace=False):
        assert np.linalg.norm(P(V[k]) - V[k]) <= 1e-6 * n0
    # interior convex combinations: within abst
    for _ in range(20):
        idx = rng.choice(len(V), 5, replace=False); lam = rng.dirichlet(np.ones(5))
        X = np.tensordot(lam, V[idx], 1)
        assert np.linalg.norm(P(X) - X) <= 1e-6 * n0 * (1 + 1e-9)
    # exterior: tight projector vs independent NNLS reference and the KKT certificate
    T = projection.Projector(V, n0, abst_rel=0.0)
    worst_ref = worst_kkt = 0.0
    for _ in range(8):
        X = V[rng.integers(len(V))] + rng.normal(size=X0.shape) * 0.3 * n0
        Pt = T(X); Pr = _nnls_ref(V, X)
        dt, dr = np.linalg.norm(Pt - X), np.linalg.norm(Pr - X)
        assert dt <= dr + 1e-9 * n0          # Wolfe's point is at least as close as the reference's feasible point
        worst_ref = max(worst_ref, np.linalg.norm(Pt - Pr) / n0)
        x = (Pt - X).ravel(); G = V.reshape(len(V), -1) - X.ravel()
        worst_kkt = max(worst_kkt, (x @ x - (G @ x).min()) / (n0 * np.linalg.norm(x)))
        Pr6 = P(X); assert np.linalg.norm(Pr6 - Pt) <= 1e-6 * n0     # run-time setting agrees at abst on exterior points
    print(f"{name}: |V|={len(V)} exterior tight vs NNLS {worst_ref:.1e} ||X0||, KKT {worst_kkt:.1e}; counters {T.counters}")
    assert worst_kkt <= 1e-8 and worst_ref <= 1e-4 and P.counters["nonconverged"] == 0


def test_wolfe3_agrees_with_wolfe2(hull):
    _, V, X0 = hull
    n0 = np.linalg.norm(X0, 2); rng = np.random.default_rng(5)
    a = projection.Projector(V, n0); b = projection.Projector(V, n0, method="wolfe3", allow_unratified=True)
    worst = 0.0
    for _ in range(30):
        X = X0 + rng.normal(size=X0.shape) * n0 * rng.choice([0.01, 0.1, 0.5])
        worst = max(worst, np.linalg.norm(a(X) - b(X)) / n0)
    assert worst <= 2e-6     # both at abst = 1e-6 ||X0||; measured closed-loop agreement 1e-11 (A8 §7.6 e5)


def test_checkpoint_resume_is_bit_identical(hull):
    _, V, X0 = hull
    n0 = np.linalg.norm(X0, 2); rng = np.random.default_rng(9)
    seq = [X0 + rng.normal(size=X0.shape) * 0.05 * n0 for _ in range(40)]
    a = projection.Projector(V, n0); full = [a(X) for X in seq]
    b = projection.Projector(V, n0); first = [b(X) for X in seq[:20]]; st = b.state_dict()
    c = projection.Projector(V, n0); c.load_state_dict(st); rest = [c(X) for X in seq[20:]]
    assert all(np.array_equal(x, y) for x, y in zip(full, first + rest))
