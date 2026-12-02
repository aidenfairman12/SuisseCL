"""M-010 heat-pump load disaggregation from hourly household totals and outdoor temperature (Phase D, task D5; simple baseline, not the ML method of
Brudermueller, Breer and Staake 2023, doi:10.1145/3600100.3623731, which stays the plan's reference and is NOT reproduced here).
Daily step: total_d = a + b max(Tb - T_d, 0) (heating-degree model; Tb searched 8..18 C by least squares) gives a daily space-heating energy H_d = b max(Tb - T_d, 0).
Hourly step: H_d is spread over the day in proportion to the excess of each hour's total over the hour's low-load floor (20th percentile of that hour over warm days, T_d >= 16 C).
`subtract` comparator: hourly total minus the mean warm-day profile of that hour, floored at zero. Output is MODELED. Validated in swiss/validation/hp_disaggregation_validation.py.
"""
import numpy as np
import pandas as pd


def _days(index):
    return index.tz_convert('Europe/Zurich').floor('1D')


def disaggregate(total, temp, method='regress'):
    """total, temp: pandas Series on an hourly UTC index. Returns the estimated space-heating electricity (kWh per hour)."""
    days = _days(total.index)
    D = total.groupby(days).sum()
    cnt = total.groupby(days).count()
    T = pd.Series(temp.to_numpy(), index=total.index).groupby(days).mean()
    ok = (cnt == 24) & T.notna()
    warm = (T >= 16.0) & ok
    hrs = total.index.tz_convert('Europe/Zurich').hour
    wmask = warm.reindex(days).to_numpy()
    floor = total[wmask].groupby(hrs[wmask]).quantile(0.2).reindex(range(24)).fillna(0.0)
    prof = total[wmask].groupby(hrs[wmask]).mean().reindex(range(24)).fillna(0.0)
    if method == 'subtract':
        return (total - prof.reindex(hrs).to_numpy()).clip(lower=0.0)
    best = None
    for tb in np.arange(8.0, 18.5, 0.5):
        x = np.clip(tb - T[ok].to_numpy(), 0, None)
        X = np.c_[np.ones(ok.sum()), x]
        b = np.linalg.lstsq(X, D[ok].to_numpy(), rcond=None)[0]
        sse = ((D[ok].to_numpy() - X @ b) ** 2).sum()
        if best is None or sse < best[0]:
            best = (sse, tb, b)
    _, tb, b = best
    Hd = pd.Series(np.clip(tb - T.to_numpy(), 0, None) * max(b[1], 0.0), index=T.index)
    ex = (total - floor.reindex(hrs).to_numpy()).clip(lower=0.0)
    exd = ex.groupby(days).transform('sum')
    n = total.groupby(days).transform('count')
    share = np.where(exd.to_numpy() > 0, ex.to_numpy() / exd.to_numpy().clip(min=1e-9), 1.0 / n.to_numpy())
    return pd.Series(share * Hd.reindex(days).to_numpy(), index=total.index)
