"""Phase D, task D2: household screening for the LEG study, from raw HEAPO files.

Per household: 2023 coverage of 15-minute total imports, duplicates, negatives, missing days,
daily exports (kWh_returned_Total), PV flag, visit marks (Group, AffectsTimePoint), separate HP meter.
Writes data/interim/leg_households.csv (one row per household with 15-minute data).

Run:  cl/bin/python -I swiss/pipeline/select_leg_households.py
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = os.path.join(ROOT, 'data', 'raw', 'heapo', 'extracted', 'heapo_data')
OUT = os.path.join(ROOT, 'data', 'interim', 'leg_households.csv')
START, END = pd.Timestamp('2023-01-01', tz='UTC'), pd.Timestamp('2024-01-01', tz='UTC')
N_Q = 365 * 96  # UTC year 2023 has no DST gaps
MIN_COV = 0.95
EXPORT_DAYS_MIN = 300


def screen_one(hid):
    r = {'Household_ID': hid}
    q = pd.read_csv(os.path.join(D, 'smart_meter_data', '15min', f'{hid}.csv'), sep=';',
                    usecols=['Timestamp', 'AffectsTimePoint', 'kWh_received_Total', 'kWh_received_HeatPump'])
    q['Timestamp'] = pd.to_datetime(q['Timestamp'], utc=True)
    q = q[(q.Timestamp >= START) & (q.Timestamp < END)]
    r['n_dup_ts'] = int(q.Timestamp.duplicated().sum())
    q = q.drop_duplicates('Timestamp')
    tot = q['kWh_received_Total']
    r['cov_2023'] = tot.notna().sum() / N_Q
    r['n_neg'] = int((tot < 0).sum())
    r['kwh_total_2023'] = float(tot.sum())
    days = q.loc[tot.notna(), 'Timestamp'].dt.floor('D')
    full = days.value_counts()
    r['n_full_days'] = int((full == 96).sum())
    r['has_hp_submeter'] = bool(q['kWh_received_HeatPump'].notna().sum() >= MIN_COV * N_Q)
    r['visit_marks_2023'] = '|'.join(sorted(q.AffectsTimePoint.dropna().unique()))
    p = os.path.join(D, 'smart_meter_data', 'daily', f'{hid}.csv')
    r['n_daily_export_days'] = 0
    r['kwh_export_2023'] = np.nan
    if os.path.exists(p):
        d = pd.read_csv(p, sep=';', usecols=['Timestamp', 'kWh_returned_Total'])
        d['Timestamp'] = pd.to_datetime(d['Timestamp'], utc=True)
        d = d[(d.Timestamp >= START) & (d.Timestamp < END + pd.Timedelta(days=1))]
        e = d.kWh_returned_Total.dropna()
        r['n_daily_export_days'] = int(len(e))
        r['n_daily_export_pos_days'] = int((e > 0).sum())
        r['kwh_export_2023'] = float(e.sum()) if len(e) else np.nan
    return r


def main():
    h = pd.read_csv(os.path.join(D, 'meta_data', 'households.csv'), sep=';')
    h = h[h.SmartMeterData_Available_15min]
    rows = [screen_one(i) for i in h.Household_ID]
    s = pd.DataFrame(rows).merge(h[['Household_ID', 'Group', 'Weather_ID', 'Installation_HasPVSystem']], on='Household_ID')
    s.to_csv(OUT, index=False)
    print(len(s), 'households screened ->', OUT)


if __name__ == '__main__':
    main()
