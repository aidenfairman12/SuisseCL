"""Regression test for ISS-060: the daily-file window must end before 2024-01-01 00:00 UTC.
Daily rows are stamped 23:59:59 of their own day, so a row dated 2024-01-01 (any time) is outside 2023 and 2023-12-31 23:59:59 is inside.
Synthetic fixture in a temp directory; no raw data is read."""
import importlib.util
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
spec = importlib.util.spec_from_file_location('select_leg_households', os.path.join(ROOT, 'swiss', 'pipeline', 'select_leg_households.py'))
sel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sel)


def _write(tmp_path, daily_stamps):
    q_dir = tmp_path / 'smart_meter_data' / '15min'
    d_dir = tmp_path / 'smart_meter_data' / 'daily'
    q_dir.mkdir(parents=True)
    d_dir.mkdir(parents=True)
    ts = pd.date_range('2023-01-01', '2024-01-01 00:00', freq='15min', tz='UTC')
    pd.DataFrame({'Timestamp': ts.strftime('%Y-%m-%d %H:%M:%S%z'), 'AffectsTimePoint': np.nan,
                  'kWh_received_Total': 0.1, 'kWh_received_HeatPump': np.nan}).to_csv(q_dir / '1.csv', sep=';', index=False)
    pd.DataFrame({'Timestamp': daily_stamps, 'kWh_returned_Total': 1.0}).to_csv(d_dir / '1.csv', sep=';', index=False)


def test_daily_window_excludes_2024_01_01(tmp_path, monkeypatch):
    stamps = ['2023-12-30 23:59:59+00:00', '2023-12-31 23:59:59+00:00', '2024-01-01 00:00:00+00:00', '2024-01-01 23:59:59+00:00']
    _write(tmp_path, stamps)
    monkeypatch.setattr(sel, 'D', str(tmp_path))
    r = sel.screen_one(1)
    assert r['n_daily_export_days'] == 2          # 2023-12-30 and 2023-12-31 kept, both 2024-01-01 rows dropped
    assert r['kwh_export_2023'] == 2.0


def test_15min_window_excludes_2024_01_01_midnight(tmp_path, monkeypatch):
    _write(tmp_path, ['2023-06-01 23:59:59+00:00'])
    monkeypatch.setattr(sel, 'D', str(tmp_path))
    r = sel.screen_one(1)
    assert abs(r['cov_2023'] - 1.0) < 1e-12        # 35,040 slots of 2023; the 2024-01-01 00:00 row is not counted
