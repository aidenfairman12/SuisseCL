import numpy as np
import pandas as pd
from swiss.pipeline import leg_communities as lc


def _hh():
    rows = []
    for i in range(60):
        rows.append(dict(Household_ID=i, Weather_ID='A', Group='control', Installation_HasPVSystem=True,
                         cov_2023=0.99, n_dup_ts=0, n_neg=0, n_daily_export_days=340, n_daily_export_pos_days=200))
    for i in range(60, 160):
        rows.append(dict(Household_ID=i, Weather_ID='A', Group='control', Installation_HasPVSystem=np.nan,
                         cov_2023=0.99, n_dup_ts=0, n_neg=0, n_daily_export_days=0, n_daily_export_pos_days=0))
    rows.append(dict(Household_ID=900, Weather_ID='A', Group='treatment', Installation_HasPVSystem=True,
                     cov_2023=0.99, n_dup_ts=0, n_neg=0, n_daily_export_days=340, n_daily_export_pos_days=200))
    rows.append(dict(Household_ID=901, Weather_ID='A', Group='control', Installation_HasPVSystem=True,
                     cov_2023=0.5, n_dup_ts=0, n_neg=0, n_daily_export_days=340, n_daily_export_pos_days=200))
    return pd.DataFrame(rows)


def test_roles_exclude_treatment_and_gappy():
    s = lc.assign_roles(_hh()).set_index('Household_ID')
    assert s.loc[900, 'role'] == 'excluded' and s.loc[901, 'role'] == 'excluded'
    assert (s.role == 'pv').sum() == 60 and (s.role == 'buyer').sum() == 100


def test_draw_single_station_and_counts():
    pool = lc.assign_roles(_hh())
    pool = pool[pool.role != 'excluded']
    res = lc.draw(pool, 30, 0.5, 5, 1)
    d = pd.DataFrame(res, columns=['st', 'k', 'h', 'role', 'ach'])
    assert set(d.st) == {'A'}
    g = d.groupby('k')
    assert (g.size() == 30).all() and (g.h.nunique() == 30).all()
    assert (d[d.role == 'pv'].groupby('k').size() == 15).all()


def test_size100_caps_pv_and_is_reproducible():
    pool = lc.assign_roles(_hh())
    pool = pool[pool.role != 'excluded']
    a = lc.draw(pool, 100, 0.5, 2, 3)
    assert a == lc.draw(pool, 100, 0.5, 2, 3)
    assert {x[4] for x in a} == {0.5}  # 50 of 60 PV homes available
    assert lc.draw(pool, 100, 1.0, 2, 3) == []  # 100 PV homes impossible with 60: no buyers needed but size > pool
