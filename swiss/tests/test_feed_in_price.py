import numpy as np
from swiss.models import feed_in_price as fp
from swiss.experiments import leg_export_2026 as e26


def test_payment_is_quarterly_price_with_minimum():
    assert abs(fp.payment(102.66) - 0.10266) < 1e-12
    assert fp.payment(38.96) == fp.MIN_PV_UNDER_30KW == 0.06
    assert abs(fp.payment(85.40) - 0.0854) < 1e-12


def test_quarters_of_2023():
    q = fp.quarter_of_day()
    assert [int((q == k).sum()) for k in (1, 2, 3, 4)] == [90, 91, 92, 92]
    assert q[0] == 1 and q[89] == 1 and q[90] == 2 and q[-1] == 4
    assert len(fp.quarter_of_step()) == 365 * 96


def test_by_quarter_and_weighted():
    q = fp.quarter_of_step()
    v = np.ones((2, len(q)))
    s = fp.by_quarter(v, q)
    assert s.shape == (2, 4) and np.allclose(s.sum(1), len(q))
    assert np.allclose(fp.weighted([0.07] * 4, s), 0.07)
    assert abs(fp.weighted([0.1, 0.0, 0.0, 0.0], [1, 3, 0, 0]) - 0.025) < 1e-12


def _sums(seed=0, n=5):
    rng = np.random.default_rng(seed)
    a = {c: rng.random((n, 4)) * 100 for c in e26.SUMS}
    a['buyer_cons_kwh'] = a['x15'] * 0.6          # consumed kWh add up to the exchange
    a['pv_cons_kwh'] = a['x15'] * 0.4
    a['pv_homes'], a['buyer_homes'] = np.full(n, 15), np.full(n, 15)
    a['import_cost'] = a['pv_import_cost'] + a['buyer_import_cost'] + 50
    return a


def test_quarterly_evaluation_matches_community_total():
    a = _sums()
    p = np.array([0.1027, 0.06, 0.0854, 0.06])
    r = e26.evaluate(a, p, 0.4)
    total = (a['pv_ce'] + a['buyer_ce'] + 0.4 * (a['pv_cn'] + a['buyer_cn']) - p * a['x15']).sum(1)
    assert np.allclose(r.gain_chf, total)                                   # the internal price cancels
    assert np.allclose(r.pv_home_chf * 15 + r.buyer_chf * 15, total)
    bill = (a['import_cost'] - p * a['exports_kwh']).sum(1)
    assert np.allclose(r.saving_pct, 100 * total / bill)


def test_flat_price_reduces_to_annual_formula():
    a = _sums(1)
    r = e26.evaluate(a, [0.08] * 4, 0.2)
    ann = lambda c: a[c].sum(1)
    g = ann('pv_ce') + ann('buyer_ce') + 0.2 * (ann('pv_cn') + ann('buyer_cn')) - 0.09 * (ann('pv_cons_kwh') + ann('buyer_cons_kwh')) + ann('x15') * (0.09 - 0.08)
    assert np.allclose(r.saving_pct, 100 * g / (ann('import_cost') - 0.08 * ann('exports_kwh')))
    assert np.allclose(r.internal_rp, 9.0) and np.allclose(r.export_weighted_rp, 8.0)
