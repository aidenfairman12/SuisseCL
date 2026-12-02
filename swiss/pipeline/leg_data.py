"""Loaders shared by the Phase D tasks: 2023 15-minute imports, daily exports and the modeled 15-minute PV shape."""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
D = os.path.join(ROOT, 'data', 'raw', 'heapo', 'extracted', 'heapo_data', 'smart_meter_data')
IDX = pd.date_range('2023-01-01', '2023-12-31 23:45', freq='15min', tz='UTC')


def load_imports(hid):
    """(365, 96) kWh, NaN where missing (UTC days)."""
    q = pd.read_csv(os.path.join(D, '15min', f'{hid}.csv'), sep=';', usecols=['Timestamp', 'kWh_received_Total'])
    q['Timestamp'] = pd.to_datetime(q['Timestamp'], utc=True)
    s = q.drop_duplicates('Timestamp').set_index('Timestamp').kWh_received_Total.reindex(IDX)
    return s.to_numpy().reshape(365, 96)


def load_daily_export(hid):
    """(365,) kWh per UTC day, NaN where not reported."""
    p = os.path.join(D, 'daily', f'{hid}.csv')
    if not os.path.exists(p):
        return np.full(365, np.nan)
    d = pd.read_csv(p, sep=';', usecols=['Timestamp', 'kWh_returned_Total'])
    d['day'] = pd.to_datetime(d['Timestamp'], utc=True).dt.floor('D')
    s = d.drop_duplicates('day').set_index('day').kWh_returned_Total
    return s.reindex(pd.date_range('2023-01-01', periods=365, tz='UTC')).to_numpy()


def pv_shape_15min():
    """(365, 96) modeled PV output in kWh per kWp per 15 minutes, Kloten irradiance (assumption A-066), model M-003."""
    from swiss.models.pv import specific_yield_kwh_per_kwp
    w = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'weather_klo_2023_hourly.csv'), parse_dates=['timestamp_utc'])
    w = w[(w.timestamp_utc >= '2023-01-01 00:00:00+00:00')].set_index('timestamp_utc').reindex(
        pd.date_range('2023-01-01', '2023-12-31 23:00', freq='h', tz='UTC')).ffill()
    r = w.reindex(IDX, method='ffill')
    y = specific_yield_kwh_per_kwp(IDX, r.ghi_wm2.to_numpy(), r.diffuse_wm2.to_numpy(), r.temp_c.to_numpy(), step_minutes=15)
    return (y * 0.25).reshape(365, 96)
