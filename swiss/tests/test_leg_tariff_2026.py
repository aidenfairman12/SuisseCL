import numpy as np
from swiss.experiments import leg_tariff_2026 as lt
from swiss.models import retail_tariff_2026 as rt


def _sums(seed=0, n=4):
    rng = np.random.default_rng(seed)
    a = {k: rng.random((n, 4)) * 100 + 10 for k in ('imports_kwh', 'exports_kwh', 'pv_imports_kwh')}
    a['buyer_imports_kwh'] = a['imports_kwh'] - a['pv_imports_kwh'] * 0.1
    a['pv_imports_kwh'] = a['pv_imports_kwh'] * 0.1
    a['x15'] = np.minimum(a['imports_kwh'], a['exports_kwh']) * 0.3
    a['pv_cons_kwh'], a['buyer_cons_kwh'] = a['x15'] * 0.25, a['x15'] * 0.75
    a['pv_homes'], a['buyer_homes'] = np.full(n, 15), np.full(n, 15)
    return a


def test_2026_prices_from_the_tariff_sheets():
    assert rt.energy_by_quarter() == [0.133, 0.09, 0.09, 0.133]
    assert rt.GRID_2026 == {'400ST': 0.0795, '400F': 0.0750, '400WP': 0.0645}
    assert abs(rt.SURCHARGES_2026 - 0.0319) < 1e-12


def test_community_total_and_bill_follow_the_quarterly_formula():
    a = _sums()
    p, e, n = np.array([0.1027, 0.06, 0.0854, 0.06]), np.array(rt.energy_by_quarter()), rt.GRID_2026['400ST']
    r = lt.evaluate(a, p, e, n, 0.4)
    gain = ((e + 0.4 * n - p) * a['x15']).sum(1)
    bill = ((e + n) * a['imports_kwh'] - p * a['exports_kwh']).sum(1)
    assert np.allclose(r.gain_chf, gain) and np.allclose(r.saving_pct, 100 * gain / bill)
    assert np.allclose(r.pv_home_chf * 15 + r.buyer_chf * 15, gain)          # the internal price cancels
    r_s = lt.evaluate(a, p, e, n, 0.4, surcharge=rt.SURCHARGES_2026)
    assert np.allclose(r_s.gain_chf, gain) and (r_s.saving_pct < r.saving_pct).all()   # surcharges change the bill, not the saving


def test_internal_price_lies_between_export_and_energy_price():
    a = _sums(1)
    p, e = np.array([0.1027, 0.06, 0.0854, 0.06]), np.array(rt.energy_by_quarter())
    r = lt.evaluate(a, p, e, rt.GRID_2026['400ST'], 0.4)
    assert ((r.internal_rp >= 100 * np.minimum(p, e).min()) & (r.internal_rp <= 100 * np.maximum(p, e).max())).all()
