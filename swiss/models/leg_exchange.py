"""LEG internal exchange and bill effect per 15-minute interval (Phase D, task D4). Rules: A-062 (StromVV 19g 4, 19h).

Per interval: exchange X = min(total feed-in F, total draw Dr) of the community; consumers get X by share of draw, feeders are credited by
share of feed. Grid-use tariff n of the exchanged kWh is discounted (disc, applied to the share `scope` of n); the internal price p_int
replaces the energy price e for consumers and the export price p_exp for feeders. Money in CHF, prices in CHF/kWh.
"""
import numpy as np


def exchange(F, Dr):
    return np.minimum(F, Dr)


def aggregate_exchange(F, Dr, steps_per_period):
    """Exchange if feed and draw were netted over periods of `steps_per_period` intervals (1 = the actual rule). F, Dr: (T,)."""
    T = (len(F) // steps_per_period) * steps_per_period
    f = F[:T].reshape(-1, steps_per_period).sum(1)
    d = Dr[:T].reshape(-1, steps_per_period).sum(1)
    return np.minimum(f, d).sum()


def shares(F, Dr):
    X = exchange(F, Dr)
    r = np.divide(X, Dr, out=np.zeros_like(X), where=Dr > 0)    # consumed share of each kWh drawn
    q = np.divide(X, F, out=np.zeros_like(X), where=F > 0)      # sold share of each kWh fed
    return X, r, q


def home_effects(d, f, r, q, e, n, p_int, p_exp, disc, scope=1.0):
    """CHF gain of one home over the period. d, f, r, q, e, n: (T,) arrays (n, e tariff components per interval, CHF/kWh)."""
    gain_buy = (d * r * (e - p_int + disc * scope * n)).sum()
    gain_sell = (f * q * (p_int - p_exp)).sum()
    return gain_buy, gain_sell


def baseline_bill(d, f, e, n, p_exp):
    return (d * (e + n)).sum() - p_exp * f.sum()
