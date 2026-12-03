"""Feed-in payment of a small solar plant, quarter by quarter (Phase E, task E1). Rules: A-074.

EKZ 2026 (SRC-018): the base payment is the BFE quarterly reference market price for solar (Art. 15 EnG, Art. 15 EnFV; SRC-019),
at least the minimum payment of Art. 12 para. 1bis EnV (6.00 Rp/kWh for PV under 30 kW). The minimum is compared with the price of
each quarter, not of the year (VSE handbook UABV-CH 2026, A-074). Guarantees of origin are not included.
Prices in CHF/kWh unless the name says otherwise. Quarters follow the 2023 UTC data year (Q1 = days 0 to 89).
"""
import numpy as np

# BFE "Referenz-Marktpreise gemäss Art. 15 EnFV", 13.10.2026: photovoltaics, quarterly price in CHF/MWh (SRC-019).
# Q4 2026 is published on 15 January 2027; until then it is a stated case (A-074).
RMP_PV_2026_CHF_MWH = {1: 102.66, 2: 38.96, 3: 85.40}
MIN_PV_UNDER_30KW = 0.06


def payment(rmp_chf_mwh, minimum=MIN_PV_UNDER_30KW):
    """Base payment in CHF/kWh for one quarter: the reference market price, at least the minimum."""
    return max(rmp_chf_mwh / 1000.0, minimum)


def quarter_of_day(n_days=365, year=2023):
    """Quarter (1 to 4) of each day of the data year."""
    months = np.array([np.datetime64(f'{year}-01-01') + np.timedelta64(i, 'D') for i in range(n_days)]).astype('datetime64[M]').astype(int) % 12 + 1
    return (months - 1) // 3 + 1


def quarter_of_step(steps_per_day=96, n_days=365, year=2023):
    return np.repeat(quarter_of_day(n_days, year), steps_per_day)


def by_quarter(values, quarter):
    """Sum of a (T,) or (N, T) array per quarter: returns shape (4,) or (N, 4)."""
    v = np.asarray(values, dtype='float64')
    return np.stack([v[..., quarter == k].sum(-1) for k in (1, 2, 3, 4)], axis=-1)


def weighted(prices, weights):
    """Average of four quarterly prices weighted by four quarterly quantities (kWh); works on (4,) or (N, 4) weights."""
    w = np.asarray(weights, dtype='float64')
    return (w * np.asarray(prices, dtype='float64')).sum(-1) / w.sum(-1)
