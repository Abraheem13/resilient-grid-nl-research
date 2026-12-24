"""I-090 (A6): independent check of the declared mult-adds per tick (protocol.budget.mult_adds).

The count here is INSTRUMENTED, not derived from the formulas: every array of the arm, its context and its inputs is
viewed as `Cnt`, an ndarray subclass that adds to a counter on each ufunc / numpy function call, by the shapes that
actually occur at run time (rules R1-R5 of budget.py; linear-algebra calls by the R5 cost of the shape seen).
Scalar-only Python arithmetic is invisible to it, so the declaration is compared with scalars=False.
Synthetic data only (D-019 item 7): no plant, no tuning or evaluation draw; only counts are produced.
"""
from __future__ import annotations

import dataclasses
import math

import numpy as np
import pytest
import scipy.linalg

from cvvbench.control import droop, ofo
from cvvbench.estimators.registry import ARMS
from cvvbench.protocol import budget as B

from test_estimators_a6 import make, priv_for, stream, world

_np_array, _np_asarray, _np_eye, _np_zeros, _np_ones, _np_full = (np.array, np.asarray, np.eye, np.zeros, np.ones,
                                                                  np.full)
COUNT = [0.0]
MUL = {"multiply", "divide", "true_divide", "power", "square", "reciprocal", "exp", "log", "log1p", "sqrt", "sin",
       "cos", "expm1"}


def _plain(x):
    if isinstance(x, Cnt):
        return x.view(np.ndarray)
    if isinstance(x, tuple):
        return tuple(_plain(i) for i in x)
    if isinstance(x, list):
        return [_plain(i) for i in x]
    return x


def _wrap(x):
    if isinstance(x, np.ndarray) and not isinstance(x, Cnt):
        return x.view(Cnt)
    if isinstance(x, tuple) and hasattr(x, "_fields"):
        return type(x)(*(_wrap(i) for i in x))
    if isinstance(x, tuple):
        return tuple(_wrap(i) for i in x)
    return x


def _sz(x):
    return int(np.size(x))


def _fn_cost(func, a, k, res):
    name = getattr(func, "__name__", "")
    mod = getattr(func, "__module__", "") or ""
    if name == "outer":
        return _sz(a[0]) * _sz(a[1])
    if name == "dot":
        return max(_sz(res), 1) * np.shape(a[0])[-1]
    if name == "kron":
        return _sz(res)
    if name == "tensordot":
        ax = k.get("axes", a[2] if len(a) > 2 else 2)
        A = np.shape(a[0])
        con = math.prod(A[-ax:]) if isinstance(ax, int) else math.prod(A[i] for i in ax[0])
        return max(_sz(res), 1) * con
    if name == "einsum":
        spec = a[0].replace(" ", "")
        ins = spec.split("->")[0].split(",")
        dims = {}
        for s, arr in zip(ins, a[1:]):
            for c, d in zip(s, np.shape(arr)):
                dims[c] = d
        return math.prod(dims.values())
    if "linalg" in mod:
        if name == "solve":
            n = np.shape(a[0])[-1]
            r = 1 if np.ndim(a[1]) == 1 else np.shape(a[1])[-1]
            return n ** 3 / 3.0 + r * n * n
        if name == "inv":
            return np.shape(a[0])[-1] ** 3
        if name == "eigh":
            return 4.5 * np.shape(a[0])[-1] ** 3
        if name == "pinv":
            n = np.shape(a[0])[-1]
            assert k.get("hermitian", False)
            return 4.5 * n ** 3 + n ** 3 + 2 * n * n + n
        if name == "norm":
            return _sz(a[0]) + 1
        raise AssertionError(f"no counting rule for numpy.linalg.{name}")
    return 0


class Cnt(np.ndarray):
    def __array_ufunc__(self, ufunc, method, *inputs, out=None, **kw):
        args = [_plain(x) for x in inputs]
        if out is not None:
            kw["out"] = tuple(_plain(o) for o in out)
        res = getattr(ufunc, method)(*args, **kw)
        if method == "__call__":
            if ufunc.__name__ == "matmul":
                COUNT[0] += max(_sz(res), 1) * np.shape(args[0])[-1]
            elif ufunc.__name__ in MUL:
                COUNT[0] += _sz(res)
        elif method not in ("reduce", "accumulate"):
            raise AssertionError(f"ufunc method {method} not covered")
        if out is not None:
            return out[0] if len(out) == 1 else out
        return _wrap(res)

    def __array_function__(self, func, types, args, kwargs):
        a, k = _plain(args), {kk: _plain(v) for kk, v in kwargs.items()}
        res = func(*a, **k)
        COUNT[0] += _fn_cost(func, a, k, res)
        return _wrap(res)


def _cho_factor(A, *a, **k):
    COUNT[0] += np.shape(A)[-1] ** 3 / 6.0
    c, low = scipy.linalg.cho_factor(_plain(A), *a, **k)
    return _wrap(c), low


def _cho_solve(cf, b, *a, **k):
    n = np.shape(cf[0])[-1]
    COUNT[0] += (1 if np.ndim(b) == 1 else np.shape(b)[-1]) * n * n
    return _wrap(scipy.linalg.cho_solve((_plain(cf[0]), cf[1]), _plain(b), *a, **k))


def _view_all(obj, seen):
    """Every ndarray attribute of obj (recursively through cvvbench objects, incl. frozen dataclasses) -> Cnt view."""
    if id(obj) in seen:
        return
    seen.add(id(obj))
    d = getattr(obj, "__dict__", None)
    if d is None:
        return
    for name, v in list(d.items()):
        if isinstance(v, np.ndarray) and not isinstance(v, Cnt) and v.dtype.kind == "f":
            object.__setattr__(obj, name, v.view(Cnt))
        elif type(v).__module__.startswith("cvvbench"):
            _view_all(v, seen)


def _patch(mp):
    """Array constructors return Cnt; scipy Cholesky calls in gp.py are counted. Active only in the counted window."""
    import cvvbench.estimators.gp as gp
    mp.setattr(np, "array", lambda *a, **k: _np_array(*a, **{"subok": True, **k}))
    mp.setattr(np, "asarray", lambda a, dtype=None, **k: np.asanyarray(a, dtype=dtype, **k))
    mp.setattr(np, "eye", lambda *a, **k: _np_eye(*a, **k).view(Cnt))
    mp.setattr(np, "zeros", lambda *a, **k: _np_zeros(*a, **k).view(Cnt))
    mp.setattr(np, "ones", lambda *a, **k: _np_ones(*a, **k).view(Cnt))
    mp.setattr(np, "full", lambda *a, **k: _np_full(*a, **k).view(Cnt))
    mp.setattr(gp, "cho_factor", _cho_factor)
    mp.setattr(gp, "cho_solve", _cho_solve)


@pytest.fixture
def counting(monkeypatch):
    COUNT[0] = 0.0
    return monkeypatch


def _obs_cnt(o):
    f = {fl.name: getattr(o, fl.name) for fl in dataclasses.fields(o)}
    for kk, v in f.items():
        if isinstance(v, np.ndarray) and v.dtype.kind == "f":
            f[kk] = v.view(Cnt)
    return type(o)(**f)


def _priv_cnt(p):
    if dataclasses.is_dataclass(p):
        f = {fl.name: getattr(p, fl.name) for fl in dataclasses.fields(p)}
        for kk, v in f.items():
            if isinstance(v, np.ndarray) and v.dtype.kind == "f":
                f[kk] = v.view(Cnt)
        return type(p)(**f)
    return p


# test hp: data-dependent branches off (B2/B3 trace guard, B3 excitation, B10 reset are not declared per tick)
HP = {"B2": dict(pmax_ratio=1e12), "B3": dict(gamma_pe=-1.0), "B10": dict(h_cs=np.inf)}


def _instrumented(aid, ctx, hp, period, warm, counting):
    a = make(aid, ctx, **hp)
    obs = stream(ctx, warm + period + 1)
    for o in obs[:warm]:
        a.step(o, priv_for(a, o.t))
    _view_all(a, set())
    _view_all(ctx, set())
    seq = [(_obs_cnt(o), _priv_cnt(priv_for(a, o.t))) for o in obs[warm:warm + period]]   # inputs: not counted
    with counting.context() as mp:
        _patch(mp)
        COUNT[0] = 0.0
        for o, p in seq:
            a.step(o, p)
        got = COUNT[0]
    return got / period, a


CASES = [  # (arm, m, hp): frozen case33bw / MV sizes at m = 6, and m = 12 with small knobs
    ("B2", 6, {}), ("B3", 6, dict(W_pe=15)), ("B4", 6, {}), ("B5", 6, {}), ("B5", 6, dict(scale_fit=False)),
    ("B6", 6, {}), ("B6", 6, dict(output="map")), ("B7", 6, {}), ("B8", 6, dict(L=30)), ("B7", 6, dict(scale=False)),
    ("B9", 6, dict(K_GP=9, C_GP=20)), ("B9", 6, dict(K_GP=9, C_GP=23)), ("B10", 6, dict(d_a=11)),
    ("B10", 6, dict(d_a=10)), ("N0", 6, dict(C2=15)), ("N2", 6, dict(C2=15)),
    ("N1", 6, dict(K=90, k_w=48, C2=15)), ("N3", 6, dict(K=90, k_w=48, C2=15)), ("N3", 6, dict(K=82, k_w=40, C2=15)),
    ("U1", 6, {}),
    ("B2", 12, {}), ("B3", 12, dict(W_pe=15)), ("B6", 12, {}), ("B9", 12, dict(K_GP=3, C_GP=10)),
    ("B10", 12, dict(d_a=3)), ("N3", 12, dict(K=6, k_w=4, C2=10)),
]


@pytest.mark.parametrize("aid,m,hp", CASES, ids=[f"{a}-m{m}-{i}" for i, (a, m, _) in enumerate(CASES)])
def test_declared_mult_adds_equal_instrumented_count(aid, m, hp, counting):
    ctx, _ = world(m=m, ncfg=10, nop=11)                                   # N_b = 110, 11 entries per config
    h = {**HP.get(aid, {}), **hp}
    C = [15, int(h.get("C2", 15)), int(h.get("C_GP", 20)), int(h.get("C_key", 15))]
    period = math.lcm(*C)
    got, a = _instrumented(aid, ctx, h, period, warm=2 * period + 1, counting=counting)
    want = B.mult_adds_of(a, scalars=False)["est"]
    assert got == pytest.approx(want, rel=1e-12), (aid, m, got, want)
    assert a.budget().flops_per_tick == round(B.mult_adds_of(a)["est"])


@pytest.mark.parametrize("m", [6, 12])
def test_common_part_ofo_and_droop_instrumented(m, counting):
    r = np.random.default_rng(0)
    qmax, v = np.full(m, 0.3).view(Cnt), (1 + 0.01 * r.standard_normal(m)).view(Cnt)
    X, u = (0.05 * np.eye(m)).view(Cnt), r.uniform(-1, 1, m).view(Cnt)
    Pp = type("P", (), dict(alpha=0.5, rho=0.1, v_ref=1.0, a_d=0.1))()
    dps = [(droop.Droop(droop.DroopParams(d_db=0.01, d_s=0.08, gamma_r=0.5, v_ref=1.0, d_c=0.0, T_v_s=T_v), m), fin)
           for T_v, fin in ((math.inf, False), (600.0, True))]
    with counting.context() as mp:
        _patch(mp)
        COUNT[0] = 0.0
        qc, q, d, _ = ofo.enter_tick(np.zeros(m), qmax, 0.1, u)
        ofo.step(qc, X, v, qmax, Pp)
        assert COUNT[0] == B.mult_adds("B2", m=m)["common"]
        for dp, fin in dps:
            dp.L = dp.L.view(Cnt)
            COUNT[0] = 0.0
            droop.step(np.zeros(m), v, qmax, dp)
            assert COUNT[0] == B.mult_adds("B1", m=m, finite_T_v=fin)["common"], fin


def test_mult_adds_ranking_matches_measured_estimator_time_where_it_exists():
    """Ranking check against A8's timing draw (AGENT_REPORTS/phase4/pilot_code/a8w2/timing.json, 'est' part,
    s per day, case33bw 33-ii): recorded here as constants so the test needs no results folder."""
    est_s = {"B0": 0.0341, "U1": 0.0732, "B2": 0.0767, "B5": 0.1433, "B7": 0.1438, "B8": 0.1516, "B6": 0.242}
    k = B.KNOBS["case33bw"]
    dec = {a: B.mult_adds(a, N_b=k["N_b"], n_e=B.LIB_ENTRIES_MAX["case33bw"])["est"] for a in est_s}
    # agreed: B0 < U1 < B2 < {B5, B7, B8} < B6; B5 vs B7/B8 differs 7x in mult-adds but not in time (see report)
    for lo, hi in (("B0", "U1"), ("U1", "B2"), ("B2", "B7"), ("B7", "B5"), ("B5", "B6")):
        assert dec[lo] < dec[hi]
    for lo, hi in (("B0", "U1"), ("U1", "B2"), ("B2", "B7"), ("B5", "B6"), ("B7", "B6")):
        assert est_s[lo] < est_s[hi]
