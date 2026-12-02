"""Phase D, task D4: LEG value at zero action for constructed communities of real HEAPO homes.

For every community draw (data/interim/leg_communities.csv) and both export reconstructions (M-008 'net', 'shape'): annual imports and
exports, exchange under the 15-minute rule and under daily / monthly / annual netting (the mismatch split), the baseline bill, and
group sums (PV homes, buyers) from which bill effects under any discount, scope and internal price follow. Tariff: EKZ standard
two-tier (DER tariff file, as in Phase B), export price 8 Rp/kWh (A-015). No control: exports and imports are the measured / modeled ones.
Writes swiss/experiments/leg_results/leg_value_communities.csv. Run: cl/bin/python -I swiss/experiments/leg_value.py
"""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
from swiss.models import leg_exchange as lx  # noqa: E402

OUT = os.path.join(ROOT, 'swiss', 'experiments', 'leg_results')
P_EXP = 0.08
T = 365 * 96


def tariff():
    t = pd.read_csv(os.path.join(ROOT, 'data', 'canonical', 'tariff_ekz_standard_2023_hourly.csv'), parse_dates=['timestamp_utc'])
    t = t.set_index('timestamp_utc').reindex(pd.date_range('2023-01-01', periods=8760, freq='h', tz='UTC')).ffill().bfill()
    return np.repeat(t.energy_rp_kwh.to_numpy() / 100.0, 4), np.repeat(t.grid_rp_kwh.to_numpy() / 100.0, 4)


def main():
    z = np.load(os.path.join(ROOT, 'data', 'interim', 'leg_homes.npz'))
    ids = z['ids']
    pos = {int(h): i for i, h in enumerate(ids)}
    I = z['imports'].reshape(len(ids), T)
    X = {'net': z['exports_net'].reshape(len(ids), T), 'shape': z['exports_shape'].reshape(len(ids), T)}
    e, n = tariff()
    month = np.repeat(pd.date_range('2023-01-01', periods=365).month.to_numpy() - 1, 96)
    comm = pd.read_csv(os.path.join(ROOT, 'data', 'interim', 'leg_communities.csv'))
    rows = []
    for (size, share, st, k), g in comm.groupby(['size', 'pv_share_asked', 'station', 'draw']):
        mem = np.array([pos[int(h)] for h in g.household_id])
        ispv = (g.role == 'pv').to_numpy()
        D = I[mem].astype('float64')
        for method in ('net', 'shape'):
            Fm = X[method][mem[ispv]].astype('float64')
            F, Dr = Fm.sum(0), D.sum(0)
            Xt, r, q = lx.shares(F, Dr)
            mo = np.bincount(month, weights=F, minlength=12), np.bincount(month, weights=Dr, minlength=12)
            row = dict(size=size, pv_share_asked=share, station=st, draw=k, method=method, n_pv=int(ispv.sum()),
                       imports_kwh=Dr.sum(), exports_kwh=F.sum(), x15=Xt.sum(),
                       x_day=lx.aggregate_exchange(F, Dr, 96), x_month=np.minimum(*mo).sum() if False else np.minimum(mo[0], mo[1]).sum(),
                       x_year=min(F.sum(), Dr.sum()),
                       baseline_bill=lx.baseline_bill(Dr, F, e, n, P_EXP), baseline_import_cost=(Dr * (e + n)).sum())
            for grp, sel in (('pv', ispv), ('buyer', ~ispv)):
                Dg = D[sel]
                row[f'{grp}_cons_kwh'] = (Dg @ r).sum()
                row[f'{grp}_ce'] = (Dg @ (r * e)).sum()
                row[f'{grp}_cn'] = (Dg @ (r * n)).sum()
                row[f'{grp}_base_bill'] = (Dg * (e + n)).sum() - (P_EXP * Fm.sum() if grp == 'pv' else 0.0)
                row[f'{grp}_homes'] = int(sel.sum())
            row['pv_sold_kwh'] = (Fm @ q).sum()
            rows.append(row)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, 'leg_value_communities.csv'), index=False)
    print(len(rows), 'rows')


if __name__ == '__main__':
    main()
