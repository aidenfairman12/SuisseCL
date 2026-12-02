"""Phase D, ISS-055: reproduce the plan's counts (371 PV homes, 3 with a heat-pump sub-meter) from HEAPO's overview files and show what they do not say.
The overview flags give a date span and whether a column exists anywhere in 2018-2024; they say nothing about 2023 coverage or non-zero exports.
Rule reconstructed from the plan: PV flag True, 15-minute span covers all of 2023, 15-minute Total available, daily kWh_returned column available.
Run: cl/bin/python -I swiss/validation/heapo_overview_reconcile.py"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = os.path.join(ROOT, 'data', 'raw', 'heapo', 'extracted', 'heapo_data')
OUT = os.path.join(ROOT, 'docs', 'data', 'heapo_overview_reconciliation.md')


def main():
    h = pd.read_csv(os.path.join(D, 'meta_data', 'households.csv'), sep=';')
    q = pd.read_csv(os.path.join(D, 'smart_meter_data', 'overview', 'smart_meter_data_15min_overview.csv'), sep=';')
    d = pd.read_csv(os.path.join(D, 'smart_meter_data', 'overview', 'smart_meter_data_daily_overview.csv'), sep=';')
    m = h.merge(q, on='Household_ID').merge(d[['Household_ID', 'SMDdaily_MeasurementsAvailable_kWh_returned']], on='Household_ID', how='left')
    e = pd.to_datetime(m.SMD_15min_TimeAvailable_EarliestTimestamp, utc=True)
    l = pd.to_datetime(m.SMD_15min_TimeAvailable_LatestTimestamp, utc=True)
    span = (e <= pd.Timestamp('2023-01-01', tz='UTC')) & (l >= pd.Timestamp('2023-12-31 23:45', tz='UTC'))
    pv = m.Installation_HasPVSystem == True
    ret = m.SMDdaily_MeasurementsAvailable_kWh_returned == True
    sel = pv & span & m.SMD_15min_MeasurementsAvailable_Total & ret
    hp = sel & (m.SMD_15min_MeasurementsAvailable_HeatPump == True)
    print('PV flagged', pv.sum(), '| + 15-min span covers 2023', (pv & span).sum(), '| + Total flag', (pv & span & m.SMD_15min_MeasurementsAvailable_Total).sum(),
          '| + daily kWh_returned flag', sel.sum(), '| of these with HP sub-meter flag', hp.sum())
    ids = m[sel].Household_ID.tolist()
    nonnull, pos, kwh = [], [], []
    for hid in ids:
        p = os.path.join(D, 'smart_meter_data', 'daily', f'{hid}.csv')
        if not os.path.exists(p):
            nonnull.append(0); pos.append(0); kwh.append(0.0); continue
        x = pd.read_csv(p, sep=';', usecols=['Timestamp', 'kWh_returned_Total'])
        x['Timestamp'] = pd.to_datetime(x.Timestamp, utc=True)
        x = x[(x.Timestamp >= '2023-01-01') & (x.Timestamp < '2024-01-01')].kWh_returned_Total.dropna()
        nonnull.append(len(x)); pos.append(int((x > 0).sum())); kwh.append(float(x.sum()))
    nonnull, pos = np.array(nonnull), np.array(pos)
    res = {'selected_by_overview_flags': int(sel.sum()), 'with_hp_submeter_flag': int(hp.sum()),
           'any_export_value_in_2023 (non-null days > 0)': int((nonnull > 0).sum()), 'any positive export in 2023': int((pos > 0).sum()),
           'export reported on >= 300 days': int((nonnull >= 300).sum()), 'positive export on >= 300 days': int((pos >= 300).sum()),
           'no export value at all in 2023': int((nonnull == 0).sum())}
    # 2023 coverage of the 15-minute imports for the 371 (from the screening of D2)
    s = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_households.csv')).set_index('Household_ID')
    cov = s.reindex(ids).cov_2023
    res['of the selected, 2023 coverage >= 0.95'] = int((cov >= 0.95).sum())
    hps = s.reindex(ids)
    res['of the selected, HP sub-meter with 2023 coverage >= 0.95 (D2 screening)'] = int(hps.has_hp_submeter.fillna(False).astype(bool).sum())
    for k, v in res.items():
        print(f'{k}: {v}')
    with open(OUT, 'w') as f:
        f.write('# Reconciliation of the plan counts with HEAPO overview files (ISS-055)\n\nScript: `swiss/validation/heapo_overview_reconcile.py`. Rule reconstructed from the plan: PV flag true, 15-minute time span covers all of 2023, '
                '15-minute Total available, daily kWh_returned column available. The overview flags give a date span and whether a column exists anywhere in 2018 to 2024; they do not give 2023 coverage or non-zero exports.\n\n'
                '| Step | Homes |\n|---|---|\n' + f'| PV flag true | {pv.sum()} |\n| ... 15-minute span covers 2023 | {(pv & span).sum()} |\n| ... Total flag | {(pv & span & m.SMD_15min_MeasurementsAvailable_Total).sum()} |\n| ... daily kWh_returned flag | {sel.sum()} |\n| ... of these, heat-pump sub-meter flag | {hp.sum()} |\n'
                + ''.join(f'| {k} | {v} |\n' for k, v in list(res.items())[2:]))
if __name__ == '__main__':
    main()
