import numpy as np
from swiss.models import leg_exchange as lx


def test_exchange_is_min_and_bounded_by_period_netting():
    rng = np.random.default_rng(0)
    F, Dr = rng.random(96 * 10), rng.random(96 * 10)
    x15 = lx.exchange(F, Dr).sum()
    assert x15 <= lx.aggregate_exchange(F, Dr, 96) + 1e-9 <= lx.aggregate_exchange(F, Dr, 96 * 10) + 1e-9
    assert abs(lx.aggregate_exchange(F, Dr, 1) - x15) < 1e-9


def test_shares_conserve_exchange():
    F, Dr = np.array([2.0, 0.0, 1.0]), np.array([1.0, 3.0, 4.0])
    X, r, q = lx.shares(F, Dr)
    assert np.allclose(X, [1, 0, 1]) and np.allclose(Dr * r, X) and np.allclose(F * q, X)


def test_internal_price_cancels_in_community_total():
    F, Dr = np.array([2.0, 0.5]), np.array([1.0, 3.0])
    X, r, q = lx.shares(F, Dr)
    e, n = np.full(2, 0.1035), np.full(2, 0.047)
    tot = []
    for p in (0.06, 0.09, 0.12):
        b, s = lx.home_effects(Dr, F, r, q, e, n, p, 0.08, 0.4)
        tot.append(b + s)
    assert np.allclose(tot, tot[0])
    expected = X.sum() * (0.1035 + 0.4 * 0.047 - 0.08)
    assert abs(tot[0] - expected) < 1e-12


def test_baseline_bill():
    assert abs(lx.baseline_bill(np.array([1.0]), np.array([2.0]), np.array([0.1]), np.array([0.05]), 0.08) - (0.15 - 0.16)) < 1e-12
