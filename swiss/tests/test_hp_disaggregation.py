import numpy as np
import pandas as pd
from swiss.models.hp_disaggregation import disaggregate


def _year(seed=0):
    idx = pd.date_range('2023-01-01', periods=8760, freq='h', tz='UTC')
    t = 10 + 12 * np.sin((idx.dayofyear.to_numpy() - 110) / 365 * 2 * np.pi) + np.random.default_rng(seed).normal(0, 1, 8760)
    hour = idx.tz_convert('Europe/Zurich').hour.to_numpy()
    base = 0.3 + 0.2 * (hour >= 17) * (hour <= 21)
    hp = np.clip(15 - t, 0, None) * 0.12 * (0.6 + 0.4 * ((hour >= 6) & (hour <= 22)))
    return pd.Series(base + hp, index=idx), pd.Series(t, index=idx), hp


def test_regress_recovers_annual_heating_energy_on_a_clean_synthetic_home():
    tot, t, hp = _year()
    est = disaggregate(tot, t, 'regress')
    assert est.shape == tot.shape and (est >= 0).all()
    assert abs(est.sum() / hp.sum() - 1) < 0.15


def test_summer_estimate_is_zero_for_regress():
    tot, t, hp = _year()
    est = disaggregate(tot, t, 'regress')
    assert est[t.to_numpy() > 18].sum() < 0.02 * est.sum()
